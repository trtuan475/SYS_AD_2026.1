import { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router';
import { api } from '../api/client.js';
import Badge from '../components/ui/Badge.jsx';
import { formatVND } from '../utils/format.js';
import './commerce.css';

export default function PaymentResultPage() {
  const [params] = useSearchParams();
  const merchantRef = params.get('mockRef') || params.get('vnp_TxnRef') ||
    params.get('orderId') || params.get('merchantTransactionRef') || '';
  const [status, setStatus] = useState(null);
  const [error, setError] = useState('');
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    if (!merchantRef) return undefined;
    let active = true;
    let timer;
    async function check() {
      try {
        const data = await api(`/payments/${encodeURIComponent(merchantRef)}/status`);
        if (!active) return;
        setStatus(data);
        setError('');
        if (data.paymentStatus === 'SUCCESS') window.dispatchEvent(new Event('cart-updated'));
        if (data.paymentStatus === 'PENDING' && attempt < 20) {
          timer = window.setTimeout(() => setAttempt((n) => n + 1), 2500);
        }
      } catch (err) {
        if (active) setError(err.message || 'Không thể kiểm tra trạng thái thanh toán.');
      }
    }
    check();
    return () => {
      active = false;
      window.clearTimeout(timer);
    };
  }, [merchantRef, attempt]);

  const missingRef = !merchantRef;
  const hasError = Boolean(error) || missingRef;
  const paid = status?.paymentStatus === 'SUCCESS';
  const failed = status?.paymentStatus === 'FAILED';

  return (
    <div className="container commerce-page payment-result-page">
      <section className="panel payment-result">
        <div className={`payment-result__icon${paid ? ' is-success' : failed || hasError ? ' is-failed' : ''}`}>
          {paid ? '✓' : failed || hasError ? '!' : <span className="spinner" />}
        </div>
        <div className="eyebrow">PAYMENT STATUS</div>
        <h1 className="serif" data-testid="payment-result-status">{paid ? 'Thanh toán thành công' : failed ? 'Thanh toán chưa thành công' : hasError ? 'Chưa thể xác nhận giao dịch' : 'Đang xác minh thanh toán'}</h1>
        <p className="muted">
          {paid
            ? 'Cảm ơn bạn đã mua sắm tại AURA WEAR. Đơn hàng đã được hệ thống xác nhận.'
            : failed
              ? 'Giao dịch không thành công. Bạn có thể thanh toán lại nếu đơn vẫn ở trạng thái chờ xử lý và chưa hết hạn.'
              : hasError
                ? (error || 'Không tìm thấy mã giao dịch trong đường dẫn trả về.')
                : 'Chúng tôi đang chờ xác nhận từ cổng thanh toán. Vui lòng không đóng trang.'}
        </p>
        {status && <div className="payment-result__data">
          <div><span>Mã giao dịch</span><strong>{status.merchantTransactionRef}</strong></div>
          <div><span>Thanh toán</span><Badge status={status.paymentStatus}>{status.paymentStatus === 'SUCCESS' ? 'Thành công' : status.paymentStatus === 'FAILED' ? 'Thất bại' : 'Đang xử lý'}</Badge></div>
          <div><span>Trạng thái đơn</span><Badge status={status.orderStatus}>{status.orderStatus}</Badge></div>
          <div><span>Số tiền</span><strong>{formatVND(status.amount)}</strong></div>
        </div>}
        {!paid && !failed && !hasError && attempt >= 20 && <div className="notice">Giao dịch vẫn đang chờ cập nhật. Bạn có thể xem lại trạng thái trong mục Đơn hàng của tôi.</div>}
        <div className="payment-result__actions">
          <Link className="btn" to="/orders" data-testid="payment-view-orders">Xem đơn hàng</Link>
          <Link className="btn btn--secondary" to="/products">Tiếp tục mua sắm</Link>
        </div>
        <p className="hint payment-result__footnote">
          Trạng thái trên trang này được lấy từ máy chủ. Việc quay lại từ VNPay/MoMo không tự xác nhận đơn hàng; hệ thống chỉ xác nhận sau khi nhận IPN hợp lệ.
        </p>
      </section>
    </div>
  );
}
