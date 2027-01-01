"""SignalSense Streamlit application."""

import streamlit as st

from dashboard import analytics, overview, reports, visualization
from simulation.simulation_engine import SimulationConfig, run_comparison
from simulation.traffic_generator import APPROACHES
from utils.scenarios import SCENARIOS

st.set_page_config(page_title="SignalSense", page_icon="🚦", layout="wide")
st.markdown("""<style>
.stApp {background: #0b1220; color: #e5edf7}
[data-testid="stMetric"] {background: #111c2e; padding: 16px; border: 1px solid #203149; border-radius: 14px}
section[data-testid="stSidebar"] {background: #0e1727}
</style>""", unsafe_allow_html=True)

st.sidebar.title("🚦 SignalSense")
page = st.sidebar.radio("Navigate", ["Overview", "Traffic Simulation", "Live Visualization", "Performance Analytics", "Reports"])
if "result" not in st.session_state:
    st.session_state.result = None

if page == "Traffic Simulation":
    st.title("Traffic simulation")
    scenario = st.selectbox("Starting scenario", list(SCENARIOS))
    defaults = SCENARIOS[scenario]
    with st.form("simulation_controls"):
        duration = st.slider("Simulation duration (seconds)", 60, 3600, 900, 60)
        cols = st.columns(4)
        rates = {name: cols[i].number_input(f"{name} arrivals / minute", min_value=0.0, max_value=120.0, value=float(defaults[name]), step=1.0) for i, name in enumerate(APPROACHES)}
        c1, c2, c3 = st.columns(3)
        fixed_green = c1.slider("Fixed green (seconds)", 5, 60, 20)
        min_green = c2.slider("Adaptive minimum green", 3, 30, 8)
        max_green = c3.slider("Adaptive maximum green", min_green, 90, max(35, min_green))
        c4, c5, c6 = st.columns(3)
        service = c4.number_input("Vehicles served per green second", 1, 10, 1)
        yellow = c5.slider("Yellow interval (seconds)", 0, 10, 3)
        seed = c6.number_input("Random seed", 0, 2_147_483_647, 42)
        submitted = st.form_submit_button("Run comparison", type="primary", use_container_width=True)
    if submitted:
        config = SimulationConfig(duration, rates, fixed_green, min_green, max_green, float(service), yellow, 1, int(seed))
        with st.spinner("Simulating both strategies against the same traffic sample…"):
            st.session_state.result = run_comparison(config)
        st.success("Simulation complete. Open Analytics and Reports to explore the results.")
    if st.session_state.result:
        st.write("Last run ready. Change the controls and run again to replace it.")
elif page == "Overview":
    overview.render(st.session_state.result)
elif page == "Live Visualization":
    st.title("Live simulation visualization")
    strategy = st.radio("Controller trace", ["Adaptive", "Fixed"], horizontal=True)
    result = st.session_state.result
    visualization.render(result["adaptive_trace" if strategy == "Adaptive" else "fixed_trace"] if result else None)
elif page == "Performance Analytics":
    st.title("Performance analytics")
    analytics.render(st.session_state.result)
else:
    st.title("Simulation report")
    reports.render(st.session_state.result)
