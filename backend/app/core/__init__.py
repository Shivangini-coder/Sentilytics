"""
app/core/__init__.py

Marks app/core as a Python package. This package holds cross-cutting
concerns used by many routers — authentication primitives
(security.py) and FastAPI dependency helpers (dependencies.py) — as
opposed to app/routers/, which holds the actual HTTP endpoint
handlers, or app/models/, which holds database table definitions.
"""
