# RAGAS: Risk-Aware Guard Against Scams

RAGAS is a web-based tool, implemented as **PhishGuard**, that checks a URL and estimates how likely it is to be a phishing link. It reads measurable features from the URL itself, passes them to a machine-learning classifier, and shows a risk level together with plain-language warning signs. It never opens the submitted link.

This repository belongs to Group 9. It contains a working local prototype built for an academic project.

> **Warning:** this is an educational demonstration, not a security tool. On an external dataset, the model's High setting wrongly flagged 25.8% of legitimate links and caught only 42% of phishing links.

## Why this project

Phishing links imitate trusted services, use misleading subdomains or unusual characters, and rely on urgency. Blocklists only contain links that someone has already reported, so a newly created phishing URL can slip through. PhishGuard explores what can be judged from the link alone.

## How it works

- The user pastes a URL into a web page.
- The backend validates the input.
- Lexical and structural features are extracted from the URL string.
- A trained classifier gives a score, shown as Low, Medium or High risk.
- Separate fixed rules list warning signs. They don't explain the model's decision.

## Features

- Web interface for submitting a URL and reading the result
- URL features such as length, subdomains, IP address hosts, HTTPS, symbols, punycode and keywords
- Logistic Regression baseline compared with a Random Forest model, split by main domain
- Evaluation with precision, recall, F1-score, confusion matrix and false-positive rate
- Local scan history in SQLite that stores website names, not full links

**Built with:** Python, scikit-learn, Flask, SQLite, HTML, CSS and JavaScript.

## Results (Random Forest, High setting)

| Evaluation | Phishing caught (recall) | Legitimate links wrongly flagged |
|---|---|---|
| Validation (used to choose the model) | 72.2% | 1.0% |
| Held-out test | 59.6% | 2.7% |
| External dataset | 42.0% | 25.8% |

In the PhiUSIIL dataset, every legitimate URL used HTTPS and `www.`, with no path or query. Early scores on it alone were therefore misleading, so a second training dataset was added. Full metrics are in [reports/v2_metrics_final.json](reports/v2_metrics_final.json).

## Setup (PowerShell, tested with Python 3.13)

```powershell
python -m venv .venv          # skip if .venv already exists
.\.venv\Scripts\Activate.ps1
pip install -r requirements-lock.txt
```

## Datasets

Put all three CSV files in `data/`. All are listed as CC BY 4.0, which requires credit. Don't open any URL in them.

| File | Source | Use |
|---|---|---|
| `PhiUSIIL_Phishing_URL_Dataset.csv` | [UCI: PhiUSIIL](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset) (inside the ZIP) | Training and testing |
| `dataset2.csv` | [Mendeley: T. Wangchuk](https://data.mendeley.com/datasets/3jddhy2f6s/1) | Training and testing |
| `dataset_B_05_2020.csv` | [Mendeley: A. Hannousse and S. Yahiouche](https://data.mendeley.com/datasets/c2gw7fy2j4/3) | External test only |

## Commands

```powershell
python -m pytest                            # tests
python -m src.data_check                    # inspect PhiUSIIL
python -m src.train                         # train (all features)
python -m src.train --no-https --no-path    # comparison
python -m src.train --host-only             # comparison
python -m src.train --final                 # test and external test
python -m src.analyse                       # validation error analysis
python -m app.app                           # app at http://127.0.0.1:5000
```

- Models aren't stored in Git, so train before starting the app.
- Each training run replaces `models/model.joblib`.
- `--final` has been run. If you change the data, features, model or thresholds, these test sets can no longer give an unbiased final result.
- Only load model files that your team created.
- Scan history is saved in `data/history.db`.

## Project layout

| Path | Contents |
|---|---|
| `src/` | Features, warning rules, data loading, training, analysis, history |
| `app/` | Web app |
| `tests/` | Automated tests |
| `reports/` | Saved results; `v2_` files are current, `v1_phiusiil_only/` is the first experiment |

## Out of scope

- PhishGuard doesn't open submitted URLs, download website content or collect credentials.
- It doesn't offer real-time protection and doesn't replace browser security tools.
- It doesn't exploit websites or perform penetration testing.

## Limitations

- Predictions are estimates. A link marked High may be safe, and a link marked Low may be dangerous.
- The model relies heavily on HTTPS, which doesn't show whether a site is trustworthy.
- Results depend on dataset quality, collection methods and class balance.
- Phishing tactics change over time.

## Team

- Muhammad Zaigham Asif (23L-3058)
- Muhammad Armgan (23L-3076)
- Abdul Hannan (23L-3106)

Project advisor: Sarah Abid Khan

National University of Computer and Emerging Sciences, Department of Computer Science, Lahore, Pakistan

## Disclaimer

PhishGuard is built for education and defensive use only.
