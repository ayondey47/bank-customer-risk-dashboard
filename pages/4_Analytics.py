import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from src.database import init_db, get_scored_customers

st.set_page_config(page_title="Analytics | Risk Dashboard", page_icon="📊", layout="wide")
init_db()

TIER_COLORS = {"Critical": "#dc2626", "High": "#f97316", "Medium": "#eab308", "Low": "#22c55e"}

st.title("📊 Portfolio Analytics")
scored = get_scored_customers()

if scored.empty:
    st.warning("No scored customers. Go to **2 Score** first.")
    st.stop()

scored["current_balance"] = pd.to_numeric(scored["current_balance"], errors="coerce").fillna(0)

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Risk Overview", "🌍 By Country", "💳 Score Breakdown",
    "🔍 Balance vs Risk", "⚠️ High-Risk Flags"
])

with tab1:
    col1, col2 = st.columns(2)
    with col1:
        tier_order = ["Critical", "High", "Medium", "Low"]
        tc = scored["risk_tier"].value_counts().reindex(tier_order).fillna(0).reset_index()
        tc.columns = ["Risk Tier", "Count"]
        fig = px.bar(tc, x="Risk Tier", y="Count", color="Risk Tier",
                     color_discrete_map=TIER_COLORS, title="Customers by Risk Tier", text="Count")
        fig.update_traces(textposition="outside")
        st.plotly_chart(fig, width="stretch")
    with col2:
        fig2 = px.histogram(scored, x="final_score", nbins=20,
                            title="Final Risk Score Distribution",
                            color_discrete_sequence=["#3b82f6"])
        fig2.add_vline(x=30, line_dash="dash", line_color="yellow", annotation_text="Medium")
        fig2.add_vline(x=60, line_dash="dash", line_color="orange", annotation_text="High")
        fig2.add_vline(x=80, line_dash="dash", line_color="red", annotation_text="Critical")
        st.plotly_chart(fig2, width="stretch")

with tab2:
    country_stats = (
        scored.groupby("country")
        .agg(avg_score=("final_score", "mean"), count=("final_score", "count"))
        .sort_values("avg_score", ascending=False)
        .head(20).reset_index()
    )
    fig = px.bar(country_stats, x="country", y="avg_score",
                 color="avg_score", color_continuous_scale="RdYlGn_r",
                 title="Average Risk Score by Country (top 20)",
                 labels={"avg_score": "Avg Risk Score", "country": "Country"},
                 text=country_stats["count"].apply(lambda c: f"n={c}"))
    fig.update_traces(textposition="outside")
    st.plotly_chart(fig, width="stretch")

with tab3:
    avg_scores = scored[["credit_score", "fraud_score", "aml_score"]].mean()
    col1, col2, col3 = st.columns(3)
    col1.metric("Avg Credit Score", f"{avg_scores['credit_score']:.1f}")
    col2.metric("Avg Fraud Score", f"{avg_scores['fraud_score']:.1f}")
    col3.metric("Avg AML Score", f"{avg_scores['aml_score']:.1f}")

    fig = px.scatter(scored, x="credit_score", y="aml_score",
                     color="risk_tier", color_discrete_map=TIER_COLORS,
                     size="fraud_score", size_max=20,
                     hover_data=["name", "country", "final_score"],
                     title="Credit Score vs AML Score (size = Fraud Score)",
                     labels={"credit_score": "Credit Score", "aml_score": "AML Score"})
    st.plotly_chart(fig, width="stretch")

with tab4:
    fig = px.scatter(scored, x="current_balance", y="final_score",
                     color="risk_tier", color_discrete_map=TIER_COLORS,
                     hover_data=["name", "customer_id", "country"],
                     title="Account Balance vs Final Risk Score",
                     labels={"current_balance": "Balance ($)", "final_score": "Risk Score"})
    fig.add_hline(y=60, line_dash="dash", line_color="orange", opacity=0.5)
    fig.add_hline(y=80, line_dash="dash", line_color="red", opacity=0.5)
    st.plotly_chart(fig, width="stretch")

with tab5:
    col1, col2 = st.columns(2)
    with col1:
        pep_count = int(scored["pep_flag"].sum())
        hrc_count = int(scored["high_risk_country"].sum())
        both_count = int((scored["pep_flag"].astype(int) & scored["high_risk_country"].astype(int)).sum())
        st.metric("PEP Customers", pep_count)
        st.metric("High-Risk Country", hrc_count)
        st.metric("PEP + High-Risk Country", both_count)

        if pep_count > 0:
            st.subheader("PEP Customers")
            pep_df = scored[scored["pep_flag"] == 1][["name", "customer_id", "country", "final_score", "risk_tier"]]
            st.dataframe(pep_df.sort_values("final_score", ascending=False), width="stretch")
    with col2:
        high_overdraft = scored[scored["overdraft_count_12m"] >= 3]
        st.metric("Customers with 3+ Overdrafts", len(high_overdraft))
        high_cash = scored[pd.to_numeric(scored["cash_transactions_30d"], errors="coerce") > 10]
        st.metric("High Cash Transaction Customers", len(high_cash))

        if not high_overdraft.empty:
            st.subheader("High Overdraft Customers")
            st.dataframe(
                high_overdraft[["name", "overdraft_count_12m", "credit_score", "final_score", "risk_tier"]]
                .sort_values("overdraft_count_12m", ascending=False),
                width="stretch"
            )
