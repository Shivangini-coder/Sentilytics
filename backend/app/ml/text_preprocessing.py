# 🟨 MODIFIED — new cleaning function (replaces clean_tweet); saved as text_preprocessing.py
# =====================================================================
# text_preprocessing.py  —  v2 cleaning used for BOTH training and serving
# =====================================================================
import re
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

lemmatizer = WordNetLemmatizer()

# ---------------------------------------------------------------------
# 1) STOPWORDS: start from NLTK's list but KEEP words that carry sentiment
# ---------------------------------------------------------------------
NEGATIONS = {"no", "not", "nor", "never", "none", "nobody", "nothing", "nowhere",
             "neither", "cannot", "without", "hardly", "barely", "scarcely"}

# intensifiers / contrast words that change the strength or direction of sentiment
KEEP_WORDS = NEGATIONS | {"very", "too", "so", "more", "most", "only", "but",
                          "against", "few", "over", "under", "again", "off",
                          "up", "down", "all", "any", "same", "out"}

STOP_WORDS = set(stopwords.words("english"))
STOP_WORDS = {w for w in STOP_WORDS if w not in KEEP_WORDS and "n't" not in w}
# NLTK also lists the stems left after removing "n't" (didn, wasn, ...) -> keep them out too
STOP_WORDS -= {"ain", "aren", "couldn", "didn", "doesn", "hadn", "hasn", "haven", "isn",
               "mightn", "mustn", "needn", "shan", "shouldn", "wasn", "weren", "won", "wouldn"}

# ---------------------------------------------------------------------
# 2) CONTRACTIONS: "don't" -> "do not" so the negation is a separate word.
#    Also handles the apostrophe-less forms that are very common in tweets ("dont", "cant").
# ---------------------------------------------------------------------
CONTRACTIONS = {
    r"\bwon'?t\b": "will not",  r"\bcan'?t\b": "can not",  r"\bain'?t\b": "is not",
    r"\bshan'?t\b": "shall not", r"n't\b": " not",
    r"\bdont\b": "do not",     r"\bdoesnt\b": "does not", r"\bdidnt\b": "did not",
    r"\bisnt\b": "is not",     r"\barent\b": "are not",   r"\bwasnt\b": "was not",
    r"\bwerent\b": "were not", r"\bhavent\b": "have not", r"\bhasnt\b": "has not",
    r"\bhadnt\b": "had not",   r"\bwouldnt\b": "would not", r"\bshouldnt\b": "should not",
    r"\bcouldnt\b": "could not", r"\bcant\b": "can not",  r"\bwont\b": "will not",
    r"'re\b": " are", r"'ll\b": " will", r"'ve\b": " have", r"'m\b": " am", r"'d\b": " would",
}

# ---------------------------------------------------------------------
# 3) EMOTICONS: map to tokens BEFORE punctuation is removed
# ---------------------------------------------------------------------
EMOTICONS = {
    r"[:;=]-?[)\]dp]|<3|\(:": " emopos ",     # :)  ;)  :D  :P  <3
    r"[:;=]-?[(\[/\\]|:'\(|\):": " emoneg ",  # :(  :/  :'(
}

# words that end the scope of a negation (in addition to punctuation)
SCOPE_BREAKERS = {"but"}


def clean_tweet(text, negation_scope=True):
    """Clean one tweet/review. Returns a space-separated string of tokens."""
    text = str(text)

    # (a) TweetEval stores some characters as literal text like "’" (curly apostrophe).
    #     The old pipeline turned "won’t" into "wonut". Fix them first.
    text = (text.replace("\\u2019", "'").replace("\\u2018", "'")
                .replace("’", "'").replace("‘", "'"))
    text = re.sub(r"\\u[0-9a-fA-F]{4}", " ", text)
    text = text.replace('\\"', '"').replace("&amp;", "&")

    # (b) emoticons -> tokens
    for pattern, token in EMOTICONS.items():
        text = re.sub(pattern, token, text, flags=re.I)

    # (c) same basic cleaning as the original pipeline
    text = text.lower()
    text = re.sub(r"http\S+|www\S+", " ", text)            # URLs
    text = re.sub(r"@\w+", " ", text)                       # @mentions
    text = re.sub(r"#", "", text)                           # keep hashtag text, drop '#'
    text = text.encode("ascii", "ignore").decode("ascii")   # emojis / non-ASCII

    # (d) expand contractions (must happen BEFORE punctuation removal)
    for pattern, repl in CONTRACTIONS.items():
        text = re.sub(pattern, repl, text)

    text = re.sub(r"\d+", " ", text)                        # numbers
    text = re.sub(r"(.)\1{2,}", r"\1\1", text)              # "loooove" -> "loove" (keeps a hint of emphasis)

    # (e) clause-ending punctuation becomes a " . " marker (used as a negation-scope boundary),
    #     every other non-letter character is removed
    text = re.sub(r"[.,!?;:]+", " . ", text)
    text = re.sub(r"[^a-z. ]", " ", text)

    # (f) tokenise -> remove stopwords -> lemmatise -> mark negation scope
    tokens, in_negation = [], False
    for word in text.split():
        if word == ".":                       # end of clause -> stop negating
            in_negation = False
            continue
        if word in SCOPE_BREAKERS:            # "but" also ends the scope ("not great but cheap")
            in_negation = False
            tokens.append(word)
            continue
        if word in STOP_WORDS:
            continue
        word = lemmatizer.lemmatize(word)
        if word in NEGATIONS:
            tokens.append(word)
            in_negation = negation_scope
            continue
        tokens.append("neg_" + word if in_negation else word)

    return " ".join(tokens)


def clean_batch(texts):
    """Cleans a list/Series of texts. Used inside the saved sklearn Pipeline."""
    return [clean_tweet(t) for t in texts]
