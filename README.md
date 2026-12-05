# Sentilytics 📊

**AI-powered customer review intelligence platform — turning raw product reviews into real-time sentiment analytics.**

Sentilytics is a full-stack web application built for *Syntexa*, a consumer electronics brand, where customers browse products and leave reviews, and every review is scored live by a trained ML sentiment model. Admins get a real-time analytics dashboard: sentiment distribution, per-product trends, word clouds, and automatic flagging of underperforming products.

> 📄 For a deep architectural walkthrough (design decisions, trade-offs, and interview-style Q&A), see [`Project_Readme.md`](./Project_Readme.md).

---

## ✨ Key Features

- 🔐 **JWT-based authentication** with role-based access control (Customer / Admin)
- 📝 **Live review submission** — every review is scored instantly by an ML pipeline on submit
- 📈 **Admin dashboard** — sentiment distribution, per-product trends, word clouds
- 🚩 **Automatic "needs attention" flagging** for products trending majority-negative
- 🔍 **Searchable, sortable, filterable review lists**
- 📱 Fully responsive React frontend

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | React (Vite), React Router, Axios, Recharts |
| **Backend** | FastAPI (Python), Pydantic, SQLAlchemy |
| **Database** | PostgreSQL |
| **Auth** | JWT (bcrypt password hashing) |
| **ML** | scikit-learn — TF-IDF Vectorizer + Calibrated Linear SVM |
| **API Docs** | Auto-generated Swagger UI (via FastAPI) |

---

## 🧠 Machine Learning Pipeline

Reviews are scored **Positive / Negative with a confidence score** by one saved scikit-learn pipeline (`backend/model/sentiment_pipeline_v2.joblib`), trained on TweetEval:

```
Raw review text
  → negation-aware cleaning   (app/ml/text_preprocessing.py)
  → TF-IDF: word 1–2 grams + char 2–5 grams
  → LinearSVC (class_weight="balanced"), calibrated
  → (label, confidence)
```

- **Negation-aware preprocessing (v2).** The v1 model removed NLTK stopwords, a list that includes `not`, `no`, `don't`, `very` and `but`. As a result, *"this product is good"* and *"this product is not good"* both became `product good` and got the same prediction. v2 keeps negations and intensifiers, expands contractions (`don't` → `do not`) and marks negation scope (`not good` → `not neg_good`, until the next punctuation mark or "but"), so the model sees them as different features.
- **Features:** word bigrams capture phrases ("not worth", "love it"), and character n-grams handle slang and typos ("gooood", "luv").
- **CalibratedClassifierCV** wraps the `LinearSVC` to produce real probability estimates (`predict_proba`). A raw linear SVM only outputs a decision score, and calibration is what makes the dashboard's confidence scores and the "50% negative" alert threshold meaningful.
- **Cleaning runs inside the saved pipeline**, so training and serving use exactly the same preprocessing (no training–serving skew).
- The model is **loaded once at server startup** (not per request) and is never retrained inside the app.

| Held-out 20% split | v1 | **v2** |
|---|---|---|
| Accuracy | 0.839 | **0.873** |
| Macro-F1 | 0.803 | **0.845** |
| Negative-class F1 | 0.718 | **0.779** |
| Official TweetEval test set, accuracy | 0.779 | **0.823** |

v1 (`tweeteval_pipeline.joblib`) is kept for rollback: set `MODEL_PATH` back to it and restart.

---

## 🏗️ Architecture

```
Browser (React)
   │  Axios (JWT in Authorization header)
   ▼
FastAPI (backend/app)
   │  SQLAlchemy ORM
   ▼
PostgreSQL (users, products, reviews)

Review submission:
React form → POST /api/reviews → FastAPI validates (Pydantic)
   → ML pipeline scores the text → saved to Postgres
   → dashboard queries refresh with the new data
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.13+
- Node.js + npm
- PostgreSQL

### 1. Clone the repo
```bash
git clone https://github.com/Shivangini-coder/Sentilytics.git
cd sentilytics
```

### 2. Set up the database
```sql
CREATE DATABASE sentilytics;
```

### 3. Configure environment variables
```bash
cp .env.example backend/.env
```
Fill in `backend/.env`:

| Variable | Example |
|---|---|
| `DATABASE_URL` | `postgresql://postgres:yourpassword@localhost:5432/sentilytics` |
| `JWT_SECRET_KEY` | generate with `openssl rand -hex 32` |
| `JWT_ALGORITHM` | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` |
| `MODEL_PATH` | `model/sentiment_pipeline_v2.joblib` |
| `CORS_ORIGINS` | `http://localhost:5173` |

### 4. Run the backend
```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m app.seed            # one-time: creates tables + seed data
uvicorn app.main:app --reload --port 8001
```
API docs available at `http://localhost:8001/docs`. The first start downloads NLTK's stopword list and WordNet data (a few MB), so it needs internet once.

### 5. Run the frontend
```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```
Visit the URL Vite prints (typically `http://localhost:5173`).

### 6. Log in
Use the seeded admin account to view the dashboard:
```
email:    admin@syntexa.com
password: SyntexaAdmin@123
```
Or sign up as a customer to start submitting reviews.

---

## 📂 Project Structure

```
sentilytics/
├── backend/
│   ├── model/                  # trained sentiment pipeline (.joblib)
│   └── app/
│       ├── main.py             # FastAPI app + startup/shutdown
│       ├── models/             # SQLAlchemy ORM tables
│       ├── schemas/            # Pydantic request/response models
│       ├── core/               # security, auth deps, word frequency
│       ├── ml/                 # model loading + inference
│       └── routers/            # auth, products, reviews, admin
└── frontend/
    └── src/
        ├── api/                # Axios API wrappers
        ├── context/             # auth context/provider
        ├── components/          # reusable UI components
        └── pages/                # route-level pages
```

---

## 🔌 API Overview

| Endpoint | Method | Description |
|---|---|---|
| `/api/auth/register` | POST | Create a new account |
| `/api/auth/login` | POST | Log in, receive JWT |
| `/api/products` | GET | List / view product catalog |
| `/api/reviews` | POST | Submit a review (scored live by the ML model) |
| `/api/admin/dashboard` | GET | Aggregate sentiment analytics (admin only) |

Full interactive documentation is available via Swagger at `/docs` once the backend is running.

---

## 🗺️ Roadmap

- [ ] WebSocket/polling for real-time dashboard updates (currently refetches on page load)
- [ ] Pagination for product and review lists at scale
- [ ] Model monitoring: track prediction distribution drift over time
- [ ] Sample-size-aware "needs attention" threshold (currently a flat 50% cutoff)

---

## 📌 Notes

This is a solo learning/portfolio project built to practice full-stack development with a real ML model in production (not a toy demo) — covering auth, role-based access, database design, and serving a trained model behind an API. Actively being extended.

---

## 📧 Contact

Linkedin - https://www.linkedin.com/in/shivangini-gupta-igdtuw/
Github - https://github.com/Shivangini-coder
Email - shivangini2006@gmail.com

Feel free to reach out if you have questions about the project or want to discuss the implementation.