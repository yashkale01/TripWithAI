export default function HotelsTab({ trip }) {
  if (!trip?.hotels_json) return <p className="empty-state">No hotels yet. Generate a full plan first.</p>;

  return (
    <div>
      {trip.hotels_json.hotels.map((h, i) => (
        <div className="hotel-card" key={i}>
          <div className="hotel-header">
            <div>
              <div className="hotel-name">{h.name}</div>
              <div className="hotel-location">📍 {h.location}</div>
              <div className="hotel-stars">{"★".repeat(h.stars)}{"☆".repeat(5 - h.stars)}</div>
            </div>
            <div className="hotel-price">{h.price}<div className="per-night">per night</div></div>
          </div>
          <p className="hotel-highlights">{h.highlights}</p>
          <div className="amenities">
            {h.amenities?.map((a) => <span key={a} className="amenity-tag">{a}</span>)}
          </div>
          {h.tag && <span className="hotel-tag">{h.tag}</span>}
        </div>
      ))}
    </div>
  );
}
