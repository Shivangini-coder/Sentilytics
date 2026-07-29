"""
database.py
============

PURPOSE
-------
Sets up the SQLAlchemy "engine" (the thing that actually knows how to
talk to PostgreSQL) and a session factory that request handlers use to
read/write data. Also defines `Base`, the class every ORM model
(User, Product, Review) inherits from.

RESPONSIBILITIES
-----------------
- Create a single `engine` for the whole application's lifetime.
- Provide `get_db()`, a FastAPI dependency that hands each request its
  own database session and guarantees it's closed afterward — even if
  the request raises an exception.

WHO TALKS TO THIS FILE
------------------------
- app/models/*.py import `Base` to define their tables.
- app/main.py imports `Base` + `engine` to create tables on startup
  (in a real production system you'd use Alembic migrations instead;
  see the note below).
- Every router (auth.py, products.py, reviews.py, admin.py) depends on
  `get_db` to obtain a session via FastAPI's dependency injection:
  `def endpoint(db: Session = Depends(get_db)): ...`

WHY A NEW SESSION PER REQUEST
-------------------------------
SQLAlchemy sessions are NOT thread-safe / request-safe to share across
concurrent requests. Opening one session per request (and closing it
right after) is the standard, safe pattern for a web app — it avoids
one user's half-finished transaction leaking into another's request.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import settings

# The engine manages a pool of actual TCP connections to PostgreSQL.
# `pool_pre_ping=True` makes SQLAlchemy check a connection is still
# alive before handing it out — protects against "server closed the
# connection unexpectedly" errors after long idle periods (common with
# some cloud Postgres providers that kill idle connections).
engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)

# A session "factory" — calling SessionLocal() produces a new Session
# bound to our engine. autocommit=False/autoflush=False are the
# conventional explicit defaults: we want to control exactly when
# writes are flushed/committed (in each router, after a successful
# operation), not have SQLAlchemy guess for us.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Every ORM model class (User, Product, Review) will inherit from this.
# SQLAlchemy uses it to collect metadata about all tables so
# Base.metadata.create_all(engine) knows what tables to create.
Base = declarative_base()


def get_db():
    """FastAPI dependency that yields a database session per-request.

    Why a generator (yield) instead of just `return SessionLocal()`?
    FastAPI's dependency injection specifically supports generator
    dependencies so it can run cleanup code (the `finally` block)
    after the request is done, whether it succeeded or raised an
    exception. This guarantees we never leak an open DB connection.

    Usage in a router:
        @router.get("/products")
        def list_products(db: Session = Depends(get_db)):
            return db.query(Product).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# NOTE ON MIGRATIONS:
# This project uses Base.metadata.create_all() at startup (see
# app/main.py) for simplicity, which is fine for a learning project.
# In a real production codebase you would use Alembic instead, so
# schema changes are versioned and reversible rather than "whatever
# the current model classes say". Good to mention if an interviewer
# asks "how would you handle a schema change here".
