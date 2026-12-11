# Producer throughput: batching and compression

**Why it matters:** "how do you improve throughput?" questions are about batching and compression, and about the latency you pay for them.

<div class="dia"><svg viewBox="0 0 640 200" role="img" aria-label="A batch fills with records until it reaches batch.size or linger.ms runs out, then it is sent. A longer linger gives fuller batches and fewer requests."><text x="20" y="28">A batch is sent when it's full OR when linger.ms runs out</text><text x="20" y="72">linger.ms = 0</text><rect class="y" x="160" y="54" width="40" height="28"/><rect class="y" x="210" y="54" width="40" height="28"/><rect class="y" x="260" y="54" width="40" height="28"/><rect class="y" x="310" y="54" width="40" height="28"/><text x="370" y="74" class="m">4 small requests</text><text x="20" y="132">linger.ms = 20</text><rect class="b" x="160" y="114" width="190" height="28"/><rect class="y" x="160" y="114" width="160" height="28"/><text class="ty" x="170" y="134">1 full batch</text><text x="370" y="134" class="m">1 request, compresses better</text><text x="20" y="182" class="m">Cost: each record may wait up to linger.ms before it is sent</text></svg></div>

## Batching
The producer groups records **per partition** into batches.
- **`batch.size`** is the maximum batch size **in bytes** (16 KB), not in records.
- **`linger.ms`** is how long to wait for more records before sending a batch that isn't full. The default is 5 ms since Kafka 4.0 (0 before).

Raising both gives fuller batches and fewer requests, so throughput goes up, at the cost of a little latency.

## Compression
`compression.type` can be `none` (the default), `gzip`, `snappy`, `lz4` or `zstd`. Compression is applied **per batch on the producer**, so bigger batches compress better. The broker stores batches as they arrive, and consumers decompress them. If a topic sets a **different** `compression.type` than the producer's (the topic default is `producer`, meaning "keep whatever the producer used"), the broker has to recompress, which costs CPU.

## The buffer
All unsent batches live in **`buffer.memory`** (32 MB). If the producer is faster than the brokers, the buffer fills up and `send()` blocks for up to `max.block.ms`, then throws. The metric `bufferpool-wait-ratio` shows this happening.

## Other levers
- More partitions mean more parallel batches and more consumers.
- `acks=1` or `0` is faster but gives up durability. The exam usually prefers batching and compression as the answer.
- `max.request.size` (1 MB) limits one request, and so the largest single record.

## Configs to know
| Setting | Default | What it does |
|---|---|---|
| `batch.size` | 16384 bytes | Max bytes per partition batch |
| `linger.ms` | 5 (Kafka 4.0+), 0 before | Wait for more records |
| `compression.type` | none | Codec applied to batches |
| `buffer.memory` | 32 MB | Memory for unsent records |
| `max.request.size` | 1 MB | Max bytes per request |

## Metrics to read
`batch-size-avg` (well below `batch.size`? raise `linger.ms`), `records-per-request-avg`, `compression-rate-avg`, `bufferpool-wait-ratio`.

## Exam traps
- `batch.size` is in **bytes**.
- Higher `linger.ms` raises latency even when traffic is low.
- Compression happens on the producer, not the broker (unless the topic forces a different codec).

## Recap
- Throughput = bigger batches (linger.ms, batch.size) + compression.
- Full buffer → send() blocks up to max.block.ms.
- Trade latency for throughput deliberately.
