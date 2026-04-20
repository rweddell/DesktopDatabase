export default function NodeDetail({ node, onDelete, onClose }) {
  if (!node) return null

  return (
    <div className="node-detail">
      <div className="node-detail-header">
        <span className="node-type-badge">{node.type}</span>
        <button className="close-btn" onClick={onClose} aria-label="Close">×</button>
      </div>
      <h3 className="node-label">{node.label}</h3>
      <p className="node-date">
        Added {new Date(node.created_at).toLocaleString()}
      </p>
      <button className="delete-btn" onClick={() => onDelete(node.id)}>
        Remove from graph
      </button>
    </div>
  )
}
