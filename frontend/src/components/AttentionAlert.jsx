// src/components/AttentionAlert.jsx
//
// PURPOSE
// -------
// Renders the "Products Needing Attention" list on the dashboard —
// products whose negative review rate exceeds the backend's 50%
// threshold, i.e. a genuine majority of their reviews are negative
// (see backend/app/routers/admin.py's NEGATIVE_ATTENTION_THRESHOLD).
// Links each one straight to its per-product analytics page so an
// admin can act immediately.

import { Link } from "react-router-dom";

export default function AttentionAlert({ products }) {
  if (products.length === 0) {
    return (
      <div className="card empty-state">
        No products are currently flagged — negative review rates are all 50% or under.
      </div>
    );
  }

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
      {products.map((product) => (
        <Link
          key={product.product_id}
          to={`/admin/products/${product.product_id}`}
          className="card"
          style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            padding: "14px 18px",
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <span className="pulse-bar" style={{ "--pulse-color": "var(--color-attention)" }} />
            <div>
              <p style={{ margin: 0, fontSize: 14, fontWeight: 500 }}>{product.product_name}</p>
              <p className="text-muted" style={{ margin: 0, fontSize: 12 }}>
                {product.total_reviews} total reviews
              </p>
            </div>
          </div>
          <span className="badge badge-attention">
            {product.negative_percentage}% negative
          </span>
        </Link>
      ))}
    </div>
  );
}
