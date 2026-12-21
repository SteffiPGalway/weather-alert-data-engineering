"""Run a small simulation and show its log.

Usage:
    python -m stormtracker.run_simulator
    python -m stormtracker.run_simulator --debug
    python -m stormtracker.run_simulator --faults
"""

import logging
import sys
from datetime import datetime, timezone

from stormtracker.delivery import DeliveryConfig, add_delays, add_delivery_faults
from stormtracker.faults import FaultConfig, add_faults
from stormtracker.simulator import SimulatedStorm, generate_events, make_stations

logger = logging.getLogger(__name__)


def main() -> None:
    level = logging.DEBUG if "--debug" in sys.argv else logging.INFO
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(message)s")

    seed = 42
    logger.info("Seed %s", seed)
    stations = make_stations(count=3, seed=seed, columns=3)
    storms = [
        SimulatedStorm(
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
        ),
        SimulatedStorm(
            40,
            0,
            -60,
            0,
            30,
            90,
            start_minute=30,
            grow_minutes=10,
            stay_minutes=10,
            weaken_minutes=10,
        ),
    ]
    start = datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc)

    events = generate_events(stations, storms, start, minutes=91)
    if "--faults" in sys.argv:
        config = FaultConfig(
            missing_value_rate=0.02,
            missing_event_rate=0.02,
            negative_value_rate=0.02,
            low_gusts_rate=0.02,
            not_finite_rate=0.02,
            missing_time_zone_rate=0.02,
            unknown_station_rate=0.02,
        )
        logger.info("%s", config)
        events = add_faults(events, config, seed)

        delivery = DeliveryConfig(
            duplicate_rate=0.02, conflict_rate=0.02, delay_rate=0.02
        )
        logger.info("%s", delivery)
        events = add_delivery_faults(events, delivery, seed)
        events = add_delays(events, delivery, seed)

    for _ in events:
        pass  # nothing uses the events yet; the engine will in M3


if __name__ == "__main__":
    main()
