"""Stage12-only verified direct launcher, independent of Stage11 completion.

This is the only bypass of the optional after-11 scheduling gate. It does NOT
stop Stage11, rewrite datasets, or terminate any process. Queue cancellation
and a locked hand-off prevent concurrent delayed auto-start.
"""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import sys
import time

PROJECT = Path(__file__).resolve().parents[1]
if str(PROJECT) not in sys.path:
    sys.path.insert(0, str(PROJECT))
from src.identity import read_config, get_run_id
from src.state import atomic_json
from tools import control
from tools.after11 import single_instance


def _probe_directory(directory: Path):
    """Test actual atomic rename/readback on this directory before starting a GPU worker."""
    import secrets
    import torch
    from src.checkpoint_io import atomic_torch_save

    directory.mkdir(parents=True, exist_ok=True)
    stamp = secrets.token_hex(9)
    filename = directory / ('.stage12_write_probe_' + stamp + '.pt')
    try:
        atomic_torch_save(filename, {'probe': stamp, 'epoch': 0}, timeout=6.0)
        value = torch.load(filename, map_location='cpu', weights_only=True)
        if value != {'probe': stamp, 'epoch': 0}:
            raise RuntimeError('체크포인트 검사 파일을 정상적으로 읽을 수 없습니다.')
    finally:
        try:
            filename.unlink(missing_ok=True)
        except OSError:
            # A locked test file is harmless but the path is shown to the user.
            print('검사 파일 정리 보류(Windows 잠금):',filename,file=sys.stderr)


def preflight(root: Path):
    """Test the same volumes used by the classifier and reconstruction checkpoint."""
    run_id = get_run_id(root, read_config(root, verify=True))
    # Probe both the shared roots and the exact nested location corresponding to
    # the Stage11 WinError5 example (Stage12's own run ID, never Stage11 files).
    for sub in ('work/runtime', 'work/checkpoints', 'work/reconstruction',
                f'work/checkpoints/run_{run_id}/full_finetune/sigma_0',
                f'work/reconstruction/run_{run_id}/full_finetune/sigma_0/blurred_image',
                f'work/reconstruction/run_{run_id}/split_trainable/sigma_0/split_feature'):
        _probe_directory(root / sub)

    # Critical CUDA smoke before scheduling supervisor; no scientific data accessed.
    from tools.preflight_cuda import verify_cuda_backward
    verified = verify_cuda_backward(root)
    print('12차 CUDA/BF16 결정적 역전파 선행검사 통과:', verified['status'], flush=True)


def _control_start(root: Path):
    root, config, identity = control.context(root)
    result = control.request(root, identity, 'start')
    if result.get('status') == 'error' or (result.get('control') or {}).get('desired') != 'running':
        raise RuntimeError('12차 실행 제어 요청 실패: '+json.dumps(result,ensure_ascii=False,default=str))
    return {'start_requested': True, 'message':result.get('message','실행 요청됨'),
            'run_id':identity['run_id'], 'process_state':result.get('status'),
            'stage11_untouched':True}


def start_now(root, *, from_queue=False, lock_wait_seconds=45):
    root = Path(root).absolute()
    if root.name != '12차':
        raise ValueError('12차 전용 시작 실행기입니다.')
    read_config(root,verify=True)
    runtime = root / 'work/runtime'
    runtime.mkdir(parents=True, exist_ok=True)

    if from_queue:
        # Queue watcher already holds the exclusive after11_queue.lock.
        preflight(root)
        return _control_start(root)

    # Cancel only this stage's queued auto-start, even if the watcher is asleep.
    # Do not clear this marker here: watchers that arrive later must also cancel.
    (runtime/'after11_queue.cancel').write_text('12차 즉시 시작 전환; 11차 변경 없음',encoding='utf-8')
    lock = runtime/'after11_queue.lock'
    deadline=time.monotonic()+lock_wait_seconds
    while True:
        try:
            with single_instance(lock):
                preflight(root)
                result=_control_start(root)
                atomic_json(runtime/'direct_start.json',{'mode':'direct','run_id':result['run_id'],
                                                         'stage11_modified':False,'start_requested':True})
                return result
        except RuntimeError as exc:
            if '이미 11차 완료 감시자' not in str(exc):
                raise
            if time.monotonic() >= deadline:
                raise RuntimeError('12차 자동 예약 감시자가 종료되지 않아 즉시 시작을 보류합니다. 12차 예약 기록을 확인하세요.') from exc
            time.sleep(.25)


def main(argv=None):
    p=argparse.ArgumentParser()
    p.add_argument('--root',required=True)
    p.add_argument('--from-queue',action='store_true')
    args=p.parse_args(argv)
    try:
        print(json.dumps(start_now(args.root,from_queue=args.from_queue),ensure_ascii=False),flush=True)
        return 0
    except Exception as exc:
        print('12차 시작 준비 실패:',str(exc),file=sys.stderr,flush=True)
        return 1

if __name__=='__main__':raise SystemExit(main())
