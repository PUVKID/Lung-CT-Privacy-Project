"""Stage12 exploratory privacy constructs; no formal privacy guarantee or prior-art claim.

These are transparent, independently defined derived indices. All calculations use the
held-out per-original-image reconstruction records and the selected validation attack.
We do NOT tune weights or thresholds using test outcomes.
"""
from __future__ import annotations
import csv
import math
from pathlib import Path
import numpy as np
from .state import atomic_json, now_kst
from .identity import file_sha256, safe_path

VERSION = 'stage12-multimetric-candidates-v1'

def _unit(value):
    if value is None or not math.isfinite(float(value)):
        return None
    return max(0.,min(1.,float(value)))

def _fraction(x, y):
    return float(x/y) if y is not None and y>0 else None

def _mean(xs):
    return float(np.mean(xs)) if len(xs) else None

def _by_class(root, exposure_summary):
    """For each class, use SAME canonical test records and its selected attack and mean prior."""
    selected=exposure_summary.get('selected_attack')
    files=exposure_summary.get('artifacts',[])
    matches=[a for a in files if Path(a.get('relative_path','')).name == 'test_per_image_metrics.csv']
    if not matches: return {}
    p=safe_path(root,matches[0]['relative_path'])
    if file_sha256(p)!=matches[0]['sha256']:
        raise ValueError('개별 복원 수치 파일이 기록된 SHA와 다릅니다.')
    by={}
    with p.open('r',encoding='utf-8-sig',newline='') as stream:
        for r in csv.DictReader(stream):
            key=(r['class'],r['id'])
            if r['attack'] not in (selected,'mean_prior'): continue
            group=by.setdefault(key,{})
            group[r['attack']]=float(r['mse'])
    output={}
    for cls in ('OK','NG'):
        rows=[r for (kind,_),r in by.items() if kind==cls and selected in r and 'mean_prior' in r]
        m=_mean([r[selected] for r in rows]); base=_mean([r['mean_prior'] for r in rows]); ratio=_fraction(m,base)
        output[cls]={'n':len(rows),'selected_mse':m,'prior_mse':base,'relative_resistance':_unit(ratio)}
    return output

def _safe100(x): return round(100*x,6) if x is not None and math.isfinite(x) else None

def construct_metrics(classification, reconstruction, root, reference_accuracy=None):
    exposures=reconstruction['exposures']
    b=exposures['blurred_image']; f=exposures['split_feature']
    pb=_unit(_fraction(b.get('selected_test_mse'),b.get('prior_test_mse')))
    pf=_unit(_fraction(f.get('selected_test_mse'),f.get('prior_test_mse')))
    prior=f.get('prior_test_mse')
    other_prior=b.get('prior_test_mse')
    if (isinstance(prior,(int,float)) and isinstance(other_prior,(int,float)) and prior>0 and other_prior>0
        and abs(prior-other_prior)>max(1e-10,1e-3*max(prior,other_prior))):
        raise ValueError('블러 사진과 Conv1 피처맵의 평균 영상 기준 오차가 다릅니다. 같은 canonical 시험 표본인지 점검하세요.')
    extra=_fraction(f['selected_test_mse']-b['selected_test_mse'],prior)
    bt=classification['test']['canonical_source'] or classification['test']['generated']
    ba=_unit(bt.get('balanced_accuracy')); ok=_unit(bt.get('ok_accuracy')); ng=_unit(bt.get('ng_accuracy'))
    joint=math.sqrt(pb*pf) if pb is not None and pf is not None else None
    sim=f.get('test_metrics',{}).get('ssim')
    structure=_unit(1.-float(sim)) if sim is not None else None
    classes=_by_class(root,f)
    byclass=[]
    for name in ('OK','NG'):
        q=classes.get(name,{}).get('relative_resistance')
        if q is not None: byclass.append(q)
    fairness=math.sqrt(byclass[0]*byclass[1]) if len(byclass)==2 else None
    worst=[]
    for observation in (b,f):
        base=observation.get('prior_test_mse')
        for name,metric in observation.get('test_all_attacks',{}).items():
            if name=='mean_prior': continue
            value=metric.get('mse')
            ratio=_fraction(value,base)
            if ratio is not None: worst.append(_unit(ratio))
    worst_view=min(pb,pf) if pb is not None and pf is not None else None
    strict_class=min(byclass) if len(byclass)==2 else None
    harmonic=(2*ba*worst_view/(ba+worst_view) if ba+worst_view>0 else 0.) if ba is not None and worst_view is not None else None
    result={
       'version':VERSION,
       'P0_baseline_blurred_0to100':_safe100(pb),
       'P0_baseline_feature_0to100':_safe100(pf),
       'M1_edge_increment_signed':_safe100(extra),
       'M2_joint_exposure_resistance_0to100':_safe100(joint),
       'M3_utility_conditioned_joint_0to100':_safe100(ba*joint if ba is not None and joint is not None else None),
       'M4_class_fair_feature_0to100':_safe100(min(ok,ng)*fairness if ok is not None and ng is not None and fairness is not None else None),
       'M5_structural_nonreconstruction_0to100':_safe100(structure),
       'M6_worst_attack_observed_0to100':_safe100(min(worst) if worst else None),
       'M7_accuracy_preserved_edge_increment_signed':None,
       'M8_worst_exposure_0to100':_safe100(worst_view),
       'M9_worst_class_feature_0to100':_safe100(strict_class),
       'M10_utility_privacy_harmonic_0to100':_safe100(harmonic),
       'class_privacy_relative':classes,
       'canonical_test_balanced_accuracy':ba,
       'canonical_test_ok_accuracy':ok,
       'canonical_test_ng_accuracy':ng,
       'reference_sigma0_balanced_accuracy':reference_accuracy,
       'formulae':{
          'P0':'100 clamp(mean(MSE_selected)/mean(MSE_training_mean_prior),0,1)',
          'M1':'100 (mean(MSE_feature)-mean(MSE_blurred))/mean(MSE_prior) ; signed, NO clipping',
          'M2':'100 sqrt(P_blurred_fraction * P_feature_fraction)',
          'M3':'100 BA_canonical * sqrt(P_blurred_fraction * P_feature_fraction)',
          'M4':'100 min(OK_acc,NG_acc)_canonical * sqrt(P_feature_OK * P_feature_NG)',
          'M5':'100 clamp(1 - SSIM_selected_feature,0,1)',
          'M6':'100 min_{photo,feature; declared attacks except prior} clamp(MSE_attack/MSE_prior,0,1)',
          'M7':'if BA_sigma >= BA_sigma0-0.05 : 100 (MSE_feature-MSE_blur)/MSE_prior * BA_sigma ; else null',
          'M8':'100 * min(privacy_photo_fraction, privacy_feature_fraction)',
          'M9':'100 * min(privacy_feature_OK, privacy_feature_NG)',
          'M10':'100 * harmonic_mean(BA_canonical, min(photo_privacy,feature_privacy))',
       },
       'notes':['탐색용 제안 지표; 수학적 신규성·임상 효용·안전성 미검증.',
                'M6은 시험셋 공격 후보의 최솟값으로 정한 관찰적 위험 하한이며 모델 선택에는 사용하지 않음.',
                'M3/M4는 분류 품질과 복원 난이도의 사전 지정 결합값일 뿐 확률적 개인정보 보호 보장이 아님.',
                'M1은 음수 가능: 피처맵이 블러 사진보다 이 공격에서 더 쉽게 복원됨.',
                'M8은 사진이나 피처맵 중 한 종류가 노출되는 두 시나리오의 보수적 요약이며 두 입력을 동시에 얻은 공격자의 보장은 아님.',
                '가능하면 환자 독립 분리와 외부 자료로 별도 검증 필요.']}
    if reference_accuracy is not None and ba is not None and extra is not None and ba >= reference_accuracy-.05:
        result['M7_accuracy_preserved_edge_increment_signed']=_safe100(extra*ba)
    return result

def write_condition_metrics(root, run_id, sigma, regime, classification, reconstruction, reference_accuracy=None):
    root=Path(root).resolve()
    scores=construct_metrics(classification,reconstruction,root,reference_accuracy)
    path=safe_path(root,f'work/results/run_{run_id}/{regime}/sigma_{sigma}/12차_새로운_프라이버시_수식.json')
    atomic_json(path,{'run_id':run_id,'sigma':sigma,'regime':regime,'scores':scores,'created_at':now_kst()})
    return scores, {'relative_path':path.relative_to(root).as_posix(),'sha256':file_sha256(path)}
