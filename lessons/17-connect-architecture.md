# Kafka Connect architecture

**Why it matters:** Connect is about 15% of the exam. Know the parts (connector, task, worker), the two modes, and when to choose Connect over Streams.

<div class="dia"><svg viewBox="0 0 640 220" role="img" aria-label="A database feeds a source connector's tasks, which write to Kafka. Sink connector tasks read from Kafka and write to S3. All tasks run on a cluster of workers."><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="f"/></marker></defs><rect class="b" x="10" y="80" width="100" height="56"/><text x="22" y="112">Database</text><rect class="o" x="130" y="30" width="380" height="160" rx="6"/><text x="140" y="50" class="m">Connect cluster (workers share a group.id)</text><rect class="b" x="145" y="66" width="120" height="40"/><text x="155" y="91">source task 1</text><rect class="b" x="145" y="114" width="120" height="40"/><text x="155" y="139">source task 2</text><rect class="y" x="280" y="80" width="80" height="56"/><text class="ty" x="292" y="112">Kafka</text><rect class="b" x="375" y="90" width="120" height="40"/><text x="385" y="115">sink task 1</text><rect class="b" x="530" y="80" width="100" height="56"/><text x="542" y="112">S3</text><path class="ln" d="M110 100H141" marker-end="url(#a)"/><path class="ln" d="M265 100H276" marker-end="url(#a)"/><path class="ln" d="M360 110H371" marker-end="url(#a)"/><path class="ln" d="M495 110H526" marker-end="url(#a)"/></svg></div>

## The parts
- **Connector**: a plugin plus its config. It knows the external system and **splits the work into tasks**.
- **Task**: does the actual copying. `tasks.max` is an upper limit; a connector may create fewer (a JDBC source makes at most one task per table).
- **Worker**: a JVM process that runs connectors and tasks.
- **Source** connectors bring data **into** Kafka. **Sink** connectors take data **out**.

## Standalone vs distributed
| | Standalone | Distributed |
|---|---|---|
| Workers | 1 | Many, sharing a `group.id` |
| Config | Properties file | **REST API** (port 8083) |
| Source offsets | Local file | `offset.storage.topic` |
| Fault tolerance | None | Tasks rebalance to surviving workers |

Distributed mode keeps everything in three compacted Kafka topics: **`config.storage.topic`**, **`offset.storage.topic`** and **`status.storage.topic`**. When a worker joins or dies, connectors and tasks are **rebalanced**.

## Offsets
- **Source** connectors save their own position (a row ID, a file position, a database log position) in the **offsets topic**.
- **Sink** connectors are ordinary consumers. Their offsets go to a consumer group called **`connect-<connector name>`**.

## Choosing the tool
| Need | Tool |
|---|---|
| Copy data in or out of a known system (DB, S3, Elasticsearch) | Connect |
| Every insert, update **and delete** from a database | Log-based CDC source (for example Debezium), not JDBC polling |
| Joins, aggregations, running totals | Kafka Streams or ksqlDB |
| Light per-record changes while copying | Connect SMTs |

Install plugins in a directory listed in `plugin.path`. Exactly-once delivery for source connectors exists since Kafka 3.3 (`exactly.once.source.support=enabled` on the workers).

## Configs to know
| Setting | Default | What it does |
|---|---|---|
| `group.id` (worker) | none | Workers with the same ID form one cluster |
| `config/offset/status.storage.topic` | none | The internal topics (use RF 3) |
| `plugin.path` | none | Where connector plugins live |
| `tasks.max` (connector) | 1 | Max parallel tasks |
| `connector.class` | none | Which plugin to run |

## Exam traps
- A JDBC source with 3 tables and `tasks.max=5` runs **3** tasks.
- Sink offsets are in `__consumer_offsets` (group `connect-<name>`), not in the Connect offsets topic.
- Polling with a query misses deletes. CDC reads the database's transaction log.

## Recap
- Connector splits the work, tasks copy, workers run them.
- Distributed = REST + 3 internal topics + rebalancing.
- Connect moves data; Streams processes it.
