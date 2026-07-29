"""
app/schemas/__init__.py
=========================

PURPOSE
-------
Marks app/schemas as a Python package. Pydantic schemas (as opposed to
the SQLAlchemy models in app/models/) define what JSON shape the API
accepts as input and returns as output. Keeping them in a separate
package from the ORM models is a deliberate architectural choice: it
keeps "what the database looks like" (models) cleanly separated from
"what the API contract looks like" (schemas), which is important
because they're not always identical — e.g. we never want a schema
that accidentally serializes hashed_password back to the client.
"""
