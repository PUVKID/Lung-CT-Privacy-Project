"""Independent CPU-only audit of 12차 saved PNGs, lineage and sigma0-based blur.

Default mode samples 32 matching IDs per completed sigma, including at least one OK/NG;
--full reads and recomputes every file and can be expensive (20x10,000).
No training process is started or stopped. Never alter scientific input files.
"""
from __future__ import annotations
import argparse,hashlib,json,sys,os
from pathlib import Path
from collections import Counter
import numpy as np
from PIL import Image
PROJECT=Path(__file__).resolve().parents[1]
if str(PROJECT) not in sys.path:sys.path.insert(0,str(PROJECT))
from src.identity import SIGMAS, file_sha256, read_json, json_digest
from src.state import atomic_json,now_kst
from src.fixed_data import gaussian_blur_pixels,assert_lineage_disjoint


def verify_seal(data,key):
    if not isinstance(data,dict) or data.get(key)!=json_digest({k:v for k,v in data.items() if k!=key}):
        raise ValueError('생성 명세의 SHA가 다릅니다: '+key)


def read_pixels(path,size):
    with Image.open(path) as img:
        img.load()
        if img.format!='PNG' or img.mode!='L' or img.size!=(size,size):
            raise ValueError('PNG 형식/크기 불일치: '+str(path))
        return np.array(img,dtype=np.uint8,copy=True)


def choose_samples(rows,n):
    rows=sorted(rows,key=lambda x:(x['label'],x['id']))
    if n>=len(rows):return rows
    by=[r for r in rows if r['label']==0],[r for r in rows if r['label']==1]
    wanted=[]
    for group in by:
        picks=np.linspace(0,len(group)-1,max(1,n//2),dtype=int)
        wanted.extend(group[int(i)] for i in picks)
    return wanted[:n]


def inspect(root,sample_size=32,full=False):
    root=Path(root).resolve()
    if root.name!='12차':raise ValueError('12차 폴더만 검사합니다.')
    config=read_json(root/'config.json');size=int(config['image_size'])
    results={'created_at':now_kst(),'root':str(root),'full_pixel_audit':bool(full),
             'per_sigma':[],'notes':['원본/유사 영상 계보 분리이며 환자 단위 분리의 증명은 아닙니다.',
                                   '샘플 검사는 전수 검사가 아닙니다. --full일 때 완료 강도의 모든 PNG 픽셀을 재계산합니다.']}
    plan_path=root/'work/data/fixed_plan.json';inv_path=root/'work/data/source_inventory.json'
    if not plan_path.is_file() or not inv_path.is_file():
        results['state']='pending';return results
    plan=read_json(plan_path);inventory=read_json(inv_path)
    verify_seal(plan,'plan_sha256');verify_seal(inventory,'source_copy_manifest_sha256')
    samples=plan['samples']
    if len(samples)!=10000 or Counter(r['label'] for r in samples)!={0:5000,1:5000}:
        raise ValueError('고정 계획 사진 장수가 OK5000/NG5000이 아닙니다.')
    by_split={name:[r for r in samples if r['split']==name] for name in ('train','validation','test')}
    assert_lineage_disjoint(by_split)
    ids={r['id']:r for r in samples}
    base_path=root/'work/data/condition_sigma_000.json'
    baseline=None
    if base_path.is_file():
        baseline=read_json(base_path);verify_seal(baseline,'manifest_sha256')
    base_lookup={r['id']:r for values in baseline['splits'].values() for r in values} if baseline else {}
    for sigma in config['sigmas']:
        manifest_path=root/f'work/data/condition_sigma_{sigma:03d}.json'
        if not manifest_path.is_file():
            results['per_sigma'].append({'sigma':sigma,'state':'pending'});continue
        try:
            m=read_json(manifest_path);verify_seal(m,'manifest_sha256')
            rows=[r for group in m['splits'].values() for r in group]
            if (m['sigma']!=sigma or len(rows)!=10000 or set(r['id'] for r in rows)!=set(ids)
                or Counter(r['label'] for r in rows)!={0:5000,1:5000}):
                raise ValueError('개수·ID·강도 불일치')
            assert_lineage_disjoint(m['splits'])
            for r in rows:
                original=ids[r['id']]
                if any(r[k]!=original[k] for k in ('split','label','source_id','source_group','canonical')):
                    raise ValueError('분할 또는 원본 계보 변조: '+r['id'])
            selection=rows if full else choose_samples(rows,sample_size)
            for r in selection:
                path=(root/r['path']).resolve() if not Path(r['path']).is_absolute() else Path(r['path']).resolve()
                if not path.is_relative_to(root) or path.is_symlink():raise ValueError('외부/링크 PNG: '+str(path))
                if file_sha256(path)!=r['byte_sha256']:raise ValueError('PNG SHA 불일치: '+r['id'])
                pixels=read_pixels(path,size)
                if hashlib.sha256(pixels.tobytes()).hexdigest()!=r['pixel_sha256']:
                    raise ValueError('PNG 픽셀 해시 불일치: '+r['id'])
                if sigma>0:
                    if not baseline:raise ValueError('σ0 기준 사진 명세가 없습니다.')
                    x=base_lookup[r['id']];p=Path(x['path']).resolve()
                    if not p.is_relative_to(root) or file_sha256(p)!=x['byte_sha256']:
                        raise ValueError('σ0 원본 파일 불일치: '+r['id'])
                    origin=read_pixels(p,size)
                    expected=gaussian_blur_pixels(origin,sigma)
                    if not np.array_equal(expected,pixels):raise ValueError('σ0 독립 블러 픽셀 불일치: '+r['id'])
                else:
                    # σ0 self identity; full source/augmentation lineage is audited by generator source plan.
                    if r['unblurred_pixel_sha256']!=r['pixel_sha256']:
                        raise ValueError('블러0 원본 픽셀 증거 불일치: '+r['id'])
            results['per_sigma'].append({'sigma':sigma,'state':'passed' if full else 'sample_passed',
                                         'file_count':len(rows),'ok':5000,'ng':5000,
                                         'numerical_pixel_checked':len(selection),
                                         'full':full})
        except Exception as e:
            results['per_sigma'].append({'sigma':sigma,'state':'failed','error':str(e)})
    results['state']='failed' if any(x['state']=='failed' for x in results['per_sigma']) else (
        'passed' if all(x['state']=='passed' for x in results['per_sigma']) else 'incomplete_or_sampled')
    return results


def main():
    p=argparse.ArgumentParser();p.add_argument('--root',required=True);p.add_argument('--sample',type=int,default=32);p.add_argument('--full',action='store_true')
    a=p.parse_args(); root=Path(a.root).resolve()
    try:r=inspect(root,max(2,a.sample),a.full)
    except Exception as e:r={'state':'failed','error':str(e),'created_at':now_kst()}
    out=root/'04_상세결과_표/12차_실제사진_블러검사.json'
    atomic_json(out,r)
    print(json.dumps({'state':r['state'],'by_sigma':[{k:v for k,v in row.items() if k in ('sigma','state','numerical_pixel_checked','error')} for row in r.get('per_sigma',[])], 'report':str(out)},ensure_ascii=False))
    return 2 if r['state']=='failed' else 0
if __name__=='__main__':raise SystemExit(main())
