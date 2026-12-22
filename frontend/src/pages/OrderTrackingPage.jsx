import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router';
import { toast } from 'sonner';
import { api } from '../api/client.js';
import Badge from '../components/ui/Badge.jsx';
import EmptyState from '../components/ui/EmptyState.jsx';
import Modal from '../components/ui/Modal.jsx';
import Pagination from '../components/ui/Pagination.jsx';
import { formatVND } from '../utils/format.js';
import './commerce.css';

const STATUS_LABEL = {
  PENDING: 'Chờ thanh toán', CONFIRMED: 'Đã xác nhận', SHIPPING: 'Đang giao',
  DELIVERED: 'Đã giao', CANCELLED: 'Đã hủy',
};
const PAYMENT_LABEL = { PENDING: 'Chưa thanh toán', SUCCESS: 'Đã thanh toán', FAILED: 'Thanh toán thất bại' };

function dateTime(value) {
  if (!value) return '—';
  return new Intl.DateTimeFormat('vi-VN', { dateStyle: 'medium', timeStyle: 'short' }).format(new Date(value));
}

function OrderProgress({ status }) {
  const steps = ['PENDING', 'CONFIRMED', 'SHIPPING', 'DELIVERED'];
  const current = steps.indexOf(status);
  if (status === 'CANCELLED') return <div className="order-cancelled">Đơn hàng đã bị hủy</div>;
  return <div className="order-progress">
    {steps.map((step, index) => <div className={`order-progress__step${index <= current ? ' is-done' : ''}`} key={step}>
      <span className="order-progress__dot">{index < current ? '✓' : index + 1}</span>
      <span>{STATUS_LABEL[step]}</span>
    </div>)}
  </div>;
}

export default function OrderTrackingPage() {
  const [result, setResult] = useState(null);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [selected, setSelected] = useState(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [editing, setEditing] = useState(false);
  const [saving, setSaving] = useState(false);
  const [retrying, setRetrying] = useState(false);
  const [editForm, setEditForm] = useState({});

  const loadOrders = useCallback(async () => {
    try {
      const data = await api(`/orders?page=${page}&limit=10`);
      setResult(data);
      setError('');
    } catch (err) {
      setError(err.message || 'Không thể tải đơn hàng');
    } finally {
      setLoading(false);
    }
  }, [page]);

  useEffect(() => {
    let active = true;
    api(`/orders?page=${page}&limit=10`)
      .then((data) => { if (active) { setResult(data); setError(''); } })
      .catch((err) => { if (active) setError(err.message || 'Không thể tải đơn hàng'); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [page]);

  async function refreshOrders() {
    setLoading(true);
    setError('');
    await loadOrders();
    setLoading(false);
  }

  async function openOrder(orderId) {
    setSelected(null);
    setDetailLoading(true);
    try {
      const data = await api(`/orders/${orderId}/tracking`);
      const detail = data.order;
      setSelected({ ...detail, shipment: data.shipment });
      setEditForm({
        recipientName: detail.recipientName ?? '',
        contactPhone: detail.contactPhone ?? '',
        shippingAddress: detail.shippingAddress ?? '',
        deliveryNote: detail.deliveryNote ?? '',
      });
      setEditing(false);
    } catch (err) {
      toast.error(err.message || 'Không thể tải chi tiết đơn hàng');
    } finally {
      setDetailLoading(false);
    }
  }

  async function cancelOrder() {
    if (!selected || !window.confirm(`Hủy đơn hàng #${selected.orderId}?`)) return;
    setSaving(true);
    try {
      await api(`/orders/${selected.orderId}/cancel`, { method: 'POST' });
      toast.success('Đơn hàng đã được hủy');
      setSelected(null);
      await refreshOrders();
    } catch (err) {
      toast.error(err.message || 'Không thể hủy đơn hàng');
    } finally {
      setSaving(false);
    }
  }

  async function retryPayment() {
    if (!selected || retrying) return;
    setRetrying(true);
    try {
      const gateway = selected.payments?.[0]?.paymentGateway ?? 'VNPAY';
      const result = await api(`/orders/${selected.orderId}/payment-retry`, {
        method: 'POST',
        body: { paymentMethod: gateway },
      });
      window.location.assign(result.paymentUrl);
    } catch (err) {
      toast.error(err.message || 'Không thể khởi tạo thanh toán lại');
      setRetrying(false);
    }
  }

  async function saveShippingInfo(event) {
    event.preventDefault();
    if (!selected) return;
    if (editForm.recipientName.trim().length < 2 || editForm.contactPhone.trim().length < 8 ||
        editForm.shippingAddress.trim().length < 5) {
      toast.error('Vui lòng kiểm tra tên, số điện thoại và địa chỉ giao hàng');
      return;
    }
    setSaving(true);
    try {
      const updated = await api(`/orders/${selected.orderId}`, {
        method: 'PATCH',
        body: { ...editForm, deliveryNote: editForm.deliveryNote.trim() || null },
      });
      setSelected((old) => ({ ...old, ...updated }));
      setEditing(false);
      toast.success('Đã cập nhật thông tin giao hàng');
      await refreshOrders();
    } catch (err) {
      toast.error(err.message || 'Không thể cập nhật đơn hàng');
    } finally {
      setSaving(false);
    }
  }

  const orders = result?.items ?? [];

  return (
    <div className="container commerce-page">
      <div className="commerce-heading">
        <div><div className="eyebrow">YOUR ORDERS</div><h1 className="page-title">Đơn hàng của tôi</h1>
          <p className="muted">Theo dõi trạng thái thanh toán và hành trình giao hàng.</p></div>
        <Link className="text-link" to="/products">Tiếp tục mua sắm</Link>
      </div>

      {loading ? <div className="commerce-loading"><span className="spinner" /> Đang tải đơn hàng…</div>
        : error ? <div className="form-error" role="alert">{error} <button type="button" className="text-link" onClick={refreshOrders}>Thử lại</button></div>
        : orders.length === 0 ? <EmptyState title="Bạn chưa có đơn hàng nào" description="Đơn hàng của bạn sẽ xuất hiện tại đây sau khi đặt hàng."
          action={<Link className="btn" to="/products">Khám phá sản phẩm</Link>} />
        : <div className="orders-list">
          {orders.map((order) => <article className="panel order-card" key={order.orderId} data-testid={`customer-order-${order.orderId}`}>
            <div className="order-card__top">
              <div><span className="muted">Mã đơn hàng</span><strong>#{order.orderId}</strong></div>
              <span data-testid="order-status">
                <Badge status={order.orderStatus}>{STATUS_LABEL[order.orderStatus] ?? order.orderStatus}</Badge>
              </span>
            </div>
            <div className="order-card__meta">
              <span>Đặt ngày {dateTime(order.createdAt)}</span>
              <span>{order.items?.length ?? 0} sản phẩm</span>
              <span>Thanh toán: {PAYMENT_LABEL[order.paymentStatus] ?? order.paymentStatus}</span>
            </div>
            <div className="order-card__bottom">
              <strong className="order-card__amount">{formatVND(order.totalAmount)}</strong>
              <button type="button" className="btn btn--secondary btn--sm" onClick={() => openOrder(order.orderId)}>Xem chi tiết</button>
            </div>
          </article>)}
          <Pagination page={result.meta?.page ?? page} limit={result.meta?.limit ?? 10}
            total={result.meta?.total ?? 0} onPageChange={setPage} />
        </div>}

      {detailLoading && <div className="commerce-modal-loading"><span className="spinner" /> Đang tải chi tiết…</div>}
      {selected && <Modal title={`Đơn hàng #${selected.orderId}`} wide onClose={() => setSelected(null)}>
        <div className="order-detail">
          <div className="order-detail__summary">
            <Badge status={selected.orderStatus}>{STATUS_LABEL[selected.orderStatus] ?? selected.orderStatus}</Badge>
            <span className="muted">Ngày đặt: {dateTime(selected.createdAt)}</span>
            <strong>{formatVND(selected.totalAmount)}</strong>
          </div>
          <OrderProgress status={selected.orderStatus} />
          <h3>Sản phẩm</h3>
          {selected.items?.map((item) => <div className="order-detail-item" key={item.orderItemId ?? item.variantId}>
            <div><strong>{item.productName}</strong><small>{item.size} · {item.color} · SL {item.quantity}</small></div>
            <strong>{formatVND(item.lineTotal)}</strong>
          </div>)}
          <div className="order-detail-totals">
            <div><span>Tạm tính</span><span>{formatVND(selected.subtotal)}</span></div>
            <div><span>Giảm giá</span><span>− {formatVND(selected.discountAmount)}</span></div>
            <div><span>Vận chuyển</span><span>{formatVND(selected.shippingFee)}</span></div>
            <div className="summary-total"><strong>Tổng cộng</strong><strong>{formatVND(selected.totalAmount)}</strong></div>
          </div>
          <h3>Thông tin giao hàng</h3>
          {!editing ? <>
            <p><strong>{selected.recipientName}</strong> · {selected.contactPhone}</p>
            <p className="muted">{selected.shippingAddress}</p>
            {selected.deliveryNote && <p className="muted">Ghi chú: {selected.deliveryNote}</p>}
            {selected.shipment && <div className="shipment-box">
              <div><span>Đơn vị vận chuyển</span><strong>{selected.shipment.carrier || 'Chưa cập nhật'}</strong></div>
              <div><span>Mã vận đơn</span><strong>{selected.shipment.trackingNumber || 'Chưa có'}</strong></div>
              <div><span>Trạng thái giao hàng</span><strong>{selected.shipment.deliveryStatus || 'Đang chuẩn bị'}</strong></div>
            </div>}
          </> : <form className="form-grid" onSubmit={saveShippingInfo}>
            <label className="field field--wide"><span className="field__label">Tên người nhận</span><input className="input" value={editForm.recipientName} onChange={(e) => setEditForm((f) => ({ ...f, recipientName: e.target.value }))} /></label>
            <label className="field field--wide"><span className="field__label">Số điện thoại</span><input className="input" value={editForm.contactPhone} onChange={(e) => setEditForm((f) => ({ ...f, contactPhone: e.target.value }))} /></label>
            <label className="field field--wide"><span className="field__label">Địa chỉ</span><textarea className="input" rows={2} value={editForm.shippingAddress} onChange={(e) => setEditForm((f) => ({ ...f, shippingAddress: e.target.value }))} /></label>
            <label className="field field--wide"><span className="field__label">Ghi chú</span><textarea className="input" rows={2} value={editForm.deliveryNote} onChange={(e) => setEditForm((f) => ({ ...f, deliveryNote: e.target.value }))} /></label>
            <div className="field--wide form-actions"><button className="btn btn--sm" disabled={saving}>Lưu thay đổi</button><button type="button" className="btn btn--secondary btn--sm" onClick={() => setEditing(false)}>Hủy</button></div>
          </form>}
          {selected.orderStatus === 'PENDING' && <div className="order-detail__actions">
            {!editing && <button type="button" className="btn btn--secondary btn--sm" onClick={() => setEditing(true)}>Sửa thông tin giao hàng</button>}
            <button type="button" className="btn btn--secondary btn--sm text-danger" disabled={saving} onClick={cancelOrder}>Hủy đơn hàng</button>
            {selected.paymentStatus === 'FAILED' && <button type="button" className="btn btn--sm" disabled={retrying} onClick={retryPayment}>{retrying ? 'Đang chuyển…' : 'Thanh toán lại'}</button>}
          </div>}
          {selected.orderStatus === 'DELIVERED' && <div className="order-detail__actions">
            <Link className="btn btn--secondary btn--sm" to={`/orders/${selected.orderId}/review`} data-testid="order-review">Viết đánh giá</Link>
          </div>}
        </div>
      </Modal>}
    </div>
  );
}
