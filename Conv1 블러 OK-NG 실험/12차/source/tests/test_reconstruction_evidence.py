"""Actual CPU reconstruction/evidence integration using tiny PNG pairs and real ResNet."""
from __future__ import annotations
import copy
import json
from pathlib import Path
import random
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from PIL import Image
import torch
from torch import nn
from src.fixed_data import gaussian_blur_pixels
from src.identity import file_sha256
from src.model import SplitResNet50
from src import reconstruction as R
from src import visualization as V
from src.state import PauseRequested


class ForbiddenBlur(nn.Module):
    def forward(self, _):
        raise AssertionError('A stored blurred PNG must never be blurred a second time')


class TinyConvPacket(nn.Module):
    def __init__(self,sigma):
        super().__init__()
        self.sigma=sigma
        self.regime='split_trainable'
        self.split_boundary='conv1'
        self.front=nn.Module()
        self.front.conv1=nn.Conv2d(3,64,7,stride=2,padding=3,bias=False)
        self.blur=ForbiddenBlur()
        self.register_buffer('rgb_mean',torch.tensor([.485,.456,.406]).view(1,3,1,1))
        self.register_buffer('rgb_std',torch.tensor([.229,.224,.225]).view(1,3,1,1))
    @property
    def edge(self): return self.front.conv1
    def transmitted_features_from_blurred(self,images):
        return self.front.conv1((images.float()-self.rgb_mean)/self.rgb_std)


def make_pairs(root,sigma,size=32):
    data=root/'pngs'; data.mkdir(exist_ok=True)
    splits={}
    for split_number,split in enumerate(['train','validation','test']):
        records=[]
        for label in (0,1):
            key=f'{split}_{label}'
            rng=np.random.default_rng(100+split_number*2+label)
            pixels=rng.integers(0,256,(size,size),dtype=np.uint8)
            target=data/(key+'_sigma0.png'); actual=data/(key+f'_sigma{sigma}.png')
            Image.fromarray(pixels).save(target)
            Image.fromarray(gaussian_blur_pixels(pixels,sigma)).save(actual)
            records.append({'id':key,'source_id':key,'source_group':key,'source_class':'malignant' if label else 'normal',
                            'label':label,'canonical':True,'path':str(actual),'byte_sha256':file_sha256(actual),
                            'unblurred_path':str(target),'unblurred_sha256':file_sha256(target),'split':split})
        records.append({**records[0],'canonical':False,'id':split+'_augmented_copy'})
        splits[split]=records
    return splits


def selection_for(model,root,sigma,run_id='synthetic_reconstruction'):
    checkpoint=root/'best.pt'
    torch.save({'model':model.state_dict()},checkpoint)
    return {'run_id':run_id,'sigma':sigma,'regime':model.regime,'split_boundary':'conv1',
            'selected_checkpoint':'best.pt','checkpoint_sha256':file_sha256(checkpoint),
            'model_state_sha256':R.tensor_digest(model.state_dict()),'best_epoch':1,
            'data_manifest_sha256':'synthetic_png_pairs_only'}


class ReconstructionEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)
        self.config={'image_size':32,'reconstruction':{'decoder_epochs':1,'decoder_min_epochs':1,'decoder_patience':1,
            'batch_size':2,'conv_inverse_iterations':8,'deblur_alphas':[.001,.1]}}
        (self.root/'config.json').write_text(json.dumps(self.config),encoding='utf-8')
        torch.manual_seed(42); torch.set_num_threads(2)
    def tearDown(self): self.temp.cleanup()

    def execute(self,sigma):
        model=TinyConvPacket(sigma).train()
        model.front.conv1.eval()  # Deliberately mixed modes must be restored.
        splits=make_pairs(self.root,sigma)
        selection=selection_for(model,self.root,sigma)
        before=R.tensor_digest(model.state_dict())
        modes=[m.training for m in model.modules()]
        requires=[p.requires_grad for p in model.parameters()]
        random_before=random.getstate(); np_before=np.random.get_state(); torch_before=torch.get_rng_state().clone()
        result=R.run_reconstruction_suite(model,splits,self.config,self.root,selection['run_id'],selection)
        self.assertTrue(result['complete'])
        self.assertEqual(result['canonical_counts'],{'train':2,'validation':2,'test':2})
        self.assertEqual(R.tensor_digest(model.state_dict()),before)
        self.assertEqual([m.training for m in model.modules()],modes)
        self.assertEqual([p.requires_grad for p in model.parameters()],requires)
        self.assertEqual(random.getstate(),random_before)
        self.assertTrue(np.array_equal(np.random.get_state()[1],np_before[1]))
        self.assertTrue(torch.equal(torch.get_rng_state(),torch_before))
        for exposure,value in result['exposures'].items():
            self.assertEqual(value['test_metrics']['n_images'],2)
            self.assertEqual(value['n_source_images'],2)
            self.assertEqual(value['decoder']['epochs_ran'],1)
            self.assertIsInstance(value['privacy_score'],float)
            self.assertIn(value['selected_attack'],value['validation_metrics'])
        for artifact in result['artifacts']:
            R.verify_artifact(self.root,artifact)
        return model,splits,selection,result

    def test_sigma0_photo_identity_and_cached_integrity(self):
        model,splits,selection,result=self.execute(0)
        photo=result['exposures']['blurred_image']
        self.assertEqual(photo['selected_attack'],'copy_blurred')
        self.assertEqual(photo['test_metrics']['mse'],0.)
        self.assertEqual(photo['privacy_score'],0.)
        self.assertTrue(photo['test_metrics']['psnr_is_infinite'])
        self.assertAlmostEqual(photo['test_metrics']['ssim'],1.,places=5)
        reused=R.run_reconstruction_suite(model,splits,self.config,self.root,selection['run_id'],selection)
        self.assertEqual(result['artifact'],reused['artifact'])
        original=copy.deepcopy(model.state_dict())
        with torch.no_grad(): model.front.conv1.weight.add_(.01)
        with self.assertRaises(ValueError):
            R.run_reconstruction_suite(model,splits,self.config,self.root,selection['run_id'],selection)
        model.load_state_dict(original)
        item=result['artifacts'][0]
        path=self.root/item['relative_path']
        path.write_bytes(path.read_bytes()+b'changed')
        with self.assertRaisesRegex(ValueError,'변경'):
            R.run_reconstruction_suite(model,splits,self.config,self.root,selection['run_id'],selection)

    def test_sigma2_uses_actual_blur_and_original_target_for_both_exposures(self):
        model,splits,selection,result=self.execute(2)
        photo=result['exposures']['blurred_image']
        canonical=[row for row in splits['test'] if row['canonical']]
        exact=[]
        for row in canonical:
            original=np.asarray(Image.open(row['unblurred_path']),np.float32)/255
            observed=np.asarray(Image.open(row['path']),np.float32)/255
            self.assertFalse(np.array_equal(original,observed))
            exact.append(float(np.mean((original.astype(np.float64)-observed.astype(np.float64))**2)))
        self.assertAlmostEqual(photo['test_all_attacks']['copy_blurred']['mse'],float(np.mean(exact)),places=12)
        self.assertGreater(photo['test_all_attacks']['copy_blurred']['mse'],0)
        self.assertNotIn('copy_blurred',result['exposures']['split_feature']['test_all_attacks'])
        self.assertEqual(result['binding']['target'],'unaugmented_sigma0_png8_per_source')

    def test_paired_input_or_selection_tamper_rejected(self):
        model=TinyConvPacket(1)
        splits=make_pairs(self.root,1)
        selection=selection_for(model,self.root,1)
        wrong={**selection,'checkpoint_sha256':'0'*64}
        with self.assertRaises(ValueError):
            R.run_reconstruction_suite(model,splits,self.config,self.root,selection['run_id'],wrong)
        first=splits['test'][0]
        Image.fromarray(np.zeros((32,32),np.uint8)).save(first['unblurred_path'])
        with self.assertRaisesRegex(ValueError,'목표 PNG'):
            R.run_reconstruction_suite(model,splits,self.config,self.root,selection['run_id'],selection)

    def test_decoder_pause_mid_epoch_replays_from_complete_commit(self):
        model=TinyConvPacket(2)
        splits=make_pairs(self.root,2)
        rows={name:[row for row in values if row['canonical']] for name,values in splits.items()}
        datasets={name:R.PairedPNGs(self.root,records,32) for name,records in rows.items()}
        budget={**R.DEFAULT_BUDGET,'decoder_epochs':3,'decoder_min_epochs':3,'decoder_patience':99,'batch_size':1}
        baseline_dir=self.root/'decoder_baseline'; baseline_dir.mkdir()
        replay_dir=self.root/'decoder_replayed'; replay_dir.mkdir()
        binding={'synthetic':True,'exposure':'split_feature','seed':budget['seed']}
        class PauseSecondEpoch:
            def update(self,**values):
                if values.get('reconstruction_epoch')==2 and values.get('reconstruction_batch')==1:
                    raise PauseRequested('synthetic interruption after first epoch2 batch')
        with R.preserve_classifier(model), patch.object(R,'check_stop_requested',return_value=None):
            baseline,_=R.fit_decoder(model,datasets['train'],datasets['validation'],'split_feature',budget,
                                     self.root,baseline_dir,binding)
            with self.assertRaises(PauseRequested):
                R.fit_decoder(model,datasets['train'],datasets['validation'],'split_feature',budget,
                              self.root,replay_dir,binding,PauseSecondEpoch())
            saved=torch.load(replay_dir/'decoder_last.pt',map_location='cpu',weights_only=True)
            self.assertEqual(saved['epoch'],1)
            replayed,info=R.fit_decoder(model,datasets['train'],datasets['validation'],'split_feature',budget,
                                        self.root,replay_dir,binding)
        self.assertEqual(info['epochs_ran'],3)
        self.assertEqual(R.tensor_digest(baseline.state_dict()),R.tensor_digest(replayed.state_dict()))
        baseline_last=torch.load(baseline_dir/'decoder_last.pt',map_location='cpu',weights_only=True)
        replayed_last=torch.load(replay_dir/'decoder_last.pt',map_location='cpu',weights_only=True)
        self.assertEqual(R.tensor_digest(baseline_last['decoder']),R.tensor_digest(replayed_last['decoder']))

    def test_real_resnet_all_levels_npz_and_normalized_conv1_proof(self):
        model=SplitResNet50(sigma=2,pretrained=False).eval()
        splits=make_pairs(self.root,2)
        selection=selection_for(model,self.root,2,'synthetic_visualization')
        before=R.tensor_digest(model.state_dict())
        model.blur=ForbiddenBlurWithSigma(2)
        # Replacing the parameterless blur changes no selected model tensor.
        initial=V.save_initial_preview(model,splits['train'],self.root,selection['run_id'],2)
        result=V.save_final_featuremaps(model,splits['train'],self.root,selection['run_id'],2,selection)
        self.assertTrue(initial['complete']); self.assertTrue(result['complete'])
        self.assertEqual(before,R.tensor_digest(model.state_dict()))
        for label in ('OK','NG'):
            folder=self.root/'대표이미지/블러_002/split_trainable/best_model'/label
            note=json.loads((folder/'설명과수치.json').read_text(encoding='utf-8'))
            self.assertEqual(note['pipeline_proof']['model_blur_calls'],0)
            self.assertTrue(note['pipeline_proof']['conv1_input_equals_saved_png_normalized'])
            with np.load(folder/'actual_feature_tensors_fp32.npz',allow_pickle=False) as saved:
                self.assertEqual(set(saved.files),set(V.LEVELS)|{'normalized_saved_png'})
                self.assertEqual(saved['conv1'].shape,(64,16,16))
                self.assertTrue(all(saved[name].dtype==np.float32 for name in saved.files))
            for caption in note['captions']:
                with Image.open(folder/caption['image']) as raw, Image.open(folder/caption['captioned_image']) as annotated:
                    self.assertGreater(annotated.height,raw.height)
                self.assertTrue(caption['caption'])
        for artifact in result['artifacts']: R.verify_artifact(self.root,artifact)
        wrong={**selection,'model_state_sha256':'0'*64}
        with self.assertRaises(ValueError):
            V.save_final_featuremaps(model,splits['train'],self.root,selection['run_id'],2,wrong)
        with torch.no_grad(): model.front.conv1.weight.add_(.01)
        with self.assertRaises(ValueError):
            V.save_final_featuremaps(model,splits['train'],self.root,selection['run_id'],2,selection)


class ForbiddenBlurWithSigma(ForbiddenBlur):
    def __init__(self,sigma):
        super().__init__(); self.sigma=sigma


if __name__=='__main__': unittest.main()
