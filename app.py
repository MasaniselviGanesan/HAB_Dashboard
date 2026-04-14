import streamlit as st
import pandas as pd
import requests
import plotly.express as px
from twilio.rest import Client
from streamlit_autorefresh import st_autorefresh
from datetime import datetime
import os

# -----------------------------------------------------------------------------
# CONFIG
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="HAB Monitoring Dashboard",
    page_icon="🐟",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st_autorefresh(interval=15000, key="datarefresh")

# -----------------------------------------------------------------------------
# CONSTANTS
# -----------------------------------------------------------------------------
THINGSPEAK_URL = "https://api.thingspeak.com/channels/3293252/feeds.json?results=50"

TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "YOUR_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "YOUR_AUTH_TOKEN")
TWILIO_FROM = os.getenv("TWILIO_FROM", "YOUR_TWILIO_PHONE_NUMBER")
TWILIO_TO = os.getenv("TWILIO_TO", "YOUR_TARGET_PHONE_NUMBER")

THRESHOLDS = {
    'Turbidity': (50, 300),
    'Temperature': (28, 32),
    'TDS': (600, 900),
    'pH': (8, 9.5)
}

PARAM_UNITS = {
    'Turbidity': 'NTU',
    'Temperature': '°C',
    'TDS': 'ppm',
    'pH': ''
}

# -----------------------------------------------------------------------------
# HELPERS
# -----------------------------------------------------------------------------
def check_status(value, param_name):
    if pd.isna(value):
        return "UNKNOWN"
    _, max_val = THRESHOLDS.get(param_name, (0, float('inf')))
    return "SAFE" if value <= max_val else "DANGER"


def send_sms(message):
    # Safe mock mode
    if "YOUR_" in TWILIO_ACCOUNT_SID or not TWILIO_ACCOUNT_SID:
        print(f"[MOCK SMS] {message}")
        return

    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        client.messages.create(
            body=message,
            from_=TWILIO_FROM,
            to=TWILIO_TO
        )
    except Exception as e:
        print(f"[Twilio Error] {e}")


# -----------------------------------------------------------------------------
# DATA FETCH (FIXED: NO st.stop inside cache)
# -----------------------------------------------------------------------------
@st.cache_data(ttl=15)
def fetch_and_clean_data():
    try:
        response = requests.get(THINGSPEAK_URL, timeout=10)
        response.raise_for_status()
        data = response.json()
        feeds = data.get('feeds', [])
    except Exception:
        return None

    if not feeds:
        return None

    df = pd.DataFrame(feeds)

    df = df.rename(columns={
        'created_at': 'Timestamp',
        'field1': 'Turbidity',
        'field2': 'Temperature',
        'field3': 'TDS',
        'field4': 'pH'
    })

    expected_cols = ['Timestamp', 'Turbidity', 'Temperature', 'TDS', 'pH']
    for col in expected_cols:
        if col not in df.columns:
            df[col] = None

    df = df[expected_cols]

    df['Timestamp'] = pd.to_datetime(df['Timestamp'], errors='coerce')

    # SAFE numeric conversion
    for col in ['Turbidity', 'Temperature', 'TDS', 'pH']:
        df[col] = pd.to_numeric(df[col], errors='coerce')

    # Cleaning rules
    df.loc[df['Turbidity'] == 0, 'Turbidity'] = None
    df.loc[df['Temperature'] == -127, 'Temperature'] = None

    for col in ['Turbidity', 'Temperature', 'TDS', 'pH']:
        df.loc[df[col] < 0, col] = None

    df = df.ffill()
    df = df.dropna(subset=['Turbidity', 'Temperature', 'TDS', 'pH'])

    return df


# -----------------------------------------------------------------------------
# MAIN APP
# -----------------------------------------------------------------------------
def main():
    st.title("🦠 HAB Monitoring Dashboard")

    df = fetch_and_clean_data()

    # FIXED: Proper error handling OUTSIDE cache
    if df is None:
        st.error("Failed to fetch data from ThingSpeak")
        st.stop()

    if df.empty:
        st.warning("No data received from ThingSpeak")
        st.stop()

    latest = df.iloc[-1]
    last_updated = latest['Timestamp'].strftime("%Y-%m-%d %H:%M:%S UTC")

    st.markdown(f"**Last Updated:** `{last_updated}`")

    # SESSION STATE
    if 'alert_state' not in st.session_state:
        st.session_state.alert_state = {k: 'SAFE' for k in THRESHOLDS}

    current_status = {}
    new_alerts = []
    failed = []

    for param in THRESHOLDS:
        val = latest[param]
        status = check_status(val, param)
        prev = st.session_state.alert_state[param]

        current_status[param] = status

        if status == 'DANGER':
            failed.append(param)
            if prev == 'SAFE':
                new_alerts.append(f"{param}: {val:.2f}")
                st.session_state.alert_state[param] = 'DANGER'
        else:
            st.session_state.alert_state[param] = 'SAFE'

    # SYSTEM STATUS
    if not failed:
        st.success("SYSTEM SAFE")
    elif len(failed) < 3:
        st.warning(f"WARNING: {', '.join(failed)}")
    else:
        st.error("CRITICAL CONDITION")

    if new_alerts:
        send_sms("ALERT:\n" + "\n".join(new_alerts))

    # METRICS
    cols = st.columns(4)
    for i, param in enumerate(THRESHOLDS):
        val = latest[param]
        cols[i].metric(param, f"{val:.2f}")

    st.markdown("---")

    # CHARTS
    st.subheader("📊 Trends")

    for param in THRESHOLDS:
        fig = px.line(df, x='Timestamp', y=param, template="plotly_dark")
        st.plotly_chart(fig, use_container_width=True)


if __name__ == "__main__":
    main()