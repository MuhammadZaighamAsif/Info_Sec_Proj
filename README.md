# RAGAS: Risk-Aware Guard Against Scams

RAGAS is a proposed web-based tool, implemented as **PhishGuard**, that checks a URL and tells the user how likely it is to be a phishing link. It reads measurable features from the URL itself, passes them to a machine-learning classifier, and shows a risk level together with plain-language reasons for the warning.

This repository belongs to Group 9 and is currently at the **project proposal stage** (FYP-1, Deliverable I). No implementation results or model-performance figures exist yet.

## Why this project

Phishing links imitate trusted services, use misleading subdomains or unusual characters, and rely on urgency. Blocklists only contain links that someone has already reported, so a newly created phishing URL can slip through. PhishGuard aims to give users a quick second opinion based on what is visible in the link.

## How it will work

- The user pastes a URL into a web page.
- The backend validates and normalizes the input.
- Lexical and structural features are extracted from the URL string.
- A trained classifier predicts whether the link looks legitimate or suspicious.
- The result page shows the predicted category, a risk level, and the URL characteristics that triggered the warning.

## Planned features

- Web interface for submitting a URL and reading a clear result
- URL feature extraction: length, number of subdomains, IP address in the host, HTTPS use, suspicious symbols, punycode indicators, and selected keywords
- Baseline model (Logistic Regression) compared against the main model (Random Forest) on the same train/test split
- Rule-based explanation layer that turns standout features into short warnings
- Evaluation with precision, recall, F1-score, confusion matrix, and false-positive rate
- Optional local scan history using SQLite, if time allows

## Planned tech stack

- Python and scikit-learn for feature extraction and modelling
- Flask or FastAPI for the backend
- HTML, CSS, and JavaScript for the interface
- SQLite for optional scan history
- Git for version control

## Planned project layout

```
data/        labelled URL dataset (after licence check)
notebooks/   data inspection and model experiments
src/         feature extraction, training, and prediction code
app/         backend and web interface
docs/        proposal and final report
```

## Methodology

- Review existing phishing URL detection work and confirm a suitable public dataset with documented labels and permitted use.
- Inspect the data for missing values, duplicates, class imbalance, and possible data leakage, then split it before any model is fitted.
- Extract URL features the same way for training data and user-submitted links.
- Train Logistic Regression and Random Forest on the same split and compare them using the same metrics.
- Add the best suitable model to the web prototype and test it on known safe and phishing examples.

## Out of scope

- PhishGuard will not open submitted URLs, download website content, or collect credentials.
- It does not offer real-time protection and is not a replacement for browser security tools.
- It will not exploit websites or perform penetration testing.

## Limitations

- Predictions are estimates, not guarantees. A link marked suspicious may be safe, and a link marked legitimate may not be.
- Results depend on dataset quality and class balance.
- Phishing tactics change over time, so a model trained on past data can miss new patterns.

## Team

- Muhammad Zaigham Asif (23L-3058)
- Muhammad Armgan (23L-3076)
- Abdul Hannan (23L-3106)

Project advisor: Sarah Abid Khan

National University of Computer and Emerging Sciences, Department of Computer Science, Lahore, Pakistan

## References

- UCI Machine Learning Repository, PhiUSIIL Phishing URL Dataset: https://archive.ics.uci.edu/
- NIST, Cybersecurity and Privacy Reference Tool and security guidance: https://csrc.nist.gov/
- scikit-learn documentation, model evaluation and classification: https://scikit-learn.org/stable/
- OWASP Foundation, phishing and social engineering awareness resources: https://owasp.org/

## Disclaimer

PhishGuard is built for education and defensive use only.
