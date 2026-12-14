/**
 * Thin fetch wrapper for the backend API (/api/v1).
 * Throws an Error carrying the shared error format { code, message, details }.
 */
const BASE = '/api/v1';

export async function api(path, { method = 'GET', body, headers } = {}) {
  const res = await fetch(`${BASE}${path}`, {
    method,
    credentials: 'include',
    headers: { ...(body ? { 'Content-Type': 'application/json' } : {}), ...headers },
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = res.status === 204 ? null : await res.json().catch(() => null);
  if (!res.ok) {
    const err = new Error(data?.error?.message ?? res.statusText);
    Object.assign(err, { status: res.status, code: data?.error?.code, details: data?.error?.details });
    throw err;
  }
  return data;
}
