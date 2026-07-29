// src/components/WordCloud.jsx
//
// PURPOSE
// -------
// Renders the positive/negative word cloud data returned by
// GET /api/admin/products/{id}/analytics (see backend's
// app/core/word_frequency.py for how those {text, value} pairs are
// computed). Implemented as plain scaled <span> tags rather than
// pulling in a dedicated word-cloud npm package — the data shape is
// simple enough ({text, value}) that a lightweight custom renderer
// keeps the dependency list smaller, and it's easy to restyle to
// match the rest of the theme.

export default function WordCloud({ words, color }) {
  if (!words || words.length === 0) {
    return (
      <p className="text-muted" style={{ fontSize: 13, margin: 0 }}>
        Not enough reviews yet to build a word cloud.
      </p>
    );
  }

  const maxValue = Math.max(...words.map((w) => w.value));
  const minValue = Math.min(...words.map((w) => w.value));
  const range = maxValue - minValue || 1;

  // Map each word's frequency to a font size between 13px and 34px,
  // and to an opacity between 0.55 and 1 so the most frequent words
  // are both bigger AND more vivid — a small extra cue beyond size
  // alone.
  function sizeFor(value) {
    const t = (value - minValue) / range;
    return 13 + t * 21;
  }
  function opacityFor(value) {
    const t = (value - minValue) / range;
    return 0.55 + t * 0.45;
  }

  return (
    <div
      style={{
        display: "flex",
        flexWrap: "wrap",
        gap: "6px 14px",
        alignItems: "baseline",
        lineHeight: 1.3,
      }}
    >
      {words.map((word) => (
        <span
          key={word.text}
          title={`${word.text}: ${word.value} mentions`}
          style={{
            fontFamily: "var(--font-display)",
            fontSize: `${sizeFor(word.value)}px`,
            color,
            opacity: opacityFor(word.value),
            fontWeight: 600,
          }}
        >
          {word.text}
        </span>
      ))}
    </div>
  );
}
