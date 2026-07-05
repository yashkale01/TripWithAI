export default function ItineraryTab({ trip }) {
  if (!trip?.itinerary_json) {
    return <p className="empty-state">No itinerary yet. Click "✨ Full plan" in the sidebar.</p>;
  }

  const CAT_COLOR = {
    adventure: "#6C63FF",
    food: "#E8B84B",
    culture: "#1D9E75",
    leisure: "#48CAE4",
    travel: "#8A8EA8",
    default: "#E8B84B",
  };

  return (
    <div>
      {trip.itinerary_json.days.map((day) => (
        <div key={day.day} className="day-card">
          <div className="day-header">
            Day {day.day} — {day.title} <span className="day-date">{day.date}</span>
          </div>
          {day.slots.map((slot, i) => (
            <div className="slot-row" key={i}>
              <span className="slot-time">{slot.time}</span>
              <span
                className="slot-dot"
                style={{ background: CAT_COLOR[slot.category?.toLowerCase()] || CAT_COLOR.default }}
              />
              <div>
                <div className="slot-activity">{slot.activity}</div>
                <div className="slot-detail">{slot.detail}</div>
              </div>
            </div>
          ))}
        </div>
      ))}
    </div>
  );
}
