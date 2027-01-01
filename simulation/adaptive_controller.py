"""Transparent queue-pressure controller with bounded green phases."""

from dataclasses import dataclass

from simulation.traffic_generator import APPROACHES


@dataclass
class AdaptiveController:
    min_green: int = 8
    max_green: int = 35
    service_rate: float = 1.0
    yellow_seconds: int = 3
    clearance_seconds: int = 1

    def select(self, queues: list[int], previous: int) -> int:
        """Choose the largest queue, using cyclic order to break ties.

        Rotation excludes the prior approach so it cannot receive consecutive
        green phases, even when its queue remains the largest.
        """
        order = [(previous + offset) % len(APPROACHES) for offset in range(1, len(APPROACHES))]
        return max(order, key=lambda i: (queues[i], -order.index(i)))

    def duration(self, queue: int) -> int:
        demand_seconds = int(queue / max(self.service_rate, 0.1))
        return max(self.min_green, min(self.max_green, demand_seconds))

    @property
    def transition_seconds(self) -> int:
        return self.yellow_seconds + self.clearance_seconds
