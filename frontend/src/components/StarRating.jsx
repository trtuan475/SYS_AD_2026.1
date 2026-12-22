import { useLocale } from '../locales/CatalogLocale.jsx';
import '../pages/promotion-review.css';

const STARS = [1, 2, 3, 4, 5];

export function StarRating({ value, size = 16 }) {
  const { t } = useLocale();
  return (
    <span className="stars" role="img" aria-label={t('review.rating', { rating: value })} style={{ fontSize: size }}>
      {STARS.map((n) => (
        <span key={n} aria-hidden="true" className={n <= Math.round(value) ? 'star star--on' : 'star'}>
          ★
        </span>
      ))}
    </span>
  );
}

export function StarRatingInput({ name, value, onChange, error }) {
  return (
    <fieldset className="star-input">
      <legend className="field__label">Số sao *</legend>
      <div className="star-input__row">
        {STARS.map((n) => (
          <label key={n} data-testid={`review-rating-${n}`} className={n <= value ? 'star star--on' : 'star'}>
            <input
              type="radio"
              className="sr-only"
              name={name}
              value={n}
              checked={value === n}
              onChange={() => onChange(n)}
              aria-label={`${n} sao`}
            />
            <span aria-hidden="true">★</span>
          </label>
        ))}
      </div>
      {error && <span className="hint hint--error">{error}</span>}
    </fieldset>
  );
}
