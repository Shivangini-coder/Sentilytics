// src/utils/currency.js
//
// PURPOSE
// -------
// One shared helper for formatting product prices as Indian Rupees,
// so ProductCard.jsx and ProductDetail.jsx don't each hand-roll their
// own "$" string interpolation (which is exactly what the old
// dollar-based formatting did — Sentilytics prices are INR only).
//
// Uses Intl.NumberFormat's built-in "en-IN" locale, which applies the
// Indian digit-grouping convention (e.g. 1,24,999 rather than
// 124,999) and the ₹ symbol automatically — more correct than
// manually prefixing a "₹" onto a plain toFixed() string.

export function formatINR(amount) {
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(amount);
}
