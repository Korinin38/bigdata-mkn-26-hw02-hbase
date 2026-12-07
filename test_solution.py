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
    try:
        storage = Storage(connection)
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
    try:
        storage = Storage(connection)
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
        assert restore_event_from_entry(result[0][1]) == event
    finally:
        storage.delete_schema()
        connection.close()


def test_get_latest_simple():
    from hbase_client import connect
    connection = connect()
    timestamp = time.time_ns() // 1_000_000
    try:
        storage = Storage(connection)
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
        assert restore_event_from_entry(result[0][1]) == event
    finally:
        storage.delete_schema()
        connection.close()
