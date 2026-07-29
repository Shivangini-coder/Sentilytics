// src/pages/ProductDetail.jsx
//
// PURPOSE
// -------
// A single product's page: shows its details, existing reviews
// (GET /api/reviews/product/{id}), and the ReviewForm to submit a new
// one. When ReviewForm reports a newly created review, it's prepended
// to the local `reviews` list immediately — the dashboard analytics
// will pick it up on its own next fetch, no extra wiring needed here.
// ReviewForm itself decides whether to show the form, an admin CTA,
// or a "log in" prompt based on who's viewing (see that component).

import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { fetchProduct } from "../api/productsApi";
import { fetchReviewsForProduct } from "../api/reviewsApi";
import ReviewForm from "../components/ReviewForm";
import ReviewList from "../components/ReviewList";
import { formatINR } from "../utils/currency";

export default function ProductDetail() {
  const { productId } = useParams();
  const [product, setProduct] = useState(null);
  const [reviews, setReviews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    setLoading(true);
    Promise.all([fetchProduct(productId), fetchReviewsForProduct(productId)])
      .then(([productRes, reviewsRes]) => {
        setProduct(productRes.data);
        setReviews(reviewsRes.data);
      })
      .catch(() => setError("Couldn't load this product."))
      .finally(() => setLoading(false));
  }, [productId]);

  function handleReviewCreated(newReview) {
    setReviews((prev) => [newReview, ...prev]);
  }

  if (loading) {
    return (
      <div className="page-container">
        <div className="loading-row">
          <span className="spinner" />
          Loading product…
        </div>
      </div>
    );
  }
  if (error) return <div className="page-container" style={{ color: "var(--color-negative)" }}>{error}</div>;
  if (!product) return null;

  return (
    <div className="page-container fade-in">
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "minmax(0, 320px) 1fr",
          gap: 32,
          marginBottom: 36,
        }}
      >
        <div
          className="card"
          style={{ aspectRatio: "4 / 3", overflow: "hidden", background: "var(--color-surface-alt)" }}
        >
          {product.image_url && (
            <img
              src={product.image_url}
              alt={product.name}
              style={{ width: "100%", height: "100%", objectFit: "cover" }}
            />
          )}
        </div>
        <div>
          <span className="text-muted mono" style={{ fontSize: 11, textTransform: "uppercase" }}>
            {product.category}
          </span>
          <h1 style={{ fontSize: 26, margin: "6px 0 12px" }}>{product.name}</h1>
          <p className="text-muted" style={{ fontSize: 14, lineHeight: 1.6, maxWidth: 560 }}>
            {product.description}
          </p>
          <p className="mono" style={{ fontSize: 22, fontWeight: 600, marginTop: 16 }}>
            {formatINR(product.price)}
          </p>
        </div>
      </div>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "minmax(0, 1fr) 320px",
          gap: 32,
          alignItems: "start",
        }}
      >
        <div>
          <h2 style={{ fontSize: 18, marginBottom: 16 }}>
            Reviews <span className="text-muted mono" style={{ fontSize: 14 }}>({reviews.length})</span>
          </h2>
          <ReviewList reviews={reviews} showControls />
        </div>
        <ReviewForm productId={Number(productId)} onReviewCreated={handleReviewCreated} />
      </div>
    </div>
  );
}
