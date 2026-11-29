"""Train and compare models. Run: python -m src.train  (add --final once, at the end)"""
import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (confusion_matrix, f1_score, precision_score,
                             recall_score, roc_curve)
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from src.datasets import (EXTERNAL_SOURCE, TRAINING_SOURCES, clean, load_source)
from src.features import HOST_ONLY, extract_features, parse_url, registered_domain

SEED = 42
HIGH_FPR = 0.01
MEDIUM_FPR = 0.05


def featurise(frame):
    """Return features, labels, domain groups and source names for valid URLs."""
    rows, groups, keep = [], [], []
    for position, url in enumerate(frame["url"]):
        try:
            features = extract_features(url)
            host = parse_url(url)[2]
        except ValueError:
            continue
        rows.append(features)
        groups.append(registered_domain(host))
        keep.append(position)
    kept = frame.iloc[keep]
    print(f"Usable URLs: {len(rows)}, skipped as invalid: {len(frame) - len(rows)}")
    return (pd.DataFrame(rows), kept["y"].to_numpy(), np.array(groups),
            kept["source"].to_numpy())


def load_data(sources):
    frame = clean(pd.concat([load_source(name) for name in sources], ignore_index=True))
    # Nothing used in the external test may appear in training, validation or test.
    if Path("data/dataset_B_05_2020.csv").exists():
        external = set(load_source(EXTERNAL_SOURCE)["url"])
        before = len(frame)
        frame = frame[~frame["url"].isin(external)]
        print(f"Removed {before - len(frame)} URLs that are in the external test")
    return featurise(frame)


def select_columns(X, args):
    if args.host_only:
        return X[list(HOST_ONLY)]
    # host_* columns (except host_length) belong only to the host-only experiment.
    X = X.drop(columns=[c for c in HOST_ONLY
                        if c.startswith("host_") and c != "host_length"])
    if args.no_https:
        X = X.drop(columns=["uses_https"])
    if args.no_path:
        X = X.drop(columns=["path_length"])
    return X


def split(X, y, groups):
    first = GroupShuffleSplit(n_splits=1, test_size=0.30, random_state=SEED)
    train, rest = next(first.split(X, y, groups))
    second = GroupShuffleSplit(n_splits=1, test_size=0.50, random_state=SEED)
    val, test = next(second.split(X.iloc[rest], y[rest], groups[rest]))
    return train, rest[val], rest[test]


def threshold_for(y, scores, max_fpr):
    """Lowest threshold whose false-positive rate stays within max_fpr."""
    fpr, _, thresholds = roc_curve(y, scores, drop_intermediate=False)
    value = thresholds[fpr <= max_fpr][-1]
    if not np.isfinite(value):
        raise ValueError(f"No usable threshold keeps false positives within {max_fpr}.")
    return float(value)


def evaluate(y, scores, threshold):
    predicted = (scores >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, predicted, labels=[0, 1]).ravel()
    return {
        "precision": round(float(precision_score(y, predicted, zero_division=0)), 4),
        "recall": round(float(recall_score(y, predicted, zero_division=0)), 4),
        "f1": round(float(f1_score(y, predicted, zero_division=0)), 4),
        "false_positive_rate": round(float(fp / (fp + tn)), 4) if fp + tn else None,
        "confusion_matrix": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
    }


def both_levels(y, scores, high, medium):
    return {"high": evaluate(y, scores, high), "medium": evaluate(y, scores, medium)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sources", nargs="+", default=list(TRAINING_SOURCES),
                        choices=list(TRAINING_SOURCES))
    parser.add_argument("--final", action="store_true",
                        help="also score the test set and the external test")
    parser.add_argument("--no-https", action="store_true")
    parser.add_argument("--no-path", action="store_true")
    parser.add_argument("--host-only", action="store_true",
                        help="use only features of the hostname")
    args = parser.parse_args()
    if args.host_only and (args.no_https or args.no_path):
        parser.error("--host-only cannot be combined with --no-https or --no-path")

    X, y, groups, source = load_data(args.sources)
    X = select_columns(X, args)
    train, val, test = split(X, y, groups)
    split_sizes = {}
    for name, index in (("train", train), ("validation", val), ("test", test)):
        split_sizes[name] = {"rows": len(index),
                             "phishing_share": round(float(y[index].mean()), 4)}
        print(f"{name}: {len(index)} rows, {y[index].mean():.1%} phishing")

    if args.final:
        external_frame = clean(load_source(EXTERNAL_SOURCE))
        ext_X, ext_y, ext_groups, _ = featurise(external_frame)
        ext_X = ext_X[X.columns]
        unseen = ~np.isin(ext_groups, groups[train])

    models = {
        "logistic_regression": make_pipeline(
            StandardScaler(),
            LogisticRegression(max_iter=1000, class_weight="balanced")),
        "random_forest": RandomForestClassifier(
            n_estimators=200, min_samples_leaf=5, class_weight="balanced",
            random_state=SEED, n_jobs=-1),
    }

    report, fitted = {}, {}
    for name, model in models.items():
        model.fit(X.iloc[train], y[train])
        scores = model.predict_proba(X.iloc[val])[:, 1]
        high = threshold_for(y[val], scores, HIGH_FPR)
        medium = threshold_for(y[val], scores, MEDIUM_FPR)
        entry = {"high_threshold": high, "medium_threshold": medium,
                 "validation_high": evaluate(y[val], scores, high),
                 "validation_medium": evaluate(y[val], scores, medium),
                 "validation_by_source": {}}
        for s in args.sources:
            mask = source[val] == s
            entry["validation_by_source"][s] = both_levels(
                y[val][mask], scores[mask], high, medium)
        if args.final:
            test_scores = model.predict_proba(X.iloc[test])[:, 1]
            entry["test_high"] = evaluate(y[test], test_scores, high)
            entry["test_medium"] = evaluate(y[test], test_scores, medium)
            entry["test_by_source"] = {}
            for s in args.sources:
                mask = source[test] == s
                entry["test_by_source"][s] = both_levels(
                    y[test][mask], test_scores[mask], high, medium)
            ext_scores = model.predict_proba(ext_X)[:, 1]
            entry["external_all"] = both_levels(ext_y, ext_scores, high, medium)
            entry["external_unseen_domains"] = both_levels(
                ext_y[unseen], ext_scores[unseen], high, medium)
        report[name] = entry
        fitted[name] = model

    best = max(report, key=lambda n: report[n]["validation_high"]["recall"])
    report["chosen_model"] = best
    report["features"] = list(X.columns)
    report["sources"] = args.sources
    report["split"] = split_sizes
    if args.final:
        report["external_rows"] = {"all": len(ext_y), "unseen_domains": int(unseen.sum())}

    Path("models").mkdir(exist_ok=True)
    Path("reports").mkdir(exist_ok=True)
    joblib.dump({"model": fitted[best], "features": list(X.columns),
                 "high": report[best]["high_threshold"],
                 "medium": report[best]["medium_threshold"]},
                "models/model.joblib", compress=3)
    suffix = ("_final" if args.final else "") + \
             ("_" + "_".join(args.sources) if args.sources != list(TRAINING_SOURCES) else "") + \
             ("_no_https" if args.no_https else "") + \
             ("_no_path" if args.no_path else "") + \
             ("_host_only" if args.host_only else "")
    output = Path(f"reports/v2_metrics{suffix}.json")
    output.write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
    print(f"Chosen model: {best}. Results saved to {output}")


if __name__ == "__main__":
    main()
