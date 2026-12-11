# Producer basics and partitioning

**Why it matters:** you need to know what happens between `send()` and the broker to answer questions on blocking, ordering and partition choice.

<div class="dia"><svg viewBox="0 0 640 200" role="img" aria-label="send() passes the record through the serializers and the partitioner into per-partition batches; a background sender thread ships the batches to brokers."><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="f"/></marker></defs><rect class="b" x="10" y="70" width="90" height="50"/><text x="22" y="100">send()</text><rect class="b" x="125" y="70" width="110" height="50"/><text x="135" y="100">serializers</text><rect class="b" x="260" y="70" width="110" height="50"/><text x="270" y="100">partitioner</text><rect class="o" x="395" y="30" width="120" height="130" rx="4"/><text x="403" y="50" class="m">batches</text><rect class="y" x="405" y="62" width="100" height="24"/><text class="ty" x="413" y="79">P0 batch</text><rect class="b" x="405" y="94" width="100" height="24"/><text x="413" y="111">P1 batch</text><rect class="b" x="405" y="126" width="100" height="24"/><text x="413" y="143">P2 batch</text><rect class="b" x="545" y="70" width="85" height="50"/><text x="553" y="92">sender</text><text x="553" y="110">thread</text><path class="ln" d="M100 95H121" marker-end="url(#a)"/><path class="ln" d="M235 95H256" marker-end="url(#a)"/><path class="ln" d="M370 95H391" marker-end="url(#a)"/><path class="ln" d="M515 95H541" marker-end="url(#a)"/><text x="400" y="190" class="m">buffer.memory holds all batches</text></svg></div>

## The send path
`send()` serializes the key and value, picks a partition, and adds the record to a **batch** for that partition. Then it returns a `Future<RecordMetadata>` straight away. A background **sender thread** ships the batches to the partition leaders. To react to the result, pass a **callback**. Calling `.get()` on the future makes the send synchronous, and slow.

`send()` only blocks when it has to wait for **metadata** (for example, the topic is unknown) or for **buffer space**. Both waits are capped by `max.block.ms`, after which you get a `TimeoutException`.

`KafkaProducer` **is thread-safe**: share one instance between threads. Call `flush()` to send everything now, and `close()` on shutdown.

## Required settings
`bootstrap.servers`, `key.serializer`, `value.serializer`. The bootstrap list is only for the first contact: the client discovers the other brokers from metadata, so you don't need to list them all.

## How the partition is chosen
1. If the record names a partition, that one is used.
2. If it has a **key**: `murmur2(key) % numPartitions`. Same key, same partition, as long as the partition count doesn't change.
3. If there's **no key**: **sticky partitioning**. The producer fills a batch for one partition, then moves to another. This makes bigger batches than sending each record to the next partition in turn.

For custom rules, implement `Partitioner` and set `partitioner.class`.

## Configs to know
| Setting | Default | What it does |
|---|---|---|
| `bootstrap.servers` | none | First brokers to contact |
| `key.serializer` / `value.serializer` | none | Turn objects into bytes |
| `client.id` | generated | Name in logs, metrics and quotas |
| `max.block.ms` | 60000 | Longest time `send()` may block |
| `buffer.memory` | 32 MB | Memory for unsent batches |
| `partitioner.class` | built-in | Custom partition logic |

## Exam traps
- The producer is thread-safe; the **consumer is not**.
- A null key doesn't mean "one record per partition in turn". Since Kafka 2.4 it's sticky.
- Adding partitions changes where keys go, which breaks per-key ordering between old and new data.
- `send()` returning doesn't mean the record was written. Check the callback or the future.

## Recap
- send() → serialize → partition → batch → sender thread.
- Key decides the partition; no key = sticky batches.
- send() blocks only for metadata or buffer, up to max.block.ms.
