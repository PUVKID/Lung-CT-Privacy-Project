"""Actual Torch CPU checks: stored PNG input, split gradients, early stopping and restart."""
from __future__ import annotations
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from PIL import Image
import torch
from torch import nn
from src import training as T
from src.identity import DEFAULTS, validate_config, PROTOCOL, file_sha256
from src.input_pipeline import FixedPNGDataset, EpochSampler, make_loader
from src.model import SplitResNet50, audit_materialized_forward
from src.state import PauseRequested


class TinySplit(nn.Module):
    def __init__(self, regime='split_trainable'):
        super().__init__()
        self.regime = regime
        self.front = nn.Conv2d(3, 4, 3, padding=1)
        self.tail = nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Dropout(.3), nn.Linear(4, 1))
    def encode(self, x):
        with torch.autocast(x.device.type, enabled=False):
            return torch.relu(self.front(x.float()))
    def forward_from_blurred(self, x):
        return self.tail(self.encode(x)).squeeze(1)
    def split_forward_from_blurred(self, x):
        packet = self.encode(x)
        wire = packet.detach().requires_grad_(torch.is_grad_enabled())
        return self.tail(wire).squeeze(1), packet, wire


def tiny_config():
    return {**DEFAULTS, 'image_size':16, 'batch_size':2, 'num_workers':0,
            'eval_num_workers':0, 'epochs':3, 'early_stopping_min_epochs':1,
            'early_stopping_patience':10, 'learning_rate':.01, 'cpu_threads':1}


def make_rows(base, count=8):
    rows = []
    for n in range(count):
        label = n % 2
        values = np.full((16,16), 30+label*180+n, np.uint8)
        values[::2,::2] = 50+label*160
        path = base/f'image_{n}.png'
        Image.fromarray(values).save(path)
        rows.append({'path':str(path),'byte_sha256':file_sha256(path),'label':label,
                     'id':str(n),'source_id':str(n%4),'source_group':str(n%2),
                     'source_class':'malignant' if label else 'normal','canonical':n<4})
    return rows


class FixedTrainingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.config = tiny_config()
        (self.root/'config.json').write_text(json.dumps(self.config), encoding='utf-8')
        self.rows = make_rows(self.root)
        self.device = torch.device('cpu')
        self.binding = {'protocol':PROTOCOL,'run_id':'test_run','sigma':4,'regime':'split_trainable',
                        'data_manifest_sha256':'test_data_hash'}
        T.seed_everything(42,1)
    def tearDown(self):
        self.temp.cleanup()
    def loaders(self):
        return {name:make_loader(self.rows,self.config,self.device,training=name=='train')
                for name in ['train','validation','test']}
    def fresh_model(self):
        T.seed_everything(42,1)
        return TinySplit()
    def fit(self, model, directory, state=None):
        loaders = self.loaders()
        return T.fit_classifier(model,loaders['train'],loaders['validation'],self.config,directory,
                                self.binding,self.device,state=state)

    def test_png_is_read_exactly_once_without_transform_and_hash_checked(self):
        ds=FixedPNGDataset(self.rows,16)
        image,label=ds[1]
        expected=torch.from_numpy(np.asarray(Image.open(self.rows[1]['path'])).copy()).float()/255
        self.assertTrue(torch.equal(image[0],expected))
        self.assertTrue(torch.equal(image[0],image[2]))
        self.assertEqual(label.item(),1)
        path=Path(self.rows[1]['path'])
        Image.fromarray(np.zeros((16,16),np.uint8)).save(path)
        with self.assertRaisesRegex(ValueError,'변경'):
            ds[1]

    def test_epoch_sampler_all_once_and_same_condition_order(self):
        a,b=EpochSampler(10000,42),EpochSampler(10000,42)
        for epoch in range(3):
            a.set_epoch(epoch); b.set_epoch(epoch)
            order=list(a)
            self.assertEqual(order,list(b))
            self.assertEqual(sorted(order),list(range(10000)))

    def test_hard_metrics_and_stable_label_smoothing(self):
        m=T.binary_metrics([0,0,1,1],[-4,3,-2,1])
        self.assertEqual(m['confusion_matrix'],[[1,1],[1,1]])
        self.assertEqual(m['accuracy'],.5)
        self.assertEqual(m['sensitivity'],.5)
        self.assertEqual(m['specificity'],.5)
        self.assertEqual(m['f1'],.5)
        x=torch.tensor([1000.,-1000.]); y=torch.tensor([1.,0.])
        self.assertEqual(T.stable_binary_loss(x,y,dtype=torch.float64).item(),0.)
        self.assertAlmostEqual(T.stable_binary_loss(x,y,smoothing=.02).item(),10.)

    def test_full_and_split_gradients_match_and_front_trains(self):
        model=TinySplit().eval()
        x=torch.randn(2,3,16,16); labels=torch.tensor([0.,1.])
        ordinary=T.stable_binary_loss(model.forward_from_blurred(x),labels)
        ordinary.backward()
        expected={k:p.grad.clone() for k,p in model.named_parameters()}
        model.zero_grad(set_to_none=True)
        logits,boundary=T.training_forward(model,x)
        T.backward_loss(T.stable_binary_loss(logits,labels),torch.amp.GradScaler('cuda',enabled=False),boundary)
        for name,param in model.named_parameters():
            self.assertTrue(torch.equal(param.grad,expected[name]),name)
        self.assertGreater(model.front.weight.grad.abs().sum().item(),0)

    def test_actual_three_epochs_and_final_prediction_counts(self):
        model=self.fresh_model(); initial=T.tensor_state_digest(model.state_dict())
        fit=self.fit(model,self.root/'weights')
        self.assertEqual(fit['epochs_ran'],3)
        self.assertNotEqual(initial,T.tensor_state_digest(model.state_dict()))
        for row in fit['history']:
            self.assertEqual(row['seen_per_class'],{'OK':4,'NG':4})
        result,artifact=T.classify(model,self.loaders(),{n:self.rows for n in ['train','validation','test']},
                                   self.root,self.root/'results',self.binding,fit)
        self.assertEqual(result['test']['generated']['n_images'],8)
        self.assertEqual(result['test']['canonical_source']['n_images'],4)
        self.assertEqual(result['test']['canonical_group']['n_images'],2)
        self.assertFalse(result['test_selection_used'])
        with patch.object(T,'evaluate',side_effect=AssertionError('completed test must not rerun')):
            reused,reused_artifact=T.classify(model,self.loaders(),{'test':self.rows},self.root,self.root/'results',
                                              self.binding,fit)
        self.assertEqual(reused_artifact,artifact)
        self.assertEqual(reused['model_state_sha256'],result['model_state_sha256'])

    def test_pause_mid_second_epoch_rolls_back_and_reproduces_full_training(self):
        baseline_model=self.fresh_model()
        baseline=self.fit(baseline_model,self.root/'baseline')
        baseline_last=torch.load(self.root/'baseline/last.pt',weights_only=True)
        class PauseDuringSecond:
            def __init__(self): self.data={}
            def update(self,**kw):
                self.data.update(kw)
                if self.data.get('phase')=='training' and self.data.get('epoch')==2 and kw.get('batch')==1:
                    raise PauseRequested('test mid-epoch pause')
        with self.assertRaises(PauseRequested):
            self.fit(self.fresh_model(),self.root/'resumed',PauseDuringSecond())
        saved=torch.load(self.root/'resumed/last.pt',weights_only=True)
        self.assertEqual(saved['epoch'],1)
        resumed_model=self.fresh_model()
        resumed=self.fit(resumed_model,self.root/'resumed')
        resumed_last=torch.load(self.root/'resumed/last.pt',weights_only=True)
        self.assertEqual(resumed['epochs_ran'],3)
        self.assertEqual(T.tensor_state_digest(baseline_model.state_dict()),T.tensor_state_digest(resumed_model.state_dict()))
        self.assertEqual(T.tensor_state_digest(baseline_last['model']),T.tensor_state_digest(resumed_last['model']))
        self.assertEqual(baseline['best_epoch'],resumed['best_epoch'])

    def test_early_stop_committed_then_resume_does_not_train_again(self):
        self.config.update(epochs=5,early_stopping_patience=1,early_stopping_min_epochs=1)
        results=iter([.4,.6])
        def controlled(*args,**kwargs):
            return {'loss':next(results),'accuracy':.5,'auc':.5},[0,1],[-1.,1.]
        with patch.object(T,'evaluate',side_effect=controlled):
            fitted=self.fit(self.fresh_model(),self.root/'early')
        self.assertEqual(fitted['epochs_ran'],2)
        self.assertEqual(fitted['best_epoch'],1)
        self.assertEqual(fitted['stop_reason'],'early_stopping_validation_loss')
        digest=file_sha256(self.root/'early/best.pt')
        with patch.object(T,'evaluate',side_effect=AssertionError('must not evaluate/train again')):
            resumed=self.fit(self.fresh_model(),self.root/'early')
        self.assertEqual(resumed['epochs_ran'],2)
        self.assertEqual(file_sha256(self.root/'early/best.pt'),digest)

    def test_resume_refuses_other_data_or_policy(self):
        self.fit(self.fresh_model(),self.root/'binding')
        self.binding['data_manifest_sha256']='changed'
        with self.assertRaisesRegex(ValueError,'체크포인트'):
            self.fit(self.fresh_model(),self.root/'binding')
        self.binding['data_manifest_sha256']='test_data_hash'
        self.config['label_smoothing']=.1
        with self.assertRaisesRegex(ValueError,'학습 정책'):
            self.fit(self.fresh_model(),self.root/'binding')

    def test_study_config_cannot_disable_early_stopping(self):
        config={**DEFAULTS,'experiment_instance_id':'0'*32,'dataset_root':'dataset',
                'initial_weights_path':'initial.pth','initial_weights_sha256':'a'*64}
        validate_config(config)
        config['early_stopping_enabled']=False
        with self.assertRaises(ValueError): validate_config(config)

    def test_recursive_artifacts_include_children_of_manifest_artifact(self):
        one=self.root/'one'; two=self.root/'two'; one.write_text('1'); two.write_text('2')
        root_artifact={'relative_path':'one','sha256':file_sha256(one),
                       'artifacts':[{'relative_path':'two','sha256':file_sha256(two)}]}
        self.assertEqual(len(T._find_artifacts(self.root,root_artifact)),2)

    def test_new_condition_clears_previous_training_and_privacy_values(self):
        previous={'privacy_photo':83.,'privacy_feature':91.,'train_accuracy':1.,'val_accuracy':1.,
                  'val_loss':.001,'reconstruction_photo':{'test_metrics':{'ssim':.9}},
                  'reconstruction_feature':{'test_metrics':{'ssim':.8}},'epoch':100,'best_epoch':86,
                  'reconstruction_epoch':30,'batch':999,'batches':1250,'stale_epochs':14,'history':[{'epoch':100}]}
        previous.update(T.empty_condition_progress())
        for key in ['privacy_photo','privacy_feature','train_accuracy','val_accuracy','val_loss',
                    'reconstruction_photo','reconstruction_feature']:
            self.assertIsNone(previous[key],key)
        for key in ['epoch','best_epoch','reconstruction_epoch','batch','batches','stale_epochs']:
            self.assertEqual(previous[key],0,key)
        self.assertEqual(previous['history'],[])


class RealResNetSavedPNGTest(unittest.TestCase):
    def test_conv1_uses_exact_saved_blur_and_split_gradient_matches_continuous(self):
        T.seed_everything(44,2)
        model=SplitResNet50(sigma=256,pretrained=False).eval()
        images=torch.rand(1,3,64,64)
        audit=audit_materialized_forward(model,images)
        self.assertFalse(audit['blurred_again'])
        self.assertEqual(audit['packet_shape'],[1,64,32,32])
        labels=torch.tensor([1.])
        T.stable_binary_loss(model.forward_from_blurred(images),labels).backward()
        expected={name:p.grad.clone() for name,p in model.named_parameters()}
        model.zero_grad(set_to_none=True)
        logits,boundary=T.training_forward(model,images)
        T.backward_loss(T.stable_binary_loss(logits,labels),torch.amp.GradScaler('cuda',enabled=False),boundary)
        for name,param in model.named_parameters():
            self.assertTrue(torch.equal(param.grad,expected[name]),name)


if __name__=='__main__': unittest.main()
