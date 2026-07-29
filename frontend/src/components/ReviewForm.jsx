// src/components/ReviewForm.jsx
//
// PURPOSE
// -------
// The form a logged-in Customer uses to submit a review. On submit,
// calls POST /api/reviews (via createReview) which runs the review
// through the uploaded ML model server-side and returns the scored
// result — this component then hands that new review up to its
// parent (ProductDetail.jsx) via onReviewCreated so it appears at the
// top of the review list immediately, without a full page refetch.
//
// ADMIN RESTRICTION
// -------------------
// Admins should never submit reviews — Sentilytics' Admin role exists
// purely to *monitor* sentiment, not generate it. This component
// renders three different states depending on who's viewing the page:
//   1. Guest (not logged in)        -> "Log in to write a review."
//   2. Logged-in Admin              -> hides the form entirely and
//      shows a "View analytics for this product" button instead,
//      linking straight to the per-product analytics page.
//   3. Logged-in Customer           -> the actual review form.
// Same as ProtectedRoute.jsx, this is a UX nicety, not a security
// boundary — the backend's create_review endpoint would happily
// accept a review from an admin's JWT too (admins are still "a
// logged-in user" as far as app/core/dependencies.py's
// get_current_user is concerned). If stricter enforcement is ever
// needed, that check belongs in app/routers/reviews.py server-side.

import { useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { createReview } from "../api/reviewsApi";

export default function ReviewForm({ productId, onReviewCreated }) {
  const { isAuthenticated, isAdmin } = useAuth();
  const [text, setText] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  if (!isAuthenticated) {
    return (
      <div className="card" style={{ padding: 20, textAlign: "center" }}>
        <p className="text-muted" style={{ margin: 0 }}>
          <Link to="/login" style={{ color: "var(--color-accent)" }}>
            Log in
          </Link>{" "}
          to write a review.
        </p>
      </div>
    );
  }

  if (isAdmin) {
    return (
      <div className="card" style={{ padding: 20, textAlign: "center" }}>
        <p className="text-muted" style={{ margin: "0 0 14px", fontSize: 13 }}>
          Admins monitor feedback rather than submit it.
        </p>
        <Link
          to={`/admin/products/${productId}`}
          className="btn btn-primary"
          style={{ width: "100%" }}
        >
          View analytics for this product
        </Link>
      </div>
    );
  }

  async function handleSubmit(e) {
    e.preventDefault();
    if (!text.trim()) return;

    setSubmitting(true);
    setError("");
    try {
      const response = await createReview(productId, text.trim());
      onReviewCreated(response.data);
      setText("");
    } catch (err) {
      setError(
        err.response?.data?.detail || "Something went wrong submitting your review."
      );
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="card" style={{ padding: 20 }}>
      <h3 style={{ marginBottom: 12, fontSize: 15 }}>Write a review</h3>
      <textarea
        className="input"
        placeholder="What did you think of this product?"
        value={text}
        onChange={(e) => setText(e.target.value)}
        maxLength={2000}
        required
      />
      {error && (
        <p style={{ color: "var(--color-negative)", fontSize: 13, marginTop: 8 }}>{error}</p>
      )}
      <div style={{ display: "flex", justifyContent: "flex-end", marginTop: 12 }}>
        <button type="submit" className="btn btn-primary" disabled={submitting}>
          {submitting ? "Scoring review…" : "Submit review"}
        </button>
      </div>
    </form>
  );
}
