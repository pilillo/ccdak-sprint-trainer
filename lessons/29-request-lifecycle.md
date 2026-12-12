# Inside a request: resources and the request lifecycle

**Why it matters:** the exam asks how Kafka's resources nest inside each other, and what happens between `send()` and the acknowledgement. Knowing the path also explains the latency metrics.

<div class="dia"><svg viewBox="0 0 640 210" role="img" aria-label="A produce request inside a broker: a network thread reads it from the socket into the request queue; an I/O thread appends it to the log; with acks=all it waits in purgatory until followers have it; then it goes to the response queue and a network thread sends the reply."><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="f"/></marker></defs><rect class="b" x="10" y="70" width="90" height="50"/><text x="22" y="100">Producer</text><rect class="b" x="130" y="70" width="90" height="50"/><text x="140" y="92">network</text><text x="140" y="110">thread</text><rect class="o" x="250" y="70" width="90" height="50"/><text x="262" y="92">request</text><text x="262" y="110">queue</text><rect class="y" x="370" y="70" width="110" height="50"/><text class="ty" x="382" y="92">I/O thread</text><text class="ty" x="382" y="110">append log</text><rect class="b" x="510" y="70" width="120" height="50"/><text x="522" y="92">purgatory</text><text x="522" y="110" class="m">(acks=all)</text><path class="ln" d="M104 95H126" marker-end="url(#a)"/><path class="ln" d="M224 95H246" marker-end="url(#a)"/><path class="ln" d="M344 95H366" marker-end="url(#a)"/><path class="ln" d="M484 95H506" marker-end="url(#a)"/><path class="ln" d="M570 124V170H175V124" marker-end="url(#a)"/><text x="250" y="160" class="m">response queue → network thread → reply</text><text x="10" y="40" class="m">TotalTimeMs = RequestQueue + Local + Remote + ResponseQueue + ResponseSend</text></svg></div>

## The resource hierarchy
**Cluster** → **brokers** (plus the controllers, in KRaft) → **topics** → **partitions** → **replicas** (one leader, the rest followers) → **log segments** → **record batches** → **records**.

Alongside these, Kafka also tracks **consumer groups**, **transactional IDs** and **delegation tokens**.

**Configs** follow the same levels. A broker's settings act as defaults, and some can be changed per broker or for the whole cluster while it runs. A **topic override** beats the broker default for that topic. Clients have their own configs.

**ACLs** are granted on resource types: **Cluster**, **Topic**, **Group**, **TransactionalId** and **DelegationToken**.

## Step 1: bootstrap and metadata
A client connects to any broker in `bootstrap.servers` and sends a **Metadata** request. The reply lists every broker and the leader of every partition, so the bootstrap list doesn't need to name every broker. Clients refresh metadata on errors and every `metadata.max.age.ms` (5 minutes).

## Step 2: the produce path
1. The producer serializes the record, picks a partition, and adds the record to a **batch** for that partition.
2. The **sender thread** sends one **ProduceRequest** per broker. It holds the batches for every partition that broker leads.
3. On the broker:
   - a **network thread** reads the request into the **request queue**
   - an **I/O (request handler) thread** validates it and appends it to the leader's log, which writes to the page cache
4. With `acks=all`, the request waits in **purgatory** until every in-sync replica has fetched the records.
5. The response goes into the **response queue**, and a network thread sends it back.

If leadership has moved, the broker answers **`NOT_LEADER_OR_FOLLOWER`**. The client refreshes its metadata and retries.

## Step 3: the fetch path
Consumers and followers both send **Fetch** requests to the leader. A consumer can also fetch from a follower in its rack, with `client.rack`. If there isn't enough data yet, the broker holds the fetch in purgatory until **`fetch.min.bytes`** is available or **`fetch.max.wait.ms`** passes. Data is sent with zero-copy when TLS is off.

## Reading the latency breakdown
| Part of TotalTimeMs | Grows when |
|---|---|
| `RequestQueueTimeMs` | I/O threads are all busy |
| `LocalTimeMs` | Disk or log append is slow |
| `RemoteTimeMs` | Waiting for followers (acks=all) or for fetch data |
| `ResponseQueueTimeMs` / `ResponseSendTimeMs` | Network threads are busy, or the network is slow |

## Configs to know
| Setting | Default | What it does |
|---|---|---|
| `num.network.threads` | 3 | Broker threads that read and write sockets |
| `num.io.threads` | 8 | Broker threads that process requests |
| `queued.max.requests` | 500 | Request queue size before network threads stop reading |
| `fetch.min.bytes` / `fetch.max.wait.ms` | 1 / 500 | How long a fetch can wait for data |
| `metadata.max.age.ms` | 300000 | Forced metadata refresh interval |

## Exam traps
- `bootstrap.servers` only needs to list enough brokers to reach one that is up.
- Produce and fetch requests always go to the partition **leader**. The only exception is a consumer fetching from a follower with `client.rack`.
- A topic override wins over the broker default.
- High `RemoteTimeMs` on produce requests points to slow followers, not a slow leader disk.

## Recap
- Cluster → broker → topic → partition → replica → segment → batch → record.
- Metadata first, then requests go to leaders. Network thread → queue → I/O thread → purgatory → response.
- The parts of TotalTimeMs show where time is spent.
