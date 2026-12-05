"""Stage12 additional figures: empirical results only, 300dpi. No fabricated data."""
from __future__ import annotations
import csv,json,sys
from pathlib import Path

def load(path):
    try:return json.loads(Path(path).read_text(encoding='utf-8-sig'))
    except (OSError,ValueError):return None

def graph(root,run_id=None):
    root=Path(root).resolve()
    cfg=load(root/'config.json') or {}
    state=load(root/'work/runtime/status.json') or {}
    run_id=run_id or state.get('run_id')
    if not run_id:return 0
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    fonts={font.name for font in font_manager.fontManager.ttflist}
    plt.rcParams['font.family'] = 'NanumGothic' if 'NanumGothic' in fonts else ('Malgun Gothic' if 'Malgun Gothic' in fonts else 'DejaVu Sans')
    plt.rcParams['axes.unicode_minus']=False
    plt.rcParams['figure.facecolor']='white'
    destination=root/'03_논문용_그래프';destination.mkdir(parents=True,exist_ok=True)
    rows=[];curves={}
    for regime in cfg.get('regimes',[]):
        for sigma in cfg.get('sigmas',[]):
            base=root/f'work/results/run_{run_id}/{regime}/sigma_{sigma}'
            classified=load(base/'classification.json')
            scores=load(base/'12차_새로운_프라이버시_수식.json')
            if classified:
                m=classified['test']['canonical_source'] or classified['test']['generated']
                row={'sigma':sigma,'regime':regime,'test_accuracy':m.get('accuracy'),'ok_accuracy':m.get('ok_accuracy'),
                     'ng_accuracy':m.get('ng_accuracy'),'balanced_accuracy':m.get('balanced_accuracy'),'auc':m.get('auc')}
                for name,value in (scores or {}).get('scores',{}).items():
                    if name.startswith(('M','P0')) and isinstance(value,(float,int)) and not isinstance(value,bool):row[name]=value
                rows.append(row)
                trace=load(root/f'work/checkpoints/run_{run_id}/{regime}/sigma_{sigma}/history.json')
                if isinstance(trace,list) and trace:curves[(regime,sigma)]=trace
    if not rows:return 0
    fields=list(dict.fromkeys(k for row in rows for k in row))
    with (destination/'실제_분류와_새수식_종합.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows)
    schemes={'P0_baseline_blurred_0to100':'P0 사진 복원 저항',
             'P0_baseline_feature_0to100':'P0 피처 복원 저항',
             'test_accuracy':'시험 정확도','ok_accuracy':'시험 OK 정확도','ng_accuracy':'시험 NG 정확도',
             'balanced_accuracy':'시험 균형 정확도','auc':'ROC AUC',
             'M1_edge_increment_signed':'M1 피처 추가 보호 이득(부호 있음)',
             'M2_joint_exposure_resistance_0to100':'M2 두 노출 보호',
             'M3_utility_conditioned_joint_0to100':'M3 정확도 조건 결합',
             'M4_class_fair_feature_0to100':'M4 클래스 균형 보호',
             'M5_structural_nonreconstruction_0to100':'M5 구조 기반 보호',
             'M6_worst_attack_observed_0to100':'M6 최강 공격 관측',
             'M7_accuracy_preserved_edge_increment_signed':'M7 정확도 유지형 추가 보호',
             'M8_worst_exposure_0to100':'M8 두 노출 중 취약한 쪽',
             'M9_worst_class_feature_0to100':'M9 클래스 중 가장 취약한 피처 보호',
             'M10_utility_privacy_harmonic_0to100':'M10 분류·보호 조화평균'}
    count=0
    for field,caption in schemes.items():
        fig,ax=plt.subplots(figsize=(13,7))
        presented=False
        for regime in cfg['regimes']:
            chosen=sorted((r for r in rows if r['regime']==regime and r.get(field) is not None),key=lambda r:r['sigma'])
            if not chosen:continue
            points=[float(r[field])*(100 if field in ('test_accuracy','ok_accuracy','ng_accuracy','balanced_accuracy') else 1) for r in chosen]
            ax.plot([r['sigma'] for r in chosen],points,marker='o',linewidth=2,label='Conv1 분할' if regime=='split_trainable' else '전체 연결')
            presented=True
        if not presented:plt.close(fig);continue
        ax.set_xlabel('블러 강도 σ',fontsize=22,fontweight='bold');ax.set_ylabel(caption,fontsize=22,fontweight='bold')
        ax.grid(alpha=.25);ax.tick_params(labelsize=13);ax.legend(fontsize=15)
        ax.set_xticks(cfg['sigmas']);ax.tick_params(axis='x',rotation=60)
        fig.tight_layout()
        for extension in ('png','pdf','svg'):
            fig.savefig(destination/(field+'.'+extension),dpi=300,bbox_inches='tight',facecolor='white')
        plt.close(fig);count+=1
    # Per-epoch accuracy (train and validation, OK/NG): preserve every actual epoch.
    for (regime,sigma),hist in curves.items():
        fig,ax=plt.subplots(figsize=(13,7))
        for key,label in [('train_accuracy','학습 전체'),('val_accuracy','검증 전체'),
                          ('val_ok_accuracy','검증 OK'),('val_ng_accuracy','검증 NG')]:
            pts=[(row['epoch'],row[key]*100) for row in hist if row.get(key) is not None]
            if pts:ax.plot([a for a,b in pts],[b for a,b in pts],label=label)
        ax.set_xlabel('에폭',fontsize=22,fontweight='bold');ax.set_ylabel('정확도 (%)',fontsize=22,fontweight='bold')
        ax.grid(alpha=.25);ax.tick_params(labelsize=13);ax.legend(fontsize=15)
        fig.tight_layout();folder=destination/f'블러_{sigma:03d}'/regime;folder.mkdir(parents=True,exist_ok=True)
        for ext in ('png','pdf','svg'):fig.savefig(folder/('에폭별_OK_NG_정확도.'+ext),dpi=300,bbox_inches='tight',facecolor='white')
        plt.close(fig)
    return count
if __name__=='__main__':
    print('새 지표 그래프 생성:',graph(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None))
