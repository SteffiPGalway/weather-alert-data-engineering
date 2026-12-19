def make_station_id(number: int) -> str:
    """Return the ID of a station, for example "ST-0001" for number 1."""
    return f"ST-{number:04d}"


def grid_position(number: int, columns: int) -> tuple[int, int]:
    """Return (row, column) of a station, both counted from 0."""
    index = number - 1
    row = index // columns
    column = index % columns
    return (row, column)
