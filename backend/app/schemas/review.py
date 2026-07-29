"""
app/schemas/review.py
=======================

PURPOSE
-------
Defines the input shape for submitting a review (just product_id +
text — the customer never supplies a sentiment label; that's the
model's job) and the output shape returned after prediction, which
includes the fields the ML pipeline produced.

WHO TALKS TO THIS FILE
------------------------
- app/routers/reviews.py: ReviewCreate validates the incoming POST
  body; ReviewOut is what gets returned (and is also reused as the
  list-item shape for "Recent Reviews" tables on the dashboard).
"""

from datetime import datetime

from pydantic import BaseModel, Field


class ReviewCreate(BaseModel):
    """What the client sends to POST /api/reviews.

    Notice there is no `sentiment` or `confidence` field here — those
    are never client-supplied. They are always produced server-side
    by app/ml/sentiment.py, so a customer cannot spoof a fake positive
    prediction by tampering with the request body.
    """
    product_id: int
    text: str = Field(min_length=1, max_length=2000)


class ReviewOut(BaseModel):
    """What we return after a review is created (or when listing reviews).

    Includes the ML prediction (sentiment + confidence) alongside the
    original text so the frontend can render a review card with a
    sentiment badge without a second API call.
    """
    id: int
    text: str
    sentiment: str
    confidence: float
    product_id: int
    created_at: datetime

    class Config:
        from_attributes = True
