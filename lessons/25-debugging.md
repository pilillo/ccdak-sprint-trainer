# Debugging and tracing

**Why it matters:** when something breaks, you need to follow one event through the system and read the error correctly.

<div class="dia"><svg viewBox="0 0 640 170" role="img" aria-label="A correlation ID in a record header travels from the producer through the topic to the consumer and into the downstream service's logs."><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="f"/></marker></defs><rect class="b" x="20" y="56" width="120" height="50"/><text x="32" y="86">producer</text><rect class="b" x="180" y="56" width="120" height="50"/><text x="192" y="86">topic</text><rect class="b" x="340" y="56" width="120" height="50"/><text x="352" y="86">consumer</text><rect class="b" x="500" y="56" width="120" height="50"/><text x="512" y="86">service log</text><path class="ln" d="M140 81H176" marker-end="url(#a)"/><path class="ln" d="M300 81H336" marker-end="url(#a)"/><path class="ln" d="M460 81H496" marker-end="url(#a)"/><rect class="y" x="150" y="120" width="340" height="30"/><text class="ty" x="162" y="141">header: correlation-id = 7f3a… (same everywhere)</text></svg></div>

## Follow one event
- Put a **correlation ID** in a record **header**, and log it at every step. Headers travel with the record without changing the key or value.
- Tracing tools (for example OpenTelemetry instrumentation) pass the trace context through headers the same way.
- Set a meaningful **`client.id`** on every client, so broker logs, metrics and quotas show which app is which.
- **Interceptors** (`interceptor.classes`) see every record sent and consumed, which is a way to add monitoring without touching business code.

## Read the error
| Error | Usually means |
|---|---|
| `NotEnoughReplicasException` | ISR is smaller than `min.insync.replicas` (with `acks=all`) |
| `TimeoutException` on send | Topic missing or brokers unreachable (metadata), or buffer full |
| `RecordTooLargeException` | Record over `max.request.size` / `max.message.bytes` |
| `CommitFailedException` | The consumer left the group (it went over `max.poll.interval.ms`) before committing |
| `SerializationException` | A "poison pill" record the deserializer can't read |
| `TopicAuthorizationException` | Missing ACL |
| `ProducerFencedException` | Another producer with the same `transactional.id` took over |
| `OffsetOutOfRange` | Committed offset was removed by retention; `auto.offset.reset` decides what happens next |

## Poison pills
A record that can't be deserialized fails on every poll. Options:
- in a plain consumer, catch the error and `seek()` past that offset, perhaps logging it or sending it to a dead letter topic
- in Streams, set `default.deserialization.exception.handler` to `LogAndContinueExceptionHandler`
- in Connect, use `errors.tolerance=all` with a dead letter queue

## Readiness checks
- Streams: `KafkaStreams.state()` is `RUNNING` (or register a state listener).
- Consumer groups: `kafka-consumer-groups --describe`. A `-` in CURRENT-OFFSET means there's no commit yet.

## Exam traps
- `CommitFailedException` is about **slow processing and rebalances**, not the network.
- Use headers for tracing, not the key (changing the key changes the partition).

## Recap
- Correlation IDs in headers; client.id everywhere.
- Learn the common exceptions and what each one means.
- Handle poison pills explicitly.
