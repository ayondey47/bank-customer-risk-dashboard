import pytest
import pandas as pd
from src.rules import apply_credit_rules, apply_fraud_rules, apply_aml_rules, apply_rules


def make_customer(**kwargs) -> pd.DataFrame:
    base = {
        "customer_id": ["C001"], "name": ["Test User"], "age": [35],
        "country": ["USA"], "account_age_months": [24],
        "current_balance": [10000.0], "avg_monthly_transactions": [15.0],
        "cash_transactions_30d": [2], "total_transactions_30d": [20],
        "overdraft_count_12m": [0], "loan_balance": [5000.0],
        "pep_flag": [0], "high_risk_country": [0]
    }
    base.update(kwargs)
    return pd.DataFrame(base)


class TestCreditRules:
    def test_clean_customer_low_score(self):
        df = make_customer(current_balance=[15000.0], overdraft_count_12m=[0],
                           account_age_months=[48], loan_balance=[1000.0])
        scores = apply_credit_rules(df)
        assert scores.iloc[0] < 20

    def test_low_balance_adds_score(self):
        df = make_customer(current_balance=[100.0])
        scores = apply_credit_rules(df)
        assert scores.iloc[0] >= 20

    def test_high_overdrafts_adds_score(self):
        df = make_customer(overdraft_count_12m=[6])
        scores = apply_credit_rules(df)
        assert scores.iloc[0] >= 30

    def test_new_account_adds_score(self):
        df = make_customer(account_age_months=[2])
        scores = apply_credit_rules(df)
        assert scores.iloc[0] >= 15

    def test_high_ldr_adds_score(self):
        df = make_customer(current_balance=[5000.0], loan_balance=[20000.0])
        scores = apply_credit_rules(df)
        assert scores.iloc[0] >= 25

    def test_scores_capped_at_100(self):
        df = make_customer(current_balance=[100.0], overdraft_count_12m=[10],
                           account_age_months=[1], loan_balance=[500000.0])
        scores = apply_credit_rules(df)
        assert scores.iloc[0] <= 100


class TestFraudRules:
    def test_clean_customer_low_score(self):
        df = make_customer()
        scores = apply_fraud_rules(df)
        assert scores.iloc[0] < 20

    def test_high_velocity_adds_score(self):
        df = make_customer(avg_monthly_transactions=[120.0])
        scores = apply_fraud_rules(df)
        assert scores.iloc[0] >= 25

    def test_high_cash_ratio_adds_score(self):
        df = make_customer(cash_transactions_30d=[18], total_transactions_30d=[25])
        scores = apply_fraud_rules(df)
        assert scores.iloc[0] >= 15

    def test_young_customer_adds_score(self):
        df = make_customer(age=[19])
        scores = apply_fraud_rules(df)
        assert scores.iloc[0] >= 15

    def test_elderly_customer_adds_score(self):
        df = make_customer(age=[85])
        scores = apply_fraud_rules(df)
        assert scores.iloc[0] >= 15

    def test_scores_capped_at_100(self):
        df = make_customer(avg_monthly_transactions=[200.0], cash_transactions_30d=[50],
                           total_transactions_30d=[55], age=[19], high_risk_country=[1])
        scores = apply_fraud_rules(df)
        assert scores.iloc[0] <= 100


class TestAmlRules:
    def test_clean_customer_zero_score(self):
        df = make_customer()
        scores = apply_aml_rules(df)
        assert scores.iloc[0] == 0.0

    def test_pep_flag_adds_significant_score(self):
        df = make_customer(pep_flag=[1])
        scores = apply_aml_rules(df)
        assert scores.iloc[0] >= 35

    def test_high_risk_country_adds_score(self):
        df = make_customer(high_risk_country=[1])
        scores = apply_aml_rules(df)
        assert scores.iloc[0] >= 30

    def test_high_cash_transactions_adds_score(self):
        df = make_customer(cash_transactions_30d=[25])
        scores = apply_aml_rules(df)
        assert scores.iloc[0] >= 25

    def test_pep_plus_high_risk_country_high_score(self):
        df = make_customer(pep_flag=[1], high_risk_country=[1])
        scores = apply_aml_rules(df)
        assert scores.iloc[0] >= 65.0

    def test_scores_capped_at_100(self):
        df = make_customer(pep_flag=[1], high_risk_country=[1],
                           cash_transactions_30d=[30], current_balance=[100000.0])
        scores = apply_aml_rules(df)
        assert scores.iloc[0] <= 100


class TestApplyRules:
    def test_returns_four_series(self):
        df = make_customer()
        result = apply_rules(df)
        assert len(result) == 4

    def test_all_in_range(self):
        df = make_customer()
        credit, fraud, aml, combined = apply_rules(df)
        for s in [credit, fraud, aml, combined]:
            assert (s >= 0).all() and (s <= 100).all()
