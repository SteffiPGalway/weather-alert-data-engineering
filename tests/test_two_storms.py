from stormtracker.validation import invalid_reasons, is_known_station
from tests.two_storms import EVENTS, EXPECTED_ALERT_CHANGES, EXPECTED_STORM_CELLS,STATIONS


STORM_LIMIT_KMH = 75.0


def test_storm_cells_match_the_events():
    gusts = {event.station_id: event.wind_gusts_kmh for event in EVENTS}
    stormy_stations = [station_id for station_id in gusts if gusts[station_id] >=
STORM_LIMIT_KMH]
    cell_stations = []
    for cell in EXPECTED_STORM_CELLS:
        cell_stations.extend(cell.station_ids)
        assert cell.max_wind_gusts_kmh == max(gusts[station_id] for station_id in
cell.station_ids)
    assert cell_stations == stormy_stations


def test_all_events_are_valid():
    station_ids = {station.station_id for station in STATIONS}
    for event in EVENTS:
        assert invalid_reasons(event) == []
        assert is_known_station(event, station_ids) is True


def test_both_alerts_are_opened():
    for alert_change in EXPECTED_ALERT_CHANGES:
        assert alert_change.change == "opened"
