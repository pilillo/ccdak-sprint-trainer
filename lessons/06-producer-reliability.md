# Producer reliability: acks, retries, idempotence

**Why it matters:** this is one of the most tested areas. What does each `acks` value guarantee, and how can retries cause duplicates or reordering?

<div class="dia"><svg viewBox="0 0 640 230" role="img" aria-label="A batch is written but its acknowledgement is lost, so the producer retries. Without idempotence the broker stores a duplicate; with idempotence it recognises the sequence number and drops the copy."><text x="20" y="26">The acknowledgement is lost, so the producer retries the same batch</text><rect class="b" x="20" y="50" width="120" height="40"/><text x="30" y="75">send seq 7</text><text x="150" y="75">→ written</text><text x="240" y="75" class="m">ack lost</text><rect class="b" x="330" y="50" width="120" height="40"/><text x="340" y="75">retry seq 7</text><text x="20" y="128">Without idempotence:</text><rect class="r" x="200" y="108" width="90" height="32"/><text class="ty" x="210" y="130">7</text><rect class="r" x="296" y="108" width="90" height="32"/><text class="ty" x="306" y="130">7 again</text><text x="400" y="130" class="m">duplicate</text><text x="20" y="188">With idempotence:</text><rect class="g" x="200" y="168" width="90" height="32"/><text class="ty" x="210" y="190">7</text><text x="300" y="190" class="m">broker sees seq 7 again → drops it</text></svg></div>

## acks
| acks | The leader acknowledges when... | Risk |
|---|---|---|
| `0` | it doesn't wait at all | Records can be lost silently |
| `1` | the leader has written it | Lost if the leader dies before followers copy it |
| `all` (`-1`) | every **in-sync** replica has it | Safe with `min.insync.replicas` ≥ 2 |

Since **Kafka 3.0 the default is `acks=all`**, with idempotence on.

## Retries and timeouts
Retriable errors (leader changes, `NotEnoughReplicas`, network errors) are retried automatically. `retries` is practically infinite by default. The real limit is **`delivery.timeout.ms`** (2 minutes): the total time to report success or failure, retries included. It must be at least `linger.ms + request.timeout.ms`. Non-retriable errors such as `RecordTooLargeException` or a `SerializationException` fail straight away.

## Ordering with retries
Up to `max.in.flight.requests.per.connection` (5) requests can be in flight at once. **Without idempotence**, if batch 1 fails and batch 2 succeeds, the retried batch 1 lands after batch 2, so the order changes.

## Idempotence
With `enable.idempotence=true` (the default since 3.0), each producer gets a **producer ID**, and every batch carries a **sequence number** per partition. The broker drops duplicates and rejects gaps. This fixes duplicates **and** reordering caused by retries, even with up to 5 in-flight requests. It requires `acks=all`, `retries > 0` and `max.in.flight.requests.per.connection ≤ 5`.

Limits: it only covers **retries inside one producer session**. It doesn't catch your app calling `send()` twice, or a restarted producer resending. For those, use transactions (`transactional.id`).

## Configs to know
| Setting | Default | What it does |
|---|---|---|
| `acks` | all | Durability level |
| `enable.idempotence` | true | Drop duplicates from retries |
| `retries` | 2147483647 | Retry count (limited by delivery.timeout.ms) |
| `delivery.timeout.ms` | 120000 | Total time limit for one send |
| `request.timeout.ms` | 30000 | Wait for one request's response |
| `retry.backoff.ms` | 100 | Pause between retries |
| `max.in.flight.requests.per.connection` | 5 | Parallel requests per broker |

## Exam traps
- `acks=all` with `min.insync.replicas=1` can still lose data.
- Idempotence ≠ exactly-once end to end. It covers producer retries only.
- `max.in.flight > 1` **without** idempotence can reorder records.
- Raising `retries` alone doesn't extend the time spent retrying. `delivery.timeout.ms` does.

## Recap
- acks=all + min.insync.replicas=2 = durable.
- Retries are bounded by delivery.timeout.ms.
- Idempotence (PID + sequence numbers) removes retry duplicates and keeps order.
