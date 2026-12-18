from tests import moving_storm, two_storms

WARNING_LIMIT_KMH = 75.0
SEVERE_LIMIT_KMH = 100.0


def level_for(gusts: float) -> str | None:
    """Return "SEVERE", "WARNING", or None if there is no alert."""
    if gusts >= SEVERE_LIMIT_KMH:
        return "SEVERE"
    elif gusts >= WARNING_LIMIT_KMH:
        return "WARNING"
    else:
        return None


def change_for(level_before: str | None, level_now: str | None) -> str | None:
    """Return the kind of change, or None if the level stayed the same."""
    if level_before == level_now:
        return None
    elif level_before == "WARNING" and level_now == "SEVERE":
        return "escalated"
    elif level_before == "SEVERE" and level_now == "WARNING":
        return "de-escalated"
    elif level_now is None:
        return "closed"
    elif level_before is None:
        return "opened"


def test_level_for():
    assert level_for(74.9) is None
    assert level_for(75.0) == "WARNING"
    assert level_for(99.9) == "WARNING"
    assert level_for(100.0) == "SEVERE"


def test_change_for():
    assert change_for(None, "WARNING") == "opened"
    assert change_for(None, "SEVERE") == "opened"
    assert change_for("WARNING", "SEVERE") == "escalated"
    assert change_for("SEVERE", "WARNING") == "de-escalated"
    assert change_for("WARNING", None) == "closed"
    assert change_for("SEVERE", None) == "closed"
    assert change_for("WARNING", "WARNING") is None
    assert change_for(None, None) is None


def level_at(scenario, cell_id, time):
    """Return the level of one storm at one time, or None if it has no cell then."""
    for cell in scenario.EXPECTED_STORM_CELLS:
        if cell.cell_id == cell_id and cell.observed_at == time:
            return level_for(cell.max_wind_gusts_kmh)
    return None


def test_level_at():
    at = moving_storm.at
    assert level_at(moving_storm, "CELL-0001", at(0)) is None
    assert level_at(moving_storm, "CELL-0001", at(10)) == "WARNING"
    assert level_at(moving_storm, "CELL-0001", at(20)) == "SEVERE"
    assert level_at(moving_storm, "CELL-0001", at(30)) == "WARNING"
    assert level_at(moving_storm, "CELL-0001", at(40)) is None


def changes_of(scenario, cell_id):
    """Return all alert changes of one storm as (time, change, level)."""
    times = sorted({event.event_time for event in scenario.EVENTS})
    changes = []
    level_before = None
    for time in times:
        level_now = level_at(scenario, cell_id, time)
        change = change_for(level_before, level_now)
        if change is not None:
            changes.append((time, change, level_now))
        level_before = level_now
    return changes


def test_changes_of():
    at = moving_storm.at
    assert changes_of(moving_storm, "CELL-0001") == [
        (at(10), "opened", "WARNING"),
        (at(20), "escalated", "SEVERE"),
        (at(30), "de-escalated", "WARNING"),
        (at(40), "closed", None),
    ]


def expected_changes_of(scenario, cell_id):
    """Return the expected alert changes of one storm as (time, change, level)."""
    changes = []
    for alert_change in scenario.EXPECTED_ALERT_CHANGES:
        if alert_change.cell_id == cell_id:
            changes.append(
                (alert_change.changed_at, alert_change.change, alert_change.level)
            )
    return changes


def test_alert_changes_match_the_storm_cells():
    for scenario, cell_id in [
        (moving_storm, "CELL-0001"),
        (two_storms, "CELL-0001"),
        (two_storms, "CELL-0002"),
    ]:
        assert changes_of(scenario, cell_id) == expected_changes_of(scenario, cell_id)


def test_each_storm_has_its_own_alert():
    for scenario in [moving_storm, two_storms]:
        pairs = set()
        for alert_change in scenario.EXPECTED_ALERT_CHANGES:
            pairs.add((alert_change.cell_id, alert_change.alert_id))
        cell_ids = {cell_id for cell_id, alert_id in pairs}
        alert_ids = {alert_id for cell_id, alert_id in pairs}
        assert len(pairs) == len(cell_ids)
        assert len(pairs) == len(alert_ids)


def storm_groups(scenario, time):
    """Return the stations of each storm at one time, from west to east."""
    gusts = {}
    for event in scenario.EVENTS:
        if event.event_time == time:
            gusts[event.station_id] = event.wind_gusts_kmh
    groups = []
    group = []
    for station in scenario.STATIONS:
        if gusts[station.station_id] >= WARNING_LIMIT_KMH:
            group.append(station.station_id)
        elif group:
            groups.append(tuple(group))
            group = []
    if group:  # the last group may still be open
        groups.append(tuple(group))
    return groups


def test_storm_groups():
    at = moving_storm.at
    assert storm_groups(moving_storm, at(0)) == []
    assert storm_groups(moving_storm, at(20)) == [("ST-0001", "ST-0002")]
    assert storm_groups(two_storms, at(0)) == [
        ("ST-0001", "ST-0002"),
        ("ST-0004", "ST-0005"),
    ]


def test_storm_cells_match_the_groups():
    for scenario in [moving_storm, two_storms]:
        times = sorted({event.event_time for event in scenario.EVENTS})
        for time in times:
            cells = []
            for cell in scenario.EXPECTED_STORM_CELLS:
                if cell.observed_at == time:
                    cells.append(cell.station_ids)
            assert cells == storm_groups(scenario, time)
