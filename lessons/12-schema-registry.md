# Schema Registry and the wire format

**Why it matters:** you need to know where schemas live, what actually travels inside a message, and how producers and consumers agree on the format.

<div class="dia"><svg viewBox="0 0 640 220" role="img" aria-label="The producer registers its schema with Schema Registry and gets ID 42. The message holds a magic byte, the 4-byte ID and the payload. The consumer looks up ID 42 to read it."><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="f"/></marker></defs><rect class="b" x="240" y="14" width="160" height="50"/><text x="252" y="36">Schema Registry</text><text x="252" y="54" class="m">_schemas topic</text><rect class="b" x="20" y="130" width="110" height="50"/><text x="32" y="160">Producer</text><rect class="b" x="510" y="130" width="110" height="50"/><text x="522" y="160">Consumer</text><path class="ln" d="M90 126L250 66" marker-end="url(#a)"/><text x="70" y="96" class="m">register → ID 42</text><path class="ln" d="M390 66L550 126" marker-end="url(#a)"/><text x="470" y="96" class="m">get schema 42</text><rect class="y" x="160" y="140" width="40" height="32"/><text class="ty" x="174" y="162">0</text><rect class="y" x="200" y="140" width="80" height="32"/><text class="ty" x="210" y="162">ID 42</text><rect class="b" x="280" y="140" width="200" height="32"/><text x="290" y="162">Avro payload</text><text x="160" y="200" class="m">magic byte · 4-byte schema ID · data (no schema inside)</text></svg></div>

## What it is
Schema Registry is a **separate service** (default port 8081), not part of the broker. It stores schemas and checks that new versions follow the compatibility rules. It supports **Avro**, **Protobuf** and **JSON Schema**.

## The wire format
Confluent serializers write: **magic byte `0`** + **4-byte schema ID** + payload. The schema itself never travels with the message. On first use, the serializer registers or looks up the schema and **caches the ID**, so the registry isn't called on every send. Deserializers fetch a schema by ID once and cache it too.

## Subjects
A **subject** is the name a list of schema versions is kept under. The naming strategy decides it:
- `TopicNameStrategy` (default): `<topic>-key` and `<topic>-value`
- `RecordNameStrategy`: the record's full name (lets one topic hold several event types)
- `TopicRecordNameStrategy`: `<topic>-<record name>`

Schema IDs are unique across the whole registry. The same schema registered under two subjects gets the same ID.

## Storage and availability
Schemas are stored in a compacted Kafka topic, **`_schemas`** (the `kafkastore.topic` setting). You can run several instances: one is the **primary** and handles writes, and the others forward writes to it. Any instance can serve reads.

## The REST API
- `POST /subjects/{subject}/versions`: register a schema
- `GET /subjects/{subject}/versions/latest`: get the latest version
- `GET /schemas/ids/{id}`: get a schema by ID
- `POST /compatibility/subjects/{subject}/versions/latest`: test a schema before registering it
- `GET` or `PUT /config/{subject}`: read or change compatibility (`/config` alone is the global setting)

## Client configs to know
| Setting | Default | What it does |
|---|---|---|
| `schema.registry.url` | none | Where the registry is (`mock://…` in tests) |
| `auto.register.schemas` | true | Serializer registers new schemas itself |
| `use.latest.version` | false | Use the latest registered schema instead |
| `specific.avro.reader` | false | Deserialize into generated classes |
| `value.subject.name.strategy` | TopicNameStrategy | How the subject name is chosen |

## Exam traps
- The schema is **not** inside each message, only its ID.
- An incompatible schema is rejected with **HTTP 409**, so the producer fails to serialize.
- Schema Registry is stateless apart from `_schemas`.

## Recap
- Message = magic byte + schema ID + data.
- Subjects default to topic-key / topic-value.
- Stored in _schemas; one primary writes; IDs cached by clients.
