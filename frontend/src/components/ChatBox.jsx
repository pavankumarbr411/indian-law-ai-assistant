import React, { useEffect, useRef, useState } from "react";
import axios from "axios";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export default function ChatBox() {
  const [messages, setMessages] = useState([
    { id: 0, sender: "bot", text: "Namaste! Ask me about Indian law or your case." },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const listRef = useRef(null);

  // Auto-scroll to latest message
  useEffect(() => {
    if (!listRef.current) return;
    listRef.current.scrollTop = listRef.current.scrollHeight;
  }, [messages]);

  const send = async () => {
    const text = input.trim();
    if (!text) return;

    setInput("");
    setMessages((prev) => [...prev, { id: Date.now(), sender: "user", text }]);
    setLoading(true);

    try {
      const token = localStorage.getItem("token");

      const res = await axios.post(
        `${API}/chat/`,
        { question: text },
        { headers: token ? { Authorization: `Bearer ${token}` } : {} }
      );

      const data = res.data;

      // ✅ Handles both string and object responses (prevents [object Object])
      const reply =
        typeof data === "string"
          ? data
          : (data?.reply || data?.answer || data?.response || data?.result || data?.message)
            ? (data.reply || data.answer || data.response || data.result || data.message)
            : JSON.stringify(data, null, 2);

      setMessages((prev) => [
        ...prev,
        { id: Date.now() + 1, sender: "bot", text: reply || "Received." },
      ]);
    } catch (e) {
      console.error("Chat API Error:", e);

      const status = e?.response?.status;
      const raw = e?.response?.data?.detail ?? e?.response?.data ?? e?.message ?? "Unknown error";
      const detail = typeof raw === "string" ? raw : JSON.stringify(raw, null, 2);

      setMessages((prev) => [
        ...prev,
        {
          id: Date.now() + 1,
          sender: "bot",
          text: status ? `Error ${status}: ${detail}` : `Network error: ${detail}`,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const onKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      send();
    }
  };

  return (
    <div className="rounded-2xl bg-white/10 backdrop-blur p-5 shadow-xl">
      <h2 className="mb-3 text-xl font-semibold">AI Lawyer Chat</h2>

      <div
        ref={listRef}
        className="mb-3 h-72 w-full overflow-y-auto rounded-xl border border-white/10 bg-black/20 p-3"
      >
        {messages.map((m) => (
          <div key={m.id} className={m.sender === "user" ? "text-right mb-2" : "text-left mb-2"}>
            <span className="inline-block max-w-[80%] rounded-2xl px-4 py-2 text-sm bg-white/10 text-white whitespace-pre-wrap">
              {m.text}
            </span>
          </div>
        ))}
      </div>

      <div className="flex gap-2">
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={onKeyDown}
          rows={2}
          placeholder="Type your question..."
          className="flex-1 resize-none rounded-xl border border-white/10 bg-black/30 p-3 text-white"
        />
        <button
          onClick={send}
          disabled={loading}
          className="rounded-xl bg-indigo-600 px-5 py-3 font-medium disabled:opacity-50"
        >
          {loading ? "Sending..." : "Send"}
        </button>
      </div>
    </div>
  );
}