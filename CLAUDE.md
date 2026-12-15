# Project Status

Last updated: 2026-12-15

## Where we are

Working on **M1, task 2: the processing contracts** (see `ROADMAP.md`). The rules for invalid events are written and tested.

**Next step:** decide what happens to events from unknown stations, then duplicates, then late events. Discuss each rule before writing any code.

## Done

- Working baseline merged into `main` (`Restore a working baseline`). One scheduler cycle with live Open-Meteo data stored six observations and one FROST alert.
- Roadmap saved in `docs/ROADMAP.md`.
- Event model: `Station` and `WeatherEvent` in `stormtracker/events.py`.
- Validation: `invalid_reasons()` in `stormtracker/validation.py`, with nine tests in `tests/test_validation.py`.

## M1 tasks

1. **Event model** (done): what a station sends
2. **Processing contracts** (in progress):
   - Invalid events (done)
   - Unknown stations (next)
   - Duplicates: the key is decided, the handling is not
   - Late events
3. **Outputs:** what a storm cell and an alert look like, including alert lifecycle states
4. **Reference scenarios:** fixed inputs with expected outputs

Storm cells are only *defined* in M1. Detecting and tracking them is M4.

## Decisions

- The prototype stays as it is. The new engine is built beside it.
- The simulator is the main data source for the new engine, because Open-Meteo has no storm cells or station IDs and cannot produce storms on demand. Open-Meteo may be added later as a second source. The prototype keeps using it.
- The simulator creates a network of nearby stations, not the six cities in `config/cities.py`. We choose the station IDs ourselves (`ST-0001`, `ST-0002`, ...).
- `station_id` + `event_time` is the composite key of an event. The same measurement delivered twice has the same key, so it is a duplicate.
- Coordinates are in a separate station list (`station_id`, `latitude`, `longitude`), not in every event.
- A missing measurement is `None`, never `0`.
- Measurements are wind speed, wind gusts, and precipitation. Temperature, humidity, and pressure are left out because nothing in the roadmap needs them yet.
- Field names are our own and include the unit. Names from a data source are translated where the data comes in.
- All new engine code goes into the package `stormtracker/`. Files are added only when a task needs them.
- Events are frozen standard-library dataclasses. They do not check types or values, so invalid events can exist and are handled by the rules from task 2. Pydantic remains an option and is planned for the API in M7.
- Pull requests are small and merged with "Squash and merge".

Event fields:

| Field | Type |
|---|---|
| `station_id` | `str` |
| `event_time` | `datetime` in UTC |
| `wind_speed_kmh` | `float \| None` |
| `wind_gusts_kmh` | `float \| None` |
| `precipitation_mm` | `float \| None` |

## Rules for invalid events

An event is rejected as a whole if any of these is true, even if its other values look correct. All reasons are reported, not only the first one.

| Problem | Reason |
|---|---|
| No event time | `event_time is missing` |
| Event time without a time zone | `event_time has no time zone` |
| All three measurements are `None` | `event has no measurements` |
| Negative wind speed | `wind speed cannot be negative` |
| Negative wind gusts | `wind gusts cannot be negative` |
| Negative precipitation | `precipitation cannot be negative` |
| Gusts lower than wind speed | `wind gusts are lower than wind speed` |

One or two missing measurements are fine, and `0` is a valid value. We do not guess missing information such as the time zone.

Still open: a measurement of `nan` ("not a number") is accepted, because every comparison with it is false.

## Proposed, not confirmed yet

- Start M2 with a few stations and one moving storm, then grow it

## Keep in mind

- M6 requires byte-identical alert logs, so IDs and times in the results must come from the events, never from the current time or random values.
- The prototype's humidity, pressure, and precipitation values are placeholders. See "Known defects" in `CLAUDE.md`.

## Working setup

- **Mac:** Docker, live API runs, and all commits and pushes.
- **Linux desktop:** discussion, editing, and tests with Claude. It has no Docker and no access to GitHub or Open-Meteo, so files are copied to the Mac by hand and nothing is committed there.
