"""현재 설치의 실제 완료 결과에서 논문 그래프를 저장합니다. 학습은 제어하지 않습니다."""
import argparse
import json
from pathlib import Path
import sys

PROJECT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PROJECT))
from src.identity import read_config,get_run_id
from src.reporting import generate_condition_reports,generate_summary_reports


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',default=str(PROJECT))
    args=parser.parse_args(argv)
    root=Path(args.root).resolve()
    config=read_config(root,verify=True); run_id=get_run_id(root,config)
    completed=0
    for sigma in config['sigmas']:
        for regime in config['regimes']:
            path=root/f'work/results/run_{run_id}/{regime}/sigma_{sigma}/classification.json'
            if not path.is_file():continue
            if not (path.parent.parent/f'sigma_{sigma}_reconstruction.json').is_file():
                print(f'조건 그래프 대기: σ={sigma} · {regime} · 복원 평가 진행 중',flush=True)
                continue
            generate_condition_reports(root,run_id,sigma,regime)
            completed+=1
            print(f'그래프 확인/저장: σ={sigma} · {regime}',flush=True)
    result=generate_summary_reports(root,run_id)
    print(json.dumps({'run_id':run_id,'measured_conditions':completed,
                      'summary_manifest':result['manifest'],'message':'완료 측정값만 표시 · 미완료 조건은 추정하지 않음'},ensure_ascii=False),flush=True)
    return 0


if __name__=='__main__':raise SystemExit(main())
