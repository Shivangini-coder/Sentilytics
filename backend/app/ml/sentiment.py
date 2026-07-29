"""
app/ml/sentiment.py
=====================

PURPOSE
-------
The ONLY file in this codebase that touches the uploaded
tweeteval_pipeline.joblib model directly. Every other part of the
backend calls the `predict_sentiment()` function defined here and
never imports scikit-learn or joblib itself — that isolation means if
you ever needed to swap how the model is served (e.g. move it behind
a separate microservice), only this one file would change.

RESPONSIBILITIES
-----------------
- Load the joblib pipeline ONCE, when the module is first imported
  (which happens once, at FastAPI startup — see app/main.py's
  lifespan handler, which imports this module early on purpose).
- Expose predict_sentiment(text) -> (label, confidence), translating
  the model's raw output (an integer class + a probability array)
  into the domain vocabulary the rest of the app understands
  ("positive/negative" + a single confidence float).

WHY LOAD ONCE AT STARTUP (not per-request)
---------------------------------------------
The joblib file contains a fitted TfidfVectorizer (which carries a
learned vocabulary — potentially tens of thousands of terms) and a
CalibratedClassifierCV wrapping a LinearSVC. Deserializing that from
disk takes measurable time and memory churn. If we reloaded it on
every incoming review, every single customer review submission would
pay that cost — under load this would make the API meaningfully
slower and heavier on the server for no benefit, since the model
object itself is read-only and perfectly safe to reuse across
requests. Loading once and keeping the object in memory for the
life of the process is the standard pattern for serving a scikit-learn
model behind a web API.

MODEL INTERFACE (confirmed by testing the uploaded file directly)
----------------------------------------------------------------------
- model.classes_ == [0, 1]
- model.predict([text]) returns an array of 0/1 integers
- model.predict_proba([text]) returns an array of shape (n, 2), the
  probability of class 0 and class 1 respectively
- Class 0 = Negative, Class 1 = Positive (verified against clearly
  positive/negative example sentences before wiring this up)

DO NOT retrain, refit, or otherwise modify the model in this file —
it is loaded exactly as uploaded and used purely for inference.
"""

from pathlib import Path

import joblib

from app.config import settings

# Resolve the model path relative to the backend/ directory regardless
# of the working directory the app happens to be started from (e.g.
# `uvicorn app.main:app` from backend/, vs. some other launcher).
# Path(__file__).resolve() -> .../backend/app/ml/sentiment.py
# .parents[2] -> .../backend
_BACKEND_DIR = Path(__file__).resolve().parents[2]
_MODEL_PATH = _BACKEND_DIR / settings.MODEL_PATH

# Loaded exactly once, at import time. Because Python caches module
# imports, every router that does `from app.ml.sentiment import
# predict_sentiment` gets the same already-loaded `_model` object —
# there is no re-loading happening per request.
_model = joblib.load(_MODEL_PATH)

# Maps the model's raw integer classes to the human-readable labels
# stored in the database (see app/models/review.py's SentimentLabel
# enum). Keeping this mapping in one small dict makes the "0 = which
# label?" decision explicit and easy to double-check, rather than
# scattered `if pred == 1` checks around the codebase.
_LABELS = {0: "negative", 1: "positive"}


def predict_sentiment(text: str) -> tuple[str, float]:
    """Run the uploaded model on a single review's text.

    Parameters
    ----------
    text : str
        The raw review text a customer submitted. The model's own
        TfidfVectorizer step handles all necessary preprocessing
        (tokenizing, lowercasing, etc.) — we deliberately pass the
        raw string straight through rather than preprocessing it
        ourselves, since re-implementing preprocessing outside the
        pipeline risks not matching what the vectorizer was fit on.

    Returns
    -------
    (label, confidence) : tuple[str, float]
        label is "positive" or "negative".
        confidence is the model's predicted probability of that label
        (a float between 0 and 1), taken from predict_proba() — this
        is why the pipeline's classifier is a CalibratedClassifierCV
        rather than a bare LinearSVC: calibration is what makes this
        probability meaningful rather than an arbitrary score.

    Called from
    -----------
    app/routers/reviews.py, immediately after validating an incoming
    ReviewCreate request and before saving the Review row to Postgres.
    """
    # scikit-learn pipelines expect an iterable of documents, even for
    # a single prediction — hence the single-element list.
    predicted_class = _model.predict([text])[0]
    probabilities = _model.predict_proba([text])[0]

    label = _LABELS[int(predicted_class)]
    # The confidence we report is the probability of whichever class
    # was actually predicted (not always "probability of positive") —
    # so a confidently-negative review still gets reported as e.g.
    # 0.97 confidence, not 0.03.
    confidence = float(probabilities[int(predicted_class)])

    return label, confidence
