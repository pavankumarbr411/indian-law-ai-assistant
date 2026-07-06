import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { registerUser } from "../api";

export default function Register() {
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const navigate = useNavigate();

  const submit = async () => {
    setError("");
    setSuccess("");

    if (!form.name || !form.email || !form.password) {
      setError("All fields are required.");
      return;
    }

    setBusy(true);
    try {
      const response = await registerUser({
        username: form.name, // map name -> username
        email: form.email,
        password: form.password,
      });
      console.log("Registration Success:", response);
      setSuccess("Account created successfully!");

      // Redirect to login page after successful registration
      setTimeout(() => navigate("/login"), 1000);
    } catch (err) {
      console.error(err);
      setError(err.response?.data?.detail || err.message || "Unknown error");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="mx-auto mt-10 w-full max-w-md rounded-2xl bg-white/10 p-6 backdrop-blur shadow-xl">
      <h2 className="mb-4 text-xl font-semibold">Create account</h2>
      {error && <div className="mb-3 rounded bg-red-600/30 p-2 text-red-800">{error}</div>}
      {success && <div className="mb-3 rounded bg-green-600/30 p-2 text-green-800">{success}</div>}
      <input
        className="mb-3 w-full rounded-lg border border-white/10 bg-black/30 p-3 outline-none focus:ring-2 focus:ring-indigo-500"
        placeholder="Full name"
        value={form.name}
        onChange={(e) => setForm({ ...form, name: e.target.value })}
      />
      <input
        className="mb-3 w-full rounded-lg border border-white/10 bg-black/30 p-3 outline-none focus:ring-2 focus:ring-indigo-500"
        type="email"
        placeholder="Email"
        value={form.email}
        onChange={(e) => setForm({ ...form, email: e.target.value })}
      />
      <input
        className="mb-4 w-full rounded-lg border border-white/10 bg-black/30 p-3 outline-none focus:ring-2 focus:ring-indigo-500"
        type="password"
        placeholder="Password"
        value={form.password}
        onChange={(e) => setForm({ ...form, password: e.target.value })}
      />
      <button
        type="button"
        onClick={submit}
        disabled={busy}
        className="w-full rounded-xl bg-emerald-600 px-4 py-3 font-medium hover:bg-emerald-700 disabled:opacity-60"
      >
        {busy ? "Please wait…" : "Register"}
      </button>
    </div>
  );
}
