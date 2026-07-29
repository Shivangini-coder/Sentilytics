// src/pages/AdminProductAnalytics.jsx
//
// PURPOSE
// -------
// The deep-dive page for one product: pulls everything from
// GET /api/admin/products/{id}/analytics (backend/app/routers/admin.py)
// and renders it as a pie chart (positive vs negative), a sentiment
// trend line chart over time, positive/negative word clouds, average
// confidence, and shows the "needs attention" alert inline if this
// product has crossed the 50% negative threshold. Also renders two
// expandable "▼ Positive Reviews" / "▼ Negative Reviews" sections with
// the full review text for each sentiment (Collapsible.jsx +
// ReviewList's built-in search/sort controls), so an admin can read
// every review without leaving this page.

import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Legend,
} from "recharts";
import { fetchProductAnalytics } from "../api/adminApi";
import WordCloud from "../components/WordCloud";
import StatCard from "../components/StatCard";
import Collapsible from "../components/Collapsible";
import ReviewList from "../components/ReviewList";

const PIE_COLORS = ["#2dd4bf", "#f87171"];

export default function AdminProductAnalytics() {
  const { productId } = useParams();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    setLoading(true);
    fetchProductAnalytics(productId)
      .then((res) => setData(res.data))
      .catch(() => setError("Couldn't load analytics for this product."))
      .finally(() => setLoading(false));
  }, [productId]);

  if (loading) {
    return (
      <div className="page-container">
        <div className="loading-row">
          <span className="spinner" />
          Loading analytics…
        </div>
      </div>
    );
  }
  if (error) return <div className="page-container" style={{ color: "var(--color-negative)" }}>{error}</div>;
  if (!data) return null;

  const pieData = [
    { name: "Positive", value: data.positive_count },
    { name: "Negative", value: data.negative_count },
  ];

  return (
    <div className="page-container fade-in">
      <Link to="/admin" className="text-muted" style={{ fontSize: 13 }}>
        ← Back to dashboard
      </Link>

      <div style={{ display: "flex", alignItems: "center", gap: 14, margin: "12px 0 24px" }}>
        <h1 style={{ fontSize: 24 }}>{data.product_name}</h1>
        {data.needs_attention && (
          <span className="badge badge-attention">Needs attention — majority negative</span>
        )}
      </div>

      <div className="grid-stats" style={{ marginBottom: 28 }}>
        <StatCard label="Total Reviews" value={data.total_reviews} />
        <StatCard
          label="Positive %"
          value={`${data.positive_percentage}%`}
          accentColor="var(--color-positive)"
        />
        <StatCard
          label="Negative %"
          value={`${data.negative_percentage}%`}
          accentColor="var(--color-negative)"
        />
        <StatCard label="Avg. Confidence" value={data.average_confidence.toFixed(2)} />
      </div>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "280px minmax(0, 1fr)",
          gap: 24,
          marginBottom: 28,
        }}
      >
        <div className="card" style={{ padding: 20 }}>
          <h3 style={{ fontSize: 15, marginBottom: 12 }}>Positive vs. negative</h3>
          <ResponsiveContainer width="100%" height={200}>
            <PieChart>
              <Pie
                data={pieData}
                dataKey="value"
                nameKey="name"
                innerRadius={45}
                outerRadius={80}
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
          <h3 style={{ fontSize: 15, marginBottom: 12 }}>Sentiment trend</h3>
          <ResponsiveContainer width="100%" height={200}>
            <LineChart data={data.trend} margin={{ left: -20 }}>
              <CartesianGrid stroke="var(--color-border)" strokeDasharray="3 3" />
              <XAxis dataKey="date" tick={{ fontSize: 11, fill: "#8892a6" }} />
              <YAxis tick={{ fontSize: 11, fill: "#8892a6" }} allowDecimals={false} />
              <Tooltip
                contentStyle={{
                  background: "var(--color-surface-alt)",
                  border: "1px solid var(--color-border)",
                  borderRadius: 8,
                  fontSize: 12,
                }}
              />
              <Legend wrapperStyle={{ fontSize: 12 }} />
              <Line type="monotone" dataKey="positive" stroke="#2dd4bf" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="negative" stroke="#f87171" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 24, marginBottom: 28 }}>
        <div className="card" style={{ padding: 20 }}>
          <h3 style={{ fontSize: 15, marginBottom: 14 }}>Positive word cloud</h3>
          <WordCloud words={data.positive_words} color="var(--color-positive)" />
        </div>
        <div className="card" style={{ padding: 20 }}>
          <h3 style={{ fontSize: 15, marginBottom: 14 }}>Negative word cloud</h3>
          <WordCloud words={data.negative_words} color="var(--color-negative)" />
        </div>
      </div>

      <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
        <Collapsible title="▼ Positive Reviews" count={data.positive_reviews.length}>
          <ReviewList reviews={data.positive_reviews} showControls allowSentimentFilter={false} />
        </Collapsible>
        <Collapsible title="▼ Negative Reviews" count={data.negative_reviews.length}>
          <ReviewList reviews={data.negative_reviews} showControls allowSentimentFilter={false} />
        </Collapsible>
      </div>
    </div>
  );
}
