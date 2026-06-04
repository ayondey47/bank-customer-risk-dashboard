import pandas as pd


def apply_credit_rules(df: pd.DataFrame) -> pd.Series:
    """Score credit risk 0–100."""
    scores = pd.Series(0.0, index=df.index)
    balance = pd.to_numeric(df["current_balance"], errors="coerce").fillna(0)
    loan = pd.to_numeric(df["loan_balance"], errors="coerce").fillna(0)
    overdrafts = pd.to_numeric(df["overdraft_count_12m"], errors="coerce").fillna(0)
    acct_age = pd.to_numeric(df["account_age_months"], errors="coerce").fillna(12)

    # Low balance → liquidity risk
    scores += (balance < 500).astype(float) * 20
    scores += ((balance >= 500) & (balance < 2000)).astype(float) * 10

    # Overdraft history
    scores += (overdrafts >= 5).astype(float) * 30
    scores += ((overdrafts >= 2) & (overdrafts < 5)).astype(float) * 15

    # High loan-to-deposit ratio
    ldr = loan / (balance + 1e-9)
    scores += (ldr > 1.5).astype(float) * 25
    scores += ((ldr > 0.8) & (ldr <= 1.5)).astype(float) * 15

    # New account
    scores += (acct_age < 6).astype(float) * 15

    return scores.clip(0, 100)


def apply_fraud_rules(df: pd.DataFrame) -> pd.Series:
    """Score fraud risk 0–100."""
    scores = pd.Series(0.0, index=df.index)
    cash = pd.to_numeric(df["cash_transactions_30d"], errors="coerce").fillna(0)
    total = pd.to_numeric(df["total_transactions_30d"], errors="coerce").fillna(1)
    velocity = pd.to_numeric(df["avg_monthly_transactions"], errors="coerce").fillna(0)
    age = pd.to_numeric(df["age"], errors="coerce").fillna(30)

    # Unusually high transaction velocity
    scores += (velocity > 100).astype(float) * 25
    scores += ((velocity > 50) & (velocity <= 100)).astype(float) * 15

    # High cash transaction ratio (> 30% cash)
    cash_ratio = cash / (total + 1e-9)
    scores += (cash_ratio > 0.5).astype(float) * 30
    scores += ((cash_ratio > 0.3) & (cash_ratio <= 0.5)).astype(float) * 15

    # Age-based vulnerability
    scores += ((age < 22) | (age > 80)).astype(float) * 15

    # High-risk country adds fraud signal too
    scores += (df["high_risk_country"].astype(int) == 1).astype(float) * 10

    return scores.clip(0, 100)


def apply_aml_rules(df: pd.DataFrame) -> pd.Series:
    """Score AML risk 0–100."""
    scores = pd.Series(0.0, index=df.index)
    cash = pd.to_numeric(df["cash_transactions_30d"], errors="coerce").fillna(0)
    balance = pd.to_numeric(df["current_balance"], errors="coerce").fillna(0)

    # Politically exposed person
    scores += (df["pep_flag"].astype(int) == 1).astype(float) * 35

    # High-risk country
    scores += (df["high_risk_country"].astype(int) == 1).astype(float) * 30

    # Excessive cash transactions (possible structuring)
    scores += (cash > 20).astype(float) * 25
    scores += ((cash > 10) & (cash <= 20)).astype(float) * 15

    # Large balance with high cash usage — layering signal
    scores += ((balance > 50000) & (cash > 10)).astype(float) * 10

    return scores.clip(0, 100)


def apply_rules(df: pd.DataFrame) -> tuple:
    """Return (credit_scores, fraud_scores, aml_scores, combined_rule_scores)."""
    credit = apply_credit_rules(df)
    fraud = apply_fraud_rules(df)
    aml = apply_aml_rules(df)
    combined = (0.4 * credit + 0.3 * fraud + 0.3 * aml).clip(0, 100)
    return credit, fraud, aml, combined
