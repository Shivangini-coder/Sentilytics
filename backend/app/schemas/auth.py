"""
app/schemas/auth.py
=====================

PURPOSE
-------
Defines the request/response JSON shapes for registration and login.
These are intentionally separate from app/schemas/user.py's "public
user" shape, because a login response needs to include a JWT token
(which UserOut should never expose) and a registration request needs
a plaintext password field (which should never appear in any *output*
schema, ever).

WHO TALKS TO THIS FILE
------------------------
- app/routers/auth.py uses RegisterRequest / LoginRequest to validate
  incoming JSON, and returns a Token on success.
"""

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    """What the client must send to POST /api/auth/register.

    Using EmailStr (not plain str) means Pydantic rejects malformed
    email addresses before the request handler even runs — invalid
    input never reaches our business logic or the database.
    """
    email: EmailStr
    password: str = Field(min_length=8, description="Plaintext password; hashed before storage.")


class LoginRequest(BaseModel):
    """What the client must send to POST /api/auth/login."""
    email: EmailStr
    password: str


class Token(BaseModel):
    """What we return after a successful login or registration.

    `token_type` is always "bearer" — it tells the client (and Swagger
    UI) how to attach the token to future requests:
    `Authorization: Bearer <access_token>`.
    """
    access_token: str
    token_type: str = "bearer"
    role: str
