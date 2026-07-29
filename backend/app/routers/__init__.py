"""
app/routers/__init__.py

Marks app/routers as a Python package. Each file here defines a
FastAPI APIRouter grouping related endpoints (auth, products, reviews,
admin). app/main.py imports each router and mounts it onto the main
FastAPI app with app.include_router(...), which is what makes routers
composable — main.py stays a thin assembly point rather than a file
with every endpoint crammed into it.
"""
