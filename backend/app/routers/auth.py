"""
app/routers/auth.py
=====================

PURPOSE
-------
Everything related to creating an account and logging in. This is the
only router unauthenticated users can hit (aside from browsing public
product listings) — every other router requires a valid JWT.

RESPONSIBILITIES
-----------------
- POST /api/auth/register: create a new Customer account.
- POST /api/auth/login: verify credentials, issue a JWT.

WHO THIS TALKS TO
-------------------
- app/core/security.py for password hashing/verification and token
  creation.
- app/models/user.py for the User table.
- app/schemas/auth.py for request/response validation.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.database import get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest, Token

# APIRouter lets us group these two endpoints together and mount them
# under a shared prefix ("/api/auth") from app/main.py, instead of
# repeating the full path on every route here. `tags` controls how
# these endpoints are grouped in the Swagger UI at /docs.
router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=Token,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new customer account",
    description=(
        "Creates a new Customer account (public self-registration is "
        "always a Customer, never an Admin — admin accounts are "
        "created via the seed script) and immediately returns a JWT "
        "so the user doesn't have to log in separately right after "
        "signing up."
    ),
)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    # Why check for an existing email BEFORE inserting: the users
    # table has a unique constraint on email, so a duplicate insert
    # would fail anyway — but catching it here first lets us return a
    # clean, specific 400 error message instead of a raw database
    # IntegrityError leaking through to the client.
    existing_user = db.query(User).filter(User.email == payload.email).first()
    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email already exists.",
        )

    new_user = User(
        email=payload.email,
        hashed_password=hash_password(payload.password),
        # role defaults to CUSTOMER at the model level — not set
        # explicitly here, to make it structurally impossible for a
        # public registration request to grant itself admin access.
    )
    db.add(new_user)
    # commit() writes the INSERT to the database and ends the current
    # transaction. refresh() then re-reads the row back from the
    # database into `new_user`, populating fields Postgres generated
    # for us (the auto-incremented `id`, the `created_at` timestamp) —
    # without refresh(), new_user.id would still be None here.
    db.commit()
    db.refresh(new_user)

    access_token = create_access_token(
        user_id=new_user.id, email=new_user.email, role=new_user.role.value
    )
    return Token(access_token=access_token, role=new_user.role.value)


@router.post(
    "/login",
    response_model=Token,
    summary="Log in with email and password",
    description=(
        "Verifies credentials against the stored bcrypt hash and, on "
        "success, returns a signed JWT the client must attach as "
        "`Authorization: Bearer <token>` on every subsequent "
        "authenticated request."
    ),
)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()

    # Deliberately identical error for "no such user" and "wrong
    # password" — returning a different message for each would let an
    # attacker enumerate which emails are registered just by watching
    # which error comes back.
    invalid_credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Incorrect email or password.",
    )

    if user is None:
        raise invalid_credentials_error

    if not verify_password(payload.password, user.hashed_password):
        raise invalid_credentials_error

    access_token = create_access_token(
        user_id=user.id, email=user.email, role=user.role.value
    )
    return Token(access_token=access_token, role=user.role.value)
