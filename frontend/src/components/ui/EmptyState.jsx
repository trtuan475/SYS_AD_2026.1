export default function EmptyState({ title = 'Không có dữ liệu', description, action }) {
  return (
    <div className="empty-state panel">
      <h2 className="serif" style={{ fontSize: 24, marginBottom: 6 }}>
        {title}
      </h2>
      {description && (
        <p className="muted" style={{ margin: '0 0 16px', maxWidth: 420 }}>
          {description}
        </p>
      )}
      {action}
    </div>
  );
}