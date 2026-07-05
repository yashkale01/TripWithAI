import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { AuthAPI } from "../api/client";

export default function Register() {
  const navigate = useNavigate();
  const [form, setForm] = useState({ username: "", email: "", password: "", password_confirm: "" });
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  const update = (key) => (e) => setForm((f) => ({ ...f, [key]: e.target.value }));

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);

    if (form.password !== form.password_confirm) {
      setError("Passwords do not match.");
      return;
    }

    setLoading(true);
    try {
      await AuthAPI.register(form);
      navigate("/");
    } catch (err) {
      const data = err?.response?.data;
      const firstError = data && typeof data === "object" ? Object.values(data)[0] : null;
      setError(Array.isArray(firstError) ? firstError[0] : firstError || "Registration failed.");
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
        <h1 className="auth-title">Create your account</h1>
        <p className="auth-subtitle">Plan itineraries, hotels, food guides &amp; more — all in one place.</p>

        <form onSubmit={handleSubmit} className="auth-form">
          <label>Username</label>
          <input value={form.username} onChange={update("username")} placeholder="yourname" autoFocus required />

          <label>Email</label>
          <input type="email" value={form.email} onChange={update("email")} placeholder="you@example.com" />

          <label>Password</label>
          <input type="password" value={form.password} onChange={update("password")} placeholder="At least 8 characters" required />

          <label>Confirm password</label>
          <input
            type="password"
            value={form.password_confirm}
            onChange={update("password_confirm")}
            placeholder="Re-enter password"
            required
          />

          {error && <div className="auth-error">{error}</div>}

          <button type="submit" disabled={loading} className="auth-submit">
            {loading ? "Creating account…" : "Create account"}
          </button>
        </form>

        <p className="auth-switch">
          Already have an account? <Link to="/login">Sign in</Link>
        </p>
      </div>
    </div>
  );
}
