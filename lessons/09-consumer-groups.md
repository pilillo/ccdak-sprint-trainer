# Consumer groups and rebalancing

**Why it matters:** many exam questions describe X consumers and Y partitions and ask who reads what, or what happens when someone joins or leaves.

<div class="dia"><svg viewBox="0 0 640 230" role="img" aria-label="A topic with 4 partitions. Group A has 3 consumers: one gets two partitions, the others one each. Group B has 1 consumer that reads all 4 partitions."><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="f"/></marker></defs><text x="250" y="24">topic: 4 partitions</text><rect class="b" x="200" y="36" width="56" height="40"/><text x="214" y="61">P0</text><rect class="b" x="262" y="36" width="56" height="40"/><text x="276" y="61">P1</text><rect class="b" x="324" y="36" width="56" height="40"/><text x="338" y="61">P2</text><rect class="b" x="386" y="36" width="56" height="40"/><text x="400" y="61">P3</text><text x="20" y="130">Group A</text><rect class="y" x="110" y="110" width="110" height="34"/><text class="ty" x="120" y="132">C1: P0, P1</text><rect class="y" x="230" y="110" width="90" height="34"/><text class="ty" x="240" y="132">C2: P2</text><rect class="y" x="330" y="110" width="90" height="34"/><text class="ty" x="340" y="132">C3: P3</text><text x="20" y="196">Group B</text><rect class="b" x="110" y="176" width="200" height="34"/><text x="120" y="198">C1: P0, P1, P2, P3</text><text x="330" y="198" class="m">each group reads everything</text></svg></div>

## The rules
- Consumers with the same `group.id` form a **group**.
- Each partition goes to **exactly one** consumer in the group. A consumer can own several partitions.
- More consumers than partitions? The extra consumers sit **idle**.
- Different groups are independent, and each one gets every record.

## Who decides?
One broker is the group's **coordinator**. It tracks members and stores the group's offsets. In the classic protocol, one consumer (the group leader) computes the assignment using `partition.assignment.strategy`. With the newer protocol (`group.protocol=consumer`, generally available in Kafka 4.0), the broker computes it and rebalances are incremental.

## Assignors
| Assignor | How it splits |
|---|---|
| Range | Topic by topic, in ranges. Can be uneven across topics |
| RoundRobin | All partitions dealt out one by one |
| Sticky | Balanced, and moves as few partitions as possible |
| CooperativeSticky | Sticky, with **incremental** (cooperative) rebalancing |

Example: 2 consumers, two topics with 3 partitions each. Range gives C1 4 partitions and C2 2, because each topic splits 2 + 1 and C1 gets the extra both times. RoundRobin gives 3 and 3.

## Rebalances
They're triggered by a consumer joining, leaving or failing, by a subscription change, or by new partitions on a subscribed topic. **Eager** rebalancing revokes every partition first, so everything stops. **Cooperative** rebalancing only moves the partitions that need to move.

**Static membership** (`group.instance.id`) lets a consumer restart quickly without triggering a rebalance, as long as it's back within `session.timeout.ms`.

Use a `ConsumerRebalanceListener` to commit offsets in `onPartitionsRevoked` before you lose a partition.

## subscribe() vs assign()
`subscribe(topics)` joins the group and gets partitions assigned automatically. `assign(partitions)` picks partitions by hand, with no group membership and no rebalancing.

## Configs to know
| Setting | Default | What it does |
|---|---|---|
| `group.id` | none | Group name (required for subscribe) |
| `partition.assignment.strategy` | Range, CooperativeSticky | Assignors to use |
| `group.instance.id` | none | Static membership |
| `session.timeout.ms` | 45000 | Time without heartbeats before the consumer is declared dead |
| `heartbeat.interval.ms` | 3000 | How often heartbeats are sent |

## Exam traps
- You can't get more parallelism than you have partitions in a group.
- Range can be uneven when a group reads several topics.
- `assign()` doesn't rebalance, even if you set a `group.id`.

## Recap
- One partition → one consumer per group; extras idle.
- Rebalance on join, leave, fail or new partitions; cooperative is gentler.
- Static membership avoids rebalances on quick restarts.
