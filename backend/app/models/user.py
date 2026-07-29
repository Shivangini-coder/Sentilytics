"""
app/models/user.py
====================

PURPOSE
-------
Defines the `users` table: anyone who can log into Sentilytics,
either as a Customer (writes reviews) or an Admin (views the analytics
dashboard). Role-based access control throughout the app is built on
top of the `role` column defined here.

RESPONSIBILITIES
-----------------
- Store login credentials (email + hashed password — never plaintext).
- Store the user's role, which app/core/dependencies.py checks to
  decide whether a request is allowed to hit admin-only endpoints.
- Expose a one-to-many relationship to Review, so we can answer
  "which reviews did this user write?" via ORM traversal instead of a
  manual SQL join.

WHO TALKS TO THIS FILE
------------------------
- app/routers/auth.py creates User rows on registration and reads them
  on login.
- app/core/security.py hashes/verifies the `hashed_password` column.
- app/models/review.py's `Review.author` relationship points back here.
"""

import enum

from sqlalchemy import Column, Integer, String, Enum, DateTime, func
from sqlalchemy.orm import relationship

from app.database import Base


class UserRole(str, enum.Enum):
    """The two roles this platform supports.

    Using a Python Enum (rather than a raw string column) means the
    database itself rejects any value that isn't "customer" or
    "admin" — invalid roles become a schema-level impossibility
    instead of something we'd have to remember to validate everywhere.
    """
    CUSTOMER = "customer"
    ADMIN = "admin"


class User(Base):
    """One row per registered account (customer or admin)."""

    __tablename__ = "users"

    # Primary key. Postgres auto-increments this for us.
    id = Column(Integer, primary_key=True, index=True)

    # Login identifier. `unique=True` makes Postgres enforce no two
    # users can share an email — this is the check that turns a
    # duplicate registration attempt into a clean 400 error instead of
    # silently creating a second account.
    email = Column(String, unique=True, index=True, nullable=False)

    # Never store plaintext passwords. This column holds a bcrypt hash
    # produced by app/core/security.py's hash_password(). Even if the
    # database were ever leaked, an attacker cannot recover the
    # original password from this value (that's the point of bcrypt's
    # one-way, salted hashing).
    hashed_password = Column(String, nullable=False)

    # Which dashboard/permissions this account gets. Defaults every
    # new signup to CUSTOMER — admin accounts are created deliberately
    # (see app/seed.py), never by public self-registration, so a
    # random visitor can't just sign up as an admin.
    role = Column(Enum(UserRole), default=UserRole.CUSTOMER, nullable=False)

    # Bookkeeping timestamp, handy for "member since" displays or
    # debugging — set once by the database itself (server_default),
    # not by application code, so it's always accurate regardless of
    # client clock skew.
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # One User -> many Reviews. `back_populates` keeps both sides of
    # the relationship (User.reviews and Review.author) in sync when
    # you assign one side in Python — SQLAlchemy updates the other
    # side's in-memory state automatically.
    reviews = relationship("Review", back_populates="author")
