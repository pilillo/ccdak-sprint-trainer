# ksqlDB in one lesson

**Why it matters:** ksqlDB is SQL on top of Kafka Streams. Expect questions on STREAM vs TABLE, push vs pull queries, and which statements write to Kafka.

<div class="dia"><svg viewBox="0 0 640 170" role="img" aria-label="A SQL statement goes to the ksqlDB server, which runs it as a Kafka Streams application that reads and writes Kafka topics."><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="f"/></marker></defs><rect class="b" x="20" y="56" width="170" height="56"/><text x="32" y="82">CREATE STREAM …</text><text x="32" y="102" class="m">AS SELECT …</text><rect class="y" x="235" y="46" width="170" height="76"/><text class="ty" x="247" y="76">ksqlDB server</text><text class="ty" x="247" y="98">runs Kafka Streams</text><rect class="b" x="450" y="56" width="170" height="56"/><text x="462" y="88">Kafka topics</text><path class="ln" d="M190 84H231" marker-end="url(#a)"/><path class="ln" d="M405 84H446" marker-end="url(#a)"/></svg></div>

## STREAM vs TABLE
- **STREAM**: immutable events (like a KStream).
- **TABLE**: the latest value per **PRIMARY KEY** (like a KTable).

## Declaring over an existing topic
```
CREATE STREAM orders (id VARCHAR KEY, amount DOUBLE, customer VARCHAR)
  WITH (KAFKA_TOPIC='orders', VALUE_FORMAT='JSON');
```
This only adds metadata, and no query runs. Add `PARTITIONS=n` to create the topic if it doesn't exist. Formats include JSON, AVRO, PROTOBUF, JSON_SR, DELIMITED and KAFKA.

## Persistent queries (they write to Kafka)
```
CREATE STREAM big_orders AS SELECT * FROM orders WHERE amount > 100 EMIT CHANGES;
CREATE TABLE spend AS SELECT customer, SUM(amount) AS total FROM orders GROUP BY customer EMIT CHANGES;
INSERT INTO big_orders SELECT * FROM other_orders EMIT CHANGES;
```
`CREATE STREAM/TABLE … AS SELECT` (CSAS/CTAS) creates a **new topic** and a query that keeps running. `INSERT INTO` writes to an existing stream. A `GROUP BY` aggregate turns a stream into a table. `PARTITION BY` changes the key, repartitioning the output.

## Push vs pull queries
- **Push**: `SELECT … EMIT CHANGES;` streams results to the client until you stop it. Nothing is written to Kafka.
- **Pull**: `SELECT … FROM spend WHERE customer='c1';` returns the current value and ends, like a database lookup.

## Windows and joins
```
SELECT customer, COUNT(*) FROM orders
  WINDOW TUMBLING (SIZE 1 HOUR) GROUP BY customer EMIT CHANGES;
```
`WINDOW HOPPING (SIZE 1 HOUR, ADVANCE BY 10 MINUTES)`, `WINDOW SESSION (30 MINUTES)`. Stream–stream joins need `WITHIN 10 MINUTES`.

## Managing queries
`SHOW STREAMS`, `SHOW TABLES`, `SHOW QUERIES`, `DESCRIBE`, `EXPLAIN`, `TERMINATE <query_id>`. You can't `DROP` a stream while a query still writes to it.

## Exam traps
- Only CSAS/CTAS and INSERT INTO write to topics. Push queries don't.
- Stop a persistent query with **TERMINATE**, not DROP QUERY.
- ksqlDB runs Kafka Streams underneath, so the same co-partitioning rules apply to joins.

## Recap
- STREAM = events; TABLE = latest per key.
- CSAS/CTAS = persistent query + new topic.
- EMIT CHANGES = push; WHERE key = pull.
