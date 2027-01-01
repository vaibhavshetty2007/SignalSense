"""Interactive performance charts."""

import pandas as pd
import plotly.express as px
import streamlit as st


def render(result: dict | None) -> None:
    if not result:
        st.info("Run a simulation to view performance analytics.")
        return
    traces = pd.concat([result["fixed_trace"], result["adaptive_trace"]], ignore_index=True)
    metrics = pd.DataFrame([{"Strategy": "Fixed", **result["fixed"]}, {"Strategy": "Adaptive", **result["adaptive"]}])
    left, right = st.columns(2)
    left.plotly_chart(px.line(traces, x="second", y="total_queue", color="strategy", title="Total queue length over time"), use_container_width=True)
    right.plotly_chart(px.line(traces, x="second", y="total_served", color="strategy", title="Cumulative vehicles served"), use_container_width=True)
    st.plotly_chart(px.bar(metrics, x="Strategy", y="average_wait_seconds", title="Average wait per served vehicle (seconds)", color="Strategy"), use_container_width=True)
    st.dataframe(metrics.set_index("Strategy").T, use_container_width=True)
