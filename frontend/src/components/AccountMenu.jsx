import { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router';
import { ROLE_HOME, useAuth } from '../auth/AuthContext.jsx';
import { useLocale } from '../locales/CatalogLocale.jsx';
import Icon from './Icon.jsx';
import LogoutConfirmDialog from './LogoutConfirmDialog.jsx';

export function Avatar({ user, size = 32 }) {
  const name = user.fullName || user.username;
  const initials = name
    .split(/\s+/)
    .slice(-2)
    .map((w) => w[0])
    .join('')
    .toUpperCase();
  return user.avatar ? (
    <img src={user.avatar} alt="" width={size} height={size} className="avatar" style={{ width: size, height: size }} />
  ) : (
    <span className="avatar avatar--initials" style={{ width: size, height: size, fontSize: size * 0.4 }} aria-hidden="true">
      {initials}
    </span>
  );
}

/** Menu tài khoản ở Header và OpsTopbar (component-tree.md, "Khung dùng chung"). */
export default function AccountMenu({ compact = false }) {
  const { t } = useLocale();
  const { currentUser } = useAuth();
  const [open, setOpen] = useState(false);
  const [confirming, setConfirming] = useState(false);
  const rootRef = useRef(null);

  useEffect(() => {
    if (!open) return undefined;
    const onDoc = (e) => !rootRef.current?.contains(e.target) && setOpen(false);
    const onKey = (e) => e.key === 'Escape' && setOpen(false);
    document.addEventListener('mousedown', onDoc);
    document.addEventListener('keydown', onKey);
    return () => {
      document.removeEventListener('mousedown', onDoc);
      document.removeEventListener('keydown', onKey);
    };
  }, [open]);

  if (!currentUser) {
    return (
      <div className="account-guest">
        <Link to="/login">{t('account.login')}</Link>
        {!compact && (
          <Link to="/register" className="muted">
            {t('account.register')}
          </Link>
        )}
      </div>
    );
  }

  const isCustomer = currentUser.role === 'CUSTOMER';
  const close = () => setOpen(false);
  return (
    <div className="account-menu" ref={rootRef}>
      <button
        type="button"
        className="account-menu__trigger"
        aria-haspopup="menu"
        aria-expanded={open}
        aria-label={t('account.menu', { name: currentUser.fullName || currentUser.username })}
        onClick={() => setOpen((o) => !o)}
      >
        <Avatar user={currentUser} size={30} />
        {!compact && <span className="account-menu__name">{currentUser.fullName || currentUser.username}</span>}
        <Icon name="down" size={14} />
      </button>
      {open && (
        <div className="menu" role="menu">
          <div className="menu__head">
            <div style={{ fontWeight: 500 }}>{currentUser.fullName || currentUser.username}</div>
            <div className="muted" style={{ fontSize: 12 }}>
              {currentUser.email}
            </div>
          </div>
          <Link role="menuitem" to="/profile" onClick={close}>
            <Icon name="user" size={16} /> {t('account.profile')}
          </Link>
          {isCustomer && (
            <Link role="menuitem" to="/orders" onClick={close}>
              <Icon name="package" size={16} /> {t('account.orders')}
            </Link>
          )}
          {!isCustomer && (
            <Link role="menuitem" to={ROLE_HOME[currentUser.role]} onClick={close}>
              <Icon name="grid" size={16} /> {t('account.manage')}
            </Link>
          )}
          <button
            role="menuitem"
            type="button"
            onClick={() => {
              close();
              setConfirming(true);
            }}
          >
            <Icon name="logout" size={16} /> {t('account.logout')}
          </button>
        </div>
      )}
      {confirming && <LogoutConfirmDialog onClose={() => setConfirming(false)} />}
    </div>
  );
}
