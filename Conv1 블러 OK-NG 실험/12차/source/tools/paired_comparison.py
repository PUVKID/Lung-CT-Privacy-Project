"""Same sigma, same canonical source IDs: paired split-vs-full difference.

This is the ONLY legitimate split/full architectural contrast in this package.
The older 3-class notebook is an unmatched historical reference, never included here.
"""
from __future__ import annotations
import csv,json,math,sys
from pathlib import Path
import numpy as np
PROJECT=Path(__file__).resolve().parents[1]
if str(PROJECT) not in sys.path:sys.path.insert(0,str(PROJECT))
from src.identity import file_sha256,safe_path
from src.state import atomic_json,now_kst


def load(root,run_id,sigma,regime):
    folder=safe_path(root,f'work/results/run_{run_id}/{regime}/sigma_{sigma}')
    klass=json.loads((folder/'classification.json').read_text('utf-8-sig'))
    if (klass.get('run_id'),klass.get('sigma'),klass.get('regime'))!=(run_id,sigma,regime):
        raise ValueError('다른 실험 조건의 예측은 비교하지 않습니다.')
    entry=next((f for f in klass['prediction_files'] if Path(f['relative_path']).name=='test_predictions.csv'),None)
    if entry is None:raise ValueError('시험 예측 CSV가 없습니다.')
    filename=safe_path(root,entry['relative_path'])
    if file_sha256(filename)!=entry['sha256']:raise ValueError('시험 예측 CSV 변경됨')
    with filename.open('r',encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
    result={}
    for r in rows:
        if str(r.get('canonical','')).lower() not in ('true','1','yes'):continue
        if r['id'] in result:raise ValueError('중복 canonical ID')
        result[r['id']]=r
    if not result:raise ValueError('Canonical 시험 결과가 없습니다.')
    return result


def exact_mcnemar(b,c):
    n=b+c
    if n==0:return 1.0
    # Two-sided exact binomial test, n typically a few dozen canonical images.
    from scipy.stats import binomtest
    return float(binomtest(min(b,c),n,p=.5,alternative='two-sided').pvalue)


def paired(root,run_id,sigma,n_boot=1000,seed=12345):
    root=Path(root).resolve()
    a=load(root,run_id,sigma,'split_trainable')
    b=load(root,run_id,sigma,'full_finetune')
    if set(a)!=set(b):raise ValueError('두 방식의 canonical 시험 사진이 서로 다릅니다.')
    ids=sorted(a)
    for k in ids:
        for field in ('label','source_id','source_group','source_class'):
            if a[k][field]!=b[k][field]:raise ValueError('동일 표본/라벨 조건이 아닙니다: '+k+' / '+field)
    labels=np.array([int(a[k]['label']) for k in ids])
    ca=np.array([int(a[k]['predicted'])==int(a[k]['label']) for k in ids],dtype=bool)
    cb=np.array([int(b[k]['predicted'])==int(b[k]['label']) for k in ids],dtype=bool)
    groups={}
    for i,k in enumerate(ids):groups.setdefault(a[k].get('source_group') or a[k]['source_id'],[]).append(i)
    keys=sorted(groups);rng=np.random.default_rng(seed+sigma)
    def scores(ind):
        aa=ca[ind];bb=cb[ind];yy=labels[ind];result={}
        for name,mask in [('all',np.ones(len(ind),dtype=bool)),('OK',yy==0),('NG',yy==1)]:
            result[name]=float(aa[mask].mean()-bb[mask].mean()) if mask.any() else None
        return result
    indexes=np.arange(len(ids));delta=scores(indexes)
    b_only=int((ca&~cb).sum());c_only=int((~ca&cb).sum())
    samples={key:[] for key in ('all','OK','NG')}
    if len(keys)>=2:
        for _ in range(n_boot):
            chosen=rng.integers(0,len(keys),len(keys))
            idx=[i for j in chosen for i in groups[keys[j]]]
            for name,value in scores(idx).items():
                if value is not None:samples[name].append(value)
    ci={name:([float(x) for x in np.quantile(values,[.025,.975])] if len(values)>=.8*n_boot else None) for name,values in samples.items()}
    out={'run_id':run_id,'sigma':sigma,'created_at':now_kst(),'canonical_n':len(ids),
         'delta_split_minus_full':delta,'source_group_bootstrap_95':ci,
         'discordant_split_only_correct':b_only,'discordant_full_only_correct':c_only,
         'mcnemar_exact_two_sided_p':exact_mcnemar(b_only,c_only),
         'warnings':['2개 모델은 동일 canonical 시험 사진을 쓴 짝지은 비교입니다.',
                     '20강도 반복 비교는 다중검정 보정 전이므로 단일 p값을 논문의 확증적 결론으로 사용하지 마세요.',
                     '원본 그룹 bootstrap이며 환자 독립성을 보증하지 않습니다.']}
    path=safe_path(root,f'04_상세결과_표/블러_{sigma:03d}/12차_분할대전체연결_짝비교.json')
    atomic_json(path,out)
    return {'relative_path':path.relative_to(root).as_posix(),'sha256':file_sha256(path)}

if __name__=='__main__':
    if len(sys.argv)!=4:raise SystemExit('usage: paired_comparison.py ROOT RUNID SIGMA')
    print(paired(sys.argv[1],sys.argv[2],int(sys.argv[3])))
