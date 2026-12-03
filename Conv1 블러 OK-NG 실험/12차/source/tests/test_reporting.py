"""Synthetic fixture data validates plots; none is used as an experiment result."""
import csv
import hashlib
import os
from pathlib import Path
import sys
import tempfile
import unittest

PROJECT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PROJECT))
from src.identity import DEFAULTS,PROTOCOL,get_run_id,file_sha256
from src.state import atomic_json
from src.reporting import generate_condition_reports,generate_summary_reports,STYLE


class ReportingTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='cxr11-plot-fixture-'); self.root=Path(self.tmp.name)
        for name in ['src/state.py','src/identity.py','src/reporting.py','tools/export_graphs.py']:
            destination=self.root/name;destination.parent.mkdir(parents=True,exist_ok=True)
            destination.write_bytes((PROJECT/name).read_bytes())
        (self.root/'run_training.py').write_text('# synthetic fixture only\n')
        config={**DEFAULTS,'experiment_instance_id':'d'*32,'dataset_root':str(self.root/'original'),
                'initial_weights_path':'weights.bin','initial_weights_sha256':'a'*64}
        atomic_json(self.root/'config.json',config)
        files=[p for p in self.root.rglob('*') if p.is_file()]
        atomic_json(self.root/'installation.json',{'protocol':PROTOCOL,'experiment_instance_id':'d'*32,
                    'code_sha256':{p.relative_to(self.root).as_posix():file_sha256(p) for p in files}})
        self.run=get_run_id(self.root,config)

    def tearDown(self):self.tmp.cleanup()

    def fixture(self):
        directory=self.root/f'work/results/run_{self.run}/split_trainable/sigma_4'; directory.mkdir(parents=True)
        prediction=directory/'test_predictions.csv'
        fields=['id','label','logit','ng_probability','run_id','sigma','regime','data_manifest_sha256']
        import math
        with prediction.open('w',newline='',encoding='utf-8') as stream:
            writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
            for index,(label,score) in enumerate([(0,-2),(0,.5),(1,1),(1,3)]):
                writer.writerow({'id':str(index),'label':label,'logit':score,'ng_probability':1/(1+math.exp(-score)),
                                 'run_id':self.run,'sigma':4,'regime':'split_trainable','data_manifest_sha256':'e'*64})
        metrics={'accuracy':.75,'auc':1.,'pr_auc':1.,'n_images':4,'confusion_matrix':[[1,1],[0,2]],
                 'sensitivity':1.,'specificity':.5,'precision':2/3,'negative_predictive_value':1.,'f1':.8,'balanced_accuracy':.75}
        result={'protocol':PROTOCOL,'experiment_instance_id':'d'*32,'run_id':self.run,'sigma':4,'regime':'split_trainable',
                'data_manifest_sha256':'e'*64,'test':{'generated':metrics,'canonical_source':metrics},
                'epochs_ran':3,'best_epoch':2,'prediction_files':[{'relative_path':prediction.relative_to(self.root).as_posix(),'sha256':file_sha256(prediction)}]}
        atomic_json(directory/'classification.json',result)
        history=self.root/f'work/checkpoints/run_{self.run}/split_trainable/sigma_4/history.json'
        atomic_json(history,[{'epoch':i,'train_loss':.7-.1*i,'val_loss':.7-.08*i,'train_accuracy':.6+.1*i,'val_accuracy':.6+.05*i} for i in range(1,4)])
        reconstruction={'binding':{'run_id':self.run,'sigma':4,'regime':'split_trainable'},'complete':True,
                        'exposures':{'blurred_image':{'privacy_score':5.,'test_metrics':{'ssim':.95,'psnr_db':20.,'mse':.01}},
                                     'split_feature':{'privacy_score':40.,'test_metrics':{'ssim':.75,'psnr_db':13.01,'mse':.05}}}}
        recon=directory.parent/'sigma_4_reconstruction.json';atomic_json(recon,reconstruction)
        return [directory/'classification.json',prediction,history,recon]

    def test_all_three_formats_use_actual_sources_without_changing_them(self):
        sources=self.fixture(); before={str(p):file_sha256(p) for p in sources}
        manifest=generate_condition_reports(self.root,self.run,4,'split_trainable')
        self.assertEqual(len(manifest['artifacts']),39)
        for artifact in manifest['artifacts']:
            path=self.root/artifact['relative_path'];self.assertGreater(path.stat().st_size,500)
            self.assertEqual(file_sha256(path),artifact['sha256'])
        self.assertEqual(before,{str(p):file_sha256(p) for p in sources})
        self.assertEqual(manifest['style']['axis_label_size'],25)
        self.assertEqual(manifest['style']['privacy_label_size'],25)
        cached=generate_condition_reports(self.root,self.run,4,'split_trainable')
        self.assertEqual(cached['manifest'],manifest['manifest'])
        immutable=self.root/manifest['artifacts'][0]['relative_path']; original=immutable.read_bytes()
        immutable.write_bytes(b'changed graph')
        with self.assertRaises(ValueError):generate_condition_reports(self.root,self.run,4,'split_trainable')
        immutable.write_bytes(original)
        summary=generate_summary_reports(self.root,self.run)
        self.assertEqual(summary['measured_conditions'],1)
        self.assertEqual(summary['expected_conditions'],40)
        self.assertEqual(len(summary['artifacts']),25)
        keep=os.environ.get('CXR_KEEP_REPORT_QA')
        if keep:
            import shutil
            out=Path(keep);out.mkdir(parents=True,exist_ok=True)
            for artifact in manifest['artifacts']:
                if artifact['relative_path'].endswith('01_loss.png') or artifact['relative_path'].endswith('12_reconstruction_privacy_score.png'):
                    shutil.copy2(self.root/artifact['relative_path'],out/Path(artifact['relative_path']).name)

    def test_no_results_does_not_fabricate_graphs(self):
        result=generate_summary_reports(self.root,self.run)
        self.assertEqual(result['measured_conditions'],0)
        self.assertFalse(list((self.root/'결과그래프').glob('*.png')))
        with self.assertRaises(FileNotFoundError):generate_condition_reports(self.root,self.run,4,'split_trainable')

    def test_changed_csv_and_foreign_run_are_refused(self):
        sources=self.fixture()
        with sources[1].open('a') as stream:stream.write('\nchanged')
        with self.assertRaises(ValueError):generate_condition_reports(self.root,self.run,4,'split_trainable')
        with self.assertRaises(ValueError):generate_summary_reports(self.root,'f'*16)
        self.assertFalse(list(self.root.rglob('*.png')))


if __name__=='__main__':unittest.main()
