import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = Path("data/customers.db")

CUSTOMER_COLS = [
    "customer_id", "name", "age", "country", "account_age_months",
    "current_balance", "avg_monthly_transactions", "cash_transactions_30d",
    "total_transactions_30d", "overdraft_count_12m", "loan_balance",
    "pep_flag", "high_risk_country"
]


def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT,
            name TEXT,
            age INTEGER,
            country TEXT,
            account_age_months INTEGER,
            current_balance REAL,
            avg_monthly_transactions REAL,
            cash_transactions_30d INTEGER,
            total_transactions_30d INTEGER,
            overdraft_count_12m INTEGER,
            loan_balance REAL,
            pep_flag INTEGER,
            high_risk_country INTEGER,
            upload_batch TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS scores (
            customer_pk INTEGER PRIMARY KEY,
            credit_score REAL,
            fraud_score REAL,
            aml_score REAL,
            rule_score REAL,
            ml_score REAL,
            final_score REAL,
            risk_tier TEXT,
            scored_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS review_decisions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_pk INTEGER,
            decision TEXT,
            notes TEXT,
            decided_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def save_customers(df: pd.DataFrame, batch_id: str):
    conn = sqlite3.connect(DB_PATH)
    df_copy = df.copy()
    df_copy["upload_batch"] = batch_id
    df_copy.to_sql("customers", conn, if_exists="append", index=False)
    conn.close()


def get_customers() -> pd.DataFrame:
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("SELECT * FROM customers", conn)
    conn.close()
    return df


def clear_customers():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DELETE FROM customers")
    conn.execute("DELETE FROM scores")
    conn.execute("DELETE FROM review_decisions")
    conn.commit()
    conn.close()


def save_scores(df: pd.DataFrame):
    conn = sqlite3.connect(DB_PATH)
    df.to_sql("scores", conn, if_exists="replace", index=False)
    conn.commit()
    conn.close()


def get_scored_customers() -> pd.DataFrame:
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("""
        SELECT c.*, s.credit_score, s.fraud_score, s.aml_score,
               s.rule_score, s.ml_score, s.final_score, s.risk_tier
        FROM customers c
        JOIN scores s ON c.id = s.customer_pk
    """, conn)
    conn.close()
    return df


def save_review_decision(customer_pk: int, decision: str, notes: str):
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO review_decisions (customer_pk, decision, notes) VALUES (?, ?, ?)",
        (customer_pk, decision, notes)
    )
    conn.commit()
    conn.close()


def get_latest_decisions() -> pd.DataFrame:
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("""
        SELECT customer_pk, decision, notes, decided_at
        FROM review_decisions
        WHERE id IN (SELECT MAX(id) FROM review_decisions GROUP BY customer_pk)
    """, conn)
    conn.close()
    return df
