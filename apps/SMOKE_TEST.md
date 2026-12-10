# Protocol smoke runs

From the repo root, validate a **saved qtap log** with Python 3.8+:

```sh
apps/validate_smoke.py redis /tmp/qtap-redis.log
```

Choose `redis`, `mysql`, `kafka`, `redis-tls`, or `mysql-tls`. Use one log per
run with the default Compose project names. A nonzero exit lists the missing
evidence by client. Offline validation needs neither Docker nor root.

The validator checks a protocol-specific TCP connection, client container,
executable and PID for Go, Java, Node and Ruby (Go only for Kafka). It matches
successful Redis and MySQL workload statements to connections by ID. The
default MySQL stack prints console summaries rather than `DatabaseRequest`
events: those identify the client by executable basename, outgoing direction
and workload table, but cannot identify an individual connection. TLS modes
also require detected probes and TLS introspection on the attributed connection.

## Collect a fresh log

On a Linux host with Docker Compose, Go, clang/LLVM and OpenJDK 17, build with
`make build`. In a root shell, pick one app and mode:

```sh
app=redis               # redis, mysql, or kafka
target=test             # test-tls for encrypted Redis or MySQL
log=/tmp/qtap-$app-$target.log
./bin/qtap --log-level info --log-encoding console >"$log" 2>&1 &
pid=$!
```

Wait for `starting TLS Probes` in the log, then run and tear down that app:

```sh
make -C "apps/$app" "$target"
make -C "apps/$app" clean
kill "$pid"
wait "$pid"
mode=$app
[ "$target" != test-tls ] || mode=$app-tls
apps/validate_smoke.py "$mode" "$log"
```
