// src/api/productsApi.js
//
// Wrappers around backend/app/routers/products.py. Both endpoints are
// public — no auth header is required, though axiosClient will attach
// one anyway if the user happens to be logged in (harmless, FastAPI
// just ignores it since these routes have no auth dependency).

import axiosClient from "./axiosClient";

export function fetchProducts() {
  return axiosClient.get("/api/products");
}

export function fetchProduct(productId) {
  return axiosClient.get(`/api/products/${productId}`);
}
