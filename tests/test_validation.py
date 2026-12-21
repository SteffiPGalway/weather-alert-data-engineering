from datetime import datetime, timedelta, timezone

from stormtracker.events import WeatherEvent
from stormtracker.validation import (
    duplicate_status,
    invalid_reasons,
    is_known_station,
    is_too_late,
)

TEN_UTC = datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc)
NO_TIME_ZONE = datetime(2026, 12, 15, 10, 0)
KNOWN_STATION_IDS = {"ST-0001", "ST-0002"}
FIRST_EVENT = WeatherEvent(
    station_id="ST-0001",
    event_time=TEN_UTC,
    wind_speed_kmh=85.0,
    wind_gusts_kmh=110.0,
    precipitation_mm=2.0,
)
ACCEPTED_EVENTS = {("ST-0001", TEN_UTC): FIRST_EVENT}

NEWEST_TIME = datetime(2026, 12, 15, 10, 8, tzinfo=timezone.utc)
ALLOWED_DELAY = timedelta(minutes=5)


def test_one_missing_value_is_valid():
    event = WeatherEvent(
        station_id="ST-0001",
        event_time=TEN_UTC,
        wind_speed_kmh=85.0,
        wind_gusts_kmh=110.0,
        precipitation_mm=None,
    )
    assert invalid_reasons(event) == []


def test_no_measurements_is_rejected():
    event = WeatherEvent(
        station_id="ST-0001",
        event_time=TEN_UTC,
        wind_speed_kmh=None,
        wind_gusts_kmh=None,
        precipitation_mm=None,
    )
    assert invalid_reasons(event) == ["event has no measurements"]


def test_wind_speed_negative():
    event = WeatherEvent(
        station_id="ST-0001",
        event_time=TEN_UTC,
        wind_speed_kmh=-85.0,
        wind_gusts_kmh=110.0,
        precipitation_mm=10,
    )
    assert invalid_reasons(event) == ["wind speed cannot be negative"]


def test_wind_gusts_negative():
    event = WeatherEvent(
        station_id="ST-0001",
        event_time=TEN_UTC,
        wind_speed_kmh=None,
        wind_gusts_kmh=-40.0,
        precipitation_mm=10,
    )
    assert invalid_reasons(event) == ["wind gusts cannot be negative"]


def test_rain_negative():
    event = WeatherEvent(
        station_id="ST-0001",
        event_time=TEN_UTC,
        wind_speed_kmh=85.0,
        wind_gusts_kmh=110.0,
        precipitation_mm=-10,
    )
    assert invalid_reasons(event) == ["precipitation cannot be negative"]


def test_gusts_lower_speed():
    event = WeatherEvent(
        station_id="ST-0001",
        event_time=TEN_UTC,
        wind_speed_kmh=85.0,
        wind_gusts_kmh=40.0,
        precipitation_mm=10,
    )
    assert invalid_reasons(event) == ["wind gusts are lower than wind speed"]


def test_missing_time_zone():
    event = WeatherEvent(
        station_id="ST-0001",
        event_time=NO_TIME_ZONE,
        wind_speed_kmh=85,
        wind_gusts_kmh=100.0,
        precipitation_mm=10,
    )
    assert invalid_reasons(event) == ["event_time has no time zone"]


def test_zero_is_valid():
    event = WeatherEvent(
        station_id="ST-0001",
        event_time=TEN_UTC,
        wind_speed_kmh=0.0,
        wind_gusts_kmh=0.0,
        precipitation_mm=0.0,
    )
    assert invalid_reasons(event) == []


def test_missing_time():
    event = WeatherEvent(
        station_id="ST-0001",
        event_time=None,
        wind_speed_kmh=85.0,
        wind_gusts_kmh=110.0,
        precipitation_mm=0.0,
    )
    assert invalid_reasons(event) == ["event_time is missing"]


def test_known_station():
    event = WeatherEvent(
        station_id="ST-0001",
        event_time=TEN_UTC,
        wind_speed_kmh=85.0,
        wind_gusts_kmh=110.0,
        precipitation_mm=0.0,
    )
    assert is_known_station(event, KNOWN_STATION_IDS) is True


def test_unknown_station():
    event = WeatherEvent(
        station_id="ST-9999",
        event_time=TEN_UTC,
        wind_speed_kmh=85.0,
        wind_gusts_kmh=110.0,
        precipitation_mm=0.0,
    )
    assert is_known_station(event, KNOWN_STATION_IDS) is False


def test_new_event():
    event = WeatherEvent(
        station_id="ST-0002",
        event_time=TEN_UTC,
        wind_speed_kmh=85.0,
        wind_gusts_kmh=110.0,
        precipitation_mm=2.0,
    )
    assert duplicate_status(event, ACCEPTED_EVENTS) == "new"


def test_duplicate_event():
    event = WeatherEvent(
        station_id="ST-0001",
        event_time=TEN_UTC,
        wind_speed_kmh=85.0,
        wind_gusts_kmh=110.0,
        precipitation_mm=2.0,
    )
    assert duplicate_status(event, ACCEPTED_EVENTS) == "duplicate"


def test_conflicting_event():
    event = WeatherEvent(
        station_id="ST-0001",
        event_time=TEN_UTC,
        wind_speed_kmh=40.0,
        wind_gusts_kmh=60.0,
        precipitation_mm=2.0,
    )
    assert duplicate_status(event, ACCEPTED_EVENTS) == "conflict"


def test_event_in_time():
    event = WeatherEvent(
        station_id="ST-0001",
        event_time=datetime(2026, 12, 15, 10, 5, tzinfo=timezone.utc),
        wind_speed_kmh=40.0,
        wind_gusts_kmh=60.0,
        precipitation_mm=2.0,
    )
    assert is_too_late(event, NEWEST_TIME, ALLOWED_DELAY) is False


def test_event_exactly_at_limit():
    event = WeatherEvent(
        station_id="ST-0001",
        event_time=datetime(2026, 12, 15, 10, 3, tzinfo=timezone.utc),
        wind_speed_kmh=40.0,
        wind_gusts_kmh=60.0,
        precipitation_mm=2.0,
    )
    assert is_too_late(event, NEWEST_TIME, ALLOWED_DELAY) is False


def test_event_too_late():
    event = WeatherEvent(
        station_id="ST-0001",
        event_time=datetime(2026, 12, 15, 10, 1, tzinfo=timezone.utc),
        wind_speed_kmh=40.0,
        wind_gusts_kmh=60.0,
        precipitation_mm=2.0,
    )
    assert is_too_late(event, NEWEST_TIME, ALLOWED_DELAY) is True


def test_not_finite_values_are_rejected():
    nan = float("nan")
    infinity = float("inf")

    speed = WeatherEvent("ST-0001", TEN_UTC, nan, 110.0, 2.0)
    assert invalid_reasons(speed) == ["wind speed is not a finite number"]

    gusts = WeatherEvent("ST-0001", TEN_UTC, 85.0, infinity, 2.0)
    assert invalid_reasons(gusts) == ["wind gusts are not a finite number"]

    rain = WeatherEvent("ST-0001", TEN_UTC, 85.0, 110.0, nan)
    assert invalid_reasons(rain) == ["precipitation is not a finite number"]
