import React, { useState } from "react";
import axios from "axios";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export default function DocumentDownload() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [pdfUrl, setPdfUrl] = useState("");

  // Form state
  const [form, setForm] = useState({
    query: "My phone was stolen in a bus in Bangalore.",
    full_name: "",
    address: "",
    phone: "",
    station_name: "",
    city: "Bangalore",
    pin: "",
    incident_date: "",
    details: "Mobile phone theft while travelling in a BMTC bus.",
    subject: "Police Complaint regarding mobile phone theft",
  });

  const update = (key) => (e) =>
    setForm((prev) => ({ ...prev, [key]: e.target.value }));

  const generate = async () => {
    try {
      setLoading(true);
      setError("");
      setPdfUrl("");

      const token = localStorage.getItem("token");

      const payload = {
        query: form.query,
        full_name: form.full_name.trim() || "<FULL_NAME>",
        address: form.address.trim() || "<ADDRESS>",
        phone: form.phone.trim() || "<PHONE>",
        station_name: form.station_name.trim() || "<STATION_NAME>",
        city: form.city.trim() || "<CITY>",
        pin: form.pin.trim() || "<PIN>",
        date: "", // backend auto-fills
        incident_date: form.incident_date.trim() || "<INCIDENT_DATE>",
        details: form.details.trim() || "<DETAILS>",
        subject:
          form.subject.trim() ||
          "Police Complaint regarding offence under applicable sections",
      };

      const res = await axios.post(`${API}/legal/complaint`, payload, {
        headers: token ? { Authorization: `Bearer ${token}` } : {},
      });

      const url =
        res?.data?.draft_pdf ||
        res?.data?.pdf_url ||
        res?.data?.download_url;

      if (!url) {
        console.error("Unexpected backend response:", res.data);
        throw new Error("PDF URL not returned");
      }

      setPdfUrl(url);
    } catch (e) {
      console.error("Complaint PDF generate error:", e);
      setError("Failed to generate complaint PDF. Check backend logs.");
    } finally {
      setLoading(false);
    }
  };

  const viewPdf = () => {
    if (!pdfUrl) return;
    window.open(`${API}${pdfUrl}`, "_blank");
  };

  return (
    <div className="rounded-2xl bg-white/10 backdrop-blur p-5 shadow-xl">
      <h2 className="mb-3 text-xl font-semibold">Complaint PDF</h2>

      {error && <p className="text-red-400 text-sm mb-3">{error}</p>}

      {/* Form */}
      <div className="grid grid-cols-1 gap-3 mb-4">
        <input
          className="rounded-xl border border-white/10 bg-black/30 p-3 text-white"
          placeholder="Full Name"
          value={form.full_name}
          onChange={update("full_name")}
        />
        <input
          className="rounded-xl border border-white/10 bg-black/30 p-3 text-white"
          placeholder="Phone"
          value={form.phone}
          onChange={update("phone")}
        />
        <input
          className="rounded-xl border border-white/10 bg-black/30 p-3 text-white"
          placeholder="Address"
          value={form.address}
          onChange={update("address")}
        />
        <div className="grid grid-cols-2 gap-3">
          <input
            className="rounded-xl border border-white/10 bg-black/30 p-3 text-white"
            placeholder="Police Station Name"
            value={form.station_name}
            onChange={update("station_name")}
          />
          <input
            className="rounded-xl border border-white/10 bg-black/30 p-3 text-white"
            placeholder="PIN"
            value={form.pin}
            onChange={update("pin")}
          />
        </div>
        <div className="grid grid-cols-2 gap-3">
          <input
            className="rounded-xl border border-white/10 bg-black/30 p-3 text-white"
            placeholder="City"
            value={form.city}
            onChange={update("city")}
          />
          <input
            className="rounded-xl border border-white/10 bg-black/30 p-3 text-white"
            placeholder="Incident Date (DD-MM-YYYY)"
            value={form.incident_date}
            onChange={update("incident_date")}
          />
        </div>
        <input
          className="rounded-xl border border-white/10 bg-black/30 p-3 text-white"
          placeholder="Subject"
          value={form.subject}
          onChange={update("subject")}
        />
        <textarea
          rows={3}
          className="rounded-xl border border-white/10 bg-black/30 p-3 text-white"
          placeholder="Details"
          value={form.details}
          onChange={update("details")}
        />
      </div>

      <div className="flex gap-3">
        <button
          onClick={generate}
          disabled={loading}
          className="rounded-xl bg-emerald-600 px-4 py-2 font-medium disabled:opacity-50"
        >
          {loading ? "Generating..." : "Generate Complaint PDF"}
        </button>

        <button
          onClick={viewPdf}
          disabled={!pdfUrl || loading}
          className="rounded-xl bg-sky-600 px-4 py-2 font-medium disabled:opacity-50"
        >
          View PDF
        </button>
      </div>
    </div>
  );
}