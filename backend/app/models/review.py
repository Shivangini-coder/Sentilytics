"""
app/models/review.py
======================

PURPOSE
-------
Defines the `reviews` table — the single most important table in this
project, since it stores both the customer's raw text AND the ML
model's prediction for that text. Every chart on the admin dashboard
is ultimately a query over this table.

RESPONSIBILITIES
-----------------
- Store the review text a customer wrote.
- Store what the ML model predicted for that text (label + confidence)
  at the moment it was submitted. We persist the prediction rather
  than re-running the model every time the dashboard loads — this is
  both faster and reflects "what did the model say at review time",
  which is the correct semantics even if the model were later updated.
- Link back to which Product the review is about and which User wrote
  it, via foreign keys.

WHO TALKS TO THIS FILE
------------------------
- app/routers/reviews.py creates rows here after calling the ML model.
- app/routers/admin.py runs aggregate queries (COUNT, AVG, GROUP BY)
  over this table to build every dashboard chart.
"""

import enum

from sqlalchemy import Column, Integer, String, Text, Float, Enum, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship

from app.database import Base


class SentimentLabel(str, enum.Enum):
    """Mirrors the two classes the uploaded model predicts.

    The model's classes_ attribute is [0, 1] where 0 = Negative and
    1 = Positive (confirmed by testing the pipeline directly — see
    app/ml/sentiment.py for where that integer gets translated into
    one of these two labels before it's ever stored).
    """
    POSITIVE = "positive"
    NEGATIVE = "negative"


class Review(Base):
    """One row per customer review, plus the ML prediction for it."""

    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)

    # The actual text the customer wrote. This is what gets fed to
    # the ML model — see app/routers/reviews.py for that call.
    text = Column(Text, nullable=False)

    # --- ML prediction fields ---
    # What the model decided: Positive or Negative. Stored as an Enum
    # (not a raw string) so a typo like "postive" can never make it
    # into the database — Postgres itself rejects invalid values.
    sentiment = Column(Enum(SentimentLabel), nullable=False)

    # How confident the model was in that prediction, as a probability
    # from predict_proba() — a float between 0 and 1. The dashboard's
    # "Average Prediction Confidence" stat is just AVG(confidence)
    # grouped by product.
    confidence = Column(Float, nullable=False)

    # --- Relationships (foreign keys) ---
    # Which product this review is about. nullable=False because a
    # review must always belong to exactly one product in this domain
    # model — there's no such thing as a "general" review.
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    product = relationship("Product", back_populates="reviews")

    # Which user wrote it. Lets us show "your reviews" in a future
    # feature, and satisfies the requirement that every review is
    # attributable to a customer account.
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    author = relationship("User", back_populates="reviews")

    # When the review was submitted. Set by the database
    # (server_default=func.now()) rather than by application code —
    # this is what powers the "Sentiment Trend Line Chart" (reviews
    # grouped by date) and the "Recent Reviews" lists (ORDER BY
    # created_at DESC).
    created_at = Column(DateTime(timezone=True), server_default=func.now())
