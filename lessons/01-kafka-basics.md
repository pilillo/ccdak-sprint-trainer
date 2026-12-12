# Kafka in 5 minutes

**Why it matters:** every other topic builds on four words: record, topic, partition, offset. If these are clear, the rest of the exam gets much easier.

<div class="dia"><svg viewBox="0 0 640 210" role="img" aria-label="A partition log with offsets 0 to 7. A producer appends at the end; consumer group A reads at offset 3 and group B at offset 6."><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="f"/></marker></defs><text x="20" y="30">Partition 0 of topic "orders"</text><rect class="b" x="20" y="70" width="58" height="52"/><rect class="b" x="84" y="70" width="58" height="52"/><rect class="b" x="148" y="70" width="58" height="52"/><rect class="b" x="212" y="70" width="58" height="52"/><rect class="b" x="276" y="70" width="58" height="52"/><rect class="b" x="340" y="70" width="58" height="52"/><rect class="b" x="404" y="70" width="58" height="52"/><rect class="y" x="468" y="70" width="58" height="52"/><text x="42" y="102">0</text><text x="106" y="102">1</text><text x="170" y="102">2</text><text x="234" y="102">3</text><text x="298" y="102">4</text><text x="362" y="102">5</text><text x="426" y="102">6</text><text class="ty" x="490" y="102">7</text><path class="ln" d="M610 96H534" marker-end="url(#a)"/><text x="548" y="84">new</text><text x="548" y="150" class="m">producer</text><text x="548" y="168" class="m">appends</text><path class="ln" d="M241 176V130" marker-end="url(#a)"/><text x="186" y="196">group A reads 3</text><path class="ln" d="M433 176V130" marker-end="url(#a)"/><text x="380" y="196">group B reads 6</text></svg></div>

## Records
A **record** (also called a message or event) has a **key**, a **value**, a **timestamp** and optional **headers**. Once written it never changes.

## Topics and partitions
A **topic** is a named stream of records. It is split into **partitions**. Each partition is an ordered, append-only log stored on a broker. Every record in a partition gets the next **offset**: 0, 1, 2 and so on. Offsets are per partition, not per topic.

**Order is guaranteed only within one partition.** Records with the same key go to the same partition, so you get ordering per key.

## Brokers and clients
A **broker** is a Kafka server, and a group of brokers is a **cluster**. **Producers** write records. **Consumers** pull records and remember how far they got by offset. Reading a record does **not** delete it. Records disappear only when retention removes them.

## Consumer groups in one line
Consumers with the same `group.id` share the partitions of a topic between them. Different groups each read everything, independently.

## Configs to know
| Setting | Default | What it does |
|---|---|---|
| `num.partitions` | 1 | Partitions when none is given (including auto-created topics) |
| `default.replication.factor` | 1 | Replicas when none is given (production: set 3) |
| `auto.create.topics.enable` | true | Create a topic on first use (usually off in production) |
| `retention.ms` | 604800000 (7 days) | How long records are kept |

## Exam traps
- "Kafka guarantees order across a topic." No, only within a partition.
- "Consuming removes the message." No, consumers just move their offset.
- Partitions can be **added but never removed**, and adding them changes which partition a key lands in.

## Recap
- Topic → partitions → records with offsets.
- Same key, same partition, ordered.
- Consumers pull and track offsets; retention deletes, not reading.
