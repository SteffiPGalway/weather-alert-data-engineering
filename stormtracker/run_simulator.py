"""Run a small simulation and show its log.

Usage:
    python -m stormtracker.run_simulator
    python -m stormtracker.run_simulator --debug
    python -m stormtracker.run_simulator --faults
"""

import argparse
import logging
import time
from datetime import datetime, timezone

from stormtracker.delivery import DeliveryConfig, add_delays, add_delivery_faults
from stormtracker.faults import FaultConfig, add_faults
from stormtracker.simulator import SimulatedStorm, generate_events, make_stations

logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a simulation and show its log.")
    parser.add_argument("--stations", type=int, default=3, help="number of stations")
    parser.add_argument("--minutes", type=int, default=91, help="length in minutes")
    parser.add_argument("--seed", type=int, default=42, help="seed of the run")
    parser.add_argument("--faults", action="store_true", help="add all faults")
    parser.add_argument("--debug", action="store_true", help="log every event")
    args = parser.parse_args()
    level = logging.DEBUG if args.debug else logging.INFO
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(message)s")

    seed = args.seed
    logger.info("Seed %s", seed)
    stations = make_stations(count=args.stations, seed=seed)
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

    events = generate_events(stations, storms, start, minutes=args.minutes)
    if args.faults:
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

    started = time.perf_counter()
    received = sum(1 for _ in events)
    seconds = time.perf_counter() - started
    logger.info("Received %s events in %.1f seconds", received, seconds)


if __name__ == "__main__":
    main()
