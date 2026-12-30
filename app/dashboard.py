import requests
import streamlit as st

API = "http://127.0.0.1:8000"

st.set_page_config(page_title="Claims Review Agent", page_icon="🩺", layout="wide")
st.title("🩺 Unified Claims Review Agent")
st.caption("Pharmacy and medical claims in one format. AI explains, a human decides.")

claim_ids = requests.get(f"{API}/claims", params={"limit": 600}).json()

left, right = st.columns([1, 2])

with left:
    st.subheader("Pick a claim")
    claim_id = st.selectbox("Claim ID", claim_ids, index=claim_ids.index("C20000") if "C20000" in claim_ids else 0)
    claim = requests.get(f"{API}/claims/{claim_id}").json()
    st.metric("Billed amount", f"${claim['billed_amount']:,.2f}")
    st.write(f"**Type:** {claim['claim_type']}")
    st.write(f"**Provider:** {claim['provider']}")
    st.write(f"**Service date:** {claim['service_date']}")
    st.write(f"**Code:** {claim['code']}")
    st.write(f"**Status:** {claim['status']}")
    run = st.button("Review this claim", type="primary")

with right:
    st.subheader("Agent review")
    if run:
        with st.spinner("Checking tools and asking the model..."):
            result = requests.post(f"{API}/review/{claim_id}").json()
        if result["risk"] == "high":
            st.error("Risk: HIGH")
        else:
            st.success("Risk: LOW")
        for flag in result["flags"]:
            st.warning(flag)
        st.info(result["explanation"].replace("$", "\\$"))
        if result["citations"]:
            st.caption("Plan rules used: " + ", ".join(result["citations"]))
    else:
        st.write("Choose a claim and click the button.")