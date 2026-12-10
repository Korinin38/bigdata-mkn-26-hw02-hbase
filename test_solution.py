import time
from solution import Storage, create_rowkey, store_event_as_entry, restore_event_from_entry

def test_conversion():
    event = {"event_id": "01",
    "vehicle_id": "1", 
    "event_time": 10, 
    "speed": 114, 
    "engine_temperature": 95, 
    "alarm": False}

    assert restore_event_from_entry(store_event_as_entry(event)) == event


def test_single_load():
    from hbase_client import connect
    connection = connect()
    storage = Storage(connection)
    try:
        storage.create_schema()
        event = {"event_id": "01",
        "vehicle_id": "1", 
        "event_time": time.time_ns() // 1_000_000, 
        "speed": 114, 
        "engine_temperature": 95, 
        "alarm": False}
        storage.load([event])

        row_key = create_rowkey(event["vehicle_id"], event["event_time"], event["event_id"])

        assert restore_event_from_entry(storage.connection.table("all_events").row(row_key)) == event
    finally:
        storage.delete_schema()
        connection.close()


def test_get_trip_simple():
    from hbase_client import connect
    connection = connect()
    timestamp = time.time_ns() // 1_000_000
    storage = Storage(connection)
    try:
        storage.create_schema()
        event = {"event_id": "01",
        "vehicle_id": "1", 
        "event_time": timestamp, 
        "speed": 114, 
        "engine_temperature": 95, 
        "alarm": False}
        storage.load([event])
        row_key = create_rowkey(event["vehicle_id"], event["event_time"], event["event_id"])

        # the event is in the table
        assert restore_event_from_entry(storage.connection.table("all_events").row(row_key)) == event

        result = list(storage.get_trip(vehicle_id=event["vehicle_id"], time_from=timestamp, time_to=timestamp + 1))

        # the get_trip is correct
        assert len(result) == 1
        print(result[0])
        assert restore_event_from_entry(result[0]) == event
    finally:
        storage.delete_schema()
        connection.close()


def test_get_latest_simple():
    from hbase_client import connect
    connection = connect()
    timestamp = time.time_ns() // 1_000_000
    storage = Storage(connection)
    try:
        storage.create_schema()
        event = {"event_id": "01",
        "vehicle_id": "1", 
        "event_time": timestamp, 
        "speed": 114, 
        "engine_temperature": 95, 
        "alarm": False}
        storage.load([event])
        row_key = create_rowkey(event["vehicle_id"], event["event_time"], event["event_id"])

        # the event is in the table
        assert restore_event_from_entry(storage.connection.table("all_events").row(row_key)) == event

        result = list(storage.get_latest(vehicle_id=event["vehicle_id"], limit=1))

        # the get_trip is correct
        assert len(result) == 1
        print(result[0])
        assert restore_event_from_entry(result[0]) == event
    finally:
        storage.delete_schema()
        connection.close()


def test_get_latest_exact():
    from hbase_client import connect
    connection = connect()
    timestamp = time.time_ns() // 1_000_000
    storage = Storage(connection)
    try:
        storage.create_schema()

        events = [{"event_id": str(i).zfill(2), "vehicle_id":"1", "event_time": timestamp + i // 10} for i in range(0, 30)]

        storage.load(events)

        # assert len(list(restore_event_from_entry(storage.connection.table("all_events").scan(row_start='')))) == 30
        result = list(storage.get_latest(vehicle_id="1", limit=20))
        assert len(result) == 20
        print(result)
        for r in result[:10]:
            assert restore_event_from_entry(r)["event_time"] == timestamp + 2
        for r in result[10:20]:
            assert restore_event_from_entry(r)["event_time"] == timestamp + 1

        for r_prev, r_next in zip(result[:9], result[1:10]):
            assert restore_event_from_entry(r_prev)["event_id"] < restore_event_from_entry(r_next)["event_id"]
        for r_prev, r_next in zip(result[10:19], result[19:20]):
            assert restore_event_from_entry(r_prev)["event_id"] < restore_event_from_entry(r_next)["event_id"]
    finally:
        storage.delete_schema()
        connection.close()

def test_get_latest_partial():
    # TODO
    from hbase_client import connect
    connection = connect()
    timestamp = time.time_ns() // 1_000_000
    storage = Storage(connection)
    try:
        storage.create_schema()

        events = [{"event_id": str(i).zfill(2), "vehicle_id":"1", "event_time": timestamp + i // 10} for i in range(0, 25)]

        storage.load(events)

        # assert len(list(restore_event_from_entry(storage.connection.table("all_events").scan(row_start='')))) == 30
        result = list(storage.get_latest(vehicle_id="1", limit=10))
        assert len(result) == 10
        print(*[restore_event_from_entry(r) for r in result], sep="\n")
        for r in result[:5]:
            assert restore_event_from_entry(r)["event_time"] == timestamp + 2
        for r in result[5:10]:
            assert restore_event_from_entry(r)["event_time"] == timestamp + 1

        # for r_prev, r_next in zip(result[:4], result[1:5]):
        #     assert restore_event_from_entry(r_prev)["event_id"] < restore_event_from_entry(r_next)["event_id"]
        for r_prev, r_next in zip(result[5:9], result[6:10]):
            assert restore_event_from_entry(r_prev)["event_id"] < restore_event_from_entry(r_next)["event_id"]
    finally:
        storage.delete_schema()
        connection.close()

# TODO: MAKE TRIVIAL TESTS