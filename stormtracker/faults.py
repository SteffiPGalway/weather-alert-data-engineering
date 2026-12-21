import math
import random
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, replace

from stormtracker.events import WeatherEvent

MEASUREMENTS = ["wind_speed_kmh", "wind_gusts_kmh", "precipitation_mm"]


@dataclass(frozen=True)
class FaultConfig:
    """How often each sensor fault happens: 0.0 is never, 1.0 is always."""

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
    """Pass on events and add sensor faults to some of them."""
    generator = random.Random(f"{seed}-sensor-faults")
    for event in events:
        if generator.random() < config.missing_event_rate:
            continue
        if generator.random() < config.missing_value_rate:
            name = generator.choice(MEASUREMENTS)
            event = replace(event, **{name: None})
        if generator.random() < config.negative_value_rate:
            event = replace(event, wind_gusts_kmh=-1.0)
        if generator.random() < config.low_gusts_rate:
            event = replace(event, wind_speed_kmh=80.0, wind_gusts_kmh=50.0)
        if generator.random() < config.not_finite_rate:
            event = replace(event, wind_gusts_kmh=math.nan)
        if generator.random() < config.missing_time_zone_rate:
            event = replace(event, event_time=event.event_time.replace(tzinfo=None))
        if generator.random() < config.unknown_station_rate:
            event = replace(event, station_id="ST-0000")
        yield event
