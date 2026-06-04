import pytest
import pandas as pd
from src.scorer import assign_tier, score_customers


class TestAssignTier:
    def test_critical(self):
        assert assign_tier(80) == "Critical"
        assert assign_tier(100) == "Critical"

    def test_high(self):
        assert assign_tier(60) == "High"
        assert assign_tier(79) == "High"

    def test_medium(self):
        assert assign_tier(30) == "Medium"
        assert assign_tier(59) == "Medium"

    def test_low(self):
        assert assign_tier(0) == "Low"
        assert assign_tier(29) == "Low"

    def test_boundary_80(self):
        assert assign_tier(80) == "Critical"
        assert assign_tier(79) == "High"

    def test_boundary_30(self):
        assert assign_tier(30) == "Medium"
        assert assign_tier(29) == "Low"


def make_customers(n=10) -> pd.DataFrame:
    return pd.DataFrame({
        "customer_id": [f"C{i:03d}" for i in range(n)],
        "name": [f"Customer {i}" for i in range(n)],
        "age": [30 + i for i in range(n)],
        "country": ["USA"] * n,
        "account_age_months": [24] * n,
        "current_balance": [float(5000 * (i + 1)) for i in range(n)],
        "avg_monthly_transactions": [10.0] * n,
        "cash_transactions_30d": [2] * n,
        "total_transactions_30d": [15] * n,
        "overdraft_count_12m": [0] * n,
        "loan_balance": [1000.0] * n,
        "pep_flag": [0] * n,
        "high_risk_country": [0] * n
    })


class TestScoreCustomers:
    def test_returns_dataframe(self):
        df = make_customers()
        result = score_customers(df)
        assert isinstance(result, pd.DataFrame)

    def test_output_columns_present(self):
        df = make_customers()
        result = score_customers(df)
        for col in ["credit_score", "fraud_score", "aml_score", "final_score", "risk_tier"]:
            assert col in result.columns

    def test_scores_in_range(self):
        df = make_customers()
        result = score_customers(df)
        for col in ["credit_score", "fraud_score", "aml_score", "final_score"]:
            assert (result[col] >= 0).all()
            assert (result[col] <= 100).all()

    def test_tiers_valid(self):
        df = make_customers()
        result = score_customers(df)
        assert result["risk_tier"].isin(["Critical", "High", "Medium", "Low"]).all()

    def test_pep_high_risk_scores_higher(self):
        clean = make_customers(n=1)
        risky = clean.copy()
        risky["pep_flag"] = 1
        risky["high_risk_country"] = 1
        risky["cash_transactions_30d"] = 25
        score_clean = score_customers(clean)["final_score"].iloc[0]
        score_risky = score_customers(risky)["final_score"].iloc[0]
        assert score_risky > score_clean

    def test_preserves_row_count(self):
        df = make_customers(n=15)
        result = score_customers(df)
        assert len(result) == 15
