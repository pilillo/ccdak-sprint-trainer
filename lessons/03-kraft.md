# KRaft and cluster metadata

**Why it matters:** since Kafka 4.0, KRaft is the only way to run Kafka. ZooKeeper is gone. You need to know who stores metadata and what happens when controllers fail.

<div class="dia"><svg viewBox="0 0 640 230" role="img" aria-label="Three controllers form a Raft quorum; controller 1 is active. Brokers below fetch the metadata log from the active controller."><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="f"/></marker></defs><rect class="o" x="80" y="16" width="480" height="96" rx="6"/><text x="92" y="36" class="m">Controller quorum (Raft): metadata log __cluster_metadata</text><rect class="y" x="110" y="48" width="120" height="48"/><text class="ty" x="122" y="77">Controller 1 ★</text><rect class="b" x="260" y="48" width="120" height="48"/><text x="272" y="77">Controller 2</text><rect class="b" x="410" y="48" width="120" height="48"/><text x="422" y="77">Controller 3</text><rect class="b" x="60" y="160" width="140" height="48"/><text x="72" y="189">Broker 4</text><rect class="b" x="250" y="160" width="140" height="48"/><text x="262" y="189">Broker 5</text><rect class="b" x="440" y="160" width="140" height="48"/><text x="452" y="189">Broker 6</text><path class="ln" d="M130 156L160 100" marker-end="url(#a)"/><path class="ln" d="M320 156L190 100" marker-end="url(#a)"/><path class="ln" d="M510 156L215 100" marker-end="url(#a)"/><text x="400" y="140" class="m">brokers fetch metadata</text></svg></div>

## Controllers and brokers
`process.roles` tells a node what it is: `controller`, `broker`, or both (**combined mode**, fine for development but not recommended in production). Controllers form a **quorum** using the Raft protocol. One of them is the **active controller** (the Raft leader). It writes every metadata change to the **metadata log** (`__cluster_metadata`): topics, partitions, leaders, ISR, configs, ACLs and broker registrations. Brokers fetch that log and keep a local copy.

## Majority rules
Raft needs a **majority** of controllers alive to commit anything. 3 controllers survive 1 failure, and 5 survive 2. A quorum of 4 still survives only 1, so use odd numbers. Without a majority, **no metadata change can happen**: no leader elections, and no topic or config changes.

## What the controller does
- Elects partition leaders and tracks the ISR
- Registers brokers and fences dead ones (brokers send it heartbeats)
- Stores topic configs, quotas, SCRAM credentials and ACLs (the `StandardAuthorizer` reads ACLs from the metadata log)

Consumer partition assignment is **not** a controller job. That belongs to the group coordinator.

## Setting up a node
1. Generate a cluster ID: `kafka-storage random-uuid`.
2. Format every node's storage with it: `kafka-storage format -t <id> -c server.properties`.
3. Start the node. Check the quorum with `kafka-metadata-quorum describe --status` (add `--replication` to see each voter's lag).

## Configs to know
| Setting | Default | What it does |
|---|---|---|
| `process.roles` | none | `broker`, `controller` or both |
| `node.id` | none | Unique ID of this node |
| `controller.quorum.voters` / `controller.quorum.bootstrap.servers` | none | How to find the controllers (static or dynamic quorum) |
| `controller.listener.names` | none | Listener the controllers use |
| `metadata.log.dir` | first of `log.dirs` | Where the metadata log is stored |

## Exam traps
- ZooKeeper support was **removed in Kafka 4.0**. KRaft became production-ready in 3.3.
- Adding a fourth controller doesn't add fault tolerance.
- In KRaft, ACLs live in the metadata log, not in ZooKeeper.
- A new node won't start until its storage has been formatted.

## Recap
- Controllers (Raft quorum) own the metadata; brokers follow the metadata log.
- Odd quorum sizes; majority needed for any change.
- `kafka-storage format` before the first start; `kafka-metadata-quorum` to inspect.
