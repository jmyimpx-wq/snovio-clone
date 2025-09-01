import streamlit as st
from utils.db import init_db
from datetime import datetime

st.set_page_config(page_title="Snov‑Lite Clone", layout="wide")
init_db()

st.title("🚀 Snov‑Lite Clone")
st.write("""
**MVP features included**
1. **Leads** – upload/import and manage
2. **Verify** – bulk email validation (Regex → Domain → MX + risk filters)
3. **Campaigns** – simple sequence builder (stored in SQLite)
4. **Outreach** – send bulk emails via your SMTP

> This is a starter. For production: add FastAPI backend, worker queue, tracking endpoints, Postgres.
""")

st.info("Use the sidebar (Pages) to navigate to each module.")
st.caption(f"DB: SQLite · Launched at {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}")
