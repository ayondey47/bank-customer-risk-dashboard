import streamlit as st
import pandas as pd
from src.database import init_db, get_scored_customers, save_review_decision, get_latest_decisions

st.set_page_config(page_title="Review | Risk Dashboard", page_icon="🔎", layout="wide")
init_db()

TIER_ICONS = {"Critical": "🔴", "High": "🟠", "Medium": "🟡", "Low": "🟢"}
DECISION_ICONS = {"edd": "🚨", "reviewed": "✅", "cleared": "⬜", "pending": "⏳"}
DECISION_LABELS = {"edd": "EDD Required", "reviewed": "Reviewed", "cleared": "Cleared", "pending": "Pending"}

st.title("🔎 Review High-Risk Customers")
st.markdown("Investigate flagged customers and record Enhanced Due Diligence (EDD) decisions.")

scored = get_scored_customers()
if scored.empty:
    st.warning("No scored customers. Go to **2 Score** first.")
    st.stop()

flagged = scored[scored["risk_tier"].isin(["Critical", "High", "Medium"])].copy()
if flagged.empty:
    st.success("🎉 No flagged customers. All customers scored Low risk.")
    st.stop()

decisions = get_latest_decisions()
decision_map = dict(zip(decisions["customer_pk"], decisions["decision"])) if not decisions.empty else {}
flagged["current_decision"] = flagged["id"].map(decision_map).fillna("pending")

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("🔴 Critical", len(flagged[flagged["risk_tier"] == "Critical"]))
col2.metric("🟠 High", len(flagged[flagged["risk_tier"] == "High"]))
col3.metric("🟡 Medium", len(flagged[flagged["risk_tier"] == "Medium"]))
col4.metric("⏳ Pending", len(flagged[flagged["current_decision"] == "pending"]))
col5.metric("✅ Actioned", len(flagged[flagged["current_decision"] != "pending"]))

st.markdown("---")

with st.expander("🔽 Filter Options", expanded=True):
    col_a, col_b = st.columns(2)
    tier_filter = col_a.multiselect("Risk Tier", ["Critical", "High", "Medium"],
                                    default=["Critical", "High", "Medium"])
    status_filter = col_b.multiselect("Decision Status",
                                      ["pending", "edd", "reviewed", "cleared"],
                                      default=["pending", "edd"])

view = flagged[
    flagged["risk_tier"].isin(tier_filter) &
    flagged["current_decision"].isin(status_filter)
].sort_values("final_score", ascending=False)

st.markdown(f"**Showing {len(view)} customers**")
if view.empty:
    st.info("No customers match the current filters.")
    st.stop()

for _, row in view.iterrows():
    tier_icon = TIER_ICONS.get(row["risk_tier"], "")
    status_icon = DECISION_ICONS.get(row["current_decision"], "⏳")
    status_label = DECISION_LABELS.get(row["current_decision"], row["current_decision"])
    cust_pk = int(row["id"])

    header = (f"{tier_icon} **{row['name']}** ({row['customer_id']}) — "
              f"{row['country']} — Score: **{row['final_score']:.0f}** — "
              f"{status_icon} {status_label}")

    with st.expander(header):
        col_a, col_b = st.columns(2)
        with col_a:
            st.write(f"**Customer ID:** {row['customer_id']}")
            st.write(f"**Name:** {row['name']}")
            st.write(f"**Age:** {row['age']}")
            st.write(f"**Country:** {row['country']}")
            st.write(f"**Account Age:** {row['account_age_months']} months")
            st.write(f"**PEP:** {'⚠️ Yes' if row['pep_flag'] else 'No'}")
            st.write(f"**High-Risk Country:** {'⚠️ Yes' if row['high_risk_country'] else 'No'}")
        with col_b:
            st.write(f"**Balance:** ${row['current_balance']:,.2f}")
            st.write(f"**Loan Balance:** ${row['loan_balance']:,.2f}")
            st.write(f"**Overdrafts (12m):** {row['overdraft_count_12m']}")
            st.write(f"**Avg Monthly Txns:** {row['avg_monthly_transactions']:.0f}")
            st.write(f"**Cash Txns (30d):** {row['cash_transactions_30d']}")
            st.markdown("---")
            st.write(f"**Credit Score:** {row['credit_score']:.1f} / 100")
            st.write(f"**Fraud Score:** {row['fraud_score']:.1f} / 100")
            st.write(f"**AML Score:** {row['aml_score']:.1f} / 100")
            st.write(f"**Final Score:** {row['final_score']:.1f} / 100 — {tier_icon} {row['risk_tier']}")

        notes = st.text_input("Analyst notes", key=f"notes_{cust_pk}",
                              placeholder="Add context or reason for decision...")

        c1, c2, c3 = st.columns(3)
        if c1.button("🚨 Require EDD", key=f"edd_{cust_pk}", width="stretch"):
            save_review_decision(cust_pk, "edd", notes)
            st.rerun()
        if c2.button("✅ Mark Reviewed", key=f"rev_{cust_pk}", width="stretch"):
            save_review_decision(cust_pk, "reviewed", notes)
            st.rerun()
        if c3.button("⬜ Clear Customer", key=f"clr_{cust_pk}", width="stretch"):
            save_review_decision(cust_pk, "cleared", notes)
            st.rerun()
