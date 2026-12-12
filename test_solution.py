import time
from solution import Storage, store_event_as_entry, restore_event_from_entry, create_alarm_rowkey

def test_conversion():
    event = {"event_id": "01",
    "vehicle_id": "1", 
    "event_time": 10, 
    "speed": 114, 
    "engine_temperature": 95, 
    "alarm": False}

    assert restore_event_from_entry(store_event_as_entry(event)) == event


def create_schema_simple(distributed):
    from hbase_client import connect
    connection = connect()
    storage = Storage(connection, distributed)
    try:
        storage.create_schema()
        event = {"event_id": "01",
        "vehicle_id": "1", 
        "event_time": time.time_ns() // 1_000_000, 
        "speed": 114, 
        "engine_temperature": 95, 
        "alarm": False}
        storage.load([event])

        row_key = storage._create_rowkey_regional(event["vehicle_id"], event["event_time"], event["event_id"])

        assert restore_event_from_entry(storage.connection.table("all_events").row(row_key)) == event
    finally:
        storage.delete_schema()
        connection.close()


def load_simple(distributed):
    from hbase_client import connect
    connection = connect()
    timestamp = time.time_ns() // 1_000_000
    storage = Storage(connection, distributed)
    try:
        storage.create_schema()
        events = [{"event_id": str(i).zfill(2), "vehicle_id":"1", "event_time": timestamp + i // 10} for i in range(0, 30)]
        print(len(events))
        storage.load(events)
        rk = storage._create_rowkey_regional(vehicle_id=events[0]["vehicle_id"], event_time=events[0]["event_time"], event_id=events[0]["event_id"]).encode("ASCII")
        assert restore_event_from_entry(storage.connection.table("all_events").row(rk)) == events[0]
        assert len(list(storage.connection.table("all_events").scan())) == 30

    finally:
        storage.delete_schema()
        connection.close()


def get_trip_simple(distributed):
    from hbase_client import connect
    connection = connect()
    timestamp = time.time_ns() // 1_000_000
    storage = Storage(connection, distributed)
    try:
        storage.create_schema()
        event = {"event_id": "01",
        "vehicle_id": "1",
        "event_time": timestamp,
        "speed": 114,
        "engine_temperature": 95,
        "alarm": False}
        storage.load([event])
        row_key = storage._create_rowkey_regional(event["vehicle_id"], event["event_time"], event["event_id"])

        # the event is in the table
        assert restore_event_from_entry(storage.connection.table("all_events").row(row_key)) == event

        result = list(storage.get_trip(vehicle_id=event["vehicle_id"], time_from=timestamp, time_to=timestamp + 1))

        # the get_trip is correct
        assert len(result) == 1
        print(result[0])
        assert result[0] == event
    finally:
        storage.delete_schema()
        connection.close()


def get_trip_no_vehicle(distributed):
    from hbase_client import connect
    connection = connect()
    timestamp = time.time_ns() // 1_000_000
    storage = Storage(connection, distributed)
    try:
        storage.create_schema()

        events = [{"event_id": str(i).zfill(2), "vehicle_id":"1", "event_time": timestamp + i // 10} for i in range(0, 30)]

        storage.load(events)

        result = list(storage.get_trip(vehicle_id="2", time_from=timestamp, time_to=timestamp + 1))
        assert len(result) == 0
    finally:
        storage.delete_schema()
        connection.close()


def get_trip_interval(distributed):
    from hbase_client import connect
    connection = connect()
    timestamp = time.time_ns() // 1_000_000
    storage = Storage(connection, distributed)
    try:
        storage.create_schema()

        events = [{"event_id": str(i).zfill(2), "vehicle_id":"1", "event_time": timestamp + i // 10} for i in range(0, 30)]

        storage.load(events)

        result = list(storage.get_trip(vehicle_id="1", time_from=timestamp, time_to=timestamp + 2))
        assert len(result) == 20
        for e, r in zip(events, result):
            assert e == r

    finally:
        storage.delete_schema()
        connection.close()


def get_trip_strict_borders(distributed):
    from hbase_client import connect
    connection = connect()
    timestamp = time.time_ns() // 1_000_000
    storage = Storage(connection, distributed)
    try:
        storage.create_schema()

        events = [{"event_id": str(i).zfill(2), "vehicle_id":"1", "event_time": timestamp + i // 10} for i in range(0, 30)]

        storage.load(events)

        result = list(storage.get_trip(vehicle_id="1", time_from=timestamp+1, time_to=timestamp + 2))
        assert len(result) == 10
        for e, r in zip(events[10:], result):
            assert e == r

    finally:
        storage.delete_schema()
        connection.close()


def get_latest_simple(distributed):
    from hbase_client import connect
    connection = connect()
    timestamp = time.time_ns() // 1_000_000
    storage = Storage(connection, distributed)
    try:
        storage.create_schema()
        event = {"event_id": "01",
        "vehicle_id": "1", 
        "event_time": timestamp, 
        "speed": 114, 
        "engine_temperature": 95, 
        "alarm": False}
        storage.load([event])
        row_key = storage._create_rowkey_regional(event["vehicle_id"], event["event_time"], event["event_id"])

        # the event is in the table
        assert restore_event_from_entry(storage.connection.table("all_events").row(row_key)) == event

        result = list(storage.get_latest(vehicle_id=event["vehicle_id"], limit=1))

        # the get_trip is correct
        assert len(result) == 1
        print(result[0])
        assert result[0] == event
    finally:
        storage.delete_schema()
        connection.close()


def get_latest_exact(distributed):
    from hbase_client import connect
    connection = connect()
    timestamp = time.time_ns() // 1_000_000
    storage = Storage(connection, distributed)
    try:
        storage.create_schema()

        events = [{"event_id": str(i).zfill(2), "vehicle_id":"1", "event_time": timestamp + i // 10} for i in range(0, 30)]

        storage.load(events)

        result = list(storage.get_latest(vehicle_id="1", limit=20))
        assert len(result) == 20
        print(result)
        for r in result[:10]:
            assert r["event_time"] == timestamp + 2
        for r in result[10:20]:
            assert r["event_time"] == timestamp + 1

        for r_prev, r_next in zip(result[:9], result[1:10]):
            assert r_prev["event_id"] < r_next["event_id"]
        for r_prev, r_next in zip(result[10:19], result[19:20]):
            assert r_prev["event_id"] < r_next["event_id"]
    finally:
        storage.delete_schema()
        connection.close()


def get_latest_partial(distributed):
    from hbase_client import connect
    connection = connect()
    timestamp = time.time_ns() // 1_000_000
    storage = Storage(connection, distributed)
    try:
        storage.create_schema()

        events = [{"event_id": str(i).zfill(2), "vehicle_id":"1", "event_time": timestamp + i // 10} for i in range(0, 25)]

        storage.load(events)

        result = list(storage.get_latest(vehicle_id="1", limit=10))
        assert len(result) == 10
        print(*result, sep="\n")
        for r in result[:5]:
            assert r["event_time"] == timestamp + 2
        for r in result[5:10]:
            assert r["event_time"] == timestamp + 1

        for r_prev, r_next in zip(result[:4], result[1:5]):
            assert r_prev["event_id"] < r_next["event_id"]
        for r_prev, r_next in zip(result[5:9], result[6:10]):
            assert r_prev["event_id"] < r_next["event_id"]
    finally:
        storage.delete_schema()
        connection.close()

def get_latest_partial_many(distributed):
    from hbase_client import connect
    connection = connect()
    timestamp = time.time_ns() // 1_000_000
    storage = Storage(connection, distributed)
    try:
        storage.create_schema()

        events = [{"event_id": str(i).zfill(2), "vehicle_id":"1", "event_time": timestamp + i // 10} for i in range(0, 30)]

        storage.load(events)

        result = list(storage.get_latest(vehicle_id="1", limit=15))
        assert len(result) == 15
        print(*[r for r in result], sep="\n")
        for r in result[:10]:
            assert r["event_time"] == timestamp + 2
        for r in result[10:15]:
            assert r["event_time"] == timestamp + 1

        for r_prev, r_next in zip(result[:9], result[1:10]):
            assert r_prev["event_id"] < r_next["event_id"]
        for r_prev, r_next in zip(result[10:14], result[11:15]):
            assert r_prev["event_id"] < r_next["event_id"]
    finally:
        storage.delete_schema()
        connection.close()


def test_create_schema_simple():
    create_schema_simple(distributed=False)


def test_load_simple():
    load_simple(distributed=False)


def test_get_trip_simple():
    get_trip_simple(distributed=False)


def test_get_trip_no_vehicle():
    get_trip_no_vehicle(distributed=False)


def test_get_trip_interval():
    get_trip_interval(distributed=False)


def test_get_trip_strict_borders():
    get_trip_strict_borders(distributed=False)


def test_get_latest_simple():
    get_latest_simple(distributed=False)


def test_get_latest_exact():
    get_latest_exact(distributed=False)


def test_get_latest_partial():
    get_latest_partial(distributed=False)


def test_get_latest_partial_many():
    get_latest_partial_many(distributed=False)


def test_create_schema_simple_distributed():
    create_schema_simple(distributed=True)


def test_load_simple_distributed():
    load_simple(distributed=True)


def test_get_trip_simple_distributed():
    get_trip_simple(distributed=True)


def test_get_trip_no_vehicle_distributed():
    get_trip_no_vehicle(distributed=True)


def test_get_trip_interval_distributed():
    get_trip_interval(distributed=True)


def test_get_trip_strict_borders_distributed():
    get_trip_strict_borders(distributed=True)


def test_get_latest_simple_distributed():
    get_latest_simple(distributed=True)


def test_get_latest_exact_distributed():
    get_latest_exact(distributed=True)


def test_get_latest_partial_distributed():
    get_latest_partial(distributed=True)


def test_get_latest_partial_many_distributed():
    get_latest_partial_many(distributed=True)

# TODO: make alarm tests
# TODO: make stress tests
# TODO: finalize README