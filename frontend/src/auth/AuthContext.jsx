import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router';
import { toast } from 'sonner';
import { api, setUnauthorizedHandler } from '../api/client.js';

/**
 * Giữ currentUser cho cả app (component-tree.md, "Khung dùng chung").
 * authStatus: 'loading' khi đang gọi GET /users/me lần đầu, sau đó 'guest' hoặc 'authenticated'.
 */
const AuthContext = createContext(null);

export const ROLE_HOME = { CUSTOMER: '/', STAFF: '/manage/orders', ADMIN: '/manage/reports' };

/** Chỉ nhận đường dẫn nội bộ: bắt đầu bằng "/" nhưng không phải "//". */
export function safeRedirect(value) {
  return typeof value === 'string' && value.startsWith('/') && !value.startsWith('//') ? value : null;
}

export function AuthProvider({ children }) {
  const [currentUser, setCurrentUser] = useState(null);
  const [authStatus, setAuthStatus] = useState('loading');
  // Vì sao vừa thành khách: 'signedOut' (tự đăng xuất: về /login trơn) hoặc 'expired' (hết phiên:
  // /login?expired=1&redirect=...). Guard đọc giá trị này vì nó render trước lệnh navigate.
  const [guestReason, setGuestReason] = useState(null);
  const navigate = useNavigate();

  const applyUser = useCallback((user) => {
    setCurrentUser(user);
    setAuthStatus(user ? 'authenticated' : 'guest');
  }, []);

  const refreshUser = useCallback(async () => {
    try {
      const { user } = await api('/users/me');
      applyUser(user);
      return user;
    } catch (err) {
      if (err.status === 401) applyUser(null);
      else setAuthStatus((s) => (s === 'loading' ? 'guest' : s));
      return null;
    }
  }, [applyUser]);

  useEffect(() => {
    let alive = true;
    api('/users/me')
      .then(({ user }) => alive && applyUser(user))
      .catch(() => alive && applyUser(null));
    return () => {
      alive = false;
    };
  }, [applyUser]);

  useEffect(() => {
    setUnauthorizedHandler(() => {
      setGuestReason('expired');
      applyUser(null);
      toast.error('Phiên đăng nhập đã hết hạn');
      const here = window.location.pathname + window.location.search;
      navigate(`/login?expired=1&redirect=${encodeURIComponent(here)}`, { replace: true });
    });
    return () => setUnauthorizedHandler(null);
  }, [applyUser, navigate]);

  const login = useCallback(
    async (identifier, password) => {
      const data = await api('/auth/login', { method: 'POST', body: { identifier, password } });
      setGuestReason(null);
      applyUser(data.user);
      return data;
    },
    [applyUser],
  );

  const logout = useCallback(async () => {
    // Chỉ xoá currentUser khi server đã huỷ session (component-tree mục 4).
    await api('/auth/logout', { method: 'POST' });
    setGuestReason('signedOut');
    applyUser(null);
  }, [applyUser]);

  const value = useMemo(
    () => ({ currentUser, authStatus, guestReason, login, logout, refreshUser, setCurrentUser: applyUser }),
    [currentUser, authStatus, guestReason, login, logout, refreshUser, applyUser],
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth phải dùng bên trong <AuthProvider>');
  return ctx;
}
