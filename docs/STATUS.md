# Project Status

Last updated: 2026-12-21

## Where we are

**M1 and M2 are finished** (see `ROADMAP.md`).

**Next step:** plan M3, the event-time stream processing engine.

## Done

- Working baseline merged into `main` (`Restore a working baseline`). One scheduler cycle with live Open-Meteo data stored six observations and one FROST alert.
- Roadmap saved in `docs/ROADMAP.md`.
- Event model: `Station` and `WeatherEvent` in `stormtracker/events.py`.
- Processing contracts: four functions in `stormtracker/validation.py`, with 17 tests in `tests/test_validation.py`.
- Outputs: `StormCell` and `AlertChange` in `stormtracker/storms.py`.
- Reference scenarios: `tests/moving_storm.py` and `tests/two_storms.py`, each with tests that check the scenario for mistakes. `tests/test_scenarios.py` checks the alert changes, alert IDs, and station groups of both. There are 30 tests for the M1 code and scenarios.
- Station network: `make_stations()` in `stormtracker/simulator.py`, tested in `tests/test_simulator.py`.
- Moving storm: `SimulatedStorm` and `gusts_at()` in `stormtracker/simulator.py` give the gusts at any place and time.
- Event stream: `generate_events()` yields one `WeatherEvent` per station and minute.
- Storm life cycle: a storm forms, grows, stays, and weakens (`strength_at()`).
- Logging: the simulator logs the start and end of a run, storms forming and disappearing, and every event at `DEBUG`. `python -m stormtracker.run_simulator` shows it.
- Several storms: each station feels the strongest storm (`gusts_from()`), so storm areas can merge and split.
- Sensor faults: `add_faults()` in `stormtracker/faults.py` adds missing values, missing events, and invalid events to the clean stream, at rates set in `FaultConfig`.
- Delivery faults: `add_delivery_faults()` and `add_delays()` in `stormtracker/delivery.py` add duplicates, conflicting events, and delays.
- Full-size check: a full day with 1,000 stations and all faults gives 1,467,011 events, with the same fault counts on macOS and Linux. On the Mac it took 5.6 seconds and about 20 MB of memory. There are 77 tests in total.

## M1 tasks

1. **Event model** (done): what a station sends
2. **Processing contracts** (done): rules for invalid, unknown-station, duplicate, and late events
3. **Outputs** (done): what a storm cell and an alert look like, including alert lifecycle states
4. **Reference scenarios** (done): fixed inputs with expected outputs

Storm cells are only *defined* in M1. Detecting and tracking them is M4.

## M2 tasks

1. **Station network** (done): any number of stations from a config and a seed
2. **One moving storm** (done): gusts for any place and time
3. **Event stream** (done): measurements every minute, one event at a time
4. **Storm life cycle** (done): storms form, grow, weaken, and dissipate
5. **Several storms** (done): storms merge and split
6. **Sensor faults** (done): missing and invalid measurements
7. **Delivery faults** (done): duplicates, late and out-of-order events
8. **Full-size check** (done): 1,000 stations with steady memory use, plus docs

Tasks 1 to 3 are the small first version: a few stations and one moving storm.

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
- Simulated stations report every minute by default (configurable). With 10-minute reports and an allowed delay of 5 minutes, a late event would always be rejected.
- The engine evaluates events in windows. 5 minutes is the first idea, to be decided in M3.
- Simulated stations stand on a grid about 10 km apart, each shifted by a small random distance. Fully random positions would leave large gaps.
- A simulation has one seed, and every step gets its own random generator created from it. Switching on a fault must not change the weather.
- The network has plain function parameters. Fault rates are in the config classes `FaultConfig` and `DeliveryConfig`. The script reads `--stations`, `--minutes`, `--seed`, `--faults`, and `--debug`.
- `SimulatedStorm` is what really happens in the simulation. `StormCell` is what the engine detects from the measurements.
- Simulated storms are described in kilometres east and north of the grid's starting point, with a speed to the east and to the north.
- Gusts get weaker evenly from the storm's centre to its radius. Outside there is a background of 15 km/h.
- Simulated wind speed is 70% of the gusts. Precipitation is 0.2 mm per minute where gusts are 75 km/h or more, otherwise 0.0. Gusts and wind speed are rounded to one decimal.
- Simulated values have no random variation yet.
- Over a storm's life, only its strength changes. The radius stays the same.
- A storm's start position is where it forms. It starts moving at that moment.
- With several storms, a station measures the gusts of the strongest one. The values are not added.
- There is no special code for merging and splitting. It happens when storm areas touch or separate.
- The log numbers storms by their position in the list, and shows each storm's settings. The script also logs the seed, so a run can be repeated.
- Faults are added after the events are produced (`add_faults()`), with their own random generator. All rates are 0 by default, which gives the clean stream.
- `invalid_reasons()` also rejects values that are not finite numbers (`nan`, infinity).
- The order of the stream is: simulator, sensor faults, duplicates and conflicts, delays. Each step has its own random generator, and all fault rates are 0 by default.
- A delayed event is 1 to 10 minutes late (configurable). With an allowed delay of 5 minutes, some are accepted and some are too late.
- A conflicting event has the same station and time, and gusts of 200 km/h.
- Docstrings follow the Google style (`Args`, `Returns`, `Yields`, `Attributes`).
- Logging uses Python's levels. `INFO`: start and end of a run, settings, number of events, storms forming and disappearing. `DEBUG`: every event, switched on only to investigate, because a full day is about 300 MB.
- `Station` keeps only latitude and longitude. The simulator converts them back to kilometres with `to_km()`.
- 10 km station spacing is a provisional default, not a final design decision. It is to be evaluated when tracking can be tested (M4).
- Tracking priorities: identity over time, then detection, then location, then shape.
- Both repeated and missing warnings are errors. Missing warnings are more serious, so the two have separate acceptance thresholds.
- Open: the minimum peak gusts, both thresholds, and the set of test storms.
- The storm model stays simple: circular, fixed radius, gusts dropping evenly, straight movement at constant speed. Reason: the simulator serves the platform, should be easy to verify, and should not become a project of its own.
- It cannot give correct truth for a storm that changes speed or direction, so tracking results apply only to straight, steady storms. Revisit this before accepting a tracking rule that predicts movement (M4).
- The core of the project is to simulate storms, detect them from the weather measurements, and follow the same storm over time.
- Handling late, duplicate, and conflicting events, and temporary sensor failures, is part of that core. Tracking that only works on clean data does not meet the goal.
- Merges and splits (provisional, to be confirmed in M4): the storms involved end, and each resulting storm gets a new identity that records where it came from. Reason: simple, claims nothing the data cannot show, and keeps history consistent. Accepted cost: repeated warnings.
- Identity continuity is therefore measured between merges and splits, not across them.
- Open: how to stop storms that repeatedly touch and separate from creating new identities each time.
- Missing gust readings are not calm readings. A station without them is unknown: the engine does not assume a storm there, and conclusions must rest on evidence.
- Precipitation stays in the event model, but the engine ignores it for now. It may become relevant later.
- Open (M4): how tracking handles unknown stations and prolonged sensor failures. An unknown station inside a storm area can make it impossible to tell one storm from two, which affects the merge and split rule. No time limit is set yet.
- Open (M4): the simulator has no station outages and no false spikes (plausible but wrong values). Add them when tracking needs them for testing. Until then, prolonged failures and false spikes are not tested.
- Open (M4): how to handle a storm detected by only one station. Treat it with caution, because it can be a local storm or a faulty sensor, but do not dismiss it automatically. Decide together with station spacing and tracking.
- Results must not depend on arrival order: the same events give the same results even if they arrive in a different order, as long as none is too late. Reason: reproducibility and data consistency. "Keep the first" for conflicts does not meet this yet; the conflict rule is decided in M3.
- Timely warnings matter more than complete data. The allowed delay stays 5 minutes as a provisional default, to be evaluated in M3.
- Repeatability means: the same code, configuration, inputs, and seed in the same environment give identical results. Bit-for-bit identity between macOS and Linux is not required. Revisit this if a concrete requirement arises.
- Full-size runs should give evidence of both performance and correct behaviour. Testing the simulator (M2) is separate from testing the processing and tracking engine (later milestones). Equal event counts are not evidence of identical output.
- Open: the M2 full-day run recorded time, memory, and counts. It did not check that the full-day output was correct.

Event fields:

| Field | Type |
|---|---|
| `station_id` | `str` |
| `event_time` | `datetime` in UTC |
| `wind_speed_kmh` | `float \| None` |
| `wind_gusts_kmh` | `float \| None` |
| `precipitation_mm` | `float \| None` |

## Processing contracts

These are only the rules. The engine that applies them, remembers accepted events, and records the reasons is built in M3.

What has already been processed stays as it is. No rule changes an earlier result.

| Case | Function | What the engine does |
|---|---|---|
| Invalid | `invalid_reasons()` | reject, record all reasons |
| Unknown station | `is_known_station()` | reject, record the reason |
| Duplicate: same key, same values | `duplicate_status()` | keep the first, ignore the second |
| Conflict: same key, different values | `duplicate_status()` | keep the first, ignore the second, record the conflict |
| Too late | `is_too_late()` | reject, record the reason |

`invalid_reasons()` has to come first: `is_too_late()` raises an error if the event time or its time zone is missing.

### Invalid events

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
| Wind speed is `nan` or infinite | `wind speed is not a finite number` |
| Wind gusts are `nan` or infinite | `wind gusts are not a finite number` |
| Precipitation is `nan` or infinite | `precipitation is not a finite number` |

One or two missing measurements are fine, and `0` is a valid value. We do not guess missing information such as the time zone.

### Unknown stations

The engine never adds a station by itself, because an event has no coordinates and a wrong ID cannot be told apart from a new station. A person adds new stations. In the simulator, the station list stays the same for the whole run.

### Late events

An event is too late if it is more than the allowed delay behind the newest event time. The allowed delay is 5 minutes, and an event exactly 5 minutes behind is still in time. The computer's clock is not used, so replaying the same events gives the same result.

### Still open

- A station whose clock is far ahead would move the newest event time forward and make all other events too late. Solve this in M3 at the latest.
- With "keep the first", the result of a conflict depends on which copy arrives first. In a test, the changed copy arrived first in 20 of 1,194 pairs. Decide in M3.

## Outputs

These are only definitions. Finding and tracking storm cells is M4, and creating alert changes is M5.

### Storm cell

A `StormCell` is a snapshot of one storm at one moment. The same `cell_id` in several snapshots means that it is the same storm.

| Field | Type | Meaning |
|---|---|---|
| `cell_id` | `str` | which storm it is |
| `observed_at` | `datetime` in UTC | time of the snapshot |
| `station_ids` | `tuple[str, ...]` | stations the storm covers |
| `max_wind_speed_kmh` | `float \| None` | highest wind speed of these stations |
| `max_wind_gusts_kmh` | `float \| None` | highest gusts of these stations |

- `station_ids` is a tuple because a set has no fixed order, which would break the identical logs in M6.
- Both wind values are kept, so the strength is still known if one kind of sensor fails.
- First idea for M4: two snapshots in a row that share a station show the same storm. This fails for a small, very fast storm.

### Alert

An alert belongs to one storm and has many changes. Every change is one `AlertChange` record. Records are only added, never changed.

| Field | Type | Meaning |
|---|---|---|
| `alert_id` | `str` | which alert it is |
| `cell_id` | `str` | the storm it belongs to |
| `changed_at` | `datetime` in UTC | time of the change, taken from the events |
| `change` | `str` | `opened`, `escalated`, `de-escalated`, or `closed` |
| `level` | `str \| None` | level after the change, `None` after `closed` |

| Level | Strongest gusts (example limits, to be configurable) |
|---|---|
| none | below 75 km/h |
| `WARNING` | from 75 km/h |
| `SEVERE` | from 100 km/h |

A change is recorded only when the level changes. The engine records all four changes, but people are notified only for `opened` and `escalated`: they need a warning, not constant updates. Sending notifications is not part of the roadmap.

The duration of a storm is not stored, because it can be calculated from `opened` and `closed`.

The change depends on the level before and after, similar to the life cycle of a ticket:

| Level before | Level now | Change |
|---|---|---|
| none | `WARNING` or `SEVERE` | `opened` |
| `WARNING` | `SEVERE` | `escalated` |
| `SEVERE` | `WARNING` | `de-escalated` |
| `WARNING` or `SEVERE` | none | `closed` |

An alert always starts with `opened`, even if it starts directly at `SEVERE`.

### Still open

- A `StormCell` cannot show which storm cells it came from after merging or splitting. This is added in M4.
- If a storm drops below the limit and its alert is closed, but the same storm gets strong again shortly after: is the old alert reopened, or is a new one opened? Decide in M5.

## Reference scenarios

A scenario has stations, measurements, and the storm cells and alert changes the engine has to produce from them. The engine does not exist yet, so for now the tests only check that the scenarios are consistent.

| Scenario | What it shows | Measurements | Storm cells | Alert changes |
|---|---|---|---|---|
| `moving_storm.py` | one storm moves over three stations and keeps its ID and its alert | 15 | 3 | 4 |
| `two_storms.py` | two storms at the same time have their own IDs and alerts | 5 | 2 | 2 |

- A station belongs to a storm from gusts of 75 km/h, the same limit as for `WARNING`.
- Stormy stations that are direct neighbours belong to the same storm. A calm station in between separates two storms.
- Both scenarios use gusts only. Wind speed and precipitation are `None`.
- Measurements are written with a decimal point (`110.0`, not `110`), because the logs in M6 have to be identical to the last character.
- Scenarios for merging and splitting follow in M4.

## Keep in mind

- The storms and fault rates of `run_simulator.py` are fixed in the code. Its two storms only last from minute 10 to 80 and stay in the south-west corner, so a full-day run is mostly calm.
- A weak storm can pass between stations unnoticed. With a radius of 30 km, a station measures 75 km/h or more only within 2 km of the centre of a storm with 80 km/h peak gusts, and within 11 km for 110 km/h.
- M6 requires byte-identical alert logs, so IDs and times in the results must come from the events, never from the current time or random values.
- The prototype's humidity, pressure, and precipitation values are placeholders. See "Known defects" in `CLAUDE.md`.

## Working setup

- **Mac:** Docker, live API runs, and all commits and pushes.
- **Linux desktop:** discussion, editing, and tests with Claude. It has no Docker and no access to GitHub or Open-Meteo, so files are copied to the Mac by hand and nothing is committed there.
