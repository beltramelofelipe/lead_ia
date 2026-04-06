"""
Streamlit monitoring dashboard.
Run: streamlit run src/monitoring/dashboard.py
"""
import streamlit as st
import httpx
import plotly.graph_objects as go

API_URL = "http://localhost:8000"


def fetch_metrics():
    try:
        resp = httpx.get(f"{API_URL}/health", timeout=5)
        return resp.json().get("metrics", {})
    except httpx.RequestError:
        return None


def main():
    st.set_page_config(page_title="LeadAI Monitor", layout="wide")
    st.title("LeadAI — Monitoring Dashboard")

    metrics = fetch_metrics()

    if not metrics or metrics.get("status") == "no_data":
        st.warning("No data available yet. Start qualifying leads first.")
        return

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Requests", metrics.get("total_requests", 0))
    col2.metric("Avg Latency", f"{metrics.get('latency', {}).get('avg_ms', 0):.0f}ms")
    col3.metric("Total Cost", f"${metrics.get('cost', {}).get('total_usd', 0):.4f}")
    col4.metric("Avg Tokens", metrics.get("tokens", {}).get("avg_per_request", 0))

    st.subheader("Latency Distribution")
    latency = metrics.get("latency", {})
    fig = go.Figure(data=[
        go.Bar(
            x=["Avg", "P50", "P95", "Max"],
            y=[
                latency.get("avg_ms", 0),
                latency.get("p50_ms", 0),
                latency.get("p95_ms", 0),
                latency.get("max_ms", 0),
            ],
        )
    ])
    fig.update_layout(yaxis_title="ms", height=300)
    st.plotly_chart(fig, use_container_width=True)

    alerts = metrics.get("recent_alerts", [])
    if alerts:
        st.subheader("Recent Alerts")
        for alert in alerts:
            st.error(f"**{alert['type']}**: {alert['value']} (threshold: {alert['threshold']})")
    else:
        st.success("No alerts")

    if st.button("Refresh"):
        st.rerun()


if __name__ == "__main__":
    main()
