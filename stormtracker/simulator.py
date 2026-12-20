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
RAIN_LIMIT_KMH = 75.0
RAIN_PER_MINUTE_MM = 0.2


def make_station_id(number: int) -> str:
    """Return the ID of a station, for example "ST-0001" for number 1."""
    return f"ST-{number:04d}"


def grid_position(number: int, columns: int) -> tuple[int, int]:
    """Return (row, column) of a station, both counted from 0."""
    index = number - 1
    row = index // columns
    column = index % columns
    return (row, column)


def to_coordinates(east_km: float, north_km: float) -> tuple[float, float]:
    """Return (latitude, longitude) of a point east and north of the origin."""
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
    """Return the stations of a grid, starting in the south-west corner."""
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
    """Return (east_km, north_km) of the storm centre after some minutes."""
    age = minutes - storm.start_minute
    east_km = storm.start_east_km + storm.speed_east_kmh * age / 60
    north_km = storm.start_north_km + storm.speed_north_kmh * age / 60
    return (east_km, north_km)


def distance_km(
    from_east_km: float, from_north_km: float, to_east_km: float, to_north_km: float
) -> float:
    """Return the direct distance between two points."""
    east_difference = from_east_km - to_east_km
    north_difference = from_north_km - to_north_km
    return math.sqrt(east_difference**2 + north_difference**2)


def gusts_at_distance(storm: SimulatedStorm, distance: float) -> float:
    """Return the gusts at a distance in km from the storm centre."""
    if distance >= storm.radius_km:
        return BACKGROUND_GUSTS_KMH
    share = 1 - distance / storm.radius_km
    return BACKGROUND_GUSTS_KMH + (storm.peak_gusts_kmh - BACKGROUND_GUSTS_KMH) * share


def gusts_at(
    storm: SimulatedStorm, east_km: float, north_km: float, minutes: float
) -> float:
    """Return the gusts at a place, some minutes after the start."""
    centre_east, centre_north = storm_position(storm, minutes)
    distance = distance_km(centre_east, centre_north, east_km, north_km)
    full_gusts = gusts_at_distance(storm, distance)
    extra = full_gusts - BACKGROUND_GUSTS_KMH
    return BACKGROUND_GUSTS_KMH + (extra * strength_at(storm, minutes))


def to_km(latitude: float, longitude: float) -> tuple[float, float]:
    """Return (east_km, north_km) of a point, measured from the origin."""
    east_km = (longitude - ORIGIN_LONGITUDE) * KM_PER_DEGREE_LONGITUDE
    north_km = (latitude - ORIGIN_LATITUDE) * KM_PER_DEGREE_LATITUDE
    return (east_km, north_km)


def make_weather_event(
    station: Station, storm: SimulatedStorm, start_time: datetime, minutes: int
) -> WeatherEvent:
    """Return what a station measures some minutes after the start."""
    east_km, north_km = to_km(station.latitude, station.longitude)
    gusts = round(gusts_at(storm, east_km, north_km, minutes), 1)
    wind_speed = round(WIND_SPEED_SHARE * gusts, 1)
    precipitation = 0.0
    if gusts >= RAIN_LIMIT_KMH:
        precipitation = RAIN_PER_MINUTE_MM
    event_time = start_time + timedelta(minutes=minutes)
    return WeatherEvent(
        station.station_id, event_time, wind_speed, gusts, precipitation
    )


def generate_events(
    stations: list[Station], storm: SimulatedStorm, start_time: datetime, minutes: int
) -> Iterator[WeatherEvent]:
    """Yield one event per station and minute, minute by minute."""
    for minute in range(minutes):
        for station in stations:
            yield make_weather_event(station, storm, start_time, minute)


def strength_at(storm: SimulatedStorm, minutes: float) -> float:
    """Return how strong the storm is, from 0 (no storm) to 1 (full strength)."""
    age = minutes - storm.start_minute
    grown = storm.grow_minutes
    weakening = grown + storm.stay_minutes
    end = weakening + storm.weaken_minutes
    if age < 0 or age >= end:
        return 0.0
    if age < grown:
        return age / grown
    if age <= weakening:
        return 1.0
    return (end - age) / storm.weaken_minutes
