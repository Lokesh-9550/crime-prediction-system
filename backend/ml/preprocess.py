"""NLP preprocessing for incident descriptions.

This is the *natural-language processing* step of the pipeline. It is
intentionally dependency-free (no NLTK / spaCy model downloads) so the whole
project runs fully offline.

The key function, :func:`tokenize`, is plugged directly into scikit-learn's
``TfidfVectorizer`` as its ``tokenizer``. Because of that, the exact same
cleaning and tokenization is applied at **training time** and at **inference
time** -- there is a single source of truth for how text is turned into tokens.

Steps performed:
    1. Lower-casing.
    2. Normalising separators (``/`` and ``-``) to spaces.
    3. Keeping only alphabetic tokens (drops digits, punctuation, symbols).
    4. Removing very short tokens and common English stop-words.
"""
import re

# A compact, offline English stop-word list. Deliberately small: it removes the
# highest-frequency function words without needing an external download.
STOPWORDS = frozenset(
    {
        "the", "a", "an", "and", "or", "but", "if", "while", "of", "at", "by",
        "for", "with", "about", "against", "between", "into", "through",
        "during", "before", "after", "to", "from", "up", "down", "in", "out",
        "on", "off", "over", "under", "again", "then", "once", "here", "there",
        "when", "where", "why", "how", "all", "any", "both", "each", "few",
        "more", "most", "other", "some", "such", "no", "nor", "not", "only",
        "own", "same", "so", "than", "too", "very", "can", "will", "just",
        "is", "are", "was", "were", "be", "been", "being", "have", "has", "had",
        "do", "does", "did", "doing", "would", "should", "could", "this",
        "that", "these", "those", "am", "it", "its", "they", "them", "their",
        "he", "she", "his", "her", "him", "we", "our", "you", "your", "i",
        "as", "who", "whom", "which", "what",
    }
)

# After lower-casing, keep runs of letters only. This drops numbers, punctuation
# and symbols so the vocabulary stays focused on meaningful words.
_TOKEN_RE = re.compile(r"[a-z]+")

# Minimum token length to keep (removes 1-2 letter noise such as "a", "of").
_MIN_TOKEN_LEN = 3


def clean_text(text):
    """Lower-case the text and normalise common separators to spaces."""
    if text is None:
        return ""
    text = str(text).lower()
    text = text.replace("/", " ").replace("-", " ").replace("_", " ")
    return text


def tokenize(text):
    """Clean, tokenize and remove stop-words. Returns a list of tokens.

    This is the callable used as ``TfidfVectorizer(tokenizer=...)``.
    """
    cleaned = clean_text(text)
    tokens = _TOKEN_RE.findall(cleaned)
    return [t for t in tokens if len(t) >= _MIN_TOKEN_LEN and t not in STOPWORDS]


def preprocess(text):
    """Return the cleaned, space-joined token string.

    Handy for tests, debugging and displaying "what the model actually sees".
    """
    return " ".join(tokenize(text))
