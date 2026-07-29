"""
app/schemas/product.py
========================

PURPOSE
-------
Defines the JSON shape of a Product as returned by GET /api/products
and GET /api/products/{id}. Products are read-only from the API's
perspective in this project (they're seeded, not created via the UI),
so there's no ProductCreate/ProductUpdate schema — only an output
shape.

WHO TALKS TO THIS FILE
------------------------
- app/routers/products.py returns lists/single instances of ProductOut.
- app/routers/admin.py extends this with extra analytics fields for
  the per-product analytics page (see ProductAnalytics further down).
"""

from pydantic import BaseModel

from app.schemas.review import ReviewOut


class ProductOut(BaseModel):
    """Public representation of a product for browsing/detail pages."""
    id: int
    name: str
    description: str
    price: float
    category: str
    image_url: str | None = None

    class Config:
        from_attributes = True


class ProductAnalytics(BaseModel):
    """Aggregated analytics for a single product's admin page.

    This is a *computed* shape — nothing this specific exists as a
    single database row. app/routers/admin.py builds this by running
    several aggregate queries (COUNT, AVG, GROUP BY sentiment/date)
    against the reviews table and assembling the results into this
    schema before returning it.
    """
    product_id: int
    product_name: str
    total_reviews: int
    positive_count: int
    negative_count: int
    positive_percentage: float
    negative_percentage: float
    average_confidence: float
    needs_attention: bool  # True when negative_percentage > 50
    # List of {"date": "YYYY-MM-DD", "positive": int, "negative": int}
    # dicts powering the sentiment trend line chart.
    trend: list[dict]
    # Most frequent words in positive vs negative reviews, each shaped
    # like {"text": "great", "value": 12} — a format Recharts/word
    # cloud libraries on the frontend can consume directly.
    positive_words: list[dict]
    negative_words: list[dict]
    # Full review lists (not just counts), split by sentiment — power
    # the "▼ Positive Reviews" / "▼ Negative Reviews" expandable
    # sections on the admin product analytics page, so an admin can
    # read every individual review, not just the aggregate numbers.
    positive_reviews: list[ReviewOut]
    negative_reviews: list[ReviewOut]
