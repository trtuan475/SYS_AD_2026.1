import { useEffect, useState } from 'react';
import { Link, NavLink, Outlet, useLocation, useNavigate, useSearchParams } from 'react-router';
import { api } from '../api/client.js';
import { useAuth } from '../auth/AuthContext.jsx';
import AccountMenu from '../components/AccountMenu.jsx';
import Icon from '../components/Icon.jsx';
import './layouts.css';

function SearchBar({ onDone, testId }) {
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
        placeholder="Tìm áo khoác, quần jean…"
        aria-label="Tìm kiếm sản phẩm"
      />
    </form>
  );
}

/** Layout cửa hàng: Header (danh mục, tìm kiếm, giỏ hàng, tài khoản), nội dung, Footer. */
export default function StorefrontLayout() {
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
    <div className="store">
      <a href="#main" className="skip-link">
        Bỏ qua tới nội dung
      </a>
      <div className="promo-bar">Miễn phí giao hàng cho đơn từ 500.000 ₫ · Đổi trả trong 30 ngày</div>
      <header className="store-header">
        <div className="store-header__row container">
          <button
            type="button"
            className="icon-btn store-header__burger"
            aria-label={drawer ? 'Đóng menu' : 'Mở menu'}
            aria-expanded={drawer}
            aria-controls="store-drawer"
            onClick={() => setDrawer((d) => !d)}
          >
            <Icon name={drawer ? 'x' : 'menu'} size={22} />
          </button>
          <nav className="store-header__nav" aria-label="Danh mục">
            {catLinks}
          </nav>
          <Link to="/" className="logo" aria-label="AURA WEAR, trang chủ">
            AURA WEAR
          </Link>
          <div className="store-header__tools">
            <div className="store-header__search">
              <SearchBar testId="catalog-search" />
            </div>
            <AccountMenu compact />
            {showCart && (
              <Link to="/cart" className="icon-btn" aria-label="Giỏ hàng">
                <Icon name="bag" size={20} />
              </Link>
            )}
          </div>
        </div>
        <div className="store-header__mobile-search container">
          <SearchBar />
        </div>
        {drawer && (
          <nav id="store-drawer" className="store-drawer container" aria-label="Danh mục">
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
            <p>Thời trang tối giản, may tại Việt Nam. Miễn phí giao hàng cho đơn từ 500.000 ₫, đổi trả trong 30 ngày.</p>
          </div>
          <div>
            <h2>Mua sắm</h2>
            <p>
              <Link to="/products">Tất cả sản phẩm</Link>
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
            <h2>Hỗ trợ</h2>
            <p>
              Chính sách đổi trả
              <br />
              Điều khoản sử dụng
              <br />
              Chính sách bảo mật
            </p>
          </div>
          <div>
            <h2>Liên hệ</h2>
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
