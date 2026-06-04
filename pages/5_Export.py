import streamlit as st
import pandas as pd
import io
from openpyxl.styles import PatternFill, Font, Alignment
from src.database import init_db, get_scored_customers, get_latest_decisions

st.set_page_config(page_title="Export | Risk Dashboard", page_icon="📥", layout="wide")
init_db()

TIER_FILLS = {"Critical": "FFEF4444", "High": "FFFB923C", "Medium": "FFFBBF24", "Low": "FF4ADE80"}

st.title("📥 Export Risk Report")
st.markdown("Download a color-coded Excel report of customer risk assessments.")

scored = get_scored_customers()
if scored.empty:
    st.warning("No scored customers. Go to **2 Score** first.")
    st.stop()

decisions = get_latest_decisions()
if not decisions.empty:
    scored = scored.merge(decisions[["customer_pk", "decision", "notes", "decided_at"]],
                          left_on="id", right_on="customer_pk", how="left")
    scored["decision"] = scored["decision"].fillna("pending")
    scored["notes"] = scored["notes"].fillna("")
else:
    scored["decision"] = "pending"
    scored["notes"] = ""

col1, col2 = st.columns(2)
include_tiers = col1.multiselect("Include Risk Tiers", ["Critical", "High", "Medium", "Low"],
                                  default=["Critical", "High", "Medium"])
include_decisions = col2.multiselect("Include Decision Status",
                                      ["pending", "edd", "reviewed", "cleared"],
                                      default=["pending", "edd", "reviewed", "cleared"])

export_df = scored[
    scored["risk_tier"].isin(include_tiers) &
    scored["decision"].isin(include_decisions)
].copy()

st.markdown("---")
col1, col2, col3 = st.columns(3)
col1.metric("Rows to Export", len(export_df))
col2.metric("EDD Required", len(export_df[export_df["decision"] == "edd"]))
col3.metric("Pending", len(export_df[export_df["decision"] == "pending"]))

if not export_df.empty:
    st.dataframe(
        export_df[["customer_id", "name", "country", "credit_score", "fraud_score",
                   "aml_score", "final_score", "risk_tier", "decision"]].head(20),
        width="stretch"
    )


def build_excel(df: pd.DataFrame) -> bytes:
    output = io.BytesIO()
    cols = ["customer_id", "name", "age", "country", "current_balance", "loan_balance",
            "overdraft_count_12m", "pep_flag", "high_risk_country",
            "credit_score", "fraud_score", "aml_score", "final_score",
            "risk_tier", "decision", "notes"]
    available = [c for c in cols if c in df.columns]
    clean = df[available].copy()
    clean.columns = [c.replace("_", " ").title() for c in clean.columns]

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        clean.to_excel(writer, index=False, sheet_name="Customer Risk Report")
        ws = writer.sheets["Customer Risk Report"]
        hf = PatternFill(start_color="FF1E3A5F", end_color="FF1E3A5F", fill_type="solid")
        for cell in ws[1]:
            cell.fill = hf
            cell.font = Font(color="FFFFFFFF", bold=True)
            cell.alignment = Alignment(horizontal="center")

        tier_idx = next((i for i, c in enumerate(ws[1], 1) if c.value == "Risk Tier"), None)
        if tier_idx:
            for row in ws.iter_rows(min_row=2):
                color = TIER_FILLS.get(row[tier_idx - 1].value, "FFFFFFFF")
                fill = PatternFill(start_color=color, end_color=color, fill_type="solid")
                for cell in row:
                    cell.fill = fill

        for col in ws.columns:
            max_len = max((len(str(c.value or "")) for c in col), default=10)
            ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 40)

    return output.getvalue()


st.markdown("---")
if not export_df.empty:
    if st.button("📥 Generate Excel Report", type="primary"):
        with st.spinner("Building report..."):
            st.session_state["excel_bytes"] = build_excel(export_df)
            st.session_state["excel_count"] = len(export_df)

    if "excel_bytes" in st.session_state:
        st.download_button(
            label=f"⬇️ Download customer_risk_report.xlsx ({st.session_state.get('excel_count', 0)} rows)",
            data=st.session_state["excel_bytes"],
            file_name="customer_risk_report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary"
        )
        st.success("✅ Report ready.")
else:
    st.button("📥 Generate Excel Report", type="primary", disabled=True)
