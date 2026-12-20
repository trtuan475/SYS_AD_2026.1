import { Link } from 'react-router';
import './pages.css';

/**
 * Trang tạm cho màn hình chưa làm. Người phụ trách thay `element` của route tương ứng
 * trong src/App.jsx bằng trang thật; giữ nguyên route, layout và guard.
 */
export default function PlaceholderPage({ title, useCase, owner, route }) {
  return (
    <div className="container page-center">
      <div className="placeholder">
        <div className="eyebrow">{useCase}</div>
        <h1 className="page-title" style={{ margin: '10px 0 12px' }}>
          {title}
        </h1>
        <p className="muted">
          Màn hình đang được xây dựng. Người phụ trách: <b style={{ fontWeight: 500, color: 'var(--color-ink)' }}>{owner}</b>.
        </p>
        <p className="muted" style={{ fontSize: 13 }}>
          Route <code>{route}</code> · thay phần tử tạm trong <code>src/App.jsx</code>
        </p>
        <Link to="/" className="btn btn--secondary" style={{ marginTop: 12 }}>
          Về trang chủ
        </Link>
      </div>
    </div>
  );
}
