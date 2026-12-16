from datetime import datetime, timezone

from stormtracker.events import Station, WeatherEvent
from stormtracker.storms import AlertChange, StormCell


STATIONS = [
    Station(station_id="ST-0001", latitude=47.38, longitude=8.54),
    Station(station_id="ST-0002", latitude=47.38, longitude=8.67),
    Station(station_id="ST-0003", latitude=47.38, longitude=8.80),
  ]


def at(minute: int) -> datetime:
    return datetime(2026, 12, 15, 10, minute, tzinfo=timezone.utc)


def make_event(station_id: str, minute: int, gusts: float) -> WeatherEvent:
    return WeatherEvent(
        station_id=station_id,
        event_time=at(minute),
        wind_speed_kmh=None,
        wind_gusts_kmh=gusts,
        precipitation_mm=None,
    )


EVENTS = [
    # 10:00
    make_event("ST-0001", 0, 15.0),
    make_event("ST-0002", 0, 10.0),
    make_event("ST-0003", 0, 15.0),
    # 10:10
    make_event("ST-0001", 10, 80.0),
    make_event("ST-0002", 10, 20.0),
    make_event("ST-0003", 10, 15.0),
    # 10:20
    make_event("ST-0001", 20, 90.0),
    make_event("ST-0002", 20, 125.0),
    make_event("ST-0003", 20, 30.0),
    # 10:30
    make_event("ST-0001", 30, 20.0),
    make_event("ST-0002", 30, 78.0),
    make_event("ST-0003", 30, 85.0),
    # 10:40
    make_event("ST-0001", 40, 15.0),
    make_event("ST-0002", 40, 20.0),
    make_event("ST-0003", 40, 20.0),
]


EXPECTED_STORM_CELLS = [
    StormCell(
        cell_id="CELL-0001",
        observed_at=at(10),
        station_ids=("ST-0001",),
        max_wind_speed_kmh=None,
        max_wind_gusts_kmh=80.0,
    ),
    StormCell(
        cell_id="CELL-0001",
        observed_at=at(20),
        station_ids=("ST-0001", "ST-0002"),
        max_wind_speed_kmh=None,
        max_wind_gusts_kmh=125.0,
    ),
    StormCell(
        cell_id="CELL-0001",
        observed_at=at(30),
        station_ids=("ST-0002", "ST-0003"),
        max_wind_speed_kmh=None,
        max_wind_gusts_kmh=85.0,
    ),
]


EXPECTED_ALERT_CHANGES = [
    AlertChange(
        alert_id="ALERT-0001",
        cell_id="CELL-0001",
        changed_at=at(10),
        change="opened",
        level="WARNING",
    ),
    AlertChange(
        alert_id="ALERT-0001",
        cell_id="CELL-0001",
        changed_at=at(20),
        change="escalated",
        level="SEVERE",
    ),
    AlertChange(
        alert_id="ALERT-0001",
        cell_id="CELL-0001",
        changed_at=at(30),
        change="de-escalated",
        level="WARNING",
    ),
    AlertChange(
        alert_id="ALERT-0001",
        cell_id="CELL-0001",
        changed_at=at(40),
        change="closed",
        level=None,
    ),
]
