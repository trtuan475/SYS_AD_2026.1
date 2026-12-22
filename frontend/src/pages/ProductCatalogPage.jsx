import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router';
import { api } from '../api/client.js';
import ProductCard, { ProductCardSkeleton } from '../components/ProductCard.jsx';
import EmptyState from '../components/ui/EmptyState.jsx';
import Pagination from '../components/ui/Pagination.jsx';
import { useLocale } from '../locales/CatalogLocale.jsx';
import './pages.css';
import './catalog.css';

const SIZES = ['S', 'M', 'L', 'XL', '30', '32'];
const COLORS = ['Trắng', 'Đen', 'Xám', 'Be', 'Xanh đậm', 'Xanh nhạt', 'Xanh navy', 'Nâu'];

export default function ProductCatalogPage() {
  const { t } = useLocale();
  const [params, setParams] = useSearchParams();
  const [categories, setCategories] = useState([]);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(false);
  const [mobileFilterOpen, setMobileFilterOpen] = useState(false);

  const q = params.get('q') ?? '';
  const categoryId = params.get('categoryId') ?? '';
  const size = params.get('size') ?? '';
  const color = params.get('color') ?? '';
  const minPrice = params.get('minPrice') ?? '';
  const maxPrice = params.get('maxPrice') ?? '';
  const page = Math.max(1, Number(params.get('page') ?? 1) || 1);

  const [priceDraft, setPriceDraft] = useState({ min: minPrice, max: maxPrice });
  const [priceError, setPriceError] = useState(false);

  useEffect(() => {
    api('/categories')
      .then((res) => setCategories(res.data ?? []))
      .catch(() => setCategories([]));
  }, []);

  const queryKey = params.toString();

  useEffect(() => {
    const controller = new AbortController();
    const qs = new URLSearchParams();
    if (q) qs.set('q', q);
    if (categoryId) qs.set('categoryId', categoryId);
    if (size) qs.set('size', size);
    if (color) qs.set('color', color);
    if (minPrice) qs.set('minPrice', minPrice);
    if (maxPrice) qs.set('maxPrice', maxPrice);
    qs.set('page', String(page));
    qs.set('limit', '12');

    api(`/products?${qs}`, { signal: controller.signal })
      .then((res) => {
        setError(false);
        setResult({ key: queryKey, ...res });
      })
      .catch((err) => {
        if (err.name === 'AbortError') return;
        setError(true);
        setResult({ key: queryKey, data: [], total: 0, page, limit: 12 });
      });

    return () => controller.abort();
  }, [queryKey, q, categoryId, size, color, minPrice, maxPrice, page]);

  const loading = result?.key !== queryKey;

  function updateParam(patch) {
    const next = new URLSearchParams(params);
    for (const [k, v] of Object.entries(patch)) {
      if (v === '' || v === null || v === undefined) next.delete(k);
      else next.set(k, String(v));
    }
    if (!('page' in patch)) next.delete('page');
    setParams(next);
  }

  function applyPrice(e) {
    e.preventDefault();
    const min = priceDraft.min.trim();
    const max = priceDraft.max.trim();
    if (min && max && Number(min) > Number(max)) {
      setPriceError(true);
      return;
    }
    setPriceError(false);
    updateParam({ minPrice: min, maxPrice: max });
  }

  function clearAll() {
    setPriceDraft({ min: '', max: '' });
    setPriceError(false);
    setParams(new URLSearchParams());
  }

  const hasFilters = Boolean(q || categoryId || size || color || minPrice || maxPrice);

  return (
    <div className="container">
      <div className="catalog-head">
        <div>
          <div className="eyebrow">{t('catalog.shop')}</div>
          <h1 className="page-title">{q ? t('catalog.results', { query: q }) : t('catalog.allProducts')}</h1>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <span className="muted" aria-live="polite">
            {!loading && !error && (result?.total === 1
              ? t('catalog.oneProduct')
              : t('catalog.count', { count: result?.total ?? 0 }))}
          </span>
          <button
            type="button"
            className="btn btn--secondary btn--sm catalog-mobile-filter"
            aria-expanded={mobileFilterOpen}
            aria-controls="catalog-filters"
            onClick={() => setMobileFilterOpen((o) => !o)}
          >
            {t(mobileFilterOpen ? 'catalog.hideFilters' : 'catalog.filters')}
          </button>
        </div>
      </div>

      <div className="catalog-layout">
        <aside
          id="catalog-filters"
          aria-label={t('catalog.filters')}
          className={`catalog-sidebar${mobileFilterOpen ? ' catalog-sidebar--open' : ''}`}
        >
          <div className="panel filter-box">
            <div>
              <div className="filter-group__title">{t('catalog.categories')}</div>
              <div className="pill-group">
                <button
                  type="button"
                  aria-pressed={!categoryId}
                  className={`pill${!categoryId ? ' pill--active' : ''}`}
                  onClick={() => updateParam({ categoryId: '' })}
                >
                  {t('catalog.all')}
                </button>
                {categories.map((c) => (
                  <button
                    key={c.categoryId}
                    type="button"
                    aria-pressed={String(c.categoryId) === categoryId}
                    className={`pill${String(c.categoryId) === categoryId ? ' pill--active' : ''}`}
                    onClick={() => updateParam({ categoryId: c.categoryId })}
                  >
                    {c.name}
                  </button>
                ))}
              </div>
            </div>

            <div>
              <div className="filter-group__title">{t('catalog.size')}</div>
              <div className="pill-group">
                {SIZES.map((s) => (
                  <button
                    key={s}
                    type="button"
                    aria-pressed={size === s}
                    className={`pill${size === s ? ' pill--active' : ''}`}
                    onClick={() => updateParam({ size: size === s ? '' : s })}
                  >
                    {s}
                  </button>
                ))}
              </div>
            </div>

            <div>
              <div className="filter-group__title">{t('catalog.color')}</div>
              <div className="pill-group">
                {COLORS.map((c) => (
                  <button
                    key={c}
                    type="button"
                    aria-pressed={color === c}
                    className={`pill${color === c ? ' pill--active' : ''}`}
                    onClick={() => updateParam({ color: color === c ? '' : c })}
                  >
                    {t(`color.${c}`)}
                  </button>
                ))}
              </div>
            </div>

            <form onSubmit={applyPrice}>
              <div className="filter-group__title">{t('catalog.price')}</div>
              <div className="price-row">
                <input
                  type="number"
                  min={0}
                  className="input"
                  style={{ height: 36, padding: '0 10px' }}
                  placeholder={t('catalog.from')}
                  aria-label={t('catalog.minPrice')}
                  value={priceDraft.min}
                  onChange={(e) => setPriceDraft((p) => ({ ...p, min: e.target.value }))}
                />
                <input
                  type="number"
                  min={0}
                  className="input"
                  style={{ height: 36, padding: '0 10px' }}
                  placeholder={t('catalog.to')}
                  aria-label={t('catalog.maxPrice')}
                  value={priceDraft.max}
                  onChange={(e) => setPriceDraft((p) => ({ ...p, max: e.target.value }))}
                />
              </div>
              {priceError && (
                <div className="hint hint--error" role="alert" style={{ marginTop: 6 }}>
                  {t('catalog.invalidPrice')}
                </div>
              )}
              <button type="submit" className="btn btn--secondary btn--sm btn--block" style={{ marginTop: 10 }}>
                {t('catalog.applyPrice')}
              </button>
            </form>

            {hasFilters && (
              <button type="button" className="btn btn--secondary btn--sm btn--block" onClick={clearAll}>
                {t('catalog.clearAll')}
              </button>
            )}
          </div>
        </aside>

        <div>
          {error && (
            <div className="form-error" role="alert" style={{ marginBottom: 16 }}>
              {t('catalog.loadError')}
            </div>
          )}
          {loading ? (
            <div className="product-grid">
              {Array.from({ length: 8 }, (_, i) => (
                <ProductCardSkeleton key={i} />
              ))}
            </div>
          ) : result?.data?.length ? (
            <>
              <h2 className="sr-only">{t('catalog.productList')}</h2>
              <div className="product-grid">
                {result.data.map((p) => (
                  <ProductCard key={p.productId} product={p} />
                ))}
              </div>
              <Pagination
                page={result.page}
                limit={result.limit}
                total={result.total}
                onPageChange={(nextPage) => updateParam({ page: nextPage })}
              />
            </>
          ) : (
            <EmptyState
              title={t('catalog.empty')}
              description={t('catalog.emptyHint')}
              action={
                hasFilters && (
                  <button type="button" className="btn btn--secondary" onClick={clearAll}>
                    {t('catalog.clear')}
                  </button>
                )
              }
            />
          )}
        </div>
      </div>
    </div>
  );
}
