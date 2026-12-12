# Designing keys, partitions, headers and topic changes

**Why it matters:** the exam asks you to choose keys, size partition counts, decide what belongs in headers, and change topics safely. These are design calls, not settings to memorize.

<div class="dia"><svg viewBox="0 0 640 200" role="img" aria-label="A record: the key decides the partition and the order of records; headers carry metadata such as trace IDs and don't affect the partition; the value is the payload."><rect class="y" x="20" y="40" width="160" height="60"/><text class="ty" x="36" y="66">key</text><text class="ty" x="36" y="88">orderId</text><rect class="b" x="190" y="40" width="200" height="60"/><text x="206" y="66">headers</text><text x="206" y="88" class="m">trace-id, source, type</text><rect class="b" x="400" y="40" width="220" height="60"/><text x="416" y="66">value</text><text x="416" y="88" class="m">the payload (schema)</text><text x="20" y="136" class="m">key → partition, ordering, compaction, joins</text><text x="20" y="160" class="m">headers → metadata only: no effect on partition or compaction</text><text x="20" y="184" class="m">value → business data</text></svg></div>

## Choosing a key
The key decides the partition, so it decides **what is kept in order together**. Pick the entity whose events must stay in order: `orderId`, `customerId`, `deviceId`.
- **Many distinct values** spread the load. A key with few values, such as a country or a status, creates **hot partitions**.
- The key is also what **compaction** keeps (the latest value per key) and what **joins** match on. A Streams join needs both sides keyed the same way.
- A **null key** spreads records with the sticky partitioner, but gives you no ordering.
- If one key is extremely hot, you can add a suffix to spread it (`deviceId-3`). You then lose strict ordering for that key.

## How many partitions?
- Size the count from **target throughput ÷ throughput per partition**, and from how many **consumers** you'll need. Add headroom.
- Partitions can be **added but never removed**, and adding them moves keys to different partitions. Plan ahead for keyed topics.
- Very many partitions cost something: more files, more memory in clients, and slower recovery after a broker failure.

## Custom partitioning
For special routing, such as sending VIP customers to their own partition, implement **`Partitioner`** and set `partitioner.class`. Or set the partition yourself in the `ProducerRecord`. `partitioner.ignore.keys=true` spreads keyed records as if they had no key.

## Headers
Headers are key-value pairs on each record (a **String key**, a **byte[] value**). Use them for **metadata**: correlation or trace IDs, the source system, an event type, a content type.
- They **don't** change the partition, and compaction ignores them.
- The same header key can appear more than once. `lastHeader(key)` returns the newest one.
- Keep them small. They travel with every record.
- In Connect, the `InsertHeader`, `HeaderFrom` and `DropHeaders` SMTs work with headers. In the Streams Processor API, `Record.headers()` gives you access.

```java
record.headers().add("trace-id", traceId.getBytes(StandardCharsets.UTF_8));
Header h = consumerRecord.headers().lastHeader("trace-id"); // h.value() is a byte[]
```

## Changing topics safely
| Change | How | Watch out for |
|---|---|---|
| More partitions | `kafka-topics --alter --partitions` | Keys move to new partitions |
| A config (retention and so on) | `kafka-configs --alter`, no restart | Remove an override with `--delete-config` |
| Replication factor | `kafka-reassign-partitions` with a plan that adds replicas | Not possible with `kafka-topics` |
| Rename | Not possible | Create a new topic, copy the data, move the clients |
| delete → compact | `kafka-configs` | Producers sending **null keys** get errors |
| Delete | `kafka-topics --delete` | Auto-creation may bring it back. Turn off `auto.create.topics.enable` |

## Exam traps
- Use headers for tracing, not the key: changing the key moves the record to another partition.
- A compacted topic rejects records with a null key.
- Neither `kafka-topics` nor a config can change the replication factor. Use reassignment.
- A low-cardinality key leads to skew, whatever the partition count.

## Recap
- Key = ordering, partitioning, compaction and joins. Choose one with many values.
- Plan partition counts up front. You can add partitions, but keys then move.
- Headers carry metadata. Change topics with care.
