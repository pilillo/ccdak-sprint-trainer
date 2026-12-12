# The Admin API: managing Kafka from code

**Why it matters:** apps often create their own topics, check consumer lag or reset offsets from code. The exam expects you to know the `Admin` client and how its results work.

<div class="dia"><svg viewBox="0 0 640 190" role="img" aria-label="Your app calls Admin.createTopics. The call returns at once with a result holding futures. Calling all().get() waits for the controller to finish, or throws an ExecutionException wrapping the real error."><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="f"/></marker></defs><rect class="b" x="20" y="60" width="140" height="56"/><text x="40" y="93">Your app</text><rect class="y" x="230" y="60" width="170" height="56"/><text class="ty" x="246" y="84">Admin client</text><text class="ty" x="246" y="104">createTopics(...)</text><rect class="b" x="470" y="60" width="150" height="56"/><text x="490" y="93">Controller</text><path class="ln" d="M164 88H226" marker-end="url(#a)"/><path class="ln" d="M404 88H466" marker-end="url(#a)"/><text x="230" y="40" class="m">returns at once: CreateTopicsResult</text><text x="230" y="146" class="m">.all().get() waits, or throws</text><text x="230" y="168" class="m">ExecutionException(cause = TopicExistsException …)</text></svg></div>

## Creating the client
`Admin.create(props)` (the older name is `AdminClient`) needs only `bootstrap.servers`. Security settings are the same as for producers and consumers. One `Admin` instance is **thread-safe**, so share it, and `close()` it when you're done.

## Every call is asynchronous
Each method returns a `...Result` object holding **`KafkaFuture`s**. Nothing has finished when the call returns.
- `result.all().get()` waits for every item, and throws if any item failed.
- `result.values().get("orders").get()` waits for one item.
- Failures arrive wrapped in an **`ExecutionException`**. Check `e.getCause()` for the real error, for example `TopicExistsException`.

```java
try (Admin admin = Admin.create(props)) {
  admin.createTopics(List.of(new NewTopic("orders", 6, (short) 3))).all().get();
} catch (ExecutionException e) {
  if (!(e.getCause() instanceof TopicExistsException)) throw e;
}
```

## What you can do
| Area | Methods |
|---|---|
| Topics | `createTopics`, `listTopics`, `describeTopics`, `deleteTopics`, `createPartitions` |
| Configs | `describeConfigs`, `incrementalAlterConfigs` |
| Consumer groups | `listConsumerGroups`, `describeConsumerGroups`, `listConsumerGroupOffsets`, `alterConsumerGroupOffsets`, `deleteConsumerGroups` |
| Records and offsets | `listOffsets` (earliest, latest, by time), `deleteRecords` |
| Security and cluster | `createAcls`, `describeAcls`, `describeCluster` |

## Details that matter
- **`NewTopic(name, partitions, replicationFactor)`.** Pass `Optional.empty()` for either one to use the broker defaults. Topic configs can be added with `.configs(Map)`.
- **`incrementalAlterConfigs`** changes only the keys you name, using `AlterConfigOp` (`SET`, `DELETE`, `APPEND`, `SUBTRACT`). The older `alterConfigs` replaced the whole config and is deprecated.
- **Consumer lag from code:** compare `listConsumerGroupOffsets` (committed) with `listOffsets(OffsetSpec.latest())` (log end).
- **`alterConsumerGroupOffsets`** only works when the group has **no active members**, just like the CLI reset.
- **`createPartitions`** can only increase the count.
- Creating a topic needs the **Create** ACL on the cluster or on the topic.

## Configs to know
| Setting | Default | What it does |
|---|---|---|
| `bootstrap.servers` | none | Required |
| `request.timeout.ms` | 30000 | Timeout for one request |
| `default.api.timeout.ms` | 60000 | Overall timeout for an Admin call |

## Exam traps
- A call returning is not the same as the operation finishing. Call `get()` on the future.
- The real error is the **cause** of the `ExecutionException`.
- Use `incrementalAlterConfigs`, not `alterConfigs`, to change a single topic setting.
- Offsets can only be changed for an **inactive** group.

## Recap
- `Admin.create(props)`, thread-safe, close it when done.
- Results are futures. Use `all().get()` and unwrap `ExecutionException`.
- Topics, configs, groups, offsets and ACLs can all be managed from code.
