# Metrics that matter

**Why it matters:** observability is about 13% of the exam. Know where metrics come from and which handful signal real trouble.

<div class="dia"><svg viewBox="0 0 640 220" role="img" aria-label="Three columns of key metrics: broker (UnderReplicatedPartitions, OfflinePartitionsCount, ActiveControllerCount, RequestQueueSize), producer (request-latency-avg, record-error-rate, bufferpool-wait-ratio), consumer (records-lag-max, time-between-poll-max, rebalance-rate-per-hour)."><rect class="y" x="20" y="20" width="190" height="180"/><text class="ty" x="32" y="46">Broker</text><text class="ty" x="32" y="80">UnderReplicated…</text><text class="ty" x="32" y="104">OfflinePartitions…</text><text class="ty" x="32" y="128">ActiveControllerCount</text><text class="ty" x="32" y="152">RequestQueueSize</text><rect class="b" x="225" y="20" width="190" height="180"/><text x="237" y="46">Producer</text><text x="237" y="80">request-latency-avg</text><text x="237" y="104">record-error-rate</text><text x="237" y="128">record-retry-rate</text><text x="237" y="152">bufferpool-wait-ratio</text><rect class="b" x="430" y="20" width="190" height="180"/><text x="442" y="46">Consumer</text><text x="442" y="80">records-lag-max</text><text x="442" y="104">time-between-poll-max</text><text x="442" y="128">rebalance-rate-per-hour</text><text x="442" y="152">fetch-latency-avg</text></svg></div>

## Where metrics come from
Brokers and Java clients expose metrics through **JMX**, as MBeans such as `kafka.server:type=ReplicaManager,name=UnderReplicatedPartitions`. A common setup: the Prometheus **JMX exporter** collects them, and **Grafana** draws dashboards. Clients can also be read in code with `producer.metrics()`.

## Broker health
| Metric | Healthy | Means when bad |
|---|---|---|
| `UnderReplicatedPartitions` | 0 | Followers are behind, or a broker is down |
| `UnderMinIsrPartitionCount` | 0 | `acks=all` writes are failing |
| `OfflinePartitionsCount` | 0 | Partitions have **no leader**: no reads or writes |
| `ActiveControllerCount` | exactly 1 summed over the cluster | 0 = no controller; more than 1 = split brain |
| `IsrShrinksPerSec` / `IsrExpandsPerSec` | low | Replicas flapping in and out of the ISR |
| `RequestHandlerAvgIdlePercent` | high | Low = I/O threads saturated |
| `RequestQueueSize` | low | Requests waiting for I/O threads |
| `BytesInPerSec` / `BytesOutPerSec` | trend | Traffic, per topic or total |

Request time is broken down as `TotalTimeMs` = `RequestQueueTimeMs` + `LocalTimeMs` + **`RemoteTimeMs`** (waiting for followers; it grows for `acks=all` when followers are slow) + `ResponseSendTimeMs`.

## Producer
`record-send-rate`, `request-latency-avg`, **`record-error-rate`** (data not delivered), `record-retry-rate`, `batch-size-avg`, `compression-rate-avg`, `bufferpool-wait-ratio` (blocked on buffer).

## Consumer
**`records-lag-max`** (falling behind), `records-consumed-rate`, `fetch-latency-avg`, **`time-between-poll-avg/max`** (near `max.poll.interval.ms` = trouble), `commit-latency-avg`, `rebalance-rate-per-hour`, `last-rebalance-seconds-ago`.

## Streams and Connect
Streams reports metrics at thread, task, processor and store level. `metrics.recording.level=DEBUG` adds more detail. Connect reports per connector and task, including task status and error counts.

## Exam traps
- `ActiveControllerCount` is about the whole cluster: exactly one.
- `OfflinePartitionsCount > 0` is an emergency. Under-replicated is the earlier warning.
- Growing lag means the consumer is too slow, not that the producer is slow.

## Recap
- JMX → Prometheus → Grafana.
- Broker: under-replicated, offline, controller count, request queue.
- Clients: latency, errors, lag, time between polls.
