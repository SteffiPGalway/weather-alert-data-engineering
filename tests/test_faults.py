import logging
from datetime import datetime, timezone

from stormtracker.events import WeatherEvent
from stormtracker.faults import FaultConfig, add_faults
from stormtracker.validation import invalid_reasons, is_known_station

EVENT = WeatherEvent(
    "ST-0001", datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc), 77.0, 110.0, 0.2
)
CLEAN = [EVENT] * 100


def count_missing(event):
    values = [event.wind_speed_kmh, event.wind_gusts_kmh, event.precipitation_mm]
    return values.count(None)


def test_rate_zero_changes_nothing():
    assert list(add_faults(CLEAN, FaultConfig(), seed=42)) == CLEAN


def test_rate_one_removes_one_value_from_every_event():
    config = FaultConfig(missing_value_rate=1.0)
    for event in add_faults(CLEAN, config, seed=42):
        assert count_missing(event) == 1
        assert invalid_reasons(event) == []


def test_same_seed_gives_same_faults():
    config = FaultConfig(missing_value_rate=0.5)
    first = list(add_faults(CLEAN, config, seed=42))
    assert first == list(add_faults(CLEAN, config, seed=42))
    assert first != list(add_faults(CLEAN, config, seed=7))


def test_missing_events_are_left_out():
    always = FaultConfig(missing_event_rate=1.0)
    assert list(add_faults(CLEAN, always, seed=42)) == []

    sometimes = FaultConfig(missing_event_rate=0.1)
    received = list(add_faults(CLEAN, sometimes, seed=42))
    assert 0 < len(received) < 100


def test_negative_values_are_invalid():
    config = FaultConfig(negative_value_rate=1.0)
    received = list(add_faults(CLEAN, config, seed=42))

    assert len(received) == 100  # nothing is lost
    for event in received:
        assert invalid_reasons(event) != []  # every event is rejected


def test_gusts_lower_than_wind_speed():
    config = FaultConfig(low_gusts_rate=1.0)
    for event in add_faults(CLEAN, config, seed=42):
        assert invalid_reasons(event) == ["wind gusts are lower than wind speed"]


def test_not_a_number():
    for event in add_faults(CLEAN, FaultConfig(not_finite_rate=1.0), seed=42):
        assert invalid_reasons(event) == ["wind gusts are not a finite number"]


def test_missing_time_zone():
    config = FaultConfig(missing_time_zone_rate=1.0)
    for event in add_faults(CLEAN, config, seed=42):
        assert invalid_reasons(event) == ["event_time has no time zone"]


def test_unknown_station():
    config = FaultConfig(unknown_station_rate=1.0)
    for event in add_faults(CLEAN, config, seed=42):
        assert not is_known_station(event, {"ST-0001"})
        assert invalid_reasons(event) == []


def test_faults_are_counted_in_the_log(caplog):
    caplog.set_level(logging.INFO)

    list(add_faults(CLEAN, FaultConfig(unknown_station_rate=1.0), seed=42))
    assert "Sensor faults added: {'unknown station': 100}" in caplog.text

    list(add_faults(CLEAN, FaultConfig(missing_event_rate=1.0), seed=42))
    assert "Sensor faults added: {'missing event': 100}" in caplog.text
