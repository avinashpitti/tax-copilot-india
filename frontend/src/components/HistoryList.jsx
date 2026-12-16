export default function HistoryList({ history, activeRecordId, onSelect, onDelete }) {
  if (!history || history.length === 0) return null;

  return (
    <div className="card shadow-sm border-0">
      <div className="card-header bg-secondary text-white fw-semibold">
        Saved Scenarios in MySQL (Click to Link with AI Chat)
      </div>
      <div className="list-group list-group-flush">
        {history.map((item) => (
          <div
            key={item.id}
            className={`list-group-item d-flex justify-content-between align-items-center ${
              activeRecordId === item.id ? 'list-group-item-primary' : ''
            }`}
            style={{ cursor: 'pointer' }}
            onClick={() => onSelect(item.id)}
          >
            <div>
              <div className="fw-semibold small">
                #{item.id} — {item.profile_name}
              </div>
              <div className="text-muted" style={{ fontSize: '0.78rem' }}>
                Winner: {item.recommended_regime} | Saves ₹{item.tax_savings.toLocaleString('en-IN')}
              </div>
            </div>
            <button
              className="btn btn-outline-danger btn-sm"
              onClick={(e) => {
                e.stopPropagation();
                onDelete(item.id);
              }}
            >
              Delete
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}