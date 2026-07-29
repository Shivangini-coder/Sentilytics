// src/pages/ProductList.jsx
//
// PURPOSE
// -------
// The Syntexa product catalog page (moved to "/products" — "/" is now
// the Landing page, see App.jsx). Fetches every product from
// GET /api/products and renders them as a grid of ProductCard tiles.

import { useEffect, useState } from "react";
import { fetchProducts } from "../api/productsApi";
import ProductCard from "../components/ProductCard";

export default function ProductList() {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    fetchProducts()
      .then((res) => setProducts(res.data))
      .catch(() => setError("Couldn't load products. Is the backend running?"))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="page-container fade-in">
      <div style={{ marginBottom: 28 }}>
        <h1 style={{ fontSize: 26, marginBottom: 6 }}>Syntexa Products</h1>
        <p className="text-muted" style={{ margin: 0, fontSize: 14 }}>
          Read what customers are saying — every review below is scored live by our sentiment model.
        </p>
      </div>

      {loading && (
        <div className="loading-row">
          <span className="spinner" />
          Loading products…
        </div>
      )}
      {error && <p style={{ color: "var(--color-negative)" }}>{error}</p>}
      {!loading && !error && products.length === 0 && (
        <div className="card empty-state">No products available yet.</div>
      )}

      {!loading && !error && products.length > 0 && (
        <div className="grid-products">
          {products.map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </div>
      )}
    </div>
  );
}
