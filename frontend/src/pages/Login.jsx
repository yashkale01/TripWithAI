import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { AuthAPI } from "../api/client";

export default function Login() {
  const navigate = useNavigate();
  const [form, setForm] = useState({ username: "", password: "" });
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  const update = (key) => (e) => setForm((f) => ({ ...f, [key]: e.target.value }));

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      await AuthAPI.login(form.username, form.password);
      navigate("/");
    } catch (err) {
      setError(err?.response?.data?.detail || "Invalid username or password.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-screen">
      <div className="auth-backdrop" />
      <div className="auth-card">
        <div className="auth-brand">
          <span className="auth-globe">🌍</span>
          <span className="auth-brand-name">Travel Super-App</span>
        </div>
        <h1 className="auth-title">Welcome back</h1>
        <p className="auth-subtitle">Sign in to continue planning your next trip.</p>

        <form onSubmit={handleSubmit} className="auth-form">
          <label>Username</label>
          <input value={form.username} onChange={update("username")} placeholder="yourname" autoFocus required />

          <label>Password</label>
          <input type="password" value={form.password} onChange={update("password")} placeholder="••••••••" required />

          {error && <div className="auth-error">{error}</div>}

          <button type="submit" disabled={loading} className="auth-submit">
            {loading ? "Signing in…" : "Sign in"}
          </button>
        </form>

        <p className="auth-switch">
          Don't have an account? <Link to="/register">Create one</Link>
        </p>
      </div>
    </div>
  );
}
