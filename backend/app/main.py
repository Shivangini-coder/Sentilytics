"""
app/main.py
=============

PURPOSE
-------
The single entrypoint that assembles the whole backend: creates the
FastAPI app, configures CORS, ensures the ML model is loaded and
database tables exist at startup, and mounts every router. This file
is intentionally thin — it wires pieces together rather than
containing business logic itself, which is what keeps auth.py,
reviews.py, admin.py etc. independently readable and testable.

RUN WITH
--------
    uvicorn app.main:app --reload --port 8000

HOW EVERYTHING CONNECTS
--------------------------
- app/config.py: settings this file reads (CORS origins).
- app/database.py: engine + Base, used to create tables on startup.
- app/models: imported (via the import below) so their tables are
  registered with Base.metadata before create_all() runs.
- app/ml/sentiment.py: imported during the lifespan startup phase so
  the model is loaded into memory once, before the app starts
  accepting traffic — not lazily on the first review submission.
- app/routers/*: each router is included here under the app.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, engine

# Importing app.models ensures User, Product, and Review are
# registered on Base's metadata (see app/models/__init__.py's
# docstring for why import order matters here) before we call
# create_all() below.
from app import models  # noqa: F401

from app.routers import admin, auth, products, reviews


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Runs once at startup (before the "yield") and once at shutdown
    (after it) — FastAPI's recommended replacement for the older
    @app.on_event("startup") style.

    STARTUP:
    1. Create any database tables that don't exist yet (development
       convenience — see the migrations note in app/database.py for
       why a real production app would use Alembic instead).
    2. Import app.ml.sentiment, which triggers loading the uploaded
       joblib pipeline into memory exactly once, here, before the API
       starts accepting any requests — so the very first review
       submission is just as fast as the thousandth.
    """
    Base.metadata.create_all(bind=engine)

    # The import itself is the side effect we want: app/ml/sentiment.py
    # loads the model at module import time (see that file's
    # docstring). Importing it here, at startup, rather than only
    # inside app/routers/reviews.py, guarantees the model is loaded
    # before the app is considered "ready" — if the model file were
    # missing or corrupted, the app fails fast at startup with a clear
    # error instead of failing on a customer's first review.
    from app.ml import sentiment  # noqa: F401

    yield
    # (No shutdown cleanup needed — the model is just an in-memory
    # object and the DB engine's connection pool is closed
    # automatically by SQLAlchemy when the process exits.)


app = FastAPI(
    title="Sentilytics",
    description=(
        "Sentilytics — the official AI-powered customer review "
        "intelligence platform for Syntexa. Customers browse Syntexa "
        "products and submit reviews; a trained sentiment model scores "
        "each review in real time, powering the Syntexa team's admin "
        "analytics dashboard."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# CORS (Cross-Origin Resource Sharing): by default, browsers block a
# page served from one origin (our React dev server, e.g.
# http://localhost:5173) from calling an API on a different origin
# (this FastAPI server, e.g. http://localhost:8000). This middleware
# explicitly allows the origins listed in CORS_ORIGINS (app/config.py)
# to call this API — without it, every Axios request from the React
# app would be blocked by the browser before it even reached FastAPI.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mounting each router. Every router already defines its own prefix
# (e.g. "/api/auth") and tags, so include_router here needs no extra
# arguments — this is the "thin assembly point" the module docstring
# above refers to.
app.include_router(auth.router)
app.include_router(products.router)
app.include_router(reviews.router)
app.include_router(admin.router)


@app.get("/", tags=["Health"], summary="Health check")
def health_check():
    """Simple liveness endpoint — useful for confirming the API is up
    (and the model loaded successfully) before pointing the frontend
    at it, and for load balancer health checks in a real deployment.
    """
    return {"status": "ok", "service": "Sentilytics backend"}
