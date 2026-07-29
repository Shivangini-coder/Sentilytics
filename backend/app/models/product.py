"""
app/models/product.py
=======================

PURPOSE
-------
Defines the `products` table: the catalog customers browse. Products
are seeded once (see app/seed.py) rather than hardcoded in React, so
the frontend always reflects whatever is actually in the database.

RESPONSIBILITIES
-----------------
- Store the display data for a product card/page (name, description,
  price, image, category).
- Expose a one-to-many relationship to Review, which is what lets
  app/routers/admin.py compute per-product sentiment analytics with a
  simple ORM query instead of hand-written joins everywhere.

WHO TALKS TO THIS FILE
------------------------
- app/seed.py inserts the 10-15 sample rows.
- app/routers/products.py lists/reads products for the customer UI.
- app/routers/admin.py aggregates Review rows grouped by product to
  build the per-product analytics page and the "needs attention" flag.
"""

from sqlalchemy import Column, Integer, String, Float, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Product(Base):
    """One row per catalog item customers can view and review."""

    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)

    # Shown on product cards and the product detail page.
    name = Column(String, nullable=False)
    description = Column(Text, nullable=False)

    # Stored as a float for simplicity in this learning project. In a
    # real financial system you'd typically use an integer "cents"
    # column or a Numeric/Decimal type to avoid floating-point
    # rounding errors — worth mentioning if an interviewer asks about
    # money handling.
    price = Column(Float, nullable=False)

    # A category label ("Electronics", "Home", etc.) used for simple
    # grouping/filtering on the product listing page.
    category = Column(String, nullable=False)

    # URL to a product image. We store a URL string rather than binary
    # image data in Postgres — keeps the database small and lets the
    # browser cache images independently of API responses.
    image_url = Column(String, nullable=True)

    # One Product -> many Reviews. `cascade="all, delete-orphan"`
    # means if a Product row were ever deleted, its Reviews are
    # deleted too rather than left pointing at a product that no
    # longer exists (which would violate the foreign key otherwise).
    reviews = relationship(
        "Review", back_populates="product", cascade="all, delete-orphan"
    )
