import streamlit as st
import requests
import time

st.set_page_config(page_title="Live HAR", layout="centered")

st.title("📱 Live Human Activity Recognition")
st.markdown("Real-time activity prediction from Sensagram")

API_URL = "http://127.0.0.1:8000/prediction"

try:
    response = requests.get(API_URL, timeout=1)
    if response.status_code == 200:
        activity = response.json().get("latest_prediction", "Waiting...")
    else:
        activity = "API Error"
except:
    activity = "FastAPI not running"

st.markdown(
    f"""
    <div style='
        background-color:#0e1117;
        padding:40px;
        border-radius:15px;
        text-align:center;
        font-size:42px;
        color:#00ffcc;
        font-weight:bold;
    '>
        {activity}
    </div>
    """,
    unsafe_allow_html=True
)

st.caption("🔄 Updating every second...")

time.sleep(1)
st.rerun()
