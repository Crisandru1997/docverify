// A lost POST response is ambiguous. Only the webhook and read-only status
// checks can reconcile it safely. Never replay /confirm or start a new order.
const KEY = 'dv_flow_pending';
const RETURN = 'dv_flow_return';
const DAY = 24 * 60 * 60 * 1000;
const flights = new Map();

async function fingerprint(value) {
  const bytes = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(value));
  return Array.from(new Uint8Array(bytes), b => b.toString(16).padStart(2, '0')).join('');
}

export async function beginFlow(userId, redirectUrl) {
  if (!userId) throw new Error('Inicia sesión para continuar.');
  // The backend returns the opaque value directly after "?token=".
  const separator = redirectUrl?.indexOf('?token=') ?? -1;
  const token = separator < 0 ? null : redirectUrl.slice(separator + 7);
  const expected = token ? await fingerprint(token) : null;
  window.sessionStorage.removeItem(RETURN);
  window.localStorage.setItem(KEY, JSON.stringify({
    id: crypto.randomUUID(), owner: userId, expected, expires: Date.now() + DAY, phase: 'away',
  }));
}

function read() {
  const raw = window.localStorage.getItem(KEY);
  if (!raw) return null;
  if (raw === 'true') return { phase: 'legacy' };
  let state;
  try { state = JSON.parse(raw); } catch { return null; }
  if (!state?.id || !state.owner || !(state.expires > Date.now())) {
    window.localStorage.removeItem(KEY);
    window.sessionStorage.removeItem(RETURN);
    return null;
  }
  return state;
}

export function captureReturn() {
  const url = new URL(window.location.href);
  const token = url.searchParams.get('token');
  if (!token) return;
  const state = read();
  if (!state) return;
  try {
    saveReturn(state, token);
  } finally {
    url.searchParams.delete('token');
    window.history.replaceState(window.history.state, '', url.pathname + url.search + url.hash);
  }
}

function saveReturn(state, token) {
  if (state.phase === 'away') {
    // Only this tab may submit the first confirmation, after login.
    window.sessionStorage.setItem(RETURN, JSON.stringify({
      id: state.id, token, expires: Date.now() + 15 * 60 * 1000,
    }));
    window.localStorage.setItem(KEY, JSON.stringify({ ...state, phase: 'ready' }));
  } else if (state.phase === 'legacy') {
    // Old checkouts have no account binding. Rely on webhook reconciliation.
    window.localStorage.setItem(KEY, JSON.stringify({
      id: crypto.randomUUID(), owner: 'legacy', phase: 'check', expires: Date.now() + DAY,
    }));
  }
}

async function reconcile(state, session, apiBase) {
  const headers = { Authorization: 'Bearer ' + session.access_token };
  let request = { method: 'GET', headers, cache: 'no-store' };
  let endpoint = 'status';
  if (state.phase === 'ready') {
    const raw = window.sessionStorage.getItem(RETURN);
    let saved;
    try { saved = JSON.parse(raw); } catch { /* status only */ }
    const valid = saved?.id === state.id && saved.expires > Date.now() && saved.token
      && state.expected && await fingerprint(saved.token) === state.expected;
    const latest = read();
    if (latest?.id !== state.id) return 'idle';
    if (valid && latest.phase === 'ready') {
      // Claim before any network I/O, including navigation or a reload.
      window.localStorage.setItem(KEY, JSON.stringify({ ...state, phase: 'check' }));
      window.sessionStorage.removeItem(RETURN);
      endpoint = 'confirm';
      request = {
        method: 'POST', headers: { ...headers, 'Content-Type': 'application/json' },
        body: JSON.stringify({ token: saved.token }),
      };
    } else if (saved?.id === state.id) {
      window.sessionStorage.removeItem(RETURN);
    }
  }
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 15000);
  try {
    const res = await fetch(apiBase + '/subscription/' + endpoint, {
      ...request, signal: controller.signal,
    });
    if (!res.ok) return 'pending';
    const data = await res.json();
    if (data.plan !== 'pro' || (endpoint === 'status' && data.status !== 'active')) return 'pending';
    if (read()?.id !== state.id) return 'idle';
    window.localStorage.removeItem(KEY);
    window.sessionStorage.removeItem(RETURN);
    return 'active';
  } finally {
    clearTimeout(timer);
  }
}

export async function recoverFlow(session, apiBase) {
  let state;
  try { state = read(); } catch { return 'idle'; }
  if (!state || !['ready', 'check'].includes(state.phase)) {
    try { window.sessionStorage.removeItem(RETURN); } catch { /* storage disabled */ }
    return 'idle';
  }
  try {
    const saved = window.sessionStorage.getItem(RETURN);
    if (saved) {
      try {
        const info = JSON.parse(saved);
        if (state.phase === 'check' || info.expires <= Date.now() || info.id !== state.id) window.sessionStorage.removeItem(RETURN);
      } catch { window.sessionStorage.removeItem(RETURN); }
    }
    if (!session?.access_token || !session.user?.id) return 'login';
    if (state.owner !== 'legacy' && session.user.id !== state.owner) return 'mismatch';
    if (!flights.has(state.id)) {
      const run = () => {
        const current = read();
        // Another tab may have completed or claimed the POST while we waited.
        if (!current || (current.id === state.id && current.phase === 'check')) {
          window.sessionStorage.removeItem(RETURN);
        }
        return current?.id === state.id ? reconcile(current, session, apiBase) : 'idle';
      };
      const task = globalThis.navigator?.locks
        ? navigator.locks.request('docverify-flow-' + state.id, run)
        : Promise.resolve().then(run);
      flights.set(state.id, task.finally(() => flights.delete(state.id)));
    }
    return await flights.get(state.id);
  } catch {
    return 'pending';
  }
}
