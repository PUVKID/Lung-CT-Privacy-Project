"""11차 실제 40조건 완료 증거를 읽어 12차 학습을 한 번만 요청하는 감시자.

11차에는 어떤 쓰기도 하지 않습니다. GPU/torch를 사용하지 않습니다.
부팅 후 PC가 켜져 있고 감시자 프로세스가 살아 있을 때만 작동합니다.
"""
from __future__ import annotations
import argparse, json, os, subprocess, sys, time, hashlib
from pathlib import Path
from datetime import datetime, timezone
from contextlib import contextmanager

PROJECT = Path(__file__).resolve().parents[1]
if str(PROJECT) not in sys.path:sys.path.insert(0,str(PROJECT))

SIGMAS = (0,1,2,4,6,8,10,12,16,20,24,32,40,48,64,80,96,128,192,256)
REGIMES = ('split_trainable','full_finetune')
PROTOCOL11 = 'input-blur-fixed10000-split-reconstruction-v4'
PROTOCOL12 = 'input-blur-fixed10000-resnet50-multimetric-v12'


def read_json(path):
    try:
        with Path(path).open('r',encoding='utf-8-sig') as f:return json.load(f)
    except (OSError,ValueError):return None


def proc_state(owner):
    """Returns alive/ended/unknown. Prevent PID-reuse false positives via OS creation time."""
    if not owner or not isinstance(owner.get('pid'),int):return 'ended'
    from src.state import process_info
    found=process_info(owner['pid'],owner.get('created'),owner.get('started_at'))
    if found['alive'] is True:return 'alive'
    if found['alive'] is False:return 'ended'
    return 'unknown'


def check_stage11(root):
    """Strict source-derived completion witness; not merely 'PID is gone'. No writes."""
    root=Path(root)
    if root.name!='11차':return False,'11차 폴더가 아님'
    config=read_json(root/'config.json') or {}
    inst=read_json(root/'installation.json') or {}
    state=read_json(root/'work/runtime/status.json') or {}
    if config.get('protocol')!=PROTOCOL11 or inst.get('protocol')!=PROTOCOL11:
        return False,'11차 설정/설치 식별자 불일치'
    if state.get('status')!='completed' or state.get('phase')!='completed':
        return False,'11차 실험 완료 기록 대기 (일시정지/오류도 시작하지 않음)'
    if state.get('protocol')!=PROTOCOL11 or state.get('experiment_instance_id')!=config.get('experiment_instance_id'):
        return False,'11차 실행 식별자 불일치'
    run_id=state.get('run_id')
    if not isinstance(run_id,str) or len(run_id)!=16:
        return False,'11차 실행 ID 누락'
    wanted={(s,r) for s in SIGMAS for r in REGIMES}
    rows=state.get('conditions') or []
    got={(row.get('sigma'),row.get('regime')) for row in rows if isinstance(row,dict) and row.get('status')=='completed'}
    if len(rows)!=len(wanted) or got!=wanted or state.get('completed_conditions')!=len(wanted):
        return False,f'11차 완료 조건 대기: {len(got)}/{len(wanted)}'
    owner=read_json(root/'work/runtime/owner.json')
    process=proc_state(owner)
    if process!='ended':return False,f'11차 학습 프로세스 종료 확인 대기 ({process})'
    for sigma, regime in wanted:
        marker=read_json(root/f'work/results/run_{run_id}/{regime}/sigma_{sigma}/completion.json')
        if not isinstance(marker,dict):return False,f'완료 증거 대기: σ{sigma}, {regime}'
        if (marker.get('run_id')!=run_id or marker.get('sigma')!=sigma or marker.get('regime')!=regime
            or marker.get('protocol')!=PROTOCOL11 or marker.get('experiment_instance_id')!=config.get('experiment_instance_id')
            or not all(marker.get(field) is True for field in ('classification_complete','reconstruction_complete','evidence_complete'))):
            return False,f'완료 증거 불일치: σ{sigma}, {regime}'
        if not isinstance(marker.get('artifacts'),list) or not marker['artifacts']:
            return False,f'산출물 증거 목록 없음: σ{sigma}, {regime}'
        # Files and metadata must still exist; large feature tensors are not rehashed in every poll.
        for item in marker['artifacts']:
            relative=item.get('relative_path') if isinstance(item,dict) else None
            if not isinstance(relative,str) or not isinstance(item.get('sha256'),str):
                return False,f'산출물 명세 오류: σ{sigma}'
            candidate=root/relative
            try:
                if (not candidate.resolve().is_relative_to(root.resolve()) or candidate.is_symlink()
                    or not candidate.is_file()):return False,f'산출물 누락: {relative}'
            except (OSError,ValueError):return False,f'산출물 경로 오류: {relative}'
    return True,f'11차 실제 40조건 완료 · 실행 {run_id} · 프로세스 종료 확인'


def now():return datetime.now(timezone.utc).astimezone().isoformat(timespec='seconds')


def write_json(path, data):
    from src.state import atomic_json
    atomic_json(path, data)


@contextmanager
def single_instance(path):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('a+b') as f:
        try:
            f.seek(0)
            if os.name=='nt':
                import msvcrt
                if not f.read(1):f.write(b'0');f.flush()
                f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
            else:
                import fcntl
                fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        except OSError as exc:raise RuntimeError('이미 11차 완료 감시자가 실행 중입니다.') from exc
        yield


def watch(source,target,poll=30,once=False):
    source,target=Path(source).absolute(),Path(target).absolute()
    if source.name!='11차' or target.name!='12차' or source.parent!=target.parent:
        raise ValueError('같은 프로젝트의 11차→12차 전용 감시자입니다.')
    install=read_json(target/'installation.json') or {}
    if install.get('protocol')!=PROTOCOL12:raise ValueError('12차 설치 기록이 없습니다.')
    from src.identity import read_config
    read_config(target,verify=True)
    state_path=target/'work/runtime/after11_queue.json'
    cancel=target/'work/runtime/after11_queue.cancel'
    lock=target/'work/runtime/after11_queue.lock'
    with single_instance(lock):
        attempts, success_in_a_row=0,0
        while True:
            attempts+=1
            if cancel.is_file():
                write_json(state_path,{'state':'cancelled','updated_at':now(),'attempts':attempts})
                return 0
            ready,reason=check_stage11(source)
            success_in_a_row=success_in_a_row+1 if ready else 0
            write_json(state_path,{'state':'ready' if ready else 'waiting','reason':reason,
                                   'confirmations':success_in_a_row,'attempts':attempts,'updated_at':now(),
                                   'read_only_stage11':True})
            if ready and success_in_a_row>=2:
                # Revalidate just before launching; a direct-start cancellation must win.
                if cancel.is_file():
                    write_json(state_path,{'state':'cancelled','updated_at':now(),'attempts':attempts})
                    return 0
                ready,reason=check_stage11(source)
                if ready:
                    write_json(state_path,{'state':'launching','reason':reason,'attempts':attempts,'updated_at':now()})
                    command=[sys.executable,'-B','-X','utf8','-u',str(target/'tools/start_now.py'),
                             '--root',str(target),'--from-queue']
                    output=subprocess.run(command,cwd=target,text=True,encoding='utf-8',errors='replace',
                                          stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=120)
                    if output.returncode:
                        write_json(state_path,{'state':'start_failed','exit_code':output.returncode,
                                               'message':output.stdout[-4000:],'updated_at':now()})
                        return output.returncode
                    write_json(state_path,{'state':'start_requested','message':output.stdout[-4000:],
                                           'updated_at':now(),'stage11_untouched':True})
                    return 0
            if once:return 0
            time.sleep(max(5,float(poll)))


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--source',required=True);p.add_argument('--target',required=True)
    p.add_argument('--poll',type=float,default=30);p.add_argument('--once',action='store_true')
    p.add_argument('--check',action='store_true',help='읽기 전용 11차 완료 검사만 수행')
    args=p.parse_args()
    if args.check:
        ready,reason=check_stage11(args.source)
        print(json.dumps({'ready':ready,'reason':reason},ensure_ascii=False))
        return 0 if ready else 2
    try:return watch(args.source,args.target,args.poll,args.once)
    except Exception as exc:
        target=Path(args.target)
        write_json(target/'work/runtime/after11_queue.json',{'state':'error','error':str(exc),'updated_at':now()})
        print('12차 예약 시작 감시 오류:',exc,file=sys.stderr)
        return 1
if __name__=='__main__':raise SystemExit(main())
