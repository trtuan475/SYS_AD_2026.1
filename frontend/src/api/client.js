/**
 * Thin fetch wrapper for the backend API (/api/v1).
 * Throws an Error carrying the shared error format { code, message, details } plus `status`.
 * A 401 from any call except the auth endpoints is reported to the handler AuthProvider registers,
 * which clears currentUser and sends the user to /login (component-tree: "Xử lý 401 chung").
 */
const BASE = '/api/v1';
// GET /users/me chỉ dùng để hỏi "đã đăng nhập chưa" lúc mở app, nên 401 ở đó không phải hết phiên.
const NO_GLOBAL_401 = ['/auth/login', '/auth/register', '/auth/logout', 'GET /users/me'];

let onUnauthorized = null;
export function setUnauthorizedHandler(handler) {
  onUnauthorized = handler;
}

export async function api(path, { method = 'GET', body, headers, signal } = {}) {
  const isForm = body instanceof FormData;
  let res;
  try {
    res = await fetch(`${BASE}${path}`, {
      method,
      credentials: 'include',
      signal,
      headers: { ...(body && !isForm ? { 'Content-Type': 'application/json' } : {}), ...headers },
      body: body ? (isForm ? body : JSON.stringify(body)) : undefined,
    });
  } catch (cause) {
    if (cause.name === 'AbortError') throw cause;
    const err = new Error('Không kết nối được máy chủ, thử lại sau');
    Object.assign(err, { status: 0, code: 'NETWORK_ERROR' });
    throw err;
  }
  const data = res.status === 204 ? null : await res.json().catch(() => null);
  if (!res.ok) {
    const err = new Error(data?.error?.message ?? res.statusText);
    Object.assign(err, { status: res.status, code: data?.error?.code, details: data?.error?.details });
    const bare = path.split('?')[0];
    const isGlobal = !NO_GLOBAL_401.includes(bare) && !NO_GLOBAL_401.includes(`${method} ${bare}`);
    if (res.status === 401 && isGlobal && onUnauthorized) onUnauthorized(err);
    throw err;
  }
  return data;
}

/** Map `details` of a 400 VALIDATION_ERROR to { fieldName: message }. Accepts the list or object form. */
export function fieldErrorsFrom(err) {
  const details = err?.details;
  if (!details) return {};
  const out = {};
  const list = Array.isArray(details) ? details : Array.isArray(details.fields) ? details.fields : null;
  if (list) {
    for (const d of list) {
      const key = d.field ?? (Array.isArray(d.loc) ? d.loc[d.loc.length - 1] : undefined);
      if (key && !out[key]) out[key] = d.message ?? d.msg;
    }
    return out;
  }
  if (typeof details === 'object') {
    for (const [k, v] of Object.entries(details)) if (typeof v === 'string') out[k] = v;
  }
  return out;
}
