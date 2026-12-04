"""Заготовка решения домашней работы по HBase."""
import argparse
import json
from pathlib import Path


class Storage:
    def __init__(self, connection, distributed=False):
        self.connection = connection
        self.distributed = distributed

    def create_schema(self):
        """Подготовить хранилище; distributed=True включает требования задания 2."""
        raise NotImplementedError("Реализуйте создание хранилища")

    def load(self, events):
        """Загрузить последовательность словарей событий."""
        raise NotImplementedError("Реализуйте загрузку событий")

    def get_trip(self, vehicle_id, time_from, time_to):
        """Вернуть события автомобиля за [time_from, time_to) по (event_time, event_id)."""
        raise NotImplementedError("Реализуйте получение истории автомобиля")

    def get_latest(self, vehicle_id, limit=20):
        """Вернуть последние события: event_time убывает, event_id возрастает при равенстве."""
        raise NotImplementedError("Реализуйте получение последних событий")

    def get_alarms(self, time_from, time_to):
        """Вернуть все поля аварий за [time_from, time_to) по (event_time, event_id)."""
        raise NotImplementedError("Реализуйте поиск аварий")


def read_events(path):
    with path.open(encoding="utf-8") as source:
        for line in source:
            if line.strip():
                yield json.loads(line)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--distributed", action="store_true", help="Требования задания 2")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("schema", help="Создать хранилище")
    load = commands.add_parser("load", help="Загрузить JSON Lines")
    load.add_argument("file", type=Path)
    query = commands.add_parser("query", help="Выполнить запрос")
    queries = query.add_subparsers(dest="kind", required=True)
    trip = queries.add_parser("trip")
    trip.add_argument("--vehicle", required=True)
    latest = queries.add_parser("latest")
    latest.add_argument("--vehicle", required=True)
    latest.add_argument("--limit", type=int, default=20)
    alarms = queries.add_parser("alarms")
    for interval in (trip, alarms):
        interval.add_argument("--from", dest="start", type=int, required=True)
        interval.add_argument("--to", dest="stop", type=int, required=True)
    args = parser.parse_args()

    from hbase_client import connect

    connection = connect()
    try:
        storage = Storage(connection, distributed=args.distributed)
        if args.command == "schema":
            storage.create_schema()
        elif args.command == "load":
            storage.load(read_events(args.file))
        else:
            if args.kind == "trip":
                result = storage.get_trip(args.vehicle, args.start, args.stop)
            elif args.kind == "latest":
                result = storage.get_latest(args.vehicle, args.limit)
            else:
                result = storage.get_alarms(args.start, args.stop)
            print(json.dumps(result, ensure_ascii=False))
    finally:
        connection.close()


if __name__ == "__main__":
    main()
