# CCDAK syllabus: what to know

This list covers what you need for the **Confluent Certified Developer for Apache Kafka (CCDAK)** exam. The topics and concepts are standard Apache Kafka and Confluent Platform knowledge. Every question in the trainer is original.

Each heading matches a topic in the trainer, and every topic has short lessons in the trainer's Learn tab (also readable in [`lessons/`](lessons/)). Tick items off as you go.

The exam itself is organised in six domains. These are the weights reported for the current outline (check the official exam guide, as they can change): Application development 28%, Kafka fundamentals 23%, Kafka Connect 15%, Observability 13%, Kafka Streams 12%, Application testing 8%. The trainer's mock exam draws its 60 questions in these proportions.

> Exam formats change. Check the official exam page before you book: https://www.confluent.io/certification/

---

## 1. Fundamentals and architecture
- [ ] Brokers, topics, partitions, offsets, segments
- [ ] Ordering: guaranteed only within a partition; same key → same partition
- [ ] Replication: leader and followers, replication factor ≤ number of brokers
- [ ] ISR, `replica.lag.time.max.ms`, high watermark
- [ ] `unclean.leader.election.enable`: availability vs durability
- [ ] Partitions can be added, never removed; adding them changes where keys land
- [ ] Controller role: leader election and metadata
- [ ] KRaft: controller quorum, `process.roles`, majority quorum (3 or 5 nodes), `kafka-storage format`, `kafka-metadata-quorum`; ZooKeeper removed in Kafka 4.0
- [ ] `auto.create.topics.enable`, `num.partitions`, `default.replication.factor`
- [ ] Zero-copy transfer and when it's lost (TLS)

## 2. Producers
- [ ] Mandatory settings: `bootstrap.servers`, `key.serializer`, `value.serializer`
- [ ] `acks` = 0 / 1 / all (default all since 3.0) and how it combines with `min.insync.replicas`
- [ ] Partitioning: murmur2 hash of the key; sticky partitioning for null keys
- [ ] Batching and throughput: `batch.size`, `linger.ms`, `compression.type`, `buffer.memory`
- [ ] Timeouts: `max.block.ms`, `request.timeout.ms`, `delivery.timeout.ms`
- [ ] Retries and ordering: `max.in.flight.requests.per.connection`
- [ ] Idempotence: producer ID, sequence numbers, requirements
- [ ] Transactions: `transactional.id`, `sendOffsetsToTransaction`, exactly-once consume-transform-produce
- [ ] Retriable vs non-retriable errors; message size limits (`max.request.size`, `message.max.bytes`, `max.message.bytes`)
- [ ] `client.id`

## 3. Consumers
- [ ] Consumer groups: one partition per consumer in a group; idle consumers; several groups = publish-subscribe
- [ ] `subscribe()` vs `assign()`, `seek()`
- [ ] Offsets: `__consumer_offsets`, commit "last + 1", auto commit vs `commitSync` / `commitAsync`
- [ ] Delivery semantics: at-most-once, at-least-once, exactly-once
- [ ] `auto.offset.reset` (earliest / latest / none)
- [ ] Liveness: `session.timeout.ms`, `heartbeat.interval.ms`, `max.poll.interval.ms`, `max.poll.records`
- [ ] Rebalancing: triggers, eager vs cooperative, Range / RoundRobin / Sticky / CooperativeSticky assignors, static membership (`group.instance.id`)
- [ ] `isolation.level`, last stable offset
- [ ] Thread safety (`wakeup()`), parallel processing patterns
- [ ] Lag; fetch settings (`fetch.min.bytes`, `fetch.max.wait.ms`)
- [ ] Share groups / Queues for Kafka (KIP-932), a newer feature

## 4. Topics and storage
- [ ] `cleanup.policy`: delete, compact, compact,delete
- [ ] Compaction and tombstones, `delete.retention.ms`
- [ ] Retention: `retention.ms` (7 days), `retention.bytes` (per partition), ms > minutes > hours precedence
- [ ] Segments: `segment.bytes`, `segment.ms`; the active segment is never cleaned
- [ ] Topic-level overrides with `kafka-configs`
- [ ] Tiered storage: `remote.storage.enable`, `local.retention.ms` vs `retention.ms`, delete policy only

## 5. Kafka Streams
- [ ] Library model: application instances, tasks, threads, parallelism = input partitions
- [ ] `application.id`, internal topics (repartition, changelog)
- [ ] KStream vs KTable vs GlobalKTable
- [ ] Stateless vs stateful operations; state stores (RocksDB), changelogs, standby replicas
- [ ] Repartitioning (`selectKey`, `map`, then group or join); co-partitioning
- [ ] Joins: stream-stream (windowed), stream-table, table-table, GlobalKTable
- [ ] Windows: tumbling, hopping, sliding, session; grace period
- [ ] Serdes; DSL vs Processor API (`process()`, `forward()`, connected state stores)
- [ ] Punctuators: `STREAM_TIME` vs `WALL_CLOCK_TIME`
- [ ] Error handling: deserialization, processing and production exception handlers; uncaught exception handler (`REPLACE_THREAD`, `SHUTDOWN_CLIENT`, `SHUTDOWN_APPLICATION`)
- [ ] `processing.guarantee=exactly_once_v2`
- [ ] Testing with `TopologyTestDriver`

## 6. Kafka Connect
- [ ] Source vs sink connectors; picking Connect vs Streams vs ksqlDB
- [ ] Standalone vs distributed; workers, `group.id`, rebalancing
- [ ] Internal topics: configs, offsets, status
- [ ] REST API (port 8083)
- [ ] Tasks and `tasks.max`
- [ ] Converters vs Single Message Transforms (SMTs)
- [ ] Error handling and the dead letter queue
- [ ] CDC (log-based, e.g. Debezium) vs JDBC polling

## 7. Schema Registry
- [ ] Why it exists; Avro, Protobuf, JSON Schema
- [ ] Wire format: magic byte + 4-byte schema ID
- [ ] Subjects and naming strategies (TopicName, RecordName, TopicRecordName)
- [ ] Compatibility: BACKWARD (default), FORWARD, FULL, NONE, *_TRANSITIVE; which changes each allows
- [ ] Avro evolution rules: defaults, type promotions
- [ ] Storage in `_schemas`; high availability (one primary)
- [ ] REST API: register, get latest, change compatibility, test compatibility
- [ ] Client config `schema.registry.url`, caching

## 8. ksqlDB
- [ ] STREAM vs TABLE
- [ ] Push (`EMIT CHANGES`) vs pull queries; persistent queries (CSAS / CTAS, `INSERT INTO`)
- [ ] `CREATE STREAM ... WITH (KAFKA_TOPIC=...)` over existing topics
- [ ] `PARTITION BY`, `GROUP BY`, windows, joins
- [ ] `SHOW QUERIES`, `TERMINATE`

## 9. Security
- [ ] Encryption (TLS), authentication (SASL: PLAIN, SCRAM, GSSAPI, OAUTHBEARER; mTLS), authorization (ACLs)
- [ ] `security.protocol` values; keystore vs truststore; `ssl.client.auth`
- [ ] `sasl.mechanism`, `sasl.jaas.config`
- [ ] ACL operations and resources; `kafka-acls`; ACL storage in KRaft

## 10. Monitoring and observability
- [ ] JMX; Prometheus + Grafana
- [ ] Broker: UnderReplicatedPartitions, OfflinePartitionsCount, ActiveControllerCount, RequestQueueSize
- [ ] Clients: request latency, error and retry rates, `records-lag-max`, `bufferpool-wait-ratio`, `batch-size-avg`
- [ ] Consumer health: `time-between-poll-avg/max`, rebalance metrics; `-` offsets in `kafka-consumer-groups`
- [ ] Broker request timing: RequestQueueTimeMs, LocalTimeMs, RemoteTimeMs; BytesIn/OutPerSec
- [ ] Kafka Streams metrics and `state()`; interceptors; correlation IDs in headers
- [ ] Connect status and restarts through the REST API

## 10b. Application testing
- [ ] `MockProducer` (history, `completeNext`, `errorNext`) and `MockConsumer` (`addRecord`, `updateBeginningOffsets`, `setPollException`, `committed`)
- [ ] `TopologyTestDriver`: TestInputTopic, TestOutputTopic, state store access, `advanceWallClockTime`, `close()`
- [ ] `schema.registry.url=mock://...` for tests
- [ ] Integration tests with Testcontainers; what unit tests can't catch
- [ ] Testing SMTs and serdes; `kafka-producer-perf-test` / `kafka-consumer-perf-test`

## 11. CLI and administration
- [ ] `kafka-topics`, `kafka-configs`, `kafka-console-producer` / `kafka-console-consumer`
- [ ] `kafka-consumer-groups` (describe, reset offsets with `--execute`)
- [ ] `kafka-reassign-partitions`, `kafka-dump-log`, `kafka-acls`
- [ ] Admin API: `Admin.create`, futures and `ExecutionException`, `createTopics`, `incrementalAlterConfigs`, group offsets and lag from code

## 12. REST Proxy
- [ ] Purpose; producing (`POST /topics/<topic>`); stateful consumer instances; Avro with Schema Registry
- [ ] Content types (`application/vnd.kafka.json.v2+json`), instance expiry, committing offsets, running several proxies

---

## Official exam outline → lessons
Every item of the current outline, with the lessons that cover it. ksqlDB and REST Proxy aren't in this outline; their lessons are kept but marked optional.

**Kafka fundamentals**
| Outline item | Lessons |
|---|---|
| Connect to a secured Apache Kafka cluster | Security |
| Understand delivery guarantees | Producer reliability; Offsets and delivery semantics; Transactions |
| How consumer groups and partitions interact | Consumer groups and rebalancing |
| Define topic configurations | Storage; Kafka in 5 minutes |
| Handle consumer group offsets | Offsets and delivery semantics; CLI essentials |
| Purpose of the partitioner and how the default works | Producer basics and partitioning |
| Consumer assign vs subscribe | Consumer groups and rebalancing |
| The Apache Kafka resource hierarchy | Inside a request |
| The lifecycle of a request | Inside a request |

**Application development**
| Outline item | Lessons |
|---|---|
| Producer configurations | Producer basics; Producer reliability; Producer throughput |
| Serialization and deserialization | Producer basics; Schema Registry |
| Describe transactions | Transactions and exactly-once |
| Configure consumer groups | Consumer groups; Consumer liveness and tuning |
| Design keys for partition strategies; data partitioning requirements | Designing keys, partitions, headers and topic changes |
| Design headers | Designing keys, partitions, headers and topic changes |
| Consume messages | Consumer groups; Offsets |
| Common data formats | Schema Registry; Schema evolution; Connect converters |
| Apply error handling | Producer reliability; Debugging; Streams error handling; Connect converters, SMTs and errors |
| Best practices for modifying topics | Designing keys, partitions, headers and topic changes; Storage; Admin API |

**Kafka Streams**
| Outline item | Lessons |
|---|---|
| Streams vs consumers and producers | Streams concepts |
| Stateful and stateless processing | Stateful processing and windows |
| Exactly-once for Kafka Streams | Streams concepts; Transactions |
| Streams vs tables | Streams concepts |
| DSL vs Processor API | Streams concepts; Streams error handling and the Processor API |

**Kafka Connect**
| Outline item | Lessons |
|---|---|
| Create and configure connectors; source and sink properties | Connect architecture; Running Connect through REST |
| Worker properties | Connect architecture |
| Connector scalability | Connect architecture; Scaling and deployment |
| Connect offsets | Connect architecture |
| Single Message Transforms | Converters, SMTs and error handling |
| The Connect REST interface | Running Connect through REST |

**Application testing**
| Outline item | Lessons |
|---|---|
| Common testing tools | Testing Kafka applications |
| CLI tools | CLI essentials; Admin API |
| Horizontal and vertical scaling | Scaling and deployment |
| Common deployment frameworks | Scaling and deployment |

**Observability**
| Outline item | Lessons |
|---|---|
| Understand lag | Metrics that matter; Debugging |
| Performance metrics | Metrics that matter; Inside a request |
| Configure logging / log4j | Logging and alerts |
| Common errors | Debugging; Logging and alerts |
| Configure alerts | Logging and alerts |

## Sources and credits

- **Apache Kafka documentation** (https://kafka.apache.org/documentation/) and **Confluent documentation** (https://docs.confluent.io/) are the reference for every fact here.
- All questions in this trainer were written from scratch. They are not real exam questions.
- Not affiliated with, endorsed by, or sponsored by Confluent, Inc. or the Apache Software Foundation. Confluent and CCDAK are trademarks of Confluent, Inc.; Apache Kafka is a trademark of the Apache Software Foundation.
