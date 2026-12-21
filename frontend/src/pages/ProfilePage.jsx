import { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router';
import { toast } from 'sonner';
import { api, fieldErrorsFrom } from '../api/client.js';
import { useAuth } from '../auth/AuthContext.jsx';
import { Avatar } from '../components/AccountMenu.jsx';
import Icon from '../components/Icon.jsx';
import LoadingScreen from '../components/LoadingScreen.jsx';
import TextField from '../components/ui/TextField.jsx';
import './pages.css';

/** U4 · V_ProfileForm · component-tree.md mục 5. Quy tắc khớp UpdateProfileRequest trong app/schemas/auth.py. */
const PHONE_RE = /^(0[0-9]{9}|\+[1-9][0-9]{7,14})$/;
const AVATAR_TYPES = ['image/jpeg', 'image/png', 'image/webp'];
const AVATAR_MAX = 2 * 1024 * 1024;

const toForm = (u) => ({ fullName: u.fullName ?? '', phoneNumber: u.phoneNumber ?? '', shippingAddress: u.shippingAddress ?? '' });

function validate(form) {
  const e = {};
  const name = form.fullName.trim();
  if (name.length < 2 || name.length > 120) e.fullName = 'Họ tên từ 2 đến 120 ký tự';
  const phone = form.phoneNumber.trim().replace(/\s+/g, '');
  if (phone && !PHONE_RE.test(phone)) e.phoneNumber = 'Số điện thoại không hợp lệ (10 số bắt đầu bằng 0, hoặc dạng +84…)';
  if (form.shippingAddress.trim().length > 500) e.shippingAddress = 'Địa chỉ tối đa 500 ký tự';
  return e;
}

export default function ProfilePage() {
  const { setCurrentUser } = useAuth();
  const [profile, setProfile] = useState(null);
  const [loadError, setLoadError] = useState(false);
  const [form, setForm] = useState(null);
  const [serverErrors, setServerErrors] = useState({});
  const [formError, setFormError] = useState(null);
  const [saving, setSaving] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [avatarError, setAvatarError] = useState(null);
  const fileRef = useRef(null);

  function load() {
    return api('/users/me')
      .then(({ user }) => {
        setLoadError(false);
        setProfile(user);
        setForm(toForm(user));
      })
      .catch((err) => err.status !== 401 && setLoadError(true));
  }
  useEffect(() => {
    load();
  }, []);

  if (loadError)
    return (
      <div className="page-center">
        <p>Không tải được hồ sơ.</p>
        <button type="button" className="btn btn--secondary" onClick={load}>
          Thử lại
        </button>
      </div>
    );
  if (!profile || !form) return <LoadingScreen label="Đang tải hồ sơ…" />;

  const clientErrors = validate(form);
  const errors = Object.fromEntries(['fullName', 'phoneNumber', 'shippingAddress'].map((k) => [k, serverErrors[k] || clientErrors[k]]));
  const isDirty = JSON.stringify(form) !== JSON.stringify(toForm(profile));
  const hasErrors = Object.values(errors).some(Boolean);
  const set = (key) => (e) => {
    setForm((f) => ({ ...f, [key]: e.target.value }));
    setServerErrors((s) => ({ ...s, [key]: undefined }));
  };

  async function onSave(e) {
    e.preventDefault();
    if (!isDirty || hasErrors || saving) return;
    setSaving(true);
    setFormError(null);
    try {
      const body = {
        fullName: form.fullName.trim(),
        phoneNumber: form.phoneNumber.trim().replace(/\s+/g, '') || null,
        shippingAddress: form.shippingAddress.trim() || null,
      };
      const { user } = await api('/users/me', { method: 'PUT', body });
      setProfile(user);
      setForm(toForm(user));
      setCurrentUser(user);
      toast.success('Đã lưu thay đổi');
    } catch (err) {
      if (err.status === 400) setServerErrors(fieldErrorsFrom(err));
      else if (err.status !== 401) setFormError('Không lưu được, thử lại sau');
    } finally {
      setSaving(false);
    }
  }

  async function onPickAvatar(e) {
    const file = e.target.files?.[0];
    e.target.value = '';
    if (!file) return;
    if (!AVATAR_TYPES.includes(file.type) || file.size > AVATAR_MAX) {
      setAvatarError('Chỉ nhận ảnh JPG, PNG, WEBP dưới 2 MB');
      return;
    }
    setAvatarError(null);
    setUploading(true);
    try {
      const fd = new FormData();
      fd.append('avatar', file);
      const { user } = await api('/users/me/avatar', { method: 'POST', body: fd });
      setProfile(user);
      setCurrentUser(user);
      toast.success('Đã đổi ảnh đại diện');
    } catch (err) {
      if (err.status !== 401) setAvatarError(err.status === 400 ? err.message : 'Không tải ảnh lên được, thử lại sau');
    } finally {
      setUploading(false);
    }
  }

  return (
    <div className="container profile">
      <nav className="crumbs" aria-label="Breadcrumb">
        <Link to="/">Trang chủ</Link>
        <span aria-hidden="true">/</span>
        <span aria-current="page">Hồ sơ</span>
      </nav>
      <h1 className="page-title">Hồ sơ của tôi</h1>
      <p className="muted" style={{ margin: '6px 0 32px' }}>
        Thông tin này được điền sẵn khi bạn thanh toán.
      </p>
      <div className="profile__grid">
        <section className="profile__avatar" aria-label="Ảnh đại diện">
          <Avatar user={profile} size={112} />
          <input ref={fileRef} type="file" accept=".jpg,.jpeg,.png,.webp" hidden onChange={onPickAvatar} />
          <button type="button" className="btn btn--secondary btn--sm" onClick={() => fileRef.current?.click()} disabled={uploading}>
            <Icon name="upload" size={15} /> {uploading ? 'Đang tải ảnh…' : 'Đổi ảnh'}
          </button>
          <span className={`hint${avatarError ? ' hint--error' : ''}`} role={avatarError ? 'alert' : undefined}>
            {avatarError ?? '.jpg, .png, .webp, tối đa 2 MB'}
          </span>
        </section>
        <form className="panel profile__form" noValidate onSubmit={onSave}>
          <div className="profile__fields">
            <TextField label="Họ và tên" required name="fullName" autoComplete="name" value={form.fullName} onChange={set('fullName')} error={errors.fullName} maxLength={120} />
            <TextField label="Email" name="email" value={profile.email} readOnly aria-readonly="true" hint="Email là định danh tài khoản, không thể thay đổi." />
            <TextField label="Số điện thoại" type="tel" name="phoneNumber" autoComplete="tel" value={form.phoneNumber} onChange={set('phoneNumber')} error={errors.phoneNumber} placeholder="0912345678" />
            <TextField label="Tên đăng nhập" name="username" value={profile.username} readOnly aria-readonly="true" />
            <div className="profile__wide">
              <TextField
                label="Địa chỉ giao hàng"
                multiline
                name="shippingAddress"
                autoComplete="street-address"
                value={form.shippingAddress}
                onChange={set('shippingAddress')}
                error={errors.shippingAddress}
                hint={`${form.shippingAddress.length}/500`}
                maxLength={500}
              />
            </div>
          </div>
          {formError && (
            <div className="form-error" role="alert" style={{ marginTop: 16 }}>
              {formError}
            </div>
          )}
          <div className="profile__actions">
            {isDirty && (
              <button type="button" className="btn btn--secondary" onClick={() => setForm(toForm(profile))} disabled={saving}>
                Huỷ thay đổi
              </button>
            )}
            <button type="submit" className="btn" disabled={!isDirty || hasErrors || saving}>
              {saving ? 'Đang lưu…' : 'Lưu thay đổi'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
