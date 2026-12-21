"""Synthetic weather network: stations, storms and the events they measure.

Places are given in kilometres east and north of the origin, the south-west
corner of the station grid.
"""

import logging
import math
import random
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import datetime, timedelta

from stormtracker.events import Station, WeatherEvent

ORIGIN_LATITUDE = 47.38
ORIGIN_LONGITUDE = 8.54
KM_PER_DEGREE_LATITUDE = 111.0
BACKGROUND_GUSTS_KMH = 15.0
KM_PER_DEGREE_LONGITUDE = KM_PER_DEGREE_LATITUDE * math.cos(
    math.radians(ORIGIN_LATITUDE)
)
WIND_SPEED_SHARE = 0.7
STORM_LIMIT_KMH = 75.0
RAIN_PER_MINUTE_MM = 0.2


logger = logging.getLogger(__name__)


def make_station_id(number: int) -> str:
    """Return the ID of a station, for example "ST-0001" for number 1."""
    return f"ST-{number:04d}"


def grid_position(number: int, columns: int) -> tuple[int, int]:
    """Return the place of a station in the grid.

    Stations fill the grid row by row, from west to east.

    Args:
        number: Number of the station, counted from 1.
        columns: Number of stations in one row.

    Returns:
        (row, column), both counted from 0.
    """
    index = number - 1
    row = index // columns
    column = index % columns
    return (row, column)


def to_coordinates(east_km: float, north_km: float) -> tuple[float, float]:
    """Turn kilometres from the origin into coordinates.

    One degree of longitude has the length it has at the origin. This is a
    simplification that is good enough for a small area.

    Args:
        east_km: Distance east of the origin.
        north_km: Distance north of the origin.

    Returns:
        (latitude, longitude) in degrees.
    """
    latitude = ORIGIN_LATITUDE + north_km / KM_PER_DEGREE_LATITUDE
    longitude = ORIGIN_LONGITUDE + east_km / KM_PER_DEGREE_LONGITUDE
    return (latitude, longitude)


def make_stations(
    count: int,
    seed: int,
    columns: int = 40,
    spacing_km: float = 10.0,
    max_shift_km: float = 2.0,
) -> list[Station]:
    """Create a network of stations on a grid with small random shifts.

    Args:
        count: Number of stations.
        seed: The same seed gives the same network.
        columns: Number of stations in one row.
        spacing_km: Distance between neighbouring places in the grid.
        max_shift_km: Largest random shift to the east or west, and to the
            north or south.

    Returns:
        The stations, starting in the south-west corner.
    """
    stations = []
    generator = random.Random(f"{seed}-stations")
    for number in range(1, count + 1):
        row, column = grid_position(number, columns)
        east_km = column * spacing_km + generator.uniform(-max_shift_km, max_shift_km)
        north_km = row * spacing_km + generator.uniform(-max_shift_km, max_shift_km)
        latitude, longitude = to_coordinates(east_km, north_km)
        station_id = make_station_id(number)
        stations.append(Station(station_id, latitude, longitude))
    return stations


@dataclass(frozen=True)
class SimulatedStorm:
    """A storm that really happens in the simulation.

    It moves in a straight line. Its radius stays the same, and its strength
    follows a life cycle: growing, staying, weakening. By default it has full
    strength from minute 0 onwards.

    Attributes:
        start_east_km: Centre of the storm when it forms, east of the origin.
        start_north_km: Centre of the storm when it forms, north of the origin.
        speed_east_kmh: Positive moves east, negative moves west.
        speed_north_kmh: Positive moves north, negative moves south.
        radius_km: How far its wind reaches.
        peak_gusts_kmh: Gusts at the centre at full strength.
        start_minute: Minute of the simulation at which the storm forms.
        grow_minutes: Time to reach full strength.
        stay_minutes: Time at full strength.
        weaken_minutes: Time to disappear.
    """

    start_east_km: float
    start_north_km: float
    speed_east_kmh: float
    speed_north_kmh: float
    radius_km: float
    peak_gusts_kmh: float
    start_minute: float = 0
    grow_minutes: float = 0
    stay_minutes: float = math.inf
    weaken_minutes: float = 0


def storm_position(storm: SimulatedStorm, minutes: float) -> tuple[float, float]:
    """Return where the centre of a storm is.

    Args:
        storm: The simulated storm.
        minutes: Minutes since the simulation started.

    Returns:
        (east_km, north_km). Before the storm forms, the result has no meaning.
    """
    age = minutes - storm.start_minute
    east_km = storm.start_east_km + storm.speed_east_kmh * age / 60
    north_km = storm.start_north_km + storm.speed_north_kmh * age / 60
    return (east_km, north_km)


def distance_km(
    from_east_km: float, from_north_km: float, to_east_km: float, to_north_km: float
) -> float:
    """Return the direct distance between two points.

    Args:
        from_east_km: First point, east of the origin.
        from_north_km: First point, north of the origin.
        to_east_km: Second point, east of the origin.
        to_north_km: Second point, north of the origin.

    Returns:
        The distance in km.
    """
    east_difference = from_east_km - to_east_km
    north_difference = from_north_km - to_north_km
    return math.sqrt(east_difference**2 + north_difference**2)


def gusts_at_distance(storm: SimulatedStorm, distance: float) -> float:
    """Return the gusts at a distance from a storm at full strength.

    The gusts get weaker evenly from the centre to the edge of the radius.

    Args:
        storm: The simulated storm.
        distance: Distance from the centre of the storm in km.

    Returns:
        The gusts in km/h. From the radius outwards, this is the calm background.
    """
    if distance >= storm.radius_km:
        return BACKGROUND_GUSTS_KMH
    share = 1 - distance / storm.radius_km
    return BACKGROUND_GUSTS_KMH + (storm.peak_gusts_kmh - BACKGROUND_GUSTS_KMH) * share


def gusts_at(
    storm: SimulatedStorm, east_km: float, north_km: float, minutes: float
) -> float:
    """Return the gusts at a place and time.

    The gusts depend on how far the place is from the storm's centre and on how
    strong the storm is at that moment.

    Args:
        storm: The simulated storm.
        east_km: Position of the place, east of the origin.
        north_km: Position of the place, north of the origin.
        minutes: Minutes since the simulation started.

    Returns:
        The gusts in km/h. Where the storm has no effect, this is the calm
        background.
    """
    centre_east, centre_north = storm_position(storm, minutes)
    distance = distance_km(centre_east, centre_north, east_km, north_km)
    full_gusts = gusts_at_distance(storm, distance)
    extra = full_gusts - BACKGROUND_GUSTS_KMH
    return BACKGROUND_GUSTS_KMH + (extra * strength_at(storm, minutes))


def to_km(latitude: float, longitude: float) -> tuple[float, float]:
    """Turn coordinates into kilometres from the origin.

    This is the reverse of to_coordinates().

    Args:
        latitude: Latitude in degrees.
        longitude: Longitude in degrees.

    Returns:
        (east_km, north_km).
    """
    east_km = (longitude - ORIGIN_LONGITUDE) * KM_PER_DEGREE_LONGITUDE
    north_km = (latitude - ORIGIN_LATITUDE) * KM_PER_DEGREE_LATITUDE
    return (east_km, north_km)


def make_weather_event(
    station: Station, storms: list[SimulatedStorm], start_time: datetime, minutes: int
) -> WeatherEvent:
    """Return what one station measures at one minute.

    Wind speed is a fixed share of the gusts, and it rains where the gusts reach
    the limit. Gusts and wind speed are rounded to one decimal.

    Args:
        station: The measuring station.
        storm: The simulated storm.
        start_time: Start of the simulation, with a time zone.
        minutes: Minutes between the start and this measurement.

    Returns:
        The event of this station at this time.
    """
    east_km, north_km = to_km(station.latitude, station.longitude)
    gusts = round(gusts_from(storms, east_km, north_km, minutes), 1)
    wind_speed = round(WIND_SPEED_SHARE * gusts, 1)
    precipitation = 0.0
    if gusts >= STORM_LIMIT_KMH:
        precipitation = RAIN_PER_MINUTE_MM
    event_time = start_time + timedelta(minutes=minutes)
    return WeatherEvent(
        station.station_id, event_time, wind_speed, gusts, precipitation
    )


def generate_events(
    stations: list[Station],
    storms: list[SimulatedStorm],
    start_time: datetime,
    minutes: int,
) -> Iterator[WeatherEvent]:
    """Produce the event stream of a simulation, one event at a time.

    All stations report for one minute before the next minute starts.

    Args:
        stations: The station network.
        storms: The simulated storms.
        start_time: Start of the simulation, with a time zone.
        minutes: How many minutes to simulate.

    Yields:
        One event per station and minute.
    """
    logger.info(
        "Simulation started: %s stations, %s minutes, start %s",
        len(stations),
        minutes,
        start_time.isoformat(),
    )
    for number, storm in enumerate(storms, start=1):
        logger.info("Storm %s: %s", number, storm)
    count = 0
    for minute in range(minutes):
        now = (start_time + timedelta(minutes=minute)).isoformat()
        for number, storm in enumerate(storms, start=1):
            alive = is_alive(storm, minute)
            was_alive = minute > 0 and is_alive(storm, minute - 1)
            if alive and not was_alive:
                logger.info("Storm %s formed at %s", number, now)
            if was_alive and not alive:
                logger.info("Storm %s disappeared at %s", number, now)
        for station in stations:
            event = make_weather_event(station, storms, start_time, minute)
            logger.debug("%s", event)
            yield event
            count += 1
    logger.info("Simulation finished: %s events", count)


def strength_at(storm: SimulatedStorm, minutes: float) -> float:
    """Return how strong a storm is at a given time.

    Args:
        storm: The simulated storm.
        minutes: Minutes since the simulation started.

    Returns:
        A number from 0 (no storm) to 1 (full strength).
    """
    age = minutes - storm.start_minute
    grown = storm.grow_minutes
    weakening = grown + storm.stay_minutes
    end = storm_end(storm) - storm.start_minute
    if age < 0 or age >= end:
        return 0.0
    if age < grown:
        return age / grown
    if age <= weakening:
        return 1.0
    return (end - age) / storm.weaken_minutes


def is_alive(storm: SimulatedStorm, minutes: float) -> bool:
    """Return whether a storm exists at a given time.

    Args:
        storm: The simulated storm.
        minutes: Minutes since the simulation started.

    Returns:
        True from the minute the storm forms until it is gone.
    """
    return storm.start_minute <= minutes < storm_end(storm)


def storm_end(storm: SimulatedStorm) -> float:
    """Return the minute of the simulation at which a storm is gone."""
    return (
        storm.start_minute
        + storm.grow_minutes
        + storm.stay_minutes
        + storm.weaken_minutes
    )


def gusts_from(
    storms: list[SimulatedStorm], east_km: float, north_km: float, minutes: float
) -> float:
    """Return the gusts at a place, where the strongest storm counts.

    Args:
        storms: The simulated storms.
        east_km: Position of the place, east of the origin.
        north_km: Position of the place, north of the origin.
        minutes: Minutes since the simulation started.

    Returns:
        The highest gusts of all storms in km/h, or the calm background.
    """
    strongest = BACKGROUND_GUSTS_KMH
    for storm in storms:
        gusts = gusts_at(storm, east_km, north_km, minutes)
        if gusts > strongest:
            strongest = gusts
    return strongest
