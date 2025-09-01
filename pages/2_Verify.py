import streamlit as st
import pandas as pd
from utils.db import get_leads, update_validation
from utils.verifier import check
import time

st.title("✅ Verify Emails")
leads = get_leads()
if leads.empty:
    st.warning("No leads. Go to Leads page and upload/import first.")
    st.stop()

st.write(f"Total leads: {len(leads)}")
progress = st.progress(0)
out_rows = []

for i, row in leads.iterrows():
    email = str(row["email"]).strip()
    res = check(email)
    update_validation(email, res["regex"], res["domain"], res["mx"], res["status"])
    out_rows.append({
        "email": email,
        "regex_ok": res["regex"],
        "domain_ok": res["domain"],
        "mx_ok": res["mx"],
        "role": res["role"],
        "disposable": res["disposable"],
        "validation": res["status"],
    })
    progress.progress(int((i+1)/len(leads)*100))
    time.sleep(0.002)

out_df = pd.DataFrame(out_rows)
st.success("Validation complete.")
st.dataframe(out_df.head(30), use_container_width=True)

st.download_button("📥 Download results (CSV)",
                   out_df.to_csv(index=False).encode("utf-8"),
                   "verified_emails.csv",
                   "text/csv")
