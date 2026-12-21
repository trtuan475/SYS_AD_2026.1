import { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router';
import { toast } from 'sonner';
import { useAuth } from '../auth/AuthContext.jsx';

/** U3 · V_LogoutConfirmationDialog. Focus mặc định ở "Huỷ", Esc hoặc bấm ra ngoài để đóng, giữ focus trong dialog. */
export default function LogoutConfirmDialog({ onClose }) {
  const { logout } = useAuth();
  const navigate = useNavigate();
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);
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
    setError(null);
    try {
      await logout();
      onClose();
      toast.success('Đã đăng xuất');
      navigate('/login', { replace: true });
    } catch {
      setError('Không đăng xuất được, thử lại');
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
          Đăng xuất?
        </h2>
        <p id="logout-text" className="muted" style={{ margin: '0 0 20px' }}>
          Bạn có chắc muốn đăng xuất khỏi tài khoản? Giỏ hàng vẫn được giữ cho lần đăng nhập sau.
        </p>
        {error && (
          <div className="form-error" role="alert" style={{ marginBottom: 16 }}>
            {error}
          </div>
        )}
        <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 12 }}>
          <button ref={cancelRef} type="button" className="btn btn--secondary" onClick={onClose} disabled={submitting}>
            Huỷ
          </button>
          <button type="button" className="btn" onClick={confirmLogout} disabled={submitting}>
            {submitting ? 'Đang đăng xuất…' : 'Đăng xuất'}
          </button>
        </div>
      </div>
    </div>
  );
}
