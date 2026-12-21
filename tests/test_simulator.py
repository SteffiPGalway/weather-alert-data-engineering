import logging
import math
from datetime import datetime, timedelta, timezone

import pytest
from stormtracker.events import Station, WeatherEvent
from stormtracker.simulator import (
    STORM_LIMIT_KMH,
    SimulatedStorm,
    distance_km,
    generate_events,
    grid_position,
    gusts_at,
    gusts_at_distance,
    gusts_from,
    is_alive,
    make_station_id,
    make_stations,
    make_weather_event,
    storm_end,
    storm_position,
    strength_at,
    to_coordinates,
    to_km,
)
from stormtracker.validation import invalid_reasons


def test_station_id():
    assert make_station_id(1) == "ST-0001"
    assert make_station_id(42) == "ST-0042"
    assert make_station_id(1000) == "ST-1000"


def test_grid_position():
    assert grid_position(1, columns=3) == (0, 0)
    assert grid_position(3, columns=3) == (0, 2)
    assert grid_position(4, columns=3) == (1, 0)
    assert grid_position(5, columns=3) == (1, 1)
    assert grid_position(7, columns=3) == (2, 0)


def test_to_coordinates():
    assert to_coordinates(0, 0) == (47.38, 8.54)
    latitude, longitude = to_coordinates(east_km=10, north_km=10)
    assert latitude == pytest.approx(47.470, abs=0.001)
    assert longitude == pytest.approx(8.673, abs=0.001)


def test_make_stations():
    stations = make_stations(count=4, seed=42, columns=3, max_shift_km=0)
    assert len(stations) == 4
    assert stations[0] == Station("ST-0001", 47.38, 8.54)
    assert stations[1].longitude == pytest.approx(8.673, abs=0.001)  # east of 1
    assert stations[1].latitude == 47.38
    assert stations[3].latitude == pytest.approx(47.470, abs=0.001)  # north of 1
    assert stations[3].longitude == 8.54


def test_same_seed_gives_same_stations():
    assert make_stations(count=9, seed=42) == make_stations(count=9, seed=42)
    assert make_stations(count=9, seed=42) != make_stations(count=9, seed=7)


def test_shift_stays_within_the_limit():
    grid = make_stations(count=100, seed=42, max_shift_km=0)
    shifted = make_stations(count=100, seed=42)
    for before, after in zip(grid, shifted):
        assert abs(after.latitude - before.latitude) <= 2 / 111
        assert abs(after.longitude - before.longitude) <= 2 / 75


def test_thousand_stations_have_unique_ids():
    stations = make_stations(count=1000, seed=42)
    assert len({station.station_id for station in stations}) == 1000


def test_storm_position():
    storm = SimulatedStorm(
        start_east_km=100,
        start_north_km=10,
        speed_east_kmh=-60,  # towards the west
        speed_north_kmh=30,  # towards the north
        radius_km=30,
        peak_gusts_kmh=110,
    )
    assert storm_position(storm, 0) == (100, 10)
    assert storm_position(storm, 60) == (40, 40)
    assert storm_position(storm, 10) == (90, 15)


def test_distance_km():
    assert distance_km(0, 0, 3, 4) == 5
    assert distance_km(3, 4, 0, 0) == 5
    assert distance_km(10, 10, 10, 30) == 20


def test_gusts_at_distance():
    storm = SimulatedStorm(0, 0, 60, 0, radius_km=30, peak_gusts_kmh=110)
    assert gusts_at_distance(storm, 0) == 110
    assert gusts_at_distance(storm, 10) == pytest.approx(78.3, abs=0.1)
    assert gusts_at_distance(storm, 20) == pytest.approx(46.7, abs=0.1)
    assert gusts_at_distance(storm, 30) == 15
    assert gusts_at_distance(storm, 100) == 15


def test_gusts_at():
    storm = SimulatedStorm(0, 0, 60, 0, radius_km=30, peak_gusts_kmh=110)
    # A place 10 km east of the start: the storm arrives, then moves away.
    assert gusts_at(storm, 10, 0, minutes=0) == pytest.approx(78.3, abs=0.1)
    assert gusts_at(storm, 10, 0, minutes=10) == 110
    assert gusts_at(storm, 10, 0, minutes=60) == 15
    # A place 20 km north of the storm's path never gets a storm.
    assert gusts_at(storm, 10, 20, minutes=10) == pytest.approx(46.7, abs=0.1)


def test_to_km():
    assert to_km(47.38, 8.54) == (0, 0)
    latitude, longitude = to_coordinates(east_km=30, north_km=20)
    east_km, north_km = to_km(latitude, longitude)
    assert east_km == pytest.approx(30)
    assert north_km == pytest.approx(20)


def test_make_weather_event():
    start = datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc)
    station = Station("ST-0001", 47.38, 8.54)
    storm = SimulatedStorm(0, 0, 60, 0, radius_km=30, peak_gusts_kmh=110)

    # The storm is right on the station.
    event = make_weather_event(station, [storm], start, minutes=0)
    assert event == WeatherEvent("ST-0001", start, 77.0, 110.0, 0.2)

    # One hour later the storm is far away.
    later = make_weather_event(station, [storm], start, minutes=60)
    one_hour_on = start + timedelta(minutes=60)
    assert later == WeatherEvent("ST-0001", one_hour_on, 10.5, 15.0, 0.0)
    assert invalid_reasons(later) == []


def test_generate_events():
    start = datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc)
    stations = make_stations(count=3, seed=42, columns=3)
    storm = SimulatedStorm(0, 0, 60, 0, radius_km=30, peak_gusts_kmh=110)

    events = list(generate_events(stations, [storm], start, minutes=2))

    ids = [event.station_id for event in events]
    assert ids == ["ST-0001", "ST-0002", "ST-0003"] * 2
    assert events[0].event_time == start
    assert events[3].event_time == start + timedelta(minutes=1)
    for event in events:
        assert invalid_reasons(event) == []
    assert events == list(generate_events(stations, [storm], start, minutes=2))


def test_strength_at():
    storm = SimulatedStorm(
        0,
        0,
        60,
        0,
        30,
        110,
        start_minute=10,
        grow_minutes=20,
        stay_minutes=30,
        weaken_minutes=20,
    )
    assert strength_at(storm, 0) == 0  # not formed yet
    assert strength_at(storm, 20) == 0.5  # half grown
    assert strength_at(storm, 45) == 1  # fully grown
    assert strength_at(storm, 70) == 0.5  # half weakened
    assert strength_at(storm, 80) == 0  # gone


def test_gusts_follow_the_life_cycle():
    storm = SimulatedStorm(
        0,
        0,
        0,
        0,
        30,
        110,  # this storm doesn't move
        start_minute=10,
        grow_minutes=20,
        stay_minutes=30,
        weaken_minutes=20,
    )
    assert gusts_at(storm, 0, 0, minutes=0) == 15  # not formed yet
    assert gusts_at(storm, 0, 0, minutes=20) == 62.5  # half grown
    assert gusts_at(storm, 0, 0, minutes=45) == 110  # fully grown
    assert gusts_at(storm, 0, 0, minutes=80) == 15  # gone


def test_storm_starts_moving_when_it_forms():
    storm = SimulatedStorm(0, 0, 60, 0, 30, 110, start_minute=30)
    assert storm_position(storm, 30) == (0, 0)  # forms at its start point
    assert storm_position(storm, 90) == (60, 0)  # one hour old
    assert gusts_at(storm, 0, 0, minutes=30) == 110


def test_storm_appears_and_disappears():
    start = datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc)
    stations = make_stations(count=3, seed=42, columns=3)
    storm = SimulatedStorm(
        0,
        0,
        60,
        0,
        30,
        110,
        start_minute=10,
        grow_minutes=20,
        stay_minutes=30,
        weaken_minutes=20,
    )  # forms at minute 10 and is gone at minute 80

    stormy_times = set()
    for event in generate_events(stations, [storm], start, minutes=91):
        if event.wind_gusts_kmh >= STORM_LIMIT_KMH:
            stormy_times.add(event.event_time)

    assert start not in stormy_times
    assert start + timedelta(minutes=90) not in stormy_times
    assert len(stormy_times) > 0


def test_generate_events_logs_start_and_end(caplog):
    caplog.set_level(logging.INFO)
    start = datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc)
    stations = make_stations(count=3, seed=42, columns=3)
    storm = SimulatedStorm(0, 0, 60, 0, radius_km=30, peak_gusts_kmh=110)

    list(generate_events(stations, [storm], start, minutes=2))

    assert "Simulation started: 3 stations, 2 minutes" in caplog.text
    assert "Simulation finished: 6 events" in caplog.text


def test_events_are_logged_only_at_debug_level(caplog):
    start = datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc)
    stations = make_stations(count=3, seed=42, columns=3)
    storm = SimulatedStorm(0, 0, 60, 0, radius_km=30, peak_gusts_kmh=110)

    caplog.set_level(logging.INFO)
    list(generate_events(stations, [storm], start, minutes=2))
    assert "WeatherEvent(" not in caplog.text

    caplog.clear()
    caplog.set_level(logging.DEBUG)
    list(generate_events(stations, [storm], start, minutes=2))
    assert caplog.text.count("WeatherEvent(") == 6


def test_is_alive():
    storm = SimulatedStorm(
        0,
        0,
        60,
        0,
        30,
        110,
        start_minute=10,
        grow_minutes=20,
        stay_minutes=30,
        weaken_minutes=20,
    )
    assert not is_alive(storm, 9)
    assert is_alive(storm, 10)
    assert is_alive(storm, 79)
    assert not is_alive(storm, 80)


def test_storm_forming_and_disappearing_is_logged(caplog):
    caplog.set_level(logging.INFO)
    start = datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc)
    stations = make_stations(count=3, seed=42, columns=3)
    storm = SimulatedStorm(
        0,
        0,
        60,
        0,
        30,
        110,
        start_minute=10,
        grow_minutes=20,
        stay_minutes=30,
        weaken_minutes=20,
    )

    list(generate_events(stations, [storm], start, minutes=91))

    assert caplog.text.count("Storm 1 formed at 2026-12-15T10:10:00+00:00") == 1
    assert caplog.text.count("Storm 1 disappeared at 2026-12-15T11:20:00+00:00") == 1


def test_storm_end():
    storm = SimulatedStorm(
        0,
        0,
        60,
        0,
        30,
        110,
        start_minute=10,
        grow_minutes=20,
        stay_minutes=30,
        weaken_minutes=20,
    )
    assert storm_end(storm) == 80
    assert storm_end(SimulatedStorm(0, 0, 60, 0, 30, 110)) == math.inf


def test_gusts_from_several_storms():
    west = SimulatedStorm(0, 0, 0, 0, 30, 110)  # these storms don't move
    east = SimulatedStorm(40, 0, 0, 0, 30, 90)

    assert gusts_from([], 0, 0, minutes=0) == 15  # no storm: calm
    assert gusts_from([west, east], 0, 0, minutes=0) == 110
    assert gusts_from([west, east], 40, 0, minutes=0) == 90
    # Halfway between them, the stronger one counts. The values aren't added.
    assert gusts_from([west, east], 20, 0, minutes=0) == pytest.approx(46.7, abs=0.1)


def test_each_storm_is_logged(caplog):
    caplog.set_level(logging.INFO)
    start = datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc)
    stations = make_stations(count=3, seed=42, columns=3)
    first = SimulatedStorm(
        0,
        0,
        60,
        0,
        30,
        110,
        start_minute=10,
        grow_minutes=20,
        stay_minutes=30,
        weaken_minutes=20,
    )  # minute 10 to 80
    second = SimulatedStorm(
        40,
        0,
        -60,
        0,
        30,
        90,
        start_minute=30,
        grow_minutes=10,
        stay_minutes=10,
        weaken_minutes=10,
    )  # minute 30 to 60

    events = list(generate_events(stations, [first, second], start, minutes=91))
    assert len(events) == 3 * 91  # one per station and minute, however many storms

    assert "Storm 1: SimulatedStorm(" in caplog.text
    assert "Storm 2: SimulatedStorm(" in caplog.text
    assert caplog.text.count("Storm 1 formed at 2026-12-15T10:10:00+00:00") == 1
    assert caplog.text.count("Storm 2 formed at 2026-12-15T10:30:00+00:00") == 1
    assert caplog.text.count("Storm 2 disappeared at 2026-12-15T11:00:00+00:00") == 1
    assert caplog.text.count("Storm 1 disappeared at 2026-12-15T11:20:00+00:00") == 1


def stormy_stations(storms, minute):
    """Return the IDs of the stations with storm gusts at one minute."""
    start = datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc)
    stations = make_stations(count=9, seed=42, columns=9, max_shift_km=0)
    time = start + timedelta(minutes=minute)
    return [
        event.station_id
        for event in generate_events(stations, storms, start, minutes=minute + 1)
        if event.event_time == time and event.wind_gusts_kmh >= STORM_LIMIT_KMH
    ]


ONE_AREA = ["ST-0003", "ST-0004", "ST-0005", "ST-0006", "ST-0007"]
TWO_AREAS = ["ST-0002", "ST-0003", "ST-0004", "ST-0006", "ST-0007", "ST-0008"]


def test_two_storms_merge():
    west = SimulatedStorm(20, 0, 60, 0, 30, 110)  # at 20 km, moving east
    east = SimulatedStorm(60, 0, -60, 0, 30, 110)  # at 60 km, moving west

    assert stormy_stations([west, east], 0) == TWO_AREAS
    assert stormy_stations([west, east], 10) == ONE_AREA


def test_one_storm_area_splits():
    west = SimulatedStorm(30, 0, -60, 0, 30, 110)  # at 30 km, moving west
    east = SimulatedStorm(50, 0, 60, 0, 30, 110)  # at 50 km, moving east

    assert stormy_stations([west, east], 0) == ONE_AREA
    assert stormy_stations([west, east], 10) == TWO_AREAS
