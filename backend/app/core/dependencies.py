"""
app/core/dependencies.py
==========================

PURPOSE
-------
Defines FastAPI "dependencies" — reusable pieces of logic that run
before a route handler's body, requested via `Depends(...)` in a
route's function signature. This file provides the two dependencies
almost every protected route needs:

  - get_current_user: "who is making this request?" (any logged-in user)
  - require_admin: "...and are they an admin?" (protects dashboard routes)

WHY DEPENDENCY INJECTION HERE (rather than checking auth manually
in every route)
--------------------------------------------------------------------
Without DI, every single protected endpoint would need to repeat
"pull the Authorization header, decode the JWT, look up the user,
check their role" — copy-pasted, and easy to get subtly wrong in one
place. With DI, a route just declares
`current_user: User = Depends(require_admin)` in its signature and
FastAPI runs all of that for us, rejecting the request with a 401/403
*before* the route body ever executes if auth fails.

WHO TALKS TO THIS FILE
------------------------
- app/routers/reviews.py uses get_current_user (any logged-in
  customer can submit a review).
- app/routers/admin.py uses require_admin (only admins can view
  dashboard analytics).
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.database import get_db
from app.models.user import User

# OAuth2PasswordBearer tells FastAPI (and the Swagger UI) how the
# client is expected to send its token: as an
# `Authorization: Bearer <token>` header. `tokenUrl` just points
# Swagger's "Authorize" button at our login endpoint so you can log in
# directly from the interactive docs — it doesn't add any behavior on
# the server side beyond that.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Resolve the JWT on the request into a real User row.

    Steps:
    1. FastAPI extracts the bearer token from the Authorization header
       (via oauth2_scheme) and hands it to us as `token`.
    2. We decode/verify it with decode_access_token(). If the token is
       missing, malformed, expired, or has a bad signature, this
       raises JWTError, which we turn into a 401.
    3. We look the user up by the id embedded in the token's "sub"
       claim, to get a live User row from the database (not just
       trust whatever the token claims) — this matters if a user is
       ever deleted after their token was issued.

    Any route that depends on this (directly, or transitively through
    require_admin below) is automatically closed to unauthenticated
    requests.
    """
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_access_token(token)
        user_id = payload.get("sub")
        if user_id is None:
            raise credentials_error
    except JWTError:
        raise credentials_error

    user = db.query(User).filter(User.id == int(user_id)).first()
    if user is None:
        raise credentials_error

    return user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Like get_current_user, but additionally enforces the ADMIN role.

    This is a dependency that itself depends on another dependency —
    FastAPI resolves the chain automatically: it first runs
    get_current_user (which handles the "are you logged in at all?"
    check), then this function adds the extra "...and are you an
    admin?" check on top.

    Used to protect every route in app/routers/admin.py. A logged-in
    customer hitting an admin endpoint gets a clear 403 Forbidden
    rather than seeing dashboard data they shouldn't have access to.
    """
    if current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This action requires admin privileges.",
        )
    return current_user
