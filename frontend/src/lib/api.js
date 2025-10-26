const BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const TOKEN = import.meta.env.VITE_API_TOKEN || 'devtoken123';

function headers() {
  return {
    'Content-Type': 'application/json',
    Authorization: `Bearer ${TOKEN}`,
  };
}

async function handleRes(res) {
  const text = await res.text();
  let body = text;
  try { body = text ? JSON.parse(text) : null; } catch {}
  if (!res.ok) {
    const err = new Error('API error');
    err.status = res.status;
    err.body = body;
    throw err;
  }
  return body;
}

export async function listPatos(limit = 20) {
  const res = await fetch(`${BASE}/pato?limit=${limit}`, { headers: headers() });
  return handleRes(res);
}

export async function getPato(id) {
  const res = await fetch(`${BASE}/pato/${encodeURIComponent(id)}`, { headers: headers() });
  return handleRes(res);
}

export async function postIngest(payload) {
  const res = await fetch(`${BASE}/ingest`, { method: 'POST', headers: headers(), body: JSON.stringify(payload) });
  return handleRes(res);
}

export async function postPlan(id) {
  const res = await fetch(`${BASE}/pato/${encodeURIComponent(id)}/plan`, { method: 'POST', headers: headers() });
  return handleRes(res);
}

export async function getSummary() {
  const res = await fetch(`${BASE}/analytics/summary`, { headers: headers() });
  return handleRes(res);
}

// also expose getSummary on the default export so callers using
// `import api from '../lib/api'` can call `api.getSummary()`
export default { listPatos, getPato, postIngest, postPlan, getSummary };
