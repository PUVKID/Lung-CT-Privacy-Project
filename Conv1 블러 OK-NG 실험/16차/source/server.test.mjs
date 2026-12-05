import test from 'node:test';
import assert from 'node:assert/strict';
import { createServer, readSafe } from './server.mjs';

test('조회 전용 서버의 화면·상태·쓰기 거부와 비공개 경로 차단', async () => {
  const server = createServer();
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const base = `http://127.0.0.1:${server.address().port}`;
  try {
    const html = await (await fetch(base)).text();
    assert.ok(html.includes('/astryx-tokens.css'));
    assert.ok(html.includes('theme-toggle'));
    const health = await (await fetch(base + '/api/health')).json();
    assert.equal(health.read_only, true);
    assert.equal(health.training_start_available, false);
    assert.equal((await fetch(base + '/', { method: 'POST' })).status, 405);
    assert.equal((await fetch(base + '/server.mjs')).status, 404);
    assert.equal((await fetch(base + '/fonts/%2e%2e%2fserver.mjs')).status, 404);
    assert.equal((await fetch(base + '/astryx-research.css')).status, 200);
  } finally { await new Promise(resolve => server.close(resolve)); }
});

test('절대 경로와 상위 경로는 직접 파일 조회에서도 거부', async () => {
  await assert.rejects(readSafe(process.cwd(), '../server.mjs'), /허용 범위/);
  await assert.rejects(readSafe(process.cwd(), 'C:/Windows/win.ini'), /허용 범위/);
});
