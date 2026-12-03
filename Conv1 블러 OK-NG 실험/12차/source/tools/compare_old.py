"""Fairly label former-3-class binary re-score and stage12 actual measurements; NO model performance inference."""
from __future__ import annotations
import csv,json,math,sys
from pathlib import Path

def source_relabel(matrix):
    # source labels are [Benign, Malignant, Normal], OK={Benign,Normal}, NG={Malignant}
    c=matrix
    if len(c)!=3 or any(len(row)!=3 for row in c): raise ValueError('3x3 혼동행렬이 아닙니다.')
    tn=sum(c[i][j] for i in (0,2) for j in (0,2)); fp=sum(c[i][1] for i in (0,2))
    fn=c[1][0]+c[1][2];tp=c[1][1]
    a=tn+fp; b=tp+fn
    return dict(legacy_binary_accuracy=(tn+tp)/(a+b),legacy_ok_accuracy=tn/a if a else None,
                legacy_ng_accuracy=tp/b if b else None,legacy_n=a+b)

def summary(root,run_id=None):
    root=Path(root)
    reference=json.loads((root/'assets/이전_ResNet50_3분류_실측.json').read_text('utf-8'))
    if run_id is None:
        state=root/'work/runtime/status.json'
        run_id=json.loads(state.read_text('utf-8')).get('run_id') if state.is_file() else None
    out=[]
    for sig in sorted(map(int,reference)):
        old=reference[str(sig)]
        base={"sigma":sig,'legacy_3class_accuracy':old['acc'],**source_relabel(old['cm'])}
        for regime in ('split_trainable','full_finetune'):
            row={'regime':regime,**base,'stage12_accuracy':None,'stage12_ok_accuracy':None,
                 'stage12_ng_accuracy':None,'stage12_canonical_accuracy':None,
                 'delta_vs_legacy_binary':None,'comparison_warning':'3-class->binary relabel vs independently trained 2-class; NOT matched methodology'}
            target=root/f'work/results/run_{run_id}/{regime}/sigma_{sig}/classification.json'
            if target.is_file():
                measured=json.loads(target.read_text('utf-8'))
                if measured.get('sigma')==sig and measured.get('regime')==regime and measured.get('run_id')==run_id:
                    gen=measured['test']['generated']; canon=measured['test']['canonical_source'] or {}
                    row.update(stage12_accuracy=gen.get('accuracy'),stage12_ok_accuracy=gen.get('ok_accuracy'),
                               stage12_ng_accuracy=gen.get('ng_accuracy'),stage12_canonical_accuracy=canon.get('accuracy'))
                    row['delta_vs_legacy_binary']=gen['accuracy']-row['legacy_binary_accuracy']
            out.append(row)
    dest=root/'04_상세결과_표/이전3분류와_12차_정확도_비교.csv'
    dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(out[0])); w.writeheader();w.writerows(out)
    return dest
if __name__=='__main__':
    print(summary(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None))
