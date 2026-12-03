"""Auxiliary, non-selective test-time flip diagnostic; do not tune on the test split."""
import torch
from .training import stable_binary_loss, binary_metrics, _result_bundle

def evaluate_hflip2(model, loader, records, device):
    model.eval()
    labels=[]; logits=[]; hardloss=0.
    with torch.inference_mode():
        for images,target in loader:
            images=images.to(device,non_blocking=True)
            target=target.to(device,non_blocking=True)
            p1=torch.sigmoid(model.forward_from_blurred(images.float()))
            p2=torch.sigmoid(model.forward_from_blurred(images.flip(-1).float()))
            p=((p1+p2)*.5).clamp(1e-7,1-1e-7)
            value=torch.logit(p)
            hardloss+=float(stable_binary_loss(value,target,dtype=torch.float64,reduction='sum'))
            labels.extend(target.detach().cpu().int().tolist())
            logits.extend(value.detach().cpu().double().tolist())
    m=binary_metrics(labels,logits)
    m['loss']=hardloss/len(labels)
    result=_result_bundle(m,labels,logits,records)
    result['policy']='identity_plus_left_right_flip_soft_probability_average_2views'
    result['used_for_model_selection']=False
    return result,labels,logits
