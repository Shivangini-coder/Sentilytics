// src/pages/AdminDashboard.jsx
//
// PURPOSE
// -------
// The admin's landing page: platform-wide stats, an overall
// positive/negative split, the most recent reviews across all
// products, the "Products Needing Attention" list, and — new —
// per-product review management: every Syntexa product with its
// positive/negative review counts at a glance, linking into the full
// per-product analytics page (AdminProductAnalytics.jsx) for the
// expandable review sections. Everything here comes from
// GET /api/admin/dashboard (backend/app/routers/admin.py), merged
// with GET /api/products for each product's category/price so the
// review-management list reads as real product details, not just a
// bare name.

import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from "recharts";
import { fetchDashboardSummary } from "../api/adminApi";
import { fetchProducts } from "../api/productsApi";
import StatCard from "../components/StatCard";
import ReviewList from "../components/ReviewList";
import AttentionAlert from "../components/AttentionAlert";
import { formatINR } from "../utils/currency";

export default function AdminDashboard() {
  const [summary, setSummary] = useState(null);
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([fetchDashboardSummary(), fetchProducts()])
      .then(([summaryRes, productsRes]) => {
        setSummary(summaryRes.data);
        setProducts(productsRes.data);
      })
      .catch(() =>
        setError("Couldn't load the dashboard. Make sure you're logged in as an admin.")
      )
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="page-container">
        <div className="loading-row">
          <span className="spinner" />
          Loading dashboard…
        </div>
      </div>
    );
  }
  if (error) return <div className="page-container" style={{ color: "var(--color-negative)" }}>{error}</div>;
  if (!summary) return null;

  const pieData = [
    { name: "Positive", value: summary.positive_percentage },
    { name: "Negative", value: summary.negative_percentage },
  ];
  const PIE_COLORS = ["#2dd4bf", "#f87171"];

  // Merge the dashboard's per-product review counts (products_summary)
  // with the full product catalog (category, price) so the review
  // management list can show real product details alongside counts,
  // without the backend needing to duplicate catalog fields into the
  // analytics response.
  const reviewManagementRows = products.map((product) => {
    const counts = summary.products_summary.find(
      (row) => row.product_id === product.id
    ) || { positive_count: 0, negative_count: 0, total_reviews: 0 };
    return { ...product, ...counts };
  });

  return (
    <div className="page-container fade-in">
      <h1 style={{ fontSize: 26, marginBottom: 24 }}>Admin Dashboard</h1>

      <div className="grid-stats" style={{ marginBottom: 32 }}>
        <StatCard label="Total Products" value={summary.total_products} />
        <StatCard label="Total Reviews" value={summary.total_reviews} />
        <StatCard
          label="Positive Reviews"
          value={`${summary.positive_percentage}%`}
          accentColor="var(--color-positive)"
        />
        <StatCard
          label="Negative Reviews"
          value={`${summary.negative_percentage}%`}
          accentColor="var(--color-negative)"
        />
      </div>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "280px minmax(0, 1fr)",
          gap: 24,
          marginBottom: 32,
        }}
      >
        <div className="card" style={{ padding: 20 }}>
          <h3 style={{ fontSize: 15, marginBottom: 12 }}>Overall sentiment distribution</h3>
          <ResponsiveContainer width="100%" height={180}>
            <PieChart>
              <Pie
                data={pieData}
                dataKey="value"
                nameKey="name"
                innerRadius={45}
                outerRadius={75}
                paddingAngle={3}
              >
                {pieData.map((entry, index) => (
                  <Cell key={entry.name} fill={PIE_COLORS[index]} stroke="none" />
                ))}
              </Pie>
              <Tooltip
                contentStyle={{
                  background: "var(--color-surface-alt)",
                  border: "1px solid var(--color-border)",
                  borderRadius: 8,
                  fontSize: 12,
                }}
              />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className="card" style={{ padding: 20 }}>
          <h3 style={{ fontSize: 15, marginBottom: 12 }}>
            Products needing attention{" "}
            <span className="text-muted mono" style={{ fontSize: 12, fontWeight: 400 }}>
              (&gt;50% negative)
            </span>
          </h3>
          <AttentionAlert products={summary.products_needing_attention} />
        </div>
      </div>

      <div style={{ marginBottom: 32 }}>
        <h3 style={{ fontSize: 15, marginBottom: 12 }}>Recent reviews</h3>
        <ReviewList reviews={summary.recent_reviews} />
      </div>

      <div>
        <h3 style={{ fontSize: 15, marginBottom: 12 }}>Product Review Management</h3>
        <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
          {reviewManagementRows.map((product) => (
            <Link
              key={product.id}
              to={`/admin/products/${product.id}`}
              className="card product-card"
              style={{
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                gap: 16,
                padding: "14px 18px",
              }}
            >
              <div style={{ minWidth: 0 }}>
                <p style={{ margin: 0, fontSize: 14, fontWeight: 500 }}>{product.name}</p>
                <p className="text-muted mono" style={{ margin: "2px 0 0", fontSize: 12 }}>
                  {product.category} · {formatINR(product.price)}
                </p>
              </div>
              <div style={{ display: "flex", gap: 8, flexShrink: 0 }}>
                <span className="badge badge-positive">{product.positive_count} positive</span>
                <span className="badge badge-negative">{product.negative_count} negative</span>
              </div>
            </Link>
          ))}
        </div>
      </div>
    </div>
  );
}
