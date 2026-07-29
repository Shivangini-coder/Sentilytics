// src/api/reviewsApi.js
//
// Wrappers around backend/app/routers/reviews.py. createReview()
// requires the caller to be logged in — axiosClient's interceptor
// attaches the JWT automatically; if there isn't one, the backend
// responds 401 and the calling component (ReviewForm.jsx) surfaces
// that as an error message.

import axiosClient from "./axiosClient";

export function fetchReviewsForProduct(productId) {
  return axiosClient.get(`/api/reviews/product/${productId}`);
}

export function createReview(productId, text) {
  return axiosClient.post("/api/reviews", { product_id: productId, text });
}
