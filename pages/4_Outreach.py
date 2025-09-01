import streamlit as st
import pandas as pd
from utils.db import get_leads, get_campaigns, get_campaign_steps, schedule_messages, get_messages, update_message_status
from utils.outreach import send_bulk_smtp
from datetime import datetime

st.title("📤 Outreach")

valid_only = st.checkbox("Use only leads with status = Valid", value=True)
leads = get_leads()
if valid_only:
    leads = leads[leads["status"] == "Valid"]
emails = leads["email"].dropna().astype(str).tolist()

if not emails:
    st.warning("No recipients. Verify emails or uncheck the filter.")
else:
    st.write(f"Recipients: **{len(emails)}**")

st.subheader("SMTP Settings")
col1, col2 = st.columns(2)
with col1:
    host = st.text_input("SMTP Host", "smtp.gmail.com")
    port = st.number_input("Port", value=587)
    username = st.text_input("SMTP Username (often your email)")
    from_addr = st.text_input("From address", value=username)
with col2:
    password = st.text_input("SMTP Password / App password", type="password")
    use_tls = st.checkbox("Use STARTTLS (587)", value=True)

st.subheader("Choose Campaign / Compose")
camps = get_campaigns()
camp_id = None
if not camps.empty:
    choice = st.selectbox("Use existing campaign (optional)", ["Compose manually"] + [f"#{i} {n}" for i, n in zip(camps["id"], camps["name"])])
    if choice != "Compose manually":
        camp_id = int(choice.split()[0][1:])
        steps = get_campaign_steps(camp_id)
        if steps.empty:
            st.info("Selected campaign has no steps. Compose manually below.")
        else:
            st.write("Using first step for this send (MVP).")
            subject = st.text_input("Subject", steps.iloc[0]["subject"])
            body = st.text_area("HTML Body", steps.iloc[0]["body"], height=240)
    else:
        subject = st.text_input("Subject", "Quick hello from Snov‑Lite")
        body = st.text_area("HTML Body", "<p>Hi there,<br>Just testing Snov‑Lite 👋</p>", height=240)
else:
    subject = st.text_input("Subject", "Quick hello from Snov‑Lite")
    body = st.text_area("HTML Body", "<p>Hi there,<br>Just testing Snov‑Lite 👋</p>", height=240)

if st.button("Send Emails"):
    if not (host and port and username and password and from_addr and subject and body):
        st.error("Fill all SMTP and message fields.")
    elif not emails:
        st.warning("No recipients to send.")
    else:
        sent, failed, err = send_bulk_smtp(host, int(port), username, password, from_addr, emails, subject, body, use_tls)
        if err:
            st.error(f"Transport error: {err}")
        st.success(f"Sent: {sent} • Failed: {failed}")
