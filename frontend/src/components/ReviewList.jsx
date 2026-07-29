// src/components/ReviewList.jsx
//
// PURPOSE
// -------
// Renders a list of reviews, each with its pulse bar (colored by
// sentiment), text, and SentimentBadge. Reused across the app:
// ProductDetail's customer-facing review list, AdminDashboard's
// "Recent Reviews" panel, and the two expandable positive/negative
// panels on AdminProductAnalytics.
//
// SEARCH / FILTER / SORT (opt-in via `showControls`)
// -----------------------------------------------------
// Every usage of this component doesn't need the same controls — the
// dashboard's "Recent Reviews" panel is just a fixed newest-10 feed,
// while the customer product page benefits from being able to search
// review text, filter by sentiment, and sort newest/oldest. Rather
// than build a separate component for that, ReviewList accepts
// `showControls` (default false, so existing simple usages are
// unaffected) and, when true, renders a small control bar above the
// list and filters/sorts `reviews` internally before rendering.
// `allowSentimentFilter` additionally hides the sentiment dropdown for
// contexts where the list is already split by sentiment (the admin's
// separate Positive/Negative expandable sections), where a sentiment
// filter would be redundant.

import { useMemo, useState } from "react";
import SentimentBadge from "./SentimentBadge";

function timeAgo(dateString) {
  const date = new Date(dateString);
  const seconds = Math.floor((Date.now() - date.getTime()) / 1000);
  if (seconds < 60) return "just now";
  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) return `${minutes}m ago`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}h ago`;
  const days = Math.floor(hours / 24);
  return `${days}d ago`;
}

export default function ReviewList({
  reviews,
  showControls = false,
  allowSentimentFilter = true,
}) {
  const [search, setSearch] = useState("");
  const [sentimentFilter, setSentimentFilter] = useState("all");
  const [sortOrder, setSortOrder] = useState("newest");

  // Derive the visible list from the raw `reviews` prop rather than
  // storing a separate copy in state — this way the list always
  // reflects the latest `reviews` prop (e.g. right after a new review
  // is submitted) without needing to re-sync two sources of truth.
  const visibleReviews = useMemo(() => {
    let result = reviews;

    if (showControls) {
      if (search.trim()) {
        const query = search.trim().toLowerCase();
        result = result.filter((r) => r.text.toLowerCase().includes(query));
      }
      if (allowSentimentFilter && sentimentFilter !== "all") {
        result = result.filter((r) => r.sentiment === sentimentFilter);
      }
      result = [...result].sort((a, b) => {
        const diff = new Date(b.created_at) - new Date(a.created_at);
        return sortOrder === "newest" ? diff : -diff;
      });
    }

    return result;
  }, [reviews, search, sentimentFilter, sortOrder, showControls, allowSentimentFilter]);

  return (
    <div>
      {showControls && (
        <div className="review-controls">
          <input
            type="text"
            className="input"
            placeholder="Search reviews…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          {allowSentimentFilter && (
            <select
              className="select"
              value={sentimentFilter}
              onChange={(e) => setSentimentFilter(e.target.value)}
            >
              <option value="all">All sentiments</option>
              <option value="positive">Positive only</option>
              <option value="negative">Negative only</option>
            </select>
          )}
          <select
            className="select"
            value={sortOrder}
            onChange={(e) => setSortOrder(e.target.value)}
          >
            <option value="newest">Newest first</option>
            <option value="oldest">Oldest first</option>
          </select>
        </div>
      )}

      {visibleReviews.length === 0 ? (
        <div className="card empty-state">
          {reviews.length === 0
            ? "No reviews yet — be the first to write one."
            : "No reviews match your search/filter."}
        </div>
      ) : (
        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          {visibleReviews.map((review) => {
            const pulseColor =
              review.sentiment === "positive" ? "var(--color-positive)" : "var(--color-negative)";
            return (
              <div
                key={review.id}
                className="card fade-in"
                style={{ display: "flex", gap: 14, padding: "16px 18px" }}
              >
                <span className="pulse-bar" style={{ "--pulse-color": pulseColor }} />
                <div style={{ flex: 1 }}>
                  <div
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      alignItems: "center",
                      marginBottom: 8,
                      gap: 12,
                    }}
                  >
                    <SentimentBadge sentiment={review.sentiment} confidence={review.confidence} />
                    <span className="text-muted mono" style={{ fontSize: 12 }}>
                      {timeAgo(review.created_at)}
                    </span>
                  </div>
                  <p style={{ margin: 0, fontSize: 14, lineHeight: 1.5 }}>{review.text}</p>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
