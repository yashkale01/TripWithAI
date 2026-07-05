import { useState } from "react";
import { TripsAPI } from "../api/client";
import { useTripStore } from "../store/tripStore";

const TRIP_TYPES = [
  "Adventure (trekking, rafting, skiing)",
  "Leisure & sightseeing",
  "Romantic / honeymoon",
  "Family trip",
  "Solo backpacker",
  "Photography expedition",
];

const BUDGETS = [
  "Under ₹2,000 — budget",
  "₹2,000–5,000 — mid-range",
  "₹5,000–12,000 — premium",
  "Above ₹12,000 — luxury",
];

const TRAVELERS = ["Solo traveler", "2 adults (couple)", "Family with kids", "Group of 4–6", "Large group (7+)"];

export default function Sidebar() {
  const { setCurrentTrip, setLoading, setError } = useTripStore();

  const [form, setForm] = useState({
    destination: "",
    checkin: "",
    checkout: "",
    duration: "7 nights",
    trip_type: TRIP_TYPES[1],
    budget: BUDGETS[1],
    travelers: TRAVELERS[1],
    interests: "",
  });

  const update = (key) => (e) => setForm((f) => ({ ...f, [key]: e.target.value }));

  const handleGeneratePlan = async () => {
    // 1. Ensure a destination is provided
    if (!form.destination.trim()) return;
    
    // 2. Ensure a checkin date is provided (since checkout will be calculated)
    const baseDateString = form.checkin || form.checkout;
    if (!baseDateString) {
      setError("Please provide a check-in date.");
      return;
    }

    setLoading(true);
    setError(null);
    
    try {
      // 3. Extract the numeric value from "7 nights" (returns 7)
      // We add a fallback of 0 just in case duration is empty
      const nightsToAdd = parseInt(form.duration, 10) || 0;

      // 4. Create the Date object and add the nights
      const dateObj = new Date(baseDateString);
      dateObj.setDate(dateObj.getDate() + nightsToAdd);

      // 5. Format back to "YYYY-MM-DD" for the HTML date input and API
      const updatedCheckoutString = dateObj.toISOString().split('T')[0];

      // 6. Create the exact payload expected by your API
      const updatedForm = {
        ...form,
        checkout: updatedCheckoutString
      };

      // 7. Update React state so the UI reflects the new checkout date
      setForm(updatedForm);

      // 8. Pass the correct, updated payload to the API calls
      const trip = await TripsAPI.create(updatedForm);
      console.log("Sidebar Trip: ", trip.data.id);
      const fullTrip = await TripsAPI.generatePlan(trip.data.id);
      
      setCurrentTrip(fullTrip);
    } catch (err) {
      setError(err?.response?.data?.error || err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <aside className="sidebar">
      <h2>Travel Super-App</h2>

      <label>Destination</label>
      <input value={form.destination} onChange={update("destination")} placeholder="e.g. Goa, Jaipur, Tokyo..." />

      <label>Check-in</label>
      <input type="date" value={form.checkin} onChange={update("checkin")} />

      <label>Duration</label>
      <select value={form.duration} onChange={update("duration")}>
        {["3 nights", "5 nights", "7 nights", "10 nights", "14 nights"].map((d) => (
          <option key={d}>{d}</option>
        ))}
      </select>

      <label>Trip style</label>
      <select value={form.trip_type} onChange={update("trip_type")}>
        {TRIP_TYPES.map((t) => (
          <option key={t}>{t}</option>
        ))}
      </select>

      <label>Budget / night</label>
      <select value={form.budget} onChange={update("budget")}>
        {BUDGETS.map((b) => (
          <option key={b}>{b}</option>
        ))}
      </select>

      <label>Travelers</label>
      <select value={form.travelers} onChange={update("travelers")}>
        {TRAVELERS.map((t) => (
          <option key={t}>{t}</option>
        ))}
      </select>

      <label>Interests (comma separated)</label>
      <input value={form.interests} onChange={update("interests")} placeholder="Trekking, Local food, Temples..." />

      <button onClick={handleGeneratePlan} disabled={!form.destination.trim()}>
        ✨ Full plan
      </button>
    </aside>
  );
}
