// src/components/ProtectedRoute.jsx
//
// PURPOSE
// -------
// Wraps a page component and redirects to /login (or, for admin-only
// pages, to /products) if the auth requirement isn't met. This is the
// frontend's equivalent of the backend's get_current_user /
// require_admin dependencies (app/core/dependencies.py) — it's a UX
// convenience only, NOT a security boundary; the real enforcement
// happens server-side since a determined user could bypass any
// client-side check. This component just avoids showing a page that
// would immediately error out on every API call.
//
// Note: a logged-in non-admin who hits an admin route is redirected to
// /products, not "/" — "/" is now the public marketing Landing page,
// which would feel like being logged out to someone who's already
// authenticated.

import { Navigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function ProtectedRoute({ children, requireAdmin = false }) {
  const { isAuthenticated, isAdmin, initializing } = useAuth();

  // Avoid a flash-redirect before we've had a chance to read a
  // persisted session out of localStorage on first load.
  if (initializing) return null;

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  if (requireAdmin && !isAdmin) {
    return <Navigate to="/products" replace />;
  }

  return children;
}
