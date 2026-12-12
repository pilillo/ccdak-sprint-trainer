# Logging and alerts

**Why it matters:** the exam asks how to configure Kafka's logs, how to change log levels without a restart, and which conditions deserve an alert.

<div class="dia"><svg viewBox="0 0 640 190" role="img" aria-label="Signals flow from brokers, clients, Connect and Streams into logs and metrics. Alerts fire on sustained conditions: offline partitions, controller count not 1, under min ISR, growing lag, failed tasks."><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="f"/></marker></defs><rect class="b" x="20" y="30" width="170" height="130"/><text x="36" y="58">brokers</text><text x="36" y="84">clients</text><text x="36" y="110">Connect</text><text x="36" y="136">Streams</text><rect class="b" x="240" y="30" width="140" height="56"/><text x="256" y="63">logs (log4j)</text><rect class="b" x="240" y="104" width="140" height="56"/><text x="256" y="137">metrics (JMX)</text><rect class="y" x="430" y="60" width="190" height="70"/><text class="ty" x="446" y="90">alerts on</text><text class="ty" x="446" y="112">sustained conditions</text><path class="ln" d="M194 60H236" marker-end="url(#a)"/><path class="ln" d="M194 132H236" marker-end="url(#a)"/><path class="ln" d="M384 132L426 110" marker-end="url(#a)"/></svg></div>

## How Kafka logs
- **Brokers and the CLI tools** log through Log4j. Up to Kafka 3.x the config file is `config/log4j.properties` (Log4j 1 syntax). **Kafka 4.0 moved to Log4j 2** (`config/log4j2.yaml`). Point to a different file with `KAFKA_LOG4J_OPTS`.
- **Java clients, Streams and Connect** log through **SLF4J**. Your app chooses the backend (Logback, Log4j 2) and its config. A typical setup is `org.apache.kafka=INFO`, raising one package to DEBUG when you investigate, for example `org.apache.kafka.clients.consumer` for rebalances.

## Broker log files
| File | What's in it |
|---|---|
| `server.log` | General broker log |
| `controller.log` | Controller decisions |
| `state-change.log` | Leader and ISR changes per partition |
| `kafka-request.log` | Each request (off by default: costly) |
| `log-cleaner.log` | Compaction |
| `kafka-authorizer.log` | ACL allow and deny decisions |

## Changing log levels without a restart
- **Broker:** `kafka-configs --bootstrap-server b:9092 --entity-type broker-loggers --entity-name 1 --alter --add-config kafka.server.ReplicaManager=DEBUG`
- **Connect worker:** `PUT /admin/loggers/{logger}` on the Connect REST API, with `{"level":"DEBUG"}`.
- Turn DEBUG off again afterwards. It is verbose, and the request log slows brokers down.

## What to alert on
| Condition | Why |
|---|---|
| `OfflinePartitionsCount` > 0 | Partitions with no leader: reads and writes fail. **Page someone.** |
| `ActiveControllerCount` summed ≠ 1 | No controller, or a split brain. **Page someone.** |
| `UnderMinIsrPartitionCount` > 0 | `acks=all` writes to those partitions fail |
| `UnderReplicatedPartitions` > 0 **for minutes** | Replication falling behind. Short spikes during restarts are normal |
| Consumer lag that **keeps growing** | Consumers can't keep up |
| `RequestHandlerAvgIdlePercent` near 0 | I/O threads saturated |
| p99 `TotalTimeMs` rising | Latency problems for clients |
| Disk usage high | A full disk stops the broker |
| Connect task **FAILED** | Data isn't flowing |
| Streams state **ERROR** / dead threads | The app has stopped processing |
| Producer `record-error-rate` > 0 | Data was not delivered |

Alert on conditions that **last** (for example 5 minutes), not on single samples, to avoid noise. The usual tools are Prometheus with Alertmanager, Grafana, Confluent Control Center, or the Confluent Cloud Metrics API.

## Common errors and what they tell you
`NotLeaderOrFollower` (retriable: metadata is out of date), `NotEnoughReplicas` (ISR is too small), `RecordTooLarge`, `TimeoutException` (unreachable broker, missing topic or full buffer), `CommitFailedException` (processing was too slow, so the consumer left the group), `SerializationException` / `RecordDeserializationException` (a poison pill: seek past it), `ProducerFenced` (a second producer with the same `transactional.id`), `*AuthorizationException` (a missing ACL).

## Exam traps
- Kafka 4.0 uses Log4j 2. Older versions use `log4j.properties`.
- Client libraries don't choose a logging backend for you. Your app does, through SLF4J.
- Change broker log levels with `kafka-configs --entity-type broker-loggers`. No restart is needed.
- Brief under-replication during a rolling restart is expected. Don't page on it.

## Recap
- Log4j for brokers (Log4j 2 since 4.0); SLF4J for clients. Change levels at runtime.
- Page on offline partitions and controller count. Warn on lasting under-replication, lag, saturation and failed tasks.
- Know what the common exceptions mean.
