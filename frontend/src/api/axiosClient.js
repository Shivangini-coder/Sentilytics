// src/api/axiosClient.js
//
// PURPOSE
// -------
// One shared Axios instance for the whole app, so base URL and auth
// header handling are defined in exactly one place instead of every
// api/*.js file repeating "attach the token if we have one".
//
// WHO USES THIS
// ----------------
// authApi.js, productsApi.js, reviewsApi.js, adminApi.js all import
// this instance rather than importing axios directly.

import axios from "axios";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

const axiosClient = axios.create({
  baseURL: API_URL,
});

// Request interceptor: runs before every outgoing request. Reads the
// JWT out of localStorage (set on login — see AuthContext.jsx) and
// attaches it as a Bearer token, which is exactly the format
// app/core/dependencies.py's oauth2_scheme expects on the backend.
axiosClient.interceptors.request.use((config) => {
  const token = localStorage.getItem("sentilytics_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default axiosClient;
