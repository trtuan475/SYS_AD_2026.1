import { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router';
import { toast } from 'sonner';
import { useAuth } from '../auth/AuthContext.jsx';
import { useLocale } from '../locales/CatalogLocale.jsx';

/** U3 · V_LogoutConfirmationDialog. Focus mặc định ở "Huỷ", Esc hoặc bấm ra ngoài để đóng, giữ focus trong dialog. */
export default function LogoutConfirmDialog({ onClose }) {
  const { t } = useLocale();
  const { logout } = useAuth();
  const navigate = useNavigate();
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(false);
  const dialogRef = useRef(null);
  const cancelRef = useRef(null);

  useEffect(() => {
    const opener = document.activeElement;
    cancelRef.current?.focus();
    return () => opener?.focus?.();
  }, []);

  function onKeyDown(e) {
    if (e.key === 'Escape' && !submitting) onClose();
    if (e.key === 'Tab') {
      const focusables = dialogRef.current.querySelectorAll('button:not([disabled])');
      const first = focusables[0];
      const last = focusables[focusables.length - 1];
      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    }
  }

  async function confirmLogout() {
    setSubmitting(true);
    setError(false);
    try {
      await logout();
      onClose();
      toast.success(t('account.logoutDone'));
      navigate('/login', { replace: true });
    } catch {
      setError(true);
      setSubmitting(false);
    }
  }

  return (
    <div className="overlay" onMouseDown={() => !submitting && onClose()}>
      <div
        ref={dialogRef}
        className="dialog"
        role="dialog"
        aria-modal="true"
        aria-labelledby="logout-title"
        aria-describedby="logout-text"
        onMouseDown={(e) => e.stopPropagation()}
        onKeyDown={onKeyDown}
      >
        <h2 id="logout-title" style={{ fontSize: 24, marginBottom: 8 }}>
          {t('account.logoutTitle')}
        </h2>
        <p id="logout-text" className="muted" style={{ margin: '0 0 20px' }}>
          {t('account.logoutText')}
        </p>
        {error && (
          <div className="form-error" role="alert" style={{ marginBottom: 16 }}>
            {t('account.logoutError')}
          </div>
        )}
        <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 12 }}>
          <button ref={cancelRef} type="button" className="btn btn--secondary" onClick={onClose} disabled={submitting}>
            {t('account.cancel')}
          </button>
          <button type="button" className="btn" onClick={confirmLogout} disabled={submitting}>
            {t(submitting ? 'account.signingOut' : 'account.logout')}
          </button>
        </div>
      </div>
    </div>
  );
}
