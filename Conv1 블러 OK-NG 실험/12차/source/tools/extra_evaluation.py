"""Held-out and grouped uncertainty, validation-only threshold/calibration.

Results are SECONDARY: original 0.5-threshold/validation-selected model is untouched.
Canonical means one unaugmented image per original source, NOT one per patient.
"""
from __future__ import annotations
import csv,json,math,os,sys
from pathlib import Path
import numpy as np
PROJECT=Path(__file__).resolve().parents[1]
if str(PROJECT) not in sys.path:sys.path.insert(0,str(PROJECT))
from src.identity import file_sha256,safe_path
from src.state import atomic_json,now_kst


def load_predictions(path):
    with Path(path).open('r',encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
    if not rows:raise ValueError('예측 CSV가 비어 있습니다.')
    if len({r['id'] for r in rows})!=len(rows):raise ValueError('예측 CSV에 중복 사진 ID가 있습니다.')
    labels=np.array([int(r['label']) for r in rows]);scores=np.array([float(r['logit']) for r in rows])
    if not set(labels).issubset({0,1}) or not np.isfinite(scores).all():raise ValueError('예측 레이블/로짓 불량')
    return rows,labels,scores


def sigmoid(x):
    x=np.clip(np.asarray(x,dtype=np.float64),-50,50)
    return 1/(1+np.exp(-x))


def summary(y,score,threshold=.5,temperature=1.):
    prob=sigmoid(np.asarray(score)/temperature); pred=prob>=threshold
    y=np.asarray(y,dtype=np.int64)
    ok=int((y==0).sum()); ng=int((y==1).sum());tn=int(((y==0)&(~pred)).sum());tp=int(((y==1)&pred).sum())
    fp=ok-tn;fn=ng-tp
    return {'n':int(len(y)),'accuracy':float((pred==y).mean()),
            'ok_accuracy':tn/ok if ok else None,'ng_accuracy':tp/ng if ng else None,
            'balanced_accuracy':(tn/ok+tp/ng)/2 if ok and ng else None,
            'tn':tn,'fp':fp,'fn':fn,'tp':tp,'threshold':float(threshold),'temperature':float(temperature),
            'brier':float(np.mean((prob-y)**2)),
            'nll':float(np.mean(np.logaddexp(0,np.asarray(score)/temperature)-y*np.asarray(score)/temperature))}


def wilson(successes,total,z=1.959963984540054):
    if total<=0:return None
    p=successes/total;denom=1+z*z/total
    center=(p+z*z/(2*total))/denom
    half=z*math.sqrt(p*(1-p)/total+z*z/(4*total*total))/denom
    return [0.0 if successes==0 else float(max(0,center-half)),
            1.0 if successes==total else float(min(1,center+half))]


def optimize_temperature(y,logits):
    temperatures=np.geomspace(.25,4.0,81)
    loss=lambda t:float(np.mean(np.logaddexp(0,logits/t)-y*logits/t))
    return float(min(temperatures,key=lambda t:(loss(t),abs(float(t)-1))))


def optimize_threshold(y,logits):
    candidates=np.linspace(.1,.9,81)
    p=sigmoid(logits)
    positives=y==1;negatives=~positives
    if not positives.any() or not negatives.any():return .5
    def ba(th):
        predicted=p>=th
        return .5*(np.mean(predicted[positives])+np.mean(~predicted[negatives]))
    return float(min(candidates,key=lambda th:(-ba(th),abs(float(th)-.5))))


def group_bootstrap(rows,y,score,n_boot=1000,seed=22026):
    """Group-resampled CI; not patient-level (patient identifier missing)."""
    groups={}
    for i,row in enumerate(rows):groups.setdefault(row.get('source_group') or row['source_id'],[]).append(i)
    names=list(sorted(groups));rng=np.random.default_rng(seed)
    if len(names)<2:return None
    accum={'accuracy':[],'ok_accuracy':[],'ng_accuracy':[],'balanced_accuracy':[]}
    for _ in range(int(n_boot)):
        choice=rng.integers(0,len(names),size=len(names));idx=[i for j in choice for i in groups[names[j]]]
        s=summary(y[idx],score[idx]);
        for key in accum:
            if s[key] is not None:accum[key].append(s[key])
    return {key:([float(x) for x in np.quantile(vals,[.025,.975])] if len(vals)>=.8*n_boot else None)
            for key,vals in accum.items()}


def evaluate(root,run_id,sigma,regime,n_boot=1000):
    root=Path(root).resolve()
    folder=safe_path(root,f'work/results/run_{run_id}/{regime}/sigma_{sigma}')
    classification=json.loads((folder/'classification.json').read_text('utf-8-sig'))
    if any(classification.get(k)!=v for k,v in {'run_id':run_id,'sigma':sigma,'regime':regime}.items()):
        raise ValueError('현재 실험이 아닌 분류 결과는 분석하지 않습니다.')
    files={Path(item['relative_path']).name:item for item in classification['prediction_files']}
    for key in ('validation_predictions.csv','test_predictions.csv'):
        item=files[key];path=safe_path(root,item['relative_path'])
        if file_sha256(path)!=item['sha256']:raise ValueError('예측 CSV의 SHA가 맞지 않습니다: '+key)
    val,v_y,v_z=load_predictions(safe_path(root,files['validation_predictions.csv']['relative_path']))
    test,t_y,t_z=load_predictions(safe_path(root,files['test_predictions.csv']['relative_path']))
    temp=optimize_temperature(v_y,v_z)
    threshold=optimize_threshold(v_y,v_z)
    canonical_idx=[i for i,r in enumerate(test) if str(r.get('canonical','')).strip().lower() in ('true','1','yes')]
    if not canonical_idx:raise ValueError('원본당 대표 시험 사진이 없습니다.')
    output={'run_id':run_id,'sigma':sigma,'regime':regime,'created_at':now_kst(),'n_boot':n_boot,
            'validation_only':{'temperature':temp,'threshold':threshold,'n':len(val)},
            'generated':{},'canonical_source':{},
            'remarks':['모델 선택·가중치 변경 없음. 검증에서만 임계값/온도를 선택함.',
                       '시험 데이터는 최종 보고서 평가에만 사용함.',
                       'Bootstrap 군집은 원본/유사 영상 계보이며 환자 단위가 아님.',
                       '임계값 조정은 보조 결과: 본 실험의 0.5 기준값을 대체하지 않음.']}
    for name,indices in [('generated',list(range(len(test)))),('canonical_source',canonical_idx)]:
        rr=[test[i] for i in indices];y=t_y[indices];z=t_z[indices]
        baseline=summary(y,z); b=group_bootstrap(rr,y,z,n_boot=n_boot,seed=22026+int(sigma))
        output[name]={'primary_threshold_0_5':baseline,
                      'ok_wilson_95':wilson(baseline['tn'],baseline['tn']+baseline['fp']),
                      'ng_wilson_95':wilson(baseline['tp'],baseline['tp']+baseline['fn']),
                      'source_lineage_bootstrap_95':b,
                      'validation_threshold_secondary':summary(y,z,threshold=threshold),
                      'temperature_secondary':summary(y,z,temperature=temp)}
    path=folder/'12차_보조평가_불확실성.json'
    atomic_json(path,output)
    return {'relative_path':path.relative_to(root).as_posix(),'sha256':file_sha256(path)}

if __name__=='__main__':
    if len(sys.argv)!=5:raise SystemExit('usage: extra_evaluation.py ROOT RUNID SIGMA REGIME')
    print(evaluate(sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4]))
