import numpy as np

from simulation.metrics import calculate_metrics


def test_metrics_handle_empty_run():
    metrics = calculate_metrics(np.zeros((3, 4), dtype=int), [0, 0, 0], [[0] * 4] * 3, [], 3)
    assert metrics["vehicles_arrived"] == 0
    assert metrics["average_wait_seconds"] == 0
    assert metrics["throughput_per_minute"] == 0


def test_metrics_report_counts_and_queue():
    metrics = calculate_metrics(np.array([[2, 0, 0, 0]]), [1], [[1, 0, 0, 0]], [4], 1)
    assert metrics["vehicles_arrived"] == 2
    assert metrics["vehicles_served"] == 1
    assert metrics["vehicles_remaining"] == 1
    assert metrics["average_wait_seconds"] == 4
