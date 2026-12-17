import { test, beforeEach, afterEach } from 'node:test';
import assert from 'node:assert/strict';
import { beginFlow, captureReturn, recoverFlow } from '../src/flowRecovery.js';

const session = { user: { id: 'demo' }, access_token: 'mock' };
const original = globalThis.fetch;
const opaque = 'a+b/=';
const storage = () => {
  const map = new Map();
  return { getItem: k => map.get(k) ?? null, setItem: (k,v) => map.set(k,v), removeItem: k => map.delete(k) };
};
let calls, reply;
beforeEach(() => {
  calls = [];
  globalThis.window = {
    location: new URL('https://test.invalid/'), localStorage: storage(), sessionStorage: storage(),
    history: { replaceState(_, __, path) { window.location = new URL(path, window.location); } },
  };
  reply = () => Response.json({ plan: 'pro', status: 'active' });
  globalThis.fetch = async (url, opts) => { calls.push({ url, ...opts }); return reply(); };
});
afterEach(() => { globalThis.fetch = original; delete globalThis.window; });

async function start(token = opaque) {
  await beginFlow(session.user.id, 'https://pay.invalid/?token=' + opaque);
  window.location = new URL('https://test.invalid/?lang=es&token=' + encodeURIComponent(token) + '#tab');
  captureReturn();
  assert.equal(window.location.href, 'https://test.invalid/?lang=es#tab');
}
const recover = () => recoverFlow(session, '/api');
const methods = () => calls.map(c => c.method);

test('waits for original account and coalesces double mounts', async () => {
  await start();
  assert.equal(await recoverFlow(null, '/api'), 'login');
  assert.equal(await recoverFlow({ ...session, user: { id: 'other' } }, '/api'), 'mismatch');
  assert.deepEqual(methods(), []);
  assert.deepEqual(await Promise.all([recover(), recover()]), ['active', 'active']);
  assert.deepEqual(methods(), ['POST']);
  assert.equal(calls[0].url, '/api/subscription/confirm');
  assert.deepEqual(JSON.parse(calls[0].body), { token: opaque });
  assert.equal(await recover(), 'idle');
  assert.equal(window.sessionStorage.getItem('dv_flow_return'), null);
});

for (const failure of ['offline', 'server', 'invalid JSON', '401']) {
  test(failure + ' never replays the POST, even on reload', async () => {
    await start();
    reply = () => {
      if (failure === 'offline') throw Error('offline');
      if (failure === 'invalid JSON') return new Response('{');
      return new Response('', { status: failure === '401' ? 401 : 503 });
    };
    assert.equal(await recover(), 'pending');
    assert.equal(window.sessionStorage.getItem('dv_flow_return'), null);
    const fresh = await import('../src/flowRecovery.js?reload=' + encodeURIComponent(failure));
    reply = () => Response.json({ plan: 'pro', status: 'cancelled' });
    assert.equal(await fresh.recoverFlow(session, '/api'), 'pending');
    reply = () => Response.json({ plan: 'pro', status: 'active' });
    assert.equal(await fresh.recoverFlow(session, '/api'), 'active');
    assert.deepEqual(methods(), ['POST', 'GET', 'GET']);
    assert.ok(calls.slice(1).every(c => c.url === '/api/subscription/status' && !c.body));
  });
}

test('unrelated navigation and abandoned checkout do not issue requests', async () => {
  window.location.search = '?token=other';
  captureReturn();
  assert.equal(window.location.search, '?token=other');
  await beginFlow('demo', 'https://pay.invalid/?token=other');
  assert.equal(await recover(), 'idle');
  assert.deepEqual(methods(), []);
});

test('a different return token cannot trigger a confirmation', async () => {
  await start('different');
  reply = () => Response.json({ plan: 'free' });
  assert.equal(await recover(), 'pending');
  assert.deepEqual(methods(), ['GET']);
});

test('late success does not erase a newer checkout', async () => {
  await start();
  reply = async () => {
    await beginFlow('demo', 'https://pay.invalid/?token=new');
    return Response.json({ plan: 'pro' });
  };
  assert.equal(await recover(), 'idle');
  assert.equal(JSON.parse(window.localStorage.getItem('dv_flow_pending')).phase, 'away');
});

test('legacy flag or expired token uses status only', async () => {
  window.localStorage.setItem('dv_flow_pending', 'true');
  window.location.search = '?token=old';
  captureReturn();
  assert.equal(await recover(), 'active');
  await start();
  const key = 'dv_flow_return';
  const saved = JSON.parse(window.sessionStorage.getItem(key));
  window.sessionStorage.setItem(key, JSON.stringify({ ...saved, expires: 0 }));
  assert.equal(await recover(), 'active');
  assert.deepEqual(methods(), ['GET', 'GET']);
});

test('storage blocked during ordinary visits does not show a payment warning', async () => {
  window.localStorage.getItem = () => { throw Error('blocked'); };
  assert.equal(await recover(), 'idle');
  assert.deepEqual(methods(), []);
});

test('a restored tab clears its token if another tab claimed confirmation', async () => {
  await start();
  const key = 'dv_flow_pending';
  const state = JSON.parse(window.localStorage.getItem(key));
  window.localStorage.setItem(key, JSON.stringify({ ...state, phase: 'check' }));
  reply = () => Response.json({ plan: 'free' });
  assert.equal(await recover(), 'pending');
  assert.deepEqual(methods(), ['GET']);
  assert.equal(window.sessionStorage.getItem('dv_flow_return'), null);
});
