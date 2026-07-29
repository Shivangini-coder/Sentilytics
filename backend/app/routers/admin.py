"""
app/routers/admin.py
======================

PURPOSE
-------
Every endpoint here is protected by require_admin — only Admin
accounts can see this data. This router turns raw rows in the
`reviews` table into the numbers and chart-ready data structures the
React admin dashboard renders.

RESPONSIBILITIES
-----------------
- GET /api/admin/dashboard: the top-level summary (totals, overall
  positive/negative %, recent reviews, which products need attention).
- GET /api/admin/products/{product_id}/analytics: the deep-dive page
  for one product (pie chart data, trend line data, word clouds,
  average confidence).

BUSINESS LOGIC: "NEEDS ATTENTION"
------------------------------------
A product needs attention when its negative review percentage exceeds
50% — i.e. a genuine majority of its reviews are negative. This
threshold is intentionally simple (no smoothing, no minimum review
count) for this learning project, but it's worth being able to discuss
the limitation out loud: a product with 2 negative reviews out of 3
total (67%) would be flagged even though 3 reviews is not
statistically meaningful. In a real system you'd likely require a
minimum sample size before flagging — a good thing to bring up if an
interviewer pushes on this.

WHO THIS TALKS TO
--------------------
- app/models/review.py, app/models/product.py for the raw data.
- app/core/word_frequency.py for word cloud aggregation.
- app/schemas/product.py's ProductAnalytics for the response shape.
"""

from collections import defaultdict

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.dependencies import require_admin
from app.core.word_frequency import build_word_frequencies
from app.database import get_db
from app.models.product import Product
from app.models.review import Review, SentimentLabel
from app.models.user import User
from app.schemas.product import ProductAnalytics
from app.schemas.review import ReviewOut

router = APIRouter(prefix="/api/admin", tags=["Admin Dashboard"])

# The threshold used across this router to decide whether a product
# is flagged as "needs attention". Defined once, here, so the
# dashboard summary endpoint and the per-product analytics endpoint
# can never disagree about what percentage counts as a problem.
NEGATIVE_ATTENTION_THRESHOLD = 50.0


@router.get(
    "/dashboard",
    summary="Top-level dashboard summary",
    description=(
        "Returns platform-wide totals (products, reviews, overall "
        "positive/negative percentage), the most recent reviews across "
        "all products, and the list of products whose negative review "
        "rate exceeds the attention threshold. Admin-only."
    ),
)
def get_dashboard_summary(
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    total_products = db.query(func.count(Product.id)).scalar()
    total_reviews = db.query(func.count(Review.id)).scalar()

    # A single GROUP BY query gets us counts for both sentiments at
    # once, rather than running two separate COUNT queries — cheaper
    # on the database and simpler to reason about.
    sentiment_counts = dict(
        db.query(Review.sentiment, func.count(Review.id))
        .group_by(Review.sentiment)
        .all()
    )
    positive_count = sentiment_counts.get(SentimentLabel.POSITIVE, 0)
    negative_count = sentiment_counts.get(SentimentLabel.NEGATIVE, 0)

    positive_pct = (positive_count / total_reviews * 100) if total_reviews else 0.0
    negative_pct = (negative_count / total_reviews * 100) if total_reviews else 0.0

    # Most recent reviews across the whole platform, newest first —
    # powers the dashboard's "Recent Reviews" panel. Limited to 10 so
    # the dashboard stays fast regardless of how many reviews exist.
    recent_reviews = (
        db.query(Review).order_by(Review.created_at.desc()).limit(10).all()
    )

    # --- "Products Needing Attention" ---
    # Per-product negative counts and totals in two GROUP BY queries,
    # then combined in Python. Doing this in two focused queries
    # (rather than one large hand-rolled join with conditional
    # aggregation) keeps each query easy to read and reason about,
    # which matters more than shaving a query for a dashboard endpoint
    # of this size.
    totals_per_product = dict(
        db.query(Review.product_id, func.count(Review.id))
        .group_by(Review.product_id)
        .all()
    )
    negatives_per_product = dict(
        db.query(Review.product_id, func.count(Review.id))
        .filter(Review.sentiment == SentimentLabel.NEGATIVE)
        .group_by(Review.product_id)
        .all()
    )

    products_needing_attention = []
    for product_id, total in totals_per_product.items():
        negative = negatives_per_product.get(product_id, 0)
        negative_percentage = (negative / total * 100) if total else 0.0
        if negative_percentage > NEGATIVE_ATTENTION_THRESHOLD:
            product = db.query(Product).filter(Product.id == product_id).first()
            if product is not None:
                products_needing_attention.append(
                    {
                        "product_id": product.id,
                        "product_name": product.name,
                        "negative_percentage": round(negative_percentage, 1),
                        "total_reviews": total,
                    }
                )

    # Worst offenders first — the admin should see the most urgent
    # product at the top of the list.
    products_needing_attention.sort(
        key=lambda item: item["negative_percentage"], reverse=True
    )

    # --- Per-product summary for every product (not just flagged ones) ---
    # Powers the admin's "Product Review Management" list, where each
    # product shows its positive/negative counts at a glance before an
    # admin drills into the full per-product analytics page. Reuses
    # totals_per_product / negatives_per_product computed above rather
    # than running new queries — products with zero reviews still show
    # up here with 0/0 counts via the .get(..., 0) defaults.
    all_products = db.query(Product).order_by(Product.name.asc()).all()
    products_summary = []
    for product in all_products:
        total = totals_per_product.get(product.id, 0)
        negative = negatives_per_product.get(product.id, 0)
        positive = total - negative
        products_summary.append(
            {
                "product_id": product.id,
                "product_name": product.name,
                "total_reviews": total,
                "positive_count": positive,
                "negative_count": negative,
            }
        )

    return {
        "total_products": total_products,
        "total_reviews": total_reviews,
        "positive_percentage": round(positive_pct, 1),
        "negative_percentage": round(negative_pct, 1),
        "recent_reviews": [ReviewOut.model_validate(r) for r in recent_reviews],
        "products_needing_attention": products_needing_attention,
        "products_summary": products_summary,
    }


@router.get(
    "/products/{product_id}/analytics",
    response_model=ProductAnalytics,
    summary="Deep-dive analytics for a single product",
    description=(
        "Returns everything the per-product analytics page needs: "
        "positive/negative counts and percentages, a sentiment trend "
        "over time, positive/negative word clouds, average prediction "
        "confidence, and the full list of positive/negative reviews "
        "for the expandable review sections. Admin-only."
    ),
)
def get_product_analytics(
    product_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No product found with id {product_id}.",
        )

    reviews = (
        db.query(Review)
        .filter(Review.product_id == product_id)
        .order_by(Review.created_at.asc())
        .all()
    )

    total_reviews = len(reviews)
    positive_reviews = [r for r in reviews if r.sentiment == SentimentLabel.POSITIVE]
    negative_reviews = [r for r in reviews if r.sentiment == SentimentLabel.NEGATIVE]

    positive_count = len(positive_reviews)
    negative_count = len(negative_reviews)
    positive_percentage = (positive_count / total_reviews * 100) if total_reviews else 0.0
    negative_percentage = (negative_count / total_reviews * 100) if total_reviews else 0.0
    average_confidence = (
        sum(r.confidence for r in reviews) / total_reviews if total_reviews else 0.0
    )

    # --- Sentiment trend over time ---
    # Group reviews by calendar date (not exact timestamp) and count
    # positive/negative per day, so the frontend can plot a daily
    # trend line rather than one point per individual review.
    trend_buckets: dict[str, dict[str, int]] = defaultdict(
        lambda: {"positive": 0, "negative": 0}
    )
    for review in reviews:
        day_key = review.created_at.strftime("%Y-%m-%d")
        if review.sentiment == SentimentLabel.POSITIVE:
            trend_buckets[day_key]["positive"] += 1
        else:
            trend_buckets[day_key]["negative"] += 1

    trend = [
        {"date": day, "positive": counts["positive"], "negative": counts["negative"]}
        for day, counts in sorted(trend_buckets.items())
    ]

    # --- Word clouds ---
    # Built separately for positive vs. negative reviews so the
    # frontend can show two distinct clouds — e.g. "fast", "great",
    # "reliable" on the positive side vs. "broke", "late", "cheap" on
    # the negative side.
    positive_words = build_word_frequencies([r.text for r in positive_reviews])
    negative_words = build_word_frequencies([r.text for r in negative_reviews])

    # --- Full review lists for the expandable "▼ Positive Reviews" /
    # "▼ Negative Reviews" sections ---
    # `reviews` was fetched oldest-first (ascending) above, so the
    # trend bucketing reads naturally in chronological order; for
    # display we want newest-first, matching every other review list
    # in the app (ReviewList.jsx), so we re-sort each subset here
    # rather than changing the original query order.
    positive_reviews_out = [
        ReviewOut.model_validate(r)
        for r in sorted(positive_reviews, key=lambda r: r.created_at, reverse=True)
    ]
    negative_reviews_out = [
        ReviewOut.model_validate(r)
        for r in sorted(negative_reviews, key=lambda r: r.created_at, reverse=True)
    ]

    return ProductAnalytics(
        product_id=product.id,
        product_name=product.name,
        total_reviews=total_reviews,
        positive_count=positive_count,
        negative_count=negative_count,
        positive_percentage=round(positive_percentage, 1),
        negative_percentage=round(negative_percentage, 1),
        average_confidence=round(average_confidence, 3),
        needs_attention=negative_percentage > NEGATIVE_ATTENTION_THRESHOLD,
        trend=trend,
        positive_words=positive_words,
        negative_words=negative_words,
        positive_reviews=positive_reviews_out,
        negative_reviews=negative_reviews_out,
    )
