"""사용자 paper_figures_resnet50.ipynb의 서식, 현재 실행의 실제 측정값만 사용."""
from __future__ import annotations

import csv
import json
import math
import os
from pathlib import Path
import re
from contextlib import contextmanager

from .identity import PROTOCOL, SIGMAS, REGIMES, read_config, get_run_id, safe_path, file_sha256
from .state import atomic_json
from .checkpoint_io import _unique_stage, replace_with_retry

STYLE = {"source":"paper_figures_resnet50.ipynb", "axis_label_size":25, "tick_size":14,
         "legend_size":19, "value_label_size":17, "privacy_label_size":25,
         "weight":"bold", "background":"white", "foreground":"#222222", "grid":"#d9d9d9",
         "dpi":300, "formats":["png","pdf","svg"], "fallback_result_values":False}
REGIME_LABELS={"split_trainable":"Split Conv1", "full_finetune":"Full network"}
EXPOSURES={"blurred_image":"Blurred image", "split_feature":"Conv1 feature"}


def finite(value):
    return isinstance(value,(int,float)) and not isinstance(value,bool) and math.isfinite(value)


def _load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def _artifact(root,path):
    return {"relative_path":Path(path).relative_to(root).as_posix(),"sha256":file_sha256(path)}


def _context(root,run_id):
    root=Path(root).resolve()
    config=read_config(root,verify=True)
    if not re.fullmatch(r"[0-9a-f]{16}",str(run_id)) or get_run_id(root,config)!=run_id:
        raise ValueError("그래프 실행 ID가 현재 코드·설정과 다릅니다.")
    return root,config


@contextmanager
def _style(run_id):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.font_manager as fm
    import matplotlib.pyplot as plt
    paths=[Path(os.environ.get('LOCALAPPDATA',str(Path.home() / 'AppData/Local'))) / 'Microsoft/Windows/Fonts'/name
           for name in ["NanumGothic.ttf","NanumGothicBold.ttf"]]
    if os.environ.get("LOCALAPPDATA"):
        paths += [Path(os.environ["LOCALAPPDATA"])/"Microsoft/Windows/Fonts"/name
                  for name in ["NanumGothic.ttf","NanumGothicBold.ttf"]]
    paths += [Path(os.environ.get("SystemRoot","C:/Windows"))/"Fonts"/name for name in ["malgun.ttf","malgunbd.ttf"]]
    for path in paths:
        if path.is_file(): fm.fontManager.addfont(str(path))
    names={font.name for font in fm.fontManager.ttflist}
    font=next((name for name in ["NanumGothic","Malgun Gothic","Noto Sans CJK KR","DejaVu Sans"] if name in names),"DejaVu Sans")
    settings={"font.family":"sans-serif","font.sans-serif":[font,"DejaVu Sans"],"axes.unicode_minus":False,
              "figure.facecolor":"white","axes.facecolor":"white","savefig.facecolor":"white",
              "axes.edgecolor":"#222222","axes.labelcolor":"#222222","axes.labelsize":25,
              "axes.labelweight":"bold","xtick.color":"#222222","ytick.color":"#222222",
              "xtick.labelsize":14,"ytick.labelsize":14,"text.color":"#222222",
              "grid.color":"#d9d9d9","grid.linestyle":"-","grid.alpha":.8,
              "legend.facecolor":"white","legend.edgecolor":"#bbbbbb","legend.labelcolor":"#222222",
              "legend.fontsize":19,"pdf.fonttype":42,"ps.fonttype":42,"svg.fonttype":"none","svg.hashsalt":run_id}
    with matplotlib.rc_context(settings):
        yield plt,font


def _axes(ax,xlabel,ylabel,*,legend=False,grid="y"):
    ax.set_xlabel(xlabel,fontsize=25,fontweight="bold")
    ax.set_ylabel(ylabel,fontsize=25,fontweight="bold")
    ax.grid(axis=grid,zorder=0); ax.set_axisbelow(True)
    ax.tick_params(labelsize=14)
    for label in [*ax.get_xticklabels(),*ax.get_yticklabels()]: label.set_fontweight("bold")
    for spine in ax.spines.values(): spine.set_color("#222222"); spine.set_linewidth(.9)
    if legend:
        box=ax.legend(frameon=True,fontsize=19)
        for text in box.get_texts(): text.set_fontweight("bold")


def _save(root,directory,name,fig,artifacts,stop_check=None):
    if stop_check: stop_check()
    directory=safe_path(root,directory); directory.mkdir(parents=True,exist_ok=True)
    try:
        fig.tight_layout()
        for extension in STYLE["formats"]:
            path=directory/(name+"."+extension); temporary=_unique_stage(path)
            metadata={"CreationDate":None,"ModDate":None} if extension=="pdf" else {"Date":None} if extension=="svg" else {}
            try:
                fig.savefig(temporary,format=extension,dpi=300,bbox_inches="tight",facecolor="white",metadata=metadata)
                replace_with_retry(temporary,path,timeout=12.0)
            finally:
                try: temporary.unlink(missing_ok=True)
                except OSError: pass
            artifacts.append(_artifact(root,path))
    finally:
        import matplotlib.pyplot as plt
        plt.close(fig)


def _bar(plt,labels,values,ylabel,*,percentage=False,privacy=False,infinite=None):
    import numpy as np
    fig,ax=plt.subplots(figsize=(max(11,len(labels)*1.5),5.6))
    present=[v for v in values if finite(v)]
    lo=min(present) if present else 0; hi=max(present) if present else 1
    for index,value in enumerate(values):
        if not finite(value): continue
        color=plt.get_cmap("RdYlGn")(.6 if hi==lo else .15+.75*(value-lo)/(hi-lo))
        ax.bar(index,value,color=color,width=.62,zorder=3)
        label=f"{value:.2f}"+("%" if percentage else "")
        ax.annotate(label,(index,value),xytext=(0,7),textcoords="offset points",ha="center",va="bottom",
                    fontsize=25 if privacy else 17,fontweight="bold",color="#1a1a1a")
    ax.set_xticks(np.arange(len(labels)),labels)
    if percentage or privacy: ax.set_ylim(0,115)
    elif present:
        low=min(0,lo*1.15); high=max(1e-12,hi*1.22)
        if hi==lo==0: high=1
        ax.set_ylim(low,high)
    else: ax.set_ylim(0,1)
    for index,value in enumerate(values):
        if not finite(value):
            ax.text(index,.9,"∞" if infinite and infinite[index] else "N/A",transform=ax.get_xaxis_transform(),
                    ha="center",fontsize=17,fontweight="bold")
    _axes(ax,"Observation" if len(labels)<=2 else "Metric",ylabel)
    if len(labels)>4: plt.setp(ax.get_xticklabels(),rotation=25,ha="right")
    return fig


def _classification(root,config,run_id,sigma,regime):
    path=safe_path(root,f"work/results/run_{run_id}/{regime}/sigma_{sigma}/classification.json")
    if not path.is_file(): return None,None
    value=_load(path)
    expected={"protocol":PROTOCOL,"experiment_instance_id":config["experiment_instance_id"],
              "run_id":run_id,"sigma":sigma,"regime":regime}
    if any(value.get(key)!=item for key,item in expected.items()):
        raise ValueError("그래프 분류 결과의 실험 식별자가 다릅니다: "+str(path))
    return value,path


def _reconstruction(root,run_id,sigma,regime):
    path=safe_path(root,f"work/results/run_{run_id}/{regime}/sigma_{sigma}_reconstruction.json")
    if not path.is_file(): return None,None
    value=_load(path); identity=value.get("binding") or {}
    if not value.get("complete") or any(identity.get(k)!=v for k,v in {"run_id":run_id,"sigma":sigma,"regime":regime}.items()):
        raise ValueError("그래프 복원 결과가 현재 완료 조건과 다릅니다.")
    return value,path


def _predictions(root,result,sigma,regime):
    path=safe_path(root,f"work/results/run_{result['run_id']}/{regime}/sigma_{sigma}/test_predictions.csv")
    expected=next((item for item in result.get("prediction_files",[]) if item.get("relative_path")==path.relative_to(root).as_posix()),None)
    if expected is None or file_sha256(path)!=expected.get("sha256"):
        raise ValueError("그래프의 실제 시험 예측 CSV가 분류 결과의 지문과 다릅니다.")
    with path.open(encoding="utf-8-sig",newline="") as stream: rows=list(csv.DictReader(stream))
    for row in rows:
        if (row.get("run_id")!=result["run_id"] or row.get("regime")!=regime or int(row.get("sigma",-1))!=sigma
                or row.get("data_manifest_sha256")!=result.get("data_manifest_sha256")):
            raise ValueError("다른 조건의 예측으로 그래프를 만들 수 없습니다.")
        row["label"]=int(row["label"]); row["logit"]=float(row["logit"]); row["ng_probability"]=float(row["ng_probability"])
        if row["label"] not in {0,1} or not finite(row["logit"]) or not 0<=row["ng_probability"]<=1:
            raise ValueError("예측 CSV의 수치가 유효하지 않습니다.")
    if len(rows)!=result["test"]["generated"]["n_images"]: raise ValueError("예측 수와 시험 표본 수가 다릅니다.")
    return rows,path


def generate_condition_reports(root,run_id,sigma,regime,*,stop_check=None):
    root,config=_context(root,run_id)
    if sigma not in config["sigmas"] or regime not in config["regimes"]: raise ValueError("그래프 조건이 현재 실험에 없습니다.")
    result,result_path=_classification(root,config,run_id,sigma,regime)
    if result is None: raise FileNotFoundError("분류가 완료된 실제 결과가 없습니다.")
    reconstruction,recon_path=_reconstruction(root,run_id,sigma,regime)
    if reconstruction is None:
        raise FileNotFoundError("조건 그래프는 해당 조건의 분류·복원 평가가 모두 끝난 뒤 생성합니다.")
    history_path=safe_path(root,f"work/checkpoints/run_{run_id}/{regime}/sigma_{sigma}/history.json")
    history=_load(history_path)
    if not isinstance(history,list) or not history or len(history)!=result["epochs_ran"]:
        raise ValueError("학습 이력과 실제 완료 에폭이 다릅니다.")
    predictions,prediction_path=_predictions(root,result,sigma,regime)
    directory=root/f"학습데이터/블러_{sigma:03d}/그래프/{regime}"
    artifacts=[]; source_paths=[result_path,history_path,prediction_path]+([recon_path] if recon_path else [])
    source_artifacts=[_artifact(root,p) for p in source_paths]
    previous=directory/"graphs_manifest.json"
    if previous.exists():
        old=_load(previous)
        valid_identity = (old.get("run_id")==run_id and old.get("sigma")==sigma and old.get("regime")==regime
                and old.get("sources")==source_artifacts
                and all(old.get("style",{}).get(key)==value for key,value in STYLE.items()))
        if not valid_identity:
            raise ValueError("기존 그래프의 실행·스타일·측정 원본이 달라 임의로 덮어쓰지 않습니다.")
        if not old.get("artifacts") or not all(safe_path(root,a["relative_path"]).is_file() and file_sha256(safe_path(root,a["relative_path"]))==a["sha256"]
                                               for a in old["artifacts"]):
            raise ValueError("기존 그래프의 파일 지문이 다릅니다. 완료 증거를 임의 재작성하지 않습니다.")
        return {**old,"manifest":_artifact(root,previous)}
    skipped=[]
    with _style(run_id) as (plt,font):
        import numpy as np
        from sklearn.metrics import roc_curve,precision_recall_curve,confusion_matrix
        save=lambda name,fig:_save(root,directory,name,fig,artifacts,stop_check)
        epochs=[r["epoch"] for r in history]
        for name,keys,ylabel,multiplier in [
            ("01_loss",["train_loss","val_loss"],"Loss",1),
            ("02_accuracy",["train_accuracy","val_accuracy"],"Accuracy (%)",100)]:
            fig,ax=plt.subplots(figsize=(12,5.6))
            for key,label,color in zip(keys,["Train (online)","Validation"],["#268bd2","#e05a5a"]):
                values=[r.get(key) for r in history]
                if not all(finite(v) for v in values): raise ValueError("학습 곡선에 누락/비유한 수치가 있습니다.")
                ax.plot(epochs,[v*multiplier for v in values],linewidth=2,label=label,color=color)
            ax.axvline(result["best_epoch"],color="#2f9e8f",linestyle="--",label="Selected epoch")
            from matplotlib.ticker import MaxNLocator
            ax.xaxis.set_major_locator(MaxNLocator(integer=True))
            if multiplier==100: ax.set_ylim(0,105)
            _axes(ax,"Epoch",ylabel,legend=True); save(name,fig)
        fig,ax=plt.subplots(figsize=(11,5.6))
        gaps=[100*(r["train_accuracy"]-r["val_accuracy"]) for r in history]
        ax.plot(epochs,gaps,color="#8156a3",linewidth=2); ax.axhline(0,color="#888888",linestyle=":")
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        _axes(ax,"Epoch","Train − validation (pp)"); save("03_generalization_gap",fig)
        labels=[r["label"] for r in predictions]; logits=[r["logit"] for r in predictions]
        observed=confusion_matrix(labels,np.asarray(logits)>=0,labels=[0,1]).tolist()
        if observed!=result["test"]["generated"]["confusion_matrix"]:
            raise ValueError("예측 CSV와 실제 혼동행렬이 다릅니다.")
        if len(set(labels))==2:
            fpr,tpr,_=roc_curve(labels,logits); precision,recall,_=precision_recall_curve(labels,logits)
            for name,x,y,xlabel,ylabel,label in [
                ("04_roc",fpr,tpr,"False positive rate","True positive rate",f"AUC = {result['test']['generated']['auc']:.4f}"),
                ("05_precision_recall",recall,precision,"Recall (NG)","Precision (NG)",f"AP = {result['test']['generated']['pr_auc']:.4f}")]:
                fig,ax=plt.subplots(figsize=(8,7)); ax.plot(x,y,linewidth=2.5,color="#268bd2",label=label)
                ax.set_xlim(0,1); ax.set_ylim(0,1.05)
                _axes(ax,xlabel,ylabel,legend=True,grid="both"); save(name,fig)
        else: skipped.append("ROC/PR: 시험 분할에 두 클래스가 모두 있지 않음")
        for key,name in [("generated","06_confusion_generated"),("canonical_source","07_confusion_canonical")]:
            metrics=result["test"].get(key)
            if not metrics: continue
            matrix=np.asarray(metrics["confusion_matrix"])
            fig,ax=plt.subplots(figsize=(7.5,7)); ax.imshow(matrix,cmap="Blues")
            for i in range(2):
                for j in range(2):
                    ax.text(j,i,str(matrix[i,j]),ha="center",va="center",fontsize=25,fontweight="bold",
                            color="white" if matrix[i,j]>matrix.max()/2 else "#222222")
            ax.set_xticks([0,1],["OK","NG"]); ax.set_yticks([0,1],["OK","NG"])
            _axes(ax,"Predicted class","True class"); ax.grid(False); save(name,fig)
        metrics=result["test"]["generated"]
        keys=["sensitivity","specificity","precision","negative_predictive_value","f1","balanced_accuracy"]
        save("08_class_metrics",_bar(plt,["NG recall","OK recall","NG precision","OK precision","NG F1","Balanced acc."],
                                     [metrics.get(k)*100 if finite(metrics.get(k)) else None for k in keys],"Score (%)",percentage=True))
        if reconstruction:
            exposed=reconstruction.get("exposures",{})
            ordered=[name for name in EXPOSURES if name in exposed]
            # The reconstruction module may name the feature observation explicitly.
            if "conv1_feature" in exposed and "feature_map" not in exposed: ordered.append("conv1_feature")
            names=[EXPOSURES.get(name,"Conv1 feature") for name in ordered]
            for index,key,ylabel in [(9,"ssim","SSIM"),(10,"psnr_db","PSNR (dB)"),(11,"mse","MSE"),(12,"privacy_score","Privacy score (0–100)")]:
                values=[exposed[name].get(key) if key=="privacy_score" else exposed[name].get("test_metrics",{}).get(key) for name in ordered]
                infinite=[bool(exposed[name].get("test_metrics",{}).get("psnr_is_infinite")) for name in ordered]
                save(f"{index:02d}_reconstruction_{key}",_bar(plt,names,values,ylabel,privacy=key=="privacy_score",infinite=infinite if key=="psnr_db" else None))
        else: skipped.append("복원 그래프: 완료된 복원 평가 대기")
        probabilities=np.asarray([r["ng_probability"] for r in predictions]); y=np.asarray(labels)
        means,frequencies=[],[]
        for lo,hi in zip(np.linspace(0,1,11)[:-1],np.linspace(0,1,11)[1:]):
            mask=(probabilities>=lo)&((probabilities<hi) if hi<1 else (probabilities<=hi))
            if mask.any(): means.append(float(probabilities[mask].mean())); frequencies.append(float(y[mask].mean()))
        fig,ax=plt.subplots(figsize=(8,7)); ax.plot(means,frequencies,"o-",color="#8156a3",label="Observed bins")
        ax.plot([0,1],[0,1],linestyle=":",color="#888888",label="Calibration reference")
        ax.set_xlim(0,1);ax.set_ylim(0,1);_axes(ax,"Predicted NG probability","Observed NG fraction",legend=True,grid="both")
        save("13_calibration",fig)
    manifest={"run_id":run_id,"sigma":sigma,"regime":regime,"style":{**STYLE,"actual_font":font},
              "data_policy":"actual current-run JSON/CSV only; no imputation; no notebook fallback values",
              "sources":source_artifacts,"artifacts":artifacts,"skipped":skipped,
              "privacy_note":"Attack-specific normalized reconstruction error; not a formal security guarantee.",
              "curve_note":"Train is online with dropout; validation is eval mode. Train loss includes label smoothing."}
    path=directory/"graphs_manifest.json"; atomic_json(path,manifest)
    return {**manifest,"manifest":_artifact(root,path)}


def generate_summary_reports(root,run_id,*,stop_check=None):
    root,config=_context(root,run_id); directory=root/"결과그래프"
    rows=[]; sources=[]
    for sigma in config["sigmas"]:
        for regime in config["regimes"]:
            result,path=_classification(root,config,run_id,sigma,regime)
            if result is None: continue
            sources.append(_artifact(root,path)); test=result["test"]
            row={"sigma":sigma,"regime":regime,"accuracy":test["generated"]["accuracy"],
                 "canonical_accuracy":(test.get("canonical_source") or {}).get("accuracy"),
                 "auc":test["generated"].get("auc"),"epochs_ran":result["epochs_ran"],"best_epoch":result["best_epoch"]}
            reconstruction,recon_path=_reconstruction(root,run_id,sigma,regime)
            if reconstruction:
                sources.append(_artifact(root,recon_path))
                for exposure,values in reconstruction.get("exposures",{}).items():
                    prefix="photo" if exposure=="blurred_image" else "feature"
                    row[prefix+"_privacy"]=values.get("privacy_score")
                    for metric in ["ssim","psnr_db","mse"]: row[prefix+"_"+metric]=values.get("test_metrics",{}).get(metric)
            rows.append(row)
    directory.mkdir(parents=True,exist_ok=True)
    data_path=directory/"actual_summary.json"; atomic_json(data_path,{"run_id":run_id,"rows":rows,"pending_conditions":len(config["sigmas"])*len(config["regimes"])-len(rows)})
    artifacts=[_artifact(root,data_path)]; font=None
    if rows:
        with _style(run_id) as (plt,font):
            import numpy as np
            sigmas=config["sigmas"]; x=np.arange(len(sigmas)); palette={"split_trainable":"#268bd2","full_finetune":"#e05a5a"}
            lookup={(r["sigma"],r["regime"]):r for r in rows}
            series=[("01_accuracy","Accuracy (%)",[("accuracy","generated",100),("canonical_accuracy","canonical",100)]),
                    ("02_auc","ROC AUC",[("auc","",1)]),
                    ("03_privacy","Privacy score (0–100)",[("photo_privacy","image",1),("feature_privacy","feature",1)]),
                    ("04_ssim","SSIM",[("photo_ssim","image",1),("feature_ssim","feature",1)]),
                    ("05_psnr","PSNR (dB)",[("photo_psnr_db","image",1),("feature_psnr_db","feature",1)]),
                    ("06_mse","MSE",[("photo_mse","image",1),("feature_mse","feature",1)]),
                    ("07_epochs","Epoch",[("epochs_ran","trained",1),("best_epoch","selected",1)])]
            for filename,ylabel,fields in series:
                if not any(finite(row.get(key)) for row in rows for key,_,_ in fields): continue
                fig,ax=plt.subplots(figsize=(16,7))
                for regime in config["regimes"]:
                    for i,(key,label,multiplier) in enumerate(fields):
                        values=[lookup.get((sigma,regime),{}).get(key) for sigma in sigmas]
                        if not any(finite(v) for v in values): continue
                        ax.plot(x,[v*multiplier if finite(v) else np.nan for v in values],"o-" if i==0 else "s--",
                                color=palette[regime],linewidth=2,label=REGIME_LABELS[regime]+(" · "+label if label else ""))
                ax.set_xticks(x,[str(v) for v in sigmas]); ax.tick_params(axis="x",rotation=45)
                if "Accuracy" in ylabel or "Privacy" in ylabel:ax.set_ylim(0,105)
                _axes(ax,"Blur sigma (512-pixel image)",ylabel,legend=True)
                _save(root,directory,filename,fig,artifacts,stop_check)
            usable=[row for row in rows if finite(row.get("feature_privacy")) and finite(row.get("accuracy"))]
            if usable:
                fig,ax=plt.subplots(figsize=(12,7))
                for regime,marker in zip(config["regimes"],["o","s"]):
                    chosen=[row for row in usable if row["regime"]==regime]
                    if not chosen:continue
                    ax.scatter([r["feature_privacy"] for r in chosen],[r["accuracy"]*100 for r in chosen],s=140,
                               marker=marker,color=palette[regime],label=REGIME_LABELS[regime],edgecolors="white",zorder=3)
                    for row in chosen:
                        if row["sigma"] in {0,8,32,128,256}:
                            ax.annotate(f"σ={row['sigma']}",(row["feature_privacy"],row["accuracy"]*100),
                                        xytext=(4,8),textcoords="offset points",fontsize=17,fontweight="bold")
                ax.set_xlim(-3,105);ax.set_ylim(0,105)
                _axes(ax,"Feature privacy score (0–100)","Test accuracy (%)",legend=True,grid="both")
                _save(root,directory,"08_utility_privacy_tradeoff",fig,artifacts,stop_check)
    manifest={"run_id":run_id,"style":{**STYLE,"actual_font":font},"measured_conditions":len(rows),
              "expected_conditions":len(config["sigmas"])*len(config["regimes"]),"sources":sources,"artifacts":artifacts,
              "missing_values":"not plotted; no fallback or extrapolation","comparison_scope":"Same fixed source plan and test split; individual measurements only"}
    path=directory/"graphs_manifest.json";atomic_json(path,manifest)
    return {**manifest,"manifest":_artifact(root,path)}
