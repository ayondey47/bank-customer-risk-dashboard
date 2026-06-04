import pandas as pd
import io

REQUIRED_COLS = {"customer_id", "name", "current_balance"}
ALL_COLS = [
    "customer_id", "name", "age", "country", "account_age_months",
    "current_balance", "avg_monthly_transactions", "cash_transactions_30d",
    "total_transactions_30d", "overdraft_count_12m", "loan_balance",
    "pep_flag", "high_risk_country"
]
NUMERIC_COLS = [
    "age", "account_age_months", "current_balance", "avg_monthly_transactions",
    "cash_transactions_30d", "total_transactions_30d", "overdraft_count_12m",
    "loan_balance"
]
FLAG_COLS = ["pep_flag", "high_risk_country"]


def parse_upload(file_bytes: bytes) -> pd.DataFrame:
    df = pd.read_csv(io.BytesIO(file_bytes))
    df.columns = [c.lower().strip().replace(" ", "_") for c in df.columns]

    for col in REQUIRED_COLS:
        if col not in df.columns:
            raise ValueError(f"Missing required column: {col}")

    for col in ALL_COLS:
        if col not in df.columns:
            df[col] = 0

    for col in NUMERIC_COLS:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    for col in FLAG_COLS:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int).clip(0, 1)

    df["customer_id"] = df["customer_id"].astype(str).str.strip()
    df["name"] = df["name"].fillna("Unknown").astype(str).str.strip()
    df["country"] = df["country"].fillna("Unknown").astype(str).str.strip()
    df["age"] = df["age"].clip(0, 120).astype(int)
    df["account_age_months"] = df["account_age_months"].clip(0).astype(int)

    return df[ALL_COLS]


def validate_dataframe(df: pd.DataFrame) -> list:
    warnings = []
    if df["customer_id"].duplicated().any():
        warnings.append(f"{df['customer_id'].duplicated().sum()} duplicate customer IDs detected.")
    if (df["current_balance"] < 0).any():
        warnings.append(f"{(df['current_balance'] < 0).sum()} customers have negative balances.")
    if (df["age"] == 0).any():
        warnings.append(f"{(df['age'] == 0).sum()} customers have missing/zero age.")
    return warnings
