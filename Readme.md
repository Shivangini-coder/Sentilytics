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

Reviews are scored **Positive / Negative with a confidence score** using a trained pipeline:

```
Raw review text → TF-IDF Vectorizer → Calibrated LinearSVC → (label, confidence)
```

- **TF-IDF** converts review text into a sparse bag-of-words representation.
- **CalibratedClassifierCV** wraps a `LinearSVC` to produce genuine probability estimates (`predict_proba`), since a raw linear SVM only outputs a decision score — calibration is what makes the dashboard's confidence scores and the "50% negative" alert threshold meaningful.
- The model is **loaded once at server startup** (not per-request) for efficiency, and is never retrained inside the app — every prediction comes from the exact pipeline uploaded to the project.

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
| `MODEL_PATH` | `model/tweeteval_pipeline.joblib` |
| `CORS_ORIGINS` | `http://localhost:5173` |

### 4. Run the backend
```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m app.seed            # one-time: creates tables + seed data
uvicorn app.main:app --reload --port 8000
```
API docs available at `http://localhost:8000/docs`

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
GitHub - https://github.com/Shivangini-coder
E-mail - shivangini2006@gmail.com

Feel free to reach out if you have questions about the project or want to discuss the implementation.