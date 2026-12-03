import http from 'node:http';
import { promises as fs } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const PYTHON = process.env.PYTHON_EXECUTABLE || 'python';
export const VIEWER = process.env.CT_VIEWER_ROOT || path.join(HERE, 'private-viewer');
const TYPES = { '.js':'text/javascript; charset=utf-8', '.css':'text/css; charset=utf-8', '.json':'application/json; charset=utf-8', '.md':'text/plain; charset=utf-8', '.png':'image/png', '.jpg':'image/jpeg', '.jpeg':'image/jpeg', '.webp':'image/webp', '.ttf':'font/ttf', '.txt':'text/plain; charset=utf-8' };
export async function readSafe(root, relative) {
  const target = path.resolve(root, relative), relation = path.relative(root, target);
  if (relation.startsWith('..') || path.isAbsolute(relation)) throw new Error('허용 범위 밖의 경로');
  let cursor = path.resolve(root);
  for (const part of ['', ...relation.split(path.sep).filter(Boolean)]) {
    if (part) cursor = path.join(cursor, part);
    if ((await fs.lstat(cursor)).isSymbolicLink()) throw new Error('연결 경로 조회 금지');
  }
  const info = await fs.stat(target);
  if (!info.isFile() || info.size > 32 * 1024 * 1024) throw new Error('일반 파일 또는 크기 제한 확인 실패');
  return fs.readFile(target);
}
export function createServer() {
  const html = execFileSync(PYTHON, ['-B', '-X', 'utf8', path.join(HERE, 'render_page.py')], { cwd: HERE, maxBuffer: 2 * 1024 * 1024 });
  return http.createServer(async (req, res) => {
    res.setHeader('X-Content-Type-Options', 'nosniff');
    res.setHeader('Referrer-Policy', 'no-referrer');
    res.setHeader('Cache-Control', 'no-store');
    res.setHeader('Cross-Origin-Resource-Policy', 'same-origin');
    const send = (code, body, type = 'application/json; charset=utf-8') => {
      res.writeHead(code, { 'Content-Type': type });
      res.end(req.method === 'HEAD' ? undefined : typeof body === 'string' || Buffer.isBuffer(body) ? body : JSON.stringify(body));
    };
    try {
      if (!/^(127\.0\.0\.1|localhost)(:\d+)?$/.test(req.headers.host || '')) return send(403, { error: '이 PC에서만 조회할 수 있습니다.' });
      if (!['GET', 'HEAD'].includes(req.method)) { res.setHeader('Allow', 'GET, HEAD'); return send(405, { error: '조회 전용 화면입니다.' }); }
      const u = new URL(req.url, 'http://127.0.0.1');
      if (u.pathname === '/api/health') return send(200, { service: 'CT16-dashboard', read_only: true, training_start_available: false });
      if (u.pathname === '/') return send(200, html, 'text/html; charset=utf-8');
      const rel = decodeURIComponent(u.pathname).slice(1), ext = path.extname(rel).toLowerCase();
      if (!TYPES[ext]) return send(404, { error: '지원하지 않는 조회입니다.' });
      const local = ['astryx-neutral.css', 'astryx-tokens.css', 'astryx-research.css'].includes(rel) || /^fonts\/[A-Za-z0-9_.-]+$/.test(rel);
      const observed = ['snapshot.js', '12차_데이터검증_결과.json', '12차_데이터검증_요약.md'].includes(rel) || rel.startsWith('갤러리자산/');
      if (!local && !observed) return send(404, { error: '등록된 화면 자료만 조회합니다.' });
      return send(200, await readSafe(local ? HERE : VIEWER, rel), TYPES[ext]);
    } catch (e) { return send(e.code === 'ENOENT' ? 404 : 400, { error: '자료를 조회하지 못했습니다.', detail: e.message }); }
  });
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const i = process.argv.indexOf('--port'), port = i < 0 ? 8768 : Number(process.argv[i + 1]);
  if (!Number.isInteger(port) || port < 1024 || port > 65535) throw new Error('포트 범위 오류');
  const server = createServer();
  server.on('error', e => { console.error(e.message); process.exitCode = 1; });
  server.listen(port, '127.0.0.1', () => console.log(`폐 CT 16차 조회 http://127.0.0.1:${port}/`));
}
