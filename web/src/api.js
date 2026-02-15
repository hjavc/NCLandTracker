const BASE = '';

export async function fetchEvents(params = {}) {
  const qs = new URLSearchParams();
  for (const [k, v] of Object.entries(params)) {
    if (v !== null && v !== undefined && v !== '') qs.set(k, v);
  }
  const resp = await fetch(`${BASE}/api/events?${qs}`);
  if (!resp.ok) throw new Error(`API error: ${resp.status}`);
  return resp.json();
}

export async function fetchEvent(id) {
  const resp = await fetch(`${BASE}/api/events/${id}`);
  if (!resp.ok) throw new Error(`API error: ${resp.status}`);
  return resp.json();
}

export async function createEvent(data) {
  const resp = await fetch(`${BASE}/api/events`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({}));
    throw new Error(err.detail || `API error: ${resp.status}`);
  }
  return resp.json();
}

export async function triggerIngest() {
  const resp = await fetch(`${BASE}/api/ingest/run`, { method: 'POST' });
  if (!resp.ok) throw new Error(`API error: ${resp.status}`);
  return resp.json();
}

export async function fetchPlaces() {
  const resp = await fetch(`${BASE}/api/places`);
  if (!resp.ok) throw new Error(`API error: ${resp.status}`);
  return resp.json();
}
