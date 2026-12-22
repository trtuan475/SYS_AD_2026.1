import { useEffect } from 'react';
import Icon from '../Icon.jsx';
import { useLocale } from '../../locales/CatalogLocale.jsx';

export default function Modal({ title, onClose, wide = false, children }) {
  const { t } = useLocale();
  useEffect(() => {
    const onKey = (e) => e.key === 'Escape' && onClose();
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, [onClose]);

  return (
    <div className="overlay" onMouseDown={onClose}>
      <div
        className={`dialog${wide ? ' dialog--wide' : ''}`}
        role="dialog"
        aria-modal="true"
        aria-label={title}
        onMouseDown={(e) => e.stopPropagation()}
      >
        <div className="modal-head">
          <h2 className="serif" style={{ fontSize: 24 }}>
            {title}
          </h2>
          <button type="button" className="icon-btn" aria-label={t('dialog.close')} onClick={onClose}>
            <Icon name="x" size={18} />
          </button>
        </div>
        <div className="modal-body">{children}</div>
      </div>
    </div>
  );
}