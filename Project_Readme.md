# Sentilytics

**Transforming Syntexa Customer Feedback into Actionable Insights.**

Sentilytics is the official AI-powered customer review intelligence
platform for **Syntexa**, a fictional premium consumer electronics
brand. Customers explore Syntexa products, read authentic reviews,
and share their own experiences. The moment a review is submitted, a
trained sentiment analysis model (yours — `sentiment_pipeline_v2.joblib`, the negation-aware v2)
scores it Positive/Negative with a confidence value. The Syntexa team
gets a live analytics dashboard built entirely from that scored data:
overall sentiment distribution, per-product trends, word clouds, full
expandable review lists, and an automatic "needs attention" flag for
any product whose reviews are majority-negative.

This README is written so you can use it as an interview prep sheet —
not just a setup guide. Section 10 at the bottom lists likely
interview questions with pointers to exactly which file answers them.

**Single-brand by design:** Sentilytics is built for exactly one
brand (Syntexa) running its own instance with its own admin team —
not a multi-tenant marketplace where different companies share the
platform and only see their own products. That's why there's one
`products` table with no brand/company scoping, and one Admin role
that can see every product's analytics. If you ever needed multiple
brands each seeing only their own catalog, that's a materially bigger
rewrite (a `Company` table, `products.company_id`, admin accounts
scoped per company, and a `WHERE company_id = ...` filter on every
admin query) — not a small tweak to this codebase.

---

## 1. High-level architecture

```
Browser (React)
   │  Axios (JWT bearer token in Authorization header)
   ▼
FastAPI (backend/app)
   │  SQLAlchemy ORM
   ▼
PostgreSQL  (users, products, reviews)

Review submission path:
React form → POST /api/reviews → FastAPI validates (Pydantic)
   → app/ml/sentiment.py runs the loaded joblib pipeline
   → prediction + confidence + review text saved to Postgres
   → response returned to React → dashboard queries refresh
```

The ML model is loaded **once**, at process startup (see
`app/main.py`'s lifespan handler), and reused for every request. It is
never retrained, refit, or modified — every prediction you see in the
app is produced by exactly the pipeline you uploaded.

## 2. Folder structure

```
reviewpulse-ai/                  (project folder name — unchanged on disk)
├── README.md                  ← you are here
├── .gitignore
├── .env.example                ← copy to backend/.env and fill in
├── backend/
│   ├── requirements.txt
│   ├── model/
│   │   ├── sentiment_pipeline_v2.joblib ← current model (negation-aware v2)
│   │   └── tweeteval_pipeline.joblib    ← v1 model, kept for rollback
│   └── app/
│       ├── main.py             ← FastAPI app, startup/shutdown, routers
│       ├── config.py           ← env-driven settings (Pydantic Settings)
│       ├── database.py         ← SQLAlchemy engine/session setup
│       ├── seed.py             ← inserts the Syntexa admin + product catalog
│       ├── models/             ← SQLAlchemy ORM tables
│       │   ├── user.py
│       │   ├── product.py
│       │   └── review.py
│       ├── schemas/            ← Pydantic request/response shapes
│       │   ├── auth.py
│       │   ├── user.py
│       │   ├── product.py      ← ProductAnalytics now includes full
│       │   │                      positive_reviews / negative_reviews lists
│       │   └── review.py
│       ├── core/
│       │   ├── security.py     ← bcrypt hashing + JWT encode/decode
│       │   ├── dependencies.py ← get_current_user, require_admin
│       │   └── word_frequency.py ← word-cloud frequency counting
│       ├── ml/
│       │   ├── sentiment.py    ← loads joblib once, exposes predict()
│       │   └── text_preprocessing.py ← negation-aware cleaning (runs inside the model)
│       └── routers/
│           ├── auth.py         ← /api/auth/register, /api/auth/login
│           ├── products.py     ← /api/products (list/detail)
│           ├── reviews.py       ← /api/reviews (create/list)
│           └── admin.py         ← /api/admin/* dashboard analytics
│                                   (50% attention threshold, per-product
│                                    review-count summary, full review lists)
└── frontend/
    ├── package.json
    ├── vite.config.js
    ├── index.html
    ├── .env.example          ← copy to frontend/.env
    └── src/
        ├── main.jsx           ← entry point, wraps App in Router + AuthProvider
        ├── App.jsx            ← route definitions ("/" = Landing, "/products" = catalog)
        ├── index.css          ← design tokens, landing page, collapsible sections
        ├── api/                ← axios wrappers, one file per backend router
        │   ├── axiosClient.js  ← shared instance, attaches JWT automatically
        │   ├── authApi.js
        │   ├── productsApi.js
        │   ├── reviewsApi.js
        │   └── adminApi.js
        ├── context/
        │   └── AuthContext.jsx ← login/logout/register + current user state
        ├── utils/
        │   └── currency.js     ← shared ₹ (INR) formatter
        ├── components/
        │   ├── Navbar.jsx
        │   ├── ProductCard.jsx
        │   ├── SentimentBadge.jsx
        │   ├── ReviewForm.jsx      ← hides itself for admins (shows a
        │   │                          "View analytics" CTA instead)
        │   ├── ReviewList.jsx      ← optional search/filter/sort controls
        │   ├── Collapsible.jsx     ← expand/collapse wrapper (admin review panels)
        │   ├── ProtectedRoute.jsx  ← guards admin-only pages
        │   ├── StatCard.jsx
        │   ├── AttentionAlert.jsx
        │   └── WordCloud.jsx
        └── pages/
            ├── Landing.jsx               ← NEW: marketing home page ("/")
            ├── Login.jsx
            ├── Register.jsx
            ├── ProductList.jsx           ← Syntexa product grid ("/products")
            ├── ProductDetail.jsx         ← reviews + review form
            ├── AdminDashboard.jsx        ← stats, pie chart, product review management
            └── AdminProductAnalytics.jsx ← per-product deep dive + expandable reviews
```

## 3. Which PostgreSQL database to create

Create an empty database, e.g.:

```sql
CREATE DATABASE sentilytics;
```

You can name it anything — just make sure the name matches the
`DATABASE_URL` you put in `.env` (step 4).

## 4. Environment variables to set

Copy the template and edit it:

```bash
cp .env.example backend/.env
```

Then edit `backend/.env`:

| Variable | Example | Notes |
|---|---|---|
| `DATABASE_URL` | `postgresql://postgres:yourpassword@localhost:5432/sentilytics` | must match the DB you created in step 3 |
| `JWT_SECRET_KEY` | any long random string | used to sign JWTs — generate with `openssl rand -hex 32` |
| `JWT_ALGORITHM` | `HS256` | leave as-is unless you have a reason to change it |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | how long a login session lasts |
| `MODEL_PATH` | `model/sentiment_pipeline_v2.joblib` | path is relative to `backend/` |
| `CORS_ORIGINS` | `http://localhost:5173` | your React dev server URL |

## 5. Where to place your `.joblib` file

It's already copied to `backend/model/sentiment_pipeline_v2.joblib` in this
generated project. If you move the project elsewhere, keep the file at
that same relative path, or update `MODEL_PATH` in `.env` to point to
wherever you put it.

**Important compatibility note:** your model was pickled with
scikit-learn `1.6.1` — confirmed directly by loading the file and
reading the `InconsistentVersionWarning` scikit-learn raises when a
newer version is installed (every step of the pipeline reports "from
version 1.6.1"). `requirements.txt` pins scikit-learn to that exact
version so `joblib.load()` never hits that mismatch. Don't `pip install
-U scikit-learn` without re-testing predictions afterward.

`numpy` and `scipy` are pinned to newer versions (`2.1.3` / `1.14.1`)
than scikit-learn 1.6.1 shipped alongside, specifically so the project
installs on **Python 3.13**: numpy `1.26.4` and scipy `1.13.1` (the
versions originally pinned here) both predate Python 3.13's release
and have no compatible wheel for it. This is safe: scikit-learn only
declares a *minimum* numpy/scipy version, not an exact one, and
version 1.6.1 fully supports numpy 2.x — the `InconsistentVersionWarning`
mechanism is tied specifically to the scikit-learn version, not
numpy/scipy.

## 6. Install dependencies

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 7. Run the backend

```bash
# from backend/, with venv active and .env filled in
python -m app.seed        # one-time: creates tables + inserts the Syntexa catalog
uvicorn app.main:app --reload --port 8000
```

Open `http://localhost:8000/docs` for interactive Swagger docs — every
endpoint has a summary/description pulled from the router code.

## 8. Install and run the frontend

In a **second terminal** (keep the backend running in the first):

```bash
cd frontend
cp .env.example .env      # defaults to http://localhost:8000 — edit if your backend runs elsewhere
npm install
npm run dev
```

Open the URL Vite prints (typically `http://localhost:5173`). It now
opens on the **Landing page** first — click "Explore Products" to
browse the Syntexa catalog.

Log in as the seeded Syntexa admin to see the dashboard:

```
email:    admin@syntexa.com
password: SyntexaAdmin@123
```

Or click **Sign up** to create a Customer account and start writing
reviews — each one is scored live by your uploaded model and the
admin dashboard updates on its next load.

> **Note on existing sessions:** the frontend's localStorage key names
> changed as part of this rebrand (`reviewpulse_token` →
> `sentilytics_token`, etc.). If you had a session open from before
> this update, you'll need to log in again once — it won't auto-carry
> over, and that's expected, not a bug.

## 9. Complete request flow

```
React (ReviewForm.jsx)
   │  Axios POST /api/reviews  { product_id, text }  + JWT header
   ▼
FastAPI (app/routers/reviews.py)
   │  validates body (Pydantic) → resolves JWT to a User (dependency)
   │  → confirms the product exists
   ▼
ML Model (app/ml/sentiment.py)
   │  runs the already-loaded joblib pipeline on the review text
   │  → returns (label, confidence)
   ▼
PostgreSQL (via SQLAlchemy)
   │  INSERT into reviews: text, sentiment, confidence, product_id, user_id
   ▼
FastAPI response → React
   │  ReviewForm prepends the new review to the visible list instantly
   ▼
Next dashboard load (AdminDashboard.jsx / AdminProductAnalytics.jsx)
   │  GET /api/admin/... re-runs its aggregate SQL queries
   │  → the new review is now included in every stat, chart, and the
   │    expandable Positive/Negative review sections
```

Note one deliberate role restriction in this flow: **Admin accounts
never reach the ReviewForm** at all — `ReviewForm.jsx` checks
`isAdmin` and renders a "View analytics for this product" link
instead, before the form is ever shown. The backend's
`create_review` endpoint doesn't itself block an admin's JWT (any
logged-in user can technically call it) — the restriction here is a
frontend UX choice, not a server-side security boundary. Worth being
upfront about that distinction if asked about it in an interview.

## 10. Common software engineering and machine learning interview questions

Grouped by topic, with the file to (re)read before you answer:

**Backend / API design**
- "Why FastAPI over Flask/Django?" → async support, automatic OpenAPI
  docs from type hints, Pydantic validation built in. See `app/main.py`.
- "How do you structure a FastAPI app for testability?" → routers +
  dependency injection, see `app/core/dependencies.py` and how routers
  in `app/routers/` never construct a DB session themselves.
- "What's dependency injection and where do you use it?" →
  `Depends(get_db)`, `Depends(get_current_user)` — explained inline in
  `app/core/dependencies.py`.

**Auth**
- "How does JWT auth work end-to-end?" → `app/core/security.py`
  (issuing/verifying tokens) + `app/routers/auth.py` (login flow) +
  `app/core/dependencies.py` (protecting routes).
- "Why hash passwords, and why bcrypt specifically?" → salted, slow
  hashing resists brute force / rainbow tables; see comments in
  `app/core/security.py`.
- "How do you implement role-based access control?" → `require_admin`
  dependency, and the `role` column on the `users` table
  (`app/models/user.py`).
- "Where do you store the JWT on the frontend, and what's the
  trade-off?" → `localStorage`, in `AuthContext.jsx` — simple and
  survives page refreshes, but vulnerable to XSS compared to an
  httpOnly cookie; the docstring in that file spells out the trade-off.

**Database / ORM**
- "Explain the relationships in your schema." → `app/models/*.py`:
  one Product → many Reviews, one User → many Reviews.
- "Why SQLAlchemy over raw SQL?" → portability, ORM relationship
  traversal, migration-friendliness — see model docstrings.
- "What does `commit()` vs `refresh()` do?" → explained where used in
  `app/routers/reviews.py`.
- "Why is this single-tenant (one brand) rather than multi-tenant?" →
  see the "Single-brand by design" note at the top of this README —
  a good example of naming an architectural trade-off you made
  deliberately, rather than something you overlooked.

**ML integration (the part interviewers will probe hardest)**
- "How is the ML model served in production?" → loaded once at app
  startup (not per-request) — see `app/ml/sentiment.py` and the
  `lifespan` context manager in `app/main.py`. Explain why loading
  per-request would be wasteful (re-deserializing the TF-IDF vocabulary
  and SVM weights on every review).
- "What's in the pipeline — walk me through it." → `TfidfVectorizer`
  (turns review text into a sparse bag-of-words/TF-IDF vector) feeding a
  `CalibratedClassifierCV` wrapping a `LinearSVC` (calibration is what
  makes `predict_proba` meaningful — a raw `LinearSVC` only gives you a
  decision function, not a probability).
- "Why calibration matters here" → the dashboard's confidence score and
  the 50%-negative alert threshold are only meaningful if `predict_proba`
  outputs are genuinely probability-like, not just monotonic scores.
- "How would you monitor this model in production?" → talk about
  logging prediction distributions over time and alerting on drift —
  the `Products Needing Attention` feature is a simple, concrete version
  of exactly that idea, applied per-product.
- "What's the limitation of the 50% attention threshold?" → it doesn't
  account for sample size — a product with 1 of 1 reviews negative
  (100%) gets flagged just as readily as one with 300 of 500. Mentioned
  directly in `app/routers/admin.py`'s docstring — a good example of
  proactively naming a limitation rather than waiting to be asked.

**Frontend / React**
- "How do you manage auth state across the app?" → React Context
  (`AuthContext.jsx`) + a custom `useAuth()` hook, avoiding prop-drilling
  a user object through every component.
- "How do you protect routes that require login/admin?" →
  `ProtectedRoute.jsx` wraps route elements and redirects with
  `<Navigate>`; explain clearly that this is a UX convenience only —
  the *actual* security boundary is server-side (`require_admin` in
  the backend), since any client-side check can be bypassed by a
  motivated user editing browser state.
- "How does the frontend attach the JWT to requests?" → an Axios
  request interceptor in `axiosClient.js` reads the token from
  `localStorage` and sets the `Authorization` header on every outgoing
  call, so individual API functions never repeat that logic.
- "Why Recharts for the dashboard charts?" → declarative, composable
  React components (`<PieChart>`, `<LineChart>`) that fit naturally
  into JSX rather than an imperative canvas API; used for the sentiment
  pie chart and trend line in `AdminDashboard.jsx` /
  `AdminProductAnalytics.jsx`.
- "How would you avoid refetching the whole dashboard after every
  review?" → currently a fresh `GET /api/admin/dashboard` fetch on
  each page load is simple and correct; a next step would be
  optimistic UI updates or a WebSocket/polling layer for real-time
  updates — worth naming as a deliberate scope cut for this project.
- "How did you implement search/filter/sort on reviews without a new
  library?" → `ReviewList.jsx` derives a filtered/sorted list from the
  `reviews` prop with `useMemo`, gated behind an opt-in `showControls`
  prop so simpler usages (the dashboard's fixed "Recent Reviews" feed)
  aren't affected.

**System design**
- "Walk me through what happens when a customer submits a review." →
  Section 9 of this README, or narrate `app/routers/reviews.py` line by
  line.
- "How would you scale this?" → talk about moving the model behind its
  own inference microservice if it got large, adding a cache for
  dashboard aggregates, read replicas for Postgres under heavy read
  load, and pagination on `GET /api/products` / review lists as data
  grows past what a single unpaginated query comfortably handles.
