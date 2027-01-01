"""Reproducible vehicle-arrival generation shared by every controller."""

from __future__ import annotations

import numpy as np

APPROACHES = ("North", "South", "East", "West")


def generate_arrivals(duration: int, rates: dict[str, float], seed: int) -> np.ndarray:
    """Return a (seconds, approaches) array of Poisson vehicle arrivals.

    Rates are vehicles per minute; the generated integer array is reused by
    every strategy in a comparison to keep the experiment fair.
    """
    if duration < 1:
        raise ValueError("duration must be at least one second")
    if set(rates) != set(APPROACHES) or any(v < 0 for v in rates.values()):
        raise ValueError("rates must contain four non-negative approach rates")
    rng = np.random.default_rng(seed)
    means = np.array([rates[name] / 60 for name in APPROACHES], dtype=float)
    return rng.poisson(means, size=(duration, len(APPROACHES)))
