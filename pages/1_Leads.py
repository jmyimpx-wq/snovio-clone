import streamlit as st
import pandas as pd
from utils.db import upsert_leads, get_leads

st.title("🧲 Leads Manager")

st.subheader("Upload CSV/XLSX")
file = st.file_uploader("Upload leads with at least an 'email' column", type=["csv","xlsx"])
if file:
    df = pd.read_csv(file) if file.name.endswith(".csv") else pd.read_excel(file)
    st.write("Preview:", df.head())
    if st.button("Save to database"):
        try:
            upsert_leads(df)
            st.success(f"Saved/updated {len(df)} leads.")
        except Exception as e:
            st.error(f"Error: {e}")

st.subheader("Current Leads (last 500)")
st.dataframe(get_leads(limit=500))
