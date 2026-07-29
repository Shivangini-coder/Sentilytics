"""
app/models/__init__.py
=======================

PURPOSE
-------
Re-exports every SQLAlchemy model so other modules can do
`from app.models import User, Product, Review` instead of reaching
into individual files.

WHY THIS MATTERS FOR TABLE CREATION
--------------------------------------
`Base.metadata.create_all(engine)` (called in app/main.py at startup)
only knows about models that have actually been *imported* somewhere
by the time it runs — SQLAlchemy discovers tables via Python import
side effects, not by scanning the filesystem. Importing all three
models here, and importing this package from main.py, guarantees all
three tables get created even if a router only imports one of them.
"""

from app.models.user import User
from app.models.product import Product
from app.models.review import Review

__all__ = ["User", "Product", "Review"]
