# Storage: segments, retention, compaction

**Why it matters:** retention and compaction questions are about what gets deleted, when, and why some data lives longer than you expect.

<div class="dia"><svg viewBox="0 0 640 230" role="img" aria-label="A partition is a row of segment files. Old closed segments are deleted by retention; the active segment receives writes. Below, compaction keeps only the latest value per key."><text x="20" y="28">One partition = several segment files</text><rect class="b" x="20" y="44" width="140" height="44"/><text x="32" y="72">segment 0 (closed)</text><rect class="b" x="170" y="44" width="140" height="44"/><text x="182" y="72">segment 1 (closed)</text><rect class="b" x="320" y="44" width="140" height="44"/><text x="332" y="72">segment 2 (closed)</text><rect class="y" x="470" y="44" width="150" height="44"/><text class="ty" x="482" y="72">active segment</text><path class="ln" d="M20 98H160"/><text x="20" y="116" class="m">deleted first by retention</text><text x="470" y="116" class="m">never deleted or compacted</text><text x="20" y="152">Compaction keeps the latest value per key</text><rect class="b" x="20" y="166" width="80" height="40"/><text x="30" y="191">A=1</text><rect class="b" x="106" y="166" width="80" height="40"/><text x="116" y="191">B=1</text><rect class="b" x="192" y="166" width="80" height="40"/><text x="202" y="191">A=2</text><rect class="b" x="278" y="166" width="80" height="40"/><text x="288" y="191">B=null</text><text x="372" y="191">→</text><rect class="y" x="400" y="166" width="80" height="40"/><text class="ty" x="410" y="191">A=2</text><rect class="b" x="486" y="166" width="96" height="40"/><text x="496" y="191">B=null*</text><text x="400" y="222" class="m">* tombstone, removed later</text></svg></div>

## Segments
Each partition is stored as a series of **segment** files (`.log` plus index files). Only the newest, the **active segment**, receives writes. A new segment starts (it **rolls**) when the active one reaches `segment.bytes` (1 GiB) or is older than `segment.ms` (7 days). **The active segment is never deleted or compacted.**

## cleanup.policy=delete (the default)
Old segments are deleted when they are older than `retention.ms` (7 days) or when the partition is bigger than `retention.bytes` (no limit by default). Deletion works on **whole segments**, so a record can stay a little longer than the retention time. `retention.bytes` is **per partition**.

Broker-wide defaults use `log.` names (`log.retention.hours=168`). If several are set, **ms beats minutes beats hours**. Topic overrides use the short names (`retention.ms`).

## cleanup.policy=compact
The log cleaner keeps **at least the latest value for each key** and removes older values in the background. Offsets never change, so compacted partitions have gaps. To delete a key, write a **tombstone**: the key with a `null` value. Tombstones stay for `delete.retention.ms` (1 day), so consumers have time to see the delete. `compact,delete` does both: it compacts by key and also drops segments past retention.

## Size limits
| Setting | Default | Where |
|---|---|---|
| `message.max.bytes` | about 1 MB | Broker: largest record batch |
| `max.message.bytes` | about 1 MB | Topic override of the above |
| `max.request.size` | 1 MB | Producer: largest request |
| `max.partition.fetch.bytes` / `fetch.max.bytes` | 1 MB / 50 MB | Consumer fetch limits |

## Tiered storage
With tiered storage (KIP-405, production-ready since Kafka 3.9), closed segments are copied to cheap remote storage such as S3, and only recent data stays on the broker's disks.
- Turn it on with `remote.log.storage.system.enable=true` on the broker and `remote.storage.enable=true` on the topic.
- `retention.ms` / `retention.bytes` still set the **total** retention. `local.retention.ms` / `local.retention.bytes` set how much stays on local disk.
- Consumers don't change. Reading old offsets simply fetches from remote storage, more slowly.
- It works for `cleanup.policy=delete` topics only, not compacted ones.

## Configs to know
| Setting | Default | What it does |
|---|---|---|
| `cleanup.policy` | delete | delete, compact, or compact,delete |
| `retention.ms` | 7 days | Time-based retention (-1 = forever) |
| `retention.bytes` | -1 | Size-based retention, per partition |
| `segment.bytes` / `segment.ms` | 1 GiB / 7 days | When to roll a new segment |
| `delete.retention.ms` | 1 day | How long tombstones stay |
| `min.cleanable.dirty.ratio` | 0.5 | How much uncompacted data triggers cleaning |

## Exam traps
- Compaction doesn't mean "exactly one value per key at all times". Older values remain until the cleaner runs, and the active segment isn't cleaned.
- A tombstone needs a **key**. A null key with a null value means nothing.
- `retention.bytes` is per partition, not per topic.
- Tiered storage doesn't change how clients work, and compacted topics can't use it.
- Change retention for one topic with `kafka-configs --alter --entity-type topics ... --add-config retention.ms=...`. No restart is needed.

## Recap
- Segments roll; only closed segments get deleted or compacted.
- delete = by time or size; compact = latest per key; tombstones delete keys.
- ms > minutes > hours; topic config overrides broker default.
