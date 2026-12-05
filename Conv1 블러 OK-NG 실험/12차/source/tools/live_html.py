"""Stage12 local read-only live HTML viewer. No control, no training, no remote binding."""
from __future__ import annotations
import argparse,csv,io,json,os,subprocess,time,html,mimetypes
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, unquote, quote

PAGE=r'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>12차 · 실시간 통합 대시보드</title><style>
:root{font:15px/1.58 system-ui,-apple-system,'Malgun Gothic',sans-serif;color:#e8eefc;background:#0a1020}*{box-sizing:border-box}body{margin:0}main{max-width:1430px;margin:auto;padding:20px}header{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px}h1{margin:0;font-size:23px}h2{font-size:16px;margin:0 0 10px}small,.muted{color:#a6b4d1} .tag{background:#243a60;padding:6px 12px;border-radius:99px;color:#bde2fb}section{border:1px solid #273852;background:#141e34;border-radius:14px;padding:16px;margin-top:14px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px}.metric{background:#1c2b45;padding:14px;border-radius:12px}.metric strong{display:block;font-size:26px;color:#f8fbff;font-variant-numeric:tabular-nums}.metric span{display:block;color:#a6b4d1;font-size:13px}.bar{height:12px;background:#253751;border-radius:10px;overflow:hidden;margin:10px 0}.bar i{display:block;background:linear-gradient(90deg,#1c90cb,#48daae);height:100%;width:0}.main{display:grid;grid-template-columns:2fr 1fr;gap:14px}table{width:100%;border-collapse:collapse;font-size:13px;font-variant-numeric:tabular-nums}th,td{border-bottom:1px solid #2b3850;padding:9px 7px;text-align:right;white-space:nowrap}th:first-child,td:first-child{text-align:left}td.na{color:#8796b1}details{border-top:1px solid #293750;margin-top:10px;padding:10px 0}summary{cursor:pointer}select{padding:7px 10px;border-radius:8px;background:#24344e;border:1px solid #475e7e;color:white}a{color:#7bd0f9}code{font-size:12px;color:#99accc;word-break:break-all}#notice{color:#facc91;font-size:12px} @media(max-width:900px){.main{grid-template-columns:1fr}}
</style></head><body><main><header><div><h1>12차 ResNet50 · 고정 10,000장</h1><small>사진 블러 → Conv1 분할/전체 비교 · 현재 연구 실행을 읽기만 합니다</small></div><div><span class="tag" id="status">기록 조회</span> <span class="muted" id="time">--</span></div></header>
<div class="main"><div><section><h2>실행 중인 단계 · 전체 진행</h2><div id="stage">실험 기록 확인 중</div><div class="bar"><i id="allbar"></i></div><div class="muted" id="allprogress"></div><div class="grid" style="margin-top:10px"><div class="metric"><span>현재 분류 Epoch</span><strong id="epoch">0/200</strong></div><div class="metric"><span>현재 배치</span><strong id="batch">0/--</strong></div><div class="metric"><span>완료된 모델 조건</span><strong id="conditions">0/40</strong></div><div class="metric"><span>최적 에폭 · 검증 손실</span><strong id="best">--</strong></div></div><div class="bar"><i id="batchbar"></i></div></section>
<section><h2>마지막으로 저장된 동일 Epoch 결과</h2><div class="grid"><div class="metric"><span>OK 정확도 · 학습</span><strong id="trainok">--</strong></div><div class="metric"><span>NG 정확도 · 학습</span><strong id="trainng">--</strong></div><div class="metric"><span>학습 정확도</span><strong id="train">--</strong></div><div class="metric"><span>검증 정확도</span><strong id="val">--</strong></div><div class="metric"><span>OK 정확도 · 검증</span><strong id="ok">--</strong></div><div class="metric"><span>NG 정확도 · 검증</span><strong id="ng">--</strong></div><div class="metric"><span>검증 AUC</span><strong id="auc">--</strong></div><div class="metric"><span>검증 손실</span><strong id="loss">--</strong></div></div><small id="epochupdated">완료 에폭 기록이 저장되면 갱신됩니다.</small></section>
<section><h2>블러 강도별 실측 · 시험 결과</h2><div style="display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap"><small>OK=특이도 · NG=민감도. 아직 평가하지 않은 수치는 --로 유지.</small><select id="regime"><option value="split_trainable">Conv1 분할학습</option><option value="full_finetune">전체 연결학습</option></select></div><div style="overflow-x:auto"><table><thead><tr><th>σ</th><th>진행</th><th>Epoch</th><th>시험%</th><th>OK%</th><th>NG%</th><th>AUC</th><th>P사진</th><th>P피처</th></tr></thead><tbody id="rows"></tbody></table></div></section></div>
<div><section><h2>GPU · 장치 전체 수치</h2><div class="grid"><div class="metric"><span>GPU 사용률</span><strong id="gpu">--</strong></div><div class="metric"><span>VRAM</span><strong id="vram">--</strong></div><div class="metric"><span>온도 · 전력</span><strong id="temp">--</strong></div><div class="metric"><span>GPU 명칭</span><strong id="gpuname" style="font-size:15px">--</strong></div></div><small>다른 프로세스가 사용하는 GPU 자원도 포함한 값</small></section>
<section><h2>현재 조건의 새 프라이버시 수식</h2><div class="grid" id="newscore"><small>해당 조건의 복원 공격이 끝나면 표시됩니다.</small></div><details><summary>새 지표 계산 기준</summary><small>M1: 피처 복원 오차 - 블러 복원 오차 (부호 있음)<br>M2: 두 노출 경로의 기하평균 보호 지수<br>M3: 균형 정확도 반영한 결합 지수<br>M4: OK·NG 중 취약한 쪽 반영<br>M5: SSIM 기반 구조 비유사도<br>M6: 시험한 공격 중 가장 강한 결과 기준<br>M7: 정확도 하락 5%p 이하에서의 추가 피처 보호 효과<br>M8: 두 노출 중 낮은 보호점수<br>M9: 두 클래스 중 낮은 피처 보호점수<br>M10: 분류 균형정확도와 보수적 프라이버시 점수의 조화평균</small></details></section>
<section><h2>보조 평가 · 정밀한 비교</h2><div id="extra">해당 조건 종료 후 OK/NG 신뢰구간 표시</div><small>원본 계보 부트스트랩은 환자 단위 신뢰구간이 아닙니다.</small><hr><div id="paired">분할/전체 연결 두 방식 완료 후 짝비교</div></section><section><h2>실제 데이터와 결과</h2><p>20강도 × 10,000장 (OK 5,000/NG 5,000) · 강도별 분할을 공유합니다.</p><p id="source">원본 복사와 저장 확인 기록 대기</p><small>새 지표는 탐색용 제안식이며 개인정보 보안 확률이 아닙니다.</small><p><a href="/results">📁 한글 결과·사진·그래프 열기</a> · <a href="/info">연구 경로·상태 정보</a></p><p id="queue">11차 완료 후 자동 시작: 대기 기록 확인</p><p id="audit">실제 PNG 검사: 기록 확인 전</p></section></div></div>
<section><h2>현재 프로세스·데이터 읽기 상태</h2><div id="notice">1초 간격으로 원본 상태 파일을 읽습니다. 값이 기록되지 않았으면 임의로 채우지 않습니다.</div><small>모니터를 닫아도 학습은 중단되지 않습니다. 모니터에서는 학습 제어를 수행하지 않습니다.</small></section></main>
<script>
const $=id=>document.getElementById(id);const f=(n,d=2)=>Number.isFinite(n)?n.toFixed(d):'--';const pct=n=>Number.isFinite(n)?(100*n).toFixed(2)+'%':'--';
const text=(id,v)=>$(id).textContent=v;
function refresh(d){const s=d.status||{}, c=d.config||{}, g=d.gpu||{}, h=d.latest_epoch||{}, dims=d.conditions||[];
 text('status',d.phase_label||'준비');text('time',new Date().toLocaleTimeString('ko-KR'));text('stage',(s.message||'학습 시작 전')+' · '+(s.sigma===null?'준비 중':'σ='+s.sigma)+' · '+(s.regime||''));
 const ep=Number.isInteger(s.epoch)?s.epoch:0;const max=c.epochs||200;const completed=Number.isInteger(s.completed_epoch)?s.completed_epoch:0;
 text('epoch',ep+'/'+max);text('batch',(s.batch??0)+'/'+(s.batches??'--'));
 const n=dims.filter(x=>x.status==='completed').length;const total=(c.sigmas||[]).length*(c.regimes||[]).length||40;
 text('conditions',n+'/'+total); $('allbar').style.width=(100*n/total)+'%'; text('allprogress','완료 '+n+'조건 / '+total+'조건 · '+(100*n/total).toFixed(2)+'%');
 $('batchbar').style.width=(Number.isFinite(s.batch)&&Number.isFinite(s.batches)&&s.batches>0?100*s.batch/s.batches:0)+'%';text('best',(s.best_epoch??'--')+' · '+f(s.best_val_loss,5));
 for (const [id,val] of Object.entries({train:pct(h.train_accuracy),val:pct(h.val_accuracy),ok:pct(h.val_ok_accuracy),ng:pct(h.val_ng_accuracy),auc:f(h.val_auc,4),loss:f(h.val_loss,6),trainok:pct(h.train_ok_accuracy),trainng:pct(h.train_ng_accuracy)}))text(id,val);
 text('epochupdated',h.epoch?'저장 완료: '+h.epoch+'/'+max+' epoch · 학습률 '+f(h.learning_rate,8):'완료 에폭 기록 대기 · 현재 epoch '+ep+'/'+max);
 text('gpu',Number.isFinite(g.utilization)?g.utilization+'%':'--');text('vram',Number.isFinite(g.used)?g.used+' / '+g.total+' MiB':'--');text('temp',(Number.isFinite(g.temp)?g.temp+'℃':'--')+' · '+(Number.isFinite(g.power)?g.power+'W':'--'));text('gpuname',g.name||'--');
 const selected=$('regime').value;const map=new Map(dims.map(x=>[x.regime+':'+x.sigma,x]));$('rows').innerHTML='';for(const sigma of c.sigmas||[]){let r=map.get(selected+':'+sigma)||{};let tr=document.createElement('tr');let values=['σ'+sigma,r.status||'대기',r.epochs_ran??0,pct(r.test_accuracy),pct(r.ok_accuracy),pct(r.ng_accuracy),f(r.auc,3),f(r.privacy_photo,2),f(r.privacy_feature,2)];for(const v of values){let td=document.createElement('td');td.textContent=v; if(v==='--')td.className='na';tr.append(td)}$('rows').append(tr)}
 const nsc=d.scores||{};$('newscore').innerHTML='';for(let i=1;i<=10;i++){const key=Object.keys(nsc).find(x=>x.startsWith('M'+i+'_'));if(!key)continue;let cell=document.createElement('div');cell.className='metric';let title=document.createElement('span');title.textContent=key.split('_').slice(1,-1).join(' ');let val=document.createElement('strong');val.textContent=f(nsc[key],2);cell.append(title,val);$('newscore').append(cell)}
 const e=d.extra||{},cau=e.canonical_source||{},p=d.paired||{};
 text('extra',cau.primary_threshold_0_5?'시험 원본 대표 기준: 정확도 '+pct(cau.primary_threshold_0_5.accuracy)+', OK '+pct(cau.primary_threshold_0_5.ok_accuracy)+' / NG '+pct(cau.primary_threshold_0_5.ng_accuracy)+' · OK 95%구간 '+JSON.stringify(cau.ok_wilson_95)+' · NG 95%구간 '+JSON.stringify(cau.ng_wilson_95)+' · 검증선택 임계값 '+f(e.validation_only?.threshold,3):'해당 조건 최종 시험 평가 후 표시');
 text('paired',p.canonical_n?'동일 원본 '+p.canonical_n+'장 · 분할−전체 정확도 '+f(100*p.delta_split_minus_full?.all,2)+'%p · 원본계보 95% '+JSON.stringify(p.source_group_bootstrap_95?.all):'두 학습 방식이 모두 최종 완료되어야 비교');
 text('queue',(d.queue||{}).state?'11차 완료 후 예약: '+d.queue.state+' · '+(d.queue.reason||''):'11차→12차 자동 시작 예약 없음');
 text('audit',(d.audit||{}).state?'실제 사진 검사: '+d.audit.state:'실제 사진 검사를 아직 실행하지 않음');
 text('source',JSON.stringify(s.dataset_split_counts||{})==='{}'?'원본 계획 기록 대기':JSON.stringify(s.dataset_split_counts));text('notice','기록 갱신: '+(s.updated_at||'대기')+' · '+(d.message||'읽기 전용')+' · 현재 Epoch '+ep+'/'+max+' · 완료 '+completed);
}
async function tick(){try{const r=await fetch('/api',{cache:'no-store'});if(!r.ok)throw Error('HTTP '+r.status);refresh(await r.json())}catch(e){text('notice','상태 조회 실패: '+e.message)}}
$('regime').addEventListener('change',tick);tick();setInterval(tick,1000);
</script></body></html>'''

def read(path,default=None):
    try:return json.loads(Path(path).read_text(encoding='utf-8-sig'))
    except (OSError,ValueError):return default

def probe_gpu():
    try:
        command=['nvidia-smi','--query-gpu=name,utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw','--format=csv,noheader,nounits']
        kw={'creationflags':getattr(subprocess,'CREATE_NO_WINDOW',0)} if os.name=='nt' else {}
        p=subprocess.run(command,capture_output=True,text=True,encoding='utf-8',timeout=2,**kw)
        if p.returncode or not p.stdout.strip():return {}
        cols=next(csv.reader(io.StringIO(p.stdout)))
        if len(cols)<6:return {}
        values=[float(x.strip()) for x in cols[1:6]]
        return {'name':cols[0].strip(),'utilization':values[0],'used':values[1],'total':values[2],'temp':values[3],'power':values[4]}
    except (OSError,ValueError,subprocess.TimeoutExpired,StopIteration):return {}

def collect(root):
    config=read(root/'config.json',{}) or {};state=read(root/'work/runtime/status.json',{}) or {}
    rows=state.get('conditions') or [];run_id=state.get('run_id') or ''
    sigma=state.get('sigma'); regime=state.get('regime')
    hist=state.get('history') or []
    # Saved history is authoritative if state is mid-commit: only show the same completely saved epoch.
    if run_id and sigma is not None and regime in ('split_trainable','full_finetune'):
        from_disk=read(root/f'work/checkpoints/run_{run_id}/{regime}/sigma_{sigma}/history.json',[])
        if isinstance(from_disk,list) and len(from_disk)>len(hist):hist=from_disk
    latest=hist[-1] if hist and isinstance(hist[-1],dict) else {}
    scores=state.get('new_privacy_scores') or {}
    if run_id and sigma is not None and regime:
        saved=read(root/f'work/results/run_{run_id}/{regime}/sigma_{sigma}/12차_새로운_프라이버시_수식.json',{})
        if saved.get('run_id')==run_id and saved.get('sigma')==sigma and saved.get('regime')==regime:
            scores=saved.get('scores') or scores
    extra={};paired={}
    if run_id and sigma is not None and regime:
        saved=read(root/f'work/results/run_{run_id}/{regime}/sigma_{sigma}/12차_보조평가_불확실성.json',{})
        if saved.get('run_id')==run_id and saved.get('sigma')==sigma and saved.get('regime')==regime:
            extra=saved
        saved=read(root/f'04_상세결과_표/블러_{sigma:03d}/12차_분할대전체연결_짝비교.json',{})
        if saved.get('run_id')==run_id and saved.get('sigma')==sigma:paired=saved
    phase={'training':'분류 학습','validation':'에폭 검증','reconstruction':'원본 복원 공격','materializing':'블러 사진 생성','preparing':'준비','completed':'완료','classification':'시험 평가'}.get(state.get('phase'),'상태 확인')
    return {'config':{'epochs':config.get('epochs',200),'sigmas':config.get('sigmas',[]),'regimes':config.get('regimes',[])},
            'status':state,'conditions':rows,'latest_epoch':latest,'scores':scores,'extra':extra,'paired':paired,'queue':read(root/'work/runtime/after11_queue.json',{}),
            'audit':read(root/'04_상세결과_표/12차_실제사진_블러검사.json',{}),
            'phase_label':phase,'gpu':probe_gpu(),
            'message':'GPU 수치는 장치 전체 사용량이며 시험 수치는 해당 평가 후에만 표시됩니다.'}

class Handler(BaseHTTPRequestHandler):
    root=None
    def log_message(self, format, *args): return
    def do_GET(self):
        route=unquote(urlparse(self.path).path)
        # Local read-only explorer, rooted exclusively in human-facing result folders.
        if route=='/results':route='/00_사진과_결과_바로보기.html'
        prefixes=('01_대표사진과_피처맵','02_원본복원_비교','03_논문용_그래프','04_상세결과_표')
        matched=next((x for x in prefixes if route=='/'+x or route.startswith('/'+x+'/')),None)
        if route=='/00_사진과_결과_바로보기.html' or matched:
            target=(self.root/route.lstrip('/')).resolve()
            allowed=(self.root/'00_사진과_결과_바로보기.html').resolve() if not matched else (self.root/matched).resolve()
            if (not target.is_relative_to(self.root.resolve())
                or (target != allowed if not matched else not target.is_relative_to(allowed))):
                self.send_error(403);return
            if target.is_dir():
                items=[]
                for child in sorted(target.iterdir(),key=lambda p:(not p.is_dir(),p.name)):
                    if child.is_symlink() or child.name.startswith('.') or (child.is_file() and child.suffix.lower() not in ('.html','.png','.jpg','.jpeg','.svg','.pdf','.json','.csv','.txt')):continue
                    link=quote('/'+child.relative_to(self.root).as_posix())
                    items.append('<li><a href="'+link+'">'+html.escape(child.name)+('/' if child.is_dir() else '')+'</a></li>')
                page='<html lang="ko"><meta charset="utf-8"><title>12차 결과 목록</title><body style="font:16px/1.8 sans-serif;max-width:940px;margin:3rem auto"><h1>12차 · '+html.escape(target.name)+'</h1><p><a href="/">실시간 대시보드</a> · <a href="/results">결과 모음 첫 화면</a></p><ul>'+''.join(items)+'</ul></body></html>'
                data=page.encode('utf-8');typ='text/html; charset=utf-8'
            elif target.is_file() and target.suffix.lower() in ('.html','.png','.jpg','.jpeg','.svg','.pdf','.json','.csv','.txt'):
                if target.stat().st_size>48*1024*1024:self.send_error(413);return
                data=target.read_bytes();typ=mimetypes.guess_type(str(target))[0] or 'application/octet-stream'
                if target.suffix=='.html':typ='text/html; charset=utf-8'
            else:self.send_error(404);return
            self._write_payload(data,typ);return
        if route=='/':
            data=PAGE.encode('utf-8'); typ='text/html; charset=utf-8'
        elif route=='/api':
            try:data=json.dumps(collect(self.root),ensure_ascii=False,allow_nan=False).encode('utf-8')
            except Exception as exc:data=json.dumps({'error':str(exc)},ensure_ascii=False).encode('utf-8')
            typ='application/json; charset=utf-8'
        elif route=='/info':
            data=json.dumps({'root':str(self.root),'version':'12','viewer_revision':'12차_검증강화_20261122B','read_only':True},ensure_ascii=False).encode('utf-8');typ='application/json; charset=utf-8'
        else:self.send_error(404);return
        self._write_payload(data,typ)
    def _write_payload(self,data,typ):
        self.send_response(200);self.send_header('Content-Type',typ);self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Content-Length',str(len(data)));self.end_headers()
        try:self.wfile.write(data)
        except (BrokenPipeError,ConnectionResetError):pass

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root',required=True);ap.add_argument('--port',type=int,default=18112)
    args=ap.parse_args(); root=Path(args.root).resolve()
    if root.name!='12차' or not (root/'installation.json').is_file(): raise ValueError('설치한 12차 폴더가 아닙니다')
    Handler.root=root
    with ThreadingHTTPServer(('127.0.0.1',args.port),Handler) as server:
        print('12차 HTML 읽기 전용 대시보드: http://127.0.0.1:'+str(args.port),flush=True)
        server.serve_forever(poll_interval=.5)
if __name__=='__main__':main()
