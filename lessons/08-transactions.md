# Transactions and exactly-once

**Why it matters:** exactly-once questions test whether you know what transactions cover (Kafka to Kafka) and what they don't (your database, your email server).

<div class="dia"><svg viewBox="0 0 640 220" role="img" aria-label="Inside one transaction the app reads from the input topic, writes to the output topic and commits the input offsets. A read_committed consumer only sees committed output."><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="f"/></marker></defs><rect class="b" x="10" y="80" width="110" height="50"/><text x="20" y="110">input topic</text><rect class="o" x="150" y="30" width="300" height="150" rx="6"/><text x="160" y="50" class="m">one transaction</text><rect class="b" x="170" y="64" width="260" height="34"/><text x="180" y="86">process records</text><rect class="y" x="170" y="104" width="260" height="34"/><text class="ty" x="180" y="126">send() output records</text><rect class="y" x="170" y="144" width="260" height="30"/><text class="ty" x="180" y="164">sendOffsetsToTransaction()</text><rect class="b" x="480" y="80" width="150" height="50"/><text x="490" y="102">output topic</text><text x="490" y="120" class="m">read_committed</text><path class="ln" d="M120 105H166" marker-end="url(#a)"/><path class="ln" d="M434 105H476" marker-end="url(#a)"/><text x="150" y="208" class="m">commitTransaction(): output and offsets become visible together</text></svg></div>

## The API
1. Set a stable **`transactional.id`** for each producer instance. This also turns on idempotence.
2. `initTransactions()`: registers with the **transaction coordinator** and fences any older "zombie" producer that has the same ID.
3. `beginTransaction()`, then any number of `send()` calls.
4. `sendOffsetsToTransaction(offsets, consumer.groupMetadata())`: commits the input offsets **inside** the transaction.
5. `commitTransaction()` or `abortTransaction()`.

The output records and the consumer offsets commit **atomically**. This is exactly-once for **read-process-write** loops inside Kafka. The consumer in that loop must have `enable.auto.commit=false`.

## Under the hood
The coordinator keeps state in the internal `__transaction_state` topic. A commit or abort writes **control markers** into each partition the transaction touched. These markers take up offsets, so you'll see gaps.

## The consumer side
`isolation.level=read_committed` reads only committed data, and only up to the **last stable offset** (LSO): the start of the oldest open transaction. The default, `read_uncommitted`, also returns records from aborted transactions. A long-running transaction delays `read_committed` consumers.

## Kafka Streams
Set `processing.guarantee=exactly_once_v2` and Streams does all of the above for you.

## Configs to know
| Setting | Default | What it does |
|---|---|---|
| `transactional.id` | none | Turns on transactions and zombie fencing |
| `transaction.timeout.ms` | 60000 | Abort transactions left open too long |
| `isolation.level` (consumer) | read_uncommitted | Hide aborted and open transactions |
| `enable.auto.commit` (consumer) | true | Must be false in a transactional loop |

## Exam traps
- Transactions don't make writes to an **external** system exactly-once. Use idempotent writes there, or store offsets in the same database.
- `ProducerFencedException` means another instance with your `transactional.id` took over. Close the producer.
- In an exactly-once loop, offsets are committed by the **producer**, not by the consumer's `commitSync()`.

## Recap
- transactional.id → init, begin, send, sendOffsetsToTransaction, commit.
- read_committed consumers stop at the last stable offset.
- Exactly-once covers Kafka → Kafka; Streams: exactly_once_v2.
