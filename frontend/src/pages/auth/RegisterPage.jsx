import { useRef, useState } from 'react';
import { Link, useNavigate } from 'react-router';
import { toast } from 'sonner';
import { api, fieldErrorsFrom } from '../../api/client.js';
import Icon from '../../components/Icon.jsx';
import TextField from '../../components/ui/TextField.jsx';

/** U1 · V_RegistrationForm · component-tree.md mục 2. Quy tắc khớp app/schemas/auth.py. */
const USERNAME_RE = /^[A-Za-z0-9_]{3,50}$/;
const EMAIL_RE = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
const FIELDS = ['username', 'email', 'password', 'confirmPassword'];

export function passwordRules(pw) {
  return [
    ['Ít nhất 8 ký tự', pw.length >= 8 && new TextEncoder().encode(pw).length <= 72],
    ['Có chữ hoa', /[A-Z]/.test(pw)],
    ['Có chữ thường', /[a-z]/.test(pw)],
    ['Có chữ số', /[0-9]/.test(pw)],
  ];
}

function validate(form) {
  const e = {};
  if (!USERNAME_RE.test(form.username)) e.username = 'Tên đăng nhập 3–50 ký tự, chỉ gồm chữ, số và dấu _';
  if (!EMAIL_RE.test(form.email.trim()) || form.email.trim().length > 255) e.email = 'Email không hợp lệ';
  if (!passwordRules(form.password).every(([, ok]) => ok)) e.password = 'Mật khẩu chưa đủ các điều kiện bên dưới';
  if (!form.confirmPassword || form.confirmPassword !== form.password) e.confirmPassword = 'Mật khẩu nhập lại không khớp';
  return e;
}

export default function RegisterPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState({ username: '', email: '', password: '', confirmPassword: '' });
  const [touched, setTouched] = useState({});
  const [serverErrors, setServerErrors] = useState({});
  const [formError, setFormError] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const usernameRef = useRef(null);
  const emailRef = useRef(null);
  const passwordRef = useRef(null);
  const confirmRef = useRef(null);
  const focusField = (k) => ({ username: usernameRef, email: emailRef, password: passwordRef, confirmPassword: confirmRef })[k].current?.focus();

  const clientErrors = validate(form);
  const errorOf = (k) => serverErrors[k] || (touched[k] ? clientErrors[k] : undefined);
  const set = (key) => (e) => {
    setForm((f) => ({ ...f, [key]: e.target.value }));
    setServerErrors((s) => ({ ...s, [key]: undefined }));
  };
  const blur = (key) => () => setTouched((t) => ({ ...t, [key]: true }));

  async function onSubmit(e) {
    e.preventDefault();
    if (submitting) return;
    setTouched({ username: true, email: true, password: true, confirmPassword: true });
    setFormError(null);
    const first = FIELDS.find((k) => clientErrors[k]);
    if (first) return focusField(first);

    setSubmitting(true);
    const email = form.email.trim().toLowerCase();
    try {
      await api('/auth/register', { method: 'POST', body: { username: form.username, email, password: form.password } });
      toast.success('Đăng ký thành công, vui lòng đăng nhập');
      navigate('/login', { replace: true, state: { email } });
    } catch (err) {
      setSubmitting(false);
      if (err.code === 'USERNAME_TAKEN') {
        setServerErrors({ username: 'Tên đăng nhập đã được dùng' });
        focusField('username');
      } else if (err.code === 'EMAIL_TAKEN') {
        setServerErrors({ email: 'Email đã được đăng ký' });
        focusField('email');
      } else if (err.status === 400) {
        setServerErrors(fieldErrorsFrom(err));
        setFormError('Dữ liệu chưa hợp lệ, kiểm tra lại các ô được đánh dấu');
      } else {
        // Lỗi máy chủ: xoá mật khẩu để người dùng nhập lại có chủ ý; lỗi 400/409 thì giữ.
        setForm((f) => ({ ...f, password: '', confirmPassword: '' }));
        setTouched((t) => ({ ...t, password: false, confirmPassword: false }));
        setFormError('Không kết nối được máy chủ, thử lại sau');
      }
    }
  }

  return (
    <>
      <h1 className="page-title" style={{ fontSize: 40, marginBottom: 8 }}>
        Tạo tài khoản
      </h1>
      <p className="muted" style={{ margin: '0 0 28px' }}>
        Lưu giỏ hàng, theo dõi đơn và nhận gợi ý hợp gu.
      </p>
      <form noValidate onSubmit={onSubmit} style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
        <TextField
          ref={usernameRef}
          label="Tên đăng nhập"
          required
          name="username"
          autoComplete="username"
          value={form.username}
          onChange={set('username')}
          onBlur={blur('username')}
          error={errorOf('username')}
          hint="Chữ không dấu, số và dấu _"
          maxLength={50}
        />
        <TextField
          ref={emailRef}
          label="Email"
          required
          type="email"
          name="email"
          autoComplete="email"
          value={form.email}
          onChange={set('email')}
          onBlur={blur('email')}
          error={errorOf('email')}
          maxLength={255}
        />
        <TextField
          ref={passwordRef}
          label="Mật khẩu"
          required
          type="password"
          name="password"
          autoComplete="new-password"
          value={form.password}
          onChange={set('password')}
          onBlur={blur('password')}
          error={errorOf('password')}
        />
        <ul className="pw-rules" aria-label="Điều kiện mật khẩu">
          {passwordRules(form.password).map(([rule, ok]) => (
            <li key={rule} className={ok ? 'hint--ok' : 'muted'}>
              <Icon name={ok ? 'check' : 'dot'} size={14} /> {rule}
              <span className="sr-only">{ok ? ' (đạt)' : ' (chưa đạt)'}</span>
            </li>
          ))}
        </ul>
        <TextField
          ref={confirmRef}
          label="Nhập lại mật khẩu"
          required
          type="password"
          name="confirmPassword"
          autoComplete="new-password"
          value={form.confirmPassword}
          onChange={set('confirmPassword')}
          onBlur={blur('confirmPassword')}
          error={errorOf('confirmPassword')}
        />
        {formError && (
          <div className="form-error" role="alert">
            {formError}
          </div>
        )}
        <button type="submit" className="btn btn--block" disabled={submitting} style={{ marginTop: 4 }}>
          {submitting ? 'Đang đăng ký…' : 'Đăng ký'}
        </button>
      </form>
      <p style={{ borderTop: '1px solid var(--color-line)', marginTop: 24, paddingTop: 18, textAlign: 'center' }}>
        Đã có tài khoản?{' '}
        <Link className="uline" to="/login">
          Đăng nhập
        </Link>
      </p>
    </>
  );
}
