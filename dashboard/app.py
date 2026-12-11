
import streamlit as st
import pandas as pd
import plotly.express as px
import json
from pathlib import Path

st.set_page_config(
    page_title="DDoS Detection System",
    page_icon="🛡️",
    layout="wide"
)

CSV_FILE = Path(__file__).resolve().parents[1] / "data" / "traffic.csv"


def load_data():

    if not CSV_FILE.exists():
        return pd.DataFrame()

    try:
        df = pd.read_csv(CSV_FILE)

        if df.empty:
            return df

        df["timestamp"] = pd.to_datetime(
            df["timestamp"], errors="coerce"
        )

        df = df.dropna(subset=["timestamp"])

        return df

    except (pd.errors.EmptyDataError, pd.errors.ParserError):
        return pd.DataFrame()


def parse_alerts(value):
    try:
        alerts = json.loads(value or "[]")
        return alerts if isinstance(alerts, list) else []
    except (TypeError, json.JSONDecodeError):
        return []


@st.fragment(run_every="3s")
def dashboard():

    st.title("🛡️ Network DDoS Detection System")
    st.caption("Real-time Network Intrusion Monitoring")

    df = load_data()

    if df.empty:
        st.warning("Waiting for network traffic...")
        return

    now = pd.Timestamp.now()
    recent = df[df["timestamp"] >= now - pd.Timedelta(seconds=10)]

    total_packets = len(df)
    current_pps = len(recent) / 10
    unique_ips = df["source_ip"].nunique()

    st.subheader("Network Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Packets", f"{total_packets:,}")
    c2.metric("Current PPS", f"{current_pps:.1f}")
    c3.metric("Unique Source IPs", unique_ips)
    c4.metric("Recent Packets", len(recent))

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("Protocol Distribution")

        protocol_counts = df["protocol"].value_counts()

        fig = px.pie(
            values=protocol_counts.values,
            names=protocol_counts.index,
            hole=0.5
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:

        st.subheader("Traffic Over Time")

        traffic = (
            df.set_index("timestamp")
            .resample("1s")
            .size()
            .reset_index(name="packets")
        )

        fig = px.line(
            traffic,
            x="timestamp",
            y="packets",
            title="Packets per second"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("Top Source IPs")

        top_sources = (
            df["source_ip"]
            .value_counts()
            .head(10)
            .reset_index()
        )

        top_sources.columns = ["Source IP", "Packets"]

        st.dataframe(
            top_sources,
            use_container_width=True,
            hide_index=True
        )

    with right:

        st.subheader("Security Alerts")

        all_alerts = []

        for _, row in df.iterrows():

            for alert in parse_alerts(row.get("alerts", "[]")):

                if isinstance(alert, dict):

                    all_alerts.append({
                        "Time": row["timestamp"],
                        "Source IP": row["source_ip"],
                        "Alert": alert.get("type", "Unknown"),
                        "Severity": alert.get("severity", "Unknown")
                    })

        if all_alerts:

            alerts_df = pd.DataFrame(all_alerts)

            latest = alerts_df.iloc[-1]

            severity = latest["Severity"]

            if severity == "HIGH":
                st.error(f"CRITICAL: {latest['Alert']}")
            elif severity == "MEDIUM":
                st.warning(f"WARNING: {latest['Alert']}")
            else:
                st.info(f"NOTICE: {latest['Alert']}")

            st.dataframe(
                alerts_df.tail(20).iloc[::-1],
                use_container_width=True,
                hide_index=True
            )

        else:
            st.success("No recorded detection alerts.")

    st.caption("Dashboard refreshes every 3 seconds.")


dashboard()
