import { useState } from "react";
import { useNavigate } from "react-router-dom";
import Sidebar from "../components/Sidebar";
import ItineraryTab from "../components/ItineraryTab";
import HotelsTab from "../components/HotelsTab";
import FoodTab from "../components/FoodTab";
import TipsTab from "../components/TipsTab";
import ChatTab from "../components/ChatTab";
import { useTripStore } from "../store/tripStore";
import { AuthAPI } from "../api/client";

const TABS = ["Itinerary", "Hotels", "Food", "Tips", "Chat"];

export default function TravelConcierge() {
  const { currentTrip, loading, error } = useTripStore();
  const [activeTab, setActiveTab] = useState("Itinerary");
  const navigate = useNavigate();

  const handleLogout = () => {
    AuthAPI.logout();
    navigate("/login");
  };

  return (
    <div className="app-layout">
      <Sidebar />
      <main className="main-content">
        <div className="navbar">
          <span className="navbar-brand">🌍 Travel Super-App</span>
          <div className="navbar-right">
            <span className="navbar-user">👤 {AuthAPI.currentUsername()}</span>
            <button className="navbar-logout" onClick={handleLogout}>Log out</button>
          </div>
        </div>

        {error && <div className="error-banner">{error}</div>}
        {loading && <div className="loading-banner">Building your personalised travel plan…</div>}

        {currentTrip && (
          <div className="hero">
            <div className="hero-destination">{currentTrip.destination?.toUpperCase()}</div>
            <div className="hero-stats">
              <div>{currentTrip.itinerary_json?.days?.length || 0} Days</div>
              <div>{currentTrip.hotels_json?.hotels?.length || 0} Hotels</div>
              <div>{currentTrip.food_json?.items?.length || 0} Restaurants</div>
            </div>
          </div>
        )}

        <div className="tabs">
          {TABS.map((tab) => (
            <button
              key={tab}
              className={tab === activeTab ? "tab active" : "tab"}
              onClick={() => setActiveTab(tab)}
            >
              {tab}
            </button>
          ))}
        </div>

        <div className="tab-content">
          {activeTab === "Itinerary" && <ItineraryTab trip={currentTrip} />}
          {activeTab === "Hotels" && <HotelsTab trip={currentTrip} />}
          {activeTab === "Food" && <FoodTab trip={currentTrip} />}
          {activeTab === "Tips" && <TipsTab trip={currentTrip} />}
          {activeTab === "Chat" && <ChatTab trip={currentTrip} />}
        </div>
      </main>
    </div>
  );
}
