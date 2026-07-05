export default function FoodTab({ trip }) {
  if (!trip?.food_json) return <p className="empty-state">No food guide yet. Generate a full plan first.</p>;

  return (
    <div>
      {trip.food_json.items.map((item, i) => (
        <div className="food-card" key={i}>
          <div className="food-emoji">{item.emoji || "🍴"}</div>
          <div>
            <div className="food-name">{item.name}</div>
            <div className="food-desc">{item.description}</div>
            <span className="food-type">{item.type}</span>
            <span className="food-price">{item.price}</span>
          </div>
        </div>
      ))}
    </div>
  );
}
