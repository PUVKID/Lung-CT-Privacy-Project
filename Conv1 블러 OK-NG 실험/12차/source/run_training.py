"""고정 10,000장 연구 실행기. 소유자/잠금 등록 후에만 Torch를 불러옵니다."""
from __future__ import annotations
import argparse
import os
from pathlib import Path
import sys
import traceback

os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG', ':4096:8')
os.environ.setdefault('PYTHONUTF8', '1')
PROJECT = Path(__file__).resolve().parent
if str(PROJECT) not in sys.path:
    sys.path.insert(0, str(PROJECT))
from src.identity import read_config, get_run_id, prepare_run
from src.state import StatusWriter, PauseRequested, worker_context, atomic_json, check_stop_requested, now_kst


def main(argv=None):
    parser = argparse.ArgumentParser(description='실제 PNG 10,000장/강도 · 독립 분류·복원 연구')
    parser.add_argument('command', choices=['train', 'prepare', 'check'], nargs='?', default='train')
    parser.add_argument('--root', default=str(PROJECT))
    parser.add_argument('--gpu', action='store_true', help='check에서만 CUDA BF16 512px 배치8도 검사')
    args = parser.parse_args(argv)
    root, state = Path(args.root).absolute(), None
    try:
        config = read_config(root, verify=True)
        run_id = get_run_id(root, config)
        state = StatusWriter(root, config)
        # Ownership is visible before importing CUDA libraries or allocating GPU memory.
        with worker_context(root, config, run_id) as owner:
            state.update(pid=os.getpid(), process_created=owner.get('created'), status='running',
                         phase='preflight' if args.command == 'check' else 'preparing',
                         error_kind=None, error=None, message='실행 식별자·설치 파일·독립 실행 잠금 확인')
            prepare_run(root, config)
            if args.command == 'train':
                from src.training import run_training
                run_training(config, root, state, device_name='cuda')
            elif args.command == 'prepare':
                from src.fixed_data import prepare_source
                result = prepare_source(config, root, progress=lambda value: state.update(**value),
                                        stop_check=lambda: check_stop_requested(root, state))
                state.update(status='ready', phase='prepared', source_counts=result.get('source_counts'),
                             dataset_split_counts=result.get('split_counts'),
                             message='원본 복사 및 고정 1만장 표본 계획 준비 완료 · 학습은 R로 시작')
            else:
                from src.training import smoke_check
                result = smoke_check(config, root, use_gpu=args.gpu)
                atomic_json(root/'work/runtime/preflight.json', result)
                state.update(status='ready', phase='checked', preflight=result,
                             message='실제 저장 PNG 입력·분할 경계 검사 통과 · 연구 학습은 아직 수행하지 않음')
                print('CPU 저장 PNG→Conv1 검사 통과' if not args.gpu else 'CUDA/BF16 저장 PNG→Conv1 학습 검사 통과', flush=True)
        return 0
    except (PauseRequested, KeyboardInterrupt) as error:
        if state is not None:
            state.update(status='stopped', phase='paused', error_kind=None,
                         message='일시정지 · 마지막 완전 저장 에폭에서 재개합니다.',
                         pause_detail=str(error), pid=os.getpid())
            state.event('paused', {'message':str(error)})
        return 20
    except Exception as error:
        detail = str(error)
        oom = (type(error).__name__ in {'OutOfMemoryError', 'CudaOutOfMemoryError'}
               or ('out of memory' in detail.lower() and 'cuda' in detail.lower()))
        message = 'GPU 메모리 부족 · 설정을 임의 변경하지 않고 대기합니다. 다른 작업 정리 후 R 재개.' if oom else detail
        if state is not None:
            try:
                state.update(status='failed', phase='failed', error_kind='oom' if oom else 'exception',
                             error=detail, message=message, pid=os.getpid())
                state.event('failed', {'kind':'oom' if oom else 'exception', 'error':detail})
            except OSError as status_error:
                print('상태 파일 기록도 Windows 파일 잠금으로 실패:',status_error,file=sys.stderr,flush=True)
        log = root/'work/logs/worker_last_error.txt'
        try:
            log.parent.mkdir(parents=True, exist_ok=True)
            unique=log.with_name('worker_error_'+now_kst().replace(':','-').replace('+','_')+'.txt')
            unique.write_text(now_kst()+'\n'+traceback.format_exc(), encoding='utf-8')
            from src.checkpoint_io import _unique_stage, replace_with_retry
            tmp=_unique_stage(log)
            try:
                tmp.write_bytes(unique.read_bytes())
                replace_with_retry(tmp,log,timeout=3.)
            except OSError:
                print('기존 오류 로그가 잠겨 있어 고유 오류 파일에 보존:',unique,file=sys.stderr,flush=True)
            finally:
                try:tmp.unlink(missing_ok=True)
                except OSError:pass
        except OSError as log_error:
            print('오류 로그 쓰기 실패:',log_error,file=sys.stderr,flush=True)
        print(message, file=sys.stderr, flush=True)
        print('오류 로그 폴더: '+str(log.parent), file=sys.stderr, flush=True)
        return 21 if oom else 1


if __name__ == '__main__':
    raise SystemExit(main())
