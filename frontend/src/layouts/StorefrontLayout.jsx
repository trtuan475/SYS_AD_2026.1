import { useEffect, useState } from 'react';
import { Link, NavLink, Outlet, useLocation, useMatch, useNavigate, useSearchParams } from 'react-router';
import { api } from '../api/client.js';
import { useAuth } from '../auth/AuthContext.jsx';
import AccountMenu from '../components/AccountMenu.jsx';
import Icon from '../components/Icon.jsx';
import { CatalogLocaleProvider, useLocale } from '../locales/CatalogLocale.jsx';
import './layouts.css';

function SearchBar({ onDone, testId }) {
  const { t } = useLocale();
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
        placeholder={t('store.searchHint')}
        aria-label={t('store.search')}
      />
    </form>
  );
}

/** Layout cửa hàng: Header (danh mục, tìm kiếm, giỏ hàng, tài khoản), nội dung, Footer. */
export default function StorefrontLayout() {
  const catalogMatch = useMatch('/products');
  const productMatch = useMatch('/products/:id');
  const localized = Boolean(catalogMatch || productMatch);
  return (
    <CatalogLocaleProvider enabled={localized}>
      <StorefrontContent localized={localized} />
    </CatalogLocaleProvider>
  );
}

function StorefrontContent({ localized }) {
  const { language, setLanguage, t } = useLocale();
  const { currentUser } = useAuth();
  const [categories, setCategories] = useState([]);
  // Menu mobile chỉ mở cho đúng trang lúc bấm; đổi trang là tự đóng.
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
    <div className="store" lang={language}>
      <a href="#main" className="skip-link">
        {t('store.skip')}
      </a>
      <div className="promo-bar">{t('store.promo')}</div>
      <header className="store-header">
        <div className="store-header__row container">
          <button
            type="button"
            className="icon-btn store-header__burger"
            aria-label={t(drawer ? 'store.closeMenu' : 'store.openMenu')}
            aria-expanded={drawer}
            aria-controls="store-drawer"
            onClick={() => setDrawer((d) => !d)}
          >
            <Icon name={drawer ? 'x' : 'menu'} size={22} />
          </button>
          <nav className="store-header__nav" aria-label={t('catalog.categories')}>
            {catLinks}
          </nav>
          <Link to="/" className="logo" aria-label={t('store.home')}>
            AURA WEAR
          </Link>
          <div className="store-header__tools">
            <div className="store-header__search">
              <SearchBar testId="catalog-search" />
            </div>
            <AccountMenu compact />
            {showCart && (
              <Link to="/cart" className="icon-btn" aria-label={t('store.cart')}>
                <Icon name="bag" size={20} />
              </Link>
            )}
          </div>
        </div>
        <div className="store-header__mobile-search container">
          <SearchBar />
        </div>
        {localized && (
          <div className="container store-header__locale">
            <div className="catalog-language" role="group" aria-label={t('store.language')}>
              {['vi', 'en'].map((code) => (
                <button
                  key={code}
                  type="button"
                  lang={code}
                  aria-pressed={language === code}
                  onClick={() => setLanguage(code)}
                >
                  {code.toUpperCase()}
                </button>
              ))}
            </div>
          </div>
        )}
        {drawer && (
          <nav id="store-drawer" className="store-drawer container" aria-label={t('catalog.categories')}>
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
            <p>{t('store.about')}</p>
          </div>
          <div>
            <h2>{t('store.shopping')}</h2>
            <p>
              <Link to="/products">{t('catalog.allProducts')}</Link>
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
            <h2>{t('store.support')}</h2>
            <p>
              {t('store.returns')}
              <br />
              {t('store.terms')}
              <br />
              {t('store.privacy')}
            </p>
          </div>
          <div>
            <h2>{t('store.contact')}</h2>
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
