// src/components/Navbar.jsx
//
// PURPOSE
// -------
// Top navigation, shown on every page. Adapts its links based on
// auth state: shows Login/Sign Up when logged out, shows the admin
// dashboard link only for admin accounts, and always shows Logout
// when a session exists. The wordmark links to the Landing page
// ("/"), with "Products" as its own nav item pointing at "/products" —
// splitting those two apart is what lets Sentilytics open on a
// marketing-style Landing page instead of jumping straight to the
// product grid.

import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const { isAuthenticated, isAdmin, user, logout } = useAuth();
  const navigate = useNavigate();

  function handleLogout() {
    logout();
    navigate("/");
  }

  return (
    <header
      style={{
        borderBottom: "1px solid var(--color-border)",
        background: "var(--color-surface)",
        position: "sticky",
        top: 0,
        zIndex: 10,
      }}
    >
      <div
        className="page-container"
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          padding: "18px 24px",
        }}
      >
        <Link
          to="/"
          style={{
            display: "flex",
            alignItems: "center",
            gap: 10,
            fontFamily: "var(--font-display)",
            fontWeight: 700,
            fontSize: 18,
          }}
        >
          {/* Small signature mark: a pulse bar rendered inline, tying
              the wordmark to the same visual language used on every
              review card and stat throughout the app. */}
          <span
            className="pulse-bar"
            style={{ "--pulse-color": "var(--color-accent)", height: 20 }}
          />
          Sentilytics
        </Link>

        <nav style={{ display: "flex", alignItems: "center", gap: 16 }}>
          <Link to="/" className="text-muted" style={{ fontSize: 14 }}>
            Home
          </Link>
          <Link to="/products" className="text-muted" style={{ fontSize: 14 }}>
            Products
          </Link>

          {isAdmin && (
            <Link to="/admin" className="text-muted" style={{ fontSize: 14 }}>
              Dashboard
            </Link>
          )}

          {isAuthenticated ? (
            <>
              <span className="text-muted mono" style={{ fontSize: 13 }}>
                {user?.email}
              </span>
              <button className="btn btn-ghost" onClick={handleLogout}>
                Log out
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="btn btn-ghost">
                Log in
              </Link>
              <Link to="/register" className="btn btn-primary">
                Sign up
              </Link>
            </>
          )}
        </nav>
      </div>
    </header>
  );
}
