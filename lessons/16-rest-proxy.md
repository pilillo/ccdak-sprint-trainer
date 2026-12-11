# REST Proxy

**Why it matters:** this is a small topic, but questions about it come up. Learn what it's for and the basic calls.

<div class="dia"><svg viewBox="0 0 640 170" role="img" aria-label="An HTTP client talks to REST Proxy, which talks to Kafka and, for Avro, to Schema Registry."><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="f"/></marker></defs><rect class="b" x="20" y="50" width="150" height="56"/><text x="32" y="76">HTTP client</text><text x="32" y="96" class="m">no Kafka library</text><rect class="y" x="245" y="50" width="150" height="56"/><text class="ty" x="257" y="76">REST Proxy</text><text class="ty" x="257" y="96">port 8082</text><rect class="b" x="470" y="20" width="150" height="50"/><text x="482" y="50">Kafka</text><rect class="b" x="470" y="90" width="150" height="50"/><text x="482" y="120">Schema Registry</text><path class="ln" d="M170 78H241" marker-end="url(#a)"/><path class="ln" d="M395 70L466 48" marker-end="url(#a)"/><path class="ln" d="M395 88L466 112" marker-end="url(#a)"/></svg></div>

## What it's for
Confluent REST Proxy lets apps **produce and consume over HTTP**. It's for apps that can't use a native Kafka client: scripts, old systems, some serverless functions. It also has admin calls, such as listing topics. The default port is 8082.

## Producing
- v2 API: `POST /topics/{topic}` with a body of records.
- v3 API: `POST /v3/clusters/{cluster_id}/topics/{topic}/records`.

The **Content-Type** sets the format, for example `application/vnd.kafka.json.v2+json`, `...avro.v2+json` or `...binary.v2+json` (base64). For Avro, include the schema or a `value_schema_id`. After the first call you can send just the ID. The proxy registers and looks up schemas in Schema Registry.

## Consuming (stateful)
1. `POST /consumers/{group}`: create a consumer **instance**. The proxy keeps a real consumer for you.
2. `POST /consumers/{group}/instances/{name}/subscription`: subscribe to topics.
3. `GET .../records`: fetch records.
4. `POST .../offsets`: commit offsets, unless auto commit is on.
5. `DELETE .../instances/{name}`: clean up. Idle instances time out.

An instance lives on **one** proxy node, so later calls must reach that same node.

## Security
TLS on the HTTP side, plus authentication (for example HTTP basic auth). The proxy then talks to Kafka with its own credentials, or with the caller's identity where principal propagation is set up.

## Exam traps
- Consuming isn't stateless: you create an instance first.
- REST Proxy isn't part of the broker. It's a separate service, and a client of Kafka.
- Avro needs a schema or schema ID in the request.

## Recap
- HTTP in and out of Kafka for apps without a client.
- POST /topics/{topic} to produce; instances to consume.
- Works with Schema Registry for Avro, Protobuf and JSON Schema.
