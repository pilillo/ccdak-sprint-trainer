# Replication, ISR and durability

**Why it matters:** questions about `acks`, `min.insync.replicas` and lost messages all come down to how replication works.

<div class="dia"><svg viewBox="0 0 640 220" role="img" aria-label="Partition 0 has a leader on broker 1 and followers on brokers 2 and 3. The producer writes to the leader and the followers fetch from it. All three are in the ISR."><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="f"/></marker></defs><rect class="o" x="150" y="20" width="470" height="120" rx="6"/><text x="160" y="40" class="m">ISR = {1, 2, 3}</text><rect class="y" x="170" y="60" width="130" height="60"/><text class="ty" x="182" y="88">Broker 1</text><text class="ty" x="182" y="108">P0 leader</text><rect class="b" x="330" y="60" width="130" height="60"/><text x="342" y="88">Broker 2</text><text x="342" y="108">P0 follower</text><rect class="b" x="480" y="60" width="130" height="60"/><text x="492" y="88">Broker 3</text><text x="492" y="108">P0 follower</text><rect class="b" x="20" y="60" width="100" height="60"/><text x="32" y="95">Producer</text><path class="ln" d="M120 90H166" marker-end="url(#a)"/><path class="ln" d="M330 100H304" marker-end="url(#a)"/><path class="ln" d="M545 124V160H235V126" marker-end="url(#a)"/><text x="300" y="185" class="m">followers fetch from the leader</text></svg></div>

## Leaders and followers
Each partition has a **replication factor** (RF): the number of copies on different brokers. RF can't be bigger than the number of brokers. One copy is the **leader**, which serves all writes and, by default, all reads. The others are **followers**, which fetch from the leader. Reading from a nearby follower is opt-in (`client.rack` on the consumer, plus a replica selector on the brokers).

## The ISR
The **in-sync replicas** (ISR) are the replicas that have caught up with the leader recently. A follower that lags longer than `replica.lag.time.max.ms` drops out of the ISR. It rejoins when it catches up.

The **high watermark** is the last offset that every ISR member has. Consumers can only read up to the high watermark, so they never see a record that could still be lost.

## Durability: acks + min.insync.replicas
With `acks=all`, the leader acknowledges a write only when **every current ISR member** has it. `min.insync.replicas` sets the smallest ISR allowed. If the ISR is smaller, `acks=all` writes fail with `NotEnoughReplicasException`.

The **default** is `min.insync.replicas=1`, which doesn't protect you: an acknowledged write may exist on the leader alone. The **recommended** production setup, which you configure yourself, is **RF=3, min.insync.replicas=2, acks=all**. One broker can be down and writes still succeed, and every acknowledged write exists on at least 2 brokers.

## Leader election
When a leader fails, a new leader is chosen **from the ISR**. If no ISR member is alive, the partition goes offline, unless `unclean.leader.election.enable=true`. That lets an out-of-sync replica become leader: the partition comes back, but you lose data.

## Configs to know
| Setting | Default | What it does |
|---|---|---|
| `default.replication.factor` | 1 | RF when none is given (production: set 3) |
| `min.insync.replicas` | 1 | Smallest ISR for `acks=all` writes (production: set 2) |
| `replica.lag.time.max.ms` | 30000 | Lag before a follower leaves the ISR |
| `unclean.leader.election.enable` | false | Allow out-of-sync leaders (risk of data loss) |
| `auto.leader.rebalance.enable` | true | Move leadership back to the preferred replica |

## Exam traps
- `min.insync.replicas` only affects producers with **`acks=all`**. With `acks=1` it does nothing.
- `acks=all` means all **in-sync** replicas, not all replicas.
- `min.insync.replicas` doesn't stop consumers: reads keep working while the leader is up.
- With `min.insync.replicas=1`, `acks=all` can still lose data if the ISR shrinks to just the leader.

## Recap
- Leader serves the traffic; followers copy it; the ISR is who is caught up.
- Recommended, not default: `acks=all` + `min.insync.replicas=2` + RF 3 = durable writes that survive one broker failure. The defaults for `min.insync.replicas` and RF are both 1.
- Unclean election means availability over durability.
