// src/pages/Login.jsx
//
// PURPOSE
// -------
// Login form. On success, AuthContext.login() persists the JWT and
// this component redirects: admins go to /admin, customers go to the
// product listing — matching the two-role flow the project spec
// describes.

import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Login() {
  const { login } = useAuth();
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
      const role = await login(email, password);
      navigate(role === "admin" ? "/admin" : "/products");
    } catch (err) {
      setError(err.response?.data?.detail || "Login failed. Check your credentials.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="page-container" style={{ maxWidth: 400 }}>
      <h2 style={{ fontSize: 22, marginBottom: 4 }}>Log in</h2>
      <p className="text-muted" style={{ marginTop: 0, marginBottom: 24, fontSize: 14 }}>
        Welcome back to Sentilytics.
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
            required
          />
        </div>

        {error && (
          <p style={{ color: "var(--color-negative)", fontSize: 13, marginBottom: 14 }}>{error}</p>
        )}

        <button type="submit" className="btn btn-primary" style={{ width: "100%" }} disabled={submitting}>
          {submitting ? "Logging in…" : "Log in"}
        </button>
      </form>

      <p className="text-muted" style={{ fontSize: 13, marginTop: 16, textAlign: "center" }}>
        Don't have an account?{" "}
        <Link to="/register" style={{ color: "var(--color-accent)" }}>
          Sign up
        </Link>
      </p>
    </div>
  );
}
