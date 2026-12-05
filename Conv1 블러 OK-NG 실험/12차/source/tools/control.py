"""Persistent experiment supervisor. S is cooperative exit, R checkpoint resume."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
import threading
import time
import traceback

PROJECT = Path(__file__).resolve().parents[1]
if str(PROJECT) not in sys.path:
    sys.path.insert(0, str(PROJECT))
from src.state import (PROTOCOL, RunLock, atomic_json, binding, lock_free, matches,
                       now_kst, process_info, process_record, read_json, timestamp)

EXIT_PAUSED, EXIT_OOM = 20, 21


def context(value, verify=True):
    root = Path(value).absolute()
    for parent in (root, *root.parents):
        if parent.is_symlink() or (hasattr(parent, "is_junction") and parent.is_junction()):
            raise ValueError("연결된 실험 경로는 제어하지 않습니다.")
    root = root.resolve(strict=True)
    from src.identity import read_config, get_run_id
    config = read_config(root, verify=verify)
    if config.get("protocol") != PROTOCOL:
        raise ValueError("고정 10,000장 v4 실험 전용 제어기입니다.")
    instance = config.get("experiment_instance_id")
    if not isinstance(instance, str) or re.fullmatch(r"[0-9a-f]{32}", instance) is None:
        raise ValueError("설치 식별자가 올바르지 않습니다.")
    return root, config, binding(root, config, get_run_id(root, config))


def read_bound(root, filename, expected):
    value = read_json(root / "work/runtime" / filename)
    if value is not None and not matches(value, expected):
        raise ValueError("다른 실행의 기록을 사용하지 않습니다: " + filename)
    return value


def initial_control(identity):
    return {**identity, "desired": "paused", "reason": "user", "auto_recovery": False,
            "generation": 0, "updated_at": now_kst(), "request_id": None,
            "ignored_error": None, "retries": 0, "message": "실험 시작 대기 · R 시작"}


def read_control(root, identity):
    value = read_bound(root, "control.json", identity) or initial_control(identity)
    if (value.get("desired") not in {"running", "paused"} or type(value.get("auto_recovery")) is not bool
            or type(value.get("generation")) is not int or value["generation"] < 0):
        raise ValueError("실행 의도/자동 복구/세대 기록이 올바르지 않습니다.")
    return value


def save_control(root, value, **changes):
    value.update(changes, updated_at=now_kst())
    atomic_json(root / "work/runtime/control.json", value)
    return value


def record_probe(record):
    if not record:
        return {"alive": False, "verified": False, "pid": None}
    return process_info(record.get("pid"), record.get("created"), record.get("started_at"))


def exit_observation(root, identity):
    owner = read_bound(root, "owner.json", identity)
    launch = read_bound(root, "launch.json", identity)
    owner_probe, launch_probe = record_probe(owner), record_probe(launch)
    handoff = True
    if launch and launch.get("in_flight"):
        # A launch record is written before Popen, while control.lock is held.
        # A crashed parent must not allow a second child to overwrite that gap.
        adopted = bool(owner and owner.get("launch_id") == launch.get("launch_id"))
        handoff = adopted or launch.get("reaped") is True
    processes_gone = owner_probe.get("alive") is False and launch_probe.get("alive") is False
    unlocked = lock_free(root)
    return {"worker_exited": processes_gone and handoff, "training_lock_free": unlocked,
            "gpu_release_confirmed": processes_gone and handoff and unlocked,
            "handoff_confirmed": handoff, "worker": owner_probe, "launcher": launch_probe}


def error_key(state):
    if state.get("status") not in {"failed", "error"}:
        return None
    payload = [state.get("updated_at"), state.get("error_kind"), state.get("error"), state.get("message")]
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def is_oom(state, code=None):
    words = (str(state.get("error_kind")) + " " + str(state.get("error")) + " " + str(state.get("message"))).lower()
    return code == EXIT_OOM or "outofmemory" in words or ("out of memory" in words and "cuda" in words) or state.get("error_kind") == "oom"


def snapshot(root, identity):
    state = read_bound(root, "status.json", identity) or {}
    control = read_control(root, identity)
    manager = read_bound(root, "supervisor.json", identity)
    observation = exit_observation(root, identity)
    manager_probe = record_probe(manager)
    if state.get("status") == "completed":
        status, message = "completed", "전체 학습·평가 완료 · 결과 보존"
    elif control.get("desired") == "paused":
        if observation["gpu_release_confirmed"]:
            status = "oom_paused" if control.get("reason") == "oom" else "paused"
            message = "OOM 보호 대기 · 다른 GPU 작업을 정리한 뒤 R" if status == "oom_paused" else "일시정지 완료 · 실제 학습 프로세스 종료 확인"
        else:
            status, message = "pausing", "일시정지 처리 중 · 실제 프로세스 종료와 잠금 해제 대기"
    elif observation["worker"].get("alive") is True and observation["worker"].get("verified") is True:
        status, message = "running", "실험 실행 중 · S 일시정지"
    elif manager_probe.get("alive") is True and manager_probe.get("verified") is True:
        status, message = "starting", "저장 상태 확인 및 실험 시작 준비 중"
    else:
        status, message = "waiting", "관리자 실행 확인 대기 · R 재개"
    if not observation["handoff_confirmed"]:
        message = "실행 인계 종료 미확인 · 중복 시작 보류, work/runtime/launch.json 확인"
    return {**identity, "status": status, "message": message, "control": control,
            "state": state, "supervisor": manager, "supervisor_probe": manager_probe,
            **observation, "observed_at": now_kst()}


def detached_options():
    if os.name == "nt":
        return {"creationflags": subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP}
    return {"start_new_session": True}


def ensure_supervisor(root, identity):
    """Called under control.lock; no training process is started here."""
    record = read_bound(root, "supervisor.json", identity)
    probe = record_probe(record)
    if probe.get("alive") is True and probe.get("verified") is True:
        return
    if probe.get("alive") is not False:
        raise RuntimeError("기존 관리자의 PID 소속을 확인할 수 없어 중복 시작하지 않았습니다.")
    if not lock_free(root, "supervisor.lock"):
        return  # It is starting, before the first manager record.
    logs = root / "work/logs"
    logs.mkdir(parents=True, exist_ok=True)
    with (logs / "supervisor.out.log").open("ab") as out, (logs / "supervisor.err.log").open("ab") as err:
        process = subprocess.Popen([sys.executable, "-B", "-X", "utf8", "-u", str(Path(__file__).resolve()),
                          "--root", str(root), "--action", "supervise"], cwd=root,
                         stdin=subprocess.DEVNULL, stdout=out, stderr=err, close_fds=True,
                         env={**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}, **detached_options())
        threading.Thread(target=process.wait, daemon=True).start()


def request(root, identity, action, *, timeout=0, ensure=True, requested_at_ns=None):
    if action == "status":
        return snapshot(root, identity)
    with RunLock(root, "control.lock", timeout=5):
        control = read_control(root, identity)
        request_time = time.time_ns() if requested_at_ns is None else requested_at_ns
        if type(request_time) is not int or request_time < 1:
            raise ValueError("명령 생성 시각이 올바르지 않습니다.")
        if request_time < control.get("last_requested_at_ns", 0):
            return {**snapshot(root, identity), "message": "더 최근 명령이 있어 이전 명령을 적용하지 않았습니다."}
        control["last_requested_at_ns"] = request_time
        state = read_bound(root, "status.json", identity) or {}
        if action in {"start", "resume"}:
            if state.get("status") == "completed":
                return snapshot(root, identity)
            observed = exit_observation(root, identity)
            if not observed["handoff_confirmed"]:
                raise RuntimeError("이전 실행 준비의 종료가 확인되지 않아 재개를 보류합니다.")
            if control.get("desired") == "paused" and not observed["gpu_release_confirmed"]:
                return {**snapshot(root, identity), "message": "일시정지 처리가 끝난 뒤 R을 누르세요."}
            if control.get("desired") == "running" and not observed["gpu_release_confirmed"]:
                if ensure:
                    ensure_supervisor(root, identity)
                return {**snapshot(root, identity), "message": "기존 실행을 유지하며 관리자를 확인했습니다."}
            stop_path = root / "work/runtime/stop.request"
            if stop_path.exists():
                stop = read_json(stop_path)
                if not matches(stop, identity) or stop.get("origin") != "fixed-v4-control":
                    raise RuntimeError("다른 제어기가 남긴 중단 요청을 임의로 제거하지 않습니다.")
                if not observed["gpu_release_confirmed"]:
                    return {**snapshot(root, identity), "message": "이전 학습 종료 확인 후 R을 누르세요."}
                stop_path.unlink()
            save_control(root, control, desired="running", reason=None, retries=0, retry_after=None,
                         ignored_error=error_key(state), request_id=secrets.token_hex(16),
                         generation=control.get("generation", 0) + 1,
                         message="체크포인트와 고정 사진을 확인하고 재개합니다.")
        elif action == "pause":
            save_control(root, control, desired="paused", reason="user", auto_recovery=False,
                         generation=control.get("generation", 0) + 1, request_id=secrets.token_hex(16),
                         message="일시정지 요청 · 미완료 에폭은 재개 시 다시 계산")
            atomic_json(root / "work/runtime/stop.request", {**identity, "origin": "fixed-v4-control", "time": now_kst()})
        elif action == "toggle-auto":
            save_control(root, control, auto_recovery=not bool(control.get("auto_recovery")),
                         message="자동 복구 설정 변경 · 일시정지/OOM 보호는 R로만 해제")
        else:
            raise ValueError("알 수 없는 제어 명령")
        if ensure:
            ensure_supervisor(root, identity)
    deadline = time.monotonic() + timeout
    while action == "pause" and time.monotonic() < deadline:
        value = snapshot(root, identity)
        if value["gpu_release_confirmed"] or value["control"].get("desired") != "paused":
            return value
        time.sleep(.2)
    return snapshot(root, identity)


def launch_worker(root, identity, supervisor_info):
    """The control mutex covers final intent check, launch barrier and Popen."""
    with RunLock(root, "control.lock", timeout=5):
        control = read_control(root, identity)
        if control.get("desired") != "running":
            return None
        if not exit_observation(root, identity)["gpu_release_confirmed"]:
            return None
        from src.identity import read_config, get_run_id
        config = read_config(root, verify=True)
        if binding(root, config, get_run_id(root, config)) != identity:
            raise RuntimeError("실행 준비 중 설치·설정·코드가 변경되었습니다.")
        launch_id = secrets.token_hex(16)
        record = {**identity, "launch_id": launch_id, "supervisor_pid": supervisor_info["pid"],
                  "generation": control.get("generation", 0),
                  "pid": None, "created": None, "started_at": now_kst(), "in_flight": True, "reaped": False}
        atomic_json(root / "work/runtime/launch.json", record)
        log_path = root / "work/logs" / ("training-" + datetime_filename() + "-" + launch_id[:8] + ".log")
        log_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with log_path.open("ab") as stream:
                child = subprocess.Popen([sys.executable, "-B", "-X", "utf8", "-u", str(root / "run_training.py"), "train"],
                                         cwd=root, stdin=subprocess.DEVNULL, stdout=stream, stderr=stream,
                                         close_fds=True, env={**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8",
                                                              "CXR_LAUNCH_ID": launch_id}, **detached_options())
            record.update(pid=child.pid, created=process_info(child.pid).get("created"), log=str(log_path))
            atomic_json(root / "work/runtime/launch.json", record)
            return child
        except BaseException:
            # If Popen succeeded but recording failed, keep an unresolved barrier.
            if "child" not in locals():
                record.update(in_flight=False, reaped=True, returncode=None, launch_failed=True)
                atomic_json(root / "work/runtime/launch.json", record)
            raise


def datetime_filename():
    return time.strftime("%Y%m%d-%H%M%S", time.localtime())


def consume_exit(root, identity, code):
    state = read_bound(root, "status.json", identity) or {}
    with RunLock(root, "control.lock", timeout=5):
        control = read_control(root, identity)
        launch = read_bound(root, "launch.json", identity) or {}
        control["handled_launch_id"] = launch.get("launch_id")
        # R can arrive after the OS has exited but just before this manager
        # reaps the old child. Do not let that old pause/OOM exit undo R.
        if (control.get("desired") == "running" and type(launch.get("generation")) is int
                and control.get("generation", 0) > launch["generation"]):
            save_control(root, control, message="이전 프로세스 종료 확인 · 최신 재개 요청 유지")
            return
        if state.get("status") == "completed" and code == 0:
            save_control(root, control, desired="paused", reason="completed", message="전체 실험 완료")
        elif is_oom(state, code):
            save_control(root, control, desired="paused", reason="oom", auto_recovery=False,
                         ignored_error=error_key(state), message="CUDA 메모리 부족 · 자동 재시작 차단, 메모리 확보 후 R")
        elif control.get("desired") == "paused" or code == EXIT_PAUSED or state.get("status") == "stopped":
            save_control(root, control, desired="paused", reason=control.get("reason") or "user",
                         message="일시정지 요청 유지 · 실제 프로세스 종료 확인 중")
        elif control.get("auto_recovery") and int(control.get("retries", 0)) < 3:
            attempts = int(control.get("retries", 0)) + 1
            save_control(root, control, retries=attempts, retry_after=time.time() + 5 * 2 ** (attempts - 1),
                         ignored_error=error_key(state), message=f"자동 복구 대기 · {attempts}/3회")
        else:
            save_control(root, control, desired="paused", reason="error", ignored_error=error_key(state),
                         message="실험 오류 · 결과 보존, 로그 확인 후 R")


def supervisor_loop(root, identity, *, tick=.25):
    info = {**identity, **process_record(), "active": True, "heartbeat": now_kst(), "status": "watching"}
    child = None
    with RunLock(root, "supervisor.lock"):
        atomic_json(root / "work/runtime/supervisor.json", info)
        try:
            while True:
                # A first stale owner is adopted, never started a second time.
                if child is not None:
                    code = child.poll()
                    if code is not None:
                        child.wait()
                        launch = read_bound(root, "launch.json", identity)
                        if launch and launch.get("pid") == child.pid:
                            launch.update(reaped=True, in_flight=False, returncode=code, finished_at=now_kst())
                            atomic_json(root / "work/runtime/launch.json", launch)
                        child = None
                        consume_exit(root, identity, code)
                state = read_bound(root, "status.json", identity) or {}
                with RunLock(root, "control.lock", timeout=5):
                    control = read_control(root, identity)
                    key = error_key(state)
                    if key and key != control.get("ignored_error") and is_oom(state):
                        save_control(root, control, desired="paused", reason="oom", auto_recovery=False,
                                     ignored_error=key, message="OOM 보호 대기 · 메모리 확보 후 R")
                    if control.get("desired") == "paused":
                        stop_path = root / "work/runtime/stop.request"
                        if not exit_observation(root, identity)["gpu_release_confirmed"] and not stop_path.exists():
                            atomic_json(stop_path, {**identity, "origin": "fixed-v4-control", "time": now_kst()})
                observed = exit_observation(root, identity)
                if (control.get("desired") == "running" and state.get("status") != "completed"
                        and observed["gpu_release_confirmed"] and child is None
                        and time.time() >= (control.get("retry_after") or 0)):
                    # If a pre-existing worker ended while we were adopting it,
                    # use its terminal state before deciding whether to relaunch.
                    terminal_key = error_key(state)
                    launch = read_bound(root, "launch.json", identity) or {}
                    unhandled_exit = (launch.get("launch_id")
                                      and launch.get("generation") == control.get("generation")
                                      and launch.get("launch_id") != control.get("handled_launch_id"))
                    if terminal_key and terminal_key != control.get("ignored_error"):
                        consume_exit(root, identity, EXIT_OOM if is_oom(state) else 1)
                    elif unhandled_exit:
                        consume_exit(root, identity, EXIT_PAUSED if state.get("status") == "stopped" else 1)
                    else:
                        child = launch_worker(root, identity, info)
                elif observed["worker"].get("verified") and observed["worker"].get("alive") and child is None:
                    info["adopted"] = True
                info.update(heartbeat=now_kst(), status="paused" if control.get("desired") == "paused" else "watching",
                            worker_pid=(read_bound(root, "owner.json", identity) or {}).get("pid"),
                            auto_recovery=bool(control.get("auto_recovery")))
                atomic_json(root / "work/runtime/supervisor.json", info)
                time.sleep(tick)
        except BaseException as error:
            info["error"] = type(error).__name__ + ": " + str(error)
            raise
        finally:
            info.update(active=False, stopped_at=now_kst(), heartbeat=now_kst())
            atomic_json(root / "work/runtime/supervisor.json", info)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=str(PROJECT))
    parser.add_argument("--action", choices=["start", "pause", "resume", "toggle-auto", "status", "supervise"], default="status")
    parser.add_argument("--timeout", type=float, default=0)
    parser.add_argument("--receipt")
    parser.add_argument("--expected-instance")
    parser.add_argument("--expected-run")
    parser.add_argument("--requested-at-ns", type=int)
    args = parser.parse_args(argv)
    try:
        if not 0 <= args.timeout <= 600:
            raise ValueError("timeout은 0~600초 범위입니다.")
        root, config, identity = context(args.root)
        if args.expected_instance is not None and args.expected_instance != identity["experiment_instance_id"]:
            raise ValueError("화면을 연 뒤 다른 설치로 바뀌어 제어하지 않았습니다.")
        if args.expected_run is not None and args.expected_run != identity["run_id"]:
            raise ValueError("화면을 연 뒤 다른 실행으로 바뀌어 제어하지 않았습니다.")
        if args.action == "supervise":
            supervisor_loop(root, identity)
            return 0
        result = request(root, identity, args.action, timeout=args.timeout, requested_at_ns=args.requested_at_ns)
    except Exception as error:
        result = {"status": "error", "message": type(error).__name__ + ": " + str(error)}
    if args.receipt:
        atomic_json(Path(args.receipt), result)
    print(json.dumps(result, ensure_ascii=False), flush=True)
    return 1 if result.get("status") == "error" else 0


if __name__ == "__main__":
    raise SystemExit(main())
