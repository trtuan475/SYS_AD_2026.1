import { useEffect, useState } from 'react';
import { api } from '../api/client.js';
import { formatDateTime } from '../utils/datetime.js';
import { StarRating } from './StarRating.jsx';
import Pagination from './ui/Pagination.jsx';
import '../pages/catalog.css';
import '../pages/promotion-review.css';

/** Danh sách đánh giá công khai của một sản phẩm, nhúng ở ProductPage. */
export default function ProductReviewList({ productId }) {
  const [view, setView] = useState({ productId, page: 1 });
  const [result, setResult] = useState({ key: null, data: null });
  const page = view.productId === productId ? view.page : 1;
  const key = `${productId}:${page}`;

  useEffect(() => {
    const controller = new AbortController();
    api(`/products/${productId}/reviews?page=${page}&limit=10`, { signal: controller.signal })
      .then((data) => setResult({ key: `${productId}:${page}`, data }))
      .catch((err) => {
        if (err.name !== 'AbortError') setResult({ key: `${productId}:${page}`, data: null });
      });
    return () => controller.abort();
  }, [productId, page]);

  if (result.key !== key) return null;
  if (!result.data) return <p className="muted review-section">Không tải được đánh giá.</p>;
  const { items, summary, meta } = result.data;

  return (
    <section className="review-section" aria-labelledby="review-heading">
      <h2 id="review-heading" className="serif review-section__title">
        Đánh giá sản phẩm
      </h2>
      {summary.totalReviews === 0 ? (
        <p className="muted">Sản phẩm chưa có đánh giá.</p>
      ) : (
        <>
          <div className="panel review-summary">
            <div className="review-summary__score">
              <div className="serif">{summary.averageRating.toFixed(1)}</div>
              <StarRating value={summary.averageRating} />
              <div className="muted">{summary.totalReviews} đánh giá</div>
            </div>
            <div className="review-summary__bars">
              {[5, 4, 3, 2, 1].map((star) => (
                <div key={star} className="review-bar">
                  <span>{star} ★</span>
                  <progress
                    max={summary.totalReviews}
                    value={summary.ratingCounts[star] ?? 0}
                    aria-label={`${star} sao`}
                  />
                  <span className="muted">{summary.ratingCounts[star] ?? 0}</span>
                </div>
              ))}
            </div>
          </div>
          <ul className="review-list">
            {items.map((review) => (
              <li key={review.reviewId}>
                <div className="review-list__head">
                  <b>{review.authorName}</b>
                  <StarRating value={review.rating} size={14} />
                  <span className="muted">{formatDateTime(review.createdAt)}</span>
                </div>
                {review.comment && <p>{review.comment}</p>}
              </li>
            ))}
          </ul>
          <Pagination
            page={meta.page}
            limit={meta.limit}
            total={meta.total}
            onPageChange={(next) => setView({ productId, page: next })}
          />
        </>
      )}
    </section>
  );
}
