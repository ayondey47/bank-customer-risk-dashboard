import pytest
import pandas as pd
from src.ingestion import parse_upload, validate_dataframe

HEADER = "customer_id,name,age,country,account_age_months,current_balance,avg_monthly_transactions,cash_transactions_30d,total_transactions_30d,overdraft_count_12m,loan_balance,pep_flag,high_risk_country"


def make_csv(rows: list) -> bytes:
    return ("\n".join([HEADER] + rows)).encode("utf-8")


class TestParseUpload:
    def test_parses_valid_csv(self):
        csv = make_csv(["C001,Alice,34,USA,48,15000,12,2,18,0,5000,0,0"])
        result = parse_upload(csv)
        assert len(result) == 1
        assert result["customer_id"].iloc[0] == "C001"
        assert result["current_balance"].iloc[0] == 15000.0

    def test_fills_missing_optional_columns(self):
        csv = b"customer_id,name,current_balance\nC001,Alice,5000"
        result = parse_upload(csv)
        assert "pep_flag" in result.columns
        assert result["pep_flag"].iloc[0] == 0

    def test_raises_on_missing_required_column(self):
        csv = b"name,age\nAlice,34"
        with pytest.raises(ValueError, match="Missing required column"):
            parse_upload(csv)

    def test_pep_flag_clipped_to_0_or_1(self):
        csv = make_csv(["C001,Alice,34,USA,48,15000,12,2,18,0,5000,5,0"])
        result = parse_upload(csv)
        assert result["pep_flag"].iloc[0] == 1

    def test_invalid_amount_becomes_zero(self):
        csv = make_csv(["C001,Alice,34,USA,48,invalid,12,2,18,0,5000,0,0"])
        result = parse_upload(csv)
        assert result["current_balance"].iloc[0] == 0.0

    def test_column_names_normalized(self):
        csv = b"Customer ID,Name,Current Balance\nC001,Alice,5000"
        result = parse_upload(csv)
        assert "customer_id" in result.columns

    def test_multiple_rows(self):
        csv = make_csv([
            "C001,Alice,34,USA,48,15000,12,2,18,0,5000,0,0",
            "C002,Bob,45,UK,60,30000,8,1,12,0,10000,0,0"
        ])
        result = parse_upload(csv)
        assert len(result) == 2


class TestValidateDataframe:
    def test_clean_data_no_warnings(self):
        csv = make_csv(["C001,Alice,34,USA,48,15000,12,2,18,0,5000,0,0"])
        df = parse_upload(csv)
        assert validate_dataframe(df) == []

    def test_warns_on_duplicate_ids(self):
        csv = make_csv([
            "C001,Alice,34,USA,48,15000,12,2,18,0,5000,0,0",
            "C001,Bob,45,UK,60,30000,8,1,12,0,10000,0,0"
        ])
        df = parse_upload(csv)
        warnings = validate_dataframe(df)
        assert any("duplicate" in w.lower() for w in warnings)

    def test_warns_on_negative_balance(self):
        csv = make_csv(["C001,Alice,34,USA,48,-500,12,2,18,0,0,0,0"])
        df = parse_upload(csv)
        warnings = validate_dataframe(df)
        assert any("negative" in w.lower() for w in warnings)
