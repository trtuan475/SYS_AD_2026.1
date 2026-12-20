import { useEffect, useState } from 'react';
import { Link } from 'react-router';
import { api } from '../api/client.js';
import ProductCard, { ProductCardSkeleton } from '../components/ProductCard.jsx';
import './pages.css';

const RECOMMEND_TIMEOUT_MS = 2000;

/**
 * RecommendationSection (U11, Phan Hoàng Quân): GET /recommendations?limit=8, tối đa 2 giây (NFR).
 * Chậm hoặc lỗi thì ẩn cả section. Trong lúc API recommendation chưa có (404), tạm lấy 8 sản phẩm
 * mới nhất từ GET /products để trang chủ không trống; Quân bỏ nhánh này khi xong API.
 */
function RecommendationSection() {
  const [items, setItems] = useState(null);

  useEffect(() => {
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), RECOMMEND_TIMEOUT_MS);
    (async () => {
      try {
        const res = await api('/recommendations?limit=8', { signal: ctrl.signal });
        setItems(res.data ?? []);
      } catch (err) {
        if (err.status === 404) {
          const res = await api('/products?limit=8', { signal: ctrl.signal }).catch(() => null);
          setItems(res?.data ?? []);
        } else setItems([]);
      } finally {
        clearTimeout(timer);
      }
    })();
    return () => {
      clearTimeout(timer);
      ctrl.abort();
    };
  }, []);

  if (items && items.length === 0) return null;
  return (
    <section className="container home-section" aria-labelledby="rec-title">
      <div className="home-section__head">
        <div>
          <h2 id="rec-title" className="home-section__title">
            Gợi ý cho bạn
          </h2>
          <p className="muted">Chọn theo những món bạn đã xem và đã mua</p>
        </div>
        <Link to="/products" className="uline">
          Xem tất cả
        </Link>
      </div>
      <div className="product-grid" aria-busy={!items}>
        {items ? items.slice(0, 8).map((p) => <ProductCard key={p.productId} product={p} />) : Array.from({ length: 4 }, (_, i) => <ProductCardSkeleton key={i} />)}
      </div>
    </section>
  );
}

function CategoryShortcuts() {
  const [cats, setCats] = useState([]);
  useEffect(() => {
    api('/categories')
      .then((res) => setCats((res.data ?? []).filter((c) => c.status === 'ACTIVE')))
      .catch(() => setCats([]));
  }, []);
  if (!cats.length) return null;
  return (
    <nav className="home-cats" aria-label="Danh mục sản phẩm">
      {cats.map((c) => (
        <Link key={c.categoryId} to={`/products?categoryId=${c.categoryId}`} className="serif">
          {c.name}
        </Link>
      ))}
    </nav>
  );
}

/** U5, U11 · HomePage (component-tree.md mục 1). */
export default function HomePage() {
  return (
    <>
      <section className="container hero">
        <div className="hero__text">
          <div className="eyebrow">Bộ sưu tập Đông 2026</div>
          <h1 className="hero__title">
            Mặc ấm,
            <br />
            sống chậm.
          </h1>
          <p className="hero__lead muted">Len mỏng, denim wash và kaki màu đất cho mùa lạnh. Miễn phí giao hàng cho đơn từ 500.000 ₫.</p>
          <div className="hero__cta">
            <Link to="/products" className="btn">
              Mua ngay
            </Link>
          </div>
        </div>
        <div className="hero__art" aria-hidden="true">
          <svg viewBox="0 0 100 100" width="62%" height="62%">
            <path
              d="M31 17 L44 12 L50 30 L56 12 L69 17 L86 72 L76 75 L68 46 L68 88 L32 88 L32 46 L24 75 L14 72 Z"
              fill="#8c6a4f"
              stroke="rgba(0,0,0,.22)"
              strokeWidth="0.8"
              strokeLinejoin="round"
            />
            <path d="M50 30 L50 88" stroke="rgba(0,0,0,.22)" strokeWidth="0.8" fill="none" />
          </svg>
        </div>
      </section>
      <CategoryShortcuts />
      <RecommendationSection />
    </>
  );
}
