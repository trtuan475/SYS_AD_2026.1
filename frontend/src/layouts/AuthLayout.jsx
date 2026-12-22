import { Link, Outlet } from 'react-router';
import LatestProductPhoto from '../components/LatestProductPhoto.jsx';
import './layouts.css';

/** /login, /register: không có Header đầy đủ; cột trái là ảnh thương hiệu (ẩn trên mobile). */
export default function AuthLayout() {
  return (
    <div className="auth">
      <div className="auth__brand" aria-hidden="true">
        <span className="logo">AURA WEAR</span>
        <LatestProductPhoto className="auth__art" loading="lazy" />
        <div>
          <div className="eyebrow">Bộ sưu tập Đông 2026</div>
          <p className="auth__quote">“Mặc ấm, sống chậm. Những món đồ bạn sẽ giữ lâu.”</p>
        </div>
      </div>
      <main id="main" className="auth__panel">
        <div className="auth__box">
          <Link to="/" className="logo auth__mobile-logo">
            AURA WEAR
          </Link>
          <Outlet />
        </div>
      </main>
    </div>
  );
}
