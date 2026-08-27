"""Tests for the NLP preprocessing step."""
from ml.preprocess import clean_text, preprocess, tokenize


def test_clean_text_lowercases_and_normalises_separators():
    assert clean_text("Hit-And-Run/Collision") == "hit and run collision"
    assert clean_text(None) == ""


def test_tokenize_removes_stopwords_and_short_tokens():
    tokens = tokenize("The victim's WALLET was stolen at 5th Avenue!!!")
    # Stop-words ("the", "was", "at") and short/numeric tokens are dropped.
    assert "the" not in tokens
    assert "was" not in tokens
    assert "wallet" in tokens
    assert "stolen" in tokens
    # Digits are stripped entirely.
    assert all(token.isalpha() for token in tokens)


def test_preprocess_returns_joined_token_string():
    result = preprocess("Graffiti was spray-painted on the wall.")
    assert isinstance(result, str)
    assert "graffiti" in result.split()
    assert "spray" in result.split()
