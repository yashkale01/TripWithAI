import { useEffect, useState } from "react";
import { TripsAPI } from "../api/client";
import { useTripStore } from "../store/tripStore";

export default function ChatTab({ trip }) {
  const { chatLog, setChatLog, appendChat } = useTripStore();
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);

  useEffect(() => {
    if (trip?.id) {
      TripsAPI.chatHistory(trip.id).then((res) => setChatLog(res.data));
    }
  }, [trip?.id]);

  const send = async () => {
    if (!input.trim() || !trip?.id) return;
    const message = input;
    appendChat({ role: "user", content: message });
    setInput("");
    setSending(true);
    try {
      const { data } = await TripsAPI.chat(trip.id, message);
      appendChat({ role: "assistant", content: data.reply });
    } catch (err) {
      appendChat({ role: "assistant", content: `Sorry, error: ${err.message}` });
    } finally {
      setSending(false);
    }
  };

  if (!trip) return <p className="empty-state">Generate a plan first to start chatting.</p>;

  return (
    <div className="chat-tab">
      <div className="chat-log">
        {chatLog.map((m, i) => (
          <div key={i} className={`chat-bubble ${m.role}`}>
            {m.content}
          </div>
        ))}
      </div>
      <div className="chat-input-row">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && send()}
          placeholder={`Ask anything about ${trip.destination}...`}
        />
        <button onClick={send} disabled={sending}>Send ↗</button>
      </div>
    </div>
  );
}
