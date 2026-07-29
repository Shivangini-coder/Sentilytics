// src/api/authApi.js
//
// Thin wrappers around the two auth endpoints in
// backend/app/routers/auth.py. Kept separate from AuthContext.jsx so
// the "how do we call the API" concern is separate from "how do we
// manage the logged-in-user state in React".

import axiosClient from "./axiosClient";

export function registerRequest(email, password) {
  return axiosClient.post("/api/auth/register", { email, password });
}

export function loginRequest(email, password) {
  return axiosClient.post("/api/auth/login", { email, password });
}
