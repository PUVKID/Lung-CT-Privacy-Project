"""Real OS process fixtures for pause, OOM latching and detached ownership."""
import contextlib
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest

PROJECT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PROJECT))
from src.identity import DEFAULTS, PROTOCOL, get_run_id
from src.state import atomic_json, binding, lock_free, process_info, read_json
from tools import control, dashboard

WORKER=r'''
import os,time
from pathlib import Path
from src.identity import read_config,get_run_id
from src.state import StatusWriter,worker_context,check_stop_requested,PauseRequested,read_json
root=Path(__file__).resolve().parent
config=read_config(root)
state=StatusWriter(root,config)
code=0
behavior=read_json(root/'fixture_behavior.json',{})
try:
    with worker_context(root,config,get_run_id(root,config)):
        with (root/'fixture_starts.jsonl').open('a') as output:
            output.write(str(os.getpid())+'\n'); output.flush()
        state.update(status='running',phase='training',pid=os.getpid(),epoch=1,batch=1,batches=20,error=None,error_kind=None)
        if behavior.get('mode')=='oom':
            state.update(status='failed',error_kind='oom',error='CUDA out of memory',message='fixture OOM')
            code=21
        elif behavior.get('mode')=='abrupt':
            time.sleep(.3)
            os._exit(17)
        else:
            while True:
                check_stop_requested(root,state)
                time.sleep(.05)
except PauseRequested:
    state.update(status='stopped',phase='paused',message='fixture paused')
    code=20
if code==20:
    (root/'fixture_released').write_text('lock released')
    time.sleep(behavior.get('pause_tail',0))
raise SystemExit(code)
'''


def wait_for(predicate, timeout=8):
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        value=predicate()
        if value: return value
        time.sleep(.05)
    raise AssertionError('Timed out waiting for real process fixture')


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='cxr11-runtime-')
        self.root=Path(self.temp.name)
        for name in ['src/state.py','src/identity.py','src/checkpoint_io.py','tools/control.py','tools/dashboard.py']:
            target=self.root/name; target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes((PROJECT/name).read_bytes())
        (self.root/'run_training.py').write_text(WORKER)
        self.config={**DEFAULTS,'experiment_instance_id':'a'*32,'initial_weights_path':'weights.bin',
                     'initial_weights_sha256':'b'*64,'dataset_root':str(self.root/'source')}
        atomic_json(self.root/'config.json',self.config)
        files=[p for p in self.root.rglob('*') if p.is_file()]
        atomic_json(self.root/'installation.json',{'protocol':PROTOCOL,'experiment_instance_id':'a'*32,
                    'code_sha256':{p.relative_to(self.root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}})
        self.identity=binding(self.root,self.config,get_run_id(self.root,self.config))
        self.commands=[]

    def tearDown(self):
        # Only fixture-owned records are used, with OS creation time checked.
        records=[read_json(self.root/'work/runtime'/name,{}) for name in ['supervisor.json','owner.json','launch.json']]
        for record in records:
            if record.get('root') != str(self.root): continue
            probe=process_info(record.get('pid'),record.get('created'),record.get('started_at'))
            if probe.get('alive') and probe.get('verified'):
                with contextlib.suppress(ProcessLookupError): os.kill(record['pid'],signal.SIGTERM)
        for process in self.commands:
            with contextlib.suppress(subprocess.TimeoutExpired): process.wait(timeout=3)
        time.sleep(.1)
        self.temp.cleanup()

    def action(self,action,**kwargs):
        return control.request(self.root,self.identity,action,**kwargs)

    def view(self):
        return control.snapshot(self.root,self.identity)

    def starts(self):
        path=self.root/'fixture_starts.jsonl'
        return path.read_text().splitlines() if path.exists() else []

    def start_running(self):
        self.action('start')
        return wait_for(lambda:self.view() if self.view()['status']=='running' and self.starts() else None)

    def test_queued_pause_prevents_first_worker(self):
        self.action('pause')
        wait_for(lambda:self.view()['supervisor_probe'].get('verified'))
        time.sleep(.5)
        self.assertEqual(self.starts(),[])
        self.assertTrue(self.view()['gpu_release_confirmed'])
        self.assertEqual(self.view()['control']['desired'],'paused')

    def test_older_queued_resume_cannot_override_newer_pause(self):
        self.action('pause',requested_at_ns=200)
        self.action('resume',requested_at_ns=100)
        wait_for(lambda:self.view()['supervisor_probe'].get('verified'))
        time.sleep(.3)
        self.assertEqual(self.starts(),[])
        self.assertEqual(self.view()['control']['desired'],'paused')

    def test_pause_waits_for_actual_pid_exit_and_resume_does_not_race(self):
        atomic_json(self.root/'fixture_behavior.json',{'pause_tail':1.4})
        before=self.start_running()
        self.action('pause')
        wait_for(lambda:(self.root/'fixture_released').exists())
        self.assertTrue(lock_free(self.root))
        self.assertFalse(read_json(self.root/'work/runtime/owner.json')['active'])
        self.assertFalse(self.view()['gpu_release_confirmed'])
        rejected=self.action('resume')
        self.assertEqual(rejected['control']['desired'],'paused')
        self.assertEqual(len(self.starts()),1)
        wait_for(lambda:self.view()['gpu_release_confirmed'])
        self.action('resume')
        wait_for(lambda:len(self.starts())==2)
        self.assertNotEqual(self.starts()[0],self.starts()[1])

    def test_oom_latches_and_auto_toggle_does_not_unpause(self):
        atomic_json(self.root/'fixture_behavior.json',{'mode':'oom'})
        self.action('start')
        wait_for(lambda:self.view()['status']=='oom_paused')
        self.assertFalse(self.view()['control']['auto_recovery'])
        self.action('toggle-auto')
        time.sleep(.7)
        self.assertEqual(len(self.starts()),1)
        self.assertEqual(self.view()['control']['desired'],'paused')
        atomic_json(self.root/'fixture_behavior.json',{})
        self.action('resume')
        wait_for(lambda:len(self.starts())==2 and self.view()['status']=='running')

    def test_foreign_and_corrupt_records_fail_closed(self):
        self.action('pause',ensure=False)
        path=self.root/'work/runtime/control.json'
        value=read_json(path); value['experiment_instance_id']='f'*32; atomic_json(path,value)
        with self.assertRaises(ValueError): self.action('resume',ensure=False)
        path.write_text('{bad',encoding='utf-8')
        with self.assertRaises(ValueError): self.action('start',ensure=False)
        self.assertEqual(self.starts(),[])

    def test_unresolved_launch_gap_blocks_new_launch(self):
        atomic_json(self.root/'work/runtime/launch.json',{**self.identity,'in_flight':True,'reaped':False,
                    'pid':None,'launch_id':'launch-gap'})
        self.assertFalse(self.view()['gpu_release_confirmed'])
        with self.assertRaises(RuntimeError):self.action('resume',ensure=False)
        self.assertEqual(self.starts(),[])

    def test_detached_supervisor_survives_cli_and_q_is_screen_only(self):
        result=subprocess.run([sys.executable,str(self.root/'tools/control.py'),'--root',str(self.root),'--action','start'],
                              capture_output=True,text=True,timeout=5)
        self.assertEqual(result.returncode,0,result.stderr+result.stdout)
        wait_for(lambda:self.view()['status']=='running')
        pid=self.view()['worker']['pid']
        result=subprocess.run([sys.executable,str(self.root/'tools/dashboard.py'),'--root',str(self.root),'--no-color'],
                              input='q',capture_output=True,text=True,timeout=5)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn('모니터만 종료',result.stdout)
        self.assertEqual(self.view()['worker']['pid'],pid)
        self.assertEqual(self.view()['status'],'running')
        self.assertEqual(self.view()['control']['desired'],'running')

    def test_abrupt_worker_exit_is_not_retried_by_default(self):
        atomic_json(self.root/'fixture_behavior.json',{'mode':'abrupt'})
        self.action('start')
        wait_for(lambda:self.starts())
        wait_for(lambda:self.view()['control']['reason']=='error')
        time.sleep(.5)
        self.assertEqual(len(self.starts()),1)
        self.assertTrue(self.view()['gpu_release_confirmed'])

    def test_actual_training_lock_prevents_second_owner(self):
        self.start_running()
        self.assertFalse(lock_free(self.root))
        result=subprocess.run([sys.executable,str(self.root/'run_training.py'),'train'],capture_output=True,text=True,timeout=5)
        self.assertNotEqual(result.returncode,0)
        self.assertEqual(len(self.starts()),1)

    def test_user_pause_remains_while_toggling_auto(self):
        self.start_running(); self.action('pause')
        wait_for(lambda:self.view()['gpu_release_confirmed'])
        self.action('toggle-auto'); time.sleep(.5)
        self.assertEqual(self.view()['control']['desired'],'paused')
        self.assertEqual(len(self.starts()),1)


class DashboardTests(unittest.TestCase):
    def test_width_and_unknown_scores(self):
        cfg={**DEFAULTS}
        view={'run_id':'a'*16,'status':'paused','message':'일시정지 완료','state':{},'control':{'auto_recovery':False}}
        for width in [60,80,112,124,150]:
            for color in [True,False]:
                result=dashboard.render(view,cfg,width=width,height=48,color=color)
                self.assertTrue(all(dashboard.display_width(line)==width for line in result.splitlines()),(width,result))
                self.assertIn('S 일시정지',result)
                self.assertIn('--',result)
                self.assertNotIn('100.00%',result)

    def test_true_earlystop_does_not_claim_max_epochs(self):
        view={'run_id':'b'*16,'status':'completed','message':'완료',
              'state':{'conditions':[{'sigma':0,'regime':'split_trainable','status':'completed','epochs_ran':35,
                                      'test_accuracy':.931,'canonical_accuracy':.8,'auc':.912,'privacy_feature':27.2}]},'control':{}}
        text=dashboard.render(view,DEFAULTS,width=124,height=60,color=False)
        self.assertIn('저장 35 epoch',text)
        self.assertIn('93.1',text); self.assertIn('80.0',text)
        self.assertIn('27.2',text)

    def test_reconstruction_uses_its_own_progress_and_attack(self):
        state={'phase':'reconstruction','sigma':8,'regime':'split_trainable',
               'epoch':100,'batch':1250,'batches':1250,
               'reconstruction_epoch':7,'reconstruction_epochs':40,
               'reconstruction_batch':3,'reconstruction_batches':21,
               'reconstruction_exposure':'split_feature','reconstruction_attack':'learned_decoder'}
        view={'run_id':'c'*16,'status':'running','message':'복원 진행','state':state,'control':{}}
        text=dashboard.render(view,DEFAULTS,width=124,height=48,color=False)
        self.assertIn('복원 epoch 7/40',text)
        self.assertIn('복원 배치 3/21',text)
        self.assertIn('관측 Conv1 피처맵',text)
        self.assertIn('공격 학습 복원기',text)
        self.assertNotIn('epoch 100/100',text)
        self.assertNotIn('1,250/1,250',text)
        state.update(reconstruction_epoch=None,reconstruction_epochs=None,reconstruction_batch=None,reconstruction_batches=None,
                     reconstruction_attack='attack_suite')
        text=dashboard.render(view,DEFAULTS,width=124,height=48,color=False)
        self.assertIn('복원 배치 --/--',text)
        self.assertIn('복수 공격 비교',text)
        self.assertNotIn('epoch 100/100',text)
        for width,height in [(60,24),(80,30),(124,48)]:
            lines=dashboard.render(view,DEFAULTS,width=width,height=height,color=False).splitlines()
            self.assertTrue(all(dashboard.display_width(line)==width for line in lines))
            self.assertLessEqual(len(lines),height)

    def test_exact_reconstruction_psnr_is_infinite_not_missing(self):
        view={'run_id':'d'*16,'status':'running','message':'복원 진행','control':{},
              'state':{'phase':'reconstruction','reconstruction_photo':{'test_metrics':{'ssim':1.,'mse':0.,'psnr_db':None,'psnr_is_infinite':True}},
                       'reconstruction_feature':{'test_metrics':{'ssim':.9,'psnr_db':22.3,'psnr_is_infinite':False}}}}
        text=dashboard.render(view,DEFAULTS,width=124,height=48,color=False)
        self.assertIn('PSNR ∞ / 22.30 dB',text)
        self.assertEqual(dashboard.psnr_text({}),'--')


if __name__=='__main__':unittest.main()
