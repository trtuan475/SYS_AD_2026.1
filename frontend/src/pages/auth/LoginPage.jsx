import { useEffect, useRef, useState } from 'react';
import { Link, useLocation, useNavigate, useSearchParams } from 'react-router';
import { toast } from 'sonner';
import { safeRedirect, useAuth } from '../../auth/AuthContext.jsx';
import TextField from '../../components/ui/TextField.jsx';

/** U2 · V_LoginForm · component-tree.md mục 3. */
const STAFF_PREFIX = '/manage';

function redirectAllowed(path, role) {
  if (!path) return false;
  if (path.startsWith(STAFF_PREFIX)) return role !== 'CUSTOMER';
  return true;
}

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [params] = useSearchParams();
  const [form, setForm] = useState({ identifier: location.state?.email ?? '', password: '' });
  const [errors, setErrors] = useState({});
  const [formError, setFormError] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const idRef = useRef(null);
  const pwRef = useRef(null);
  const expired = params.get('expired') === '1';

  useEffect(() => {
    (form.identifier ? pwRef : idRef).current?.focus();
    // Chỉ chạy lúc mở trang.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const set = (key) => (e) => {
    setForm((f) => ({ ...f, [key]: e.target.value }));
    setErrors((er) => ({ ...er, [key]: undefined }));
  };

  async function onSubmit(e) {
    e.preventDefault();
    if (submitting) return;
    const next = {};
    if (!form.identifier.trim()) next.identifier = 'Nhập tên đăng nhập hoặc email';
    if (!form.password.trim()) next.password = 'Nhập mật khẩu';
    setErrors(next);
    setFormError(null);
    if (next.identifier) return idRef.current?.focus();
    if (next.password) return pwRef.current?.focus();

    setSubmitting(true);
    try {
      const { user, redirectTo } = await login(form.identifier.trim(), form.password);
      const wanted = safeRedirect(params.get('redirect'));
      navigate(redirectAllowed(wanted, user.role) ? wanted : redirectTo || '/', { replace: true });
    } catch (err) {
      setSubmitting(false);
      if (err.code === 'INVALID_CREDENTIALS') {
        setFormError('Tên đăng nhập/email hoặc mật khẩu không đúng');
        setForm((f) => ({ ...f, password: '' }));
        pwRef.current?.focus();
      } else if (err.code === 'ACCOUNT_INACTIVE') {
        setFormError('Tài khoản đã bị khoá, vui lòng liên hệ cửa hàng');
      } else if (err.status === 400) {
        setFormError('Vui lòng kiểm tra lại thông tin đăng nhập');
      } else {
        setFormError('Không kết nối được máy chủ, thử lại sau');
        toast.error('Không kết nối được máy chủ');
      }
    }
  }

  return (
    <>
      <h1 className="page-title" style={{ fontSize: 40, marginBottom: 8 }}>
        Đăng nhập
      </h1>
      <p className="muted" style={{ margin: '0 0 28px' }}>
        Chào mừng bạn quay lại AURA WEAR.
      </p>
      {expired && (
        <div className="notice" role="status" style={{ marginBottom: 18 }}>
          Phiên đăng nhập đã hết hạn, vui lòng đăng nhập lại.
        </div>
      )}
      <form noValidate onSubmit={onSubmit} style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
        <TextField
          ref={idRef}
          label="Tên đăng nhập hoặc email"
          required
          name="identifier"
          autoComplete="username"
          value={form.identifier}
          onChange={set('identifier')}
          error={errors.identifier}
          maxLength={255}
        />
        <TextField
          ref={pwRef}
          label="Mật khẩu"
          required
          type="password"
          name="password"
          autoComplete="current-password"
          value={form.password}
          onChange={set('password')}
          error={errors.password}
        />
        {formError && (
          <div className="form-error" role="alert">
            {formError}
          </div>
        )}
        <button type="submit" className="btn btn--block" disabled={submitting} style={{ marginTop: 4 }}>
          {submitting ? 'Đang đăng nhập…' : 'Đăng nhập'}
        </button>
      </form>
      <p style={{ borderTop: '1px solid var(--color-line)', marginTop: 28, paddingTop: 20, textAlign: 'center' }}>
        Chưa có tài khoản?{' '}
        <Link className="uline" to="/register">
          Đăng ký
        </Link>
      </p>
    </>
  );
}
