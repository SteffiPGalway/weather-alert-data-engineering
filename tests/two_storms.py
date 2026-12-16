from stormtracker.events import Station
from stormtracker.storms import AlertChange, StormCell
from tests.moving_storm import at, make_event


STATIONS = [
    Station(station_id="ST-0001", latitude=47.38, longitude=8.54),
    Station(station_id="ST-0002", latitude=47.38, longitude=8.67),
    Station(station_id="ST-0003", latitude=47.38, longitude=8.80),
    Station(station_id="ST-0004", latitude=47.38, longitude=8.93),
    Station(station_id="ST-0005", latitude=47.38, longitude=9.06),
]


EVENTS = [
    make_event("ST-0001", 0, 90.0),
    make_event("ST-0002", 0, 80.0),
    make_event("ST-0003", 0, 15.0),
    make_event("ST-0004", 0, 85.0),
    make_event("ST-0005", 0, 110.0),
]


EXPECTED_STORM_CELLS = [
    StormCell(
        cell_id="CELL-0001",
        observed_at=at(0),
        station_ids=("ST-0001", "ST-0002"),
        max_wind_speed_kmh=None,
        max_wind_gusts_kmh=90.0,
    ),
    StormCell(
        cell_id="CELL-0002",
        observed_at=at(0),
        station_ids=("ST-0004", "ST-0005"),
        max_wind_speed_kmh=None,
        max_wind_gusts_kmh=110.0
    ),
]


EXPECTED_ALERT_CHANGES = [
    AlertChange(
        alert_id="ALERT-0001",
        cell_id="CELL-0001",
        changed_at=at(0),
        change="opened",
        level="WARNING",
    ),
    AlertChange(
        alert_id="ALERT-0002",
        cell_id="CELL-0002",
        changed_at=at(0),
        change="opened",
        level="SEVERE",
    ),
]