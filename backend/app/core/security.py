"""
app/core/security.py
======================

PURPOSE
-------
Everything related to *proving who you are* lives here: hashing and
verifying passwords, and creating/decoding JWT access tokens. Routers
never touch bcrypt or the JWT library directly — they call functions
from this file, so there is exactly one place in the codebase that
knows how authentication is actually implemented.

RESPONSIBILITIES
-----------------
- hash_password / verify_password: bcrypt-based password hashing.
- create_access_token: encodes a JWT containing the user's id, email,
  and role, signed with our secret key.
- decode_access_token: verifies a JWT's signature and expiry, and
  returns its payload (or raises if invalid/expired).

WHO TALKS TO THIS FILE
------------------------
- app/routers/auth.py calls hash_password() on register and
  verify_password() + create_access_token() on login.
- app/core/dependencies.py calls decode_access_token() to figure out
  who is making an authenticated request.

WHY JWT (JSON Web Tokens) HERE
---------------------------------
JWTs are "stateless" credentials: once issued, the server doesn't need
to look anything up in a session table to validate one — it just
verifies the cryptographic signature and reads the claims (user id,
role, expiry) directly out of the token. That's simpler to reason
about and to scale horizontally than server-side session storage, and
it's the standard approach for an API consumed by a separate React
frontend rather than server-rendered pages with cookies.
"""

from datetime import datetime, timedelta, timezone

from jose import jwt, JWTError
from passlib.context import CryptContext

from app.config import settings

# passlib's CryptContext handles the details of bcrypt hashing for us:
# generating a random salt per password, choosing a safe work factor,
# and verifying a plaintext password against a stored hash. We name
# bcrypt explicitly (rather than leaving it to guess) so the hashing
# algorithm used is unambiguous and intentional.
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain_password: str) -> str:
    """Hash a plaintext password for storage.

    Called once, at registration time (app/routers/auth.py). The
    result — not the original password — is what gets saved into
    User.hashed_password. bcrypt automatically salts the hash, so two
    users with the same password get different hashed_password values,
    which defeats precomputed rainbow-table attacks.
    """
    return pwd_context.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Check a login attempt's plaintext password against the stored hash.

    Called on every login attempt (app/routers/auth.py). Returns True
    only if hashing `plain_password` (with the salt embedded in
    `hashed_password`) reproduces `hashed_password` exactly.
    """
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(user_id: int, email: str, role: str) -> str:
    """Issue a signed JWT for a successfully authenticated user.

    The token's payload ("claims") carries just enough information for
    later requests to be authorized without hitting the database:
    - sub: the user id (JWT convention: "subject" of the token)
    - email / role: convenient to have without a DB round-trip
    - exp: expiry timestamp, after which decode_access_token() will
      reject the token even if the signature is valid

    Signed with JWT_SECRET_KEY (app/config.py) using HS256 — anyone
    without that secret cannot produce a token that verifies
    successfully, which is what makes the token trustworthy.
    """
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    payload = {
        "sub": str(user_id),
        "email": email,
        "role": role,
        "exp": expire,
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> dict:
    """Verify and decode a JWT, returning its payload dict.

    Raises jose.JWTError if the signature doesn't match (token was
    tampered with or signed with a different secret) or if the token
    has expired. app/core/dependencies.py catches that error and turns
    it into a clean 401 Unauthorized response — this function itself
    stays a pure "decode or raise" utility with no HTTP concerns.
    """
    return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
