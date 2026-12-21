import { useEffect, useState } from 'react';
import { Link } from 'react-router';
import { api } from '../api/client.js';
import RecommendationSection from '../components/RecommendationSection.jsx';
import './pages.css';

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
