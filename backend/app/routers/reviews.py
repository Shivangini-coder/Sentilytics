"""
app/routers/reviews.py
========================

PURPOSE
-------
This is the heart of the ML integration. When a customer submits a
review, this router is what actually calls the uploaded model, and
persists both the review text and the model's prediction.

RESPONSIBILITIES
-----------------
- POST /api/reviews: create a review, running it through the ML
  pipeline first (requires being logged in as any user).
- GET /api/reviews/product/{product_id}: list existing reviews for a
  product detail page (public — anyone can read reviews).

STEP-BY-STEP ML INTEGRATION (this is the flow interviewers will ask
you to narrate)
-----------------------------------------------------------------------
1. React sends { product_id, text } to POST /api/reviews with a JWT.
2. FastAPI + Pydantic validate the body against ReviewCreate — a
   missing product_id or empty text is rejected with a 422 before our
   code even runs.
3. get_current_user (app/core/dependencies.py) resolves the JWT into
   a real User row — an unauthenticated request never reaches here.
4. We confirm the product_id actually exists (a review pointing at a
   nonexistent product would violate the foreign key at the database
   level anyway, but checking first gives a clean 404 instead of a
   500 from a raw IntegrityError).
5. predict_sentiment() (app/ml/sentiment.py) runs the *already
   loaded* model on the review text and returns (label, confidence).
6. We build a Review row with the text, prediction, confidence,
   product_id, user_id, and let the database set created_at.
7. commit() + refresh() persist it and read back the generated id/
   timestamp.
8. We return a ReviewOut — the frontend can immediately show the
   sentiment badge without a second request, and the dashboard's next
   query will already include this new row.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database import get_db
from app.ml.sentiment import predict_sentiment
from app.models.product import Product
from app.models.review import Review, SentimentLabel
from app.models.user import User
from app.schemas.review import ReviewCreate, ReviewOut

router = APIRouter(prefix="/api/reviews", tags=["Reviews"])


@router.post(
    "",
    response_model=ReviewOut,
    status_code=status.HTTP_201_CREATED,
    summary="Submit a review (scored by the ML model)",
    description=(
        "Accepts review text for a product, runs it through the "
        "uploaded sentiment model, stores the prediction alongside "
        "the review, and returns the scored review. Requires a "
        "logged-in user (customer or admin)."
    ),
)
def create_review(
    payload: ReviewCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Step 4: verify the product exists before we bother calling the
    # model — no point scoring text for a review that can't be saved.
    product = db.query(Product).filter(Product.id == payload.product_id).first()
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No product found with id {payload.product_id}.",
        )

    # Step 5: the actual ML call. `label` is "positive" or "negative";
    # `confidence` is the model's predict_proba() value for that label.
    label, confidence = predict_sentiment(payload.text)

    # Step 6: build the row. SentimentLabel(label) converts the plain
    # string ("positive"/"negative") into the matching Enum member so
    # SQLAlchemy stores it as a valid value of the reviews.sentiment
    # column — if predict_sentiment() ever returned something outside
    # {"positive", "negative"}, this line would raise immediately
    # rather than silently writing bad data.
    new_review = Review(
        text=payload.text,
        sentiment=SentimentLabel(label),
        confidence=confidence,
        product_id=product.id,
        user_id=current_user.id,
    )
    db.add(new_review)
    db.commit()
    db.refresh(new_review)

    # Pydantic's response_model=ReviewOut serializes new_review for us;
    # `sentiment` here is a SentimentLabel enum member. Pydantic reads
    # .value off it automatically because ReviewOut declares it as a
    # plain `str` field.
    return new_review


@router.get(
    "/product/{product_id}",
    response_model=list[ReviewOut],
    summary="List reviews for a product",
    description="Returns all reviews for a given product, most recent first, for the product detail page.",
)
def list_reviews_for_product(product_id: int, db: Session = Depends(get_db)):
    return (
        db.query(Review)
        .filter(Review.product_id == product_id)
        .order_by(Review.created_at.desc())
        .all()
    )
