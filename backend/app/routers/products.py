"""
app/routers/products.py
=========================

PURPOSE
-------
Read-only endpoints for browsing the product catalog. Products are
never created/edited through the API in this project (they're seeded
via app/seed.py), so this router only needs list + detail views.

RESPONSIBILITIES
-----------------
- GET /api/products: list every product, for the product grid page.
- GET /api/products/{product_id}: single product detail, for the
  product page where a customer reads reviews and writes their own.

Both endpoints are public (no auth required) — browsing products
shouldn't require an account, only writing a review should.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.product import Product
from app.schemas.product import ProductOut

router = APIRouter(prefix="/api/products", tags=["Products"])


@router.get(
    "",
    response_model=list[ProductOut],
    summary="List all products",
    description="Returns every product in the catalog, for the product grid/browsing page.",
)
def list_products(db: Session = Depends(get_db)):
    # A simple, unfiltered SELECT * — fine at this catalog size (10-15
    # products). At real e-commerce scale you'd add pagination
    # (limit/offset or keyset pagination) here; worth mentioning if
    # asked "how would you scale this endpoint".
    return db.query(Product).all()


@router.get(
    "/{product_id}",
    response_model=ProductOut,
    summary="Get a single product's details",
    description="Returns one product by id, for the product detail/review page.",
)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if product is None:
        # 404, not a generic 400 — the request was well-formed, the
        # resource just doesn't exist. This distinction is exactly
        # what interviewers mean by "meaningful HTTP status codes".
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No product found with id {product_id}.",
        )
    return product
