# Testing Kafka applications

**Why it matters:** application testing is about 8% of the exam. Know which tool tests what, and what each one can't catch.

<div class="dia"><svg viewBox="0 0 640 220" role="img" aria-label="A testing pyramid: many fast unit tests with MockProducer, MockConsumer and TopologyTestDriver at the bottom; fewer integration tests with Testcontainers in the middle; a few performance tests at the top."><polygon class="b" points="320,20 420,90 220,90"/><text x="262" y="74">perf tests</text><polygon class="b" points="220,96 420,96 500,150 140,150"/><text x="212" y="130">integration: Testcontainers</text><polygon class="y" points="140,156 500,156 580,210 60,210"/><text class="ty" x="110" y="190">unit: MockProducer · MockConsumer · TopologyTestDriver</text></svg></div>

## Unit tests for clients
Write your code against the `Producer` and `Consumer` **interfaces**, so tests can pass in mocks.

**MockProducer**
- `new MockProducer<>(true, keySer, valueSer)`: with autoComplete=true, every send succeeds straight away.
- Check what was sent with `history()`.
- With autoComplete=false, sends stay pending. `completeNext()` makes the oldest succeed, and `errorNext(e)` makes it fail, so you can test callbacks and retries.

**MockConsumer**
- `assign(partitions)`, then `updateBeginningOffsets(map)`, then `addRecord(record)`. Now `poll()` returns it.
- With `subscribe()`, trigger an assignment with `rebalance(partitions)`.
- `setPollException(e)` tests error handling, and `committed(...)` shows what your code committed.

## Unit tests for Streams: TopologyTestDriver
```java
try (TopologyTestDriver driver = new TopologyTestDriver(topology, props)) {
  TestInputTopic<String, Long> in = driver.createInputTopic("in", new StringSerializer(), new LongSerializer());
  TestOutputTopic<String, Long> out = driver.createOutputTopic("out", new StringDeserializer(), new LongDeserializer());
  in.pipeInput("a", 1L);
  assertEquals(Map.of("a", 1L), out.readKeyValuesToMap());
  KeyValueStore<String, Long> store = driver.getKeyValueStore("counts");
}
```
- It runs in one thread with no broker, so it's fast and deterministic.
- Record timestamps drive stream time and windows. `advanceWallClockTime()` fires wall-clock punctuations.
- **Always close it** (try-with-resources), or leftover state breaks later tests.

## Schema Registry in tests
`schema.registry.url=mock://my-scope` gives an in-memory registry. Tests that use the same scope share it.

## Integration tests
**Testcontainers** starts a real Kafka broker in Docker. That tests what unit tests can't: networking, serializer setup, real rebalances, transactions and retries.

## Testing Connect pieces
Test a custom SMT by calling `configure()`, then `apply()` on a hand-built `SourceRecord` or `SinkRecord`. Test a custom serde with a round trip (serialize → deserialize → compare), including `null`.

## Performance tests
```
kafka-producer-perf-test --topic t --num-records 1000000 --record-size 1000 --throughput -1 \
  --producer-props bootstrap.servers=b:9092 acks=all linger.ms=10
kafka-consumer-perf-test --bootstrap-server b:9092 --topic t --messages 1000000
```

## Exam traps
- TopologyTestDriver can't show broker failures or rebalances.
- Forgetting `driver.close()` causes flaky tests.
- Integration tests are slower. Keep most tests at the unit level, with a few integration tests for the risky paths.

## Recap
- Mocks for clients, TopologyTestDriver for Streams, mock:// for Schema Registry.
- Testcontainers for real-broker behaviour.
- perf-test tools for load.
