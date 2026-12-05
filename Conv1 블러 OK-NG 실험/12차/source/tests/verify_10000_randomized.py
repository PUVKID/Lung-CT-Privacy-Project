"""10,000 reproducible randomized equation/edge-case checks (not 10,000 GPU runs).

Run: PYTHONPATH=. python tests/verify_10000_randomized.py
Tests Stage12's *actual* metric implementation against independently calculated
reference arithmetic, including OK/NG subgroup privacy and undefined branches.
"""
from __future__ import annotations
import csv
import hashlib
import json
import math
import random
import tempfile
from pathlib import Path

from src.multimetric import construct_metrics

SEED = 20261122
CASES = 10_000


def close(actual, expected, description, i):
    if expected is None:
        assert actual is None, (i, description, actual, expected)
    else:
        assert actual is not None and math.isfinite(actual), (i, description, actual, expected)
        assert math.isclose(actual, expected, rel_tol=2e-7, abs_tol=1.1e-5), (i, description, actual, expected)


def test_all():
    rnd = random.Random(SEED)
    checked = 0
    with tempfile.TemporaryDirectory(prefix='12차_10000_') as temp:
        root = Path(temp)
        file = root/'test_per_image_metrics.csv'
        for i in range(CASES):
            prior = 10 ** rnd.uniform(-6, -.3)
            scale = rnd.uniform(.65, 1.35)
            p_ok, p_ng = prior * scale, prior * (2-scale)
            f_ok, f_ng = p_ok*rnd.uniform(0, 2), p_ng*rnd.uniform(0, 2)
            f_mse = (f_ok + f_ng)/2
            b_mse = prior * rnd.uniform(0, 2)
            # Additional attack candidates, predeclared independent of selection.
            b_alt = prior*rnd.uniform(0,2)
            f_alt = prior*rnd.uniform(0,2)
            ba, ok, ng = rnd.random(), rnd.random(), rnd.random()
            ssim = rnd.random()
            reference = rnd.random()
            with file.open('w', encoding='utf-8-sig', newline='') as fd:
                w = csv.DictWriter(fd, fieldnames=['id', 'class', 'attack', 'mse']); w.writeheader()
                for cls, mse, base in (('OK', f_ok, p_ok), ('NG', f_ng, p_ng)):
                    w.writerow({'id': cls, 'class': cls, 'attack': 'learned_decoder', 'mse': mse})
                    w.writerow({'id': cls, 'class': cls, 'attack': 'mean_prior', 'mse': base})
            artifact = {'relative_path': file.name, 'sha256': hashlib.sha256(file.read_bytes()).hexdigest()}
            summary = {
                'blurred_image': {'selected_test_mse': b_mse, 'prior_test_mse': prior,
                    'test_all_attacks': {'mean_prior': {'mse': prior}, 'copy_blurred': {'mse': b_mse},
                                         'predeclared_deblur': {'mse': b_alt}}},
                'split_feature': {'selected_test_mse': f_mse, 'prior_test_mse': prior,
                    'selected_attack':'learned_decoder', 'artifacts':[artifact],
                    'test_metrics': {'ssim': ssim},
                    'test_all_attacks': {'mean_prior': {'mse': prior}, 'learned_decoder': {'mse': f_mse},
                                         'predeclared_analytic': {'mse': f_alt}}},
            }
            classification = {'test':{'canonical_source':{'balanced_accuracy': ba,
                                                         'ok_accuracy':ok, 'ng_accuracy':ng}}}
            result=construct_metrics(classification, {'exposures':summary}, root, reference)
            bounded=lambda x:max(0.,min(1.,x))
            pb,pf=bounded(b_mse/prior),bounded(f_mse/prior)
            q_ok,q_ng=bounded(f_ok/p_ok),bounded(f_ng/p_ng)
            joint=math.sqrt(pb*pf)
            inc=100*(f_mse-b_mse)/prior
            worst=min(pb,pf)
            norm=100
            targets={
                'P0_baseline_blurred_0to100':norm*pb,
                'P0_baseline_feature_0to100':norm*pf,
                'M1_edge_increment_signed':inc,
                'M2_joint_exposure_resistance_0to100':norm*joint,
                'M3_utility_conditioned_joint_0to100':norm*ba*joint,
                'M4_class_fair_feature_0to100':norm*min(ok,ng)*math.sqrt(q_ok*q_ng),
                'M5_structural_nonreconstruction_0to100':norm*(1-ssim),
                'M6_worst_attack_observed_0to100':norm*min(pb,pf,bounded(b_alt/prior),bounded(f_alt/prior)),
                'M7_accuracy_preserved_edge_increment_signed':inc*ba if ba>=reference-.05 else None,
                'M8_worst_exposure_0to100':norm*worst,
                'M9_worst_class_feature_0to100':norm*min(q_ok,q_ng),
                'M10_utility_privacy_harmonic_0to100':norm*(2*ba*worst/(ba+worst) if ba+worst else 0),
            }
            for name, expected in targets.items():
                close(result[name],expected,name,i)
            checked+=1
    return {'check_type':'randomized independent numeric reference', 'seed':SEED,
            'cases':checked, 'metric_claims_per_case':len(targets),
            'checked_arithmetic_assertions':checked*len(targets),
            'gpu_runs':0, 'scope':'P0 and M1-M10 + OK/NG class summaries + threshold guards',
            'status':'passed'}

if __name__=='__main__':
    print(json.dumps(test_all(),ensure_ascii=False,indent=2))
