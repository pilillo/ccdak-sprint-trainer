# Converters, SMTs and error handling

**Why it matters:** questions ask which piece turns data into bytes, which one changes a record, and how to keep one bad record from stopping a connector.

<div class="dia"><svg viewBox="0 0 640 200" role="img" aria-label="Source pipeline: the connector produces records, SMTs transform them, and the converter turns them into bytes for Kafka. A sink runs the same steps in reverse."><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="f"/></marker></defs><text x="20" y="30">Source</text><rect class="b" x="90" y="12" width="120" height="30"/><text x="100" y="33">connector</text><rect class="y" x="240" y="12" width="120" height="30"/><text class="ty" x="250" y="33">SMTs</text><rect class="b" x="390" y="12" width="120" height="30"/><text x="400" y="33">converter</text><rect class="b" x="540" y="12" width="80" height="30"/><text x="550" y="33">Kafka</text><path class="ln" d="M210 27H236" marker-end="url(#a)"/><path class="ln" d="M360 27H386" marker-end="url(#a)"/><path class="ln" d="M510 27H536" marker-end="url(#a)"/><text x="20" y="110">Sink</text><rect class="b" x="90" y="92" width="80" height="30"/><text x="100" y="113">Kafka</text><rect class="b" x="200" y="92" width="120" height="30"/><text x="210" y="113">converter</text><rect class="y" x="350" y="92" width="120" height="30"/><text class="ty" x="360" y="113">SMTs</text><rect class="b" x="500" y="92" width="120" height="30"/><text x="510" y="113">connector</text><path class="ln" d="M170 107H196" marker-end="url(#a)"/><path class="ln" d="M320 107H346" marker-end="url(#a)"/><path class="ln" d="M470 107H496" marker-end="url(#a)"/><text x="20" y="170" class="m">Converters only handle the format. SMTs change content, one record at a time.</text></svg></div>

## Converters
They translate between Connect's internal records (with schemas) and the bytes stored in Kafka. Set `key.converter` and `value.converter` on the worker, and override them per connector if needed.
- `StringConverter`, `ByteArrayConverter`
- `JsonConverter`: with `value.converter.schemas.enable=true`, each message carries a `schema` + `payload` envelope. Sinks that need types (JDBC, for example) need that, or a format backed by Schema Registry.
- `AvroConverter`, `ProtobufConverter`, `JsonSchemaConverter`: use Schema Registry (`value.converter.schema.registry.url`).

## Single Message Transforms (SMTs)
Light changes to **one record at a time**, while it's being copied:
```
transforms=addSource,route
transforms.addSource.type=org.apache.kafka.connect.transforms.InsertField$Value
transforms.addSource.static.field=source
transforms.addSource.static.value=crm
transforms.route.type=org.apache.kafka.connect.transforms.RegexRouter
transforms.route.regex=(.*)
transforms.route.replacement=crm_$1
```
SMTs run **in the listed order**. Common ones: InsertField, ReplaceField, MaskField, Cast, TimestampConverter, ValueToKey, ExtractField, RegexRouter, and Filter with predicates. No joins or aggregations: use Streams for those.

## Error handling
| Setting | Default | What it does |
|---|---|---|
| `errors.tolerance` | none | `none` = the task fails on a bad record; `all` = skip it |
| `errors.deadletterqueue.topic.name` | none | **Sink only**: send bad records to this topic |
| `errors.deadletterqueue.context.headers.enable` | false | Add error details as headers |
| `errors.log.enable` | false | Log failed records |
| `errors.retry.timeout` | 0 | How long to retry failed operations |

This covers problems in conversion and transforms (for example bad JSON). Errors from the external system itself are up to the connector.

## Exam traps
- The converter is about format; the SMT is about content.
- A dead letter queue is for **sink** connectors.
- `schemas.enable=true` makes each JSON message bigger, because the schema is embedded in every one.

## Recap
- Source: connector → SMTs → converter. Sink: converter → SMTs → connector.
- SMTs run in order, one record at a time.
- errors.tolerance=all + DLQ topic to skip poison records.
