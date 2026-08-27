"""Tests for the synthetic dataset generator."""
from ml.generate_data import CATEGORIES, generate_dataset


def test_generate_dataset_columns_and_size(tmp_path):
    out = tmp_path / "dataset.csv"
    frame = generate_dataset(str(out), per_category=10, seed=3)

    assert out.exists()
    assert list(frame.columns) == ["description", "category", "location", "occurred_at"]
    # Balanced: per_category rows for each category.
    assert len(frame) == 10 * len(CATEGORIES)


def test_generate_dataset_labels_and_content(tmp_path):
    out = tmp_path / "dataset.csv"
    frame = generate_dataset(str(out), per_category=8, seed=5)

    # Every label is one of the known categories, and all are represented.
    assert set(frame["category"].unique()) == set(CATEGORIES)
    # Descriptions are non-empty strings.
    assert frame["description"].str.len().min() > 0


def test_generate_dataset_is_reproducible(tmp_path):
    a = generate_dataset(str(tmp_path / "a.csv"), per_category=6, seed=42)
    b = generate_dataset(str(tmp_path / "b.csv"), per_category=6, seed=42)
    assert a["description"].tolist() == b["description"].tolist()
