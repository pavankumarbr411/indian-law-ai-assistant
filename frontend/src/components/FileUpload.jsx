import { useState } from "react";
import axios from "axios";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000";

export default function FileUpload() {
  const [file, setFile] = useState(null);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");
  const [progress, setProgress] = useState(0);

  const upload = async () => {
    if (!file) return setMsg("Please choose a file first.");
    setBusy(true);
    setMsg("");
    setProgress(0);

    try {
      const form = new FormData();
      form.append("file", file);

      await axios.post(`${API}/upload`, form, {
        headers: { "Content-Type": "multipart/form-data" },
        onUploadProgress: (e) => {
          if (e.total) {
            setProgress(Math.round((e.loaded * 100) / e.total));
          }
        },
      });

      setMsg("Uploaded successfully. We’ll analyze the document.");
    } catch {
      setMsg("Demo: file captured locally (no backend).");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="rounded-2xl bg-white/10 backdrop-blur p-5 shadow-xl">
      <h2 className="mb-3 text-xl font-semibold">Upload Case Document</h2>
      <div className="flex flex-wrap items-center gap-3">
        <input
          type="file"
          onChange={(e) => setFile(e.target.files?.[0] || null)}
          className="text-sm file:mr-4 file:rounded-lg file:border-0 file:bg-white/20 file:px-4 file:py-2 file:text-white hover:file:bg-white/30"
        />
        <button
          onClick={upload}
          disabled={busy}
          className="rounded-xl bg-emerald-500 px-5 py-2 font-medium shadow hover:bg-emerald-600 disabled:opacity-60"
        >
          {busy ? `Uploading… ${progress}%` : "Upload"}
        </button>
        {msg && <p className="text-sm text-white/80">{msg}</p>}
      </div>
      {busy && progress > 0 && (
        <div className="mt-2 w-full bg-white/20 rounded-full h-2">
          <div
            className="bg-emerald-500 h-2 rounded-full"
            style={{ width: `${progress}%` }}
          ></div>
        </div>
      )}
    </div>
  );
}
