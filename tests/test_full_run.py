from datetime import datetime, timezone

from stormtracker.delivery import DeliveryConfig, add_delays, add_delivery_faults
from stormtracker.faults import FaultConfig, add_faults
from stormtracker.simulator import SimulatedStorm, generate_events, make_stations

FAULTS = FaultConfig(**{name: 0.1 for name in FaultConfig.__dataclass_fields__})
DELIVERY = DeliveryConfig(duplicate_rate=0.1, conflict_rate=0.1, delay_rate=0.1)


def full_run(seed):
    """Run the whole chain and return every received event as text."""
    stations = make_stations(count=9, seed=seed, columns=3)
    storms = [SimulatedStorm(0, 0, 60, 0, 30, 110)]
    start = datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc)
    events = generate_events(stations, storms, start, minutes=30)
    events = add_faults(events, FAULTS, seed)
    events = add_delivery_faults(events, DELIVERY, seed)
    events = add_delays(events, DELIVERY, seed)
    return [repr(event) for event in events]


def test_two_runs_with_all_faults_are_identical():
    assert full_run(42) == full_run(42)
    assert full_run(42) != full_run(7)
