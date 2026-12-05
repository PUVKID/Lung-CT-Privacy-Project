"""Fast CPU-only methodological invariants for 12차 final bundle."""
import csv,json,os,tempfile,unittest
from pathlib import Path
import numpy as np
from src.multimetric import construct_metrics
from src.identity import file_sha256
from tools.after11 import check_stage11,SIGMAS,REGIMES,PROTOCOL11
from tools.extra_evaluation import summary,wilson,optimize_temperature,optimize_threshold,group_bootstrap,evaluate
from tools.paired_comparison import paired
from tools.live_html import collect,PAGE


def dump(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False),encoding='utf-8')

class FinalCPU(unittest.TestCase):
    def test_after11_never_guesses_40_completed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'11차';root.mkdir()
            instance='0'*32;run_id='a'*16
            dump(root/'config.json',{'protocol':PROTOCOL11,'experiment_instance_id':instance})
            dump(root/'installation.json',{'protocol':PROTOCOL11})
            rows=[]
            for sigma in SIGMAS:
                for regime in REGIMES:
                    rows.append({'sigma':sigma,'regime':regime,'status':'completed'})
                    p=root/f'work/results/run_{run_id}/{regime}/sigma_{sigma}/completion.json'
                    data=p.parent/'classification.json';data.parent.mkdir(parents=True,exist_ok=True);data.write_text('{}')
                    dump(p,{'protocol':PROTOCOL11,'experiment_instance_id':instance,'run_id':run_id,
                            'sigma':sigma,'regime':regime,'classification_complete':True,
                            'reconstruction_complete':True,'evidence_complete':True,
                            'artifacts':[{'relative_path':data.relative_to(root).as_posix(),'sha256':'a'*64}]})
            state={'status':'completed','phase':'completed','protocol':PROTOCOL11,'experiment_instance_id':instance,
                   'run_id':run_id,'conditions':rows,'completed_conditions':40}
            dump(root/'work/runtime/status.json',state)
            self.assertTrue(check_stage11(root)[0])
            state['status']='failed';dump(root/'work/runtime/status.json',state)
            self.assertFalse(check_stage11(root)[0]);state['status']='completed'
            state['conditions'][3]['status']='training';dump(root/'work/runtime/status.json',state)
            self.assertFalse(check_stage11(root)[0]);state['conditions'][3]['status']='completed'
            dump(root/'work/runtime/status.json',state)
            completed=next((root/f'work/results/run_{run_id}/{regime}/sigma_{sigma}/completion.json' for regime in REGIMES for sigma in SIGMAS))
            completed.unlink();self.assertFalse(check_stage11(root)[0])
    def test_wilson_boundary(self):
        a=wilson(0,10);b=wilson(10,10)
        self.assertEqual(a[0],0);self.assertEqual(b[1],1)
        self.assertLess(a[1],.4);self.assertGreater(b[0],.6)
    def test_validation_threshold_and_calibration(self):
        y=np.array([0,0,1,1]);z=np.array([-2,-1,1,2])
        t=optimize_temperature(y,z); th=optimize_threshold(y,z)
        self.assertTrue(.25<=t<=4 and .1<=th<=.9)
        self.assertAlmostEqual(summary(y,z)['accuracy'],1.)
        self.assertGreater(summary(y,np.array([-3,2,1,-1]))['ok_accuracy'],0)
    def test_group_bootstrap_not_patient_proof(self):
        rows=[{'source_id':str(i//2),'source_group':str(i//2)} for i in range(20)]
        y=np.array(([0,1]*10));z=np.array([-1,1]*10)
        result=group_bootstrap(rows,y,z,n_boot=120)
        self.assertEqual(result['accuracy'],[1.,1.]);self.assertEqual(result['ok_accuracy'],[1.,1.])
    def test_1000_randomized_metric_ranges_and_monotonicity(self):
        rng=np.random.default_rng(20261122)
        root=Path(tempfile.gettempdir())
        for _ in range(1000):
            prior=float(rng.uniform(.001,.2));a=float(rng.uniform(0,prior*1.3));b=float(rng.uniform(0,prior*1.3))
            ba=float(rng.uniform(0,1));ok=float(rng.uniform(0,1));ng=float(rng.uniform(0,1))
            exposures={name:{'selected_test_mse':v,'prior_test_mse':prior,'test_metrics':{'ssim':float(rng.uniform(-1,1))},
                             'test_all_attacks':{'copy':{'mse':v}}} for name,v in [('blurred_image',a),('split_feature',b)]}
            cls={'test':{'canonical_source':{'balanced_accuracy':ba,'ok_accuracy':ok,'ng_accuracy':ng}}}
            m=construct_metrics(cls,{'exposures':exposures},root,ba)
            for k,v in m.items():
                if k.startswith(('P0_','M2_','M3_','M5_','M6_','M8_','M10_')) and isinstance(v,(int,float)):
                    self.assertTrue(0<=v<=100,(k,v))
            self.assertLessEqual(m['M8_worst_exposure_0to100'],m['P0_baseline_feature_0to100']+1e-5)
            self.assertLessEqual(m['M8_worst_exposure_0to100'],m['P0_baseline_blurred_0to100']+1e-5)
            self.assertLessEqual(m['M3_utility_conditioned_joint_0to100'],m['M2_joint_exposure_resistance_0to100']+1e-5)
            self.assertAlmostEqual(m['M1_edge_increment_signed'],100*(b-a)/prior,places=5)
    def test_html_dashboard_panels(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);dump(root/'config.json',{'epochs':200,'sigmas':[0,2],'regimes':['split_trainable']})
            got=collect(root)
            self.assertEqual(got['config']['epochs'],200)
            for marker in ('0/200','trainok','trainng','/results','M8','M10'):
                self.assertIn(marker,PAGE)
    def test_paired_rejects_different_source_group(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);run_id='abc123def456abcd';sigma=2
            for i,regime in enumerate(REGIMES):
                folder=root/f'work/results/run_{run_id}/{regime}/sigma_{sigma}'
                folder.mkdir(parents=True)
                csvpath=folder/'test_predictions.csv'
                with csvpath.open('w',encoding='utf-8-sig',newline='') as f:
                    writer=csv.DictWriter(f,fieldnames=['id','label','predicted','source_id','source_group','source_class','canonical']);writer.writeheader()
                    for j in range(20):writer.writerow({'id':f'id{j:03d}','label':j%2,'predicted':j%2 if (j+i)%3 else 1-(j%2),
                                                           'source_id':f's{j}','source_group':f'grp{j}' if i==0 else f'other{j}',
                                                           'source_class':'X','canonical':'True'})
                dump(folder/'classification.json',{'run_id':run_id,'sigma':sigma,'regime':regime,'prediction_files':[
                    {'relative_path':csvpath.relative_to(root).as_posix(),'sha256':file_sha256(csvpath)}]})
            with self.assertRaises(ValueError):paired(root,run_id,sigma)
    def test_reliability_output_created_from_real_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);run_id='abc123def456abcd';sigma=0;regime='split_trainable'
            folder=root/f'work/results/run_{run_id}/{regime}/sigma_{sigma}';folder.mkdir(parents=True)
            artifacts=[]
            for split in ('validation','test'):
                csvpath=folder/f'{split}_predictions.csv'
                with csvpath.open('w',encoding='utf-8-sig',newline='') as f:
                    writer=csv.DictWriter(f,fieldnames=['id','label','logit','source_id','source_group','canonical']);writer.writeheader()
                    for j in range(30):writer.writerow({'id':f'{split}{j}','label':j%2,'logit':2. if j%2 else -2.,
                                                           'source_id':f's{j}','source_group':f's{j}','canonical':'True'})
                artifacts.append({'relative_path':csvpath.relative_to(root).as_posix(),'sha256':file_sha256(csvpath)})
            dump(folder/'classification.json',{'run_id':run_id,'sigma':sigma,'regime':regime,'prediction_files':artifacts})
            output=evaluate(root,run_id,sigma,regime,n_boot=100)
            self.assertTrue((root/output['relative_path']).is_file())
            data=json.loads((root/output['relative_path']).read_text('utf-8'))
            self.assertEqual(data['canonical_source']['primary_threshold_0_5']['accuracy'],1.)

if __name__=='__main__':unittest.main()
