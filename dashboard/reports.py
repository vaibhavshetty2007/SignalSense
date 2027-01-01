"""Comparison summary and downloadable simulation data."""

import pandas as pd
import streamlit as st

from utils.scenarios import classify_traffic


def render(result: dict | None) -> None:
    if not result:
        st.info("Run a simulation to generate a report.")
        return
    fixed, adaptive = result["fixed"], result["adaptive"]
    wait_delta = fixed["average_wait_seconds"] - adaptive["average_wait_seconds"]
    pct = wait_delta / fixed["average_wait_seconds"] * 100 if fixed["average_wait_seconds"] else 0.0
    winner = "Adaptive" if wait_delta > 0 else "Fixed" if wait_delta < 0 else "Tie"
    st.subheader("Comparison summary")
    st.write(f"**{winner}** had the lower average wait for this generated traffic sample ({pct:+.1f}% change in adaptive wait vs fixed). Traffic demand classification: **{classify_traffic(result['rates'])}**.")
    table = pd.DataFrame([fixed, adaptive], index=["Fixed", "Adaptive"]).rename_axis("strategy").reset_index()
    st.dataframe(table, hide_index=True, use_container_width=True)
    st.download_button("Download comparison metrics (CSV)", table.to_csv(index=False).encode(), "signalsense_metrics.csv", "text/csv")
    both = pd.concat([result["fixed_trace"], result["adaptive_trace"]], ignore_index=True)
    st.download_button("Download per-second simulation results (CSV)", both.to_csv(index=False).encode(), "signalsense_trace.csv", "text/csv")
    st.caption("Average wait is total completed-vehicle waiting time divided by vehicles served. Queue metrics are sampled once per second. Throughput is served vehicles per simulated minute. Remaining vehicles are those still queued at the end.")
