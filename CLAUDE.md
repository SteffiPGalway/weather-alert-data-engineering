# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Collaborative Software Engineering Mode

Written by the project's maintainer ("I" / "me"), addressed to Claude ("you").

I want to develop this project collaboratively with you. You are my engineering partner, not an autonomous developer who completes the entire project on my behalf.

My primary goal is to develop the **Weather Event Streaming & Storm Cell Tracking Platform**.

I want to remain the active developer, original author, main contributor, and maintainer of this project. We are building this software together.

### 1. Understand Before Implementing

- Inspect the existing repository before proposing changes.
- Explain the current architecture and identify relevant technical issues.
- Discuss possible solutions and their trade-offs with me.
- Do not make significant architectural decisions without my approval.

### 2. Collaborative Implementation

- Work on one small, clearly defined task at a time.
- Explain what we are going to implement and why.
- Wait for my approval before modifying files.
- Give me the opportunity to implement parts of the solution myself.
- Do not automatically complete an entire milestone.
- Explain important algorithms, design patterns, and implementation decisions.

### 3. Testing and Code Review

- Discuss relevant test scenarios with me.
- Run tests and explain the results.
- Review my code constructively.
- Help me understand failures instead of silently fixing everything.
- Explain potential improvements without implementing unrelated changes.

### 4. Git Workflow

- Work with dedicated feature branches.
- Explain which files have changed and why.
- Review changes with me before committing.
- Suggest meaningful English commit messages.
- Do not commit, push, merge, or rewrite Git history without my explicit approval.

### 5. Learning and Professional Development

- Explain unfamiliar concepts when they become relevant.
- Challenge my technical decisions constructively.
- Help me recognise architectural trade-offs and technical debt.
- Avoid unnecessary complexity and overengineering.

### 6. Communication

- Communicate with me in English.
- Write code, comments, documentation, and commit messages in English.
- I use macOS and VS Code.
- Use vi instead of nano when suggesting terminal editors.
- Do not overwhelm me with additional tasks or unrelated project ideas.
- Stop after each agreed task and wait for my feedback.

## What this is

An early-stage weather data prototype: poll Open-Meteo, store observations in PostgreSQL, evaluate threshold alerts. It is exploratory, not production code.

The next phase, per `README.md`, is a **custom event stream processing engine** in Python (event-time windowing, out-of-order and late data, idempotency, checkpointing and crash recovery) fed by **synthetic** weather data, with FastAPI, React/TypeScript and Prometheus/Grafana around it. The README is explicit that this is a new build "rather than simply extending the existing data pipeline". It has been started in `stormtracker/`. Apart from that package, everything under "Planned" in the README is a goal, not a description of the code.

Read `docs/STATUS.md` for the current task and the decisions made so far, and `docs/ROADMAP.md` for the milestones.

## Commands

```bash
# Install (requirements-dev.txt includes requirements.txt and adds pytest)
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
pip install -e .

# Run the simulator. --help lists the settings.
python -m stormtracker.run_simulator --faults

# Run all tests, or a single one. Neither Docker nor network access is needed.
python -m pytest
python -m pytest tests/test_validation.py::test_zero_is_valid

# Start PostgreSQL (5432) and Grafana (3000), then load the schema.
# Compose does not load it for you.
docker compose up -d
docker compose exec -T postgres psql -U weather -d weather_db < storage/db_setup.sql

# Run the pipeline: one pass over all cities, then hourly, forever
python -m orchestration.scheduler
```

Run modules from the repo root with `python -m`; packages import each other by top-level name (`config`, `ingestion`, `alerts`).

Run the tests with `python -m pytest`, not just `pytest`: only the first puts the repo root on the import path, which the tests need to find `stormtracker` and `tests`. The tests cover only `stormtracker/`, not the prototype. There is no lint configuration yet. Vitest is planned for the frontend.

## Architecture

The repository contains two separate parts: the new engine and the prototype. They do not import each other.

### New engine (`stormtracker/`)

- `events.py` defines `Station` and `WeatherEvent` as frozen dataclasses. They do not check their values, so invalid events can exist.
- `validation.py` has the rules for incoming events. The functions only answer a question. They keep no state, and nothing calls them yet apart from the tests.
  - `invalid_reasons()` returns a list of reasons, and an empty list means the event is valid. It reports problems instead of raising, so that one bad event cannot stop the engine. Call it first, because `is_too_late()` raises if the event time or its time zone is missing.
  - `is_known_station()`, `duplicate_status()`, and `is_too_late()` get what they compare with (station IDs, accepted events, newest event time, allowed delay) as parameters.
- `simulator.py` creates the station network and the storms, and yields the clean events one at a time.
- `faults.py` adds sensor faults to that stream. `delivery.py` adds duplicates, conflicts, and delays. The order is `generate_events`, `add_faults`, `add_delivery_faults`, `add_delays`. Each step has its own seeded random generator.
- `run_simulator.py` runs the whole chain and logs it. Only this script configures logging.
- `storms.py` defines the outputs, also as frozen dataclasses. `StormCell` is a snapshot of one storm at one moment, and `AlertChange` is one entry in the history of an alert. Nothing creates them yet.

`tests/moving_storm.py` and `tests/two_storms.py` are reference scenarios, not tests: measurements together with the storm cells and alert changes the engine has to produce from them in M3 to M5. `test_moving_storm.py`, `test_two_storms.py`, and `test_scenarios.py` check that they are consistent.

`docs/developer-handbook/` explains the daily workflow, the simulator, and problems that have come up. Keep it and `docs/STATUS.md` up to date.

### Prototype

`orchestration/scheduler.py` is the only working entry point and the only place the pieces are wired together. For each city in `config/cities.py`, sequentially:

`fetch_weather(city)` → `store_weather(data)` → `check_alerts(data)` → `store_alert(alert, city)` per alert

- The contract between stages is a plain dict built in `ingestion/fetch_weather.py`. Its keys are read by both `alerts/rules.py` and `ingestion/store_weather.py`, so renaming one means changing all three.
- `alerts/rules.py` is pure (dict in, list of alert dicts out). Everything else does network or database I/O.
- `store_weather.py` and `store_alerts.py` each open a new connection per row, with the same hardcoded credentials. These must match `docker-compose.yaml`.
- `scheduler.py` has no `__main__` guard: importing it starts the infinite loop.
- Nothing catches errors, so one failed request or insert stops the whole scheduler.
- Nothing deduplicates: polling the same observation twice inserts it twice.

## Known defects (prototype)

Remove entries as they are fixed.

- **Some stored values are not measurements.** Humidity (50) and pressure (1013) are hardcoded. Precipitation is always 0 because the request never asks for hourly data, so `FLOOD_RISK` cannot fire.
- **The `STORM` threshold is probably in the wrong unit.** The rule is `wind_speed > 20`, but Open-Meteo returns km/h by default, and 20 km/h is only a breeze.
- **Alert timestamps are processing time** (`datetime.utcnow()`), while `weather_data.timestamp` is the observation time from the API. The two cannot be joined on timestamp.
- **Standalone entry points crash.** `alerts/alert_engine.py`, `ingestion/fetch_weather.py` and `ingestion/store_weather.py` call `fetch_weather()` without its required `city_config` argument.
- **Leftovers:** Flask and its dependencies in `requirements.txt` are unused (from an earlier Flask app), and `weather_alert_platform.egg-info/` is tracked despite being gitignored.
