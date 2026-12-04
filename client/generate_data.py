"""Generate JSONL in delivery order; does not prescribe an HBase schema."""
import argparse
import json
import random
import time
from pathlib import Path


def generate(base_time, seed=42):
    rng = random.Random(seed)
    deliveries = []
    serial = 0
    for vehicle, count, step in [("test-001", 20000, 10)] + [
        (f"car-{index:03d}", 360, 10000) for index in range(20)
    ]:
        for index in range(count):
            # Some distinct events have equal event_time.
            timestamp = base_time + (index - index % 2 if vehicle == "test-001" else index) * step
            event = {
                "event_id": f"event-{serial:08d}",
                "vehicle_id": vehicle,
                "event_time": timestamp,
                "speed": rng.randrange(0, 141),
                "engine_temperature": rng.randrange(70, 121),
                "alarm": serial % 1000 == 0,
            }
            delivery = timestamp + rng.randrange(0, 86400001)
            deliveries.append((delivery, event))
            if serial % 100 == 0:
                repeated_delivery = min(delivery + rng.randrange(1, 60001), timestamp + 86400000)
                deliveries.append((repeated_delivery, event.copy()))
            serial += 1
    deliveries.sort(key=lambda item: item[0])
    return [event for _, event in deliveries]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--base-time", type=int, help="Unix milliseconds; default: two days ago")
    args = parser.parse_args()
    base_time = args.base_time if args.base_time is not None else int(time.time() * 1000) - 2 * 86400000
    events = generate(base_time, args.seed)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as output:
        for event in events:
            output.write(json.dumps(event) + "\n")
    print(f"{args.output}: {len(events)} records, base_time={base_time}, seed={args.seed}")


if __name__ == "__main__":
    main()
