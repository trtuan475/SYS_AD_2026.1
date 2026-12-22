import { useCallback, useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router';
import { toast } from 'sonner';
import { api } from '../api/client.js';
import EmptyState from '../components/ui/EmptyState.jsx';
import Icon from '../components/Icon.jsx';
import { formatVND } from '../utils/format.js';
import './commerce.css';

function announceCartChanged() {
  window.dispatchEvent(new Event('cart-updated'));
}

export default function ShoppingCartPage() {
  const [cart, setCart] = useState(null);
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState(null);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  const loadCart = useCallback(async () => {
    try {
      const data = await api('/cart');
      setCart(data);
      setError('');
    } catch (err) {
      setError(err.message || 'Không thể tải giỏ hàng');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    let active = true;
    api('/cart')
      .then((data) => { if (active) { setCart(data); setError(''); } })
      .catch((err) => { if (active) setError(err.message || 'Không thể tải giỏ hàng'); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, []);

  async function reloadCart() {
    setLoading(true);
    setError('');
    await loadCart();
    setLoading(false);
  }

  async function changeQuantity(item, quantity) {
    if (quantity < 1 || quantity > item.availableQuantity) return;
    setBusyId(item.cartItemId);
    try {
      const next = await api(`/cart/items/${item.cartItemId}`, {
        method: 'PATCH',
        body: { quantity },
      });
      setCart(next);
      announceCartChanged();
    } catch (err) {
      toast.error(err.message || 'Không thể cập nhật số lượng');
      await reloadCart();
    } finally {
      setBusyId(null);
    }
  }

  async function removeItem(item) {
    setBusyId(item.cartItemId);
    try {
      setCart(await api(`/cart/items/${item.cartItemId}`, { method: 'DELETE' }));
      announceCartChanged();
      toast.success('Đã xóa sản phẩm khỏi giỏ hàng');
    } catch (err) {
      toast.error(err.message || 'Không thể xóa sản phẩm');
    } finally {
      setBusyId(null);
    }
  }

  async function clearCart() {
    if (!window.confirm('Bạn có chắc muốn xóa toàn bộ giỏ hàng?')) return;
    setBusyId('all');
    try {
      await api('/cart', { method: 'DELETE' });
      setCart({ items: [], subtotal: 0 });
      announceCartChanged();
      toast.success('Đã làm trống giỏ hàng');
    } catch (err) {
      toast.error(err.message || 'Không thể xóa giỏ hàng');
    } finally {
      setBusyId(null);
    }
  }

  const items = cart?.items ?? [];
  const hasUnavailable = items.some((item) => item.availableQuantity < item.quantity || item.availableQuantity < 1);

  return (
    <div className="container commerce-page">
      <div className="commerce-heading">
        <div>
          <div className="eyebrow">YOUR SELECTION</div>
          <h1 className="page-title">Giỏ hàng</h1>
          <p className="muted">{items.length} sản phẩm trong giỏ hàng</p>
        </div>
        <Link to="/products" className="text-link">Tiếp tục mua sắm <Icon name="right" size={15} /></Link>
      </div>

      {loading ? (
        <div className="commerce-loading"><span className="spinner" /> Đang tải giỏ hàng…</div>
      ) : error ? (
        <div className="form-error" role="alert">
          {error} <button className="text-link" type="button" onClick={reloadCart}>Thử lại</button>
        </div>
      ) : items.length === 0 ? (
        <EmptyState
          title="Giỏ hàng đang trống"
          description="Hãy khám phá bộ sưu tập và chọn những món đồ bạn yêu thích."
          action={<Link className="btn" to="/products">Khám phá sản phẩm</Link>}
        />
      ) : (
        <div className="cart-layout">
          <section className="cart-list panel" aria-label="Sản phẩm trong giỏ hàng">
            <div className="cart-list__head">
              <span>Sản phẩm</span><span>Đơn giá</span><span>Số lượng</span><span>Thành tiền</span>
            </div>
            {items.map((item) => {
              const busy = busyId === item.cartItemId || busyId === 'all';
              const unavailable = item.availableQuantity < item.quantity;
              return (
                <article className="cart-item" key={item.cartItemId}>
                  <div className="cart-item__product">
                    <div className="cart-item__visual"><Icon name="hanger" size={26} /></div>
                    <div>
                      <Link className="cart-item__name" to={`/products/${item.productId}`}>{item.productName}</Link>
                      <div className="muted cart-item__variant">Size {item.size} · {item.color}</div>
                      <div className={unavailable ? 'hint hint--error' : 'hint'}>
                        {item.availableQuantity > 0 ? `Còn ${item.availableQuantity} sản phẩm` : 'Tạm hết hàng'}
                      </div>
                    </div>
                  </div>
                  <div className="cart-item__price">{formatVND(item.unitPrice)}</div>
                  <div className="qty-control" aria-label={`Số lượng ${item.productName}`}>
                    <button type="button" aria-label="Giảm số lượng" disabled={busy || item.quantity <= 1}
                      onClick={() => changeQuantity(item, item.quantity - 1)}>−</button>
                    <span>{item.quantity}</span>
                    <button type="button" aria-label="Tăng số lượng" disabled={busy || item.quantity >= item.availableQuantity}
                      onClick={() => changeQuantity(item, item.quantity + 1)}>+</button>
                  </div>
                  <div className="cart-item__total">
                    <strong>{formatVND(item.lineTotal)}</strong>
                    <button className="icon-btn cart-remove" type="button" disabled={busy}
                      aria-label={`Xóa ${item.productName}`} onClick={() => removeItem(item)}>
                      <Icon name="x" size={16} />
                    </button>
                  </div>
                </article>
              );
            })}
            <div className="cart-list__foot">
              <button type="button" className="text-link text-link--danger" disabled={busyId !== null} onClick={clearCart}>
                Xóa toàn bộ giỏ hàng
              </button>
            </div>
          </section>

          <aside className="cart-summary panel">
            <h2 className="serif">Tóm tắt đơn hàng</h2>
            <div className="summary-row"><span>Tạm tính</span><strong>{formatVND(cart.subtotal)}</strong></div>
            <div className="summary-row"><span>Phí vận chuyển</span><span className="muted">Tính khi thanh toán</span></div>
            <div className="summary-total"><span>Tổng cộng</span><strong>{formatVND(cart.subtotal)}</strong></div>
            {hasUnavailable && <p className="notice">Một số sản phẩm không đủ tồn kho. Vui lòng điều chỉnh số lượng trước khi thanh toán.</p>}
            <button type="button" className="btn btn--block" data-testid="cart-checkout" disabled={hasUnavailable || items.length === 0 || busyId !== null}
              onClick={() => navigate('/checkout')}>Tiến hành thanh toán <Icon name="right" size={16} /></button>
            <p className="hint">Phí vận chuyển và ưu đãi sẽ được tính ở bước tiếp theo.</p>
          </aside>
        </div>
      )}
    </div>
  );
}
