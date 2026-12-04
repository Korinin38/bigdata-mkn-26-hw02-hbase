# Стенд для домашней работы по HBase

Условие: [homework-hbase.md](homework-hbase.md).

В комплекте два образа: сервер HBase 2.6.3 с Thrift v1 и клиент Python 3.12 с HappyBase, pytest и генератором данных. Таблицы, загрузчик и запросы студенты реализуют самостоятельно.

## Запуск

Нужны Docker Engine с Docker Compose v2 либо Docker Desktop. Для Docker выделите не менее 4 ГБ памяти и 2 CPU. Первая сборка скачивает дистрибутив HBase из архива Apache и зависимости Python. Поддерживаются amd64 и arm64 без принудительной эмуляции.

Из этой директории:

```bash
docker compose build
docker compose up -d --wait hbase
docker compose run --rm client python -m smoke
```

Если Compose установлен отдельной программой, используйте `docker-compose` вместо `docker compose` во всех командах.

Проверка должна вывести `OK: connection, create, put/get, range scan, TTL, regions`. Она создаёт временную таблицу и удаляет её после проверки. Проверяется в том числе, что TTL учитывает переданное время записи.

Интерфейс HBase: <http://localhost:16010>. Первый запуск может занять несколько минут. Если сервер не готов:

```bash
docker compose ps
docker compose logs --tail=100 hbase
```

## Работа с Python

Код решения размещайте в корне репозитория: он подключён в клиент как `/work`. Файлы сохраняются на компьютере после завершения контейнера. На Linux при создании файлов из контейнера можно добавить `--user "$(id -u):$(id -g)"` к `docker compose run`.

```bash
docker compose run --rm client bash
docker compose run --rm client python solution.py --help
docker compose run --rm client pytest -q
```

В `solution.py` подготовлены класс `Storage` и CLI. Создание хранилища, загрузка и три запроса оставлены
заглушками с `NotImplementedError`: их нужно реализовать. Устройство хранения выбираете самостоятельно.
Методы запросов должны возвращать списки словарей со всеми полями событий.

После реализации:

```bash
docker compose run --rm client python solution.py schema
docker compose run --rm client python solution.py load /data/events.jsonl
docker compose run --rm client python solution.py query latest --vehicle test-001 --limit 20
```

Для `query trip` укажите `--vehicle`, `--from` и `--to`; для `query alarms` — `--from` и `--to`.
Границы времени задаются целыми Unix-миллисекундами, верхняя граница не включается.
Для поведения из задания 2 добавьте `--distributed` перед подкомандой, например:

```bash
docker compose run --rm client python solution.py --distributed schema
docker compose run --rm client python solution.py --distributed load /data/events.jsonl
docker compose run --rm client python solution.py --distributed query latest --vehicle test-001
```

Флаг передаётся в `Storage` как `self.distributed`; способ выполнения требований в этом режиме реализуйте самостоятельно.
Команды `schema`, `load` и `query` до реализации соответствующих методов завершаются с `NotImplementedError`.
Команда `pytest -q` запускает проверки из репозитория, включая готовую проверку генератора данных.
Проверки своего решения добавьте самостоятельно.

В клиентском образе доступна функция подключения:

```python
from hbase_client import connect

connection = connect()
try:
    print(connection.tables())
finally:
    connection.close()
```

Адрес берётся из `HBASE_HOST` и `HBASE_PORT`, заданных в Compose. Клиент подключается к `hbase:9090` внутри Docker-сети. Используются buffered transport и binary protocol. На компьютер Thrift-порт не публикуется.

Для администрирования таблиц доступен HBase Shell:

```bash
docker compose exec hbase hbase shell
```

Справка HappyBase: <https://happybase.readthedocs.io/en/latest/api.html>. HBase Shell содержит встроенную команду `help`.

## Данные

Сгенерируйте уменьшенный входной файл:

```bash
docker compose run --rm client python -m generate_data /data/events.jsonl
```

Формат — JSON Lines: одно событие на строку, имена и типы полей соответствуют условию. Файл содержит 27 200 различных событий: 20 000 от испытательного автомобиля и по 360 от 20 обычных. Для обычных автомобилей интервал составляет 10 секунд; для испытательного — в среднем 100 событий в секунду, включая разные события с одинаковым временем. Около 0,1% событий аварийные. Добавлены 272 повторные доставки с неизменными полями; события перемешаны по времени доставки с задержками до 24 часов. Время доставки не входит в запись.

По умолчанию события начинаются за двое суток до генерации, чтобы они не истекли сразу после загрузки с TTL 30 дней. Для воспроизводимого набора можно указать `--seed 42 --base-time <Unix-миллисекунды>`. Один и тот же файл используйте для сравнения схем и повторных загрузок. После длительного перерыва создайте свежий набор и используйте чистые таблицы: TTL отсчитывается от времени события.

Генератор — входные данные для разработки, а не замена автоматическим проверкам решения. Граничные случаи из условия проверяются отдельными небольшими наборами.

## Остановка и хранение

```bash
docker compose down
```

Данные HBase остаются в именованном volume `hbase-homework_hbase-data`. Код решения и каталог `data/` остаются на компьютере. После повторного запуска таблицы доступны снова.

Чтобы начать с пустого HBase, выполните следующую команду. Она удаляет **все таблицы и данные этого стенда**:

```bash
docker compose down -v
```

## Устройство стенда

HBase работает в standalone-режиме: Master, RegionServer и ZooKeeper запускаются в одной JVM, данные хранятся на локальной файловой системе контейнера в `/data`, подключённой к volume. Thrift запускается отдельным процессом в том же контейнере. При остановке одного процесса контейнер завершается; при остановке контейнера оба процесса получают сигнал завершения.

Таблицы могут содержать несколько регионов, но все они обслуживаются одним RegionServer. На этом стенде можно проверить схему, распределение записей по регионам и результаты запросов; измерение масштабирования по нескольким серверам требует отдельного кластера. Автоматическое разбиение регионов при большом объёме данных выполняет HBase.

Дистрибутив сервера проверяется по зафиксированной SHA-512. Версии Python-зависимостей закреплены в `docker/client/requirements.txt`. Стенд предназначен для локального выполнения работы; внешние сервисы хранения не требуются.

Документация: [режимы HBase](https://hbase.apache.org/docs/configuration/hbase-run-models/), [исходный код Thrift v1](https://github.com/apache/hbase/tree/rel/2.6.3/hbase-thrift).
