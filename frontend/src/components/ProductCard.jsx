import { useState } from 'react';
import { Link } from 'react-router';
import { useLocale } from '../locales/CatalogLocale.jsx';
import { formatVND } from '../utils/format.js';
import Icon from './Icon.jsx';

const TINTS = ['#e6ebf1', '#efe7e0', '#e4eae5', '#f1ebe0', '#eeeae5', '#f2e4df'];

/** Thẻ sản phẩm dùng chung (HomePage, Catalog, Recommendation). Nhận ProductSummary từ GET /products. */
export default function ProductCard({ product }) {
  const { t } = useLocale();
  const [broken, setBroken] = useState(false);
  const img = product.images?.[0];
  const tint = TINTS[product.productId % TINTS.length];
  const href = `/products/${product.productId}`;
  return (
    <article className="product-card">
      <Link to={href} className="product-card__media" style={{ background: tint }} tabIndex={-1} aria-hidden="true">
        {img && !broken ? (
          <img src={img} alt="" loading="lazy" onError={() => setBroken(true)} />
        ) : (
          <span className="product-card__fallback serif">{product.categoryName}</span>
        )}
        {!product.inStock && <span className="product-card__badge">{t('product.outOfStock')}</span>}
      </Link>
      <h3 className="product-card__name">
        <Link to={href}>{product.name}</Link>
      </h3>
      <div className="product-card__price">{formatVND(product.basePrice)}</div>
      <div className="product-card__actions">
        <Link to={`${href}?tryOn=1`} className="muted">
          <Icon name="hanger" size={15} /> <span className="uline">{t('product.tryOn')}</span>
        </Link>
        <Link to={href} className="muted">
          <span className="uline">{t('product.view')}</span>
        </Link>
      </div>
    </article>
  );
}

export function ProductCardSkeleton() {
  return (
    <div className="product-card" aria-hidden="true">
      <div className="product-card__media skeleton" />
      <div className="skeleton" style={{ height: 14, width: '70%', marginTop: 12 }} />
      <div className="skeleton" style={{ height: 14, width: '35%', marginTop: 8 }} />
    </div>
  );
}
