"""
app/ml/__init__.py

Marks app/ml as a Python package. sentiment.py loads the
sentiment_pipeline_v2.joblib model and wraps it in a clean
predict_sentiment() function (the only place in the codebase that
imports scikit-learn directly). text_preprocessing.py holds the
negation-aware cleaning step that runs inside that pipeline.
"""
