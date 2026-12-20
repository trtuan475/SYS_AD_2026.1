import { Link } from 'react-router';

export default function NotFoundPage() {
  return (
    <div className="page-center">
      <div className="eyebrow">Lỗi 404</div>
      <h1 className="page-title">Không tìm thấy trang</h1>
      <p className="muted" style={{ margin: 0 }}>
        Đường dẫn không tồn tại hoặc đã bị đổi.
      </p>
      <Link to="/" className="btn">
        Về trang chủ
      </Link>
    </div>
  );
}
