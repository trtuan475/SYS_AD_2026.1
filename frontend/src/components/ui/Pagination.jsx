import { useLocale } from '../../locales/CatalogLocale.jsx';

export default function Pagination({ page, limit, total, onPageChange }) {
  const { t } = useLocale();
  const totalPages = Math.max(1, Math.ceil((total ?? 0) / (limit || 20)));
  if (totalPages <= 1) return null;

  return (
    <nav className="pagination" aria-label={t('pagination.label')}>
      <button
        type="button"
        className="btn btn--secondary btn--sm"
        disabled={page <= 1}
        onClick={() => onPageChange(page - 1)}
      >
        {t('pagination.previous')}
      </button>
      <span className="muted" style={{ fontSize: 13 }}>
        {t('pagination.summary', { page, pages: totalPages, total })}
      </span>
      <button
        type="button"
        className="btn btn--secondary btn--sm"
        disabled={page >= totalPages}
        onClick={() => onPageChange(page + 1)}
      >
        {t('pagination.next')}
      </button>
    </nav>
  );
}