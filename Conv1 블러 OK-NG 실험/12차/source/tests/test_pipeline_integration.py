"""Synthetic CPU end-to-end integration. Reduced settings exist ONLY in this test.

Uses random, locally saved ResNet50 weights and synthetic grayscale originals;
none of the resulting accuracy values are study results or pretrained baselines.
"""
from __future__ import annotations
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from PIL import Image
import torch
from torchvision.models import resnet50
from src import identity as I
from src import training as T
from src import fixed_data as D
from src.state import StatusWriter


class FullPipelineCPUIntegration(unittest.TestCase):
    def test_one_real_condition_complete_and_cached_restart(self):
        with tempfile.TemporaryDirectory(prefix='synthetic_pipeline_only_') as folder:
            base=Path(folder); root=base/'experiment'; original=base/'synthetic_originals'
            root.mkdir()
            project=Path(__file__).resolve().parents[1]
            for name in ['run_training.py']:
                shutil.copy2(project/name,root/name)
            for name in ['src','tools']:
                shutil.copytree(project/name,root/name,ignore=shutil.ignore_patterns('__pycache__'))
            counts={'Normal cases':4,'Bengin cases':4,'Malignant cases':8}
            rng=np.random.default_rng(845)
            for name,count in counts.items():
                directory=original/name; directory.mkdir(parents=True)
                for n in range(count):
                    pixels=rng.integers(0,256,(51,59),dtype=np.uint8)
                    pixels[13:39,13:39]=rng.integers(0,256,(26,26),dtype=np.uint8)
                    Image.fromarray(pixels).save(directory/f'{n}.png')
            original_before={str(p.relative_to(original)):(I.file_sha256(p),p.stat().st_mtime_ns)
                             for p in original.rglob('*.png')}
            weights=root/'work/weights/synthetic_random_resnet50.pth'; weights.parent.mkdir(parents=True)
            torch.manual_seed(42); torch.set_num_threads(2)
            torch.save(resnet50(weights=None).state_dict(),weights)
            config={**I.DEFAULTS,'experiment_instance_id':'e'*32,'dataset_root':str(original),
                    'initial_weights_path':weights.relative_to(root).as_posix(),'initial_weights_sha256':I.file_sha256(weights),
                    'image_size':64,'samples_per_class':12,'expected_source_counts':counts,
                    'epochs':1,'early_stopping_min_epochs':1,'early_stopping_patience':1,
                    'batch_size':4,'num_workers':0,'eval_num_workers':0,'cpu_threads':2,
                    'sigmas':[0],'regimes':['split_trainable'],'similarity_rmse_threshold':0.,
                    'data_generation_reserve_gib':0.,'retain_completed_last_checkpoints':False,
                    'synthetic_test_only':True,
                    'reconstruction':{'decoder_epochs':1,'decoder_min_epochs':1,'decoder_patience':1,
                         'batch_size':2,'conv_inverse_iterations':4,'deblur_alphas':[.001,.1]}}
            (root/'config.json').write_text(json.dumps(config,ensure_ascii=False),encoding='utf-8')
            files=[root/'run_training.py',root/'config.json',*sorted((root/'src').glob('*.py')),*sorted((root/'tools').glob('*.py'))]
            marker={'protocol':I.PROTOCOL,'experiment_instance_id':config['experiment_instance_id'],
                    'code_sha256':{p.relative_to(root).as_posix():I.file_sha256(p) for p in files}}
            (root/'installation.json').write_text(json.dumps(marker),encoding='utf-8')
            D._SOURCE_CACHE.clear(); D._resized_source.cache_clear()
            # The only production boundary relaxed is strict scientific CONFIG values.
            # Data generation, ResNet, training, metrics, reconstruction and reports are real.
            with patch.object(I,'validate_config',side_effect=lambda value:value), \
                 patch.object(T,'validate_config',side_effect=lambda value:value):
                I.read_config(root,verify=True)
                run_id=I.get_run_id(root,config)
                state=StatusWriter(root,config)
                state.update(privacy_photo=99.,privacy_feature=98.,val_accuracy=.99,val_loss=.0001,
                             sigma=256,regime='full_finetune',best_epoch=88,epoch=100)
                initializing=[]
                actual_update=state.update
                def record_update(**values):
                    if values.get('phase')=='initializing': initializing.append(dict(values))
                    return actual_update(**values)
                state.update=record_update
                actual=T.run_training(config,root,state,device_name='cpu')
                self.assertEqual(len(initializing),1)
                self.assertIsNone(initializing[0]['privacy_photo'])
                self.assertIsNone(initializing[0]['privacy_feature'])
                self.assertIsNone(initializing[0]['val_accuracy'])
                self.assertEqual(initializing[0]['best_epoch'],0)
                self.assertEqual(actual['status'],'completed')
                self.assertEqual(actual['completed_conditions'],1)
                condition=root/f'work/results/run_{run_id}/split_trainable/sigma_0'
                completion=json.loads((condition/'completion.json').read_text(encoding='utf-8'))
                result=json.loads((condition/'classification.json').read_text(encoding='utf-8'))
                self.assertEqual(result['epochs_ran'],1)
                self.assertEqual(result['best_epoch'],1)
                self.assertFalse(result['test_selection_used'])
                self.assertTrue(completion['classification_complete'])
                self.assertTrue(completion['reconstruction_complete'])
                self.assertTrue(completion['evidence_complete'])
                self.assertTrue(all(T._artifact_valid(root,a) for a in completion['artifacts']))
                checkpoint=root/f'work/checkpoints/run_{run_id}/split_trainable/sigma_0'
                self.assertTrue((checkpoint/'best.pt').is_file())
                self.assertFalse((checkpoint/'last.pt').exists())
                graphs=root/'학습데이터/블러_000/그래프/split_trainable'
                self.assertGreater(len(list(graphs.glob('*.png'))),0)
                # Reports are not accidentally counted as training PNGs after restart.
                manifest=D.load_condition(root,0)
                self.assertEqual(manifest['counts'],{'OK':12,'NG':12,'total':24})
                self.assertEqual(result['test']['generated']['n_images'],len(manifest['splits']['test']))
                protected={a['relative_path']:(a['sha256'],(root/a['relative_path']).stat().st_mtime_ns)
                           for a in completion['artifacts']}
                with patch.object(T,'fit_classifier',side_effect=AssertionError('completed condition must not train again')):
                    resumed=T.run_training(config,root,StatusWriter(root,config),device_name='cpu')
                self.assertEqual(resumed['status'],'completed')
                self.assertEqual(resumed['completed_conditions'],1)
                self.assertEqual(resumed['sigma'],0)
                self.assertEqual(resumed['regime'],'split_trainable')
                self.assertEqual(resumed['privacy_photo'],0.)
                self.assertEqual(resumed['val_loss'],result['validation']['generated']['loss'])
                for path,(sha,mtime) in protected.items():
                    self.assertEqual(I.file_sha256(root/path),sha)
                    self.assertEqual((root/path).stat().st_mtime_ns,mtime)
                summary=json.loads((root/'결과그래프/actual_summary.json').read_text(encoding='utf-8'))
                self.assertEqual(len(summary['rows']),1)
                self.assertEqual(summary['pending_conditions'],0)
            original_after={str(p.relative_to(original)):(I.file_sha256(p),p.stat().st_mtime_ns)
                            for p in original.rglob('*.png')}
            self.assertEqual(original_before,original_after)


if __name__=='__main__': unittest.main()
