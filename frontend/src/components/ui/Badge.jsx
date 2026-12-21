const TONES = {
  ACTIVE: 'success',
  IN_STOCK: 'success',
  DELIVERED: 'success',
  LOW_STOCK: 'warning',
  PENDING: 'warning',
  INACTIVE: 'danger',
  OUT_OF_STOCK: 'danger',
  CANCELLED: 'danger',
};

export default function Badge({ status, children }) {
  const tone = TONES[status] ?? 'neutral';
  return <span className={`badge badge--${tone}`}>{children ?? status}</span>;
}