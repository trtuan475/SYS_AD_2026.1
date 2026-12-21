export default function LoadingScreen({ label = 'Đang tải…' }) {
  return (
    <div className="page-center" role="status" aria-live="polite">
      <div className="spinner" aria-hidden="true" />
      <span className="muted">{label}</span>
    </div>
  );
}
