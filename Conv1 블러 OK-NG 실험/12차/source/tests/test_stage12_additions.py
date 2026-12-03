import csv,json,math,tempfile,unittest
from pathlib import Path
from src import training
from src.multimetric import construct_metrics
from tools.compare_old import source_relabel, summary
from tools.live_html import collect, Handler, PAGE

class Stage12AddedTests(unittest.TestCase):
    def test_binary_class_metrics(self):
        result=training.binary_metrics([0,0,1,1],[-2,3,2,-1])
        self.assertEqual(result['ok_accuracy'],.5)
        self.assertEqual(result['ng_accuracy'],.5)
        self.assertEqual(result['balanced_accuracy'],.5)
    def test_prior_normalization_and_novel_scores(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);path=root/'test_per_image_metrics.csv'
            with path.open('w',encoding='utf-8-sig',newline='') as f:
                w=csv.DictWriter(f,fieldnames=['id','class','attack','mse']);w.writeheader()
                for cls in ('OK','NG'):
                    w.writerow({'id':cls,'class':cls,'attack':'learned_decoder','mse':0.012 if cls=='OK' else 0.016})
                    w.writerow({'id':cls,'class':cls,'attack':'mean_prior','mse':0.020})
            from src.identity import file_sha256
            artifact={'relative_path':path.name,'sha256':file_sha256(path)}
            values={'blurred_image':{'selected_test_mse':.008,'prior_test_mse':.020,'test_metrics':{'ssim':.35},
                                      'test_all_attacks':{'mean_prior':{'mse':.020},'copy_blurred':{'mse':.008}}},
                    'split_feature':{'selected_test_mse':.014,'prior_test_mse':.020,'test_metrics':{'ssim':.20},
                                      'selected_attack':'learned_decoder','artifacts':[artifact],
                                      'test_all_attacks':{'mean_prior':{'mse':.020},'learned_decoder':{'mse':.014}}}}
            cls={'test':{'canonical_source':{'balanced_accuracy':.95,'ok_accuracy':.9,'ng_accuracy':1.}}}
            result=construct_metrics(cls,{'exposures':values},root,.96)
            self.assertAlmostEqual(result['M1_edge_increment_signed'],30.)
            self.assertAlmostEqual(result['M2_joint_exposure_resistance_0to100'],100*math.sqrt(.4*.7),places=6)
            self.assertIsNotNone(result['M4_class_fair_feature_0to100'])
            self.assertAlmostEqual(result['M7_accuracy_preserved_edge_increment_signed'],28.5)
            self.assertEqual(result['M6_worst_attack_observed_0to100'],40.)
    def test_prior_zero_yields_undefined_not_fake_100(self):
        root=Path(tempfile.mkdtemp())
        f={'selected_test_mse':0.,'prior_test_mse':0.,'test_metrics':{'ssim':.0},'test_all_attacks':{}}
        cl={'test':{'canonical_source':{'balanced_accuracy':.5,'ok_accuracy':.5,'ng_accuracy':.5}}}
        result=construct_metrics(cl,{'exposures':{'blurred_image':f,'split_feature':f}},root)
        self.assertIsNone(result['P0_baseline_feature_0to100'])
        self.assertIsNone(result['M1_edge_increment_signed'])
    def test_legacy_binary_relabel_109(self):
        c=[[10,0,2],[0,56,0],[0,0,41]]
        self.assertEqual(source_relabel(c)['legacy_binary_accuracy'],1.)
    def test_web_before_training_epoch_visible(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'config.json').write_text(json.dumps({'epochs':200,'sigmas':[0,2],'regimes':['split_trainable']}),encoding='utf-8')
            result=collect(root)
            self.assertEqual(result['config']['epochs'],200)
            self.assertEqual(result['latest_epoch'],{})
            self.assertIn('0/200',PAGE)
            self.assertIn('NG 정확도',PAGE)

if __name__=='__main__':unittest.main()
