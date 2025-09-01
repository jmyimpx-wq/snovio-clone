# Snov‑Lite Clone (Streamlit MVP)

A legal, open starter that mirrors Snov‑style workflow:
- Leads upload/management (SQLite)
- Email verification (regex + domain resolve + MX + risk filters)
- Campaign builder (MVP)
- SMTP outreach

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy (Streamlit Cloud)
Push this folder to GitHub → New app → main file `app.py`.

## Notes
- Tracking (opens/clicks) needs a backend (FastAPI/Flask) to host pixel/redirect endpoints. See `utils/tracking.py` for placeholders.
- Use app passwords for Gmail/Outlook and comply with email laws.
