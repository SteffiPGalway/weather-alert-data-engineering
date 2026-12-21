import random
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, replace

from stormtracker.events import WeatherEvent


@dataclass(frozen=True)
class DeliveryConfig:
    duplicate_rate: float = 0.0
    conflict_rate: float = 0.0


def add_delivery_faults(
    events: Iterable[WeatherEvent], config: DeliveryConfig, seed: int
) -> Iterator[WeatherEvent]:
    generator = random.Random(f"{seed}-delivery")
    for event in events:
        yield event
        if generator.random() < config.duplicate_rate:
            yield event
        if generator.random() < config.conflict_rate:
            event = replace(event, wind_gusts_kmh=200.0)
            yield event
