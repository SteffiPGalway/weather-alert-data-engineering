import logging
from datetime import datetime, timedelta, timezone

from stormtracker.delivery import DeliveryConfig, add_delays, add_delivery_faults
from stormtracker.events import WeatherEvent
from stormtracker.validation import duplicate_status, invalid_reasons, is_too_late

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


def test_no_delays_by_default():
    assert list(add_delays(EVENTS, DeliveryConfig(), seed=42)) == EVENTS


def test_delayed_events_arrive_out_of_order_and_none_are_lost():
    received = list(add_delays(EVENTS, DeliveryConfig(delay_rate=0.3), seed=42))
    assert received != EVENTS
    assert sorted(received, key=lambda event: event.event_time) == EVENTS


def test_some_late_events_are_accepted_and_some_are_too_late():
    newest = START
    accepted_late = too_late = 0
    for event in add_delays(EVENTS, DeliveryConfig(delay_rate=0.3), seed=42):
        newest = max(newest, event.event_time)
        if is_too_late(event, newest, timedelta(minutes=5)):
            too_late += 1
        elif event.event_time < newest:
            accepted_late += 1
    assert accepted_late > 0 and too_late > 0


def test_event_without_time_zone_is_not_delayed():
    broken = WeatherEvent("ST-0001", datetime(2026, 12, 15, 10, 0), 77.0, 110.0, 0.2)
    config = DeliveryConfig(delay_rate=1.0)
    received = list(add_delays([broken] + EVENTS, config, seed=42))
    assert received[0] == broken and len(received) == 101


def test_delivery_faults_are_counted_in_the_log(caplog):
    caplog.set_level(logging.INFO)

    list(add_delivery_faults(EVENTS, DeliveryConfig(duplicate_rate=1.0), seed=42))
    assert "Delivery faults added: {'duplicate': 100}" in caplog.text

    list(add_delays(EVENTS, DeliveryConfig(delay_rate=1.0), seed=42))
    assert "Delayed events: 100" in caplog.text
