import pandas as pd
import numpy as np


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["current_balance"] = pd.to_numeric(df["current_balance"], errors="coerce").fillna(0)
    df["loan_balance"] = pd.to_numeric(df["loan_balance"], errors="coerce").fillna(0)
    df["cash_transactions_30d"] = pd.to_numeric(df["cash_transactions_30d"], errors="coerce").fillna(0)
    df["total_transactions_30d"] = pd.to_numeric(df["total_transactions_30d"], errors="coerce").fillna(1)
    df["avg_monthly_transactions"] = pd.to_numeric(df["avg_monthly_transactions"], errors="coerce").fillna(0)
    df["overdraft_count_12m"] = pd.to_numeric(df["overdraft_count_12m"], errors="coerce").fillna(0)
    df["account_age_months"] = pd.to_numeric(df["account_age_months"], errors="coerce").fillna(0)
    df["age"] = pd.to_numeric(df["age"], errors="coerce").fillna(30)

    df["log_balance"] = np.log1p(df["current_balance"].clip(0))
    df["log_loan"] = np.log1p(df["loan_balance"].clip(0))
    df["cash_ratio"] = (df["cash_transactions_30d"] / (df["total_transactions_30d"] + 1e-9)).clip(0, 1)
    df["loan_to_deposit"] = (df["loan_balance"] / (df["current_balance"] + 1e-9)).clip(0, 10)
    df["is_new_account"] = (df["account_age_months"] < 6).astype(int)
    df["is_pep"] = df["pep_flag"].astype(int)
    df["is_high_risk_country"] = df["high_risk_country"].astype(int)
    df["overdraft_rate"] = (df["overdraft_count_12m"] / (df["account_age_months"] + 1)).clip(0, 1)
    df["velocity"] = df["avg_monthly_transactions"].clip(0)

    return df
