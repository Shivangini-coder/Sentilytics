"""
app/core/word_frequency.py
=============================

PURPOSE
-------
A small, dependency-free helper that turns a list of review texts into
word-frequency counts, shaped for a word cloud component on the
frontend. This is plain text processing — not part of the ML
pipeline — which is why it lives in app/core rather than app/ml: the
sentiment *prediction* comes entirely from the uploaded model, but
*which words show up most often in positive vs. negative reviews* is
just descriptive statistics over text we already have, computed here
so app/routers/admin.py doesn't need to embed this logic inline.

RESPONSIBILITIES
-----------------
- Lowercase and tokenize review text.
- Strip a small set of common English stopwords ("the", "and", "this")
  that would otherwise dominate every word cloud regardless of
  sentiment and add no useful signal.
- Return the top N words as {"text": word, "value": count} dicts —
  a format most word-cloud/Recharts components accept directly.

WHO TALKS TO THIS FILE
------------------------
- app/routers/admin.py calls build_word_frequencies() separately on
  the set of positive-review texts and negative-review texts for a
  product, to build the two word clouds on its analytics page.
"""

import re
from collections import Counter

# A deliberately short, common-sense stopword list — enough to keep
# filler words out of a word cloud without pulling in an entire NLP
# library dependency for what is fundamentally a simple UI feature.
_STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "is", "are", "was", "were",
    "be", "been", "being", "to", "of", "in", "on", "for", "with",
    "this", "that", "these", "those", "it", "its", "i", "my", "we",
    "our", "you", "your", "they", "their", "he", "she", "his", "her",
    "as", "at", "by", "from", "not", "so", "very", "just", "too",
    "if", "than", "then", "there", "which", "would", "could", "will",
    "can", "do", "did", "does", "have", "has", "had", "am", "me",
}

# Matches runs of alphabetic characters — this is our simple
# tokenizer. Numbers and punctuation are dropped entirely, which is
# fine for a word cloud (nobody expects "5" or "!!!" as a cloud word).
_WORD_PATTERN = re.compile(r"[a-zA-Z]+")


def build_word_frequencies(texts: list[str], top_n: int = 20) -> list[dict]:
    """Count the most frequent non-stopword words across a list of texts.

    Parameters
    ----------
    texts : list[str]
        Review texts to analyze — typically all positive (or all
        negative) reviews for one product.
    top_n : int
        How many top words to return.

    Returns
    -------
    list[dict]
        e.g. [{"text": "great", "value": 14}, {"text": "fast", "value": 9}, ...]
        sorted by descending frequency — ready for the frontend's
        word cloud component to render directly.
    """
    counter: Counter[str] = Counter()

    for text in texts:
        words = _WORD_PATTERN.findall(text.lower())
        for word in words:
            if len(word) <= 2 or word in _STOPWORDS:
                # Skip stopwords and very short tokens (e.g. "ok" or
                # "hi" wouldn't add meaningful signal to a sentiment
                # word cloud).
                continue
            counter[word] += 1

    most_common = counter.most_common(top_n)
    return [{"text": word, "value": count} for word, count in most_common]
