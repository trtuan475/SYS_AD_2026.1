import { useCallback, useEffect, useState } from 'react';
import { toast } from 'sonner';
import { api, fieldErrorsFrom } from '../../api/client.js';
import Modal from '../../components/ui/Modal.jsx';
import TextField from '../../components/ui/TextField.jsx';
import { fromVnInput, toVnInput } from '../../utils/datetime.js';

function initialForm(promotion) {
  return {
    name: promotion?.name ?? '',
    code: promotion?.code ?? '',
    discountType: promotion?.discountType ?? 'PERCENTAGE',
    discountValue: String(promotion?.discountValue ?? ''),
    minOrderValue: String(promotion?.minOrderValue ?? 0),
    productIds: promotion?.productIds ?? [],
    startDate: toVnInput(promotion?.startDate),
    endDate: toVnInput(promotion?.endDate),
    isActive: promotion?.isActive ?? true,
  };
}

// Cùng quy tắc với PromotionInput ở backend.
function validate(form) {
  const errors = {};
  const value = Number(form.discountValue);
  const minimum = Number(form.minOrderValue);
  if (!form.name.trim() || form.name.trim().length > 150) errors.name = 'Tên từ 1–150 ký tự';
  if (!/^[A-Z0-9]{4,20}$/.test(form.code.trim())) errors.code = 'Mã gồm chữ in hoa và số, 4–20 ký tự';
  if (!Number.isInteger(value) || value < 1) errors.discountValue = 'Nhập số nguyên lớn hơn 0';
  else if (form.discountType === 'PERCENTAGE' && value > 100) errors.discountValue = 'Tối đa 100%';
  if (!Number.isInteger(minimum) || minimum < 0) errors.minOrderValue = 'Nhập số nguyên từ 0';
  if (!form.startDate) errors.startDate = 'Chọn ngày bắt đầu';
  if (!form.endDate) errors.endDate = 'Chọn ngày kết thúc';
  else if (form.startDate && form.endDate <= form.startDate) errors.endDate = 'Phải sau ngày bắt đầu';
  return errors;
}

function ProductPicker({ selected, onChange, error }) {
  const [products, setProducts] = useState(null);

  useEffect(() => {
    let alive = true;
    api('/products?limit=100&includeInactive=true')
      .then((res) => alive && setProducts(res.data ?? res.items ?? []))
      .catch(() => alive && setProducts([]));
    return () => {
      alive = false;
    };
  }, []);

  function toggle(productId) {
    onChange(selected.includes(productId) ? selected.filter((id) => id !== productId) : [...selected, productId]);
  }

  return (
    <fieldset className="product-picker">
      <legend className="field__label">
        Sản phẩm áp dụng ({selected.length ? `${selected.length} đã chọn` : 'tất cả'})
      </legend>
      <div className="product-picker__list">
        {products === null && <span className="muted">Đang tải…</span>}
        {products?.map((p) => (
          <label key={p.productId}>
            <input type="checkbox" checked={selected.includes(p.productId)} onChange={() => toggle(p.productId)} />
            {p.name}
          </label>
        ))}
      </div>
      {error && <span className="hint hint--error">{error}</span>}
    </fieldset>
  );
}

export default function PromotionFormModal({ promotion, onClose, onSaved }) {
  const [form, setForm] = useState(() => initialForm(promotion));
  const [errors, setErrors] = useState({});
  const [formError, setFormError] = useState('');
  const [saving, setSaving] = useState(false);
  const close = useCallback(() => {
    if (!saving) onClose();
  }, [saving, onClose]);

  function set(field, value) {
    setForm((old) => ({ ...old, [field]: value }));
    setErrors((old) => ({ ...old, [field]: undefined }));
  }

  async function submit(event) {
    event.preventDefault();
    const found = validate(form);
    setErrors(found);
    setFormError('');
    if (Object.keys(found).length) return;
    setSaving(true);
    try {
      await api(promotion ? `/admin/promotions/${promotion.promotionId}` : '/admin/promotions', {
        method: promotion ? 'PUT' : 'POST',
        body: {
          ...form,
          name: form.name.trim(),
          code: form.code.trim(),
          discountValue: Number(form.discountValue),
          minOrderValue: Number(form.minOrderValue),
          startDate: fromVnInput(form.startDate),
          endDate: fromVnInput(form.endDate),
        },
      });
      toast.success(promotion ? 'Đã cập nhật khuyến mãi' : 'Đã tạo khuyến mãi');
      onSaved();
    } catch (err) {
      if (err.code === 'PROMO_CODE_TAKEN') setErrors({ code: err.message });
      else {
        setErrors(fieldErrorsFrom(err));
        setFormError(err.message);
      }
      setSaving(false);
    }
  }

  const field = (name) => ({
    value: form[name],
    error: errors[name],
    onChange: (e) => set(name, e.target.value),
  });

  return (
    <Modal title={promotion ? 'Sửa khuyến mãi' : 'Tạo khuyến mãi'} onClose={close} wide>
      <form className="promo-form" onSubmit={submit} noValidate>
        {formError && (
          <div className="form-error" role="alert">
            {formError}
          </div>
        )}
        <TextField label="Tên chương trình" required maxLength={150} {...field('name')} />
        <TextField
          label="Mã"
          required
          maxLength={20}
          {...field('code')}
          onChange={(e) => set('code', e.target.value.toUpperCase())}
        />
        <div className="promo-form__row">
          <label className="field">
            <span className="field__label">Loại giảm</span>
            <select className="input" value={form.discountType} onChange={(e) => set('discountType', e.target.value)}>
              <option value="PERCENTAGE">Theo phần trăm (%)</option>
              <option value="FIXED_AMOUNT">Số tiền cố định (₫)</option>
            </select>
          </label>
          <TextField label="Mức giảm" required type="number" min={1} {...field('discountValue')} />
        </div>
        <TextField label="Đơn tối thiểu (₫)" type="number" min={0} {...field('minOrderValue')} />
        <div className="promo-form__row">
          <TextField label="Bắt đầu (giờ VN)" required type="datetime-local" {...field('startDate')} />
          <TextField label="Kết thúc (giờ VN)" required type="datetime-local" {...field('endDate')} />
        </div>
        <ProductPicker selected={form.productIds} error={errors.productIds} onChange={(ids) => set('productIds', ids)} />
        <label className="check-row">
          <input type="checkbox" checked={form.isActive} onChange={(e) => set('isActive', e.target.checked)} />
          Đang bật
        </label>
        <div className="promo-form__actions">
          <button type="button" className="btn btn--secondary" onClick={close} disabled={saving}>
            Hủy
          </button>
          <button type="submit" className="btn" disabled={saving}>
            {saving ? 'Đang lưu…' : 'Lưu'}
          </button>
        </div>
      </form>
    </Modal>
  );
}
