from datetime import datetime, timedelta, timezone

from stormtracker.delivery import DeliveryConfig, add_delivery_faults
from stormtracker.events import WeatherEvent
from stormtracker.validation import duplicate_status, invalid_reasons

START = datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc)
EVENTS = [
    WeatherEvent("ST-0001", START + timedelta(minutes=minute), 77.0, 110.0, 0.2)
    for minute in range(100)
]


def test_rate_zero_changes_nothing():
    assert list(add_delivery_faults(EVENTS, DeliveryConfig(), seed=42)) == EVENTS


def test_every_event_arrives_twice():
    config = DeliveryConfig(duplicate_rate=1.0)
    received = list(add_delivery_faults(EVENTS, config, seed=42))

    assert len(received) == 200
    assert received[0] == received[1] == EVENTS[0]
    assert received[2] == EVENTS[1]


def test_conflicting_copy_arrives_after_the_original():
    config = DeliveryConfig(conflict_rate=1.0)
    received = list(add_delivery_faults(EVENTS, config, seed=42))

    assert len(received) == 200
    original, copy = received[0], received[1]
    assert original == EVENTS[0]

    accepted = {(original.station_id, original.event_time): original}
    assert duplicate_status(copy, accepted) == "conflict"
    assert invalid_reasons(copy) == []  # valid, but it disagrees with the first
