import { useEffect, useState } from "react";
import axios from "axios";
const API = import.meta.env.VITE_API_URL || "http://localhost:8000";

export default function CaseHistory() {
  const [cases, setCases] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    (async () => {
      try {
        setLoading(true);
        const res = await axios.get(`${API}/cases`);
        const list = res?.data || [];
        if (Array.isArray(list) && list.length) {
          setCases(list);
        } else {
          setCases([
            { id: 1, title: "Case A", date: "2025-08-20" },
            { id: 2, title: "Case B", date: "2025-08-18" },
          ]);
        }
      } catch {
        setError("Unable to load case history. Showing demo data.");
        setCases([
          { id: 1, title: "Case A", date: "2025-08-20" },
          { id: 2, title: "Case B", date: "2025-08-18" },
        ]);
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  const openCase = (id) => {
    alert(`Open case with ID: ${id}`);
    // You can replace with navigation to `/cases/${id}`
  };

  if (loading) {
    return (
      <div className="rounded-2xl bg-white/10 backdrop-blur p-5 shadow-xl">
        <h2 className="mb-3 text-xl font-semibold">Case History</h2>
        <p className="text-white/70">Loading cases...</p>
      </div>
    );
  }

  return (
    <div className="rounded-2xl bg-white/10 backdrop-blur p-5 shadow-xl">
      <h2 className="mb-3 text-xl font-semibold">Case History</h2>
      {error && <p className="text-red-400 text-sm mb-3">{error}</p>}
      <ul className="divide-y divide-white/10">
        {cases.map((c) => (
          <li key={c.id} className="flex items-center justify-between py-3">
            <div>
              <p className="font-medium">{c.title}</p>
              <p className="text-sm text-white/70">{c.date}</p>
            </div>
            <button
              onClick={() => openCase(c.id)}
              className="rounded-lg border border-white/20 bg-white/10 px-3 py-1 text-sm hover:bg-white/20"
            >
              Open
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}
