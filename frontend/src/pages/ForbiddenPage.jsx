import { Link } from 'react-router';
import { ROLE_HOME, useAuth } from '../auth/AuthContext.jsx';

/** 403: đã đăng nhập nhưng sai role (RequireRole). */
export default function ForbiddenPage() {
  const { currentUser } = useAuth();
  return (
    <div className="page-center" role="alert">
      <div className="eyebrow">Lỗi 403</div>
      <h1 className="page-title">Bạn không có quyền truy cập</h1>
      <p className="muted" style={{ maxWidth: 420, margin: 0 }}>
        Trang này dành cho vai trò khác. Nếu bạn nghĩ đây là nhầm lẫn, hãy liên hệ quản trị viên.
      </p>
      <Link to={ROLE_HOME[currentUser?.role] ?? '/'} className="btn">
        Về trang của tôi
      </Link>
    </div>
  );
}
