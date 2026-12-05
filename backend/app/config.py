"""
config.py
=========

PURPOSE
-------
Single source of truth for every configurable value the backend needs
(database URL, JWT secret, model path, allowed CORS origins). Nothing
in the rest of the codebase should hardcode a secret, a file path, or
a URL — it should import `settings` from this file instead.

RESPONSIBILITIES
-----------------
- Read values from environment variables (populated from backend/.env
  during local development, or from real environment variables in a
  deployed environment).
- Provide sane types (e.g. CORS_ORIGINS as a list, not a raw string)
  so callers don't have to parse anything themselves.
- Fail loudly at startup if a required secret is missing, rather than
  failing confusingly later when a token can't be signed.

WHO TALKS TO THIS FILE
------------------------
- app/database.py reads `settings.DATABASE_URL`.
- app/core/security.py reads `settings.JWT_SECRET_KEY` and friends.
- app/ml/sentiment.py reads `settings.MODEL_PATH`.
- app/main.py reads `settings.CORS_ORIGINS` to configure CORS middleware.

WHY PYDANTIC SETTINGS (not just os.environ.get everywhere)
------------------------------------------------------------
`pydantic-settings` gives us typed, validated configuration for free:
if ACCESS_TOKEN_EXPIRE_MINUTES isn't a valid integer in .env, the app
refuses to start with a clear error instead of crashing later with a
confusing TypeError deep inside a JWT library.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- Database ---
    # SQLAlchemy connection string, e.g.
    # postgresql://user:password@localhost:5432/sentilytics
    DATABASE_URL: str

    # --- JWT Authentication ---
    # Secret key used to *sign* tokens. Anyone who has this value could
    # forge valid login tokens, so it must never be committed to git or
    # logged anywhere. Loaded strictly from the environment.
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # --- ML model ---
    # Filesystem path (relative to the backend/ working directory) to
    # the trained joblib pipeline. Kept configurable so the same code
    # works in dev, Docker, or CI without edits.
    MODEL_PATH: str = "model/sentiment_pipeline_v2.joblib"

    # --- CORS ---
    # Raw comma-separated string from .env, e.g. "http://localhost:5173".
    # Exposed as a parsed list via the `cors_origins_list` property below
    # so app/main.py doesn't need to know about the raw format.
    CORS_ORIGINS: str = "http://localhost:5173"

    @property
    def cors_origins_list(self) -> list[str]:
        """Split the comma-separated CORS_ORIGINS env var into a list.

        FastAPI's CORSMiddleware wants a list of allowed origins, not a
        single string, so this is the one place that parsing happens —
        callers just use `settings.cors_origins_list`.
        """
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    # Tell pydantic-settings where to look for a .env file and to be
    # forgiving about extra keys that might exist there (e.g. comments
    # or future variables) without raising validation errors.
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


# Instantiated once at import time. Every other module does
# `from app.config import settings` and gets this same object —
# this is effectively a lightweight singleton, no need for a factory
# since configuration doesn't change while the process is running.
settings = Settings()
