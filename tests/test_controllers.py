from simulation.adaptive_controller import AdaptiveController
from simulation.fixed_controller import FixedController


def test_fixed_controller_rotates_in_order():
    controller = FixedController()
    assert [controller.select([0] * 4, previous) for previous in range(4)] == [1, 2, 3, 0]


def test_adaptive_controller_selects_largest_and_bounds_green():
    controller = AdaptiveController(min_green=5, max_green=20, service_rate=1)
    assert controller.select([2, 8, 3, 1], 0) == 1
    assert controller.duration(0) == 5
    assert controller.duration(100) == 20


def test_adaptive_tie_break_rotates():
    controller = AdaptiveController()
    assert controller.select([0, 0, 0, 0], 0) == 1


def test_adaptive_does_not_repeat_the_previous_approach():
    controller = AdaptiveController()
    assert controller.select([1, 1, 1, 100], 3) != 3
