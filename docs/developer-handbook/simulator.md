# How the Simulator Works

The simulator produces synthetic weather data for the engine. The code is in
`stormtracker/simulator.py`.

## Station network (built)

`make_stations(count, seed, columns=40, spacing_km=10.0, max_shift_km=2.0)`

1. Each station gets an ID: `ST-0001`, `ST-0002`, ...
2. Stations are placed on a grid, row by row. Columns go east, rows go north.
3. Each station is shifted by a small random distance (at most `max_shift_km`).
4. Kilometres are turned into latitude and longitude, starting at 47.38, 8.54.

The same seed always gives the same network.

## Moving storm (built)

The question to answer: how strong are the gusts at a place, at a given time?

`SimulatedStorm` is what really happens in the simulation. `StormCell` is what
the engine later detects from the measurements.

### What describes a storm

| Field | Meaning |
|---|---|
| `start_east_km`, `start_north_km` | centre of the storm when it forms |
| `speed_east_kmh` | positive: west to east, negative: east to west |
| `speed_north_kmh` | positive: south to north, negative: north to south |
| `radius_km` | how far its wind reaches |
| `peak_gusts_kmh` | gusts at the centre at full strength |
| `start_minute` | minute at which the storm forms (default 0) |
| `grow_minutes` | time to reach full strength (default 0) |
| `stay_minutes` | time at full strength (default: forever) |
| `weaken_minutes` | time to disappear (default 0) |

Places are in kilometres east and north of the grid's starting point. The storm
moves in a straight line at a constant speed. Its radius stays the same, and its
strength changes over its life.

### Step by step

| Step | Function | Status |
|---|---|---|
| 1. Where is the centre after some minutes? | `storm_position(storm, minutes)` | built |
| 2. How far is a place from the centre? | `distance_km(...)` | built |
| 3. How strong are the gusts at that distance? | `gusts_at_distance(storm, distance)` | built |
| 4. Put steps 1 to 3 together | `gusts_at(storm, east_km, north_km, minutes)` | built |

### 1. Position

Position = start + speed x time. The time is the storm's **age**, counted from the
moment it forms. The speed is per hour, so minutes are divided by 60:

    age      = minutes - start_minute
    east_km  = start_east_km  + speed_east_kmh  * age / 60
    north_km = start_north_km + speed_north_kmh * age / 60

At 60 km/h, a storm moves 1 km per minute.

### 2. Distance

Pythagoras: with 3 km difference to the east and 4 km to the north, the direct
distance is 5 km.

### 3. Gusts

The gusts get weaker evenly from the centre to the edge of the radius. From the
edge outwards there is a calm background of 15 km/h (`BACKGROUND_GUSTS_KMH`).

    share = 1 - distance / radius_km      (1 at the centre, 0 at the edge)
    gusts = 15 + (peak_gusts_kmh - 15) * share

Example with `peak_gusts_kmh=110` and `radius_km=30`:

| Distance from centre | Share | Gusts |
|---|---|---|
| 0 km | 1 | 110 |
| 10 km | 0.67 | 78.3 |
| 15 km | 0.5 | 62.5 |
| 20 km | 0.33 | 46.7 |
| 30 km or more | 0 | 15 |

A storm counts from 75 km/h, so here only about 11 km around the centre, much
less than the radius.

### 4. Gusts at a place and time

`gusts_at()` runs steps 1 to 3. Example: a storm starts at 0 km and moves east at
60 km/h. A station stands 10 km east of the start and never moves.

| Minute | Storm centre | Distance to station | Gusts |
|---|---|---|---|
| 0 | 0 km | 10 km | 78.3 |
| 10 | 10 km | 0 km | 110 |
| 60 | 60 km | 50 km | 15 |

## Storm life cycle (built)

`strength_at(storm, minutes)` says how strong the storm is, from 0 (no storm) to
1 (full strength). Example: `start_minute=10`, `grow_minutes=20`,
`stay_minutes=30`, `weaken_minutes=20`.

| Minute | Phase | Strength | Gusts at the centre (peak 110) |
|---|---|---|---|
| 0 | not formed yet | 0 | 15 |
| 20 | growing | 0.5 | 62.5 |
| 45 | fully grown | 1 | 110 |
| 70 | weakening | 0.5 | 62.5 |
| 80 | gone | 0 | 15 |

The strength scales the storm's extra wind above the background:

    gusts = 15 + (gusts at full strength - 15) * strength

With a radius of 30 km, the area with 75 km/h or more grows and shrinks with the
strength, although the radius stays the same.

## Several storms (built)

The simulator takes a **list** of storms. At each station, the strongest storm
counts (`gusts_from()`). The values are not added.

Merging and splitting need no special code. Example: nine stations in a line,
10 km apart, and two storms with radius 30 km and peak 110 km/h. `■` is 75 km/h
or more.

```text
station at km      0  10  20  30  40  50  60  70  80
40 km apart        .   ■   ■   ■   .   ■   ■   ■   .     two areas
30 km apart        .   .   ■   ■   .   ■   ■   .   .     two areas
20 km apart        .   .   ■   ■   ■   ■   ■   .   .     one area
```

Moving together, two areas **merge**. Moving apart, one area **splits**.

The radius is larger than the area that counts as a storm: here 30 km, compared
with about 11 km. Areas merge when the **inner** circles touch.

The simulator always knows how many storms there are. The engine only sees the
measurements, so it has to detect merging and splitting itself (M4).

## Event stream (built)

For every minute and every station, the simulator produces one `WeatherEvent`.

### Time series and stream

A **time series** belongs to one station: its measurements over time. This is like
one metric of one system over time, for example a buffer metric of one SAP system.

|  | minute 0 | minute 1 | minute 2 |
|---|---|---|---|
| `ST-0001` | event | event | event |
| `ST-0002` | event | event | event |
| `ST-0003` | event | event | event |

Each row is a time series. The **event stream** reads the table column by column:
all stations at minute 0, then all stations at minute 1.

### When is the task done?

**Two runs give identical events.** Running the simulator twice with the same
settings must produce exactly the same stations, times, and values.

**Every event passes `invalid_reasons()`.** This function from
`stormtracker/validation.py` returns a list of problems. An event passes when the
list is empty.

| Event | `invalid_reasons()` returns |
|---|---|
| gusts 110, wind speed 77 | `[]`, so it passes |
| gusts 50, wind speed 60 | `["wind gusts are lower than wind speed"]` |

The clean simulator must not produce broken data by accident. Invalid values are
added on purpose in task 6.

### Values of an event

These are simple made-up rules to test the engine, not real meteorology.

| Measurement | Rule |
|---|---|
| gusts | from `gusts_at()`, rounded to one decimal |
| wind speed | 70% of the gusts, rounded to one decimal |
| precipitation | 0.2 mm per minute where gusts are 75 or more, otherwise 0.0 |

There is no random variation yet, so expected values can be calculated by hand.

### Positions

A `Station` has latitude and longitude, but `gusts_at()` needs kilometres.
`to_km()` converts them back. It is the reverse of `to_coordinates()`.

### Functions

| Function | What it does |
|---|---|
| `make_weather_event(station, storms, start_time, minutes)` | one event: what one station measures at one minute |
| `generate_events(stations, storms, start_time, minutes)` | all events, minute by minute, one at a time (`yield`) |

### Try it

Save this as `try_simulator.py` outside the repository, and run it from the
repository root with `PYTHONPATH=. python ~/try_simulator.py`:

```python
from datetime import datetime, timezone

from stormtracker.simulator import SimulatedStorm, generate_events, make_stations

stations = make_stations(count=3, seed=42, columns=3)
storm = SimulatedStorm(0, 0, 60, 0, radius_km=30, peak_gusts_kmh=110)
start = datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc)

for event in generate_events(stations, [storm], start, minutes=31):
    if event.event_time.minute % 10 == 0:
        print(event.event_time.strftime("%H:%M"), event.station_id, event.wind_gusts_kmh)
```

The output shows the storm moving from west to east:

| Time | `ST-0001` | `ST-0002` | `ST-0003` |
|---|---|---|---|
| 10:00 | **105.3** | **75.2** | 50.6 |
| 10:10 | 74.1 | **105.4** | **82.3** |
| 10:20 | 42.4 | **81.1** | **105.8** |
| 10:30 | 15.0 | 49.5 | 74.3 |

Bold values are 75 km/h or more.

## Logging (built)

Run a small simulation from the repository root:

```bash
python -m stormtracker.run_simulator           # INFO
python -m stormtracker.run_simulator --debug   # also every event
```

To page through the `--debug` output, add `2>&1 | less` (`Space`: next page,
`q`: quit).

| Level | What is logged |
|---|---|
| `INFO` | seed, start and end of a run, number of stations and events, settings of each storm, each storm forming and disappearing |
| `DEBUG` | every event. A full day with 1,000 stations is about 300 MB |

Each line starts with the computer's time. The time inside a message is the
**simulated** time.

The simulator only writes messages (`logger = logging.getLogger(__name__)`).
The script that runs it decides what is shown (`logging.basicConfig`).
`is_alive(storm, minutes)` tells whether a storm exists at a given minute.

## Sensor faults (built)

`add_faults(events, config, seed)` takes the clean events and makes some of them
faulty. The simulator itself does not change.

```text
generate_events(...)  ->  add_faults(...)  ->  engine
     clean events          faulty events
```

Each rate in `FaultConfig` is between 0.0 (never, the default) and 1.0 (always).

| Setting | Fault | Caught by |
|---|---|---|
| `missing_value_rate` | one measurement is `None` | nothing: the event is still valid |
| `missing_event_rate` | the event is not sent | nothing: there is no event |
| `negative_value_rate` | gusts are -1.0 | `invalid_reasons()` |
| `low_gusts_rate` | speed 80.0, gusts 50.0 | `invalid_reasons()` |
| `not_finite_rate` | gusts are `nan` | `invalid_reasons()` |
| `missing_time_zone_rate` | event time without time zone | `invalid_reasons()` |
| `unknown_station_rate` | station ID `ST-0000` | `is_known_station()` |

The log counts the faults that were added. One event can get several faults, so
the counts can be higher than the number of rejected events.

Try it with 2% of each fault:

```bash
python -m stormtracker.run_simulator --faults
```

## Delivery faults (built)

These happen on the way to the engine. The order of the whole stream is:

```text
generate_events -> add_faults -> add_delivery_faults -> add_delays -> engine
```

| Setting in `DeliveryConfig` | Fault | What the engine should do |
|---|---|---|
| `duplicate_rate` | the same event arrives twice | keep the first |
| `conflict_rate` | same station and time, gusts 200.0 | keep the first, record the conflict |
| `delay_rate` | the event arrives 1 to `max_delay_minutes` late | accept it, or reject it as too late |

### How delays work

A delayed event waits in a "waiting room" while all other events carry on. It is
sent when the stream has passed its arrival time (event time plus delay).

```text
sent:      10:00 A, 10:00 B (delayed 2 min), 10:01 A, 10:01 B, 10:02 A, 10:02 B, 10:03 A
received:  10:00 A, 10:01 A, 10:01 B, 10:02 A, 10:02 B, 10:00 B, 10:03 A
```

The waiting room is a **heap** (`heapq`): a list that always gives the smallest
item first, here the event that is due next.

## Full-size runs

| Setting | Default | Meaning |
|---|---|---|
| `--stations` | 3 | number of stations |
| `--minutes` | 91 | length of the simulation |
| `--seed` | 42 | the same seed gives the same run |
| `--faults` | off | add all sensor and delivery faults at 2% |
| `--debug` | off | log every event |

A full day with 1,000 stations (`/usr/bin/time -l` measures time and memory on
macOS):

```bash
/usr/bin/time -l python -m stormtracker.run_simulator \
  --stations 1000 --minutes 1440 --faults
```

Result on 2026-12-21: 1,467,011 events in 5.6 seconds, about 20 MB of memory.
The same run on Linux gave the same number of events and faults. This does not
show that the output was identical or correct: the counts depend on the random
fault rolls, so different weather or station positions can give the same number.
