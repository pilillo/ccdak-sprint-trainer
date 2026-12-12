# Streams: error handling and the Processor API

**Why it matters:** a single bad record can stop a Streams app. The exam asks which handler catches which failure, what happens when a thread dies, and how the low-level Processor API and punctuators work.

<div class="dia"><svg viewBox="0 0 640 200" role="img" aria-label="Where errors are caught in a Kafka Streams app: on read, the deserialization handler; inside your code, the processing handler; on write, the production handler; and if a stream thread dies anyway, the uncaught exception handler."><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="f"/></marker></defs><rect class="b" x="20" y="40" width="130" height="50"/><text x="44" y="70">read</text><rect class="b" x="255" y="40" width="130" height="50"/><text x="276" y="70">process</text><rect class="b" x="490" y="40" width="130" height="50"/><text x="516" y="70">write</text><path class="ln" d="M154 65H251" marker-end="url(#a)"/><path class="ln" d="M389 65H486" marker-end="url(#a)"/><text x="20" y="116" class="m">deserialization</text><text x="20" y="134" class="m">handler</text><text x="255" y="116" class="m">processing</text><text x="255" y="134" class="m">handler</text><text x="490" y="116" class="m">production</text><text x="490" y="134" class="m">handler</text><rect class="y" x="20" y="152" width="600" height="36"/><text class="ty" x="36" y="176">thread dies anyway → uncaught exception handler</text></svg></div>

## Bad input: the deserialization handler
A record that can't be deserialized (a "poison pill") goes to the deserialization exception handler.
- **`LogAndFailExceptionHandler`** (the default) stops the app.
- **`LogAndContinueExceptionHandler`** logs the record, skips it and moves on.
- You can write your own, for example to send the raw bytes to a dead letter topic.

Set it with `default.deserialization.exception.handler`. Newer versions drop the `default.` prefix.

## Failed writes: the production handler
A record the producer can't send (for example `RecordTooLargeException`) goes to the production exception handler. The default **fails**. A custom handler can return **CONTINUE** to skip the record. Set it with `default.production.exception.handler`.

## Exceptions in your own code
Since Kafka 3.9, a **processing exception handler** (`processing.exception.handler`) can catch exceptions thrown inside your `map`, `filter` or processors. The default logs and fails. Before 3.9, you had to catch errors yourself, inside the lambda.

## When a thread dies: the uncaught exception handler
`kafkaStreams.setUncaughtExceptionHandler(...)` decides what happens when a stream thread dies. It returns one of:
| Response | Effect |
|---|---|
| `REPLACE_THREAD` | Start a new thread in place of the dead one |
| `SHUTDOWN_CLIENT` | Stop this instance (the default) |
| `SHUTDOWN_APPLICATION` | Stop every instance of the app |

Use `setStateListener` to watch the state change: `RUNNING`, `REBALANCING`, `PENDING_ERROR`, `ERROR`, `NOT_RUNNING`.

## The Processor API
The DSL is built on the low-level Processor API. Use it for custom logic per record, direct access to state stores, or scheduled work.

```java
class Dedup implements Processor<String, Order, String, Order> {
  private ProcessorContext<String, Order> ctx;
  private KeyValueStore<String, Long> seen;
  public void init(ProcessorContext<String, Order> ctx) {
    this.ctx = ctx;
    seen = ctx.getStateStore("seen");
    ctx.schedule(Duration.ofMinutes(1), PunctuationType.WALL_CLOCK_TIME, ts -> cleanup(ts));
  }
  public void process(Record<String, Order> r) {
    if (seen.get(r.key()) == null) { seen.put(r.key(), r.timestamp()); ctx.forward(r); }
  }
}
```

- You build a topology by hand with `addSource` → `addProcessor` → `addSink`, plus `addStateStore`. Or you mix the two styles with `process()` / `processValues()` inside the DSL.
- A processor only sees a store if it is **connected** to it, either named in `addStateStore` / `process()` or added with `connectProcessorAndStateStores`.
- **`ctx.forward(record)`** sends a record downstream. A processor can forward zero, one or many records.

## Punctuators
`ctx.schedule(interval, type, callback)` runs a callback on a schedule.
- **`STREAM_TIME`** advances only when records arrive. With no new data, it never fires.
- **`WALL_CLOCK_TIME`** follows the system clock, so it fires even when the input is idle.

## Configs to know
| Setting | Default | What it does |
|---|---|---|
| `default.deserialization.exception.handler` | LogAndFail | Bad input records |
| `default.production.exception.handler` | fail | Records that can't be written |
| `processing.exception.handler` | LogAndFail (3.9+) | Exceptions in your processors |

## Exam traps
- By default, one bad record **stops** the app. LogAndContinue skips it instead.
- The uncaught exception handler's default is to stop only **this instance**.
- STREAM_TIME punctuators don't fire while no records arrive. Use WALL_CLOCK_TIME for timeouts.
- A processor can't read a state store it isn't connected to.

## Recap
- Four handlers: deserialization (read), processing (your code), production (write), uncaught (thread death).
- The Processor API gives you records, stores and `forward()`.
- Punctuate on stream time or wall-clock time.
