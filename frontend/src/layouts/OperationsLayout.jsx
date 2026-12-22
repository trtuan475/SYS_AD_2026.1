import { useState } from 'react';
import { Link, NavLink, Outlet, useLocation } from 'react-router';
import { useAuth } from '../auth/AuthContext.jsx';
import AccountMenu from '../components/AccountMenu.jsx';
import Icon from '../components/Icon.jsx';
import LangSwitch from '../components/LangSwitch.jsx';
import { useI18n } from '../i18n/I18nContext.jsx';
import './layouts.css';

export const OPS_NAV = [
  { to: '/manage/orders', icon: 'receipt', label: 'Đơn hàng', labelKey: 'ops.orders', roles: ['STAFF', 'ADMIN'] },
  { to: '/manage/products', icon: 'box', label: 'Sản phẩm', labelKey: 'ops.products', roles: ['STAFF', 'ADMIN'] },
  { to: '/manage/inventory', icon: 'layers', label: 'Tồn kho', labelKey: 'ops.inventory', roles: ['STAFF', 'ADMIN'] },
  { to: '/manage/promotions', icon: 'tag', label: 'Khuyến mãi', labelKey: 'ops.promotions', roles: ['ADMIN'] },
  { to: '/manage/reports', icon: 'chart', label: 'Báo cáo', labelKey: 'ops.reports', roles: ['ADMIN'] },
];

export default function OperationsLayout() {
  const { currentUser } = useAuth();
  const { t } = useI18n();
  const [openAt, setOpenAt] = useState(null);
  const location = useLocation();
  const items = OPS_NAV.filter((n) => n.roles.includes(currentUser.role));
  const current = items.find((n) => location.pathname.startsWith(n.to));

  const open = openAt === location.key;
  const setOpen = (fn) => setOpenAt(fn(open) ? location.key : null);

  return (
    <div className="ops">
      <aside className={`ops-side${open ? ' ops-side--open' : ''}`} aria-label={t('ops.title')}>
        <Link to="/" className="logo logo--ops">
          AURA WEAR
        </Link>
        <div className="ops-side__sub">
          {t('ops.title')} · {currentUser.role === 'ADMIN' ? 'Admin' : 'Staff'}
        </div>
        <nav className="ops-side__nav">
          {items.map((n) => (
            <NavLink key={n.to} to={n.to} className="ops-nav">
              <Icon name={n.icon} size={17} /> {t(n.labelKey)}
            </NavLink>
          ))}
        </nav>
        <div style={{ flex: 1 }} />
        <Link to="/" className="ops-nav">
          <Icon name="right" size={17} /> {t('ops.viewStore')}
        </Link>
      </aside>
      <div className="ops-body">
        <header className="ops-top">
          <button
            type="button"
            className="icon-btn ops-top__burger"
            aria-label={open ? t('common.closeMenu') : t('common.openMenu')}
            aria-expanded={open}
            onClick={() => setOpen((o) => !o)}
          >
            <Icon name={open ? 'x' : 'menu'} size={22} />
          </button>
          <div className="ops-top__title serif">{current ? t(current.labelKey) : t('ops.title')}</div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <LangSwitch />
            <AccountMenu />
          </div>
        </header>
        <main id="main" className="ops-main">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
