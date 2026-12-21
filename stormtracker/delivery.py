"""Delivery faults: what can happen to an event on its way to the engine."""

import heapq
import logging
import random
from collections import Counter
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, replace
from datetime import timedelta

from stormtracker.events import WeatherEvent

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class DeliveryConfig:
    """How often each delivery fault happens: 0.0 is never, 1.0 is always.

    Attributes:
        duplicate_rate: The same event arrives a second time.
        conflict_rate: A second event arrives with the same station and time,
            but different gusts.
        delay_rate: The event arrives late, so events are out of order.
        max_delay_minutes: A delayed event is 1 to this many minutes late.
    """

    duplicate_rate: float = 0.0
    conflict_rate: float = 0.0
    delay_rate: float = 0.0
    max_delay_minutes: int = 10


def add_delivery_faults(
    events: Iterable[WeatherEvent], config: DeliveryConfig, seed: int
) -> Iterator[WeatherEvent]:
    """Pass on events, and send some of them again.

    Args:
        events: The events to deliver.
        config: How often each fault happens.
        seed: The same seed gives the same faults.

    Yields:
        Every event, some followed by a duplicate or a conflicting copy.
    """
    generator = random.Random(f"{seed}-delivery")
    counts = Counter()
    for event in events:
        yield event
        if generator.random() < config.duplicate_rate:
            counts["duplicate"] += 1
            yield event
        if generator.random() < config.conflict_rate:
            counts["conflict"] += 1
            yield replace(event, wind_gusts_kmh=200.0)
    logger.info("Delivery faults added: %s", dict(counts))


def add_delays(
    events: Iterable[WeatherEvent], config: DeliveryConfig, seed: int
) -> Iterator[WeatherEvent]:
    """Hold some events back and send them later.

    A delayed event waits until the stream has passed its arrival time, which
    is its event time plus the delay. Events without a time zone are never
    delayed, because their time cannot be compared.

    Args:
        events: The events, in the order of their event time.
        config: How many events are delayed, and for how long.
        seed: The same seed gives the same delays.

    Yields:
        All events, in the order in which they arrive.
    """
    generator = random.Random(f"{seed}-delays")
    waiting = []  # a heap of (arrival time, number, event)
    delayed = 0
    for number, event in enumerate(events):
        if event.event_time.tzinfo is None:
            yield event
            continue
        while waiting and waiting[0][0] < event.event_time:
            yield heapq.heappop(waiting)[2]
        if generator.random() < config.delay_rate:
            minutes = generator.randint(1, config.max_delay_minutes)
            arrival = event.event_time + timedelta(minutes=minutes)
            heapq.heappush(waiting, (arrival, number, event))
            delayed += 1
        else:
            yield event
    while waiting:
        yield heapq.heappop(waiting)[2]
    logger.info("Delayed events: %s", delayed)
