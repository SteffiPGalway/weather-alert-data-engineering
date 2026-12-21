"""Run a small simulation and show its log.

Usage:
    python -m stormtracker.run_simulator
    python -m stormtracker.run_simulator --debug
"""

import logging
import sys
from datetime import datetime, timezone

from stormtracker.simulator import SimulatedStorm, generate_events, make_stations


def main() -> None:
    level = logging.DEBUG if "--debug" in sys.argv else logging.INFO
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(message)s")

    stations = make_stations(count=3, seed=42, columns=3)
    storm = SimulatedStorm(
        0,
        0,
        60,
        0,
        30,
        110,
        start_minute=10,
        grow_minutes=20,
        stay_minutes=30,
        weaken_minutes=20,
    )
    start = datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc)

    for _ in generate_events(stations, storm, start, minutes=91):
        pass  # nothing uses the events yet; the engine will in M3


if __name__ == "__main__":
    main()
