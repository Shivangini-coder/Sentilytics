// src/components/ProductCard.jsx
//
// PURPOSE
// -------
// One tile in the product grid (ProductList.jsx). Purely presentational
// — takes a product object as a prop and links to its detail page.

import { Link } from "react-router-dom";
import { formatINR } from "../utils/currency";

export default function ProductCard({ product }) {
  return (
    <Link
      to={`/products/${product.id}`}
      className="card product-card"
      style={{
        display: "flex",
        flexDirection: "column",
        overflow: "hidden",
      }}
    >
      <div
        style={{
          aspectRatio: "4 / 3",
          background: "var(--color-surface-alt)",
          overflow: "hidden",
        }}
      >
        {product.image_url && (
          <img
            src={product.image_url}
            alt={product.name}
            style={{ width: "100%", height: "100%", objectFit: "cover" }}
            loading="lazy"
          />
        )}
      </div>
      <div style={{ padding: 16, display: "flex", flexDirection: "column", gap: 6 }}>
        <span className="text-muted mono" style={{ fontSize: 11, textTransform: "uppercase" }}>
          {product.category}
        </span>
        <h3 style={{ fontSize: 16 }}>{product.name}</h3>
        <p className="text-muted" style={{ fontSize: 13, margin: 0, lineHeight: 1.4 }}>
          {product.description.length > 90
            ? `${product.description.slice(0, 90)}…`
            : product.description}
        </p>
        <span className="mono" style={{ fontSize: 15, fontWeight: 500, marginTop: 6 }}>
          {formatINR(product.price)}
        </span>
      </div>
    </Link>
  );
}
