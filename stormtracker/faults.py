"""Sensor faults: turn a clean event stream into a faulty one.

The faults are added after the events are produced, so the weather stays the
same whether faults are switched on or not.
"""

import logging
import math
import random
from collections import Counter
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, replace

from stormtracker.events import WeatherEvent

MEASUREMENTS = ["wind_speed_kmh", "wind_gusts_kmh", "precipitation_mm"]

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class FaultConfig:
    """How often each sensor fault happens: 0.0 is never, 1.0 is always.

    Attributes:
        missing_value_rate: One measurement is None. The event stays valid.
        missing_event_rate: The event is not sent at all.
        negative_value_rate: The gusts are negative.
        low_gusts_rate: The gusts are lower than the wind speed.
        not_finite_rate: The gusts are not a number.
        missing_time_zone_rate: The event time has no time zone.
        unknown_station_rate: The event has a station ID that does not exist.
    """

    missing_value_rate: float = 0.0
    missing_event_rate: float = 0.0
    negative_value_rate: float = 0.0
    low_gusts_rate: float = 0.0
    not_finite_rate: float = 0.0
    missing_time_zone_rate: float = 0.0
    unknown_station_rate: float = 0.0


def add_faults(
    events: Iterable[WeatherEvent], config: FaultConfig, seed: int
) -> Iterator[WeatherEvent]:
    """Pass on events and add sensor faults to some of them.

    One event can get several faults. A later fault can overwrite the values of
    an earlier one.

    Args:
        events: The clean events.
        config: How often each fault happens.
        seed: The same seed gives the same faults.

    Yields:
        The events, some of them faulty. Missing events are left out.
    """
    generator = random.Random(f"{seed}-sensor-faults")
    counts = Counter()
    for event in events:
        if generator.random() < config.missing_event_rate:
            counts["missing event"] += 1
            continue
        if generator.random() < config.missing_value_rate:
            name = generator.choice(MEASUREMENTS)
            event = replace(event, **{name: None})
            counts["missing value"] += 1
        if generator.random() < config.negative_value_rate:
            event = replace(event, wind_gusts_kmh=-1.0)
            counts["negative gusts"] += 1
        if generator.random() < config.low_gusts_rate:
            event = replace(event, wind_speed_kmh=80.0, wind_gusts_kmh=50.0)
            counts["low gusts"] += 1
        if generator.random() < config.not_finite_rate:
            event = replace(event, wind_gusts_kmh=math.nan)
            counts["not a number"] += 1
        if generator.random() < config.missing_time_zone_rate:
            event = replace(event, event_time=event.event_time.replace(tzinfo=None))
            counts["no time zone"] += 1
        if generator.random() < config.unknown_station_rate:
            event = replace(event, station_id="ST-0000")
            counts["unknown station"] += 1
        yield event
    logger.info("Sensor faults added: %s", dict(counts))
