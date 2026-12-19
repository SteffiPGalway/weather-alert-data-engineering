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

## Moving storm (being built, M2 task 2)

`SimulatedStorm` is what really happens in the simulation. `StormCell` is what
the engine later detects from the measurements.

| Field | Meaning |
|---|---|
| `start_east_km`, `start_north_km` | centre of the storm at the start |
| `speed_east_kmh` | positive: west to east, negative: east to west |
| `speed_north_kmh` | positive: south to north, negative: north to south |
| `radius_km` | how far its wind reaches |
| `peak_gusts_kmh` | gusts at the centre |

**Position:** start + speed x time. With minutes:
`start_east_km + speed_east_kmh * minutes / 60`, and the same for north.

**Gusts:** they get weaker evenly from the centre to the edge of the radius.
Outside the radius there is a calm background of 15 km/h.

Example with `peak_gusts_kmh=110` and `radius_km=30`:

| Distance from centre | Gusts |
|---|---|
| 0 km | 110 |
| 10 km | 78.3 |
| 20 km | 46.7 |
| 30 km or more | 15 |

A storm counts from 75 km/h, so here only about 11 km around the centre.
