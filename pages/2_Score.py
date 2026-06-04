import streamlit as st
from src.database import init_db, get_customers, save_scores, get_scored_customers
from src.scorer import score_customers

st.set_page_config(page_title="Score | Risk Dashboard", page_icon="⚡", layout="wide")
init_db()

TIER_ICONS = {"Critical": "🔴", "High": "🟠", "Medium": "🟡", "Low": "🟢"}

st.title("⚡ Score Customers")

customers = get_customers()
if customers.empty:
    st.warning("No customers loaded. Go to **1 Upload** first.")
    st.stop()

st.metric("Customers Ready to Score", len(customers))

col1, col2 = st.columns([3, 1])
with col1:
    st.markdown("Click **Run** to score all customers across Credit, Fraud, and AML risk dimensions.")
with col2:
    run_btn = st.button("🚀 Run Risk Scoring Pipeline", type="primary")

if run_btn:
    with st.spinner("Running multi-dimensional risk scoring..."):
        try:
            raw = customers.drop(columns=["id", "upload_batch", "created_at"], errors="ignore")
            scored = score_customers(raw)
            scored["customer_pk"] = customers["id"].values
            save_scores(scored[["customer_pk", "credit_score", "fraud_score", "aml_score",
                                "rule_score", "ml_score", "final_score", "risk_tier"]])
            st.success("✅ Scoring complete!")
        except Exception as e:
            st.error(f"❌ Scoring failed: {e}")
            st.stop()

scored_df = get_scored_customers()

if not scored_df.empty:
    st.markdown("---")
    st.subheader("Portfolio Risk Summary")

    tier_counts = scored_df["risk_tier"].value_counts()
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("🔴 Critical", tier_counts.get("Critical", 0))
    col2.metric("🟠 High", tier_counts.get("High", 0))
    col3.metric("🟡 Medium", tier_counts.get("Medium", 0))
    col4.metric("🟢 Low", tier_counts.get("Low", 0))

    high_plus = tier_counts.get("Critical", 0) + tier_counts.get("High", 0)
    st.metric("High+ Risk Rate", f"{high_plus / len(scored_df) * 100:.1f}%")

    st.markdown("---")
    st.subheader("All Scored Customers")

    tier_filter = st.multiselect(
        "Filter by Risk Tier",
        ["Critical", "High", "Medium", "Low"],
        default=["Critical", "High", "Medium", "Low"]
    )

    display = scored_df[scored_df["risk_tier"].isin(tier_filter)].copy()
    display["Tier"] = display["risk_tier"].map(TIER_ICONS) + " " + display["risk_tier"]
    display = display.sort_values("final_score", ascending=False)

    st.dataframe(
        display[["customer_id", "name", "country", "current_balance",
                 "credit_score", "fraud_score", "aml_score", "final_score", "Tier"]].rename(columns={
            "credit_score": "Credit", "fraud_score": "Fraud",
            "aml_score": "AML", "final_score": "Final Score"
        }),
        width="stretch"
    )
else:
    st.info("Click **Run Risk Scoring Pipeline** to score the loaded customers.")
