// src/components/SentimentBadge.jsx
//
// PURPOSE
// -------
// Small reusable pill showing a review's ML-predicted sentiment and
// confidence. Used on review cards and dashboard "recent reviews"
// lists, so the visual for "positive" vs "negative" is defined once.

export default function SentimentBadge({ sentiment, confidence }) {
  const isPositive = sentiment === "positive";
  const badgeClass = isPositive ? "badge badge-positive" : "badge badge-negative";
  const confidencePct = Math.round(confidence * 100);

  return (
    <span className={badgeClass}>
      {isPositive ? "Positive" : "Negative"} · {confidencePct}%
    </span>
  );
}
