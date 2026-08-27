"""scikit-learn pipeline definition.

The model is a single ``Pipeline`` so that the NLP preprocessing (TF-IDF over
our custom tokenizer) and the classifier are persisted and served together as
one object. LogisticRegression is used because it is fast, robust on TF-IDF
features, and -- importantly for this app -- exposes calibrated ``predict_proba``
scores which we surface as the prediction *confidence*.
"""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from ml.preprocess import tokenize


def build_pipeline(min_df=1):
    """Build the TF-IDF + Logistic Regression pipeline.

    Parameters
    ----------
    min_df : int
        Minimum document frequency for a term to be kept in the vocabulary.
        Defaults to 1 so the pipeline also works on the tiny datasets used in
        the test-suite; training on the full dataset can raise this to reduce
        noise.
    """
    return Pipeline(
        steps=[
            (
                "tfidf",
                TfidfVectorizer(
                    tokenizer=tokenize,   # our NLP cleaning + tokenization
                    preprocessor=None,
                    token_pattern=None,   # disabled because a custom tokenizer is used
                    lowercase=False,      # lower-casing already happens in tokenize()
                    ngram_range=(1, 2),   # unigrams + bigrams capture short phrases
                    min_df=min_df,
                    sublinear_tf=True,
                ),
            ),
            (
                "clf",
                LogisticRegression(
                    max_iter=1000,
                    C=10.0,
                    class_weight="balanced",
                ),
            ),
        ]
    )
