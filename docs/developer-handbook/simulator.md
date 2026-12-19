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
| `start_east_km`, `start_north_km` | centre of the storm at the start |
| `speed_east_kmh` | positive: west to east, negative: east to west |
| `speed_north_kmh` | positive: south to north, negative: north to south |
| `radius_km` | how far its wind reaches |
| `peak_gusts_kmh` | gusts at the centre |

Places are in kilometres east and north of the grid's starting point. The storm
moves in a straight line at a constant speed and keeps its size and strength.

### Step by step

| Step | Function | Status |
|---|---|---|
| 1. Where is the centre after some minutes? | `storm_position(storm, minutes)` | built |
| 2. How far is a place from the centre? | `distance_km(...)` | built |
| 3. How strong are the gusts at that distance? | `gusts_at_distance(storm, distance)` | built |
| 4. Put steps 1 to 3 together | `gusts_at(storm, east_km, north_km, minutes)` | built |

### 1. Position

Position = start + speed x time. The speed is per hour, so minutes are divided
by 60:

    east_km  = start_east_km  + speed_east_kmh  * minutes / 60
    north_km = start_north_km + speed_north_kmh * minutes / 60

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
