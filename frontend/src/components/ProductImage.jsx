// src/components/ProductImage.jsx
//
// PURPOSE
// -------
// Renders a product's image tile. Originally products pointed at an
// external placeholder image service (placehold.co) via
// `product.image_url` — but that meant every product photo depended
// on an external network call succeeding, and if it was blocked
// (corporate firewall, ad-blocker, flaky connection), the customer
// saw a blank colored box with nothing in it, which read as "the
// site has no product images at all."
//
// This component removes that external dependency entirely: it
// generates a branded placeholder graphic **client-side**, as plain
// SVG/CSS — a category icon plus the product name on a gradient
// background using this app's own design tokens. Nothing here is
// fetched over the network, so it can never fail to load.
//
// If `product.image_url` is set AND actually loads, it's shown
// instead (so swapping in real product photography later is just a
// matter of pointing image_url at real image files — no code change
// needed here). If it's missing, or the request fails, the
// onError handler below falls back to the generated graphic
// automatically.
//
// WHO USES THIS
// ----------------
// ProductCard.jsx (grid tiles) and ProductDetail.jsx (product page
// hero image) both render <ProductImage product={product} /> instead
// of a raw <img> tag.

import { useState } from "react";

// One small icon glyph + accent color per Syntexa product category —
// matches the palette already used for sentiment/attention badges
// elsewhere in the app (accent violet, positive teal, attention
// amber), so generated tiles feel consistent with the rest of the UI
// rather than randomly colored.
const CATEGORY_STYLE = {
  Smartphones: { icon: "▯", color: "#6c5ce7" },
  Audio: { icon: "♪", color: "#2dd4bf" },
  Wearables: { icon: "⌚", color: "#fbbf24" },
  Tablets: { icon: "▥", color: "#6c5ce7" },
  Laptops: { icon: "▭", color: "#6c5ce7" },
  Accessories: { icon: "⚙", color: "#fbbf24" },
  "Smart Home": { icon: "⌂", color: "#2dd4bf" },
  Cameras: { icon: "◉", color: "#2dd4bf" },
};
const DEFAULT_STYLE = { icon: "◆", color: "#6c5ce7" };

export default function ProductImage({ product, className }) {
  // Start optimistic: if there's an image_url, try it first. Falls
  // back to the generated graphic on load failure OR if there was
  // never a URL to try in the first place.
  const [imageFailed, setImageFailed] = useState(false);
  const showRealImage = Boolean(product.image_url) && !imageFailed;

  if (showRealImage) {
    return (
      <img
        src={product.image_url}
        alt={product.name}
        className={className}
        style={{ width: "100%", height: "100%", objectFit: "cover" }}
        loading="lazy"
        onError={() => setImageFailed(true)}
      />
    );
  }

  const { icon, color } = CATEGORY_STYLE[product.category] || DEFAULT_STYLE;

  return (
    <div
      className={className}
      style={{
        width: "100%",
        height: "100%",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        gap: 10,
        background: `linear-gradient(160deg, color-mix(in srgb, ${color} 22%, var(--color-surface-alt)) 0%, var(--color-surface-alt) 70%)`,
        padding: 16,
        textAlign: "center",
      }}
    >
      <span style={{ fontSize: 34, color, lineHeight: 1 }}>{icon}</span>
      <span
        className="mono"
        style={{
          fontSize: 12,
          color: "var(--color-text-muted)",
          maxWidth: "90%",
          overflow: "hidden",
          textOverflow: "ellipsis",
          whiteSpace: "nowrap",
        }}
      >
        {product.name}
      </span>
    </div>
  );
}