// src/pages/Landing.jsx
//
// PURPOSE
// -------
// The new home page ("/"). Sentilytics now opens on a marketing-style
// landing page rather than jumping straight into the product grid —
// the product grid moved to "/products" (see App.jsx and
// Navbar.jsx). Purely static/presentational: no data fetching, no
// auth checks — every visitor (guest or logged in) sees the same
// page, and the CTA buttons route them into the app.

import { Link } from "react-router-dom";

const FEATURES = [
  {
    icon: "◈",
    color: "var(--color-accent)",
    title: "Sentiment Analysis",
    description:
      "Automatically classify customer reviews as Positive or Negative using Machine Learning and Natural Language Processing.",
  },
  {
    icon: "▤",
    color: "var(--color-positive)",
    title: "Customer Review Analytics",
    description:
      "Monitor customer feedback, sentiment distribution, and review trends, and identify products that need attention.",
  },
  {
    icon: "◎",
    color: "var(--color-attention)",
    title: "Product Insights",
    description:
      "Help the Syntexa team understand customer opinions and improve product quality through data-driven insights.",
  },
];

export default function Landing() {
  return (
    <div>
      <section className="landing-hero">
        <span className="landing-eyebrow">
          <span
            className="pulse-bar"
            style={{ "--pulse-color": "var(--color-accent)", height: 12, width: 3 }}
          />
          AI-powered review intelligence for Syntexa
        </span>
        <h1 className="landing-title">
          Transforming Syntexa Customer Feedback into Actionable Insights.
        </h1>
        <p className="landing-subtitle">
          Sentilytics is the official AI-powered customer review intelligence
          platform for Syntexa. Customers can explore Syntexa products, read
          authentic reviews, and share their experiences, while the Syntexa
          team leverages Machine Learning and Natural Language Processing to
          analyze customer sentiment, monitor product performance, and
          identify opportunities for continuous improvement.
        </p>
        <div className="landing-cta-row">
          <Link to="/products" className="btn btn-primary" style={{ padding: "12px 22px" }}>
            Explore Products
          </Link>
          <Link to="/login" className="btn btn-ghost" style={{ padding: "12px 22px" }}>
            Login
          </Link>
          <Link to="/register" className="btn btn-ghost" style={{ padding: "12px 22px" }}>
            Sign Up
          </Link>
        </div>
      </section>

      <section className="landing-features">
        <div className="landing-features-heading">
          <h2>Why Sentilytics?</h2>
          <p className="text-muted" style={{ fontSize: 14, margin: 0 }}>
            Built on real Machine Learning — every score comes from a trained
            NLP model, not a guess.
          </p>
        </div>
        <div className="feature-grid">
          {FEATURES.map((feature) => (
            <div key={feature.title} className="card feature-card">
              <div
                className="feature-icon"
                style={{ background: `color-mix(in srgb, ${feature.color} 16%, transparent)`, color: feature.color }}
              >
                {feature.icon}
              </div>
              <h3 style={{ fontSize: 16 }}>{feature.title}</h3>
              <p className="text-muted" style={{ fontSize: 13, lineHeight: 1.6, margin: 0 }}>
                {feature.description}
              </p>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
