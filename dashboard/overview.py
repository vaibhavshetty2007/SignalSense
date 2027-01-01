"""Overview page rendering."""

import streamlit as st


def render(result: dict | None) -> None:
    st.title("SignalSense")
    st.caption("Adaptive traffic signal simulation and optimization")
    st.write("Explore how queue-aware signal timing compares with a fixed cycle at a simulated four-way intersection.")
    st.info("Educational simulation only. It does not control real traffic signals or predict real-world traffic.")
    if result:
        a, b = result["fixed"], result["adaptive"]
        c1, c2, c3 = st.columns(3)
        c1.metric("Vehicles served · adaptive", a := b["vehicles_served"])
        c2.metric("Average wait · adaptive", f"{b['average_wait_seconds']:.1f} s")
        c3.metric("Vehicles remaining · adaptive", b["vehicles_remaining"])
        improvement = (result["fixed"]["average_wait_seconds"] - b["average_wait_seconds"])
        st.metric("Average wait change vs fixed", f"{improvement:+.1f} s")
    st.subheader("What the adaptive controller does")
    st.write("At the end of each green phase, it gives the next green to the approach with the largest queue. Green time scales with queue pressure and stays within configured bounds. Cyclic tie-breaking ensures every approach gets a turn.")
