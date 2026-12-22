import { useEffect, useState } from 'react';
import { Link, NavLink, Outlet, useLocation, useNavigate, useSearchParams } from 'react-router';
import { api } from '../api/client.js';
import { useAuth } from '../auth/AuthContext.jsx';
import AccountMenu from '../components/AccountMenu.jsx';
import Icon from '../components/Icon.jsx';
import LangSwitch from '../components/LangSwitch.jsx';
import { useI18n } from '../i18n/I18nContext.jsx';
import './layouts.css';

function SearchBar({ onDone, testId }) {
  const { t } = useI18n();
  const [params] = useSearchParams();
  const [q, setQ] = useState(params.get('q') ?? '');
  const navigate = useNavigate();
  return (
    <form
      role="search"
      className="searchbar"
      onSubmit={(e) => {
        e.preventDefault();
        const term = q.trim();
        navigate(term ? `/products?q=${encodeURIComponent(term)}` : '/products');
        onDone?.();
      }}
    >
      <Icon name="search" size={16} />
      <input
        type="search"
        data-testid={testId}
        value={q}
        maxLength={100}
        onChange={(e) => setQ(e.target.value)}
        placeholder={t('common.searchPlaceholder')}
        aria-label={t('common.searchAria')}
      />
    </form>
  );
}

export default function StorefrontLayout() {
  const { currentUser } = useAuth();
  const { t } = useI18n();
  const [categories, setCategories] = useState([]);
  const [drawerAt, setDrawerAt] = useState(null);
  const location = useLocation();
  const showCart = !currentUser || currentUser.role === 'CUSTOMER';

  useEffect(() => {
    api('/categories')
      .then((res) => setCategories((res.data ?? []).filter((c) => c.status === 'ACTIVE')))
      .catch(() => setCategories([]));
  }, []);

  const drawer = drawerAt === location.key;
  const setDrawer = (fn) => setDrawerAt(fn(drawer) ? location.key : null);

  const catLinks = categories.map((c) => (
    <NavLink key={c.categoryId} to={`/products?categoryId=${c.categoryId}`}>
      {c.name}
    </NavLink>
  ));

  return (
    <div className="store">
      <a href="#main" className="skip-link">
        {t('common.skipToContent')}
      </a>
      <div className="promo-bar">{t('common.promoBar')}</div>
      <header className="store-header">
        <div className="store-header__row container">
          <button
            type="button"
            className="icon-btn store-header__burger"
            aria-label={drawer ? t('common.closeMenu') : t('common.openMenu')}
            aria-expanded={drawer}
            aria-controls="store-drawer"
            onClick={() => setDrawer((d) => !d)}
          >
            <Icon name={drawer ? 'x' : 'menu'} size={22} />
          </button>
          <nav className="store-header__nav" aria-label={t('common.categoriesNav')}>
            {catLinks}
          </nav>
          <Link to="/" className="logo" aria-label={t('common.homeAria')}>
            AURA WEAR
          </Link>
          <div className="store-header__tools">
            <div className="store-header__search">
              <SearchBar testId="catalog-search" />
            </div>
            <LangSwitch />
            <AccountMenu compact />
            {showCart && (
              <Link to="/cart" className="icon-btn" aria-label={t('common.cart')}>
                <Icon name="bag" size={20} />
              </Link>
            )}
          </div>
        </div>
        <div className="store-header__mobile-search container">
          <SearchBar />
        </div>
        {drawer && (
          <nav id="store-drawer" className="store-drawer container" aria-label={t('common.categoriesNav')}>
            {catLinks}
          </nav>
        )}
      </header>
      <main id="main" className="store-main">
        <Outlet />
      </main>
      <footer className="store-footer">
        <div className="container store-footer__grid">
          <div>
            <div className="logo logo--footer">AURA WEAR</div>
            <p>{t('common.footerDesc')}</p>
          </div>
          <div>
            <h2>{t('common.footerShop')}</h2>
            <p>
              <Link to="/products">{t('common.footerAllProducts')}</Link>
              <br />
              {categories.slice(0, 3).map((c) => (
                <span key={c.categoryId}>
                  <Link to={`/products?categoryId=${c.categoryId}`}>{c.name}</Link>
                  <br />
                </span>
              ))}
            </p>
          </div>
          <div>
            <h2>{t('common.footerSupport')}</h2>
            <p>
              {t('common.footerReturns')}
              <br />
              {t('common.footerTerms')}
              <br />
              {t('common.footerPrivacy')}
            </p>
          </div>
          <div>
            <h2>{t('common.footerContact')}</h2>
            <p>
              1900 6868
              <br />
              hotro@aura-wear.vn
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}
