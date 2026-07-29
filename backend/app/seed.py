"""
app/seed.py
=============

PURPOSE
-------
A one-time setup script: creates all database tables (if they don't
already exist), inserts one Admin account for the Syntexa team (since
public registration can only ever create Customer accounts — see
app/routers/auth.py), and inserts the Syntexa product catalog so the
app isn't empty on first run.

RUN WITH
--------
    python -m app.seed

(from the backend/ directory, with your virtualenv active and .env
configured — see the root README.md for full setup steps)

WHY THIS EXISTS AS A SEPARATE SCRIPT (not baked into app/main.py)
---------------------------------------------------------------------
Seeding is a one-time, explicit action you run deliberately once per
fresh database — it should never run automatically every time the API
server restarts (that would either silently do nothing on every
restart via the "if empty" check below, or worse, risk duplicate data
if that check were ever removed). Keeping it as its own script makes
that "run me once" intent explicit.

IS THIS SCRIPT SAFE TO RUN TWICE?
-------------------------------------
Yes — it checks whether products/admin already exist before inserting,
so re-running it (e.g. after pulling latest code) won't create
duplicates.
"""

from app.core.security import hash_password
from app.database import Base, SessionLocal, engine
from app.models.product import Product
from app.models.user import User, UserRole

# Ensure tables exist before we try to insert into them — this makes
# `python -m app.seed` runnable as the very first command after
# configuring .env, without a separate "create tables" step.
Base.metadata.create_all(bind=engine)

# Default admin credentials for local development, representing the
# Syntexa team's own login into their Sentilytics dashboard. In a real
# deployment you would never hardcode these — you'd create the admin
# account via a secure one-time setup flow — but for a learning
# project, printing them clearly at the end of this script is more
# useful than a fully "production-correct" secrets flow.
ADMIN_EMAIL = "admin@syntexa.com"
ADMIN_PASSWORD = "SyntexaAdmin@123"

# Syntexa: a fictional premium consumer electronics brand. Every
# product in this catalog belongs to Syntexa — Sentilytics is built as
# a single-tenant platform for exactly one brand's product review
# intelligence, not a multi-brand marketplace (see the project's
# architecture notes in the README for why that's the right shape
# here). Prices are realistic Indian Rupee price points for each
# product category.
SAMPLE_PRODUCTS = [
    {
        "name": "Syntexa X1 Smartphone",
        "description": "6.5-inch AMOLED display, triple camera system, and all-day battery life in a sleek aluminum frame.",
        "price": 24999.00,
        "category": "Smartphones",
        "image_url": "https://placehold.co/600x450/151b26/6c5ce7?text=Syntexa+X1",
    },
    {
        "name": "Syntexa X1 Pro Smartphone",
        "description": "Flagship performance with a 120Hz display, pro-grade camera sensors, and ultra-fast charging.",
        "price": 54999.00,
        "category": "Smartphones",
        "image_url": "https://placehold.co/600x450/151b26/6c5ce7?text=Syntexa+X1+Pro",
    },
    {
        "name": "Syntexa AirBuds Pro",
        "description": "True wireless earbuds with active noise cancellation, spatial audio, and 30-hour total battery life.",
        "price": 8999.00,
        "category": "Audio",
        "image_url": "https://placehold.co/600x450/151b26/2dd4bf?text=AirBuds+Pro",
    },
    {
        "name": "Syntexa Studio Headphones",
        "description": "Over-ear studio headphones with rich bass response and plush memory-foam ear cushions.",
        "price": 12999.00,
        "category": "Audio",
        "image_url": "https://placehold.co/600x450/151b26/2dd4bf?text=Studio+Headphones",
    },
    {
        "name": "Syntexa SmartWatch X",
        "description": "AMOLED smartwatch with heart-rate and SpO2 tracking, GPS, and 10-day battery life.",
        "price": 15999.00,
        "category": "Wearables",
        "image_url": "https://placehold.co/600x450/151b26/fbbf24?text=SmartWatch+X",
    },
    {
        "name": "Syntexa Ultra Tablet",
        "description": "11-inch 2K display tablet with stylus support, ideal for note-taking and creative work.",
        "price": 34999.00,
        "category": "Tablets",
        "image_url": "https://placehold.co/600x450/151b26/6c5ce7?text=Ultra+Tablet",
    },
    {
        "name": "Syntexa Book 14 Laptop",
        "description": "14-inch thin-and-light laptop with all-day battery life, built for everyday productivity.",
        "price": 54999.00,
        "category": "Laptops",
        "image_url": "https://placehold.co/600x450/151b26/6c5ce7?text=Book+14",
    },
    {
        "name": "Syntexa Book Pro Laptop",
        "description": "High-performance laptop with a discrete GPU, tuned for creators and demanding workloads.",
        "price": 89999.00,
        "category": "Laptops",
        "image_url": "https://placehold.co/600x450/151b26/6c5ce7?text=Book+Pro",
    },
    {
        "name": "Syntexa Power Bank 20000mAh",
        "description": "High-capacity 20000mAh power bank with dual fast-charging ports for phones, tablets, and laptops.",
        "price": 2499.00,
        "category": "Accessories",
        "image_url": "https://placehold.co/600x450/151b26/fbbf24?text=Power+Bank",
    },
    {
        "name": "Syntexa GaN Fast Charger",
        "description": "Compact 65W GaN charger that fast-charges a laptop and two phones at once.",
        "price": 1999.00,
        "category": "Accessories",
        "image_url": "https://placehold.co/600x450/151b26/fbbf24?text=GaN+Charger",
    },
    {
        "name": "Syntexa Wireless Charger",
        "description": "15W fast wireless charging pad with a non-slip surface and LED charge indicator.",
        "price": 1499.00,
        "category": "Accessories",
        "image_url": "https://placehold.co/600x450/151b26/fbbf24?text=Wireless+Charger",
    },
    {
        "name": "Syntexa Smart Speaker",
        "description": "Compact smart speaker with rich 360-degree sound and voice assistant support.",
        "price": 4999.00,
        "category": "Smart Home",
        "image_url": "https://placehold.co/600x450/151b26/2dd4bf?text=Smart+Speaker",
    },
    {
        "name": "Syntexa 4K Action Camera",
        "description": "Waterproof 4K action camera with electronic image stabilization for sports and travel.",
        "price": 13999.00,
        "category": "Cameras",
        "image_url": "https://placehold.co/600x450/151b26/2dd4bf?text=4K+Action+Cam",
    },
    {
        "name": "Syntexa Home Security Camera",
        "description": "1080p Wi-Fi security camera with night vision, motion alerts, and two-way audio.",
        "price": 3499.00,
        "category": "Smart Home",
        "image_url": "https://placehold.co/600x450/151b26/2dd4bf?text=Security+Camera",
    },
    {
        "name": "Syntexa Mechanical Keyboard",
        "description": "Hot-swappable mechanical keyboard with per-key RGB lighting and a durable aluminum frame.",
        "price": 5999.00,
        "category": "Accessories",
        "image_url": "https://placehold.co/600x450/151b26/fbbf24?text=Mechanical+Keyboard",
    },
    {
        "name": "Syntexa Wireless Mouse",
        "description": "Ergonomic wireless mouse with silent clicks and a 6-month battery life on a single charge.",
        "price": 1299.00,
        "category": "Accessories",
        "image_url": "https://placehold.co/600x450/151b26/fbbf24?text=Wireless+Mouse",
    },
]


def seed_admin(db):
    """Insert the default Syntexa admin account if it doesn't already exist."""
    existing = db.query(User).filter(User.email == ADMIN_EMAIL).first()
    if existing is not None:
        print(f"Admin account already exists ({ADMIN_EMAIL}) — skipping.")
        return

    admin = User(
        email=ADMIN_EMAIL,
        hashed_password=hash_password(ADMIN_PASSWORD),
        role=UserRole.ADMIN,
    )
    db.add(admin)
    db.commit()
    print(f"Created admin account -> email: {ADMIN_EMAIL}  password: {ADMIN_PASSWORD}")


def seed_products(db):
    """Insert the Syntexa product catalog if products don't already exist."""
    existing_count = db.query(Product).count()
    if existing_count > 0:
        print(f"{existing_count} products already exist — skipping product seed.")
        return

    for product_data in SAMPLE_PRODUCTS:
        db.add(Product(**product_data))
    db.commit()
    print(f"Inserted {len(SAMPLE_PRODUCTS)} Syntexa products.")


def main():
    db = SessionLocal()
    try:
        seed_admin(db)
        seed_products(db)
    finally:
        db.close()

    print("\nSeeding complete. You can now log in as:")
    print(f"  Admin (Syntexa team) -> {ADMIN_EMAIL} / {ADMIN_PASSWORD}")
    print("  Customer              -> register a new account from the Sign Up page.")


if __name__ == "__main__":
    main()
