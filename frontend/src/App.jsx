// src/App.jsx
//
// PURPOSE
// -------
// Defines every route in the app and wraps admin-only routes with
// ProtectedRoute. Navbar is rendered once here, outside <Routes>, so
// it persists across every page instead of being redefined per-route.

import { Routes, Route } from "react-router-dom";
import Navbar from "./components/Navbar";
import Landing from "./pages/Landing";
import ProductList from "./pages/ProductList";
import ProductDetail from "./pages/ProductDetail";
import Login from "./pages/Login";
import Register from "./pages/Register";
import AdminDashboard from "./pages/AdminDashboard";
import AdminProductAnalytics from "./pages/AdminProductAnalytics";
import ProtectedRoute from "./components/ProtectedRoute";

export default function App() {
  return (
    <>
      <Navbar />
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/products" element={<ProductList />} />
        <Route path="/products/:productId" element={<ProductDetail />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />

        {/* Admin-only routes: ProtectedRoute redirects non-admins to
            "/" and logged-out users to "/login" (see that component's
            docstring for why this is a UX guard, not the real security
            boundary — the backend enforces that). */}
        <Route
          path="/admin"
          element={
            <ProtectedRoute requireAdmin>
              <AdminDashboard />
            </ProtectedRoute>
          }
        />
        <Route
          path="/admin/products/:productId"
          element={
            <ProtectedRoute requireAdmin>
              <AdminProductAnalytics />
            </ProtectedRoute>
          }
        />
      </Routes>
    </>
  );
}
