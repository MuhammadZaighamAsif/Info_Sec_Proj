import sys
from urllib.parse import urlsplit

import pandas as pd

DATA_PATH = "data/PhiUSIIL_Phishing_URL_Dataset.csv"


def shape_of(url):
    try:
        parts = urlsplit(str(url).strip())
        host = parts.hostname or ""
    except ValueError:
        return None
    return {
        "https": parts.scheme.lower() == "https",
        "www": host.startswith("www."),
        "has_path": parts.path not in ("", "/"),
        "has_query": bool(parts.query),
        "length": len(str(url)),
    }


def main(path=DATA_PATH):
    df = pd.read_csv(path)
    if not {"URL", "label"} <= set(df.columns):
        sys.exit(f"Expected columns URL and label. Found: {list(df.columns)}")

    print("Rows:", len(df))
    print("\nLabels (1 = legitimate, 0 = phishing):")
    print(df["label"].value_counts(dropna=False))
    print("\nMissing URL/label:", int(df[["URL", "label"]].isna().any(axis=1).sum()))
    print("Duplicate URLs:", int(df["URL"].duplicated().sum()))
    conflicts = df.groupby("URL")["label"].nunique()
    print("URLs with both labels:", int((conflicts > 1).sum()))

    df = df.dropna(subset=["URL", "label"])
    shapes = df["URL"].map(shape_of)
    ok = shapes.notna()
    print("Unreadable URLs:", int((~ok).sum()))
    table = pd.DataFrame(shapes[ok].tolist(), index=df.index[ok])
    table["label"] = df.loc[ok, "label"]
    print("\nURL shape by label (share of rows; length is the average):")
    print(table.groupby("label").mean().T.round(3))


if __name__ == "__main__":
    main(*sys.argv[1:])
