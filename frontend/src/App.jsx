import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import Navbar from "./components/Navbar";
import Home from "./pages/Home";
import Login from "./pages/Login";
import Register from "./pages/Register";

export default function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-indigo-900 to-black text-white">
        <Navbar />
        <main className="mx-auto w-full max-w-7xl px-4 py-8">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />
            <Route
              path="*"
              element={
                <div className="text-center text-xl mt-10">
                  404 - Page Not Found
                </div>
              }
            />
          </Routes>
        </main>
      </div>
    </Router>
  );
}
