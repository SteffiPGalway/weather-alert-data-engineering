# Weather Event Streaming & Observability Platform

## Overview

This repository contains an early-stage weather data engineering prototype that collects weather observations, stores them in a PostgreSQL database, and evaluates basic rule-based weather alerts.

The project is intended to evolve into a more advanced event-driven data engineering platform focused on stream processing, data quality, reliability, and observability.

## Current Implementation

The existing prototype includes:

- Weather data ingestion using the Open-Meteo API
- Location-based weather data collection
- Scheduled data ingestion
- PostgreSQL persistence
- Basic rule-based weather alert processing
- Docker Compose configuration for PostgreSQL and Grafana

The original project was initially designed around a Flask-based weather application. The current prototype is exploratory and is not intended for production use.

## New Engine (in development)

The stream processing engine is being built in `stormtracker/`, separately from the prototype. So far it contains:

- The event model for weather stations and measurements
- Rules for invalid, unknown-station, duplicate, and late events
- The definitions of storm cells and alert changes
- The weather simulator: a reproducible network of stations, moving storms with a life cycle that can merge and split, a stream of weather events, and configurable sensor and delivery faults

 `tests/` contains the tests and two reference scenarios with expected results. The engine does not process events yet. See `docs/STATUS.md` for the current status and `docs/ROADMAP.md` for the milestones.

## Planned Evolution

The next development phase will focus on building a custom weather event stream processing engine rather than simply extending the existing data pipeline.

Planned capabilities include:

- Event-time stream processing
- Custom time-based windowing
- Out-of-order event handling
- Late-arriving data handling
- Idempotent event processing
- Checkpointing and crash recovery
- Data quality validation
- Performance and throughput benchmarking
- Prometheus metrics and Grafana dashboards
- FastAPI-based REST API
- React and TypeScript frontend
- Automated integration and reliability testing

Apart from the first building blocks described above, these capabilities are not implemented yet.

## Running the Tests

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python -m pytest
```

To watch a small simulation and its log:

```bash
python -m stormtracker.run_simulator
```

For 1,000 stations over a full day, with faults:

```bash
python -m stormtracker.run_simulator --stations 1000 --minutes 1440 --faults
```

## Technology Stack

### New Engine

- Python
- pytest

### Existing Prototype

- Python
- PostgreSQL
- Open-Meteo API
- Docker Compose
- Grafana

### Planned Components

- Python-based custom stream processing engine
- FastAPI
- Pydantic
- React
- TypeScript
- Vite
- Tailwind CSS
- Prometheus
- Vitest

## Repository Structure

```
weather-alert-data-engineering/
├── alerts/
├── config/
├── docs/
├── ingestion/
├── orchestration/
├── storage/
├── stormtracker/
├── tests/
├── docker-compose.yaml
├── pyproject.toml
├── requirements.txt
├── requirements-dev.txt
├── setup.py
├── .gitignore
├── LICENSE
└── README.md
```

## Data and Privacy

The existing prototype retrieves publicly available weather observations through the Open-Meteo API, which does not require an API key for the current integration.

The planned development phase will use synthetic weather data to enable reproducible testing, controlled failure scenarios, and performance benchmarking.

No personal data or production credentials are required.

## Project Status

Early-stage prototype under active development.

This project is intended for software engineering and data engineering experimentation. It is not an official weather forecasting or emergency warning system.

## License

This project is licensed under the MIT License. See the LICENSE file for details.
