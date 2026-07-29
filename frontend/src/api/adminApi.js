// src/api/adminApi.js
//
// Wrappers around backend/app/routers/admin.py. Both endpoints
// require an admin JWT — a non-admin (or logged-out) caller gets a
// 401/403 from the backend, which AdminDashboard.jsx /
// AdminProductAnalytics.jsx handle by redirecting or showing an error.

import axiosClient from "./axiosClient";

export function fetchDashboardSummary() {
  return axiosClient.get("/api/admin/dashboard");
}

export function fetchProductAnalytics(productId) {
  return axiosClient.get(`/api/admin/products/${productId}/analytics`);
}
