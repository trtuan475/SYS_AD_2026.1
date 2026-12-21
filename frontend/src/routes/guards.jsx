import { Navigate, Outlet, useLocation } from 'react-router';
import { ROLE_HOME, useAuth } from '../auth/AuthContext.jsx';
import ForbiddenPage from '../pages/ForbiddenPage.jsx';
import LoadingScreen from '../components/LoadingScreen.jsx';

/** Bảng guard trong component-tree.md và rbac-matrix.md. Dùng làm route cha: <Route element={<RequireAuth />}>. */

function toLogin(location, guestReason) {
  if (guestReason === 'signedOut') return <Navigate to="/login" replace />;
  const here = encodeURIComponent(location.pathname + location.search);
  const expired = guestReason === 'expired' ? 'expired=1&' : '';
  return <Navigate to={`/login?${expired}redirect=${here}`} replace />;
}

export function RequireAuth() {
  const { authStatus, guestReason } = useAuth();
  const location = useLocation();
  if (authStatus === 'loading') return <LoadingScreen />;
  if (authStatus === 'guest') return toLogin(location, guestReason);
  return <Outlet />;
}

export function RequireRole({ roles }) {
  const { authStatus, currentUser, guestReason } = useAuth();
  const location = useLocation();
  if (authStatus === 'loading') return <LoadingScreen />;
  if (authStatus === 'guest') return toLogin(location, guestReason);
  if (!roles.includes(currentUser.role)) return <ForbiddenPage />;
  return <Outlet />;
}

export function GuestOnlyRoute() {
  const { authStatus, currentUser } = useAuth();
  if (authStatus === 'loading') return <LoadingScreen />;
  if (authStatus === 'authenticated') return <Navigate to={ROLE_HOME[currentUser.role] ?? '/'} replace />;
  return <Outlet />;
}
