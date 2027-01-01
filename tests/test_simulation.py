import numpy as np

from simulation.simulation_engine import SimulationConfig, run_comparison
from simulation.traffic_generator import APPROACHES, generate_arrivals


def test_seeded_arrivals_are_reproducible():
    rates = {name: 12 for name in APPROACHES}
    assert np.array_equal(generate_arrivals(120, rates, 7), generate_arrivals(120, rates, 7))


def test_both_strategies_share_arrivals_and_keep_counts_valid():
    result = run_comparison(SimulationConfig(duration=180, seed=11))
    assert np.array_equal(result["arrivals"], generate_arrivals(180, result["rates"], 11))
    for trace in (result["fixed_trace"], result["adaptive_trace"]):
        assert trace[[*APPROACHES]].to_numpy().min() >= 0
        assert trace["total_served"].is_monotonic_increasing


def test_zero_arrivals_are_safe():
    result = run_comparison(SimulationConfig(duration=60, rates={name: 0 for name in APPROACHES}))
    assert result["fixed"]["vehicles_arrived"] == 0
    assert result["adaptive"]["average_wait_seconds"] == 0
    assert result["adaptive"]["vehicles_remaining"] == 0


def test_zero_length_signal_transition_does_not_stall():
    config = SimulationConfig(duration=90, yellow_seconds=0, clearance_seconds=0,
                              rates={name: 0 for name in APPROACHES})
    result = run_comparison(config)
    assert result["fixed_trace"]["active_approach"].nunique() >= 2
