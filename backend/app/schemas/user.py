"""
app/schemas/user.py
=====================

PURPOSE
-------
Defines the safe, public-facing shape of a User to return from the
API. This deliberately excludes `hashed_password` — even though it's
a hash and not a plaintext password, there is never a legitimate
reason for the client to receive it.

WHO TALKS TO THIS FILE
------------------------
- app/routers/auth.py can return UserOut when confirming who's logged
  in (e.g. a "/me" style endpoint).
- app/core/dependencies.py's get_current_user returns a SQLAlchemy
  User object, which FastAPI can serialize through UserOut thanks to
  `from_attributes = True` below.
"""

from pydantic import BaseModel, EmailStr


class UserOut(BaseModel):
    """Public representation of a user — safe to send to the client."""
    id: int
    email: EmailStr
    role: str

    class Config:
        # Allows Pydantic to build this schema directly from a
        # SQLAlchemy model instance (reading attributes off the ORM
        # object) rather than requiring a plain dict — this is what
        # lets a router just `return db_user` and have FastAPI coerce
        # it through this schema automatically.
        from_attributes = True
