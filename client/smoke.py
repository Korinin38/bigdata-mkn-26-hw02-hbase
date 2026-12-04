"""Infrastructure test, independent of the homework's table schemas."""
import time
import uuid

from hbase_client import connect


def main():
    connection = connect()
    name = "infra_smoke_" + uuid.uuid4().hex
    created = False
    try:
        connection.create_table(name, {"v": {"time_to_live": 60}})
        created = True
        table = connection.table(name)
        now = int(time.time() * 1000)
        table.put(b"current", {b"v:value": b"ok"}, timestamp=now)
        table.put(b"expired", {b"v:value": b"old"}, timestamp=now - 120000)
        assert table.row(b"current") == {b"v:value": b"ok"}
        assert table.row(b"expired") == {}
        assert list(table.scan(row_start=b"current", row_stop=b"current\x00")) == [
            (b"current", {b"v:value": b"ok"})
        ]
        table.put(b"current", {b"v:value": b"ok"}, timestamp=now)
        assert len(list(table.scan())) == 1
        assert table.regions()
        print("OK: connection, create, put/get, range scan, TTL, regions")
    finally:
        if created:
            connection.disable_table(name)
            connection.delete_table(name)
        connection.close()


if __name__ == "__main__":
    main()
