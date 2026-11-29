import pandas as pd

from src.datasets import clean


def test_clean_drops_duplicates_and_conflicting_labels():
    frame = pd.DataFrame({"url": ["a", "a", "b", "b", "c"], "y": [1, 1, 0, 1, 0]})
    assert list(clean(frame)["url"]) == ["a", "c"]
