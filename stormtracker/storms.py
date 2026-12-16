from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class StormCell:
    cell_id: str
    observed_at: datetime
    station_ids: tuple[str, ...]
    max_wind_speed_kmh: float | None
    max_wind_gusts_kmh: float | None


@dataclass(frozen=True)
class AlertChange:
    alert_id: str
    cell_id: str
    changed_at: datetime
    change: str
    level: str | None