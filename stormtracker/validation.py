import math
from datetime import datetime, timedelta

from stormtracker.events import WeatherEvent


def invalid_reasons(event: WeatherEvent) -> list[str]:
    reasons = []

    if event.event_time is None:
        reasons.append("event_time is missing")
    elif event.event_time.tzinfo is None:
        reasons.append("event_time has no time zone")

    if (
        event.wind_gusts_kmh is None
        and event.wind_speed_kmh is None
        and event.precipitation_mm is None
    ):
        reasons.append("event has no measurements")

    if event.wind_speed_kmh is not None and event.wind_speed_kmh < 0:
        reasons.append("wind speed cannot be negative")

    if event.wind_gusts_kmh is not None and event.wind_gusts_kmh < 0:
        reasons.append("wind gusts cannot be negative")

    if event.precipitation_mm is not None and event.precipitation_mm < 0:
        reasons.append("precipitation cannot be negative")

    if (
        event.wind_speed_kmh is not None
        and event.wind_gusts_kmh is not None
        and event.wind_gusts_kmh < event.wind_speed_kmh
    ):
        reasons.append("wind gusts are lower than wind speed")
    if event.wind_speed_kmh is not None and not math.isfinite(event.wind_speed_kmh):
        reasons.append("wind speed is not a finite number")
    if event.wind_gusts_kmh is not None and not math.isfinite(event.wind_gusts_kmh):
        reasons.append("wind gusts are not a finite number")
    if event.precipitation_mm is not None and not math.isfinite(event.precipitation_mm):
        reasons.append("precipitation is not a finite number")
    return reasons


def is_known_station(event: WeatherEvent, known_station_ids: set[str]) -> bool:
    return event.station_id in known_station_ids


def duplicate_status(
    event: WeatherEvent,
    accepted_events: dict[tuple[str, datetime], WeatherEvent],
) -> str:
    key = (event.station_id, event.event_time)
    first_event = accepted_events.get(key)

    if first_event is None:
        return "new"

    if event == first_event:
        return "duplicate"

    return "conflict"


def is_too_late(
    event: WeatherEvent,
    newest_event_time: datetime,
    allowed_delay: timedelta,
) -> bool:
    time_difference = newest_event_time - event.event_time
    if time_difference > allowed_delay:
        return True
    else:
        return False
