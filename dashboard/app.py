from __future__ import annotations

import pandas as pd
import streamlit as st

from clawdguard.storage import SQLiteEventLogger

st.set_page_config(page_title="ClawdGuard Dashboard", layout="wide")
st.title("ClawdGuard Dashboard")

logger = SQLiteEventLogger()
events = logger.events(limit=1000)
data = [
    {
        "timestamp": event.timestamp,
        "request_id": event.request_id,
        "stage": event.stage,
        "inspector": event.inspector_name,
        "verdict": event.verdict,
        "confidence": event.confidence,
        "latency_ms": event.latency_ms,
        "reason": event.reason,
        "input_excerpt": event.input_excerpt,
        "output_excerpt": event.output_excerpt,
    }
    for event in events
]
df = pd.DataFrame(data)

if df.empty:
    st.info("No inspection events yet. Run `clawdguard demo` or send requests to the API.")
    st.stop()

requests = df["request_id"].nunique()
blocked_requests = df.loc[df["verdict"] == "block", "request_id"].nunique()
block_rate = blocked_requests / requests if requests else 0

col1, col2, col3 = st.columns(3)
col1.metric("Total requests", requests)
col2.metric("Blocked requests", blocked_requests)
col3.metric("Block rate", f"{block_rate:.1%}")

stage_breakdown = df[df["verdict"] == "block"].groupby("stage").size()
inspector_breakdown = df[df["verdict"] == "block"].groupby("inspector").size()
left, right = st.columns(2)
left.subheader("Blocks by stage")
left.bar_chart(stage_breakdown)
right.subheader("Blocks by inspector")
right.bar_chart(inspector_breakdown)

st.subheader("Block rate over time")
time_df = df.copy()
time_df["minute"] = pd.to_datetime(time_df["timestamp"]).dt.floor("min")
minute = time_df.groupby("minute").agg(
    requests=("request_id", "nunique"),
    blocks=("verdict", lambda s: (s == "block").sum()),
)
minute["block_rate"] = minute["blocks"] / minute["requests"].clip(lower=1)
st.line_chart(minute["block_rate"])

st.subheader("Recent events")
verdicts = st.multiselect(
    "Filter verdicts", sorted(df["verdict"].unique()), default=sorted(df["verdict"].unique())
)
st.dataframe(df[df["verdict"].isin(verdicts)], use_container_width=True, hide_index=True)
