# Consumer liveness and tuning

**Why it matters:** "why does my consumer keep getting kicked out of the group?" is a favourite exam story. Two different timers decide it.

<div class="dia"><svg viewBox="0 0 640 210" role="img" aria-label="Two timers: a background thread sends heartbeats, checked against session.timeout.ms; the main thread must call poll() again within max.poll.interval.ms."><text x="20" y="30">Background thread: heartbeats</text><g class="hb"><rect class="g" x="20" y="44" width="10" height="26"/><rect class="g" x="80" y="44" width="10" height="26"/><rect class="g" x="140" y="44" width="10" height="26"/><rect class="g" x="200" y="44" width="10" height="26"/><rect class="g" x="260" y="44" width="10" height="26"/><rect class="g" x="320" y="44" width="10" height="26"/></g><text x="350" y="64" class="m">every heartbeat.interval.ms (3 s)</text><text x="20" y="96" class="m">no heartbeats for session.timeout.ms (45 s) → the process is treated as dead</text><text x="20" y="140">Main thread: your poll loop</text><rect class="y" x="20" y="154" width="70" height="28"/><text class="ty" x="28" y="174">poll()</text><rect class="b" x="90" y="154" width="330" height="28"/><text x="100" y="174">processing the batch…</text><rect class="y" x="420" y="154" width="70" height="28"/><text class="ty" x="428" y="174">poll()</text><text x="20" y="204" class="m">the gap between polls must stay under max.poll.interval.ms (5 min), or the consumer leaves the group</text></svg></div>

## Two timers
- **`session.timeout.ms`** (45 s): heartbeats come from a **background thread**. If none arrive for this long, the coordinator decides the process is dead (a crash, or a long GC pause) and rebalances.
- **`max.poll.interval.ms`** (5 min): if your code doesn't call `poll()` again within this time, the consumer **leaves the group** itself, even though heartbeats are fine. Its partitions are reassigned, and its next commit fails with `CommitFailedException`.

Slow processing? Lower `max.poll.records` (500) or raise `max.poll.interval.ms`. Watch `time-between-poll-max`.

## Fetch tuning
| Setting | Default | Effect |
|---|---|---|
| `fetch.min.bytes` | 1 | Broker waits until this much data is ready… |
| `fetch.max.wait.ms` | 500 | …or this long, whichever comes first |
| `max.partition.fetch.bytes` | 1 MB | Max data per partition per fetch |
| `fetch.max.bytes` | 50 MB | Max data per fetch |
| `max.poll.records` | 500 | Max records one poll() returns |

Raise `fetch.min.bytes` for throughput, and lower it for latency.

## Threads
`KafkaConsumer` is **not thread-safe**. The only method you can call from another thread is **`wakeup()`**, which makes a blocked `poll()` throw `WakeupException` so you can shut down cleanly. To process in parallel:
- one consumer per thread, up to the number of partitions, or
- one polling thread that hands records to a worker pool. You must then commit an offset only after every record before it is done, and pause partitions if the workers fall behind.

## Leaving cleanly
Call `close()` on shutdown. The consumer leaves the group right away instead of waiting for the session timeout, so the rebalance happens sooner.

## Configs to know
| Setting | Default | What it does |
|---|---|---|
| `session.timeout.ms` | 45000 | Dead-process detection |
| `heartbeat.interval.ms` | 3000 | Heartbeat frequency (≤ ⅓ of the session timeout) |
| `max.poll.interval.ms` | 300000 | Max processing time between polls |
| `max.poll.records` | 500 | Batch size per poll |
| `client.rack` | none | Fetch from a replica in the same rack |

## Exam traps
- Slow processing trips **max.poll.interval.ms**, not the session timeout.
- Sharing one consumer between threads is wrong. `wakeup()` is the only exception.
- `close()` makes the rebalance happen sooner.

## Recap
- Heartbeats → session.timeout.ms; poll gaps → max.poll.interval.ms.
- Slow work: smaller max.poll.records or a longer interval.
- One consumer per thread; wakeup() to stop.
