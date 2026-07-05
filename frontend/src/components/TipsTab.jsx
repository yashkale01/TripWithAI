export default function TipsTab({ trip }) {
  const tips = trip?.tips_json?.tips || [];
  if (!tips.length) return <p className="empty-state">No tips yet. Generate a full plan first.</p>;

  return (
    <div className="tips-grid">
      {tips.map((tip, i) => (
        <div className="tip-card" key={i}>
          <div className="tip-icon">{tip.icon}</div>
          <div className="tip-title">{tip.title}</div>
          <div className="tip-body">{tip.body}</div>
        </div>
      ))}
    </div>
  );
}
