"""Dataset sources. Every loader returns columns url, y (1 = phishing) and source."""
import pandas as pd

SOURCES = {
    # name: (file, url column, label column, original value -> our label)
    "phiusiil": ("data/PhiUSIIL_Phishing_URL_Dataset.csv", "URL", "label", {0: 1, 1: 0}),
    # Wangchuk (2026). The listing gives no label meaning. It was inferred from the
    # counts: value 0 has exactly the 94,919 rows listed as legitimate.
    "commoncrawl": ("data/dataset2.csv", "URL", "Label", {0: 0, 1: 1}),
    # Hannousse and Yahiouche (2021). Kept only as an external test.
    "external": ("data/dataset_B_05_2020.csv", "url", "status",
                 {"legitimate": 0, "phishing": 1}),
}

TRAINING_SOURCES = ("phiusiil", "commoncrawl")
EXTERNAL_SOURCE = "external"


def load_source(name):
    path, url_column, label_column, mapping = SOURCES[name]
    raw = pd.read_csv(path, usecols=[url_column, label_column]).dropna()
    y = raw[label_column].map(mapping)
    if y.isna().any():
        raise ValueError(f"{name}: unexpected label values in {path}")
    return pd.DataFrame({"url": raw[url_column].astype(str).str.strip(),
                         "y": y.astype(int), "source": name})


def clean(frame):
    """Drop URLs that have both labels, then drop duplicate URLs."""
    both = frame.groupby("url")["y"].nunique()
    frame = frame[~frame["url"].isin(both[both > 1].index)]
    return frame.drop_duplicates("url").reset_index(drop=True)
