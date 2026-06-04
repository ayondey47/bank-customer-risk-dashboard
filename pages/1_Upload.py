import streamlit as st
import uuid
from src.database import init_db, save_customers, get_customers, clear_customers
from src.ingestion import parse_upload, validate_dataframe

st.set_page_config(page_title="Upload | Risk Dashboard", page_icon="📂", layout="wide")
init_db()

st.title("📂 Upload Customer Data")
st.markdown("Upload a CSV file containing customer profile data.")

existing = get_customers()
if not existing.empty:
    st.info(f"**{len(existing)} customers** currently loaded.")
    if st.button("🗑️ Clear All Data and Start Fresh", type="secondary"):
        clear_customers()
        st.rerun()

st.markdown("---")
uploaded = st.file_uploader("Upload customer profiles CSV", type=["csv"])

if uploaded:
    try:
        parsed = parse_upload(uploaded.read())
    except Exception as e:
        st.error(f"❌ Failed to parse file: {e}")
        st.stop()

    st.subheader("Preview")
    st.dataframe(parsed.head(8), width="stretch")

    col1, col2, col3 = st.columns(3)
    col1.metric("Customers", len(parsed))
    col2.metric("Unique Countries", parsed["country"].nunique())
    col3.metric("PEP Customers", int(parsed["pep_flag"].sum()))

    warnings = validate_dataframe(parsed)
    for w in warnings:
        st.warning(w)

    if st.button("📥 Load into Database", type="primary"):
        batch_id = str(uuid.uuid4())[:8]
        save_customers(parsed, batch_id)
        st.success(f"✅ {len(parsed)} customers loaded (batch: {batch_id}). Go to **2 Score** next.")

st.markdown("---")
st.caption("Required: **customer_id**, **name**, **current_balance**. All other columns default to 0 if missing.")
