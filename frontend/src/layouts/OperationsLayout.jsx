import { useState } from 'react';
import { Link, NavLink, Outlet, useLocation } from 'react-router';
import { useAuth } from '../auth/AuthContext.jsx';
import AccountMenu from '../components/AccountMenu.jsx';
import Icon from '../components/Icon.jsx';
import './layouts.css';

/** Menu theo role (rbac-matrix.md): Staff thấy A1–A3, Admin thấy A1–A5. */
export const OPS_NAV = [
  { to: '/manage/orders', icon: 'receipt', label: 'Đơn hàng', roles: ['STAFF', 'ADMIN'] },
  { to: '/manage/products', icon: 'box', label: 'Sản phẩm', roles: ['STAFF', 'ADMIN'] },
  { to: '/manage/inventory', icon: 'layers', label: 'Tồn kho', roles: ['STAFF', 'ADMIN'] },
  { to: '/manage/promotions', icon: 'tag', label: 'Khuyến mãi', roles: ['ADMIN'] },
  { to: '/manage/reports', icon: 'chart', label: 'Báo cáo', roles: ['ADMIN'] },
];

export default function OperationsLayout() {
  const { currentUser } = useAuth();
  const [openAt, setOpenAt] = useState(null);
  const location = useLocation();
  const items = OPS_NAV.filter((n) => n.roles.includes(currentUser.role));
  const current = items.find((n) => location.pathname.startsWith(n.to));

  const open = openAt === location.key;
  const setOpen = (fn) => setOpenAt(fn(open) ? location.key : null);

  return (
    <div className="ops">
      <aside className={`ops-side${open ? ' ops-side--open' : ''}`} aria-label="Trang quản lý">
        <Link to="/" className="logo logo--ops">
          AURA WEAR
        </Link>
        <div className="ops-side__sub">Trang quản lý · {currentUser.role === 'ADMIN' ? 'Admin' : 'Staff'}</div>
        <nav className="ops-side__nav">
          {items.map((n) => (
            <NavLink key={n.to} to={n.to} className="ops-nav">
              <Icon name={n.icon} size={17} /> {n.label}
            </NavLink>
          ))}
        </nav>
        <div style={{ flex: 1 }} />
        <Link to="/" className="ops-nav">
          <Icon name="right" size={17} /> Xem cửa hàng
        </Link>
      </aside>
      <div className="ops-body">
        <header className="ops-top">
          <button
            type="button"
            className="icon-btn ops-top__burger"
            aria-label={open ? 'Đóng menu' : 'Mở menu'}
            aria-expanded={open}
            onClick={() => setOpen((o) => !o)}
          >
            <Icon name={open ? 'x' : 'menu'} size={22} />
          </button>
          <div className="ops-top__title serif">{current?.label ?? 'Trang quản lý'}</div>
          <AccountMenu />
        </header>
        <main id="main" className="ops-main">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
