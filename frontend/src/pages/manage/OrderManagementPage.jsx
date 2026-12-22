import { useCallback, useEffect, useState } from 'react';
import { toast } from 'sonner';
import { api } from '../../api/client.js';
import Badge from '../../components/ui/Badge.jsx';
import EmptyState from '../../components/ui/EmptyState.jsx';
import Modal from '../../components/ui/Modal.jsx';
import Pagination from '../../components/ui/Pagination.jsx';
import { useAuth } from '../../auth/AuthContext.jsx';
import { formatVND } from '../../utils/format.js';
import '../commerce.css';

const FILTERS = [
  ['ALL', 'Tất cả'], ['PENDING', 'Chờ xử lý'], ['CONFIRMED', 'Đã xác nhận'],
  ['SHIPPING', 'Đang giao'], ['DELIVERED', 'Đã giao'], ['CANCELLED', 'Đã hủy'],
];
const LABELS = {
  PENDING: 'Chờ thanh toán', CONFIRMED: 'Đã xác nhận', SHIPPING: 'Đang giao',
  DELIVERED: 'Đã giao', CANCELLED: 'Đã hủy',
};
const NEXT = {
  CONFIRMED: ['SHIPPING'],
  SHIPPING: ['DELIVERED'],
  PENDING: ['CANCELLED'],
  DELIVERED: [],
  CANCELLED: [],
};

function dateTime(value) {
  return value ? new Intl.DateTimeFormat('vi-VN', { dateStyle: 'medium', timeStyle: 'short' }).format(new Date(value)) : '—';
}

export default function OrderManagementPage() {
  const { currentUser } = useAuth();
  const isAdmin = currentUser?.role === 'ADMIN';
  const [filter, setFilter] = useState('ALL');
  const [page, setPage] = useState(1);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [selected, setSelected] = useState(null);
  const [saving, setSaving] = useState(false);
  const [form, setForm] = useState({ status: '', carrier: '', trackingNumber: '' });

  const loadOrders = useCallback(async () => {
    try {
      const params = new URLSearchParams({ page: String(page), limit: '15' });
      if (filter !== 'ALL') params.set('status', filter);
      const data = await api(`/admin/orders?${params}`);
      setResult(data);
      setError('');
    } catch (err) {
      setError(err.message || 'Không thể tải danh sách đơn hàng');
    } finally {
      setLoading(false);
    }
  }, [filter, page]);

  useEffect(() => {
    let active = true;
    const params = new URLSearchParams({ page: String(page), limit: '15' });
    if (filter !== 'ALL') params.set('status', filter);
    api(`/admin/orders?${params}`)
      .then((data) => { if (active) { setResult(data); setError(''); } })
      .catch((err) => { if (active) setError(err.message || 'Không thể tải danh sách đơn hàng'); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [filter, page]);

  async function refreshOrders() {
    setLoading(true);
    setError('');
    await loadOrders();
    setLoading(false);
  }

  function openDetail(order) {
    setSelected(order);
    const choices = NEXT[order.orderStatus] ?? [];
    setForm({
      status: choices[0] ?? '',
      carrier: order.shipment?.carrier ?? '',
      trackingNumber: order.shipment?.trackingNumber ?? '',
    });
  }

  async function saveStatus(event) {
    event.preventDefault();
    if (!selected || !form.status || saving) return;
    if (form.status === 'SHIPPING' && (!form.carrier.trim() || !form.trackingNumber.trim())) {
      toast.error('Cần nhập đơn vị vận chuyển và mã vận đơn khi chuyển sang Đang giao');
      return;
    }
    if (form.status === 'CANCELLED' && !window.confirm(`Xác nhận hủy đơn #${selected.orderId}?`)) return;

    setSaving(true);
    try {
      await api(`/admin/orders/${selected.orderId}/status`, {
        method: 'PATCH',
        body: {
          status: form.status,
          carrier: form.carrier.trim() || null,
          trackingNumber: form.trackingNumber.trim() || null,
        },
      });
      toast.success(`Đã cập nhật đơn #${selected.orderId} thành ${LABELS[form.status]}`);
      setSelected(null);
      await refreshOrders();
    } catch (err) {
      toast.error(err.message || 'Không thể cập nhật trạng thái đơn hàng');
    } finally {
      setSaving(false);
    }
  }

  const orders = result?.items ?? [];

  return (
    <div className="ops-orders">
      <div className="ops-page-heading">
        <div><div className="eyebrow">FULFILLMENT</div><h1 className="page-title">Quản lý đơn hàng</h1>
          <p className="muted">Theo dõi đơn hàng và cập nhật trạng thái xử lý, giao vận.</p></div>
        <div className="ops-orders__count"><strong>{result?.meta?.total ?? '—'}</strong><span>đơn hàng</span></div>
      </div>

      <div className="order-filter-tabs" role="tablist" aria-label="Lọc trạng thái đơn hàng">
        {FILTERS.map(([value, label]) => <button key={value} type="button" role="tab"
          aria-selected={filter === value} className={filter === value ? 'is-active' : ''}
          onClick={() => { setFilter(value); setPage(1); }}>{label}</button>)}
      </div>

      {error && <div className="form-error" role="alert">{error} <button type="button" className="text-link" onClick={refreshOrders}>Thử lại</button></div>}
      <div className="panel table-wrap">
        {loading ? <div className="commerce-loading"><span className="spinner" /> Đang tải đơn hàng…</div>
          : orders.length === 0 ? <EmptyState title="Không có đơn hàng" description="Không tìm thấy đơn hàng ở trạng thái này." />
          : <table className="data-table">
            <thead><tr><th>Mã đơn</th><th>Khách hàng</th><th>Ngày đặt</th><th>Thanh toán</th><th>Tổng tiền</th><th>Trạng thái</th><th /></tr></thead>
            <tbody>{orders.map((order) => <tr key={order.orderId} data-testid={`manage-order-${order.orderId}`}>
              <td><strong>#{order.orderId}</strong></td>
              <td><strong>{order.recipientName || `Khách #${order.userId}`}</strong><small className="table-sub">{order.contactPhone}</small></td>
              <td>{dateTime(order.createdAt)}</td>
              <td><Badge status={order.paymentStatus}>{order.paymentStatus === 'SUCCESS' ? 'Đã thanh toán' : order.paymentStatus === 'FAILED' ? 'Thất bại' : 'Chờ thanh toán'}</Badge></td>
              <td><strong>{formatVND(order.totalAmount)}</strong></td>
              <td data-testid="order-status"><Badge status={order.orderStatus}>{LABELS[order.orderStatus] ?? order.orderStatus}</Badge></td>
              <td className="table-actions"><button type="button" className="btn btn--secondary btn--sm" data-testid="order-update-status" onClick={() => openDetail(order)}>Chi tiết</button></td>
            </tr>)}</tbody>
          </table>}
      </div>
      {result && <Pagination page={result.meta?.page ?? page} limit={result.meta?.limit ?? 15}
        total={result.meta?.total ?? 0} onPageChange={setPage} />}

      {selected && <Modal title={`Đơn hàng #${selected.orderId}`} wide onClose={() => setSelected(null)}>
        <div className="order-detail">
          <div className="order-detail__summary"><Badge status={selected.orderStatus}>{LABELS[selected.orderStatus]}</Badge>
            <span className="muted">Đặt lúc {dateTime(selected.createdAt)}</span><strong>{formatVND(selected.totalAmount)}</strong></div>
          <div className="ops-order-detail-grid">
            <section><h3>Thông tin khách hàng</h3><p><strong>{selected.recipientName}</strong></p>
              <p>{selected.contactPhone}</p><p className="muted">{selected.shippingAddress}</p>
              {selected.deliveryNote && <p className="muted">Ghi chú: {selected.deliveryNote}</p>}</section>
            <section><h3>Vận chuyển</h3><p>Đơn vị: <strong>{selected.shipment?.carrier || 'Chưa có'}</strong></p>
              <p>Mã vận đơn: <strong>{selected.shipment?.trackingNumber || 'Chưa có'}</strong></p>
              <p>Trạng thái: {selected.shipment?.deliveryStatus || 'Chưa xử lý'}</p></section>
          </div>
          <h3>Sản phẩm trong đơn</h3>
          {selected.items?.map((item) => <div className="order-detail-item" key={item.orderItemId ?? item.variantId}>
            <div><strong>{item.productName}</strong><small>{item.size} · {item.color} · SL {item.quantity}</small></div><strong>{formatVND(item.lineTotal)}</strong>
          </div>)}
          <div className="order-detail-totals">
            <div><span>Tạm tính</span><span>{formatVND(selected.subtotal)}</span></div>
            <div><span>Giảm giá</span><span>− {formatVND(selected.discountAmount)}</span></div>
            <div><span>Vận chuyển</span><span>{formatVND(selected.shippingFee)}</span></div>
            <div className="summary-total"><strong>Tổng cộng</strong><strong>{formatVND(selected.totalAmount)}</strong></div>
          </div>

          {NEXT[selected.orderStatus]?.length > 0 && (selected.orderStatus !== 'PENDING' || isAdmin) ? (
            <form className="ops-status-form" onSubmit={saveStatus}>
              <h3>Cập nhật trạng thái</h3>
              <label className="field"><span className="field__label">Trạng thái tiếp theo</span>
                <select className="input" data-testid="order-next-status" value={form.status} onChange={(e) => setForm((f) => ({ ...f, status: e.target.value }))}>
                  <option value="">Chọn trạng thái</option>
                  {NEXT[selected.orderStatus].filter((status) => status !== 'CANCELLED' || isAdmin)
                    .map((status) => <option value={status} key={status}>{LABELS[status]}</option>)}
                </select>
              </label>
              {form.status === 'SHIPPING' && <>
                <label className="field"><span className="field__label">Đơn vị vận chuyển *</span>
                  <input className="input" maxLength={100} data-testid="shipment-carrier" value={form.carrier} onChange={(e) => setForm((f) => ({ ...f, carrier: e.target.value }))} placeholder="Ví dụ: GHN, GHTK" /></label>
                <label className="field"><span className="field__label">Mã vận đơn *</span>
                  <input className="input" maxLength={150} data-testid="shipment-tracking-number" value={form.trackingNumber} onChange={(e) => setForm((f) => ({ ...f, trackingNumber: e.target.value }))} /></label>
              </>}
              <div className="form-actions"><button type="submit" className="btn btn--sm" data-testid="order-save-status" disabled={saving || !form.status}>{saving ? 'Đang lưu…' : 'Lưu trạng thái'}</button></div>
            </form>
          ) : <p className="hint">Không có trạng thái tiếp theo hợp lệ cho đơn hàng này.</p>}
        </div>
      </Modal>}
    </div>
  );
}
