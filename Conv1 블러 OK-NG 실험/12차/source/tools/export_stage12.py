"""Non-destructive Korean links/copies. Input PNGs and code remain unchanged."""
from __future__ import annotations
import csv,html,json,os,shutil,sys
from pathlib import Path
PROJECT = Path(__file__).resolve().parents[1]
if str(PROJECT) not in sys.path: sys.path.insert(0, str(PROJECT))
from src.checkpoint_io import _unique_stage, replace_with_retry
try:
    from .compare_old import summary
except ImportError:
    from compare_old import summary

NAMES=[('01_대표사진과_피처맵','대표 사진과 Conv1·BN·레이어 피처맵'),('02_원본복원_비교','사진/피처에서 원본 복원 결과'),('03_논문용_그래프','조건별 그래프'),('04_상세결과_표','정확도·새 수식·비교 표')]

def copy_newer(src,dest):
    if not src.is_file(): return
    dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists() and dest.stat().st_size==src.stat().st_size and dest.stat().st_mtime_ns>=src.stat().st_mtime_ns: return
    tmp=_unique_stage(dest)
    try:
        shutil.copy2(src,tmp)
        replace_with_retry(tmp,dest,timeout=12.0)
    finally:
        try: tmp.unlink(missing_ok=True)
        except OSError: pass

def export(root):
    root=Path(root).resolve();state_path=root/'work/runtime/status.json'
    state=json.loads(state_path.read_text('utf-8')) if state_path.is_file() else {}
    run_id=state.get('run_id')
    for name,_ in NAMES:(root/name).mkdir(exist_ok=True)
    if run_id:
        for regime,ko in [('split_trainable','분할학습'),('full_finetune','전체연결')]:
            for sigma in json.loads((root/'config.json').read_text('utf-8'))['sigmas']:
                base=root/f'work/results/run_{run_id}/{regime}/sigma_{sigma}'
                folder=root/'04_상세결과_표'/f'블러_{sigma:03d}'/ko
                for filename, destination in [('classification.json','분류_결과.json'),('12차_보조평가_불확실성.json','OK_NG_신뢰구간_보조평가.json'),('12차_새로운_프라이버시_수식.json','새로운_프라이버시_수식.json'),('test_predictions.csv','시험사진별_예측.csv'),('validation_predictions.csv','검증사진별_예측.csv')]:
                    copy_newer(base/filename,folder/destination)
                for kind in ('blurred_image','split_feature'):
                    source=root/f'work/reconstruction/run_{run_id}/{regime}/sigma_{sigma}/{kind}'
                    label='블러사진' if kind=='blurred_image' else 'Conv1피처맵'
                    for cls in ('OK','NG'):
                        example=source/'examples'/cls
                        if example.is_dir():
                            for image in example.glob('*.png'):
                                copy_newer(image,root/'02_원본복원_비교'/f'블러_{sigma:03d}'/ko/label/cls/(image.stem+'.png'))
                rep=root/f'대표이미지/블러_{sigma:03d}/{regime}'
                for stage,stageko in [('before_training','학습전'),('best_model','최적학습후')]:
                    for cls in ('OK','NG'):
                        source=rep/stage/cls
                        if source.is_dir():
                            for image in source.glob('*설명포함*.png'):
                                copy_newer(image,root/'01_대표사진과_피처맵'/f'블러_{sigma:03d}'/ko/stageko/cls/image.name)
        summary(root,run_id)
        # Paired inference on identical held-out canonical image IDs, only after both protocols finish.
        try:
            from .paired_comparison import paired
        except ImportError:
            from paired_comparison import paired
        for sigma in json.loads((root/'config.json').read_text('utf-8'))['sigmas']:
            a=root/f'work/results/run_{run_id}/split_trainable/sigma_{sigma}/completion.json'
            b=root/f'work/results/run_{run_id}/full_finetune/sigma_{sigma}/completion.json'
            if a.is_file() and b.is_file():
                paired(root,run_id,sigma,n_boot=1000)
        try:
            try:
                from .metrics_graphs import graph
            except ImportError:
                from metrics_graphs import graph
            graph(root,run_id)
        except (OSError,ImportError,ValueError) as problem:
            print('새 그래프 내보내기 보류:',problem,flush=True)
    # Existing raw images are never duplicated here; link directly via file paths.
    rows=[]
    for name,desc in NAMES:
        rows.append(f'<li><a href="{name}/">{html.escape(desc)}</a> — <code>{name}</code></li>')
    content='''<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>12차 연구 결과 빠른 길찾기</title><style>body{font:16px system-ui;background:#f8fafc;color:#15243b;max-width:900px;margin:4em auto;padding:24px}a{color:#075985}li{margin:1em}code{color:#475569}</style></head><body><h1>12차 연구 · 사진과 결과 위치</h1><p>실제 학습 파일을 보존한 상태에서 보기 편한 사본만 제공합니다. 동작 중에는 갱신될 수 있습니다.</p><ul>'''+''.join(rows)+'''</ul><p>실시간 대시보드: <a href="http://127.0.0.1:18112/">PowerShell에서 실행한 HTML 모니터 열기</a></p><p>학습용 10,000장/강도 실파일은 <code>학습데이터/블러_000, 블러_001 ...</code>의 train, validation, test/OK·NG 폴더에 저장됩니다.</p></body></html>'''
    (root/'00_사진과_결과_바로보기.html').write_text(content,encoding='utf-8')
    return root/'00_사진과_결과_바로보기.html'
if __name__=='__main__':
    print(export(sys.argv[1]))
