"""Discrete-time intersection simulation and fair strategy comparison."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from simulation.adaptive_controller import AdaptiveController
from simulation.fixed_controller import FixedController
from simulation.metrics import calculate_metrics
from simulation.traffic_generator import APPROACHES, generate_arrivals


@dataclass
class SimulationConfig:
    duration: int = 900
    rates: dict[str, float] | None = None
    fixed_green: int = 20
    adaptive_min_green: int = 8
    adaptive_max_green: int = 35
    service_rate: float = 1.0
    yellow_seconds: int = 3
    clearance_seconds: int = 1
    seed: int = 42

    def validated(self) -> "SimulationConfig":
        if self.duration < 1 or self.fixed_green < 1:
            raise ValueError("duration and fixed green time must be positive")
        if self.adaptive_min_green < 1 or self.adaptive_max_green < self.adaptive_min_green:
            raise ValueError("adaptive green bounds are invalid")
        if self.service_rate <= 0 or self.yellow_seconds < 0 or self.clearance_seconds < 0:
            raise ValueError("service rate must be positive and transition times non-negative")
        return self


def _run(arrivals: np.ndarray, config: SimulationConfig, controller, adaptive: bool) -> tuple[dict, pd.DataFrame]:
    queues: list[list[int]] = [[] for _ in APPROACHES]
    wait_values: list[list[int]] = [[] for _ in APPROACHES]
    queue_history: list[list[int]] = []
    served_by_step: list[int] = []
    rows = []
    active = 0
    phase_age = 0
    phase_duration = controller.duration(0)
    transition = 0
    for second in range(config.duration):
        for i, count in enumerate(arrivals[second]):
            queues[i].extend([second] * int(count))
        if phase_age >= phase_duration:
            if controller.transition_seconds == 0:
                phase_age = 0
                active = controller.select([len(q) for q in queues], active)
                phase_duration = controller.duration(len(queues[active]))
                signal = "Green"
            else:
                transition += 1
                signal = "Yellow" if transition <= controller.yellow_seconds else "Clearance"
                if transition == controller.transition_seconds:
                    phase_age = 0
                    transition = 0
                    active = controller.select([len(q) for q in queues], active)
                    phase_duration = controller.duration(len(queues[active]))
                else:
                    phase_age += 1
        else:
            signal = "Green"
        departures = 0
        green = signal == "Green"
        if green:
            departures = min(len(queues[active]), max(0, int(config.service_rate)))
            for _ in range(departures):
                arrived_at = queues[active].pop(0)
                wait_values[active].append(second - arrived_at)
            phase_age += 1
        lens = [len(q) for q in queues]
        served_by_step.append(departures)
        queue_history.append(lens)
        rows.append({"second": second, "active_approach": APPROACHES[active], "signal": signal,
                     "North": lens[0], "South": lens[1], "East": lens[2], "West": lens[3],
                     "served_this_second": departures, "total_served": sum(served_by_step),
                     "total_queue": sum(lens), "strategy": "Adaptive" if adaptive else "Fixed"})
    waits = [w for approach_waits in wait_values for w in approach_waits]
    metrics = calculate_metrics(arrivals, served_by_step, queue_history, waits, config.duration)
    return metrics, pd.DataFrame(rows)


def run_comparison(config: SimulationConfig) -> dict:
    """Run both strategies against the exact same seeded arrival matrix."""
    config = config.validated()
    rates = config.rates or {name: 12.0 for name in APPROACHES}
    arrivals = generate_arrivals(config.duration, rates, config.seed)
    common = dict(yellow_seconds=config.yellow_seconds, clearance_seconds=config.clearance_seconds)
    fixed = FixedController(green_seconds=config.fixed_green, **common)
    adaptive = AdaptiveController(config.adaptive_min_green, config.adaptive_max_green,
                                  config.service_rate, **common)
    fixed_metrics, fixed_trace = _run(arrivals, config, fixed, False)
    adaptive_metrics, adaptive_trace = _run(arrivals, config, adaptive, True)
    return {"arrivals": arrivals, "fixed": fixed_metrics, "adaptive": adaptive_metrics,
            "fixed_trace": fixed_trace, "adaptive_trace": adaptive_trace,
            "rates": rates, "config": config}
