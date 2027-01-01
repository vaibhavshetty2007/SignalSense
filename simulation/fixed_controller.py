"""Fixed-time signal timing policy."""

from dataclasses import dataclass

from simulation.traffic_generator import APPROACHES


@dataclass
class FixedController:
    green_seconds: int = 20
    yellow_seconds: int = 3
    clearance_seconds: int = 1

    def select(self, queues: list[int], previous: int) -> int:
        return (previous + 1) % len(APPROACHES)

    def duration(self, queue: int) -> int:
        return self.green_seconds

    @property
    def transition_seconds(self) -> int:
        return self.yellow_seconds + self.clearance_seconds
