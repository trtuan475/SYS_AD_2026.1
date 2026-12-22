import { useState } from 'react';
import { Link, NavLink, Outlet, useLocation, useMatch } from 'react-router';
import { useAuth } from '../auth/AuthContext.jsx';
import AccountMenu from '../components/AccountMenu.jsx';
import Icon from '../components/Icon.jsx';
import { CatalogLocaleProvider, useLocale } from '../locales/CatalogLocale.jsx';
import LanguageSwitcher from '../locales/LanguageSwitcher.jsx';
import './layouts.css';

/** Menu theo role (rbac-matrix.md): Staff thấy A1–A3, Admin thấy A1–A5. */
export const OPS_NAV = [
  { to: '/manage/orders', icon: 'receipt', label: 'ops.orders', roles: ['STAFF', 'ADMIN'] },
  { to: '/manage/products', icon: 'box', label: 'ops.products', roles: ['STAFF', 'ADMIN'] },
  { to: '/manage/inventory', icon: 'layers', label: 'ops.inventory', roles: ['STAFF', 'ADMIN'] },
  { to: '/manage/promotions', icon: 'tag', label: 'ops.promotions', roles: ['ADMIN'] },
  { to: '/manage/reports', icon: 'chart', label: 'ops.reports', roles: ['ADMIN'] },
];

export default function OperationsLayout() {
  const productsMatch = useMatch('/manage/products');
  const inventoryMatch = useMatch('/manage/inventory');
  const localized = Boolean(productsMatch || inventoryMatch);
  return (
    <CatalogLocaleProvider enabled={localized}>
      <OperationsContent localized={localized} />
    </CatalogLocaleProvider>
  );
}

function OperationsContent({ localized }) {
  const { language, t } = useLocale();
  const { currentUser } = useAuth();
  const [openAt, setOpenAt] = useState(null);
  const location = useLocation();
  const items = OPS_NAV.filter((n) => n.roles.includes(currentUser.role));
  const current = items.find((n) => location.pathname.startsWith(n.to));

  const open = openAt === location.key;
  const setOpen = (fn) => setOpenAt(fn(open) ? location.key : null);

  return (
    <div className="ops" lang={language}>
      <aside className={`ops-side${open ? ' ops-side--open' : ''}`} aria-label={t('account.manage')}>
        <Link to="/" className="logo logo--ops">
          AURA WEAR
        </Link>
        <div className="ops-side__sub">{t('account.manage')} · {currentUser.role === 'ADMIN' ? 'Admin' : 'Staff'}</div>
        <nav className="ops-side__nav">
          {items.map((n) => (
            <NavLink key={n.to} to={n.to} className="ops-nav">
              <Icon name={n.icon} size={17} /> {t(n.label)}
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
            aria-label={t(open ? 'store.closeMenu' : 'store.openMenu')}
            aria-expanded={open}
            onClick={() => setOpen((o) => !o)}
          >
            <Icon name={open ? 'x' : 'menu'} size={22} />
          </button>
          <div className="ops-top__title serif">{t(current?.label ?? 'account.manage')}</div>
          {localized && <LanguageSwitcher />}
          <AccountMenu />
        </header>
        <main id="main" className="ops-main">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
