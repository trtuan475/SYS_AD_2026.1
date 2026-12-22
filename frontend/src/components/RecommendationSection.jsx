import { useEffect, useId, useState } from 'react';
import { Link } from 'react-router';
import { api } from '../api/client.js';
import { useLocale } from '../locales/CatalogLocale.jsx';
import ProductCard, { ProductCardSkeleton } from './ProductCard.jsx';
import '../pages/pages.css';

const RECOMMEND_TIMEOUT_MS = 2000;

export default function RecommendationSection({ productId } = {}) {
  if (productId !== undefined && (!Number.isSafeInteger(productId) || productId < 1)) {
    return null;
  }
  return <Recommendations key={productId ?? 'home'} productId={productId} />;
}

function Recommendations({ productId }) {
  const { t } = useLocale();
  const headingId = useId();
  const [recommendations, setRecommendations] = useState(null);
  const limit = productId === undefined ? 8 : 4;

  useEffect(() => {
    const controller = new AbortController();
    const { signal } = controller;
    const timer = setTimeout(() => {
      controller.abort();
      setRecommendations({ items: [] });
    }, RECOMMEND_TIMEOUT_MS);

    async function loadRecommendations() {
      // Give React's StrictMode cleanup a chance to cancel before recording a view.
      await Promise.resolve();
      if (signal.aborted) return;

      const query = new URLSearchParams({ limit: String(limit) });
      if (productId !== undefined) {
        query.set('excludeProductId', String(productId));
        try {
          // Let the browser store the guest cookie before requesting recommendations.
          await api('/activities', { method: 'POST', body: { productId, activityType: 'VIEW' }, signal });
        } catch {
          // Recommendations are still available when recording the view fails.
        }
      }
      if (signal.aborted) return;

      const response = await api(`/recommendations?${query}`, { signal });
      if (!signal.aborted) setRecommendations(response);
    }

    loadRecommendations()
      .catch(() => {
        if (!signal.aborted) setRecommendations({ items: [] });
      })
      .finally(() => clearTimeout(timer));

    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [limit, productId]);

  const items = recommendations?.items;
  if (items?.length === 0) return null;

  let title = t('recommend.forYou');
  if (productId !== undefined) title = t('recommend.related');
  else if (recommendations?.source === 'BEST_SELLERS') title = t('recommend.bestSellers');
  return (
    <section className="container home-section" aria-labelledby={headingId}>
      <div className="home-section__head">
        <div>
          <h2 id={headingId} className="home-section__title">{title}</h2>
          {recommendations?.source === 'PERSONALIZED' && productId === undefined && (
            <p className="muted">{t('recommend.history')}</p>
          )}
        </div>
        <Link to="/products" className="uline">{t('recommend.viewAll')}</Link>
      </div>
      <div className="product-grid" aria-busy={items === undefined}>
        {items === undefined
          ? Array.from({ length: 4 }, (_, index) => <ProductCardSkeleton key={index} />)
          : items.slice(0, limit).map((product) => <ProductCard key={product.productId} product={product} />)}
      </div>
    </section>
  );
}
