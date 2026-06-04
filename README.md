# Bank Customer Risk Dashboard

A multi-dimensional Streamlit dashboard for scoring bank customers across Credit, Fraud, and AML risk dimensions using rule-based scoring combined with ML anomaly detection.

## Features

- **Credit Risk** — low balance, overdraft history, high loan-to-deposit ratio, new accounts
- **Fraud Risk** — transaction velocity, cash ratio, age-based vulnerability
- **AML Risk** — PEP status, high-risk country, excessive cash transactions
- **ML Anomaly Detection** — Isolation Forest on 9 customer features
- **Composite Scoring** — `final = 0.6 × rule + 0.4 × ML`, capped 0–100
- **Risk Tiers** — Critical (80+), High (60–79), Medium (30–59), Low (0–29)
- **EDD Workflow** — Require Enhanced Due Diligence, mark reviewed, or clear customers
- **Portfolio Analytics** — country breakdown, score scatter by dimension, PEP/overdraft flags

## Workflow

| Page | Purpose |
|------|---------|
| 1 Upload | Load customer profile CSV |
| 2 Score | Run multi-dimensional risk scoring |
| 3 Review | Investigate flagged customers, record EDD decisions |
| 4 Analytics | Portfolio overview — country risk, score breakdown, flags |
| 5 Export | Download color-coded Excel report |

## Quick Start

```bash
pip install -r requirements.txt
streamlit run app.py
```

Upload `data/sample_customers.csv` to see 30 pre-built customer profiles with varying risk levels.

## Input Format

| Column | Required | Description |
|--------|----------|-------------|
| customer_id | Yes | Unique customer identifier |
| name | Yes | Customer full name |
| current_balance | Yes | Account balance |
| age | No | Customer age |
| country | No | Country of residence |
| account_age_months | No | Account tenure in months |
| avg_monthly_transactions | No | Average transactions per month |
| cash_transactions_30d | No | Cash transactions in last 30 days |
| total_transactions_30d | No | Total transactions in last 30 days |
| overdraft_count_12m | No | Overdrafts in last 12 months |
| loan_balance | No | Outstanding loan balance |
| pep_flag | No | 1 = Politically Exposed Person |
| high_risk_country | No | 1 = High-risk jurisdiction |

Missing columns default to 0.

## Scoring Logic

```
credit_score  = credit rules (0–100)
fraud_score   = fraud rules  (0–100)
aml_score     = AML rules    (0–100)
rule_score    = 0.4×credit + 0.3×fraud + 0.3×aml
ml_score      = Isolation Forest anomaly score
final_score   = 0.6×rule + 0.4×ml
```

## Tech Stack

- Python 3.10+, Streamlit, pandas, scikit-learn, plotly, openpyxl, SQLite

## Tests

```bash
python -m pytest tests/ -v
```

42 tests across ingestion, rules, and scoring.
