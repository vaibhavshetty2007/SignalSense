"""Time-scrubbable visualization of actual simulation trace data."""

import plotly.graph_objects as go
import streamlit as st


def render(trace) -> None:
    st.subheader("Intersection snapshot")
    if trace is None or trace.empty:
        st.info("Run a simulation to see its recorded intersection state.")
        return
    step = st.slider("Simulation time (seconds)", 0, len(trace) - 1, min(0, len(trace) - 1))
    row = trace.iloc[step]
    st.caption(f"Second {int(row['second'])} · {row['active_approach']} approach is {row['signal'].lower()}")
    fig = go.Figure()
    labels = ["North", "South", "East", "West"]
    counts = [int(row[x]) for x in labels]
    colors = ["#2dd4bf" if row["signal"] == "Green" and row["active_approach"] == x else "#fb7185" for x in labels]
    fig.add_trace(go.Bar(x=labels, y=counts, marker_color=colors, text=counts, textposition="outside"))
    fig.update_layout(height=330, yaxis_title="Vehicles waiting", margin=dict(t=20, b=20), showlegend=False)
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(trace.iloc[[step]][["second", "active_approach", "signal", *labels, "total_served"]], hide_index=True, use_container_width=True)
