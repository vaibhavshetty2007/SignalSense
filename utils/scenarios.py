"""Built-in traffic demand presets in vehicles per minute."""

SCENARIOS = {
    "Low Traffic": {"North": 5, "South": 4, "East": 4, "West": 3},
    "Moderate Traffic": {"North": 12, "South": 10, "East": 9, "West": 11},
    "Heavy Traffic": {"North": 28, "South": 26, "East": 25, "West": 27},
    "Unequal Traffic": {"North": 32, "South": 8, "East": 18, "West": 5},
    "Rush Hour": {"North": 38, "South": 35, "East": 30, "West": 33},
}


def classify_traffic(rates: dict[str, float]) -> str:
    total = sum(rates.values())
    return "Low" if total < 30 else "Moderate" if total < 70 else "Heavy"
