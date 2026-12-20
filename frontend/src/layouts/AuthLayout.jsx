import { Link, Outlet } from 'react-router';
import './layouts.css';

/** /login, /register: không có Header đầy đủ; cột trái là ảnh thương hiệu (ẩn trên mobile). */
export default function AuthLayout() {
  return (
    <div className="auth">
      <div className="auth__brand" aria-hidden="true">
        <span className="logo">AURA WEAR</span>
        <div className="auth__art">
          <svg viewBox="0 0 100 100" width="300" height="300">
            <path
              d="M31 17 L44 12 L50 30 L56 12 L69 17 L86 72 L76 75 L68 46 L68 88 L32 88 L32 46 L24 75 L14 72 Z"
              fill="#8c6a4f"
              stroke="rgba(0,0,0,.22)"
              strokeWidth="1"
              strokeLinejoin="round"
            />
            <path d="M50 30 L50 88" stroke="rgba(0,0,0,.22)" fill="none" />
          </svg>
        </div>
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
