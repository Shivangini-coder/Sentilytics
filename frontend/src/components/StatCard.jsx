// src/components/StatCard.jsx
//
// PURPOSE
// -------
// One tile in the dashboard's top stat row (Total Products, Total
// Reviews, Positive %, Negative %). A big display-font number with a
// small label — deliberately simple since these four numbers are the
// "at a glance" layer above the charts, not something to over-design.

export default function StatCard({ label, value, accentColor }) {
  return (
    <div className="card" style={{ display: "flex", gap: 12, padding: "18px 20px" }}>
      <span className="pulse-bar" style={{ "--pulse-color": accentColor || "var(--color-accent)" }} />
      <div>
        <p className="text-muted" style={{ margin: "0 0 6px", fontSize: 12, textTransform: "uppercase", letterSpacing: "0.03em" }}>
          {label}
        </p>
        <p style={{ margin: 0, fontFamily: "var(--font-display)", fontSize: 28, fontWeight: 600 }}>
          {value}
        </p>
      </div>
    </div>
  );
}
