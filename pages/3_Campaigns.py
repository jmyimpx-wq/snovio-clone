import streamlit as st
from utils.db import create_campaign, add_campaign_step, get_campaigns, get_campaign_steps
from datetime import datetime

st.title("🧩 Campaigns (MVP)")

st.subheader("Create Campaign")
name = st.text_input("Campaign name")
if st.button("Create"):
    if not name:
        st.warning("Enter a name.")
    else:
        cid = create_campaign(name, datetime.utcnow().isoformat())
        st.success(f"Campaign #{cid} created. Add steps below.")

st.subheader("Add Step")
cid_opt = st.selectbox("Select campaign", options=[(c["id"], c["name"]) for _, c in get_campaigns().iterrows()], format_func=lambda x: f"#{x[0]} • {x[1]}" if isinstance(x, tuple) else str(x))
if cid_opt:
    campaign_id = cid_opt[0] if isinstance(cid_opt, tuple) else cid_opt
    order = st.number_input("Step order", value=1, min_value=1)
    subject = st.text_input("Subject", "Quick hello 👋")
    body = st.text_area("HTML Body", "<p>Hi there,<br>Following up...</p>", height=200)
    delay = st.number_input("Delay (days from previous step)", value=0, min_value=0)
    if st.button("Add step"):
        add_campaign_step(int(campaign_id), int(order), subject, body, int(delay))
        st.success("Step added.")

st.subheader("Existing Campaigns")
camps = get_campaigns()
for _, c in camps.iterrows():
    st.markdown(f"### #{c['id']} — {c['name']}")
    steps = get_campaign_steps(int(c['id']))
    if steps.empty:
        st.info("No steps yet")
    else:
        st.dataframe(steps, use_container_width=True)
