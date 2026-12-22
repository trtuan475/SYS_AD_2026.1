import { useEffect, useState } from 'react';
import { Link, useLocation, useNavigate, useParams, useSearchParams } from 'react-router';
import { toast } from 'sonner';
import { api } from '../api/client.js';
import { useAuth } from '../auth/AuthContext.jsx';
import Icon from '../components/Icon.jsx';
import LoadingScreen from '../components/LoadingScreen.jsx';
import ProductReviewList from '../components/ProductReviewList.jsx';
import RecommendationSection from '../components/RecommendationSection.jsx';
import Badge from '../components/ui/Badge.jsx';
import Modal from '../components/ui/Modal.jsx';
import { useLocale } from '../locales/CatalogLocale.jsx';
import { formatVND } from '../utils/format.js';
import './pages.css';
import './catalog.css';

const COLOR_TEST_IDS = { trắng: 'white', đen: 'black', xám: 'gray', be: 'beige' };

export default function ProductPage() {
  const { language, t } = useLocale();
  const { id } = useParams();
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const location = useLocation();
  const { currentUser } = useAuth();

  const [state, setState] = useState({ id: null, product: null, error: null });
  const [activeImg, setActiveImg] = useState(0);
  const [selectedColor, setSelectedColor] = useState('');
  const [selectedSize, setSelectedSize] = useState('');
  const [quantity, setQuantity] = useState(1);
  const [adding, setAdding] = useState(false);
  const [showSizeChart, setShowSizeChart] = useState(false);
  const [showTryOn, setShowTryOn] = useState(searchParams.get('tryOn') === '1');

  useEffect(() => {
    const controller = new AbortController();
    api(`/products/${id}`, { signal: controller.signal })
      .then((product) => {
        setState({ id, product, error: null });
        setActiveImg(0);
        const first = product.variants?.find((v) => v.availableQuantity > 0) ?? product.variants?.[0];
        setSelectedColor(first?.color ?? '');
        setSelectedSize(first?.size ?? '');
        setQuantity(1);
      })
      .catch((err) => {
        if (err.name === 'AbortError') return;
        setState({ id, product: null, error: err.status === 404 ? 'NOT_FOUND' : 'LOAD_FAILED' });
      });
    return () => controller.abort();
  }, [id]);

  if (state.id !== id) return <LoadingScreen label={t('product.loading')} />;
  if (!state.product) {
    const notFound = state.error === 'NOT_FOUND';
    return (
      <div className="page-center">
        {notFound && <div className="eyebrow">{t('product.notFoundCode')}</div>}
        <h1 className="page-title">{t(notFound ? 'product.notFound' : 'product.loadError')}</h1>
        <Link to="/products" className="btn">
          {t('product.backToShop')}
        </Link>
      </div>
    );
  }

  const { product } = state;
  const variants = product.variants ?? [];
  const colors = [...new Set(variants.map((v) => v.color))];
  const sizesForColor = variants.filter((v) => v.color === selectedColor);
  const selectedVariant = sizesForColor.find((v) => v.size === selectedSize) ?? sizesForColor[0] ?? null;
  const maxQty = selectedVariant?.availableQuantity ?? 0;

  function onSelectColor(color) {
    setSelectedColor(color);
    const matching = variants.filter((v) => v.color === color);
    const nextVar = matching.find((v) => v.size === selectedSize && v.availableQuantity > 0)
      ?? matching.find((v) => v.availableQuantity > 0)
      ?? matching[0];
    setSelectedSize(nextVar?.size ?? '');
    setQuantity(1);
  }

  async function onAddToCart() {
    if (!currentUser) {
      navigate(`/login?redirect=${encodeURIComponent(location.pathname + location.search)}`);
      return;
    }
    if (currentUser.role !== 'CUSTOMER') {
      toast.error(t('product.customerOnly'));
      return;
    }
    if (!selectedVariant || maxQty < 1 || adding) return;

    setAdding(true);
    try {
      await api('/cart/items', {
        method: 'POST',
        body: { variantId: selectedVariant.variantId, quantity },
      });
      toast.success(t('product.added'));
    } catch (err) {
      const message = err.code === 'OUT_OF_STOCK' ? t('product.stockError') : t('product.addFailed');
      toast.error((language === 'vi' && err.message) || message);
    } finally {
      setAdding(false);
    }
  }

  const images = product.images?.length ? product.images : [];

  return (
    <div className="container">
      <nav className="crumbs" aria-label={t('product.breadcrumb')}>
        <Link to="/">{t('product.home')}</Link>
        <span aria-hidden="true">/</span>
        <Link to={`/products?categoryId=${product.categoryId}`}>{product.categoryName}</Link>
        <span aria-hidden="true">/</span>
        <span aria-current="page">{product.name}</span>
      </nav>

      <div className="pdp-grid">
        <div>
          <div className="pdp-main-img">
            {images[activeImg] ? (
              <img src={images[activeImg]} alt={product.name} />
            ) : (
              <span className="serif muted" style={{ fontSize: 22 }}>
                {product.categoryName}
              </span>
            )}
          </div>
          {images.length > 1 && (
            <div className="pdp-thumbs">
              {images.map((src, idx) => (
                <button
                  key={src}
                  type="button"
                  aria-label={t('product.viewImage', { index: idx + 1 })}
                  aria-current={idx === activeImg ? 'true' : undefined}
                  className={`pdp-thumb${idx === activeImg ? ' pdp-thumb--active' : ''}`}
                  onClick={() => setActiveImg(idx)}
                >
                  <img src={src} alt="" />
                </button>
              ))}
            </div>
          )}
        </div>

        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 8 }}>
            <span className="eyebrow">{product.categoryName}</span>
            <Badge status={maxQty > 0 ? 'IN_STOCK' : 'OUT_OF_STOCK'}>
              {maxQty > 0 ? t('product.stock', { count: maxQty }) : t('product.outOfStock')}
            </Badge>
          </div>
          <h1 className="page-title" style={{ fontSize: 38 }}>
            {product.name}
          </h1>
          <div className="pdp-price">{formatVND(selectedVariant?.price ?? product.basePrice)}</div>

          {product.description && (
            <p className="muted" style={{ margin: '0 0 24px', lineHeight: 1.7 }}>
              {product.description}
            </p>
          )}

          <div className="pdp-section">
            <div className="filter-group__title">{t('product.color', { color: selectedColor && t(`color.${selectedColor}`, undefined, selectedColor) })}</div>
            <div className="pill-group">
              {colors.map((c) => {
                const slug = COLOR_TEST_IDS[c.toLowerCase()];
                return (
                  <button
                    key={c}
                    type="button"
                    aria-pressed={selectedColor === c}
                    data-testid={slug ? `product-color-${slug}` : undefined}
                    className={`pill${selectedColor === c ? ' pill--active' : ''}`}
                    onClick={() => onSelectColor(c)}
                  >
                    {t(`color.${c}`, undefined, c)}
                  </button>
                );
              })}
            </div>
          </div>

          <div className="pdp-section">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
              <div className="filter-group__title" style={{ margin: 0 }}>
                {t('product.size', { size: selectedSize })}
              </div>
              <button
                type="button"
                className="uline muted"
                style={{ border: 0, background: 'none', padding: 0, fontSize: 13 }}
                onClick={() => setShowSizeChart(true)}
              >
                {t('product.sizeChart')}
              </button>
            </div>
            <div className="pill-group">
              {sizesForColor.map((v) => (
                <button
                  key={v.variantId}
                  type="button"
                  aria-pressed={selectedSize === v.size}
                  data-testid={`product-size-${v.size.toLowerCase()}`}
                  disabled={v.availableQuantity === 0}
                  className={`pill${selectedSize === v.size ? ' pill--active' : ''}`}
                  onClick={() => {
                    setSelectedSize(v.size);
                    setQuantity(1);
                  }}
                >
                  {v.size}
                </button>
              ))}
            </div>
          </div>

          <div className="pdp-section">
            <div className="filter-group__title">{t('product.quantity')}</div>
            <div className="pdp-qty">
              <button
                type="button"
                aria-label={t('product.decrease')}
                disabled={quantity <= 1 || maxQty === 0}
                onClick={() => setQuantity((q) => Math.max(1, q - 1))}
              >
                −
              </button>
              <span aria-live="polite">{maxQty === 0 ? 0 : quantity}</span>
              <button
                type="button"
                aria-label={t('product.increase')}
                disabled={quantity >= maxQty || maxQty === 0}
                onClick={() => setQuantity((q) => Math.min(maxQty, q + 1))}
              >
                +
              </button>
            </div>
          </div>

          <div className="pdp-actions">
            <button
              type="button"
              className="btn"
              data-testid="product-add-to-cart"
              disabled={maxQty === 0 || adding}
              onClick={onAddToCart}
            >
              <Icon name="bag" size={17} /> {t(adding ? 'product.adding' : 'product.add')}
            </button>
            <button
              type="button"
              className="btn btn--secondary"
              aria-expanded={showTryOn}
              onClick={() => setShowTryOn((v) => !v)}
            >
              <Icon name="hanger" size={17} /> {t(showTryOn ? 'product.hideTryOn' : 'product.virtualTryOn')}
            </button>
          </div>

          {showTryOn && (
            <div className="panel" style={{ padding: 18, marginTop: 20 }}>
              <div className="eyebrow" style={{ marginBottom: 6 }}>
                {t('product.tryOnTitle')}
              </div>
              <p className="muted" style={{ margin: 0, fontSize: 13 }}>
                {t('product.tryOnPlaceholder', { panel: 'VisualTryOnPanel', owner: 'Phan Hoàng Quân' })}
              </p>
            </div>
          )}
        </div>
      </div>

      <ProductReviewList productId={product.productId} />
      <RecommendationSection productId={product.productId} />

      {showSizeChart && (
        <Modal title={t('product.sizeChartTitle')} onClose={() => setShowSizeChart(false)}>
          <table className="data-table">
            <thead>
              <tr>
                <th>{t('product.sizeColumn')}</th>
                <th>{t('product.height')}</th>
                <th>{t('product.weight')}</th>
              </tr>
            </thead>
            <tbody>
              <tr><td>S</td><td>155 – 163</td><td>45 – 54</td></tr>
              <tr><td>M</td><td>163 – 170</td><td>55 – 64</td></tr>
              <tr><td>L</td><td>170 – 177</td><td>65 – 74</td></tr>
              <tr><td>XL</td><td>177 – 184</td><td>75 – 85</td></tr>
            </tbody>
          </table>
        </Modal>
      )}
    </div>
  );
}
