"""
app/ml/sentiment.py
=====================

PURPOSE
-------
The ONLY file in this codebase that touches the sentiment model
(sentiment_pipeline_v2.joblib) directly. Every other part of the
backend calls the `predict_sentiment()` function defined here and
never imports scikit-learn or joblib itself — that isolation means if
you ever needed to swap how the model is served (e.g. move it behind
a separate microservice), only this one file would change. Swapping
the v1 model for v2 is an example: no router changed.

RESPONSIBILITIES
-----------------
- Make sure the NLTK data the cleaning step needs (stopwords, WordNet)
  is present, downloading it once if it isn't.
- Make the cleaning module importable under the name the model file
  expects (see "WHY THE sys.modules ALIAS" below).
- Load the joblib pipeline ONCE, when the module is first imported
  (which happens once, at FastAPI startup — see app/main.py's
  lifespan handler, which imports this module early on purpose).
- Expose predict_sentiment(text) -> (label, confidence), translating
  the model's raw output (a probability array) into the domain
  vocabulary the rest of the app understands ("positive/negative" +
  a single confidence float).

THE v2 MODEL (one sklearn Pipeline, trained in the
TweetEval_Sentiment_Pipeline_v2_Negation_Aware notebook)
---------------------------------------------------------------------
    raw review text
      -> clean   FunctionTransformer(text_preprocessing.clean_batch)
                 keeps negations, expands contractions, marks negation
                 scope ("not good" -> "not neg_good"), maps emoticons
      -> model   CalibratedClassifierCV(
                     Pipeline(TF-IDF word 1-2 grams + char 2-5 grams
                              -> LinearSVC(class_weight="balanced")))
      -> predict_proba -> [P(negative), P(positive)]

Because cleaning lives INSIDE the pipeline, training and serving use
byte-for-byte the same preprocessing (no training–serving skew). We
pass the raw review string straight in and never clean it ourselves.

v1 (tweeteval_pipeline.joblib) is kept in backend/model/ for rollback:
point MODEL_PATH back at it in .env and restart.

WHY THE sys.modules ALIAS
---------------------------
joblib/pickle does not store functions' code, only a reference to
them by module + name. The model was saved in a notebook where the
cleaning code was a top-level module called `text_preprocessing`, so
the file literally says "call text_preprocessing.clean_batch". Here
that module lives at app/ml/text_preprocessing.py (its proper place in
the package), so before loading we register it in sys.modules under
the bare name `text_preprocessing`. That way unpickling finds it no
matter which directory the server is started from.

WHY LOAD ONCE AT STARTUP (not per-request)
---------------------------------------------
The pipeline holds fitted TF-IDF vocabularies (word + up to 150k
character n-grams) and five calibrated LinearSVC models — about 18 MB
on disk. Deserializing that on every review would make each request
slow for no benefit, since the model is read-only and safe to reuse
across requests. Loading once and keeping it in memory for the life of
the process is the standard pattern for serving a scikit-learn model.

DO NOT retrain, refit, or otherwise modify the model in this file —
it is loaded exactly as saved and used purely for inference.
"""

import sys
from pathlib import Path

import joblib
import nltk

from app.config import settings

# NLTK data used by text_preprocessing.py: the stopword list, and
# WordNet (+ its multilingual extension) for the lemmatizer. These are
# data files, not pip packages, so they are fetched separately — only
# the first time the server starts on a machine; after that they are
# found locally and nothing is downloaded.
_NLTK_RESOURCES = {
    "stopwords": "corpora/stopwords",
    "wordnet": "corpora/wordnet",
    "omw-1.4": "corpora/omw-1.4",
}


def _ensure_nltk_data() -> None:
    for package, resource_path in _NLTK_RESOURCES.items():
        try:
            nltk.data.find(resource_path)
        except LookupError:
            if not nltk.download(package, quiet=True):
                raise RuntimeError(
                    f"Could not download NLTK data '{package}'. Connect to the "
                    f"internet once, or run: python -m nltk.downloader {package}"
                )


# Must run BEFORE importing text_preprocessing: it reads the stopword
# list at import time.
_ensure_nltk_data()

from app.ml import text_preprocessing  # noqa: E402  (needs NLTK data first)

sys.modules.setdefault("text_preprocessing", text_preprocessing)

# Resolve the model path relative to the backend/ directory regardless
# of the working directory the app happens to be started from.
# Path(__file__).resolve() -> .../backend/app/ml/sentiment.py
# .parents[2] -> .../backend
_BACKEND_DIR = Path(__file__).resolve().parents[2]
_MODEL_PATH = _BACKEND_DIR / settings.MODEL_PATH

# Loaded exactly once, at import time. Because Python caches module
# imports, every router that does `from app.ml.sentiment import
# predict_sentiment` gets the same already-loaded `_model` object.
_model = joblib.load(_MODEL_PATH)

# Maps the model's integer classes to the labels stored in the
# database (see app/models/review.py's SentimentLabel enum).
# Training data: TweetEval with neutral dropped, 0 = Negative,
# 2 -> 1 = Positive.
_LABELS = {0: "negative", 1: "positive"}

# Fail loudly at startup if someone points MODEL_PATH at a model with
# different classes (e.g. a 3-class model with neutral) — better than
# silently mislabelling every review.
if [int(c) for c in _model.classes_] != list(_LABELS):
    raise RuntimeError(
        f"Model at {_MODEL_PATH} has classes {list(_model.classes_)}, "
        f"expected {list(_LABELS)} (0 = negative, 1 = positive)."
    )


def predict_sentiment(text: str) -> tuple[str, float]:
    """Run the model on a single review's text.

    Parameters
    ----------
    text : str
        The raw review text a customer submitted. The pipeline's own
        `clean` step does all preprocessing, so the raw string is
        passed straight through.

    Returns
    -------
    (label, confidence) : tuple[str, float]
        label is "positive" or "negative".
        confidence is the calibrated probability of that label (a float
        between 0.5 and 1). The classifier is wrapped in
        CalibratedClassifierCV (Platt scaling) because a bare LinearSVC
        only gives a distance from the decision boundary, not a
        probability — calibration is what makes "0.92" mean "right
        about 92% of the time".

    Called from
    -----------
    app/routers/reviews.py, immediately after validating an incoming
    ReviewCreate request and before saving the Review row to Postgres.
    """
    # scikit-learn pipelines expect a list of documents, even for one.
    probabilities = _model.predict_proba([text])[0]

    # The predicted class is the more probable one — exactly what
    # CalibratedClassifierCV.predict() does internally, so one
    # predict_proba call gives both the label and its confidence
    # (instead of running the whole pipeline twice).
    predicted_class = int(probabilities.argmax())
    label = _LABELS[predicted_class]
    confidence = float(probabilities[predicted_class])

    return label, confidence


# Warm-up: NLTK's WordNet loads lazily on first use. Doing one
# prediction here, while the server is still starting, means that
# first-load happens once in a single thread instead of during a real
# request (FastAPI runs sync endpoints in a thread pool).
predict_sentiment("warm-up")
