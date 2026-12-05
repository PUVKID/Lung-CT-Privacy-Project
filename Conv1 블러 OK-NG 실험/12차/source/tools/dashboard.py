"""1초 한국어 콘솔. 화면 종료는 학습·관리자 프로세스를 종료하지 않습니다."""
from __future__ import annotations

import argparse
from collections import deque
import csv
from datetime import datetime
import io
import math
import os
from pathlib import Path
import re
import secrets
import select
import shutil
import subprocess
import sys
import threading
import time
import unicodedata

PROJECT = Path(__file__).resolve().parents[1]
if str(PROJECT) not in sys.path:
    sys.path.insert(0, str(PROJECT))
from tools import control
from src.state import KST, read_json, timestamp

ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
COLORS = {"cyan":"38;5;81", "violet":"38;5;183", "green":"38;5;120",
          "yellow":"38;5;222", "red":"38;5;210", "dim":"38;5;245", "white":"38;5;255"}
STATUS = {"pending":"대기", "ready":"준비", "running":"진행", "training":"학습",
          "validation":"검증", "classification":"분류 평가", "completed":"완료",
          "stopped":"중단", "failed":"오류", "error":"오류", "preparing":"준비",
          "copying":"원본 복사", "materializing":"사진 생성", "initializing":"모델 준비",
          "reconstruction":"원본 복원", "visualization":"사진 저장", "verifying":"파일 검증"}
REGIMES = {"split_trainable":"Conv1 분할 학습", "full_finetune":"전체 연결 학습"}
EXPOSURES = {"blurred_image":"블러 사진", "split_feature":"Conv1 피처맵"}
ATTACKS = {"learned_decoder":"학습 복원기", "whitebox_inverse":"선형 역복원",
           "attack_suite":"복수 공격 비교", "copy_blurred":"관측 사진 복사", "mean_prior":"평균 영상",
           "decoder_preparing":"학습 복원기 준비", "learned_decoder_train":"복원기 학습",
           "learned_decoder_validation":"복원기 검증", "whitebox_inverse_validation":"검증으로 역복원 강도 선택",
           "attack_suite_validation":"검증 공격 비교", "attack_suite_test":"최종 시험 공격 평가"}
SIGMAS = [0,1,2,4,6,8,10,12,16,20,24,32,40,48,64,80,96,128,192,256]


def clean(value):
    return "".join(" " if c in "\r\n\t" else c for c in str(value)
                   if c in "\r\n\t" or unicodedata.category(c) not in {"Cc", "Cs"})


def char_width(char):
    if unicodedata.combining(char) or unicodedata.category(char) in {"Mn","Me","Cf"}:
        return 0
    return 2 if unicodedata.east_asian_width(char) in {"W","F"} else 1


def display_width(value):
    return sum(char_width(char) for char in ANSI.sub("", str(value)))


def fit(value, width, right=False):
    value, width = str(value), max(0, width)
    if display_width(value) > width:
        used, out, index = 0, [], 0
        while index < len(value):
            token = ANSI.match(value, index)
            if token:
                out.append(token.group()); index = token.end(); continue
            char = value[index]
            if used + char_width(char) > max(0, width-1):
                break
            out.append(char); used += char_width(char); index += 1
        value = "".join(out) + ("…" if width else "") + ("\x1b[0m" if "\x1b[" in value else "")
    padding = " " * max(0, width-display_width(value))
    return padding + value if right else value + padding


def shade(value, name, color):
    return f"\x1b[{COLORS[name]}m{value}\x1b[0m" if color else str(value)


def finite(value):
    return isinstance(value, (int,float)) and not isinstance(value, bool) and math.isfinite(value)


def number(value, digits=2, fraction=False):
    if not finite(value) or (fraction and not 0 <= value <= 1):
        return "--"
    return f"{value*100 if fraction else value:.{digits}f}"


def integer(value):
    return f"{value:,}" if type(value) is int and value >= 0 else "--"


def psnr_text(metrics):
    if metrics.get("psnr_is_infinite") is True:
        return "∞"
    return number(metrics.get("psnr_db"),2)


def progress(value, maximum, width, color):
    ratio = value / maximum if finite(value) and finite(maximum) and maximum > 0 else 0
    ratio = min(1, max(0, ratio)); width = max(2, width)
    filled = int(width * ratio)
    return shade("█"*filled, "cyan", color) + shade("░"*(width-filled), "dim", color) + f" {ratio*100:6.2f}%"


def count_total(value):
    if type(value) is int:
        return value
    if isinstance(value, dict):
        if type(value.get("total")) is int:
            return value["total"]
        return sum(v for v in value.values() if type(v) is int)
    return None


def duration(seconds):
    if not finite(seconds) or not 0 <= seconds < 315360000:
        return "측정 대기"
    minutes = math.ceil(seconds/60)
    return f"{minutes//60}시간 {minutes%60}분" if minutes >= 60 else f"{minutes}분"


def condition_row(row, state):
    row = dict(row)
    if row.get("sigma") == state.get("sigma") and row.get("regime") == state.get("regime") and row.get("status") != "completed":
        for name in ("train_accuracy","val_accuracy","best_epoch"):
            if name in state:
                row[name] = state[name]
        row["epochs_ran"] = state.get("completed_epoch",row.get("epochs_ran",0))
    cols = [(str(row.get("sigma","--")),3),
            (STATUS.get(row.get("status"),"대기"),4),
            (str(row.get("epochs_ran",0)),4),
            (number(row.get("val_accuracy"),1,True),6),
            (number(row.get("test_accuracy"),1,True),6),
            (number(row.get("canonical_accuracy"),1,True),6),
            (number(row.get("ok_accuracy"),1,True),6),
            (number(row.get("ng_accuracy"),1,True),6),
            (number(row.get("auc"),3),5),
            (number(row.get("privacy_feature"),1),5)]
    return " ".join(fit(text,width,right=True) for text,width in cols)


def render(view, config, *, width=124, height=46, color=True, page=None, regime=None, notice=""):
    """Pure renderer: unknown scores stay --; no result file or control is modified."""
    width = max(38,width); inner = width-4
    state = view.get("state") or {}; intent = view.get("control") or {}
    wide = inner >= 137; compact = height < 32
    border = "violet" if view.get("status") not in {"oom_paused","pausing"} else "yellow"
    lines = [shade("╭"+"─"*(width-2)+"╮",border,color)]
    def line(text="", tone=None):
        body = fit(text, inner)
        if tone: body = shade(body,tone,color)
        lines.append(shade("│",border,color)+" "+body+" "+shade("│",border,color))
    def section(text):
        label = "─ "+text+" "
        label = fit(label,min(display_width(label),width-2))
        lines.append(shade("├"+label+"─"*max(0,width-2-display_width(label))+"┤",border,color))
    headline = {"completed":"green", "running":"green", "pausing":"yellow", "oom_paused":"red"}.get(view.get("status"),"cyan")
    line("C X R 1 2  ·  고정 사진 10,000장 · 입력 블러 비교", "white")
    line("● "+clean(view.get("message","진행 기록 확인 중")), headline)
    updated = timestamp(state.get("updated_at")); age = max(0,time.time()-updated) if updated else None
    age_text = f"{age:.0f}초 전" if age is not None else "기록 대기"
    line(f"실행 {view.get('run_id','--')[:8]}  │  화면 {datetime.now(KST):%H:%M:%S} KST  │  진행 {age_text}","dim")
    rows = state.get("conditions") or []
    lookup = {(r.get("sigma"),r.get("regime")):r for r in rows if isinstance(r,dict)}
    sigmas = config.get("sigmas",SIGMAS); regimes = config.get("regimes",list(REGIMES))
    completed = sum(r.get("status") == "completed" for r in lookup.values())
    max_epochs = config.get("epochs",100)
    saved_epochs = sum(r.get("epochs_ran",0) for r in lookup.values() if type(r.get("epochs_ran",0)) is int)
    current = lookup.get((state.get("sigma"),state.get("regime")),{})
    if current.get("status") != "completed":
        saved_epochs += max(0,(state.get("completed_epoch") or 0)-(current.get("epochs_ran") or 0))
    section("01  준비 · 학습 · 평가")
    line(f"완료 {completed}/{len(sigmas)*len(regimes)} 조건  ·  저장 {saved_epochs:,} epoch  ·  최대 {max_epochs}회 / 조기 종료 사용")
    if not compact:
        line("전체  "+progress(completed,len(sigmas)*len(regimes),inner-16,color))
        line("복사 원본 → 강도별 10,000장 PNG 저장 → 정규화 → Conv1 → 분류 / 원본 복원", "dim")
    phase = STATUS.get(state.get("phase"),clean(state.get("phase","준비")))
    reconstructing = state.get("phase") == "reconstruction"
    sigma = state.get("sigma"); sigmatext = "원본 σ=0" if sigma == 0 else f"σ={sigma}" if sigma is not None else "강도 준비"
    if reconstructing:
        epoch,epochs=state.get("reconstruction_epoch"),state.get("reconstruction_epochs")
        counter=f"복원 epoch {integer(epoch)}/{integer(epochs)}" if epoch is not None or epochs is not None else "복원 평가"
        regime_text=(REGIMES.get(state.get('regime'),'')+"  ·  ") if inner>=70 else ""
        line(f"현재 {sigmatext}  ·  {regime_text}{counter}")
    else:
        line(f"현재 {sigmatext}  ·  {REGIMES.get(state.get('regime'),'사진 준비')}  ·  {phase}  ·  학습 epoch {integer(state.get('epoch')) if state.get('epoch') else 0}/{max_epochs} · 완료 {integer(state.get('completed_epoch')) if state.get('completed_epoch') else 0}")
    if reconstructing:
        done,total=state.get("reconstruction_batch"),state.get("reconstruction_batches")
        label="복원 배치"
    elif state.get("phase") in {"training","validation","classification"}:
        done,total = state.get("batch"),state.get("batches")
        label = "배치"
    else:
        done,total = state.get("done"),state.get("total")
        label = "파일"
    line(f"{label} {integer(done)}/{integer(total)}  "+progress(done,total,max(5,inner-35),color))
    if reconstructing:
        exposure=state.get("reconstruction_exposure"); attack=state.get("reconstruction_attack")
        line(f"관측 {EXPOSURES.get(exposure,clean(exposure) if exposure else '준비 중')}  ·  공격 {ATTACKS.get(attack,clean(attack) if attack else '선택 대기')}","cyan")
    if not compact:
        if not reconstructing:
            line(f"최근 {number(view.get('batches_per_second'),2)} 배치/초 · 현재 epoch 잔여 {duration(view.get('epoch_seconds_left'))} · 검증/저장 제외", "dim")
        counts = state.get("dataset_split_counts") or {}
        line(f"단계당 OK 5,000 + NG 5,000  │  학습 {integer(count_total(counts.get('train')))} / 검증 {integer(count_total(counts.get('validation')))} / 시험 {integer(count_total(counts.get('test')))}", "dim")
    section("02  강도별 최종 결과")
    available = max(1,min(len(sigmas),height-(24 if compact else 36)-(1 if inner<75 else 0)-(1 if compact and reconstructing else 0)))
    pages = max(1,math.ceil(len(sigmas)/available))
    current_index = sigmas.index(sigma) if sigma in sigmas else 0
    index = min(pages-1,max(0,page)) if page is not None else current_index//available
    selected = sigmas[index*available:(index+1)*available]
    selected_regime = regime or state.get("regime") or regimes[0]
    header = "  σ 상태 저장 검증% 시험% 대표%    OK%    NG%   AUC  P피처"
    if wide:
        half = (inner-3)//2
        line(fit(REGIMES[regimes[0]],half)+" │ "+fit(REGIMES[regimes[1]],inner-half-3))
        line(fit(header,half)+" │ "+fit(header,inner-half-3), "cyan")
        for value in selected:
            parts=[]
            for current_regime in regimes:
                row=lookup.get((value,current_regime),{"sigma":value,"status":"pending"})
                parts.append(condition_row(row,state))
            line(fit(parts[0],half)+" │ "+fit(parts[1],inner-half-3))
    else:
        line(f"{REGIMES.get(selected_regime,selected_regime)} · V 방식 변경 · {index+1}/{pages}쪽", "cyan")
        line(header,"cyan")
        for value in selected:
            row=lookup.get((value,selected_regime),{"sigma":value,"status":"pending"})
            line(condition_row(row,state))
    if not compact:
        line(f"시험=생성 시험 분할 · 대표=원본 대표 시험 · P=복원 상대오차 0~100 · {index+1}/{pages}쪽", "dim")
        section("03  현재 조건 · 과적합 점검 · 복원")
        # Coherent completed-epoch metrics; live partial training accuracy is displayed separately.
        hist=state.get('history') or []
        saved=hist[-1] if hist and isinstance(hist[-1],dict) else {}
        train,valid=saved.get('train_accuracy'),saved.get('val_accuracy')
        gap=(train-valid)*100 if finite(train) and finite(valid) else None
        line(f"저장 epoch {saved.get('epoch',0)}/{max_epochs}  ·  학습 {number(train,2,True)}%  ·  검증 {number(valid,2,True)}%  ·  손실 {number(saved.get('val_loss'),5)}")
        line(f"OK 정확도(검증) {number(saved.get('val_ok_accuracy'),2,True)}%  ·  NG 정확도(검증) {number(saved.get('val_ng_accuracy'),2,True)}%  ·  동일 완료 epoch",'cyan')
        line(f"학습 OK {number(saved.get('train_ok_accuracy'),2,True)}% · NG {number(saved.get('train_ng_accuracy'),2,True)}% · 진행 배치 {number(state.get('train_accuracy'),2,True)}% · 완료 기준 격차 {number(gap,2)}%p",'dim')
        line(f"OK 정확도(시험) {number(current.get('ok_accuracy',state.get('ok_accuracy')),2,True)}%  ·  NG 정확도(시험) {number(current.get('ng_accuracy',state.get('ng_accuracy')),2,True)}%",'green')
        best=state.get("best_epoch",0); stale=state.get("stale_epochs",0)
        line(f"최선 epoch {best}  ·  개선 대기 {stale}/{config.get('early_stopping_patience',15)}  ·  최소 {config.get('early_stopping_min_epochs',20)} / 최대 {max_epochs}회")
        photo = state.get("reconstruction_photo") or {}; feature = state.get("reconstruction_feature") or {}
        if not isinstance(photo,dict): photo={}
        if not isinstance(feature,dict): feature={}
        photo_metric=photo.get("test_metrics",photo); feature_metric=feature.get("test_metrics",feature)
        line(f"복원 SSIM 사진 {number(photo_metric.get('ssim'),4)} / 피처 {number(feature_metric.get('ssim'),4)}  ·  PSNR {psnr_text(photo_metric)} / {psnr_text(feature_metric)} dB")
        line(f"프라이버시 사진 {number(current.get('privacy_photo',state.get('privacy_photo')),2)} / 피처 {number(current.get('privacy_feature',state.get('privacy_feature')),2)}  ·  이 공격의 복원 난이도 지표", "dim")
        new=state.get('new_privacy_scores') or current.get('new_privacy_scores') or {}
        if isinstance(new,dict):
            def metric(prefix):
                return next((number(value,2) for name,value in new.items() if name.startswith(prefix+'_')), '--')
            line(f"새 수식  M1 추가보호 {metric('M1')}  ·  M2 공동보호 {metric('M2')}  ·  M3 유용성결합 {metric('M3')}", 'cyan')
            line(f"          M4 클래스균형 {metric('M4')}  ·  M5 구조보호 {metric('M5')}  ·  M6 최강공격 {metric('M6')}  ·  M7 정확도유지 {metric('M7')}", 'cyan')
            line(f"          M8 낮은노출 {metric('M8')}  ·  M9 취약클래스 {metric('M9')}  ·  M10 조화결합 {metric('M10')}", 'cyan')
    gpu=view.get("gpu") or {}; samples=gpu.get("gpus") or []
    if samples:
        g=samples[0]
        line(f"GPU {g['index']} 전체 {number(g.get('utilization'),0)}%  ·  VRAM {number(g.get('used_gib'),1)}/{number(g.get('total_gib'),1)} GiB  ·  {number(g.get('temperature'),0)}℃  ·  {number(g.get('watts'),1)}W", "cyan")
    else:
        line("GPU 전체 사용량: "+clean(gpu.get("error") or "측정 대기"),"dim")
    if not compact:
        free=view.get("disk_free_gib")
        line(f"배치 {config.get('batch_size',8)} · 워커 {config.get('num_workers',0)} · BF16 · 디스크 {number(free,1)} GiB 여유 · GPU 값은 다른 앱 포함", "dim")
    queue=view.get('queue')
    if isinstance(queue,dict) and queue.get('state'):
        line("11차 완료 후 12차 예약: "+clean(queue.get('state'))+" · "+clean(queue.get('reason',''))[:70],"dim")
    section("04  일시정지 · 복구")
    worker=view.get("worker") or {}; manager=view.get("supervisor_probe") or {}
    release="실제 학습 종료 확인" if view.get("gpu_release_confirmed") else "GPU 해제 미확인 / 학습 진행"
    line(f"학습 PID {worker.get('pid') or '--'}  ·  관리자 {manager.get('pid') or '--'}  ·  {release}")
    auto="켜짐" if intent.get("auto_recovery") else "꺼짐"
    recovery=("기존 학습을 유지하며 종료를 감시하고 있습니다."
              if view.get("status")=="running" and manager.get("verified")
              else intent.get("message") or "실행 대기")
    line(f"복구  자동 {auto} · "+clean(recovery),"yellow")
    if inner < 75:
        line("S 일시정지  ·  R 재개  ·  A 자동 복구", "white")
        line("Q/Ctrl+C 화면만 종료", "white")
    else:
        line("S 일시정지  ·  R 재개  ·  A 자동 복구  ·  Q/Ctrl+C 화면만 종료", "white")
    if not compact:
        line("P 다음 페이지  ·  0 현재 조건 따라가기  ·  V 학습 방식 변경  ·  화면 1초 갱신", "dim")
    if notice:
        line(clean(notice),"yellow")
    lines.append(shade("╰"+"─"*(width-2)+"╯",border,color))
    return "\n".join(lines)


class GPUSampler:
    def __init__(self):
        self.value={"gpus":[],"error":"측정 대기"}; self.stop=threading.Event()
        self.thread=threading.Thread(target=self.run,daemon=True)
        self.thread.start()

    def run(self):
        path=shutil.which("nvidia-smi")
        fallback=Path(os.environ.get("SystemRoot","C:/Windows"))/"System32/nvidia-smi.exe"
        if not path and fallback.is_file(): path=str(fallback)
        if not path:
            self.value={"gpus":[],"error":"nvidia-smi 없음"}; return
        while not self.stop.is_set():
            try:
                result=subprocess.run([path,"--query-gpu=index,utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw",
                                       "--format=csv,noheader,nounits"],capture_output=True,text=True,timeout=1.5,
                                      creationflags=subprocess.CREATE_NO_WINDOW if os.name=="nt" else 0)
                if result.returncode: raise RuntimeError("GPU 조회 실패")
                rows=[]
                for row in csv.reader(io.StringIO(result.stdout)):
                    if len(row)!=6: continue
                    values=[float(v.strip()) for v in row]
                    if not all(math.isfinite(v) for v in values): continue
                    rows.append(dict(zip(["index","utilization","used_gib","total_gib","temperature","watts"],
                                         [int(values[0]),values[1],values[2]/1024,values[3]/1024,values[4],values[5]])))
                self.value={"gpus":rows,"error":None,"sampled_at":time.time()}
            except Exception as error:
                self.value={"gpus":[],"error":type(error).__name__+": "+str(error)}
            self.stop.wait(1)


class EpochRate:
    def __init__(self):
        self.key=None; self.samples=deque(maxlen=60)

    def update(self,view):
        state=view.get("state") or {}
        key=(state.get("sigma"),state.get("regime"),state.get("phase"),state.get("epoch"),(view.get("worker") or {}).get("pid"))
        batch,total,stamp=state.get("batch"),state.get("batches"),timestamp(state.get("updated_at"))
        if key!=self.key:
            self.samples.clear();self.key=key
        view["batches_per_second"]=None;view["epoch_seconds_left"]=None
        if (view.get("status")!="running" or state.get("phase")!="training" or not finite(batch)
                or not finite(total) or not stamp or time.time()-stamp>10):return
        if not self.samples or stamp>self.samples[-1][0]: self.samples.append((stamp,batch))
        while len(self.samples)>2 and stamp-self.samples[0][0]>45:self.samples.popleft()
        if len(self.samples)<2:return
        elapsed=stamp-self.samples[0][0];delta=batch-self.samples[0][1]
        if elapsed>0 and delta>0:
            rate=delta/elapsed;view["batches_per_second"]=rate;view["epoch_seconds_left"]=max(0,total-batch)/rate


class Commands:
    """Independent command receipts remain available even when the screen closes."""
    def __init__(self,root,identity):
        self.root,self.identity=root,identity
        self.notice=""; self.guard=threading.Lock(); self.running=[]

    def submit(self,action):
        token=secrets.token_hex(8); directory=self.root/"work/runtime/commands"
        directory.mkdir(parents=True,exist_ok=True)
        receipt=directory/(token+".json"); log=directory/(token+".log")
        command=[sys.executable,"-B","-X","utf8",str(PROJECT/"tools/control.py"),"--root",str(self.root),
                 "--action",action,"--receipt",str(receipt),"--expected-instance",self.identity["experiment_instance_id"],
                 "--expected-run",self.identity["run_id"],"--requested-at-ns",str(time.time_ns())]
        self.notice={"pause":"일시정지 요청 전달 중", "resume":"재개 요청 전달 중", "toggle-auto":"자동 복구 설정 변경 중"}[action]
        with log.open("ab") as output:
            process=subprocess.Popen(command,cwd=self.root,stdin=subprocess.DEVNULL,stdout=output,stderr=output,
                                     close_fds=True,**control.detached_options())
        with self.guard: self.running.append((process,receipt))

    def poll(self):
        with self.guard:
            waiting=[]
            for process,receipt in self.running:
                if process.poll() is None: waiting.append((process,receipt)); continue
                process.wait()
                try:
                    value=read_json(receipt,{})
                    self.notice=value.get("message","명령 결과 없음 · work/runtime/commands 로그 확인")
                except (OSError,ValueError):
                    self.notice="명령 결과 읽기 실패 · work/runtime/commands 로그 확인"
            self.running=waiting


class Keyboard:
    def __enter__(self):
        self.old=None
        if os.name != "nt" and sys.stdin.isatty():
            import termios,tty
            self.old=termios.tcgetattr(sys.stdin.fileno()); tty.setcbreak(sys.stdin.fileno())
        return self

    def read(self):
        if os.name=="nt":
            import msvcrt
            return msvcrt.getwch() if msvcrt.kbhit() else None
        ready,_,_=select.select([sys.stdin],[],[],0)
        return sys.stdin.read(1) if ready else None

    def __exit__(self,*_):
        if self.old is not None:
            import termios
            termios.tcsetattr(sys.stdin.fileno(),termios.TCSADRAIN,self.old)


def enable_console():
    if hasattr(sys.stdout,"reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8",errors="replace")
    if os.name=="nt":
        try:
            import ctypes
            kernel=ctypes.WinDLL("kernel32",use_last_error=True)
            kernel.GetStdHandle.restype=ctypes.c_void_p
            handle=kernel.GetStdHandle(-11); mode=ctypes.c_ulong()
            if kernel.GetConsoleMode(ctypes.c_void_p(handle),ctypes.byref(mode)):
                kernel.SetConsoleMode(ctypes.c_void_p(handle),mode.value|4)
        except OSError:
            pass


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",default=str(PROJECT)); parser.add_argument("--once",action="store_true")
    parser.add_argument("--no-color",action="store_true"); parser.add_argument("--width",type=int)
    args=parser.parse_args(argv)
    enable_console()
    root,config,identity=control.context(args.root)
    if args.once:
        view=control.snapshot(root,identity)
        view["disk_free_gib"]=shutil.disk_usage(root).free/1024**3
        view["queue"]=read_json(root/"work/runtime/after11_queue.json")
        print(render(view,config,width=args.width or 124,height=60,color=not args.no_color))
        return 0
    gpu=GPUSampler(); commands=Commands(root,identity); rate=EpochRate(); page=None; regime=None; last=None
    tty=sys.stdout.isatty(); color=tty and not args.no_color
    if tty: sys.stdout.write("\x1b[?1049h\x1b[?25l"); sys.stdout.flush()
    next_draw=0
    try:
        with Keyboard() as keyboard:
            while True:
                key=keyboard.read()
                if key and key.lower() in {"q","\x03"}: break
                if key:
                    if key.lower() in {"s","r","a"}:
                        commands.submit({"s":"pause","r":"resume","a":"toggle-auto"}[key.lower()])
                    elif key.lower()=="p": page=(page or 0)+1
                    elif key=="0": page=None
                    elif key.lower()=="v":
                        current=regime or ((last or {}).get("state") or {}).get("regime") or "split_trainable"
                        regime="full_finetune" if current=="split_trainable" else "split_trainable"
                    next_draw=0
                if time.monotonic()>=next_draw:
                    commands.poll()
                    try:
                        # Read-only state checks preserve the initial run binding.
                        if control.binding(root,config,identity["run_id"])["config_sha256"] != identity["config_sha256"]:
                            raise ValueError("화면을 연 뒤 설정이 변경되었습니다. 기존 실행 제어를 중지하세요.")
                        last=control.snapshot(root,identity)
                        last["disk_free_gib"]=shutil.disk_usage(root).free/1024**3
                        last["queue"]=read_json(root/"work/runtime/after11_queue.json")
                    except (OSError,ValueError) as error:
                        if last is None: last={**identity,"status":"error","state":{},"control":{}}
                        last["message"]="기록 확인 오류 · "+str(error)
                    last["gpu"]=gpu.value
                    rate.update(last)
                    size=shutil.get_terminal_size((124,48))
                    width=args.width or max(38,min(150,size.columns-1))
                    compact_reconstruction=(size.lines-1<32 and (last.get("state") or {}).get("phase")=="reconstruction")
                    max_page=max(0,math.ceil(len(config.get("sigmas",SIGMAS))/max(1,size.lines-1-(24 if size.lines-1<32 else 36)-(1 if width-4<75 else 0)-(1 if compact_reconstruction else 0)))-1)
                    if page is not None: page=page%(max_page+1)
                    screen=render(last,config,width=width,height=size.lines-1,color=color,page=page,regime=regime,notice=commands.notice)
                    sys.stdout.write(("\x1b[H\x1b[J" if tty else "")+screen+"\n"); sys.stdout.flush()
                    next_draw=time.monotonic()+1
                time.sleep(.05)
    except KeyboardInterrupt:
        pass
    finally:
        gpu.stop.set()
        if tty: sys.stdout.write("\x1b[?25h\x1b[?1049l"); sys.stdout.flush()
        print("모니터만 종료했습니다. 학습·복구 관리자는 기존 상태를 유지합니다.",flush=True)
    return 0


if __name__=="__main__":
    raise SystemExit(main())
