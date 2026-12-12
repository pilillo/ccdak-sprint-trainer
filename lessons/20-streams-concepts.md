# Kafka Streams concepts

**Why it matters:** Streams questions start from the basics: what Streams is, KStream vs KTable, tasks and parallelism, and when a repartition happens.

<div class="dia"><svg viewBox="0 0 640 220" role="img" aria-label="An input topic with 4 partitions becomes 4 tasks, spread over two instances of the same application. Each task runs the same topology: source, filter, mapValues, sink."><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="f"/></marker></defs><text x="20" y="26">Topology (the same in every task)</text><rect class="b" x="20" y="38" width="100" height="34"/><text x="30" y="60">source</text><rect class="b" x="150" y="38" width="100" height="34"/><text x="160" y="60">filter</text><rect class="b" x="280" y="38" width="120" height="34"/><text x="290" y="60">mapValues</text><rect class="b" x="430" y="38" width="100" height="34"/><text x="440" y="60">sink</text><path class="ln" d="M120 55H146" marker-end="url(#a)"/><path class="ln" d="M250 55H276" marker-end="url(#a)"/><path class="ln" d="M400 55H426" marker-end="url(#a)"/><rect class="o" x="20" y="100" width="290" height="100" rx="6"/><text x="30" y="120" class="m">instance A (application.id = shop)</text><rect class="y" x="40" y="134" width="120" height="44"/><text class="ty" x="50" y="161">task 0 ← P0</text><rect class="y" x="170" y="134" width="120" height="44"/><text class="ty" x="180" y="161">task 1 ← P1</text><rect class="o" x="330" y="100" width="290" height="100" rx="6"/><text x="340" y="120" class="m">instance B (same application.id)</text><rect class="y" x="350" y="134" width="120" height="44"/><text class="ty" x="360" y="161">task 2 ← P2</text><rect class="y" x="480" y="134" width="120" height="44"/><text class="ty" x="490" y="161">task 3 ← P3</text></svg></div>

## A library, not a cluster
Kafka Streams is a **Java library** inside your app. There's no separate processing cluster to run. To scale, start more instances with the same **`application.id`**. That ID is also the consumer group ID and the prefix of internal topics (`<application.id>-…-repartition`, `…-changelog`).

## Streams vs a plain consumer and producer
| | Consumer + producer | Kafka Streams |
|---|---|---|
| Good for | Simple read, act, write | Transformations, joins, windows, aggregations |
| State | You build and recover it yourself | Local stores, backed by changelog topics and restored for you |
| Exactly-once | Transactions + `sendOffsetsToTransaction` by hand | `processing.guarantee=exactly_once_v2` |
| Scaling and failover | Consumer group rebalancing | The same, plus tasks and state migration |
| Time | Your own logic | Event time, windows, grace periods built in |

Both run inside your app. Streams is built on the same consumer and producer clients.

## Building a topology
The **DSL** gives high-level operations. The **Processor API** gives you control of each record and state store, and you can mix the two.

Stateless operations: `filter`, `map`, `mapValues`, `flatMap`, `selectKey`, `split` (branch), `merge`, `peek`, `foreach`. Write results with `to()`.

## KStream, KTable, GlobalKTable
| Abstraction | Each record is… | Typical use |
|---|---|---|
| **KStream** | an independent event | Clicks, payments, readings |
| **KTable** | an **update** to its key (null value = delete) | Current address, account balance |
| **GlobalKTable** | an update, with the **full** table copied to every instance | Small reference data for lookups |

A stream can become a table by aggregating it, and a table's changes form a stream (`toStream()`).

## Tasks and parallelism
Streams creates one **task** per input partition (per sub-topology). Tasks are spread over threads (`num.stream.threads`) and instances. **The most work that can happen in parallel equals the number of input partitions.** Extra threads sit idle.

## Repartitioning
Changing the key (`selectKey`, `map`, `flatMap`) followed by a step that needs data grouped by key (`groupByKey`, a join) makes Streams write the data to a **repartition topic** first. `mapValues` keeps the key, so it never causes a repartition. Prefer it when you can.

## Configs to know
| Setting | Default | What it does |
|---|---|---|
| `application.id` | none | App name, group ID, internal topic prefix |
| `bootstrap.servers` | none | Kafka brokers |
| `default.key.serde` / `default.value.serde` | none | Default serdes (override per step) |
| `num.stream.threads` | 1 | Threads per instance |
| `processing.guarantee` | at_least_once | Or `exactly_once_v2` |
| `state.dir` | temp directory | Where local state is stored |

## Exam traps
- Changing `application.id` starts the app **from scratch**: new group, new state.
- `map` can repartition; `mapValues` can't.
- Parallelism is capped by the number of partitions, not threads.

## Recap
- A library; scale by running more instances with the same application.id.
- KStream = events; KTable = latest per key; GlobalKTable = full copy everywhere.
- Changing the key before grouping or joining = repartition topic.
