"""Metric aggregation for one simulation run."""

from __future__ import annotations

import numpy as np


def calculate_metrics(arrivals: np.ndarray, served_by_step: list[int], queue_history: list[list[int]], waiting_seconds: list[int], duration: int) -> dict:
    arrived = int(arrivals.sum())
    served = int(sum(served_by_step))
    total_wait = int(sum(waiting_seconds))
    queue_array = np.asarray(queue_history, dtype=int)
    return {
        "vehicles_arrived": arrived,
        "vehicles_served": served,
        "average_wait_seconds": total_wait / served if served else 0.0,
        "total_wait_seconds": total_wait,
        "maximum_queue": int(queue_array.max()) if queue_array.size else 0,
        "average_queue": float(queue_array.mean()) if queue_array.size else 0.0,
        "throughput_per_minute": served / duration * 60,
        "vehicles_remaining": int(queue_array[-1].sum()) if queue_array.size else 0,
    }
