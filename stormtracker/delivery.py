import heapq
import random
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, replace
from datetime import timedelta

from stormtracker.events import WeatherEvent


@dataclass(frozen=True)
class DeliveryConfig:
    duplicate_rate: float = 0.0
    conflict_rate: float = 0.0
    delay_rate: float = 0.0
    max_delay_minutes: int = 10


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


def add_delays(
    events: Iterable[WeatherEvent], config: DeliveryConfig, seed: int
) -> Iterator[WeatherEvent]:
    generator = random.Random(f"{seed}-delays")
    waiting = []  # the waiting room: (arrival time, number, event)
    for number, event in enumerate(events):
        if event.event_time.tzinfo is None:  # broken by a sensor fault
            yield event
            continue
        # First let out everyone whose waiting time is over.
        while (
            waiting and waiting[0][0] < event.event_time
        ):  # gap 1: the time we've reached now
            yield heapq.heappop(waiting)[2]
        if generator.random() < config.delay_rate:
            minutes = generator.randint(1, config.max_delay_minutes)
            arrival = event.event_time + timedelta(minutes=minutes)
            heapq.heappush(waiting, (arrival, number, event))
        else:
            yield event
    while waiting:  # the simulation is over: let out the rest
        yield heapq.heappop(waiting)[2]
