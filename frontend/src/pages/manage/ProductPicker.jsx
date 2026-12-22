import { useEffect, useState } from 'react';
import { api } from '../../api/client.js';
import Pagination from '../../components/ui/Pagination.jsx';

const LIMIT = 10;

/** Chọn sản phẩm áp dụng: tìm kiếm, phân trang; lựa chọn được giữ khi đổi trang hoặc đổi từ khóa. */
export default function ProductPicker({ selected, onChange, error }) {
  const [search, setSearch] = useState('');
  const [query, setQuery] = useState({ q: '', page: 1, attempt: 0 });
  const [result, setResult] = useState({ query: null, data: null, error: '' });
  const [names, setNames] = useState({});
  const loading = result.query !== query;

  // Tìm sau khi ngừng gõ 300 ms.
  useEffect(() => {
    const timer = setTimeout(() => {
      const q = search.trim();
      setQuery((old) => (old.q === q ? old : { ...old, q, page: 1 }));
    }, 300);
    return () => clearTimeout(timer);
  }, [search]);

  useEffect(() => {
    const controller = new AbortController();
    const params = new URLSearchParams({ page: String(query.page), limit: String(LIMIT), includeInactive: 'true' });
    if (query.q) params.set('q', query.q);
    api(`/products?${params}`, { signal: controller.signal })
      .then((data) => {
        setNames((old) => ({ ...old, ...Object.fromEntries(data.data.map((p) => [p.productId, p.name])) }));
        setResult({ query, data, error: '' });
      })
      .catch((err) => {
        if (err.name !== 'AbortError') setResult({ query, data: null, error: err.message });
      });
    return () => controller.abort();
  }, [query]);

  // Sản phẩm đã lưu có thể không nằm trong trang đang xem: lấy tên riêng để hiển thị và cho bỏ chọn.
  const [savedIds] = useState(selected);
  useEffect(() => {
    let alive = true;
    savedIds.forEach((id) => {
      api(`/products/${id}`)
        .then((p) => alive && setNames((old) => ({ ...old, [id]: p.name })))
        .catch(() => {}); // vẫn hiện "Sản phẩm #id" và bỏ chọn được
    });
    return () => {
      alive = false;
    };
  }, [savedIds]);

  function toggle(id) {
    onChange(selected.includes(id) ? selected.filter((other) => other !== id) : [...selected, id]);
  }

  return (
    <div className="product-picker">
      <div className="field__label">Đã chọn {selected.length} sản phẩm</div>
      {selected.length > 0 && (
        <ul className="product-picker__chosen">
          {selected.map((id) => (
            <li key={id}>
              <button type="button" className="pill" aria-label={`Bỏ chọn ${names[id] ?? id}`} onClick={() => toggle(id)}>
                {names[id] ?? `Sản phẩm #${id}`} ×
              </button>
            </li>
          ))}
        </ul>
      )}
      <input
        className="input"
        type="search"
        aria-label="Tìm sản phẩm"
        placeholder="Tìm sản phẩm theo tên"
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === 'Enter') e.preventDefault(); // Enter ở ô tìm không được lưu cả form
        }}
      />
      <div className="product-picker__list">
        {loading && <span className="muted">Đang tải…</span>}
        {!loading && result.error && (
          <div className="form-error" role="alert">
            Không tải được danh sách sản phẩm: {result.error}{' '}
            <button
              type="button"
              className="btn btn--secondary btn--sm"
              onClick={() => setQuery((old) => ({ ...old, attempt: old.attempt + 1 }))}
            >
              Thử lại
            </button>
          </div>
        )}
        {!loading && result.data?.data.length === 0 && <span className="muted">Không tìm thấy sản phẩm.</span>}
        {!loading &&
          result.data?.data.map((p) => (
            <label key={p.productId}>
              <input type="checkbox" checked={selected.includes(p.productId)} onChange={() => toggle(p.productId)} />
              {p.name}
            </label>
          ))}
      </div>
      {!loading && result.data && (
        <Pagination
          page={result.data.page}
          limit={result.data.limit}
          total={result.data.total}
          onPageChange={(page) => setQuery((old) => ({ ...old, page }))}
        />
      )}
      {error && <span className="hint hint--error">{error}</span>}
    </div>
  );
}
