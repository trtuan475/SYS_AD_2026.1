import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router';
import { toast } from 'sonner';
import { api, fieldErrorsFrom } from '../api/client.js';
import LoadingScreen from '../components/LoadingScreen.jsx';
import { StarRating, StarRatingInput } from '../components/StarRating.jsx';
import NotFoundPage from './NotFoundPage.jsx';
import './promotion-review.css';

const COMMENT_MAX = 1000;

function ReviewForm({ productId, onSaved, onStale, onCancel }) {
  const [rating, setRating] = useState(0);
  const [comment, setComment] = useState('');
  const [errors, setErrors] = useState({});
  const [saving, setSaving] = useState(false);

  async function submit(event) {
    event.preventDefault();
    if (!rating) {
      setErrors({ rating: 'Hãy chọn số sao' });
      return;
    }
    setSaving(true);
    try {
      await api('/reviews', { method: 'POST', body: { productId, rating, comment: comment.trim() || null } });
      toast.success('Cảm ơn bạn đã đánh giá');
      onSaved();
    } catch (err) {
      toast.error(err.message);
      if (err.status === 409) onStale();
      else setErrors(fieldErrorsFrom(err));
      setSaving(false);
    }
  }

  return (
    <form className="review-form" onSubmit={submit} noValidate>
      <StarRatingInput
        name={`rating-${productId}`}
        value={rating}
        error={errors.rating}
        onChange={(n) => {
          setRating(n);
          setErrors({});
        }}
      />
      <label className="field">
        <span className="field__label">Nhận xét (không bắt buộc)</span>
        <textarea
          className="input"
          data-testid="review-comment"
          maxLength={COMMENT_MAX}
          value={comment}
          aria-invalid={errors.comment ? 'true' : undefined}
          onChange={(e) => setComment(e.target.value)}
        />
        <span className={`hint${errors.comment ? ' hint--error' : ''}`}>
          {errors.comment ?? `${comment.length}/${COMMENT_MAX}`}
        </span>
      </label>
      <div className="review-form__actions">
        <button type="submit" className="btn" data-testid="review-submit" disabled={saving}>
          {saving ? 'Đang gửi…' : 'Gửi đánh giá'}
        </button>
        <button type="button" className="btn btn--secondary" onClick={onCancel} disabled={saving}>
          Hủy
        </button>
      </div>
    </form>
  );
}

/** U9 · Đánh giá các sản phẩm trong một đơn hàng. */
export default function ProductReviewPage() {
  const { id } = useParams();
  const [state, setState] = useState({ id: null, items: null, error: null });
  const [openId, setOpenId] = useState(null);

  const load = useCallback(
    (signal) =>
      api(`/reviews/eligibility?orderId=${encodeURIComponent(id)}`, { signal })
        .then((data) => setState({ id, items: data.items, error: null }))
        .catch((err) => {
          if (err.name !== 'AbortError') setState({ id, items: null, error: err });
        }),
    [id],
  );

  useEffect(() => {
    const controller = new AbortController();
    load(controller.signal);
    return () => controller.abort();
  }, [load]);

  if (state.id !== id) return <LoadingScreen label="Đang tải đơn hàng…" />;
  if (state.error) {
    if (state.error.status === 404 || state.error.status === 400) return <NotFoundPage />;
    return (
      <div className="page-center">
        <p>{state.error.message}</p>
        <button type="button" className="btn" onClick={() => load()}>
          Thử lại
        </button>
      </div>
    );
  }

  function reload() {
    setOpenId(null);
    load();
  }

  return (
    <div className="container review-page">
      <div className="eyebrow">Đơn hàng #{id}</div>
      <h1 className="page-title">Đánh giá sản phẩm</h1>
      <Link to="/orders" className="uline muted">
        Quay lại đơn hàng
      </Link>

      <ul className="review-items">
        {state.items.map((item) => (
          <li key={item.productId} className="panel review-item" data-testid={`review-product-${item.productId}`}>
            <div className="review-item__head">
              <div className="review-item__img">{item.imageUrl && <img src={item.imageUrl} alt="" />}</div>
              <div className="review-item__info">
                <Link to={`/products/${item.productId}`}>
                  <b>{item.productName}</b>
                </Link>
                {item.variantLabel && <div className="muted">{item.variantLabel}</div>}
              </div>
              {item.canReview && openId !== item.productId && (
                <button type="button" className="btn btn--sm" onClick={() => setOpenId(item.productId)}>
                  Viết đánh giá
                </button>
              )}
            </div>
            {item.reason === 'ORDER_NOT_DELIVERED' && (
              <div className="notice">Bạn có thể đánh giá sau khi đơn hàng được giao.</div>
            )}
            {item.existingReview && (
              <div className="review-done">
                <span className="muted">Đã đánh giá</span> <StarRating value={item.existingReview.rating} />
                {item.existingReview.comment && <p>{item.existingReview.comment}</p>}
              </div>
            )}
            {item.canReview && openId === item.productId && (
              <ReviewForm
                productId={item.productId}
                onSaved={reload}
                onStale={reload}
                onCancel={() => setOpenId(null)}
              />
            )}
          </li>
        ))}
      </ul>
    </div>
  );
}
