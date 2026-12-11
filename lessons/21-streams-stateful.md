# Stateful processing and windows

**Why it matters:** aggregations, state stores and window types make up most of the harder Streams questions.

<div class="dia"><svg viewBox="0 0 640 230" role="img" aria-label="Three window types on a timeline: tumbling windows are fixed and don't overlap; hopping windows are fixed and overlap; session windows grow with activity and end after a gap."><text x="20" y="20" class="m">time →</text><text x="20" y="56">Tumbling</text><rect class="y" x="140" y="38" width="150" height="26"/><rect class="b" x="292" y="38" width="150" height="26"/><rect class="y" x="444" y="38" width="150" height="26"/><text x="20" y="116">Hopping</text><rect class="y" x="140" y="90" width="150" height="20"/><rect class="b" x="215" y="112" width="150" height="20"/><rect class="y" x="290" y="90" width="150" height="20"/><rect class="b" x="365" y="112" width="150" height="20"/><text x="20" y="176">Session</text><rect class="y" x="140" y="160" width="110" height="26"/><rect class="y" x="330" y="160" width="190" height="26"/><text x="258" y="178" class="m">gap</text><text x="20" y="218" class="m">tumbling = size · hopping = size + advance · session = inactivity gap</text></svg></div>

## Aggregations
`groupByKey()` or `groupBy()` gives a grouped stream. `count()`, `reduce()` or `aggregate()` then gives a **KTable** of results. `groupBy` changes the key, so it repartitions.

## State stores
Stateful operations keep their state in **state stores**: **RocksDB** on local disk by default, or in memory. Each store is backed by a compacted **changelog topic**. After a failure, or when a task moves, the store is rebuilt from the changelog. To make that faster:
- **`num.standby.replicas`**: warm copies on other instances
- keep `state.dir` on **persistent disk**, so a restart only replays the missing part

**Interactive queries** let your app read its own stores (for example from a REST endpoint).

## When results come out
A KTable sends **updates**, not just final results. Record caching (`statestore.cache.max.bytes`, 10 MB) and `commit.interval.ms` (30 s, or 100 ms with exactly-once) decide how often. For one final result per window, use `suppress(untilWindowCloses(...))`.

## Windows
| Type | Defined by | Example |
|---|---|---|
| **Tumbling** | size; no overlap | `TimeWindows.ofSizeWithNoGrace(Duration.ofMinutes(5))` |
| **Hopping** | size + advance; overlap | `.advanceBy(Duration.ofMinutes(1))` |
| **Sliding** | max time difference between records | `SlidingWindows.ofTimeDifferenceWithNoGrace(...)` |
| **Session** | inactivity gap; one per key, merges | `SessionWindows.ofInactivityGapWithNoGrace(...)` |

Time comes from each **record's timestamp** (event time, through a `TimestampExtractor`), not from the wall clock. **Stream time** only moves forward as records arrive.

## Late data and grace
A record that arrives after its window has ended is still accepted during the **grace period** (`ofSizeAndGrace(size, grace)`). After window end + grace, late records are **dropped**.

## Configs to know
| Setting | Default | What it does |
|---|---|---|
| `num.standby.replicas` | 0 | Warm state copies |
| `state.dir` | temp directory | Local RocksDB location |
| `statestore.cache.max.bytes` | 10 MB | Caching before results are emitted |
| `commit.interval.ms` | 30000 (100 with EOS) | Commit and flush frequency |

## Exam traps
- count, reduce, aggregate and joins are **stateful**. filter, map and mapValues are not.
- Hopping windows overlap; tumbling windows don't.
- With no grace period, a late record is dropped as soon as its window closes.

## Recap
- Grouping + aggregation → KTable backed by RocksDB and a changelog.
- Standby replicas and persistent state.dir speed up recovery.
- Tumbling, hopping, sliding, session; grace for late data.
