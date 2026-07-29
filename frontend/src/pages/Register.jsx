// src/pages/Register.jsx
//
// PURPOSE
// -------
// Registration form for new Customer accounts. There is intentionally
// no "sign up as admin" option — the backend's /api/auth/register
// endpoint always creates a CUSTOMER role account (see
// backend/app/routers/auth.py); admin accounts only come from the
// seed script.

import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await register(email, password);
      navigate("/products");
    } catch (err) {
      setError(err.response?.data?.detail || "Registration failed.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="page-container" style={{ maxWidth: 400 }}>
      <h2 style={{ fontSize: 22, marginBottom: 4 }}>Create an account</h2>
      <p className="text-muted" style={{ marginTop: 0, marginBottom: 24, fontSize: 14 }}>
        Sign up to start writing reviews.
      </p>

      <form onSubmit={handleSubmit} className="card" style={{ padding: 24 }}>
        <div style={{ marginBottom: 14 }}>
          <label className="text-muted" style={{ fontSize: 13, display: "block", marginBottom: 6 }}>
            Email
          </label>
          <input
            type="email"
            className="input"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
        </div>
        <div style={{ marginBottom: 18 }}>
          <label className="text-muted" style={{ fontSize: 13, display: "block", marginBottom: 6 }}>
            Password
          </label>
          <input
            type="password"
            className="input"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            minLength={8}
            required
          />
          <p className="text-muted" style={{ fontSize: 12, marginTop: 6 }}>
            At least 8 characters.
          </p>
        </div>

        {error && (
          <p style={{ color: "var(--color-negative)", fontSize: 13, marginBottom: 14 }}>{error}</p>
        )}

        <button type="submit" className="btn btn-primary" style={{ width: "100%" }} disabled={submitting}>
          {submitting ? "Creating account…" : "Sign up"}
        </button>
      </form>

      <p className="text-muted" style={{ fontSize: 13, marginTop: 16, textAlign: "center" }}>
        Already have an account?{" "}
        <Link to="/login" style={{ color: "var(--color-accent)" }}>
          Log in
        </Link>
      </p>
    </div>
  );
}
