from stormtracker.simulator import grid_position, make_station_id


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
