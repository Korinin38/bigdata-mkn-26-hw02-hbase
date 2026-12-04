#!/bin/bash
set -euo pipefail
mkdir -p /data/hbase /data/zookeeper
hbase master start &
master_pid=$!
thrift_pid=""
stop() {
    trap - TERM INT EXIT
    if [ -n "$thrift_pid" ]; then kill -TERM "$thrift_pid" 2>/dev/null || true; fi
    kill -TERM "$master_pid" 2>/dev/null || true
    wait || true
}
trap stop TERM INT EXIT
# HappyBase uses Thrift v1, buffered transport and binary protocol.
hbase thrift start -threadpool -p 9090 &
thrift_pid=$!
set +e
wait -n "$master_pid" "$thrift_pid"
status=$?
set -e
# Even an unexpected clean exit of either daemon must stop the container.
if [ "$status" -eq 0 ]; then status=1; fi
exit "$status"
