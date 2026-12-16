from stormtracker.validation import invalid_reasons, is_known_station
from tests.moving_storm import EVENTS, EXPECTED_STORM_CELLS, STATIONS


STORM_LIMIT_KMH = 75.0


def test_all_events_are_valid():
    station_ids = {station.station_id for station in STATIONS}
    for event in EVENTS:
        assert invalid_reasons(event) == []
        assert is_known_station(event, station_ids) is True


def test_storm_cells_match_the_events():
    for cell in EXPECTED_STORM_CELLS:
        stormy_events = [
            event
            for event in EVENTS
            if event.event_time == cell.observed_at
            and event.wind_gusts_kmh >= STORM_LIMIT_KMH
        ]
        assert cell.station_ids == tuple(event.station_id for event in stormy_events)
        assert cell.max_wind_gusts_kmh == max(event.wind_gusts_kmh for event in stormy_events)
