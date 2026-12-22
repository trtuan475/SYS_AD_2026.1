import { useEffect, useState } from 'react';
import { Link } from 'react-router';
import { toast } from 'sonner';
import { api, fieldErrorsFrom } from '../api/client.js';
import { useAuth } from '../auth/AuthContext.jsx';
import Icon from '../components/Icon.jsx';
import { formatVND } from '../utils/format.js';
import './commerce.css';

const INITIAL_FORM = {
  recipientName: '',
  contactPhone: '',
  shippingAddress: '',
  deliveryNote: '',
  promotionCode: '',
  paymentMethod: 'VNPAY',
};

function validate(form) {
  const errors = {};
  if (form.recipientName.trim().length < 2 || form.recipientName.trim().length > 120) {
    errors.recipientName = 'Họ tên người nhận cần từ 2 đến 120 ký tự';
  }
  if (!/^(0\d{9}|\+[1-9]\d{7,14})$/.test(form.contactPhone.trim())) {
    errors.contactPhone = 'Nhập số điện thoại hợp lệ (10 số hoặc mã quốc tế)';
  }
  if (form.shippingAddress.trim().length < 5 || form.shippingAddress.trim().length > 500) {
    errors.shippingAddress = 'Địa chỉ cần từ 5 đến 500 ký tự';
  }
  if (form.deliveryNote.length > 500) errors.deliveryNote = 'Ghi chú tối đa 500 ký tự';
  if (form.promotionCode.trim() && !/^[A-Za-z0-9_-]{4,20}$/.test(form.promotionCode.trim())) {
    errors.promotionCode = 'Mã giảm giá gồm 4–20 ký tự chữ, số, _ hoặc -';
  }
  return errors;
}

export default function CheckoutPage() {
  const { currentUser } = useAuth();
  const [cart, setCart] = useState(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [form, setForm] = useState(() => ({
    ...INITIAL_FORM,
    recipientName: currentUser?.fullName || currentUser?.username || '',
    contactPhone: currentUser?.phoneNumber || '',
    shippingAddress: currentUser?.shippingAddress || '',
  }));
  const [errors, setErrors] = useState({});
  const [formError, setFormError] = useState('');

  useEffect(() => {
    let alive = true;
    api('/cart')
      .then((data) => {
        if (alive) setCart(data);
      })
      .catch((err) => {
        if (alive) setFormError(err.message || 'Không thể tải giỏ hàng');
      })
      .finally(() => alive && setLoading(false));
    return () => { alive = false; };
  }, []);



  const items = cart?.items ?? [];
  const subtotal = Number(cart?.subtotal ?? 0);
  const shippingFee = subtotal >= 500000 ? 0 : 30000;
  const estimatedTotal = subtotal + shippingFee;
  const canCheckout = items.length > 0 && items.every((item) => item.quantity <= item.availableQuantity);

  function update(field, value) {
    setForm((old) => ({ ...old, [field]: value }));
    setErrors((old) => ({ ...old, [field]: undefined }));
  }

  async function submit(event) {
    event.preventDefault();
    const nextErrors = validate(form);
    setErrors(nextErrors);
    setFormError('');
    if (Object.keys(nextErrors).length || submitting) return;
    if (!canCheckout) {
      setFormError('Giỏ hàng có sản phẩm không đủ tồn kho. Vui lòng quay lại giỏ hàng.');
      return;
    }

    setSubmitting(true);
    try {
      const idempotencyKey = globalThis.crypto?.randomUUID?.() ??
        `checkout-${Date.now()}-${Math.random().toString(36).slice(2)}`;
      const result = await api('/orders', {
        method: 'POST',
        headers: { 'Idempotency-Key': idempotencyKey },
        body: {
          recipientName: form.recipientName.trim(),
          contactPhone: form.contactPhone.trim(),
          shippingAddress: form.shippingAddress.trim(),
          deliveryNote: form.deliveryNote.trim() || null,
          promotionCode: form.promotionCode.trim().toUpperCase() || null,
          paymentMethod: form.paymentMethod,
        },
      });
      if (!result?.paymentUrl) throw new Error('Máy chủ chưa trả về đường dẫn thanh toán');
      toast.success(`Đã tạo đơn hàng #${result.order?.orderId ?? ''}. Đang chuyển tới cổng thanh toán…`);
      window.location.assign(result.paymentUrl);
    } catch (err) {
      const serverFields = fieldErrorsFrom(err);
      if (Object.keys(serverFields).length) setErrors(serverFields);
      const promoError = String(err.code ?? '').startsWith('PROMO_');
      setFormError(promoError
        ? `${err.message} (Mã giảm giá chưa được áp dụng; hãy kiểm tra lại mã.)`
        : err.message || 'Không thể tạo đơn hàng. Vui lòng thử lại.');
      setSubmitting(false);
    }
  }

  if (loading) {
    return <div className="container commerce-page commerce-loading"><span className="spinner" /> Đang chuẩn bị thanh toán…</div>;
  }

  if (!items.length) {
    return (
      <div className="container commerce-page">
        <div className="eyebrow">CHECKOUT</div>
        <h1 className="page-title">Thanh toán</h1>
        <div className="notice">Giỏ hàng đang trống. Hãy thêm sản phẩm trước khi thanh toán.</div>
        <Link className="btn" to="/products">Tiếp tục mua sắm</Link>
      </div>
    );
  }

  return (
    <div className="container commerce-page">
      <div className="commerce-heading">
        <div><div className="eyebrow">ALMOST YOURS</div><h1 className="page-title">Thanh toán</h1>
          <p className="muted">Kiểm tra thông tin giao hàng và chọn phương thức thanh toán.</p></div>
        <Link className="text-link" to="/cart"><Icon name="right" size={15} /> Quay lại giỏ hàng</Link>
      </div>

      <form className="checkout-layout" onSubmit={submit} noValidate>
        <div className="checkout-main">
          <section className="panel checkout-section">
            <div className="section-heading"><span className="step-number">01</span><div><h2>Thông tin giao hàng</h2><p className="muted">Thông tin để đơn vị vận chuyển liên hệ với bạn.</p></div></div>
            <div className="form-grid">
              <label className="field field--wide">
                <span className="field__label">Tên người nhận <i>*</i></span>
                <input className="input" autoComplete="name" data-testid="checkout-recipientName" maxLength={120} value={form.recipientName}
                  aria-invalid={Boolean(errors.recipientName)} onChange={(e) => update('recipientName', e.target.value)} />
                {errors.recipientName && <small className="hint hint--error">{errors.recipientName}</small>}
              </label>
              <label className="field field--wide">
                <span className="field__label">Số điện thoại <i>*</i></span>
                <input className="input" type="tel" autoComplete="tel" data-testid="checkout-contactPhone" maxLength={20} value={form.contactPhone}
                  aria-invalid={Boolean(errors.contactPhone)} onChange={(e) => update('contactPhone', e.target.value)} />
                {errors.contactPhone && <small className="hint hint--error">{errors.contactPhone}</small>}
              </label>
              <label className="field field--wide">
                <span className="field__label">Địa chỉ giao hàng <i>*</i></span>
                <textarea className="input" rows={3} maxLength={500} autoComplete="street-address" data-testid="checkout-shippingAddress" value={form.shippingAddress}
                  aria-invalid={Boolean(errors.shippingAddress)} onChange={(e) => update('shippingAddress', e.target.value)} />
                {errors.shippingAddress && <small className="hint hint--error">{errors.shippingAddress}</small>}
              </label>
              <label className="field field--wide">
                <span className="field__label">Ghi chú giao hàng <span className="muted">(không bắt buộc)</span></span>
                <textarea className="input" rows={2} maxLength={500} value={form.deliveryNote}
                  onChange={(e) => update('deliveryNote', e.target.value)} placeholder="Ví dụ: Gọi trước khi giao hàng" />
              </label>
            </div>
          </section>

          <section className="panel checkout-section">
            <div className="section-heading"><span className="step-number">02</span><div><h2>Mã ưu đãi</h2><p className="muted">Mã sẽ được máy chủ kiểm tra khi tạo đơn hàng.</p></div></div>
            <label className="field">
              <span className="field__label">Mã giảm giá</span>
              <input className="input" maxLength={20} data-testid="checkout-promotion-code" value={form.promotionCode} placeholder="Nhập mã ưu đãi"
                aria-invalid={Boolean(errors.promotionCode)} onChange={(e) => update('promotionCode', e.target.value.toUpperCase())} />
              {errors.promotionCode && <small className="hint hint--error">{errors.promotionCode}</small>}
            </label>
          </section>

          <section className="panel checkout-section">
            <div className="section-heading"><span className="step-number">03</span><div><h2>Phương thức thanh toán</h2><p className="muted">Bạn sẽ được chuyển đến cổng thanh toán để hoàn tất giao dịch.</p></div></div>
            <div className="payment-options">
              <label className={`payment-option${form.paymentMethod === 'VNPAY' ? ' payment-option--active' : ''}`}>
                <input type="radio" name="paymentMethod" value="VNPAY" aria-label="VNPay" checked={form.paymentMethod === 'VNPAY'}
                  onChange={(e) => update('paymentMethod', e.target.value)} />
                <span className="payment-mark payment-mark--vnpay">V</span>
                <span><strong>VNPay</strong><small>Thẻ ATM, Internet Banking, QR</small></span>
                <span className="payment-check" />
              </label>
              <label className={`payment-option${form.paymentMethod === 'MOMO' ? ' payment-option--active' : ''}`}>
                <input type="radio" name="paymentMethod" value="MOMO" checked={form.paymentMethod === 'MOMO'}
                  onChange={(e) => update('paymentMethod', e.target.value)} />
                <span className="payment-mark payment-mark--momo">M</span>
                <span><strong>Ví MoMo</strong><small>Thanh toán qua ví điện tử MoMo</small></span>
                <span className="payment-check" />
              </label>
            </div>
          </section>
          {formError && <div className="form-error" role="alert">{formError}</div>}
          <div className="policy-note">Bằng việc đặt hàng, bạn xác nhận đã đọc và đồng ý với <a href="/terms" target="_blank" rel="noreferrer">Điều khoản dịch vụ</a>, <a href="/privacy" target="_blank" rel="noreferrer">Chính sách bảo mật</a> và <a href="/returns" target="_blank" rel="noreferrer">Chính sách đổi trả</a>.</div>
        </div>

        <aside className="cart-summary panel checkout-summary">
          <h2 className="serif">Đơn hàng của bạn</h2>
          <div className="checkout-items">
            {items.map((item) => <div className="checkout-item" key={item.cartItemId}>
              <div className="checkout-item__qty">{item.quantity}</div>
              <div className="checkout-item__name"><strong>{item.productName}</strong><small>{item.size} · {item.color}</small></div>
              <strong>{formatVND(item.lineTotal)}</strong>
            </div>)}
          </div>
          <div className="summary-row"><span>Tạm tính</span><strong>{formatVND(subtotal)}</strong></div>
          <div className="summary-row"><span>Vận chuyển</span><strong>{shippingFee ? formatVND(shippingFee) : 'Miễn phí'}</strong></div>
          <div className="summary-total"><span>Tổng thanh toán tạm tính</span><strong>{formatVND(estimatedTotal)}</strong></div>
          <p className="hint">Máy chủ sẽ tính lại giá, ưu đãi và tồn kho trước khi tạo đơn.</p>
          <button type="submit" className="btn btn--block" data-testid="checkout-place-order" disabled={!canCheckout || submitting}>
            {submitting ? 'Đang tạo đơn hàng…' : 'Đặt hàng & thanh toán'} <Icon name="right" size={16} />
          </button>
          <div className="secure-note"><Icon name="check" size={15} /> Giao dịch được xác minh bởi cổng thanh toán</div>
        </aside>
      </form>
    </div>
  );
}
