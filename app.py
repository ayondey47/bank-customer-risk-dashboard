import streamlit as st

st.set_page_config(
    page_title="Bank Customer Risk Dashboard",
    page_icon="🏦",
    layout="wide"
)

st.title("🏦 Bank Customer Risk Dashboard")
st.markdown("""
Score and monitor bank customers across three risk dimensions — credit, fraud, and AML —
using rule-based scoring combined with ML anomaly detection.

**Workflow:**
1. **Upload** — Load customer profile data (CSV)
2. **Score** — Run multi-dimensional risk scoring pipeline
3. **Review** — Investigate high-risk customers and record analyst decisions
4. **Analytics** — Explore portfolio risk distribution and patterns
5. **Export** — Download a color-coded Excel risk report

Use the sidebar to navigate.
""")

st.markdown("---")
col1, col2, col3 = st.columns(3)
col1.info("**Credit Risk**\nLow balance, overdraft history, high loan-to-deposit ratio, new accounts")
col2.info("**Fraud Risk**\nHigh transaction velocity, cash ratio, age-based vulnerability")
col3.info("**AML Risk**\nPEP status, high-risk country, cash structuring, excessive cash transactions")
