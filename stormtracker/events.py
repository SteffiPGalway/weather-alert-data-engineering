from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Station:
    station_id: str
    latitude: float
    longitude: float


@dataclass(frozen=True)
class WeatherEvent:
    station_id: str
    event_time: datetime
    wind_speed_kmh: float | None
    wind_gusts_kmh: float | None
    precipitation_mm: float | None
