"""Atomic runtime state and cooperative pause; no training/GPU imports."""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone, timedelta
import hashlib
import json
import os
from pathlib import Path
import tempfile
import time
from .checkpoint_io import replace_with_retry

KST = timezone(timedelta(hours=9))
PROTOCOL = "input-blur-fixed10000-resnet50-multimetric-v12"


def now_kst():
    return datetime.now(KST).isoformat(timespec="milliseconds")


def read_json(path, default=None):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return default


def atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=path.stem + "-", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump(value, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.flush()
            os.fsync(stream.fileno())
        replace_with_retry(temporary, path, timeout=8.0)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def timestamp(value):
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return parsed.timestamp() if parsed.tzinfo else None
    except (ValueError, TypeError):
        return None


def process_info(pid, created=None, started_at=None):
    """PID existence plus its OS creation time, independent of stale JSON flags."""
    result = {"pid": pid, "alive": None, "verified": False, "created": None}
    if type(pid) is not int or pid <= 0:
        return {**result, "alive": False, "reason": "PID 기록 없음"}
    try:
        if os.name == "nt":
            import ctypes
            kernel = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel.OpenProcess.argtypes = [ctypes.c_uint32, ctypes.c_int, ctypes.c_uint32]
            kernel.OpenProcess.restype = ctypes.c_void_p
            kernel.CloseHandle.argtypes = [ctypes.c_void_p]
            handle = kernel.OpenProcess(0x1000, False, pid)
            if not handle:
                err = ctypes.get_last_error()
                return {**result, "alive": None if err == 5 else False,
                        "reason": "프로세스 조회 권한 없음" if err == 5 else "프로세스 종료 확인"}
            try:
                code = ctypes.c_ulong()
                if not kernel.GetExitCodeProcess(ctypes.c_void_p(handle), ctypes.byref(code)):
                    raise ctypes.WinError(ctypes.get_last_error())
                result["alive"] = code.value == 259
                times = [ctypes.c_uint64() for _ in range(4)]
                if kernel.GetProcessTimes(ctypes.c_void_p(handle), *(ctypes.byref(item) for item in times)):
                    result["created"] = times[0].value / 1e7 - 11644473600
            finally:
                kernel.CloseHandle(handle)
        else:
            os.kill(pid, 0)
            result["alive"] = True
            try:
                fields = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
                if fields[0] == "Z":
                    return {**result, "alive": False, "reason": "프로세스 종료 확인"}
                boot = next(int(line.split()[1]) for line in Path("/proc/stat").read_text().splitlines()
                            if line.startswith("btime "))
                result["created"] = boot + int(fields[19]) / os.sysconf("SC_CLK_TCK")
            except (OSError, ValueError, IndexError, StopIteration):
                pass
        expected = float(created) if isinstance(created, (int, float)) else timestamp(started_at)
        actual = result["created"]
        if not result["alive"]:
            result["reason"] = "프로세스 종료 확인"
        elif actual is None or expected is None:
            result["reason"] = "생존 확인 · 생성 시각 미확인"
        elif abs(actual - expected) > (.05 if created is not None else 2):
            result.update(alive=False, reason="기록된 PID가 다른 프로세스로 재사용됨")
        else:
            result.update(verified=True, reason="실제 프로세스 실행 중")
    except ProcessLookupError:
        result.update(alive=False, reason="프로세스 종료 확인")
    except (OSError, PermissionError, ValueError):
        result.update(alive=None, reason="프로세스 상태 미확인")
    return result


def process_record():
    info = process_info(os.getpid())
    return {"pid": os.getpid(), "created": info.get("created"), "started_at": now_kst()}


class RunLock:
    def __init__(self, root, filename="training.lock", timeout=0):
        if filename not in {"training.lock", "supervisor.lock", "control.lock"}:
            raise ValueError("허용되지 않은 실행 잠금 이름")
        self.path = Path(root) / "work/runtime" / filename
        self.timeout = timeout
        self.stream = None

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.stream = self.path.open("a+b")
        if self.path.stat().st_size == 0:
            self.stream.write(b"0")
            self.stream.flush()
        deadline = time.monotonic() + self.timeout
        while True:
            try:
                self.stream.seek(0)
                if os.name == "nt":
                    import msvcrt
                    msvcrt.locking(self.stream.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(self.stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                return self
            except OSError as error:
                if time.monotonic() >= deadline:
                    self.stream.close()
                    self.stream = None
                    raise RuntimeError("다른 프로세스가 실행 잠금을 사용 중입니다: " + self.path.name) from error
                time.sleep(.025)

    def __exit__(self, *_):
        if self.stream:
            self.stream.close()
            self.stream = None


def lock_free(root, filename="training.lock"):
    try:
        with RunLock(root, filename):
            return True
    except RuntimeError:
        return False


def binding(root, config, run_id=None):
    root = Path(root).resolve()
    if run_id is None:
        from .identity import get_run_id
        run_id = get_run_id(root, config)
    return {"root": str(root), "protocol": config.get("protocol"),
            "experiment_instance_id": config.get("experiment_instance_id"),
            "config_sha256": hashlib.sha256((root / "config.json").read_bytes()).hexdigest(), "run_id": run_id}


def matches(record, expected):
    return isinstance(record, dict) and all(record.get(key) == value for key, value in expected.items())


class PauseRequested(RuntimeError):
    pass


def check_stop_requested(root, state=None):
    root = Path(root).resolve()
    state_data = state.data if state is not None else read_json(root / "work/runtime/status.json", {})
    config = read_json(root / "config.json", {})
    if state is not None and time.monotonic() - getattr(state, "_last_identity_check", 0) >= 10:
        from .identity import get_run_id
        if state_data.get("run_id") != get_run_id(root, config):
            raise RuntimeError("학습 중 코드·설정·원본 참조가 변경되어 실행을 중단합니다.")
        state._last_identity_check = time.monotonic()
    control = read_json(root / "work/runtime/control.json")
    expected = {"root": str(root), "protocol": config.get("protocol"),
                "experiment_instance_id": config.get("experiment_instance_id"),
                "config_sha256": hashlib.sha256((root / "config.json").read_bytes()).hexdigest()}
    if control is not None:
        if not matches(control, expected):
            raise RuntimeError("현재 실험과 제어 기록이 다릅니다.")
        if state_data.get("run_id") and control.get("run_id") != state_data["run_id"]:
            raise RuntimeError("현재 실행과 일시정지 제어 ID가 다릅니다.")
        if control.get("desired") not in {"paused", "running"}:
            raise RuntimeError("제어 기록의 실행 의도가 올바르지 않습니다.")
        if control.get("desired") == "paused":
            raise PauseRequested("일시정지 요청 · 마지막 완전 저장 에폭 보존")
    if (root / "work/runtime/stop.request").exists():
        raise PauseRequested("실험 중단 요청 · 마지막 완전 저장 에폭 보존")


class StatusWriter:
    def __init__(self, root, config):
        self.root = Path(root).resolve()
        self.path = self.root / "work/runtime/status.json"
        self.identity = binding(self.root, config)
        previous = read_json(self.path)
        if previous is not None and not matches(previous, self.identity):
            raise ValueError("다른 실행의 진행 기록을 덮어쓰지 않습니다.")
        self.data = previous or {**self.identity, "status": "ready", "phase": "preparing", "conditions": []}

    def update(self, **values):
        for key, value in self.identity.items():
            if key in values and values[key] != value:
                raise ValueError("진행 기록의 실행 식별자는 변경할 수 없습니다: " + key)
        self.data.update(values, **self.identity, updated_at=now_kst())
        atomic_json(self.path, self.data)
        return self.data

    def event(self, name, details=None):
        path = self.root / "work/runtime/events.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({"time": now_kst(), "event": str(name), "details": details,
                                     "run_id": self.identity["run_id"]}, ensure_ascii=False, allow_nan=False) + "\n")


@contextmanager
def worker_context(root, config, run_id):
    root = Path(root).resolve()
    expected = binding(root, config, run_id)
    owner_path = root / "work/runtime/owner.json"
    with RunLock(root):
        control = read_json(root / "work/runtime/control.json")
        if control is not None and not matches(control, expected):
            raise RuntimeError("현재 실행과 제어 기록이 다릅니다.")
        previous = read_json(owner_path)
        if previous is not None:
            if not matches(previous, expected):
                raise RuntimeError("다른 실행의 학습 소유자 기록이 있습니다.")
            probe = process_info(previous.get("pid"), previous.get("created"), previous.get("started_at"))
            if previous.get("pid") != os.getpid() and probe.get("alive") is not False:
                raise RuntimeError("이전 학습 프로세스가 아직 실제 종료되지 않았습니다.")
        owner = {**expected, **process_record(), "active": True,
                 "launch_id": os.environ.get("CXR_LAUNCH_ID")}
        atomic_json(owner_path, owner)
        try:
            check_stop_requested(root)
            yield owner
        finally:
            owner.update(active=False, stopped_at=now_kst())
            atomic_json(owner_path, owner)
