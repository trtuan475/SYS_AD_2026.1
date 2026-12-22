import { useCallback, useEffect, useState } from 'react';
import { toast } from 'sonner';
import { api } from '../../api/client.js';
import Badge from '../../components/ui/Badge.jsx';
import EmptyState from '../../components/ui/EmptyState.jsx';
import Pagination from '../../components/ui/Pagination.jsx';
import { formatDateTime } from '../../utils/datetime.js';
import { formatVND } from '../../utils/format.js';
import PromotionFormModal from './PromotionFormModal.jsx';
import '../catalog.css';
import '../promotion-review.css';

// [nhãn, tông màu của Badge]
const STATES = {
  RUNNING: ['Đang chạy', 'ACTIVE'],
  SCHEDULED: ['Sắp diễn ra', 'PENDING'],
  EXPIRED: ['Hết hạn', 'EXPIRED'],
  INACTIVE: ['Đã tắt', 'INACTIVE'],
};

/** A4 · Quản lý khuyến mãi (Admin). */
export default function PromotionManagementPage() {
  const [filters, setFilters] = useState({ q: '', state: '', page: 1 });
  const [search, setSearch] = useState('');
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [editing, setEditing] = useState(undefined); // undefined: đóng, null: tạo mới

  const load = useCallback(
    (signal) => {
      const params = new URLSearchParams({ page: String(filters.page), limit: '15' });
      if (filters.q) params.set('q', filters.q);
      if (filters.state) params.set('state', filters.state);
      return api(`/admin/promotions?${params}`, { signal })
        .then((data) => {
          setResult(data);
          setError('');
        })
        .catch((err) => {
          if (err.name !== 'AbortError') setError(err.message);
        });
    },
    [filters],
  );

  useEffect(() => {
    const controller = new AbortController();
    load(controller.signal);
    return () => controller.abort();
  }, [load]);

  async function toggle(promotion) {
    try {
      await api(`/admin/promotions/${promotion.promotionId}/status`, {
        method: 'PATCH',
        body: { isActive: !promotion.isActive },
      });
      toast.success(promotion.isActive ? 'Đã tắt khuyến mãi' : 'Đã bật khuyến mãi');
      load();
    } catch (err) {
      toast.error(err.message);
    }
  }

  async function edit(promotionId) {
    try {
      const data = await api(`/admin/promotions/${promotionId}`);
      setEditing(data.promotion);
    } catch (err) {
      toast.error(err.message);
    }
  }

  const items = result?.items ?? [];

  return (
    <>
      <div className="ops-toolbar">
        <form
          className="ops-filters"
          role="search"
          onSubmit={(e) => {
            e.preventDefault();
            setFilters((f) => ({ ...f, q: search.trim(), page: 1 }));
          }}
        >
          <input
            className="input"
            type="search"
            aria-label="Tìm theo tên hoặc mã"
            placeholder="Tìm theo tên hoặc mã, nhấn Enter"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <select
            className="input"
            aria-label="Lọc theo trạng thái"
            value={filters.state}
            onChange={(e) => setFilters((f) => ({ ...f, state: e.target.value, page: 1 }))}
          >
            <option value="">Tất cả trạng thái</option>
            {Object.entries(STATES).map(([value, [label]]) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </form>
        <button type="button" className="btn" onClick={() => setEditing(null)}>
          Tạo khuyến mãi
        </button>
      </div>

      {error && (
        <div className="form-error" role="alert">
          {error}{' '}
          <button type="button" className="btn btn--secondary btn--sm" onClick={() => load()}>
            Thử lại
          </button>
        </div>
      )}
      {!result && !error && <p className="muted">Đang tải…</p>}
      {result && items.length === 0 && (
        <EmptyState title="Chưa có khuyến mãi" description="Tạo mã mới hoặc đổi bộ lọc." />
      )}
      {items.length > 0 && (
        <div className="panel table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Chương trình</th>
                <th>Giảm</th>
                <th>Đơn tối thiểu</th>
                <th>Thời gian</th>
                <th>Đã dùng</th>
                <th>Trạng thái</th>
                <th>Bật</th>
                <th>
                  <span className="sr-only">Thao tác</span>
                </th>
              </tr>
            </thead>
            <tbody>
              {items.map((p) => {
                const [label, tone] = STATES[p.state] ?? [p.state, p.state];
                return (
                  <tr key={p.promotionId}>
                    <td>
                      <b>{p.code}</b>
                      <div className="muted">{p.name}</div>
                    </td>
                    <td>{p.discountType === 'PERCENTAGE' ? `${p.discountValue}%` : formatVND(p.discountValue)}</td>
                    <td>{formatVND(p.minOrderValue)}</td>
                    <td>
                      {formatDateTime(p.startDate)}
                      <div className="muted">đến {formatDateTime(p.endDate)}</div>
                    </td>
                    <td>{p.usedCount}</td>
                    <td>
                      <Badge status={tone}>{label}</Badge>
                    </td>
                    <td>
                      <input
                        type="checkbox"
                        role="switch"
                        className="switch"
                        aria-label={`Bật mã ${p.code}`}
                        checked={p.isActive}
                        onChange={() => toggle(p)}
                      />
                    </td>
                    <td>
                      <button type="button" className="btn btn--secondary btn--sm" onClick={() => edit(p.promotionId)}>
                        Sửa
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
      {result && (
        <Pagination
          page={result.meta.page}
          limit={result.meta.limit}
          total={result.meta.total}
          onPageChange={(page) => setFilters((f) => ({ ...f, page }))}
        />
      )}

      {editing !== undefined && (
        <PromotionFormModal
          promotion={editing}
          onClose={() => setEditing(undefined)}
          onSaved={() => {
            setEditing(undefined);
            load();
          }}
        />
      )}
    </>
  );
}
