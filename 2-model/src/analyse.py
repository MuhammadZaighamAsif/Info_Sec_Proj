"""Describe the saved model's mistakes on VALIDATION data. Run: python -m src.analyse

Prints counts only, so that no dataset URL ends up in a report.
"""
import joblib
import pandas as pd

from src.datasets import TRAINING_SOURCES
from src.train import load_data, split

TRAITS = {
    "has a path": lambda X: X.path_length > 0,
    "has a query": lambda X: X.query_length > 0,
    "has a subdomain": lambda X: X.num_subdomains > 0,
    "not HTTPS": lambda X: X.uses_https == 0,
    "longer than 75 characters": lambda X: X.url_length > 75,
    "has a keyword": lambda X: X.num_keywords > 0,
}


def main():
    bundle = joblib.load("models/model.joblib")
    X, y, groups, source = load_data(TRAINING_SOURCES)
    val = split(X, y, groups)[1]
    X, y, source = X.iloc[val], y[val], source[val]
    flagged = bundle["model"].predict_proba(X[bundle["features"]])[:, 1] >= bundle["high"]
    groups_of_urls = {
        "correct legitimate": (y == 0) & ~flagged,
        "false positive": (y == 0) & flagged,
        "caught phishing": (y == 1) & flagged,
        "missed phishing": (y == 1) & ~flagged,
    }
    table = pd.DataFrame({name: {trait: 100 * check(X)[mask].mean()
                                 for trait, check in TRAITS.items()}
                          for name, mask in groups_of_urls.items()})
    print("\nValidation, High threshold. Share of each group with a trait (%)")
    print(table.round(1).to_string())
    print("\nNumber of URLs in each group, by source")
    print(pd.DataFrame({name: pd.Series(source[mask]).value_counts()
                        for name, mask in groups_of_urls.items()}).fillna(0).astype(int).to_string())

    importances = getattr(bundle["model"], "feature_importances_", None)
    if importances is not None:
        print("\nRandom Forest impurity-based feature importance (training data)")
        print(pd.Series(importances, index=bundle["features"])
              .sort_values(ascending=False).round(3).to_string())


if __name__ == "__main__":
    main()
