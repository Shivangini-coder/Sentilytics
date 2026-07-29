// src/components/Collapsible.jsx
//
// PURPOSE
// -------
// A small expand/collapse wrapper used for the "▼ Positive Reviews" /
// "▼ Negative Reviews" sections on AdminProductAnalytics.jsx. Kept as
// a generic, reusable component (title + count + children) rather
// than hardcoding the expand/collapse logic twice on that page.

import { useState } from "react";

export default function Collapsible({ title, count, defaultOpen = false, children }) {
  const [open, setOpen] = useState(defaultOpen);

  return (
    <div className="card" style={{ padding: 20 }}>
      <button
        type="button"
        className="collapsible-header"
        onClick={() => setOpen((prev) => !prev)}
        aria-expanded={open}
      >
        <span>
          {title} <span className="text-muted mono" style={{ fontWeight: 400, fontSize: 13 }}>({count})</span>
        </span>
        <span className={`collapsible-chevron${open ? " open" : ""}`}>▼</span>
      </button>
      {open && <div className="collapsible-body">{children}</div>}
    </div>
  );
}
