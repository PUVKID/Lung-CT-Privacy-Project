"""Pure HTML rendering for the external, read-only Stage11 live monitor.

No experiment writes, training imports, process signals, HTTP server or network
requests. The publisher owns the external HTML + sibling snapshot.js files.
"""
from __future__ import annotations

from html import escape
from pathlib import Path, PureWindowsPath
from urllib.parse import quote


def _file_uri(root, relative=""):
    value = str(root)
    windows = PureWindowsPath(value)
    path = windows / relative if windows.is_absolute() else Path(value).absolute() / relative
    return path.as_uri()


CSS = r'''
:root{--bg:#f2f5fa;--paper:#fff;--ink:#173047;--muted:#708297;--line:#dce5ef;--teal:#137b7e;--blue:#4168d6;--violet:#795ca9;--amber:#b27b21;--red:#b54b62;--green:#2f8266;--shadow:0 5px 22px #1c3e5608}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.55 "Malgun Gothic","Apple SD Gothic Neo","Noto Sans KR",Arial,sans-serif}button,input,select{font:inherit}a{color:var(--teal);text-underline-offset:3px}button:focus-visible,a:focus-visible,select:focus-visible,summary:focus-visible{outline:3px solid #42b4c1;outline-offset:3px}[hidden]{display:none!important}.wrap{width:min(1460px,calc(100% - 40px));margin:auto}.top{background:linear-gradient(115deg,#142e46,#174454);color:#fff;padding:19px 0}.top-inner{display:flex;align-items:center;justify-content:space-between;gap:18px;flex-wrap:wrap}.brand{display:flex;align-items:center;gap:12px}.brand-mark{width:40px;height:40px;border-radius:12px;background:#ffffff12;border:1px solid #ffffff25;display:grid;place-items:center;color:#8bd4c5}.eyebrow{color:#b7d1e0;letter-spacing:.04em;font-size:11px}.top h1{font-size:22px;letter-spacing:-.04em;line-height:1.3;margin:3px 0 0}.top-right{display:flex;gap:13px;align-items:center;flex-wrap:wrap}.readonly{font-size:11px;color:#bdebdc;background:#ffffff0c;border:1px solid #7ac3b144;padding:4px 10px;border-radius:20px}.button{display:inline-flex;align-items:center;gap:7px;color:#ebfbff;border:1px solid #85b1c366;border-radius:9px;padding:8px 12px;text-decoration:none;background:#ffffff09;font-size:12px}.button:hover{background:#ffffff15}.clock{font-variant-numeric:tabular-nums;color:#cee3ef;font-size:12px}.statusline{display:flex;justify-content:space-between;align-items:center;gap:10px 15px;flex-wrap:wrap;padding:16px 0 12px}.status-badge{display:inline-flex;align-items:center;gap:8px;color:#537489;font-size:13px;font-weight:700}.status-badge::before{content:"";width:8px;height:8px;border-radius:50%;background:currentColor}.status-badge.good{color:var(--green)}.status-badge.warn{color:var(--amber)}.status-badge.bad{color:var(--red)}.ages{display:flex;gap:15px;flex-wrap:wrap;color:var(--muted);font-size:11px;font-variant-numeric:tabular-nums}.ages strong{font-weight:600;color:#536b7d}.alert{border:1px solid #ecd8b5;background:#fff8ec;color:#856b3e;padding:11px 15px;border-radius:10px;font-size:12px;margin-bottom:12px;overflow-wrap:anywhere}.alert.bad{background:#fff1f2;border-color:#edcfd4;color:#955469}.primary{display:grid;grid-template-columns:minmax(0,1.55fr) minmax(310px,1fr);gap:16px}.panel{background:var(--paper);border:1px solid var(--line);border-radius:16px;padding:20px 22px;box-shadow:var(--shadow);min-width:0}.panel-title{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:11px}.panel-title h2{margin:0;font-size:15px;letter-spacing:-.02em}.panel-title .hint{font-size:11px;color:var(--muted)}.condition-label{font-size:11px;color:#527990;font-weight:600}.stage-label{font-size:25px;font-weight:800;letter-spacing:-.04em;line-height:1.4;margin:1px 0 9px;overflow-wrap:anywhere}.progress-head{display:flex;justify-content:space-between;gap:10px;align-items:baseline;margin:8px 0 7px}.progress-count{font-size:15px;font-weight:700;font-variant-numeric:tabular-nums}.percentage{font-size:27px;line-height:1.2;font-weight:800;color:var(--teal);letter-spacing:-.03em;font-variant-numeric:tabular-nums}.track{height:10px;overflow:hidden;border-radius:7px;background:#eaf0f5}.track span{display:block;height:100%;width:0;background:linear-gradient(90deg,#258d88,#77bfa6);border-radius:7px;transition:width .3s ease}.track.unknown{background:repeating-linear-gradient(120deg,#e9eff4,#e9eff4 10px,#f7fafc 10px,#f7fafc 20px)}.track.unknown span{display:none}.progress-caption{margin-top:7px;color:var(--muted);font-size:11px;display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}.live-values{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-top:16px;padding-top:12px;border-top:1px solid #edf1f6}.live-values dt{font-size:10px;color:var(--muted);margin:0 0 4px}.live-values dd{font-size:15px;font-weight:700;margin:0;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}.overall-top{display:flex;gap:18px;align-items:baseline;margin:10px 0 12px}.overall-number{font-size:38px;font-weight:800;letter-spacing:-.05em;line-height:1.1;font-variant-numeric:tabular-nums}.overall-number small{font-size:20px;color:#8b9aa8;font-weight:500;letter-spacing:0}.overall-label{color:#708399;font-size:12px}.overall-extra{display:grid;gap:9px;margin-top:15px;color:#6c8297;font-size:12px}.between{display:flex;justify-content:space-between;gap:10px}.overall-extra strong{font-weight:700;color:#3a5871;font-variant-numeric:tabular-nums}.fine-note{color:#8b9bac;font-size:10px;line-height:1.6;margin:12px 0 0}.hardware{margin-top:16px}.gpu-list{display:grid;gap:11px}.gpu-card{border-top:1px solid #e9eff5;padding-top:12px}.gpu-card:first-child{border-top:0;padding-top:0}.gpu-heading{display:flex;align-items:center;gap:9px;flex-wrap:wrap;font-size:12px;margin-bottom:11px}.gpu-heading b{color:#46637f}.gpu-heading span{color:#8c9bab;font-size:10px}.gpu-grid{display:grid;grid-template-columns:1fr 1.8fr 1fr 1fr;gap:19px}.metric-label{display:block;font-size:10px;color:#7d8fa2;margin-bottom:4px}.metric-value{font-size:23px;font-weight:800;letter-spacing:-.03em;line-height:1.25;font-variant-numeric:tabular-nums}.metric-sub{font-size:10px;color:#8c9aab;margin-top:3px}.memory-track{height:5px;background:#e8eef7;border-radius:4px;overflow:hidden;margin-top:8px}.memory-track span{display:block;background:#6e87ce;height:100%;width:0}.system-row{display:flex;gap:18px;flex-wrap:wrap;border-top:1px solid #edf2f7;padding-top:12px;margin-top:13px;color:#8192a5;font-size:11px;font-variant-numeric:tabular-nums}.system-row strong{color:#466078;font-weight:600;margin-left:5px}.empty{padding:18px 12px;background:#f7fafc;color:#7b8fa2;border:1px dashed #d5e0ec;border-radius:10px;text-align:center;font-size:12px}.table-panel{margin-top:16px;padding-bottom:0;overflow:hidden}.table-tools{display:flex;justify-content:space-between;gap:12px;align-items:center;flex-wrap:wrap;margin-bottom:12px}.filters{display:flex;gap:8px;align-items:center;flex-wrap:wrap}.filters label{font-size:11px;color:#74879a}.filters select{border:1px solid #cedce8;border-radius:8px;color:#33566f;background:white;padding:6px 25px 6px 8px;font-size:12px}.table-note{font-size:10px;color:#8b9bae}.table-scroll{overflow:auto;max-height:440px;margin:0 -22px;border-top:1px solid var(--line)}table{border-collapse:separate;border-spacing:0;width:100%;min-width:1070px;font-variant-numeric:tabular-nums}thead th{position:sticky;top:0;background:#f1f6fa;color:#607990;z-index:1;font-size:10px;font-weight:700;text-align:right;padding:12px 9px;border-bottom:1px solid #dbe6ef;white-space:nowrap}thead th:first-child,thead th:nth-child(2),thead th:nth-child(3){text-align:left}td{font-size:11px;text-align:right;padding:11px 9px;border-bottom:1px solid #edf1f5;white-space:nowrap}td:first-child,td:nth-child(2),td:nth-child(3){text-align:left}td:first-child{font-weight:800;color:#375b73}tbody tr.active{background:#eef8f5}tbody tr:hover{background:#f2f6fc}tbody tr.active:hover{background:#e5f4ee}.row-status{font-size:10px;border-radius:5px;padding:3px 6px;background:#eef3f8;color:#7a8da1;display:inline-block}.row-status.completed{background:#e6f5ed;color:#438365}.row-status.running{background:#e6effc;color:#426ea7}.row-status.failed{background:#fff0f2;color:#b36275}.row-status.stopped{background:#fff5e6;color:#ad7f3f}.table-foot{padding:10px 0;font-size:10px;color:#899cad}.secondary{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:16px;margin-top:16px}.details-panel{padding:0;overflow:hidden}.details-panel>summary{cursor:pointer;padding:16px 20px;font-size:13px;font-weight:700;list-style-position:inside}.details-content{border-top:1px solid #edf2f7;padding:17px 20px}.keyvalues{display:grid;grid-template-columns:minmax(100px,130px) minmax(0,1fr);gap:9px 12px;margin:0}.keyvalues dt{font-size:11px;color:#7c8fa1}.keyvalues dd{margin:0;color:#426078;font-size:12px;overflow-wrap:anywhere;font-variant-numeric:tabular-nums}.spark{height:90px;width:100%;display:block}.spark-legend{display:flex;gap:14px;font-size:11px;margin-bottom:10px}.spark-legend span::before{content:"";display:inline-block;width:14px;height:3px;margin-right:5px;vertical-align:middle;background:#258d88}.spark-legend span:last-child::before{background:#6b7ec4}.chart-empty{color:#8296a8;font-size:12px}.loss-caption{font-size:10px;color:#8699aa;margin-top:7px}.recon-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}.recon-card{border:1px solid #e0e8f1;border-radius:10px;padding:13px}.recon-card h3{margin:0 0 10px;font-size:12px}.recon-card dl{grid-template-columns:1fr 1fr;font-size:11px}.event-list{margin:0;padding:0;list-style:none;max-height:230px;overflow:auto}.event-list li{padding:8px 0;border-bottom:1px solid #edf1f5;font-size:11px;color:#677f94;overflow-wrap:anywhere}.event-list time{color:#95a4b4;font-size:10px;display:block}.event-list li:last-child{border:0}.warning-list{margin:0;padding-left:19px;font-size:11px;color:#9c8054;overflow-wrap:anywhere}.footer{color:#8b9cac;font-size:10px;line-height:1.7;margin:18px 0 27px;display:flex;gap:10px 18px;justify-content:space-between;flex-wrap:wrap}.footer a{color:#7692a6}.monospace{font-family:Consolas,"Malgun Gothic",monospace}.path{overflow-wrap:anywhere}.status-message{font-size:11px;color:#8193a3;max-height:38px;overflow:hidden;overflow-wrap:anywhere;margin-top:9px}.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
@media(max-width:1100px){.wrap{width:calc(100% - 30px)}.panel{padding:17px 18px}.stage-label{font-size:22px}.live-values{gap:7px}.live-values dd{font-size:13px}.table-scroll{margin:0 -18px}.gpu-grid{gap:15px}.metric-value{font-size:21px}}
@media(max-width:800px){.primary,.secondary{grid-template-columns:1fr}.gpu-grid{grid-template-columns:1fr 1.5fr;gap:15px}.overall-extra{grid-template-columns:1fr 1fr;gap:10px 20px}.top-right{gap:8px}.clock{display:none}.live-values dd{font-size:15px}.stage-label{font-size:24px}.system-row{gap:11px}.recon-grid{grid-template-columns:1fr}}
@media(max-width:520px){.wrap{width:calc(100% - 22px)}.top{padding:15px 0}.top h1{font-size:20px}.brand-mark{width:35px;height:35px}.panel{padding:16px}.statusline{align-items:flex-start}.ages{gap:6px 12px}.live-values{grid-template-columns:1fr 1fr}.metric-value{font-size:22px}.overall-extra{grid-template-columns:1fr}.table-scroll{margin:0 -16px}.readonly{display:none}.filters{gap:7px}.filters select{font-size:11px}.table-note{width:100%}.secondary{gap:12px}.details-content{padding:15px}.keyvalues{grid-template-columns:95px minmax(0,1fr)}}
.condition-details-panel{grid-column:1/-1}.condition-detail-toolbar{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin-bottom:15px}.condition-detail-toolbar label{font-size:12px;color:#6f8599}.condition-detail-toolbar select{min-width:240px;max-width:100%;padding:8px 12px;border:1px solid #cddbe8;border-radius:8px;color:#365b74;background:white}.detail-title{font-size:12px;font-weight:700;color:#52768b}.detail-metrics{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-bottom:16px}.detail-metric{padding:11px 13px;border:1px solid #e0e8f0;border-radius:10px;background:#fafcfe;min-width:0}.detail-metric dt{font-size:10px;color:#7c91a3;margin-bottom:4px}.detail-metric dd{font-size:16px;font-weight:700;color:#375f79;margin:0;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}.confusion-layout{display:grid;grid-template-columns:minmax(260px,.9fr) minmax(0,1.5fr);gap:17px;margin:16px 0}.mini-heading{margin:0 0 9px;font-size:12px;font-weight:700;color:#58768c}.confusion-table{min-width:0;width:100%;border-collapse:collapse;border:1px solid #dce6ef}.confusion-table th,.confusion-table td{position:static;padding:11px;font-size:11px;border:1px solid #e3ebf3;text-align:center;background:#fbfdff}.confusion-table th{background:#eef4f9;color:#6c8398}.confusion-table td{font-size:16px;font-weight:700;color:#416b83}.confusion-table td.correct{background:#eaf6f0}.raw-details{margin-top:13px;border-top:1px solid #e6edf4;padding-top:11px;font-size:11px;color:#71869a}.raw-details summary{cursor:pointer}.raw-details pre{white-space:pre-wrap;overflow-wrap:anywhere;max-height:280px;overflow:auto;font:11px/1.65 Consolas,"Malgun Gothic",monospace;background:#f6f9fc;border:1px solid #e2eaf2;border-radius:8px;padding:13px;color:#617d93}.detail-recon{margin-top:14px}.detail-note{margin:7px 0 0;color:#8a9eae;font-size:10px}@media(max-width:900px){.detail-metrics{grid-template-columns:repeat(3,minmax(0,1fr))}.confusion-layout{grid-template-columns:1fr}}@media(max-width:520px){.detail-metrics{grid-template-columns:repeat(2,minmax(0,1fr))}.condition-detail-toolbar select{min-width:0;width:100%}}
.completed-epoch-panel{margin-top:14px;border-top:3px solid #5aa399;padding-top:13px;padding-bottom:13px}.completed-epoch-panel .panel-title{margin-bottom:9px}.epoch-number{color:#248477;font-weight:800;margin-left:8px}.epoch-metrics{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:12px;margin:0}.epoch-metrics dt{font-size:11px;color:#6c8698;margin-bottom:4px}.epoch-metrics dd{font-size:21px;font-weight:800;letter-spacing:-.025em;font-variant-numeric:tabular-nums;margin:0;color:#315e73;overflow-wrap:anywhere}.epoch-metrics dd.accuracy-value{color:#137c72}.epoch-note{font-size:10px;color:#8097a8;margin-top:8px}.epoch-history-scroll{overflow:auto;max-height:315px;margin-top:11px;border:1px solid #dce6ef;border-radius:9px}.epoch-history{min-width:540px}.epoch-history th,.epoch-history td{font-size:10px;padding:9px 7px}.epoch-history td{text-align:right}.epoch-history th:first-child,.epoch-history td:first-child{text-align:left}.table-scroll>table{min-width:1190px}@media(max-width:900px){.epoch-metrics{grid-template-columns:repeat(3,minmax(0,1fr));gap:11px}}@media(max-width:520px){.epoch-metrics{grid-template-columns:repeat(2,minmax(0,1fr))}.completed-epoch-panel .panel-title{flex-wrap:wrap}.epoch-metrics dd{font-size:20px}}
.audit-panel{margin-top:16px}.audit-panel.failed{border-color:#dd97a5}.audit-panel.failed>summary{color:#a3445d}.audit-summary{font-size:11px;font-weight:500;color:#708a9b;margin-left:10px}.audit-message{margin:0 0 12px;color:#527287;font-size:12px;overflow-wrap:anywhere}.audit-progress-head{display:flex;justify-content:space-between;align-items:baseline;gap:12px;margin-bottom:8px}.audit-progress-head strong{font-size:17px;color:#416778;font-variant-numeric:tabular-nums}.audit-progress-head small{font-size:11px;font-weight:400;color:#8195a4;margin-left:8px}.audit-progress-head .percentage{font-size:23px}.audit-scope{font-size:11px;color:#7b92a3;margin:8px 0 13px;overflow-wrap:anywhere}.audit-checks{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:13px 0}.audit-check{padding:11px 12px;border:1px solid #e1e9ef;border-radius:9px;background:#fafcfe;min-width:0}.audit-check h3{font-size:12px;margin:0 0 6px;color:#4c7085}.audit-check h3 .row-status{margin-left:8px}.audit-check p{margin:4px 0 0;font-size:11px;color:#7891a1;overflow-wrap:anywhere}.audit-stage-scroll{max-height:370px;overflow:auto;border:1px solid #dce6ef;border-radius:9px;margin-top:12px}.audit-stage-table{min-width:860px}.audit-stage-table th,.audit-stage-table td{padding:10px 8px;font-size:10px}.audit-stage-table td{font-variant-numeric:tabular-nums}.audit-errors{padding:12px 14px;border:1px solid #ebbdc6;background:#fff5f6;border-radius:9px;margin-top:13px;color:#a35268}.audit-errors h3{font-size:12px;margin:0 0 6px}.audit-errors ul,.audit-limitations{margin:0;padding-left:18px;font-size:11px;overflow-wrap:anywhere}.audit-errors li{margin-bottom:5px}.audit-errors code{display:block;color:#9b6171;font-size:10px;white-space:pre-wrap;overflow-wrap:anywhere}.audit-limitations{margin-top:12px;color:#8494a2}@media(max-width:650px){.audit-checks{grid-template-columns:1fr}.audit-summary{display:block;margin:5px 0 0 16px}.audit-progress-head small{display:block;margin:3px 0 0}}
.audit-state-scopes{display:flex;flex-wrap:wrap;gap:7px 11px;margin:0 0 13px}.audit-state-scopes span{font-size:11px;color:#526f85;background:#f0f5f9;border:1px solid #dce7ef;border-radius:7px;padding:5px 9px}.audit-report-links{display:flex;flex-wrap:wrap;gap:8px 18px;font-size:11px;margin:14px 0 0}.audit-report-links span{color:#8498a8}
'''


CSS += r'''
.gallery-panel{margin-top:16px}.gallery-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-top:14px}.gallery-card{cursor:pointer;border:1px solid var(--line);border-radius:10px;background:var(--paper);color:var(--ink);padding:9px;text-align:left;overflow:hidden}.gallery-card:hover{border-color:var(--blue)}.gallery-card img{width:100%;height:155px;object-fit:contain;display:block;background:#0c1018;border-radius:6px}.gallery-card strong,.gallery-card span{display:block;margin-top:7px;font-size:12px}.gallery-card span{color:var(--muted);font-size:10px}.gallery-modal{width:min(1100px,94vw);max-height:94vh;overflow:auto;color:var(--ink);background:var(--paper);border:1px solid var(--line);border-radius:14px;padding:20px}.gallery-modal::backdrop{background:#030812cc}.gallery-modal header{display:flex;justify-content:space-between;gap:15px;align-items:center}.gallery-modal h2{margin:0;font-size:18px}.gallery-modal img{display:block;width:100%;max-height:65vh;object-fit:contain;background:#0c1018;margin:12px 0}.gallery-modal p{overflow-wrap:anywhere}.gallery-close{color:var(--ink);background:var(--bg);border:1px solid var(--line);padding:9px 14px;border-radius:8px;cursor:pointer}.epoch-arrived circle:last-child{animation:epoch-pulse .9s ease-out}@keyframes epoch-pulse{0%{stroke:var(--violet);stroke-width:9}100%{stroke-width:2}}@media(prefers-reduced-motion:reduce){.epoch-arrived circle:last-child{animation:none}}@media(max-width:850px){.gallery-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:450px){.gallery-grid{grid-template-columns:1fr}.gallery-card img{height:210px}}

'''

CSS += r'''
:root{--teal:#4168d6;--blue:#4168d6;--violet:#8556bc}
body,button,input,select{font-family:"NanumGothic","나눔고딕","Malgun Gothic",sans-serif;font-weight:700}
.accuracy-panel{margin:0 0 16px}.accuracy-panel h2{font-size:20px}.plot-scroll{overflow:auto;margin:12px 0}.accuracy-svg{display:block;width:100%;height:auto;max-height:340px}.plot-grid{stroke:var(--line);stroke-width:1}.plot-label{fill:var(--muted);font-size:12px}.plot-legend{display:flex;gap:18px;flex-wrap:wrap;font-size:12px}.plot-blue{color:var(--blue)}.plot-violet{color:var(--violet)}.plot-cell-note{display:block;font-size:10px;color:var(--muted);white-space:normal}.accuracy-table{min-width:620px}.accuracy-table td,.accuracy-table th{text-align:left!important;white-space:normal}.sigma-link{border:1px solid var(--line);background:var(--paper);color:var(--blue);padding:4px 12px;border-radius:6px;cursor:pointer}.sigma-link:hover{background:var(--bg)}.accuracy-tools{display:flex;gap:10px;align-items:center;flex-wrap:wrap}.accuracy-tools select{color:var(--ink);background:var(--paper);border:1px solid var(--line);padding:7px;border-radius:7px}.track span{background:linear-gradient(90deg,#4168d6,#9271c5)}
html[data-theme=dark]{color-scheme:dark;--bg:#111923;--paper:#1b2735;--ink:#e1eaf4;--muted:#b2c2d3;--line:#3c4e63;--blue:#93b3ff;--violet:#d0a6ff;--teal:#93b3ff;--amber:#efc16e;--red:#ffa4b6;--green:#9cd7c2;--shadow:none}
html[data-theme=dark] .top{background:linear-gradient(115deg,#18283e,#242c49)}
html[data-theme=dark] :is(.panel,.ages,.footer,.status-message,.table-foot,.fine-note,.detail-note,.epoch-note,.audit-message,.audit-scope,.audit-limitations,.chart-empty,.loss-caption,.condition-label,.detail-title,.mini-heading,.keyvalues dd,.keyvalues dt,.overall-label,.overall-extra,.metric-label,.metric-sub,.system-row,.event-list li,.event-list time,.warning-list,.audit-summary,.gpu-heading,.gpu-heading b,.gpu-heading span){color:var(--muted)}
html[data-theme=dark] :is(h2,h3,strong,.stage-label,.progress-count,.overall-number,.metric-value,.live-values dd,.detail-metric dd,.epoch-metrics dd,td:first-child,.audit-check h3,.audit-progress-head strong){color:var(--ink)}
html[data-theme=dark] :is(select,.empty,.detail-metric,.recon-card,.audit-check,.raw-details pre,.confusion-table td,.confusion-table th,.audit-state-scopes span,thead th){background:#233246;color:var(--ink);border-color:var(--line)}
html[data-theme=dark] :is(td,th,.details-content,.system-row,.live-values,.gpu-card,.raw-details,.epoch-history-scroll,.audit-stage-scroll,.event-list li,.table-scroll,.recon-card){border-color:var(--line)}
html[data-theme=dark] tbody tr.active{background:#2c3a55}html[data-theme=dark] tbody tr:hover{background:#35445e}
html[data-theme=dark] .confusion-table td.correct{background:#294849;color:#e4f5ee}
html[data-theme=dark] :is(.track,.memory-track){background:#384a60}html[data-theme=dark] .track.unknown{background:repeating-linear-gradient(120deg,#26394c,#26394c 10px,#34495d 10px,#34495d 20px)}
html[data-theme=dark] :is(.alert,.audit-errors){background:#3d3040;color:#ffd0dc;border-color:#916277}html[data-theme=dark] .alert:not(.bad){background:#3d3525;color:#f1d5a7;border-color:#8c7346}
html[data-theme=dark] .row-status{background:#344459;color:#d2deeb}html[data-theme=dark] .row-status.completed{background:#284b43;color:#c0eadc}html[data-theme=dark] .row-status.running{background:#2d4268;color:#c1d4ff}html[data-theme=dark] .row-status.failed{background:#563746;color:#ffcad7}html[data-theme=dark] .row-status.stopped{background:#55452d;color:#f8d8a6}
@media(max-width:520px){.accuracy-panel h2{font-size:18px}.accuracy-tools{align-items:flex-start}.accuracy-tools select{max-width:100%}.plot-scroll{margin-left:-6px;margin-right:-6px}}

'''

CSS += r'''
.wrap{width:min(1680px,calc(100% - 48px))}.workspace-grid{display:grid;grid-template-columns:218px minmax(0,1fr);gap:26px;align-items:start;margin:6px 0 24px}.workspace-sidebar{position:sticky;top:20px;border:1px solid var(--line);background:var(--paper);border-radius:16px;padding:20px 12px}.sidebar-title{font-size:14px;padding:0 10px;color:var(--ink)}.sidebar-caption,.sidebar-footnote{font-size:11px;line-height:1.7;color:var(--muted);padding:0 10px;margin:7px 0 16px}.sidebar-footnote{margin:20px 0 0;padding-top:14px;border-top:1px solid var(--line)}.workspace-tabs{display:flex;flex-direction:column;gap:6px}.workspace-tab{display:flex;align-items:center;gap:12px;min-height:48px;border:1px solid transparent;border-radius:10px;background:transparent;color:var(--muted);padding:11px 12px;text-align:left;cursor:pointer;font-size:13px;line-height:1.4;transition:background .15s,border-color .15s}.tab-icon{font-size:17px;line-height:1;width:22px;text-align:center;color:var(--blue)}.workspace-tab:hover{background:var(--bg);color:var(--ink)}.workspace-tab[aria-selected=true]{background:#edf1fe;color:#2e4fae;border-color:#d1dcfc}.workspace-tab:focus-visible{outline:3px solid var(--blue);outline-offset:2px}.workspace-content,.workspace-view{min-width:0}.view-heading{padding:5px 2px 18px}.view-kicker{font-size:10px;letter-spacing:.08em;color:var(--blue);margin-bottom:5px}.view-heading h2{margin:0;font-size:25px;line-height:1.4;letter-spacing:-.035em;color:var(--ink)}.view-heading p{margin:7px 0 0;font-size:12px;color:var(--muted)}.workspace-view>.panel,.workspace-view>.primary{margin-top:0;margin-bottom:16px}.workspace-view>details.panel{margin-bottom:16px}.workspace-view>details.panel>.details-content{padding:20px}.workspace-view .panel-title h2{font-size:16px}.workspace-view .accuracy-panel .panel-title h2{font-size:20px}.workspace-view .accuracy-svg{max-height:360px}.workspace-view .table-scroll{max-height:560px}.workspace-view .gallery-grid{grid-template-columns:repeat(3,minmax(0,1fr))}.workspace-view .gallery-card img{height:180px}.workspace-view .gallery-card{padding:12px}.workspace-view .gallery-card strong{line-height:1.7}.workspace-view .gallery-card span{line-height:1.7}.field-control{display:flex;flex-direction:column;align-items:stretch;gap:6px;min-width:130px;max-width:100%;flex:0 1 auto}.field-control>label{font-size:11px!important;line-height:1.5;color:var(--muted)!important;margin:0;white-space:normal}.accuracy-tools,.filters,.condition-detail-toolbar{gap:12px 16px;align-items:flex-end;padding:3px 0}.condition-detail-toolbar .field-control{min-width:260px}.field-control select,select{appearance:none;-webkit-appearance:none;min-height:44px;height:44px;line-height:1.4;border:1px solid #c7d4e5!important;border-radius:10px!important;padding:10px 40px 10px 13px!important;background-color:var(--paper)!important;color:var(--ink)!important;font-size:12px!important;font-weight:700!important;cursor:pointer;max-width:100%;min-width:0;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16' viewBox='0 0 16 16'%3E%3Cpath d='m4 6 4 4 4-4' fill='none' stroke='%236c7f99' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E")!important;background-repeat:no-repeat!important;background-position:right 13px center!important;box-shadow:0 1px 2px #19385805;transition:border-color .15s,box-shadow .15s}select:hover{border-color:var(--blue)!important}select:focus-visible{outline:0!important;border-color:var(--blue)!important;box-shadow:0 0 0 3px #6386df33!important}select:disabled{opacity:.55;cursor:not-allowed;background-color:var(--bg)!important;box-shadow:none}.theme-toggle,.gallery-close,.sigma-link{min-height:44px}.workspace-view details>summary{min-height:44px;padding-top:13px;padding-bottom:13px;cursor:pointer}.workspace-view details>summary:hover{color:var(--blue)}html[data-theme=dark] .workspace-tab[aria-selected=true]{background:#293b61;color:#d4e1ff;border-color:#4a6394}html[data-theme=dark] select{border-color:#4a5e78!important;box-shadow:none}html[data-theme=dark] select:focus-visible{box-shadow:0 0 0 3px #93b3ff35!important}.top-right #theme-toggle{cursor:pointer;min-height:44px}.gallery-modal header{position:sticky;top:-20px;padding:12px 0;background:var(--paper);z-index:2}.gallery-modal .gallery-close:focus-visible{outline:3px solid var(--blue);outline-offset:2px}
@media(max-width:1200px){.workspace-grid{grid-template-columns:190px minmax(0,1fr);gap:18px}.workspace-view .primary{grid-template-columns:1fr}.workspace-view .gallery-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:900px){.wrap{width:calc(100% - 28px)}.workspace-grid{display:block}.workspace-sidebar{position:static;padding:10px;margin-bottom:20px;border-radius:12px}.sidebar-title,.sidebar-caption,.sidebar-footnote{display:none}.workspace-tabs{flex-direction:row;overflow:auto;gap:6px;padding:3px}.workspace-tab{flex:0 0 auto;white-space:nowrap;min-height:44px;font-size:12px;padding:9px 12px}.tab-icon{width:auto;font-size:15px}.view-heading h2{font-size:23px}.workspace-view .primary{grid-template-columns:1fr}.field-control{flex:1 1 150px}.condition-detail-toolbar .field-control{min-width:0;flex-basis:100%}.workspace-view .accuracy-svg{max-height:340px}}
@media(max-width:520px){.wrap{width:calc(100% - 22px)}.workspace-view .gallery-grid{grid-template-columns:1fr}.field-control{flex-basis:calc(50% - 12px);min-width:0}.accuracy-tools,.filters{width:100%;gap:12px}.field-control select{width:100%}.view-heading{padding-bottom:14px}.view-heading p{font-size:11px;line-height:1.8}.workspace-sidebar{margin-bottom:16px}.workspace-view>.panel{padding:16px}.workspace-view>details.panel{padding:0}.workspace-view .detail-metrics{grid-template-columns:repeat(2,minmax(0,1fr))}.workspace-view .gallery-card img{height:220px}}
@media(prefers-reduced-motion:reduce){.workspace-tab,select{transition:none}}

'''

CSS += r'''
.gallery-tools{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr));align-items:end;gap:14px 16px;padding:8px 0 4px}.gallery-tools .field-control{min-width:0;width:100%;max-width:none;gap:7px}.gallery-tools select{width:100%}.gallery-tools .field-control>label{padding-left:2px}@media(max-width:650px){.gallery-tools{grid-template-columns:repeat(2,minmax(0,1fr));gap:14px 12px}.gallery-tools .field-control:has(#gallery-category){grid-column:1/-1}}@media(max-width:360px){.gallery-tools{grid-template-columns:1fr}.gallery-tools .field-control:has(#gallery-category){grid-column:auto}}
'''

CSS += r'''
.accuracy-tip{position:fixed;z-index:1000;width:330px;max-width:calc(100vw - 20px);max-height:calc(100dvh - 20px);overflow:auto;background:var(--paper);color:var(--ink);border:1px solid var(--line);border-top:3px solid var(--blue);border-radius:15px;padding:17px 18px;box-shadow:0 14px 46px #162c4c26;pointer-events:auto;font-size:12px;line-height:1.65}.accuracy-tip-kicker{color:var(--blue);font-size:10px;letter-spacing:.04em;margin-bottom:5px}.accuracy-tip-title{display:block;color:var(--ink);font-size:13px;line-height:1.6}.accuracy-tip-value{font-size:30px;line-height:1.35;letter-spacing:-.04em;color:var(--blue);margin:7px 0 12px}.accuracy-tip-fields{display:grid;grid-template-columns:95px minmax(0,1fr);gap:6px 12px;margin:0;padding-top:12px;border-top:1px solid var(--line);font-variant-numeric:tabular-nums}.accuracy-tip-fields dt{color:var(--muted);font-size:10px}.accuracy-tip-fields dd{margin:0;color:var(--ink);font-size:11px;overflow-wrap:anywhere}.accuracy-tip-note{font-size:10px;line-height:1.8;color:var(--muted);margin:12px 0 0;padding-top:10px;border-top:1px solid var(--line)}.accuracy-point{cursor:pointer;outline:none}.accuracy-point-target{pointer-events:all}.accuracy-point-dot{pointer-events:none}.accuracy-point:hover .accuracy-point-dot,.accuracy-point:focus-visible .accuracy-point-dot{stroke:var(--ink);stroke-width:3}.accuracy-point:focus-visible .accuracy-point-target{fill:#7c9df22b;stroke:var(--blue);stroke-width:2}html[data-theme=dark] .accuracy-tip{box-shadow:0 18px 50px #0007}@media(max-width:520px){.accuracy-tip{width:300px;padding:14px 15px}.accuracy-tip-value{font-size:26px;margin:5px 0 9px}.accuracy-tip-fields{gap:4px 10px}.accuracy-tip-note{margin-top:9px;font-size:10px}}@media(max-height:480px){.accuracy-tip{padding:10px 14px}.accuracy-tip-value{font-size:22px;margin:3px 0}.accuracy-tip-fields{gap:2px 10px;padding-top:5px}.accuracy-tip-note{margin-top:5px;padding-top:5px;line-height:1.5}}

'''

SCRIPT = r'''
(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const text = (id, value) => { const element = $(id); if (element) element.textContent = value === null || value === undefined ? "—" : String(value); };
  const object = value => value && typeof value === "object" && !Array.isArray(value) ? value : {};
  const list = value => Array.isArray(value) ? value : [];
  const number = value => typeof value === "number" && Number.isFinite(value) ? value : null;
  const positive = value => number(value) !== null && value >= 0 ? value : null;
  const percent = value => number(value) !== null && value >= 0 && value <= 100 ? value : null;
  const fraction = value => number(value) !== null && value >= 0 && value <= 1 ? value : null;
  const integer = value => positive(value) !== null && Number.isInteger(value) ? value.toLocaleString("ko-KR") : "—";
  const fixed = (value, digits = 2) => number(value) === null ? "—" : value.toFixed(digits);
  const pct = value => percent(value) === null ? "—" : value.toFixed(1) + "%";
  const accuracy = value => fraction(value) === null ? "—" : (value * 100).toFixed(1);
  const bounded = value => fraction(value) === null ? "—" : value.toFixed(4);
  const ssimValue = value => number(value) !== null && value >= -1 && value <= 1 ? value.toFixed(4) : "—";
  const score = value => percent(value) === null ? "—" : value.toFixed(2);
  const gib = value => positive(value) === null ? "—" : (value / 1073741824).toFixed(1);
  const errorValue = value => positive(value) === null ? "—" : value === 0 ? "0" : value < 0.0001 ? value.toExponential(2) : value.toFixed(5);
  const regimes = {split_trainable:"Conv1 분할",full_finetune:"전체 연결"};
  const statuses = {pending:"대기",ready:"준비",running:"학습 중",training:"학습 중",completed:"완료",stopped:"중단",paused:"일시정지",failed:"오류",classification:"분류 평가",reconstruction:"복원 평가",graphs:"그래프 생성",preparing:"준비",materializing:"사진 생성"};
  const phases = {source_inventory:"원본 확인",source_copy:"원본 복사",source_grouping:"원본 계보 분류",source_ready:"원본 준비 완료",stage_images:"블러 PNG 생성",stage_verification:"저장 PNG 검증",stage_ready:"사진 준비 완료",materializing:"블러 PNG 생성",training:"분류 모델 학습",validation:"검증 데이터 평가",classification:"최종 분류 평가",reconstruction:"원본 복원 평가",visualization:"대표 사진·피처맵 저장",graphs:"결과 그래프 생성",preparing:"실험 준비",initializing:"모델 초기화",completed:"실험 완료",paused:"일시정지",failed:"오류 확인"};
  const desired = {running:"실행 요청",paused:"일시정지 요청"};
  let snapshot = null, loaderBusy = false, loaderSequence = 0, loaderFailure = "", lastTableKey = "";
  function node(tag, className, value) {
    const element = document.createElement(tag);
    if (className) element.className = className;
    if (value !== undefined && value !== null) element.textContent = String(value);
    return element;
  }
  function duration(value) {
    if (positive(value) === null) return "—";
    const seconds = Math.floor(value);
    if (seconds < 60) return seconds + "초";
    if (seconds < 3600) return Math.floor(seconds / 60) + "분 " + seconds % 60 + "초";
    return Math.floor(seconds / 3600) + "시간 " + Math.floor(seconds % 3600 / 60) + "분";
  }
  function age(value) {
    if (positive(value) === null) return "확인 대기";
    return value < 1 ? "방금" : duration(value) + " 전";
  }
  function recordTime(value) {
    if (typeof value !== "string") return "—";
    const date = new Date(value);
    return Number.isFinite(date.getTime()) ? date.toLocaleString("ko-KR", {hour12:false,timeZone:"Asia/Seoul"}) + " KST" : value;
  }
  function currentUnit(value) {
    return ({images:"장",image:"장",files:"개",batches:"배치",batch:"배치",epochs:"회",epoch:"회",records:"개",groups:"그룹"})[value] || (typeof value === "string" && value ? value : "단위");
  }
  function setProgress(id, value) {
    const track = $(id), fill = $(id + "-fill"), known = percent(value) !== null;
    track.classList.toggle("unknown", !known);
    if (known) { fill.style.width = value + "%"; track.setAttribute("aria-valuenow", String(value)); }
    else { fill.style.width = "0%"; track.removeAttribute("aria-valuenow"); }
    track.setAttribute("aria-valuetext", known ? pct(value) : "전체량이 기록되지 않아 진행률을 계산할 수 없음");
  }
  function processText(value) {
    const item = object(value), pid = positive(item.pid) === null ? "PID 미확인" : "PID " + integer(item.pid);
    if (item.alive === true && item.identity_verified === true) return pid + " · 해당 프로세스 실행 확인";
    if (item.alive === false) return pid + " · 종료 관측";
    if (item.alive === true) return pid + " · PID는 있으나 해당 실행인지 확인되지 않음";
    return pid + " · 실행 여부 확인 대기";
  }
  function totalCount(value) {
    if(positive(value)!==null&&Number.isInteger(value))return value;
    const counts=object(value);
    if(positive(counts.total)!==null&&Number.isInteger(counts.total))return counts.total;
    if([counts.OK,counts.NG].every(item=>positive(item)!==null&&Number.isInteger(item)))return counts.OK+counts.NG;
    const values=Object.values(counts);
    return values.length&&values.every(item=>positive(item)!==null&&Number.isInteger(item))?values.reduce((sum,item)=>sum+item,0):null;
  }
  function splitCount(value) {
    const count=totalCount(value),counts=object(value);
    if(count===null)return "분할 수 기록 없음";
    return integer(count)+"장"+([counts.OK,counts.NG].every(item=>positive(item)!==null&&Number.isInteger(item))?" · OK "+integer(counts.OK)+" / NG "+integer(counts.NG):"");
  }
  function observedAge() {
    if (!snapshot) return null;
    const stamp = Date.parse(snapshot.observed_at);
    return Number.isFinite(stamp) ? Math.max(0, (Date.now() - stamp) / 1000) : null;
  }
  function refreshStatus() {
    text("page-clock", new Date().toLocaleTimeString("ko-KR", {hour12:false,timeZone:"Asia/Seoul"}) + " KST");
    if (!snapshot) {
      text("status-badge", loaderFailure ? "모니터 자료를 기다리는 중" : "첫 상태 수집 대기");
      text("monitor-age", "아직 수집되지 않음");
      if (loaderFailure) { $("alert").hidden = false; text("alert", loaderFailure); }
      return;
    }
    const monitor = object(snapshot.monitor), state = object(snapshot.state), current = object(snapshot.current);
    const process = object(monitor.process_state), seconds = observedAge();
    const staleMonitor = seconds !== null && seconds > 3.5;
    text("monitor-age", age(seconds));
    const sourceStamp = Date.parse(current.record_updated_at || state.updated_at || "");
    const sourceAge = Number.isFinite(sourceStamp) ? Math.max(0, (Date.now() - sourceStamp) / 1000)
      : positive(current.record_age_seconds) === null || seconds === null ? null : current.record_age_seconds + seconds;
    text("source-age", age(sourceAge));
    let headline = "학습 기록 확인 대기", tone = "", alerts = [];
    const monitorStopped = monitor.status === "stopped", observationError = monitor.status === "observation_error";
    if (monitorStopped) {
      headline = "대시보드 수집 종료 · 실험 종료와 별개"; tone = "warn";
      alerts.push((monitor.message || "대시보드 자료 수집만 종료되었습니다. 기존 실험에 종료 신호를 보내지 않았습니다.") + " 마지막 수집값을 표시합니다." + (monitor.closed_at ? " 수집 종료: " + recordTime(monitor.closed_at) : ""));
    } else if (observationError) {
      headline = "대시보드 조회 오류 · 마지막 정상 관측값 표시"; tone = "warn";
      alerts.push("관측 오류: " + (monitor.error || "상태 수집 중 문제가 발생했습니다.") + " 학습 오류와는 별개입니다.");
    } else if (monitor.read_status === "mismatch") {
      headline = "실행 식별자가 다른 기록을 제외했습니다"; tone = "bad";
    } else if (monitor.read_status === "unavailable") {
      headline = "학습 상태 파일을 아직 읽을 수 없습니다"; tone = "warn";
    } else if ((monitor.source_status || state.status) === "completed") {
      headline = "실험 완료 기록 확인"; tone = "good";
    } else if ((monitor.source_status || state.status) === "failed") {
      headline = "학습 오류 기록 있음"; tone = "bad";
    } else if (process.alive === true && process.identity_verified === true) {
      headline = monitor.control_desired === "paused" ? "일시정지 요청됨 · 프로세스 종료 확인 대기" : "학습 프로세스 실행 확인";
      tone = monitor.control_desired === "paused" ? "warn" : "good";
    } else if (process.alive === false) {
      headline = "학습 프로세스 종료 관측"; tone = "warn";
    } else if ((monitor.source_status || state.status) === "stopped" || (monitor.source_status || state.status) === "paused") {
      headline = "학습 중단 기록 확인"; tone = "warn";
    } else if (process.alive === true && process.identity_verified !== true) {
      headline = "PID 확인 중 · 현재 실험 실행 여부 미확정"; tone = "warn";
    } else if (monitor.source_status || state.status) {
      headline = (statuses[monitor.source_status || state.status] || "진행") + " 기록 · 프로세스 확인 대기";
    }
    if (staleMonitor && !monitorStopped && !observationError) {
      headline = "모니터 갱신 지연 · 마지막 수집값 표시"; tone = "warn";
      alerts.push("모니터 자료가 " + duration(seconds) + " 동안 갱신되지 않았습니다. 아래 값은 마지막 관측값입니다. 실험의 정지 여부를 뜻하지 않습니다.");
    }
    if (monitor.last_valid_fallback === true || monitor.read_status === "cached") alerts.push("현재 상태 파일을 읽는 동안 문제가 있어 최근 정상 기록을 표시합니다.");
    if (monitor.stale === true) alerts.push("학습 진행 기록의 갱신이 늦습니다. 모니터 수집 시각과 학습 기록 시각을 구분해 확인하세요.");
    if (monitor.read_status === "mismatch") alerts.push("다른 실행의 기록을 현재 실험 수치로 표시하지 않습니다.");
    if (loaderFailure && staleMonitor) alerts.push(loaderFailure);
    if (typeof state.error === "string" && state.error) alerts.push("기록된 오류: " + state.error);
    text("status-badge", headline); $("status-badge").className = "status-badge " + tone;
    $("alert").hidden = alerts.length === 0; $("alert").className = "alert" + (tone === "bad" ? " bad" : "");
    text("alert", alerts.join(" "));
  }
  function fillOptions(id, values, labels) {
    const select = $(id), old = select.value, existing = Array.from(select.options).map(option => option.value).join("|");
    const next = ["*", ...values.map(String)].join("|");
    if (existing === next) return;
    select.replaceChildren(node("option", "", "전체")); select.options[0].value = "*";
    values.forEach(value => { const option = node("option", "", labels(value)); option.value = String(value); select.appendChild(option); });
    if (Array.from(select.options).some(option => option.value === old)) select.value = old;
  }
  function renderCurrent(data) {
    const current = object(data.current), config = object(data.config), state = object(data.state), overall = object(data.overall);
    const sigma = positive(current.sigma), regime = regimes[current.regime] || (typeof current.regime === "string" ? current.regime : "학습 방식 준비 중");
    text("current-condition", (sigma === null ? "블러 강도 준비 중" : sigma === 0 ? "원본 · 블러 0" : "블러 " + sigma) + "  ·  " + regime);
    text("current-stage", current.label || phases[current.phase] || phases[state.phase] || "진행 단계 기록 대기");
    const unit = currentUnit(current.unit);
    text("current-count", integer(current.done) + " / " + (positive(current.total) === null ? "전체량 미기록" : integer(current.total)) + " " + unit);
    text("current-percent", pct(current.percent)); setProgress("current-progress", current.percent);
    text("current-rate", positive(current.rate) === null ? "속도 측정 대기" : fixed(current.rate) + " " + unit + "/초");
    text("current-eta", positive(current.eta_seconds) === null ? "현재 단계 잔여: 계산 대기" : "현재 단계 잔여: " + duration(current.eta_seconds));
    text("current-epoch", integer(current.epoch) + " / " + integer(current.max_epochs === undefined ? config.epochs : current.max_epochs));
    text("train-loss", fixed(current.train_loss, 5));
    text("partial-train-accuracy", accuracy(current.train_accuracy) + (fraction(current.train_accuracy) === null ? "" : "%"));
    text("learning-rate", positive(current.learning_rate) === null ? "—" : current.learning_rate === 0 ? "0" : current.learning_rate.toExponential(2));
    text("current-message", state.message || "학습 상태 파일에 기록된 진행을 표시합니다.");
    text("overall-completed", integer(overall.completed)); text("overall-total", integer(overall.total));
    text("overall-percent", pct(overall.percent)); setProgress("overall-progress", overall.percent);
    text("saved-epochs", integer(overall.saved_epochs) + " / " + integer(overall.max_epochs));
    text("epoch-percent", pct(overall.epoch_percent));
    text("run-id", data.run_id || "아직 확인되지 않음");
    text("train-accuracy", accuracy(current.train_accuracy) + (fraction(current.train_accuracy) === null ? "" : "%"));
    text("val-accuracy", accuracy(current.val_accuracy) + (fraction(current.val_accuracy) === null ? "" : "%"));
    text("best-epoch", integer(current.best_epoch)); text("stale-epochs", integer(current.stale_epochs));
    fillOptions("filter-sigma", list(config.sigmas), value => Number(value) === 0 ? "원본 0" : "블러 " + value);
    fillOptions("filter-regime", list(config.regimes), value => regimes[value] || value);
  }
  function completedEpoch(value) {
    const row=object(value);
    return positive(row.epoch)!==null&&Number.isInteger(row.epoch)&&row.epoch>=1?row:{};
  }
  function renderCompletedEpoch(data) {
    const current=object(data.current),latest=completedEpoch(current.latest_epoch),available=positive(latest.epoch)!==null;
    const percentText=value=>fraction(value)===null?"—":accuracy(value)+"%";
    text("latest-epoch-number",available?integer(latest.epoch)+"회차":"첫 회차 저장 대기");
    text("latest-train-accuracy",percentText(latest.train_accuracy));text("latest-val-accuracy",percentText(latest.val_accuracy));
    text("latest-val-auc",bounded(latest.val_auc));text("latest-train-loss",fixed(latest.train_loss,5));text("val-loss",fixed(latest.val_loss,5));
    text("latest-learning-rate",positive(latest.learning_rate)===null?"—":latest.learning_rate===0?"0":latest.learning_rate.toExponential(2));
    const updated=latest.updated_at||latest.saved_at||current.history_updated_at;
    text("latest-epoch-updated",!available?"학습과 검증이 끝나 저장된 첫 회차를 기다립니다.":updated?"완료 이력 갱신 "+recordTime(updated)+(current.history_source==="history_cache"?" · 최근 정상 캐시":""):"완료 회차 이력 확인 · 저장 시각은 별도 기록 없음");
    const history=list(current.history).map(completedEpoch).filter(row=>positive(row.epoch)!==null).slice(-10).reverse(),body=$("epoch-history-body");
    body.replaceChildren();
    if(!history.length){const row=node("tr"),cell=node("td","empty","저장 완료 회차 이력 대기");cell.colSpan=7;row.appendChild(cell);body.appendChild(row);return;}
    history.forEach(item=>{const row=node("tr");[integer(item.epoch),accuracy(item.train_accuracy),accuracy(item.val_accuracy),bounded(item.val_auc),fixed(item.train_loss,5),fixed(item.val_loss,5),positive(item.learning_rate)===null?"—":item.learning_rate===0?"0":item.learning_rate.toExponential(2)].forEach(value=>row.appendChild(node("td","",value)));body.appendChild(row);});
  }
  function auditStatus(value) {
    return ({pending:"대기",discovering:"검사 준비",checking:"검사 중",passed:"통과",failed:"불일치",unavailable:"검사 불가"})[value]||"확인 대기";
  }
  function auditBadge(value) {
    const style=({passed:"completed",failed:"failed",checking:"running",unavailable:"stopped"})[value]||"pending";
    return node("span","row-status "+style,auditStatus(value));
  }
  function renderDataAudit(data) {
    const audit=object(data.data_audit),summary=object(audit.summary),training=object(audit.training),observedStages=list(audit.stages),
      stages=observedStages.length?observedStages:list(object(data.config).sigmas).map(sigma=>({sigma,state:"pending"})),
      ready=observedStages.filter(item=>object(item).ready===true),readyTotals=ready.map(item=>object(item).total),
      readyTotal=positive(summary.ready_images)!==null?summary.ready_images:readyTotals.every(value=>positive(value)!==null&&Number.isInteger(value))?readyTotals.reduce((sum,value)=>sum+value,0):null,
      examined=positive(summary.images_examined),progress=examined!==null&&readyTotal>0?percent(examined/readyTotal*100):null;
    $("data-audit-panel").classList.toggle("failed",audit.state==="failed"||positive(summary.failed_stages)>0);
    const stateLabel=audit.closed===true?"검증 관측 종료":auditStatus(audit.state);
    text("data-audit-summary","통합 검증 "+stateLabel+" · 데이터 통과 "+integer(summary.passed_stages)+" / 계획 "+integer(summary.total_stages)+"단계");
    text("audit-ready-state","현재 생성 완료분: "+auditStatus(summary.ready_data_state));
    text("audit-all-data-state","계획 전체 데이터: "+auditStatus(summary.data_state));
    text("audit-training-state","학습 최종 기록: "+auditStatus(training.state)+" · 확인 "+integer(training.completed_records_verified)+" / "+integer(training.total_conditions)+"조건");
    text("audit-message",audit.message||"이미 생성된 사진과 명세를 읽는 백그라운드 검증 기록을 기다립니다.");
    text("audit-examined",integer(examined)+" / "+integer(observedStages.length?readyTotal:null)+"장");
    text("audit-percent",pct(progress));setProgress("audit-progress",progress);
    text("audit-scope","생성 완료분 "+integer(summary.ready_stages)+"단계 · 계획 전체 "+integer(summary.expected_images)+"장 / "+integer(summary.total_stages)+"단계 · 파일 해시 "+integer(summary.bytes_verified)+" · 픽셀 해시 "+integer(summary.pixels_verified)+" · 수치 검증 "+integer(summary.numerical_verified)+(audit.updated_at?" · 갱신 "+recordTime(audit.updated_at):""));
    const checks=$("audit-checks");checks.replaceChildren();
    function check(title,value,details) {
      const item=object(value),card=node("article","audit-check"),heading=node("h3","",title);
      heading.appendChild(auditBadge(item.state));card.append(heading,node("p","",item.message||"기록 대기"));
      details.filter(Boolean).forEach(detail=>card.appendChild(node("p","",detail)));checks.appendChild(card);
    }
    const source=object(audit.source),sourceCounts=object(source.counts),original=object(source.actual_original_counts),expectedOriginal=object(source.original_counts),plan=object(audit.plan),planCounts=object(plan.counts),splits=object(plan.split_counts),code=object(audit.code),dependencies=object(audit.dependencies);
    check("원본 보존·OK/NG 사본",source,[
      "실제 원본: 정상 "+integer(original["Normal cases"])+" + 양성 "+integer(original["Bengin cases"])+" → OK "+integer(sourceCounts.OK)+" · 악성 "+integer(original["Malignant cases"])+" → NG "+integer(sourceCounts.NG)+" · 합계 "+integer(sourceCounts.total),
      "기준 수: 정상 "+integer(expectedOriginal["Normal cases"])+" · 양성 "+integer(expectedOriginal["Bengin cases"])+" · 악성 "+integer(expectedOriginal["Malignant cases"]),
      "사본 바이트 확인 "+integer(source.byte_copies_checked)+" · 픽셀 확인 "+integer(source.pixel_checked)+" · 원본 진행 "+integer(source.done)+" / "+integer(source.total)]);
    check("고정 오버샘플·분할 명세",plan,[
      "OK "+integer(planCounts.OK)+" + NG "+integer(planCounts.NG)+" = "+integer(planCounts.total)+"장 · 원본 대표 "+integer(plan.canonical_images)+" / 추가 변형 "+integer(plan.augmented_repeat_images),
      "학습 "+integer(totalCount(splits.train))+" / 검증 "+integer(totalCount(splits.validation))+" / 시험 "+integer(totalCount(splits.test)),
      plan.lineage_split_disjoint===true?"원본 계보가 학습·검증·시험 사이에 겹치지 않음":plan.lineage_split_disjoint===false?"원본 계보의 분할 간 겹침 발견":"원본 계보 분리 확인 대기"]);
    check("저장 코드·블러 입력 순서",code,["기준 코드와 대조 "+integer(code.files_checked)+"개 · 현재 프로세스 메모리의 실행 증명과는 구분"]);
    check("조건별 독립 초기화·학습 기록",training,[
      "초기화 기록 확인 "+integer(training.initializations_verified)+" / "+integer(training.total_conditions)+"조건 · 완료 기록 확인 "+integer(training.completed_records_verified)+"조건 · 회차 이력 "+integer(training.epochs_checked)+"개",
      training.same_initial_model_sha256===true?"생성된 초기화 기록끼리 같은 모델 SHA256":training.same_initial_model_sha256===false?"초기 모델 SHA256 기록 불일치":"초기 모델 SHA256 비교 대기",
      typeof training.limitations==="string"?training.limitations:""]);
    const versions=object(dependencies.versions);
    check("검증 도구 준비",dependencies,[Object.keys(versions).length?Object.entries(versions).map(([key,value])=>key+" "+String(value)).join(" · "):""]);
    const body=$("audit-stage-body");body.replaceChildren();
    if(!stages.length){const row=node("tr"),cell=node("td","empty","강도별 검증 기록 대기");cell.colSpan=10;row.appendChild(cell);body.appendChild(row);}
    stages.forEach(value=>{
      const item=object(value),counts=positive(item.physical_png_count)!==null?object(item.counts):{},row=node("tr"),statusCell=node("td");
      row.appendChild(node("td","",item.sigma===0?"원본 0":integer(item.sigma)));statusCell.appendChild(auditBadge(item.state));row.appendChild(statusCell);
      [counts.OK,counts.NG,counts.total,object(item.manifest_counts).total,item.byte_checked,item.pixel_checked,item.numerical_checked,item.changed_vs_sigma0].forEach(number=>row.appendChild(node("td","",integer(number))));
      row.title=(item.message||"검증 기록 대기")+" · 실제 PNG 파일 "+integer(item.physical_png_count);body.appendChild(row);
    });
    const errorSources=[audit,...observedStages,...list(training.conditions)].map(object),uniqueErrors=new Map();
    errorSources.flatMap(item=>list(item.errors)).forEach(value=>{const item=object(value);uniqueErrors.set(JSON.stringify([item.message||String(value),item.path||null,item.at||null]),value);});
    const allErrors=[...uniqueErrors.values()],errors=allErrors.slice(-10),errorList=$("audit-error-list"),
      recordedErrors=errorSources.reduce((sum,item)=>sum+(positive(item.error_count)===null?list(item.errors).length:item.error_count),0);
    errorList.replaceChildren();$("audit-errors").hidden=errors.length===0;
    text("audit-error-count","불일치·조회 오류 · 표시 "+integer(errors.length)+"건 / 기록 "+integer(recordedErrors)+"건");
    errors.forEach(value=>{const error=object(value),item=node("li","",error.message||String(value));if(error.path)item.appendChild(node("code","",error.path));errorList.appendChild(item);});
    const limitations=$("audit-limitations");limitations.replaceChildren();list(audit.limitations).slice(0,8).forEach(item=>limitations.appendChild(node("li","",item)));
  }
  function metric(label, value, detail) {
    const item = node("div", "metric"); item.append(node("span", "metric-label", label), node("div", "metric-value", value));
    if (detail) item.appendChild(node("div", "metric-sub", detail)); return item;
  }
  function renderGPU(data) {
    const gpu = object(data.gpu), devices = list(gpu.devices), host = object(data.system), target = $("gpu-list");
    target.replaceChildren();
    if (!devices.length) target.appendChild(node("div", "empty", gpu.error ? "GPU 조회 정보 없음 · " + String(gpu.error) : "GPU 조회 대기 · 값을 아직 받지 못했습니다."));
    devices.forEach(raw => {
      const device = object(raw), card = node("article", "gpu-card"), heading = node("div", "gpu-heading");
      heading.append(node("b", "", "GPU " + integer(device.index) + " · " + (device.name || "모델명 미확인")), node("span", "", "장치 전체 사용량"));
      const grid = node("div", "gpu-grid"), utilization = percent(device.utilization_percent);
      grid.appendChild(metric("GPU 전체 사용률", utilization === null ? "—" : utilization.toFixed(0) + "%", "다른 프로그램 사용량 포함"));
      const memory = metric("GPU 메모리 (VRAM)", gib(device.memory_used_bytes) + " / " + gib(device.memory_total_bytes) + " GiB", "사용 / 전체");
      let memoryPercent = percent(device.memory_percent);
      if (memoryPercent === null && positive(device.memory_used_bytes) !== null && positive(device.memory_total_bytes) !== null && device.memory_total_bytes > 0) memoryPercent = percent(100 * device.memory_used_bytes / device.memory_total_bytes);
      const track = node("div", "memory-track"), fill = node("span"); fill.style.width = (memoryPercent === null ? 0 : memoryPercent) + "%"; track.appendChild(fill); memory.appendChild(track);
      grid.append(memory, metric("소비 전력", positive(device.power_watts) === null ? "—" : fixed(device.power_watts, 1) + " W"), metric("GPU 온도", number(device.temperature_c) === null ? "—" : fixed(device.temperature_c, 0) + " ℃"));
      card.append(heading, grid); target.appendChild(card);
    });
    text("cpu-percent", pct(host.cpu_percent));
    text("ram-usage", gib(host.ram_used_bytes) + " / " + gib(host.ram_total_bytes) + " GiB");
    text("ram-percent", pct(host.ram_percent)); text("disk-free", gib(host.disk_free_bytes) + " GiB");
  }
  function reconMetrics(value) {
    const result = object(value), metrics = object(result.test_metrics);
    return {mse:metrics.mse === undefined ? result.mse : metrics.mse,
            ssim:metrics.ssim === undefined ? result.ssim : metrics.ssim,
            psnr:metrics.psnr_db === undefined ? result.psnr_db : metrics.psnr_db,
            infinite:metrics.psnr_is_infinite === true || result.psnr_is_infinite === true,
            rmse:metrics.rmse === undefined ? result.rmse : metrics.rmse,
            mae:metrics.mae === undefined ? result.mae : metrics.mae,
            pcc:metrics.pcc === undefined ? result.pcc : metrics.pcc,
            attack:result.selected_attack, privacy:result.privacy_score};
  }
  function reconCard(title, value) {
    const metrics = reconMetrics(value), card = node("article", "recon-card"), dl = node("dl", "keyvalues");
    const attackNames = {copy_blurred:"블러 사진 그대로",mean_prior:"학습 평균 사진",learned_decoder:"학습한 복원 신경망",whitebox_inverse:"연산 기반 역복원"};
    const values = [["MSE", errorValue(metrics.mse)], ["RMSE", errorValue(metrics.rmse)], ["MAE", errorValue(metrics.mae)], ["SSIM", ssimValue(metrics.ssim)], ["PSNR", metrics.infinite ? "∞ dB · 픽셀 완전 일치" : number(metrics.psnr) === null ? "—" : fixed(metrics.psnr) + " dB"], ["픽셀 상관계수 PCC", ssimValue(metrics.pcc)], ["프라이버시", score(metrics.privacy)], ["선택 공격", attackNames[metrics.attack] || metrics.attack || "아직 평가되지 않음"]];
    values.forEach(([label,value]) => dl.append(node("dt", "", label), node("dd", "", value)));
    card.append(node("h3", "", title), dl); return card;
  }
  function renderTable() {
    if (!snapshot) return;
    const config = object(snapshot.config), current = object(snapshot.current), all = list(snapshot.conditions);
    const sigma = $("filter-sigma").value, regime = $("filter-regime").value, stateFilter = $("filter-status").value;
    const rows = all.filter(raw => {
      const row = object(raw);
      return (sigma === "*" || String(row.sigma) === sigma) && (regime === "*" || row.regime === regime) && (stateFilter === "*" || (stateFilter === "active" ? ["running","training","classification","reconstruction","graphs","materializing"].includes(row.status) : row.status === stateFilter));
    });
    text("visible-conditions", integer(rows.length) + " / " + integer(all.length) + " 조건");
    const key = JSON.stringify([rows,current.sigma,current.regime,config.epochs]);
    if (key === lastTableKey) return; lastTableKey = key;
    const body = $("condition-body"); body.replaceChildren();
    if (!rows.length) { const row = node("tr"), cell = node("td", "empty", all.length ? "선택한 조건의 기록이 없습니다." : "조건별 기록을 기다리고 있습니다."); cell.colSpan = 16; row.appendChild(cell); body.appendChild(row); return; }
    rows.forEach(raw => {
      const item = object(raw), row = node("tr", item.sigma === current.sigma && item.regime === current.regime ? "active" : "");
      const label = statuses[item.status] || "기록 대기", statusClass = ["completed","failed","stopped","paused"].includes(item.status) ? item.status : ["running","training","classification","reconstruction","graphs","materializing"].includes(item.status) ? "running" : "pending";
      row.append(node("td", "", item.sigma === 0 ? "원본 0" : integer(item.sigma)), node("td", "", regimes[item.regime] || item.regime || "—"));
      const statusCell = node("td"); statusCell.appendChild(node("span", "row-status " + statusClass, label)); row.appendChild(statusCell);
      const photo = reconMetrics(item.reconstruction_photo), feature = reconMetrics(item.reconstruction_feature),latest=completedEpoch(item.latest_epoch);
      const values = [integer(latest.epoch===undefined?item.epochs_ran:latest.epoch) + "/" + integer(config.epochs), accuracy(latest.train_accuracy), accuracy(latest.val_accuracy), bounded(latest.val_auc), accuracy(item.ok_accuracy), accuracy(item.ng_accuracy), accuracy(item.test_accuracy), bounded(item.auc), bounded(item.f1),
                     score(item.privacy_photo), score(item.privacy_feature), errorValue(photo.mse), errorValue(feature.mse)];
      values.forEach(value => row.appendChild(node("td", "", value)));
      const details = ["원본 대표 시험 정확도 " + accuracy(item.canonical_accuracy) + "%", "정밀도 " + bounded(item.precision), "민감도 " + bounded(item.recall), "최적 회차 " + integer(item.best_epoch)];
      row.title = details.join(" · "); body.appendChild(row);
    });
  }
  function classificationMetrics(parent, item, canonical=false) {
    const metrics = object(item), percentText = value => fraction(value) === null ? "—" : accuracy(value) + "%";
    const correct = metrics.test_correct === undefined ? metrics.n_correct : metrics.test_correct;
    const images = metrics.test_images === undefined ? metrics.n_images : metrics.test_images;
    const testAccuracy = metrics.test_accuracy === undefined ? metrics.accuracy : metrics.test_accuracy;
    const recall = metrics.recall === undefined ? metrics.sensitivity : metrics.recall;
    const values = [[canonical ? "원본 대표 정확도" : "생성 시험 정확도",percentText(testAccuracy)],
      ["OK 정확도 · 정상/양성",percentText(metrics.ok_accuracy === undefined ? metrics.specificity : metrics.ok_accuracy)],
      ["NG 정확도 · 악성",percentText(metrics.ng_accuracy === undefined ? (metrics.recall === undefined ? metrics.sensitivity : metrics.recall) : metrics.ng_accuracy)],
      ["정밀도 · 악성 NG",bounded(metrics.precision)],["민감도 · 악성 NG",bounded(recall)],
      ["특이도 · 정상/양성 OK",bounded(metrics.specificity)],["균형 정확도",percentText(metrics.balanced_accuracy)],
      ["F1",bounded(metrics.f1)],["ROC AUC",bounded(metrics.auc)],["평균 정밀도(AP)",bounded(metrics.pr_auc)],
      ["MCC",ssimValue(metrics.mcc)],["브라이어 점수",errorValue(metrics.brier_score)],
      ["정답 수 / 평가 사진 수",integer(correct)+" / "+integer(images)]];
    if (!canonical) values.splice(1,0,["원본 대표 시험 정확도",percentText(metrics.canonical_accuracy)]);
    parent.replaceChildren();
    values.forEach(([label,value])=>{const field=node("dl","detail-metric");field.append(node("dt","",label),node("dd","",value));parent.appendChild(field);});
  }
  function confusionTable(matrix) {
    if (!Array.isArray(matrix) || matrix.length!==2 || matrix.some(row=>!Array.isArray(row)||row.length!==2||row.some(value=>positive(value)===null||!Number.isInteger(value)))) return node("div","empty","혼동행렬이 아직 저장되지 않았습니다.");
    const table=node("table","confusion-table"),head=node("thead"),header=node("tr"),body=node("tbody");
    ["실제 / 예측","예측 OK","예측 NG"].forEach(value=>header.appendChild(node("th","",value)));head.appendChild(header);
    ["실제 OK","실제 NG"].forEach((label,index)=>{const row=node("tr");row.appendChild(node("th","",label));matrix[index].forEach((value,column)=>row.appendChild(node("td",index===column?"correct":"",integer(value))));body.appendChild(row);});
    table.append(head,body);return table;
  }
  function renderConditionDetails() {
    if (!snapshot) return;
    const rows=list(snapshot.conditions).map(object),current=object(snapshot.current),select=$("detail-condition-select");
    const keyOf=row=>String(row.regime)+"|"+String(row.sigma),keys=rows.map(keyOf),old=select.value;
    if (Array.from(select.options).map(option=>option.value).join(";") !== ["*",...keys].join(";")) {
      const auto=node("option","","현재 조건 자동 선택");auto.value="*";select.replaceChildren(auto);
      rows.forEach(row=>{const option=node("option","",(row.sigma===0?"원본 0":"블러 "+integer(row.sigma))+" · "+(regimes[row.regime]||row.regime||"방식 미확인"));option.value=keyOf(row);select.appendChild(option);});
      select.value=keys.includes(old)?old:"*";
    }
    const requested=select.value==="*"?keyOf(current):select.value,item=rows.find(row=>keyOf(row)===requested);
    const selected=object(item);
    text("detail-condition-title",item?(selected.sigma===0?"원본 0":"블러 "+integer(selected.sigma))+" · "+(regimes[selected.regime]||selected.regime||"—")+" · "+(statuses[selected.status]||"기록 대기"):"현재 조건 준비 중 · 목록에서 확인할 조건을 선택할 수 있습니다.");
    classificationMetrics($("detail-classification"),selected);
    $("detail-confusion").replaceChildren(confusionTable(selected.confusion_matrix));
    const canonical=object(selected.canonical_metrics);
    $("canonical-details").hidden=Object.keys(canonical).length===0;
    classificationMetrics($("detail-canonical"),canonical,true);
    $("detail-canonical-confusion").replaceChildren(confusionTable(canonical.confusion_matrix));
    const photo={...object(selected.reconstruction_photo)},feature={...object(selected.reconstruction_feature)};
    if(photo.privacy_score===null||photo.privacy_score===undefined)photo.privacy_score=selected.privacy_photo;
    if(feature.privacy_score===null||feature.privacy_score===undefined)feature.privacy_score=selected.privacy_feature;
    $("detail-condition-reconstruction").replaceChildren(reconCard("사진 노출 · 선택 공격 시험 지표",photo),reconCard("피처맵 노출 · 선택 공격 시험 지표",feature));
    text("detail-raw-json",item?JSON.stringify(selected,null,2):"선택된 조건의 저장 기록이 없습니다.");
  }
  function drawLoss(data) {
    const current = object(data.current), state = object(data.state), history = list(current.history || state.history).slice(-100);
    const svg = $("loss-spark"), available = history.some(item => number(object(item).train_loss) !== null || number(object(item).val_loss) !== null);
    svg.replaceChildren(); $("loss-empty").hidden = available; svg.hidden = !available;
    if (!available) return;
    const values = history.flatMap(item => [object(item).train_loss,object(item).val_loss]).filter(value => number(value) !== null);
    const min = Math.min(...values), max = Math.max(...values), span = max - min || 1;
    [["train_loss","#258d88"],["val_loss","#6b7ec4"]].forEach(([field,color]) => {
      let segment = [];
      function flush() {
        if (segment.length === 1) { const dot = document.createElementNS("http://www.w3.org/2000/svg","circle"); dot.setAttribute("cx",String(segment[0][0])); dot.setAttribute("cy",String(segment[0][1])); dot.setAttribute("r","2.5"); dot.setAttribute("fill",color); svg.appendChild(dot); }
        if (segment.length > 1) { const line = document.createElementNS("http://www.w3.org/2000/svg","polyline"); line.setAttribute("points",segment.map(pair => pair.join(",")).join(" ")); line.setAttribute("fill","none"); line.setAttribute("stroke",color); line.setAttribute("stroke-width","2"); svg.appendChild(line); }
        segment = [];
      }
      history.forEach((item,index) => { const value = number(object(item)[field]); if (value === null) {flush();return;} segment.push([8+(history.length === 1 ? 0 : index/(history.length-1))*484,78-(value-min)/span*65]); }); flush();
    });
    text("loss-caption", "실제 저장 이력 최근 " + history.length + "개 · 값 범위 " + fixed(min,5) + " ~ " + fixed(max,5));
  }
  function renderSecondary(data) {
    const monitor = object(data.monitor), current = object(data.current), config = object(data.config), state = object(data.state), checkpoint = object(data.checkpoint);
    text("worker-process", processText(monitor.process_state));
    text("supervisor-process", processText(monitor.supervisor_process));
    text("auto-recovery", monitor.auto_recovery === true ? "켜짐으로 기록됨" : monitor.auto_recovery === false ? "꺼짐으로 기록됨" : "복구 설정 기록 없음");
    text("control-desired", desired[monitor.control_desired] || "요청 상태 기록 없음");
    text("recovery-note", state.recovery_message || monitor.recovery_message || "관측한 관리자·제어 기록만 표시합니다. 이 모니터는 복구를 요청하지 않습니다.");
    text("checkpoint-path", checkpoint.path || "아직 저장 기록 없음");
    text("checkpoint-size", positive(checkpoint.size_bytes) === null ? "—" : (checkpoint.size_bytes / 1048576).toFixed(1) + " MiB");
    text("checkpoint-time", recordTime(checkpoint.modified_at));
    text("training-config", "배치 " + integer(config.batch_size) + " · " + (config.precision || "정밀도 미확인") + " · 데이터 워커 " + integer(config.num_workers));
    const splits=object(current.split_counts),sources=object(current.source_counts);
    text("split-train",splitCount(splits.train));text("split-validation",splitCount(splits.validation));text("split-test",splitCount(splits.test));
    const splitTotals=[splits.train,splits.validation,splits.test].map(totalCount);
    text("split-total",splitTotals.every(value=>value!==null)?integer(splitTotals.reduce((sum,value)=>sum+value,0))+"장 · 세 분할 합계":"세 분할 수가 모두 기록되면 표시");
    const originalTotal=positive(current.source_original_total)===null?totalCount(sources):current.source_original_total;
    text("source-original-total",originalTotal===null?"원본 수 기록 없음":integer(originalTotal)+"장");
    const sourceNames={"Normal cases":"정상","Bengin cases":"양성","Benign cases":"양성","Malignant cases":"악성",normal:"정상",benign:"양성",bengin:"양성",malignant:"악성"};
    const sourceParts=Object.entries(sources).filter(([key,value])=>key!=="total"&&positive(value)!==null&&Number.isInteger(value)).map(([key,value])=>(sourceNames[key]||key)+" "+integer(value)+"장");
    text("source-counts",sourceParts.length?sourceParts.join(" · "):"원본 클래스별 수 기록 없음");
    const photo={...object(current.reconstruction_photo)},feature={...object(current.reconstruction_feature)};
    if(photo.privacy_score===null||photo.privacy_score===undefined)photo.privacy_score=current.privacy_photo;
    if(feature.privacy_score===null||feature.privacy_score===undefined)feature.privacy_score=current.privacy_feature;
    const recon = $("reconstruction-details"); recon.replaceChildren(reconCard("블러 사진에서 원본 복원",photo), reconCard("피처맵에서 원본 복원",feature));
    const events = $("events-list"); events.replaceChildren();
    list(data.events).slice(-8).reverse().forEach(event => { const item = object(event), row = node("li"); row.append(node("time","",recordTime(item.time || item.timestamp || item.updated_at || item.at)),node("span","",item.message || item.event || item.type || (typeof event === "string" ? event : "기록"))); events.appendChild(row); });
    if (!events.children.length) events.appendChild(node("li","","최근 이벤트 기록 없음"));
    const warnings = $("warning-list"); warnings.replaceChildren();
    list(data.warnings).forEach(value => warnings.appendChild(node("li","",typeof value === "string" ? value : JSON.stringify(value))));
    $("warning-details").hidden = warnings.children.length === 0;
    drawLoss(data);
  }
  function renderStage12Extra(data) {
    const current = object(data.current), latest = completedEpoch(current.latest_epoch);
    const active = list(data.conditions).map(object).find(row=>row.sigma===current.sigma && row.regime===current.regime) || {};
    const asPercent = x => fraction(x)===null ? "—" : accuracy(x)+"%";
    text("s12-ok-train",asPercent(latest.train_ok_accuracy));
    text("s12-ok-val",asPercent(latest.val_ok_accuracy));
    text("s12-ng-train",asPercent(latest.train_ng_accuracy));
    text("s12-ng-val",asPercent(latest.val_ng_accuracy));
    text("s12-ok-test",asPercent(active.ok_accuracy));
    text("s12-ng-test",asPercent(active.ng_accuracy));
    const box=$("s12-metrics"), scores=object(active.new_privacy_scores || current.new_privacy_scores);
    box.replaceChildren();
    const keys=Object.keys(scores).filter(key=>/^M(?:10|[1-9])(?:_|$)/.test(key)).sort((a,b)=>{
      const ai=Number((a.match(/^M(\d+)/)||[])[1]);const bi=Number((b.match(/^M(\d+)/)||[])[1]);return ai-bi;
    });
    if(!keys.length){box.appendChild(node("p","fine-note","평가 완료 후 저장되는 제안 수식입니다. 아직 결과가 없습니다."));return;}
    keys.forEach(key=>{const value=scores[key];const card=node("dl","detail-metric");card.append(node("dt","",key),node("dd","",number(value)===null?"—":fixed(value,3)));box.appendChild(card);});
  }

  // 표시 상태만 저장하며 실험 설정에는 쓰지 않습니다.
  function applyTheme(value) {
    const theme=value==="dark"?"dark":"light";
    document.documentElement.dataset.theme=theme;
    $("theme-toggle").setAttribute("aria-pressed",String(theme==="dark"));
    text("theme-toggle",theme==="dark"?"라이트 모드로 전환":"다크 모드로 전환");
    try { localStorage.setItem("conv1-viewer-theme",theme); } catch (_) { /* 저장 제한 시 현재 화면에만 적용합니다. */ }
  }
  let savedTheme="light";
  try { savedTheme=localStorage.getItem("conv1-viewer-theme")||"light"; } catch (_) { /* 기본 라이트를 유지합니다. */ }
  applyTheme(savedTheme);
  $("theme-toggle").addEventListener("click",()=>applyTheme(document.documentElement.dataset.theme==="dark"?"light":"dark"));
  const svgNS="http://www.w3.org/2000/svg";
  function svgNode(tag,attrs,value) {
    const el=document.createElementNS(svgNS,tag);
    Object.entries(attrs||{}).forEach(([key,val])=>el.setAttribute(key,String(val)));
    if(value!==undefined)el.textContent=String(value);
    return el;
  }
  // 점 데이터는 DOM 속성에 넣지 않고 메모리에 연결합니다. 내용은 항상 textContent로 표시합니다.
  const accuracyPoints=new Map();
  let activeAccuracyPoint=null,accuracyPlotUpdating=false;
  const accuracyTip=node("aside","accuracy-tip");accuracyTip.id="accuracy-point-tooltip";
  accuracyTip.setAttribute("role","tooltip");accuracyTip.hidden=true;document.body.appendChild(accuracyTip);
  const tipKicker=node("div","accuracy-tip-kicker"),tipTitle=node("strong","accuracy-tip-title"),tipValue=node("div","accuracy-tip-value"),tipFields=node("dl","accuracy-tip-fields"),tipNote=node("p","accuracy-tip-note");
  accuracyTip.append(tipKicker,tipTitle,tipValue,tipFields,tipNote);
  function countRecorded(value){return positive(value)!==null&&Number.isInteger(value)?value:null;}
  function accuracyPointDetails(row,mode){
    row=object(row);const latest=object(row.latest_epoch),canonical=object(row.canonical_metrics);
    return {sigma:row.sigma,regime:row.regime,metric:mode==="validation"?"최근 완료 회차 · 검증 정확도":mode==="test"?"최종 생성 시험 정확도":"최종 원본 대표 시험 정확도",epoch:mode==="validation"?latest.epoch:null,correct:mode==="test"?row.test_correct:mode==="canonical"?canonical.n_correct??canonical.test_correct:null,total:mode==="test"?row.test_images:mode==="canonical"?canonical.n_images??canonical.test_images:null,status:statuses[row.status]||"상태 미기록",note:mode==="validation"?"가장 최근 저장 완료 회차입니다. 최적 회차나 최종 시험과 다릅니다.":mode==="test"?"생성 시험사진 기준입니다. 원본 대표 시험과 평가 분모가 다릅니다.":"원본 대표 사진 기준입니다. 생성 시험사진 전체와 평가 분모가 다릅니다."};
  }
  function hideAccuracyTip(){
    if(activeAccuracyPoint){const item=accuracyPoints.get(activeAccuracyPoint.key);if(item)item.element.removeAttribute("aria-describedby");}
    activeAccuracyPoint=null;accuracyTip.hidden=true;
  }
  function positionAccuracyTip(element){
    const rect=element.getBoundingClientRect(),width=document.documentElement.clientWidth,height=document.documentElement.clientHeight;
    const box=accuracyTip.getBoundingClientRect(),gap=12,pad=10;
    let left=rect.left+rect.width/2-box.width/2,top=rect.top-box.height-gap;
    if(top<pad)top=rect.bottom+gap;
    accuracyTip.style.left=Math.max(pad,Math.min(left,width-box.width-pad))+"px";
    accuracyTip.style.top=Math.max(pad,Math.min(top,height-box.height-pad))+"px";
  }
  function showAccuracyTip(key,origin="pointer",pinned=false){
    const item=accuracyPoints.get(key);if(!item)return;
    if(activeAccuracyPoint&&activeAccuracyPoint.key!==key)hideAccuracyTip();
    activeAccuracyPoint={key,origin,pinned};const data=item.data;
    tipKicker.textContent="정확도 · 실제 저장값";tipTitle.textContent=data.metric;
    tipValue.textContent=accuracy(data.value)+"%";tipValue.style.color=data.color||"var(--blue)";accuracyTip.style.borderTopColor=data.color||"var(--blue)";
    tipFields.replaceChildren();
    const correct=countRecorded(data.correct),total=countRecorded(data.total);
    const rows=[["블러 강도",positive(data.sigma)===null?"미기록":"σ "+data.sigma],["학습 방식",regimes[data.regime]||data.regime||"미기록"],["완료 회차",countRecorded(data.epoch)===null?"해당 없음 / 미기록":String(data.epoch)],["정답 / 평가 사진",(correct===null?"미기록":integer(correct))+" / "+(total===null?"미기록":integer(total))],["원비율",String(data.value)],["조건 상태",data.status||"미기록"]];
    rows.forEach(([label,value])=>tipFields.append(node("dt","",label),node("dd","",value)));
    tipNote.textContent=(data.note||"실제 저장 완료 회차의 값입니다.")+" 표시는 소수 첫째 자리 반올림입니다. 미기록 정답 수·분모는 비율에서 역산하지 않습니다. Escape로 닫기";
    item.element.setAttribute("aria-describedby",accuracyTip.id);accuracyTip.hidden=false;positionAccuracyTip(item.element);
  }
  function attachAccuracyPoint(svg,dot,key,data){
    const group=svgNode("g",{"data-accuracy-point":key,tabindex:0,role:"button","aria-label":data.metric+" · σ "+data.sigma+" · "+(regimes[data.regime]||data.regime||"방식 미기록")+" · "+accuracy(data.value)+"% · 설명 보기",class:"accuracy-point"});
    const target=svgNode("circle",{cx:dot.getAttribute("cx"),cy:dot.getAttribute("cy"),r:12,fill:"transparent",class:"accuracy-point-target"});
    dot.setAttribute("class","accuracy-point-dot");group.append(target,dot);svg.appendChild(group);accuracyPoints.set(key,{element:group,data,plotId:svg.id});
  }
  function syncAccuracyTip(svg,restoreFocus){
    if(!activeAccuracyPoint||!activeAccuracyPoint.key.startsWith(svg.id+"|"))return;
    const state={...activeAccuracyPoint},item=accuracyPoints.get(state.key);
    if(!item){hideAccuracyTip();return;}
    if(restoreFocus)item.element.focus({preventScroll:true});
    showAccuracyTip(state.key,state.origin,state.pinned);
  }
  const pointOf=target=>target&&typeof target.closest==="function"?target.closest("[data-accuracy-point]"):null;
  document.addEventListener("pointerover",event=>{const point=pointOf(event.target);if(point&&event.pointerType!=="touch"&&!activeAccuracyPoint?.pinned)showAccuracyTip(point.getAttribute("data-accuracy-point"));});
  document.addEventListener("pointerout",event=>{const point=pointOf(event.target);if(point&&!point.contains(event.relatedTarget)&&!accuracyTip.contains(event.relatedTarget)&&activeAccuracyPoint?.origin==="pointer"&&!activeAccuracyPoint.pinned)hideAccuracyTip();});
  document.addEventListener("focusin",event=>{const point=pointOf(event.target);if(point)showAccuracyTip(point.getAttribute("data-accuracy-point"),"focus");});
  document.addEventListener("focusout",event=>{if(!accuracyPlotUpdating&&pointOf(event.target)&&!pointOf(event.relatedTarget))hideAccuracyTip();});
  document.addEventListener("click",event=>{const point=pointOf(event.target);if(!point)return;const key=point.getAttribute("data-accuracy-point");if(activeAccuracyPoint?.key===key&&activeAccuracyPoint.pinned)hideAccuracyTip();else showAccuracyTip(key,"click",true);});
  document.addEventListener("pointerdown",event=>{if(!pointOf(event.target)&&!accuracyTip.contains(event.target))hideAccuracyTip();});
  document.addEventListener("keydown",event=>{if(event.key==="Escape"){hideAccuracyTip();return;}const point=pointOf(event.target);if(point&&(event.key==="Enter"||event.key===" ")){event.preventDefault();showAccuracyTip(point.getAttribute("data-accuracy-point"),"focus",true);}});
  document.addEventListener("change",hideAccuracyTip,true);
  document.addEventListener("scroll",event=>{if(event.target!==accuracyTip)hideAccuracyTip();},true);
  document.addEventListener("toggle",hideAccuracyTip,true);
  window.addEventListener("resize",hideAccuracyTip);

  accuracyTip.addEventListener("pointerleave",event=>{if(!pointOf(event.relatedTarget)&&activeAccuracyPoint?.origin==="pointer"&&!activeAccuracyPoint.pinned)hideAccuracyTip();});

  function accuracyPlot(svg,labels,series,axisLabel) {
    const restoreFocus=activeAccuracyPoint?.origin==="focus"&&activeAccuracyPoint.key.startsWith(svg.id+"|");
    accuracyPlotUpdating=true;
    accuracyPoints.forEach((item,key)=>{if(item.plotId===svg.id)accuracyPoints.delete(key);});
    svg.setAttribute("role","group");
    svg.replaceChildren();
    const width=Math.max(850,labels.length*48),left=55,right=width-24,top=22,bottom=242;
    svg.setAttribute("viewBox",`0 0 ${width} 295`);
    svg.style.minWidth=width+"px";
    const x=i=>left+(labels.length<2?0:i/(labels.length-1))*(right-left),y=v=>bottom-v*220;
    [0,25,50,75,100].forEach(v=>{
      svg.append(svgNode("line",{x1:left,y1:y(v/100),x2:right,y2:y(v/100),class:"plot-grid"}),svgNode("text",{x:left-9,y:y(v/100)+4,"text-anchor":"end",class:"plot-label"},v+"%"));
    });
    labels.forEach((label,i)=>svg.appendChild(svgNode("text",{x:x(i),y:264,"text-anchor":"middle",class:"plot-label"},label)));
    svg.appendChild(svgNode("text",{x:(left+right)/2,y:289,"text-anchor":"middle",class:"plot-label"},axisLabel));
    series.forEach((s,seriesIndex)=>{
      let segment=[];
      const flush=()=>{if(segment.length)svg.appendChild(svgNode("polyline",{points:segment.join(" "),fill:"none",stroke:s.color,"stroke-width":3,"stroke-dasharray":seriesIndex?"8 4":""}));segment=[];};
      s.values.forEach((value,i)=>{
        const v=fraction(value);
        if(v===null){flush();return;}
        segment.push(x(i)+","+y(v));
      });flush();
      s.values.forEach((value,i)=>{
        const v=fraction(value);if(v===null)return;
        const dot=svgNode("circle",{cx:x(i),cy:y(v),r:s.active===i?7:4,fill:s.color,stroke:"var(--paper)","stroke-width":2});
        const data={...object(list(s.details)[i]),value:v,color:s.color};
        const key=[svg.id,s.name,labels[i],data.metric,data.sigma,data.regime].join("|");
        attachAccuracyPoint(svg,dot,key,data);
      });
    });
    accuracyPlotUpdating=false;
    syncAccuracyTip(svg,restoreFocus);
  }
  let lastAccuracyKey="";
  function renderAccuracyGraphs() {
    if(!snapshot)return;
    const current=object(snapshot.current),rows=list(snapshot.conditions).map(object),config=object(snapshot.config);
    const sigmas=[...new Set([...list(config.sigmas),...rows.map(r=>r.sigma)].filter(v=>positive(v)!==null))].sort((a,b)=>a-b);
    const mode=$("accuracy-kind").value,selected=$("accuracy-condition");
    const keyOf=r=>r.regime+"|"+r.sigma,old=selected.value;
    const keys=rows.map(keyOf);
    if(Array.from(selected.options).map(o=>o.value).join(";")!==["*",...keys].join(";")){
      const auto=node("option","","현재 조건 자동 선택");auto.value="*";selected.replaceChildren(auto);
      rows.forEach(r=>{const o=node("option","",(regimes[r.regime]||r.regime)+" · σ "+r.sigma);o.value=keyOf(r);selected.appendChild(o);});
      selected.value=keys.includes(old)?old:"*";
    }
    const chosen=selected.value==="*"?keyOf(current):selected.value;
    const key=JSON.stringify([rows,current.sigma,current.regime,current.history,current.latest_epoch,mode,chosen,sigmas]);
    if(key===lastAccuracyKey)return;lastAccuracyKey=key;
    const kindLabels={validation:"최근 저장 완료 회차 검증",test:"최종 생성 시험",canonical:"최종 원본 대표 시험"};
    function rowValue(row){
      if(!row)return null;
      if(mode==="validation")return object(row.latest_epoch).val_accuracy;
      return mode==="canonical"?row.canonical_accuracy:row.test_accuracy;
    }
    const allRegimes=[...new Set([...list(config.regimes),...rows.map(r=>r.regime)])],colors=["var(--blue)","var(--violet)"];
    const series=allRegimes.map((r,i)=>({name:regimes[r]||r,color:colors[i%2],values:sigmas.map(s=>rowValue(rows.find(row=>row.sigma===s&&row.regime===r))),active:current.regime===r?sigmas.indexOf(current.sigma):-1}));
    series.forEach((seriesItem,index)=>{seriesItem.details=sigmas.map(sigma=>accuracyPointDetails(rows.find(row=>row.sigma===sigma&&row.regime===allRegimes[index]),mode));});
    accuracyPlot($("sigma-accuracy-plot"),sigmas.map(String),series,"블러 강도 σ · 범주형 동일 간격");
    text("accuracy-live-state",(regimes[current.regime]||"방식 미기록")+" · σ "+(current.sigma??"—")+" · "+(phases[current.phase]||statuses[current.phase]||"단계 기록 대기"));
    text("accuracy-kind-note",kindLabels[mode]+" · "+(mode==="validation"?"각 조건의 가장 최근 저장 회차 값이며 최적 회차·최종 시험과 다릅니다.":mode==="test"?"생성 시험사진 기준입니다. 원본 대표 시험과 분모가 다릅니다.":"원본 대표 사진 기준입니다. 생성 시험사진 전체와 분모가 다릅니다.")+" · 소수 첫째 자리 반올림, 원값은 점 도움말·조건 상세 JSON에 보존됩니다. 100.0% 표시는 반올림일 수 있습니다.");
    const head=node("tr");["강도 σ",...series.map(s=>s.name+" · "+kindLabels[mode]+" %")].forEach(v=>head.appendChild(node("th","",v)));$("accuracy-table-head").replaceChildren(head);
    const body=$("accuracy-table-body");body.replaceChildren();
    sigmas.forEach((s,i)=>{
      const tr=node("tr",s===current.sigma?"active":"");
      const cell=node("td"),button=node("button","sigma-link",String(s));button.type="button";button.title="조건별 결과 표에서 이 강도 보기";
      button.addEventListener("click",()=>{$("filter-sigma").value=String(s);renderTable();activateView("results");$("condition-body").scrollIntoView({behavior:"auto",block:"center"});});cell.appendChild(button);tr.appendChild(cell);
      allRegimes.forEach((regime,j)=>{const row=rows.find(r=>r.sigma===s&&r.regime===regime),v=fraction(series[j].values[i]),td=node("td","",v===null?"— · 미측정":accuracy(v));td.title=v===null?"저장된 정확도 없음":"원비율 "+v;const meta=mode==="validation"?"회차 "+(object(object(row).latest_epoch).epoch??"—") : "평가 사진 "+integer(mode==="test"?object(row).test_images:object(object(row).canonical_metrics).n_images??object(object(row).canonical_metrics).test_images);td.appendChild(node("small","plot-cell-note",meta+" · "+(statuses[object(row).status]||"대기")));tr.appendChild(td);});body.appendChild(tr);
    });
    const item=rows.find(r=>keyOf(r)===chosen),isCurrent=chosen===keyOf(current);
    const history=list(isCurrent&&list(current.history).length?current.history:object(item).epoch_history).map(object).filter(r=>positive(r.epoch)!==null).sort((a,b)=>a.epoch-b.epoch);
    accuracyPlot($("epoch-accuracy-plot"),history.map(r=>String(r.epoch)),[{name:"학습",color:colors[0],values:history.map(r=>r.train_accuracy),details:history.map(r=>({sigma:object(item).sigma??current.sigma,regime:object(item).regime??current.regime,metric:"완료 회차 · 학습 정확도",epoch:r.epoch,correct:r.train_correct,total:r.train_images,status:statuses[object(item).status]||"상태 미기록",note:"한 회차의 학습이 끝난 실제 저장값입니다. 진행 중 배치의 부분값이 아닙니다."}))},{name:"검증",color:colors[1],values:history.map(r=>r.val_accuracy),details:history.map(r=>({sigma:object(item).sigma??current.sigma,regime:object(item).regime??current.regime,metric:"완료 회차 · 검증 정확도",epoch:r.epoch,correct:r.val_correct,total:r.val_images,status:statuses[object(item).status]||"상태 미기록",note:"같은 완료 회차의 검증값입니다. 최종 시험 정확도와 다릅니다."}))}],"저장 완료 회차 · 범주형 동일 간격");
    text("epoch-accuracy-note",(item?(regimes[item.regime]||item.regime)+" · σ "+item.sigma:"현재 조건 준비 중")+" · "+(history.length?"저장 완료 이력 "+history.length+"개 · 파랑: 학습 / 보라 점선: 검증 · 최종 시험 곡선이 아닙니다.":"저장 완료 회차 이력이 아직 없습니다."));
  }
  $("accuracy-kind").addEventListener("change",renderAccuracyGraphs);
  $("accuracy-condition").addEventListener("change",renderAccuracyGraphs);

  let galleryKey="",galleryLimit=24,previousEpochKey="";
  const galleryNames={copy_blurred:"🌫️ 흐린 입력을 그대로 사용한 기준",original:"🫁 원래 사진",original_target:"🫁 정답 원본 사진",actual_blurred:"🌫️ 실제 흐리게 만든 입력",actual_blurred_input:"🌫️ 실제 흐리게 만든 입력",conv1_all64:"🔎 첫 번째 관찰창 · 64개 특징",conv1_fixed_scale:"🔎 같은 밝기 기준으로 본 특징",bn1_relu:"🧩 특징을 정리한 모습",maxpool:"🧺 특징을 모아 줄인 모습",layer1:"🧱 첫 번째 특징 묶음",layer2:"🧱 두 번째 특징 묶음",layer3:"🧱 세 번째 특징 묶음",layer4:"🧱 마지막 특징 묶음",learned_decoder:"🎨 학습한 복원기가 다시 그린 사진",mean_prior:"🖼️ 평균 사진을 이용한 기준",whitebox_inverse:"🛠️ 모델 정보를 이용한 복원"};
  function galleryLabel(item){const stem=item.name.replace(/^\d+_/,"").replace(/_512.*$/,"").replace(/_설명포함$/,"");return galleryNames[stem]||item.name;}
  function galleryExplanation(item){
    if(item.name.includes("copy_blurred"))return "🌫️ 다시 그리지 않고 흐린 입력 사진을 그대로 사용한 비교 기준이에요. 복원기가 만든 결과와 얼마나 다른지 비교해요.";
    if(item.name.includes("original"))return "🫁 흐리게 만들기 전 사진이에요. 다른 그림과 비교할 때 기준으로 봐요.";
    if(item.name.includes("actual_blurred"))return "🌫️ 사진에 안개를 한 번 씌운 것처럼 흐리게 만들었어요. 이번 실험은 이 입력 PNG를 모델에 넣어요. 숫자 σ는 흐림 설정이에요.";
    if(item.name.includes("learned_decoder"))return "🎨 복원기가 남아 있는 정보를 보고 원래 사진을 다시 그려 본 결과예요. 정답 사진과 똑같다는 뜻은 아니에요.";
    if(item.name.includes("mean_prior"))return "🖼️ 여러 사진의 평균 모양을 이용한 비교 기준이에요. 이 사진 한 장을 정확하게 복원했다는 뜻은 아니에요.";
    if(item.name.includes("whitebox"))return "🛠️ 모델 안의 정보를 이용해 원래 모습을 되찾아 본 결과예요. 정답 원본과 나란히 비교해요.";
    if(item.name.includes("conv1_all64"))return "🔎 새 CT 사진 64장이 아니에요. 같은 사진 한 장을 64개 필터로 본 특징 지도예요. 밝기는 필터 반응이며 암 위치를 판정한 그림은 아니에요. 각 칸의 대비를 자동 조절한 보기용 그림이므로 다른 강도의 밝기를 직접 수치 비교하면 안 돼요.";
    return "🔎 컴퓨터가 사진에서 찾은 모양과 무늬예요. 칸마다 다른 특징을 봐요. 밝다고 병이 있다는 뜻은 아니에요. 이것은 진단 화면이 아니에요.";
  }
  function showGalleryImage(item,trigger){
    const modal=$("gallery-modal"),image=$("gallery-large-image");image.onerror=()=>text("gallery-explanation","⚠️ 사진을 읽지 못했습니다. 다음 갱신 후 다시 선택해 주세요.");image.src=item.src;image.alt=galleryLabel(item);
    text("gallery-modal-title",galleryLabel(item));text("gallery-explanation",galleryExplanation(item));
    const config=object(snapshot.config),phase={before_training:"학습 전",best_model:"검증 기준 최적 모델", "복원 평가":"복원 평가"}[item.phase]||item.phase;
    text("gallery-settings",[item.category,"블러 σ "+item.sigma,regimes[item.regime]||item.regime,"분류 "+item.class_label,phase,"이미지 크기 "+(config.image_size??"미기록"),"분류 배치 크기 "+(config.batch_size??"미기록"),"최대 분류 회차 "+(config.epochs??"미기록"),"사진 모델의 최적 회차 "+(object(item.selection).best_epoch??"미기록"),"사진 모델의 실행 회차 "+(object(item.selection).epochs_ran??"미기록")].join(" · "));
    text("gallery-source",item.relative);modal.showModal();
  }
  function renderGallery(){
    if(!snapshot)return;
    const gallery=object(snapshot.gallery),current=object(snapshot.current),items=gallery.run_id===snapshot.run_id?list(gallery.items):[];
    const sigma=$("gallery-sigma"),regime=$("gallery-regime"),category=$("gallery-category"),phase=$("gallery-phase"),label=$("gallery-class");
    fillOptions("gallery-phase",[...new Set(items.map(i=>i.phase))],v=>({before_training:"학습 전",best_model:"최적 학습 후"}[v]||v));
    fillOptions("gallery-class",[...new Set(items.map(i=>i.class_label))],v=>v);
    fillOptions("gallery-sigma",[...new Set(items.map(i=>i.sigma))].sort((a,b)=>a-b),v=>"σ "+v);
    fillOptions("gallery-regime",[...new Set(items.map(i=>i.regime))],v=>regimes[v]||v);
    fillOptions("gallery-category",[...new Set(items.map(i=>i.category))],v=>v);
    const selected=items.filter(i=>(sigma.value==="*"||String(i.sigma)===sigma.value)&&(regime.value==="*"||i.regime===regime.value)&&(category.value==="*"||i.category===category.value)&&(phase.value==="*"||i.phase===phase.value)&&(label.value==="*"||i.class_label===label.value));
    const key=JSON.stringify([selected,sigma.value,regime.value,category.value,galleryLimit]);if(key===galleryKey)return;galleryKey=key;
    const grid=$("gallery-grid");grid.replaceChildren();
    selected.slice(0,galleryLimit).forEach(item=>{
      const button=node("button","gallery-card"),img=node("img");button.type="button";img.src=item.src;img.alt=galleryLabel(item);img.loading="lazy";img.decoding="async";img.addEventListener("error",()=>{img.alt="사진을 읽지 못했습니다. 다음 갱신 후 다시 선택해 주세요.";button.appendChild(node("span","","⚠️ 사진 읽기 실패"));});
      button.append(img,node("strong","",item.category+" · "+galleryLabel(item)),node("span","", "σ "+item.sigma+" · "+(regimes[item.regime]||item.regime)+" · "+item.class_label+" · "+({before_training:"학습 전",best_model:"최적 학습 후"}[item.phase]||item.phase)));
      button.addEventListener("click",()=>showGalleryImage(item,button));grid.appendChild(button);
    });
    text("gallery-count",selected.length?"저장 사진 "+selected.length+"장 중 "+Math.min(selected.length,galleryLimit)+"장 표시 · 사진을 누르면 크게 볼 수 있어요.":"이 조건에서 저장이 끝난 대표 사진을 기다립니다. 없는 사진을 만들어 표시하지 않습니다.");
    $("gallery-more").hidden=selected.length<=galleryLimit;
    text("gallery-errors",list(gallery.errors).length?"일부 생성 중 사진은 다음 30초 갱신에서 다시 확인합니다. 조회 보류 "+gallery.errors.length+"건":"저장된 대표 사진만 로컬에서 표시합니다. 원본·학습 데이터 전체를 복사하지 않습니다.");
  }
  ["gallery-sigma","gallery-regime","gallery-category","gallery-phase","gallery-class"].forEach(id=>$(id).addEventListener("change",()=>{galleryLimit=24;renderGallery();}));
  $("gallery-more").addEventListener("click",()=>{galleryLimit+=24;renderGallery();});
  $("gallery-close").addEventListener("click",()=>$("gallery-modal").close());
  $("gallery-modal").addEventListener("click",event=>{if(event.target===$("gallery-modal"))$("gallery-modal").close();});
  function renderEpochEvent(){
    const current=object(snapshot.current),latest=object(current.latest_epoch),history=list(current.history),epoch=positive(latest.epoch)??positive(object(history[history.length-1]).epoch),key=JSON.stringify([snapshot.run_id,current.regime,current.sigma,epoch]);
    if(key!==previousEpochKey){
      if(previousEpochKey&&epoch!==null){$("epoch-accuracy-plot").classList.remove("epoch-arrived");void $("epoch-accuracy-plot").offsetWidth;$("epoch-accuracy-plot").classList.add("epoch-arrived");}
      previousEpochKey=key;
    }
    text("epoch-live-explanation",current.phase==="reconstruction"?"현재는 원본 복원 평가 중이에요. 분류 학습·검증은 끝났으므로 위 분류 정확도 점은 그대로인 것이 정상입니다. 다음 조건에서 분류 회차가 끝나면 실제 저장 기록으로 새 점이 추가됩니다.":"한 회차의 학습과 검증이 모두 끝나 저장되면 실제 정확도 점이 추가됩니다. 진행 중인 배치의 부분값이나 가짜 중간 점은 넣지 않습니다.");
  }

  let lastReconstructionKey="";
  function renderReconstructionCurve(){
    const data=object(snapshot.reconstruction_history),current=object(snapshot.current),valid=data.run_id===snapshot.run_id&&data.regime===current.regime&&data.sigma===current.sigma;
    const history=valid?list(data.history).map(object).filter(r=>positive(r.epoch)!==null).sort((a,b)=>a.epoch-b.epoch):[];
    const key=JSON.stringify([data.run_id,data.regime,data.sigma,data.exposure,history]);if(key===lastReconstructionKey)return;lastReconstructionKey=key;
    const svg=$("reconstruction-curve");svg.replaceChildren();
    text("reconstruction-curve-note",history.length?(regimes[data.regime]||data.regime)+" · σ "+data.sigma+" · "+(data.exposure==="blurred_image"?"사진 노출":"피처맵 노출")+" · 최근 완료"+" "+history[history.length-1].epoch+"회차 · 파랑: 학습 / 보라 점선: 검증":"현재 조건의 저장된 복원 회차 이력을 기다립니다.");
    const values=history.flatMap(r=>[positive(r.train_mse),positive(r.validation_mse)]).filter(v=>v!==null);
    if(!values.length)return;
    const width=Math.max(850,history.length*14),left=88,right=width-25,bottom=240,top=20,max=Math.max(...values)*1.08||1;
    svg.setAttribute("viewBox",`0 0 ${width} 290`);svg.style.minWidth=width+"px";
    const x=i=>left+(history.length<2?0:i/(history.length-1))*(right-left),y=v=>bottom-v/max*(bottom-top);
    for(let i=0;i<=4;i++){const v=max*i/4;svg.append(svgNode("line",{x1:left,y1:y(v),x2:right,y2:y(v),class:"plot-grid"}),svgNode("text",{x:left-10,y:y(v)+4,"text-anchor":"end",class:"plot-label"},v.toPrecision(3)));}
    history.forEach((r,i)=>{if(i===0||i===history.length-1||i%10===0)svg.appendChild(svgNode("text",{x:x(i),y:263,"text-anchor":"middle",class:"plot-label"},r.epoch));});
    [["train_mse","학습","var(--blue)"],["validation_mse","검증","var(--violet)"]].forEach(([field,label,color],seriesIndex)=>{
      let segment=[];const flush=()=>{if(segment.length)svg.appendChild(svgNode("polyline",{points:segment.join(" "),fill:"none",stroke:color,"stroke-width":2,"stroke-dasharray":seriesIndex?"8 4":""}));segment=[];};
      history.forEach((r,i)=>{const v=positive(r[field]);if(v===null){flush();return;}segment.push(x(i)+","+y(v));});flush();
      history.forEach((r,i)=>{const v=positive(r[field]);if(v===null)return;const dot=svgNode("circle",{cx:x(i),cy:y(v),r:i===history.length-1?5:2.5,fill:color});dot.appendChild(svgNode("title",{},label+" · 완료 "+r.epoch+"회차 · MSE 원값 "+v));svg.appendChild(dot);});
    });
    svg.appendChild(svgNode("text",{x:(left+right)/2,y:287,"text-anchor":"middle",class:"plot-label"},"실제 저장 완료 복원 회차 · MSE (낮을수록 원본에 가까움)"));
    svg.classList.remove("epoch-arrived");void svg.offsetWidth;svg.classList.add("epoch-arrived");
  }

  // 최초 구성 때 기존 관측 DOM을 이동합니다. 수신 때 탭이나 선택값은 다시 만들지 않습니다.
  const viewDefinitions=[
    ["overview","실시간 현황","지금 진행하는 일과 최근 저장 완료 회차를 확인합니다.","◉"],
    ["accuracy","정확도","강도별 비교와 실제 완료 회차의 학습·검증 정확도를 봅니다.","↗"],
    ["gallery","사진과 피처맵","저장된 원본·흐린 입력·특징 지도를 찾아 크게 봅니다.","▧"],
    ["reconstruction","복원 평가","실제 복원 회차별 오차와 사진·피처맵 노출 결과를 구분합니다.","◇"],
    ["results","상세 결과","조건별 시험 결과·클래스 정확도·프라이버시와 원값을 확인합니다.","▤"],
    ["audit","저장 자료 검증","저장 파일 검사 진행과 계획 전체의 완료 여부를 구분합니다.","✓"],
    ["system","시스템","GPU·메모리·체크포인트·복구 관리자와 최근 이벤트를 확인합니다.","⚙"]
  ];
  const viewPanels=new Map(),viewButtons=new Map();
  function activateView(name,focus=false){
    hideAccuracyTip();
    if(!viewPanels.has(name))name="overview";
    viewPanels.forEach((panel,key)=>{
      const active=key===name;panel.hidden=!active;
      const button=viewButtons.get(key);button.setAttribute("aria-selected",String(active));button.tabIndex=active?0:-1;
    });
    if(focus)viewButtons.get(name).focus();
  }
  function buildNavigation(){
    const main=document.querySelector("main"),shell=node("div","workspace-grid"),sidebar=node("aside","workspace-sidebar"),nav=node("nav","workspace-tabs"),content=node("div","workspace-content");
    sidebar.appendChild(node("div","sidebar-title","12차 실험 관측"));
    sidebar.appendChild(node("p","sidebar-caption","보고 싶은 항목을 선택하세요."));
    nav.setAttribute("role","tablist");nav.setAttribute("aria-label","대시보드 카테고리");nav.setAttribute("aria-orientation",window.matchMedia("(max-width: 900px)").matches?"horizontal":"vertical");
    viewDefinitions.forEach(([key,label,description,icon],index)=>{
      const button=node("button","workspace-tab"),panel=node("section","workspace-view");button.type="button";button.id="tab-"+key;button.setAttribute("role","tab");button.setAttribute("aria-controls","view-"+key);
      button.append(node("span","tab-icon",icon),node("span","",label));
      panel.id="view-"+key;panel.setAttribute("role","tabpanel");panel.setAttribute("aria-labelledby",button.id);panel.tabIndex=0;
      const header=node("header","view-heading");header.append(node("div","view-kicker","실시간 대시보드"),node("h2","",label),node("p","",description));panel.appendChild(header);
      button.addEventListener("click",()=>{activateView(key);window.scrollTo({top:0,behavior:"auto"});});
      button.addEventListener("keydown",event=>{
        let target=index;
        if(event.key==="ArrowDown"||event.key==="ArrowRight")target=(index+1)%viewDefinitions.length;
        else if(event.key==="ArrowUp"||event.key==="ArrowLeft")target=(index+viewDefinitions.length-1)%viewDefinitions.length;
        else if(event.key==="Home")target=0;else if(event.key==="End")target=viewDefinitions.length-1;else return;
        event.preventDefault();activateView(viewDefinitions[target][0],true);
      });
      viewPanels.set(key,panel);viewButtons.set(key,button);nav.appendChild(button);content.appendChild(panel);
    });
    sidebar.append(nav,node("p","sidebar-footnote","보기 전용 · 학습 제어 없음"));shell.append(sidebar,content);
    main.insertBefore(shell,main.querySelector(".accuracy-panel"));
    const move=(name,element)=>{if(element)viewPanels.get(name).appendChild(element);};
    const sectionOf=id=>$(id).closest("section");
    move("overview",main.querySelector(".primary"));move("overview",sectionOf("latest-epoch-number"));
    move("accuracy",main.querySelector(".accuracy-panel"));
    move("gallery",main.querySelector(".gallery-panel"));
    move("reconstruction",sectionOf("reconstruction-curve"));move("reconstruction",$("reconstruction-details").closest("details.panel"));
    move("results",main.querySelector(".table-panel"));move("results",sectionOf("s12-ok-train"));move("results",main.querySelector(".condition-details-panel"));
    move("accuracy",$("epoch-history-body").closest("details.panel"));
    move("audit",$("data-audit-panel"));
    move("system",main.querySelector(".hardware"));move("system",$("worker-process").closest("details.panel"));move("system",$("events-list").closest("details.panel"));move("system",$("warning-details"));
    const secondary=main.querySelector(".secondary");
    if(secondary){Array.from(secondary.children).forEach(child=>move("system",child));secondary.remove();}
    // 전용 화면에서는 주요 상세 내용을 기본으로 펼칩니다.
    ["results","audit","reconstruction"].forEach(key=>viewPanels.get(key).querySelectorAll("details.panel").forEach(detail=>{detail.open=true;}));
    document.querySelectorAll("select[id]").forEach(select=>{
      const label=document.querySelector('label[for="'+select.id+'"]');if(!label)return;
      const field=node("div","field-control");select.parentNode.insertBefore(field,select);field.append(label,select);
    });
    // 다섯 갤러리 필터를 같은 그리드 안에 두어 폭과 간격을 맞춥니다.
    const galleryTools=$("gallery-sigma").closest(".accuracy-tools");
    galleryTools.classList.add("gallery-tools");
    ["gallery-sigma","gallery-regime","gallery-category","gallery-phase","gallery-class"].forEach(id=>galleryTools.appendChild($(id).closest(".field-control")));
    const media=window.matchMedia("(max-width: 900px)");media.addEventListener("change",()=>nav.setAttribute("aria-orientation",media.matches?"horizontal":"vertical"));
    activateView("overview");
  }
  buildNavigation();

  window.Stage11Monitor = Object.freeze({receive(data) {
    if (!data || typeof data !== "object" || Array.isArray(data) || data.version !== 1) {
      loaderFailure = "모니터 자료 형식이 맞지 않습니다. 마지막 정상 수집값을 유지합니다."; refreshStatus(); return;
    }
    if(snapshot && snapshot.run_id !== data.run_id) { hideAccuracyTip(); accuracyPoints.clear(); lastAccuracyKey=""; lastTableKey=""; galleryKey=""; previousEpochKey=""; if($("gallery-modal").open)$("gallery-modal").close(); $("gallery-large-image").removeAttribute("src"); $("accuracy-condition").value="*"; }
    snapshot = data; loaderFailure = "";
    renderCurrent(data); renderCompletedEpoch(data); renderStage12Extra(data); renderGPU(data); renderTable(); renderDataAudit(data); renderConditionDetails(); renderSecondary(data); renderAccuracyGraphs(); renderGallery(); renderEpochEvent(); renderReconstructionCurve(); refreshStatus();
  }});
  function loadSnapshot() {
    if (loaderBusy) return;
    loaderBusy = true;
    const script = document.createElement("script"); let settled = false;
    function finish(error) { if (settled) return; settled = true; loaderBusy = false; script.remove(); if (error) loaderFailure = "외부 모니터 폴더의 snapshot.js를 읽지 못했습니다. 수집 프로그램이 실행 중인지 확인하세요."; refreshStatus(); }
    script.src = "snapshot.js?t=" + Date.now() + "&n=" + (++loaderSequence);
    script.onload = () => finish(false); script.onerror = () => finish(true);
    document.head.appendChild(script); setTimeout(() => finish(true), 2200);
  }
  ["filter-sigma","filter-regime","filter-status"].forEach(id => $(id).addEventListener("change",renderTable));
  $("detail-condition-select").addEventListener("change",renderConditionDetails);
  refreshStatus(); loadSnapshot(); setInterval(loadSnapshot,1000); setInterval(refreshStatus,1000);
})();
'''


def render_html(root: Path) -> str:
    """Return a complete offline live dashboard; do not create or modify files."""
    gallery = escape(_file_uri(root, "00_사진과_결과_바로보기.html"), quote=True)
    training = escape(_file_uri(root, "05_학습사진_찾기.html"), quote=True)
    folder = escape(_file_uri(root), quote=True)
    audit_json = quote("12차_데이터검증_결과.json", safe="")
    audit_report = quote("12차_데이터검증_요약.md", safe="")
    path = escape(str(root))
    return ('<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<meta name="color-scheme" content="light dark"><title>12차 · 실시간 학습 현황 · 보기 전용</title><link rel="stylesheet" href="/astryx-neutral.css"><style>'+CSS+'</style><link rel="stylesheet" href="/astryx-tokens.css"><link rel="stylesheet" href="/astryx-research.css"></head><body>'
            '<header class="top"><div class="wrap top-inner"><div class="brand"><span class="brand-mark" aria-hidden="true">◈</span><div><div class="eyebrow">WINDOWS · PYTHON · CUDA</div><h1>12차 실시간 학습 현황</h1></div></div>'
            '<div class="top-right"><button id="theme-toggle" type="button" class="button" aria-pressed="false" aria-label="어두운 테마 사용">다크 모드로 전환</button><span class="readonly">보기 전용 · 실험 제어 없음</span><span id="page-clock" class="clock">—</span><a class="button" href="'+gallery+'" target="_blank" rel="noopener">사진·결과 모음 열기 ↗</a></div></div></header>'
            '<main class="wrap"><div class="statusline"><span id="status-badge" class="status-badge" role="status">첫 상태 수집 대기</span><div class="ages"><span>모니터 수집 <strong id="monitor-age">아직 수집되지 않음</strong></span><span>학습 진행 기록 <strong id="source-age">확인 대기</strong></span><span>1초 간격 갱신</span></div></div>'
            '<div id="alert" class="alert" role="status" hidden></div><section class="panel accuracy-panel" aria-labelledby="accuracy-heading"><div class="panel-title"><h2 id="accuracy-heading">블러 강도별 정확도</h2><span id="accuracy-live-state" class="hint">관측 대기</span></div><div class="accuracy-tools"><label for="accuracy-kind">평가 종류</label><select id="accuracy-kind"><option value="validation">최근 회차 검증</option><option value="test">최종 생성 시험</option><option value="canonical">최종 원본 대표 시험</option></select></div><p id="accuracy-kind-note" class="fine-note"></p><div class="plot-legend"><span class="plot-blue">● 실선 · Conv1 분할</span><span class="plot-violet">● 점선 · 전체 연결</span><span>큰 점: 현재 조건 · 빈 구간: 미측정</span></div><div class="plot-scroll" tabindex="0" role="region" aria-label="모든 강도의 정확도 그래프, 가로 스크롤"><svg id="sigma-accuracy-plot" class="accuracy-svg" role="img" aria-label="강도별 두 학습 방식 정확도, 세로축 0부터 100퍼센트"></svg></div><details><summary>모든 강도의 수치·상태와 조건별 표 연결</summary><div class="plot-scroll"><table class="accuracy-table"><thead id="accuracy-table-head"></thead><tbody id="accuracy-table-body"></tbody></table></div></details><details open><summary>선택한 조건의 회차별 학습·검증 정확도</summary><div class="accuracy-tools"><label for="accuracy-condition">학습 방식과 강도</label><select id="accuracy-condition"><option value="*">현재 조건 자동 선택</option></select></div><p id="epoch-accuracy-note" class="fine-note"></p><p id="epoch-live-explanation" class="fine-note" role="status"></p><div class="plot-scroll" tabindex="0" role="region" aria-label="회차별 정확도, 가로 스크롤"><svg id="epoch-accuracy-plot" class="accuracy-svg" role="img" aria-label="선택 조건 회차별 정확도"></svg></div></details></section><section class="primary" aria-label="현재 및 전체 진행">'
            '<article class="panel"><div class="panel-title"><h2>현재 하는 일</h2><span id="current-condition" class="condition-label">실행 조건 기록 대기</span></div><div id="current-stage" class="stage-label">진행 단계 기록 대기</div>'
            '<div class="progress-head"><span id="current-count" class="progress-count">— / 전체량 미기록</span><span id="current-percent" class="percentage">—</span></div><div class="track unknown" id="current-progress" role="progressbar" aria-label="현재 단계 진행률" aria-valuemin="0" aria-valuemax="100"><span id="current-progress-fill"></span></div>'
            '<div class="progress-caption"><span id="current-rate">속도 측정 대기</span><span id="current-eta">현재 단계 잔여: 계산 대기</span></div>'
            '<dl class="live-values"><div><dt>현재 / 최대 회차</dt><dd id="current-epoch">—</dd></div><div><dt>진행 회차 학습 정확도 · 부분</dt><dd id="partial-train-accuracy">—</dd></div><div><dt>진행 회차 학습 손실 · 부분</dt><dd id="train-loss">—</dd></div><div><dt>현재 분류 학습률</dt><dd id="learning-rate">—</dd></div></dl><div id="current-message" class="status-message"></div></article>'
            '<article class="panel"><div class="panel-title"><h2>전체 실험 진행</h2><span class="hint">최종 완료 조건 기준</span></div><div class="overall-top"><div class="overall-number"><span id="overall-completed">—</span><small> / <span id="overall-total">—</span></small></div><span class="overall-label">조건 완료</span><span id="overall-percent" class="percentage">—</span></div>'
            '<div id="overall-progress" class="track unknown" role="progressbar" aria-label="전체 조건 완료율" aria-valuemin="0" aria-valuemax="100"><span id="overall-progress-fill"></span></div><div class="overall-extra"><div class="between"><span>저장 회차 / 최대 학습량</span><strong id="saved-epochs">—</strong></div><div class="between"><span>최대 회차 기준 진행</span><strong id="epoch-percent">—</strong></div><div class="between"><span>실행 번호</span><strong id="run-id" class="monospace">기록 대기</strong></div></div><p class="fine-note">조기 종료를 사용하므로 최대 회차 기준이 100%가 되기 전에 조건이 완료될 수 있습니다. 전체량을 알 수 없는 단계는 진행률을 추정하지 않습니다.</p></article></section>'
            '<section class="panel completed-epoch-panel" aria-label="최근 저장 완료 회차의 학습 및 검증 결과"><div class="panel-title"><h2>최근 저장 완료 회차 <span id="latest-epoch-number" class="epoch-number">첫 회차 저장 대기</span></h2><span id="latest-epoch-updated" class="hint">학습과 검증 종료 후 표시</span></div><dl class="epoch-metrics"><div><dt>완료 회차 학습 정확도</dt><dd id="latest-train-accuracy" class="accuracy-value">—</dd></div><div><dt>같은 회차 검증 정확도</dt><dd id="latest-val-accuracy" class="accuracy-value">—</dd></div><div><dt>같은 회차 검증 AUC</dt><dd id="latest-val-auc">—</dd></div><div><dt>같은 회차 학습 손실</dt><dd id="latest-train-loss">—</dd></div><div><dt>같은 회차 검증 손실</dt><dd id="val-loss">—</dd></div><div><dt>저장된 학습률</dt><dd id="latest-learning-rate">—</dd></div></dl><div class="epoch-note">한 회차의 학습·검증이 끝나 저장되면 함께 갱신됩니다. 위쪽 진행 회차의 부분 학습값과 구분합니다. 시험 정확도와 프라이버시는 해당 조건의 시험·복원 평가 완료 후 표시됩니다.</div></section>'
            '<section class="panel completed-epoch-panel" aria-label="12차 클래스별 분류 정확도와 신규 프라이버시"><div class="panel-title"><h2>12차 · OK / NG 정확도와 추가 프라이버시 점수</h2><span class="hint">최근 저장 완료 에폭 · 시험 점수는 최종 평가 후 표시</span></div><dl class="epoch-metrics"><div><dt>이번 완료 에폭 학습 OK</dt><dd id="s12-ok-train">—</dd></div><div><dt>이번 완료 에폭 검증 OK</dt><dd id="s12-ok-val">—</dd></div><div><dt>이번 완료 에폭 학습 NG</dt><dd id="s12-ng-train">—</dd></div><div><dt>이번 완료 에폭 검증 NG</dt><dd id="s12-ng-val">—</dd></div><div><dt>최종 시험 OK</dt><dd id="s12-ok-test">—</dd></div><div><dt>최종 시험 NG</dt><dd id="s12-ng-test">—</dd></div></dl><details class="raw-details"><summary>제안 프라이버시 점수 M1~M10 상세</summary><div id="s12-metrics" class="detail-metrics">최종 평가 후 표시</div></details></section><section class="panel hardware" aria-label="GPU와 컴퓨터 전체 상태"><div class="panel-title"><h2>GPU · 컴퓨터 실시간 관측</h2><span class="hint">GPU 수치는 다른 프로그램을 포함한 장치 전체 사용량</span></div><div id="gpu-list" class="gpu-list"><div class="empty">GPU 조회 대기 · 아직 관측값이 없습니다.</div></div><div class="system-row"><span>CPU 전체<strong id="cpu-percent">—</strong></span><span>RAM 사용 / 전체<strong id="ram-usage">—</strong></span><span>RAM 점유<strong id="ram-percent">—</strong></span><span>실험 드라이브 여유<strong id="disk-free">—</strong></span></div></section>'
            '<section class="panel completed-epoch-panel"><div class="panel-title"><h2>🎨 복원 학습 · 실제 완료 회차별 오차</h2></div><p id="reconstruction-curve-note" class="fine-note">기록 대기</p><p class="fine-note">원래 사진을 다시 그린 결과의 오차(MSE)예요. 낮을수록 원본과 가까워요. 정확도 퍼센트와 다른 수치예요. 저장 완료된 회차만 점으로 표시하며 중간 점을 만들어 넣지 않습니다.</p><div class="plot-scroll" tabindex="0" role="region" aria-label="복원 오차 이력"><svg id="reconstruction-curve" class="accuracy-svg" role="img" aria-label="현재 조건 실제 저장 완료 복원 학습과 검증 MSE"></svg></div></section><section class="panel gallery-panel" aria-labelledby="gallery-heading"><div class="panel-title"><h2 id="gallery-heading">🫁 사진으로 보는 실험</h2><span class="hint">저장된 대표 사진 · 클릭해서 확대</span></div><div class="accuracy-tools"><label for="gallery-sigma">강도</label><select id="gallery-sigma"><option value="*">전체</option></select><label for="gallery-regime">방식</label><select id="gallery-regime"><option value="*">전체</option></select><label for="gallery-category">종류</label><select id="gallery-category"><option value="*">전체</option></select></div><label for="gallery-phase">학습 시점</label><select id="gallery-phase"><option value="*">전체</option></select><label for="gallery-class">분류</label><select id="gallery-class"><option value="*">전체</option></select><p id="gallery-count" class="fine-note">저장 사진 확인 중</p><div id="gallery-grid" class="gallery-grid"></div><button id="gallery-more" class="gallery-close" type="button" hidden>다음 사진 24장 더 보기</button><p id="gallery-errors" class="fine-note"></p></section><dialog id="gallery-modal" class="gallery-modal" aria-labelledby="gallery-modal-title"><header><h2 id="gallery-modal-title">사진 크게 보기</h2><button id="gallery-close" class="gallery-close" type="button" autofocus>닫기 ✕</button></header><img id="gallery-large-image" alt="선택한 저장 사진"><p id="gallery-explanation"></p><p id="gallery-settings" class="fine-note"></p><p id="gallery-source" class="fine-note"></p><p class="fine-note">Escape 키로도 닫을 수 있어요. 의료 진단을 위한 화면이 아닙니다.</p></dialog><section class="panel table-panel"><div class="panel-title"><h2>조건별 학습 및 평가</h2><span class="hint" id="visible-conditions">기록 대기</span></div><div class="table-tools"><div class="filters"><label for="filter-sigma">블러</label><select id="filter-sigma"><option value="*">전체</option></select><label for="filter-regime">방식</label><select id="filter-regime"><option value="*">전체</option></select><label for="filter-status">상태</label><select id="filter-status"><option value="*">전체</option><option value="active">진행 중</option><option value="completed">완료</option><option value="pending">대기</option><option value="failed">오류</option><option value="stopped">중단</option></select></div><span class="table-note">— = 아직 기록 없음 · 0은 실제 기록값 · 프라이버시 0~100</span></div>'
            '<div class="table-scroll" tabindex="0" role="region" aria-label="조건별 결과 표"><table><thead><tr><th scope="col">블러</th><th scope="col">방식</th><th scope="col">상태</th><th scope="col">저장 회차</th><th scope="col">최근 완료<br>학습 %</th><th scope="col">같은 회차<br>검증 %</th><th scope="col">같은 회차<br>검증 AUC</th><th scope="col">OK<br>시험 %</th><th scope="col">NG<br>시험 %</th><th scope="col">최종<br>시험 %</th><th scope="col">최종<br>시험 AUC</th><th scope="col">최종<br>시험 F1</th><th scope="col">프라이버시<br>사진</th><th scope="col">프라이버시<br>피처맵</th><th scope="col">복원 MSE<br>사진</th><th scope="col">복원 MSE<br>피처맵</th></tr></thead><tbody id="condition-body"><tr><td colspan="16" class="empty">조건별 기록을 기다리고 있습니다.</td></tr></tbody></table></div><div class="table-foot">학습·검증·검증 AUC는 같은 저장 완료 회차의 값입니다. 최종 시험·복원·프라이버시는 조건별 평가가 끝날 때 기록되며 에폭마다 계산한 값이 아닙니다. 아래 <strong>조건별 상세 지표</strong>에서 혼동행렬과 복원 수치를 확인할 수 있습니다.</div></section>'
            '<details id="data-audit-panel" class="panel details-panel audit-panel"><summary>저장 사진·블러 적용 검증 <span id="data-audit-summary" class="audit-summary">데이터 검증 대기</span></summary><div class="details-content"><p id="audit-message" class="audit-message">실제 생성된 사진과 명세를 읽는 검증 기록을 기다립니다.</p><div class="audit-state-scopes"><span id="audit-ready-state">현재 생성 완료분: 확인 대기</span><span id="audit-all-data-state">계획 전체 데이터: 확인 대기</span><span id="audit-training-state">학습 최종 기록: 확인 대기</span></div><div class="audit-progress-head"><div><strong id="audit-examined">— / —장</strong><small>생성 완료분에 대한 파일 검사 진행</small></div><span id="audit-percent" class="percentage">—</span></div><div id="audit-progress" class="track unknown" role="progressbar" aria-label="생성 완료 사진 검사 진행" aria-valuemin="0" aria-valuemax="100"><span id="audit-progress-fill"></span></div><p id="audit-scope" class="audit-scope">검사 대상과 계획 전체 수 확인 대기</p><p class="fine-note">현재 생성 완료분을 모두 검사해도 아직 만들지 않은 강도는 대기입니다. 파일 검사 진행률과 검증 통과 여부는 별개입니다. 통합 검증은 모든 강도의 데이터와 모든 조건의 최종 학습 기록이 확인되어야 통과합니다. 아래 검사는 저장 파일과 코드의 일치를 확인하며, 현재 학습 프로세스의 메모리 안 실행을 직접 증명하지 않습니다.</p><div id="audit-checks" class="audit-checks"></div><div class="audit-stage-scroll"><table class="audit-stage-table"><thead><tr><th scope="col">블러</th><th scope="col">검증 상태</th><th scope="col">실제 OK</th><th scope="col">실제 NG</th><th scope="col">실제 합계</th><th scope="col">명세 합계</th><th scope="col">파일 해시<br>통과</th><th scope="col">픽셀 해시<br>통과</th><th scope="col">블러 수치<br>통과</th><th scope="col">원본 0과<br>다른 사진</th></tr></thead><tbody id="audit-stage-body"><tr><td colspan="10" class="empty">강도별 검증 기록 대기</td></tr></tbody></table></div><p class="fine-note">원본 0은 기준 픽셀의 동일 여부를, 나머지 강도는 원본 0 PNG에서 해당 강도의 블러를 한 번 적용한 결과를 검사합니다. 수치 검증 수가 비어 있으면 아직 확인되지 않은 상태입니다.</p><section id="audit-errors" class="audit-errors" hidden><h3 id="audit-error-count">불일치·조회 오류</h3><ul id="audit-error-list"></ul></section><ul id="audit-limitations" class="audit-limitations"></ul><p class="audit-report-links"><a href="'+audit_json+'" target="_blank" rel="noopener">전체 검증 결과 JSON 열기 ↗</a><a href="'+audit_report+'" target="_blank" rel="noopener">한글 검증 요약 열기 ↗</a><span>이 대시보드와 같은 폴더의 보고서입니다.</span></p></div></details>'
            '<section class="secondary" aria-label="추가 상세 관측"><details class="panel details-panel condition-details-panel"><summary>조건별 상세 지표 · 분류 성능 · 혼동행렬 · 사진/피처맵 복원</summary><div class="details-content"><div class="condition-detail-toolbar"><label for="detail-condition-select">확인할 조건</label><select id="detail-condition-select"><option value="*">현재 조건 자동 선택</option></select><span id="detail-condition-title" class="detail-title">조건 기록 대기</span></div><div id="detail-classification" class="detail-metrics"></div><div class="confusion-layout"><div><h3 class="mini-heading">생성 시험사진 혼동행렬</h3><div id="detail-confusion" class="empty">기록 대기</div></div><p class="detail-note">OK는 정상+양성, NG는 악성입니다. 행은 실제 정답, 열은 모델 예측입니다.<br>0은 실제 기록값이며 —는 아직 저장되지 않은 값입니다. 표시한 값은 해당 조건의 저장된 평가 결과입니다.</p></div><details id="canonical-details" class="raw-details" hidden><summary>원본 대표 사진 기준 분류 지표도 보기</summary><div id="detail-canonical" class="detail-metrics"></div><div id="detail-canonical-confusion"></div></details><h3 class="mini-heading detail-recon">사진 노출과 피처맵 노출의 원본 복원</h3><div id="detail-condition-reconstruction" class="recon-grid"></div><details class="raw-details"><summary>이 조건의 기록 전체 보기 · 원본 JSON</summary><pre id="detail-raw-json">기록 대기</pre></details></div></details>'
            '<details class="panel details-panel"><summary>회차별 완료 이력과 학습·검증 상세</summary><div class="details-content"><dl class="keyvalues"><dt>진행 회차 학습 정확도 · 부분</dt><dd id="train-accuracy">—</dd><dt>상태 파일의 최근 검증 정확도</dt><dd id="val-accuracy">—</dd><dt>검증 최적 회차</dt><dd id="best-epoch">—</dd><dt>개선 대기 회차</dt><dd id="stale-epochs">—</dd><dt>학습 설정</dt><dd id="training-config">—</dd><dt>원본 사진 수</dt><dd id="source-original-total">기록 대기</dd><dt>원본 클래스별 수</dt><dd id="source-counts">기록 대기</dd><dt>학습용 분할</dt><dd id="split-train">기록 대기</dd><dt>검증용 분할</dt><dd id="split-validation">기록 대기</dd><dt>시험용 분할</dt><dd id="split-test">기록 대기</dd><dt>생성 사진 전체</dt><dd id="split-total">기록 대기</dd></dl><p class="fine-note">분할 수는 실험 기록의 명세를 표시합니다. 생성 사진 전체를 학습용 사진 수로 표시하지 않습니다.</p><h3 class="mini-heading">최근 저장 완료 회차 · 최대 10개, 최신순</h3><div class="epoch-history-scroll"><table class="epoch-history"><thead><tr><th scope="col">완료 회차</th><th scope="col">학습 %</th><th scope="col">검증 %</th><th scope="col">검증 AUC</th><th scope="col">학습 손실</th><th scope="col">검증 손실</th><th scope="col">학습률</th></tr></thead><tbody id="epoch-history-body"><tr><td colspan="7" class="empty">저장 완료 회차 이력 대기</td></tr></tbody></table></div><p class="fine-note">각 행은 같은 회차의 학습·검증 완료 기록입니다. 최종 시험·프라이버시 평가는 이 회차별 이력과 별개입니다.</p><div class="spark-legend"><span>분류 학습 손실</span><span>분류 검증 손실</span></div><div id="loss-empty" class="chart-empty">실제 저장된 손실 이력을 기다리고 있습니다.</div><svg id="loss-spark" class="spark" viewBox="0 0 500 90" role="img" aria-label="최근 실제 분류 학습 및 검증 손실" hidden></svg><div id="loss-caption" class="loss-caption"></div></div></details>'
            '<details class="panel details-panel"><summary>체크포인트와 복구 관리자 관측</summary><div class="details-content"><dl class="keyvalues"><dt>학습 프로세스</dt><dd id="worker-process">—</dd><dt>복구 관리자</dt><dd id="supervisor-process">—</dd><dt>자동 복구 설정</dt><dd id="auto-recovery">기록 대기</dd><dt>기록된 요청 상태</dt><dd id="control-desired">—</dd><dt>최근 체크포인트</dt><dd id="checkpoint-path" class="path">아직 저장 기록 없음</dd><dt>저장 크기</dt><dd id="checkpoint-size">—</dd><dt>저장 시각</dt><dd id="checkpoint-time">—</dd></dl><p id="recovery-note" class="fine-note">관측된 기록만 표시합니다. 실험을 시작·중단·복구하지 않습니다.</p></div></details>'
            '<details class="panel details-panel"><summary>현재 조건의 원본 복원 평가 상세</summary><div class="details-content"><div id="reconstruction-details" class="recon-grid"><div class="empty">현재 조건의 복원 평가 기록 대기</div></div><p class="fine-note">사진 노출과 피처맵 노출을 구분합니다. 선택한 공격의 실제 시험 기록만 표시합니다.</p></div></details>'
            '<details class="panel details-panel"><summary>최근 이벤트</summary><div class="details-content"><ul id="events-list" class="event-list"><li>최근 이벤트 기록 없음</li></ul></div></details>'
            '<details id="warning-details" class="panel details-panel" hidden><summary>자료 조회 안내</summary><div class="details-content"><ul id="warning-list" class="warning-list"></ul></div></details></section>'
            '<footer class="footer"><div>보기 전용 모니터 · 실험 파일과 한글 결과 폴더를 변경하지 않습니다.<br>관측 대상: <span class="path">'+path+'</span></div><div><a href="'+training+'" target="_blank" rel="noopener">전체 학습사진 폴더 찾기 ↗</a>　<a href="'+folder+'" target="_blank" rel="noopener">12차 폴더 열기 ↗</a><br>창을 닫아도 실험에 종료 신호를 보내지 않습니다.</div></footer></main><script>'+SCRIPT+'</script></body></html>')
