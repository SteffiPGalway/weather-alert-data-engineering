# Roadmap

### M1 – Architecture, Event Model & Reference Scenarios

- Refactor the existing prototype and define event schemas, station identifiers, event timestamps, spatial coordinates, processing contracts, and alert lifecycle states.
- Create deterministic reference scenarios with explicitly defined expected storm cell and alert outputs.

### M2 – Synthetic Weather Network Simulator

- Implement a configurable, deterministic simulator for 1,000 geographically distributed weather stations.
- Generate moving, merging, splitting, and dissipating synthetic storm cells.
- Introduce configurable event duplication, delays, missing observations, invalid measurements, and out-of-order delivery.
- Generate events incrementally to avoid loading the entire dataset into memory.

### M3 – Custom Event-Time Stream Processing Engine

- Implement event-time windows, watermark management, event buffering, deduplication, and late-data handling from scratch in Python.
- Define deterministic event ordering and bounded state retention.
- Validate window results against an independent batch reference implementation.

### M4 – Spatial Storm Cell Detection & Tracking

- Implement a spatial adjacency graph and connected-component detection to group neighbouring stations into storm cells.
- Develop deterministic storm cell identifiers and tracking logic across consecutive event-time windows.
- Implement movement, merging, splitting, formation, and dissipation handling.
- Extend `StormCell` so that it shows which storm cells it came from after merging or splitting.
- Validate the algorithms against predefined synthetic reference scenarios.

### M5 – Stateful Alert Lifecycle Engine

- Implement a state machine for opening, escalating, de-escalating, and closing weather alerts.
- Introduce hysteresis and configurable transition rules to prevent unstable alert behaviour.
- Generate deterministic alert identifiers and canonical alert logs.
- Test all supported state transitions and storm cell lifecycle scenarios.

### M6 – Durable State, Checkpointing & Crash Recovery

- Implement persistent processing state, checkpoints, replay, and idempotent output handling.
- Use transactional persistence to maintain consistency between processing progress, storm cell state, and generated alerts.
- Inject failures at different processing stages and verify that recovered execution produces byte-identical canonical alert logs compared with uninterrupted execution.
- Support native PostgreSQL and a lightweight local persistence backend for offline acceptance tests.

### M7 – Observability, REST API & Visualisation

- Instrument the engine using Prometheus-compatible counters, gauges, and histograms.
- Expose metrics for throughput, processing latency, watermark lag, queue depth, active storm cells, alert transitions, checkpoint duration, and recovery operations.
- Develop PromQL queries, Grafana dashboards, and monitoring alert rules.
- Implement a FastAPI backend and React/TypeScript frontend to visualise storm cell evolution, alert lifecycles, and processing health.
- Provide a standalone Python metrics endpoint so monitoring data remains accessible without Docker, Prometheus, or Grafana.

### M8 – Performance, Reliability & End-to-End Validation

- Implement reproducible performance benchmarks and automated reliability tests.
- Measure throughput, p95 processing latency, memory consumption, and recovery duration.
- Validate processing results against deterministic reference scenarios and independent batch recomputation.
- Execute large-scale simulation and crash-recovery tests.
- Document the architecture, algorithms, processing guarantees, benchmark results, known limitations, and local execution instructions.

Docker Compose and Grafana integration will be optional. Core acceptance tests must remain executable without Docker or external services.
