const TONES = {
  ACTIVE: 'success',
  IN_STOCK: 'success',
  DELIVERED: 'success',
  SUCCESS: 'success',
  CONFIRMED: 'info',
  SHIPPING: 'shipping',
  LOW_STOCK: 'warning',
  PENDING: 'warning',
  INACTIVE: 'danger',
  OUT_OF_STOCK: 'danger',
  CANCELLED: 'danger',
  FAILED: 'danger',
};

export default function Badge({ status, children }) {
  const tone = TONES[status] ?? 'neutral';
  return <span className={`badge badge--${tone}`}>{children ?? status}</span>;
}
