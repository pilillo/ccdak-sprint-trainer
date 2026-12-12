# Scaling and deployment

**Why it matters:** the exam asks when to add more instances and when to make each one bigger, and which tools are used to deploy Kafka and Kafka apps.

<div class="dia"><svg viewBox="0 0 640 190" role="img" aria-label="Horizontal scaling adds more instances, up to the partition count; vertical scaling gives each instance more CPU, memory, disk or threads."><text x="20" y="28">Horizontal: more instances</text><rect class="y" x="20" y="40" width="80" height="44"/><rect class="y" x="110" y="40" width="80" height="44"/><rect class="y" x="200" y="40" width="80" height="44"/><rect class="o" x="290" y="40" width="80" height="44"/><text x="20" y="108" class="m">capped by partitions (consumers, Streams tasks, sink tasks)</text><text x="400" y="28">Vertical: bigger instance</text><rect class="b" x="400" y="40" width="220" height="90"/><text x="416" y="70">more CPU / RAM / disk</text><text x="416" y="96">more threads</text><text x="20" y="160" class="m">brokers: add brokers, then reassign partitions; or give them faster disks and more RAM</text></svg></div>

## Horizontal scaling: more instances
- **Consumers:** add members to the group, up to the **partition count**. Beyond that, extra members sit idle. Share groups (Kafka 4.x) are the exception.
- **Kafka Streams:** start more instances with the same `application.id`. The total number of threads across instances is capped by the number of **tasks**, which is the number of input partitions.
- **Connect:** add workers to the cluster, and raise `tasks.max`. Sink tasks are also capped by partitions.
- **Brokers:** new brokers start empty. Existing partitions **don't move by themselves**: run `kafka-reassign-partitions`. Confluent Platform's Self-Balancing Clusters can do this for you.

If you're already at the partition cap, add partitions first, keeping in mind that keys then move.

## Vertical scaling: bigger instances
- **Streams:** raise `num.stream.threads` to use more cores. This helps when processing is CPU-bound or waits on I/O.
- **Brokers:**
  - faster disks, and more RAM for the page cache
  - more `num.io.threads` or `num.network.threads` when the request handler or network threads are saturated
- **Consumers:** more memory for larger fetches, and faster processing per record.

Choose horizontal scaling for fault tolerance and near-linear growth. Choose vertical scaling when the partition count caps you, or when one instance is under-used.

## Deployment frameworks
| Tool | Used for |
|---|---|
| **Docker** images (`apache/kafka`, `confluentinc/cp-*`) | Containers for brokers, Schema Registry, Connect |
| **Docker Compose** | A local development stack on one machine |
| **Kubernetes operators:** **Strimzi**, **Confluent for Kubernetes (CFK)** | Running and upgrading Kafka on Kubernetes from declarative resources |
| **Helm** charts | Packaging apps for Kubernetes |
| **Ansible** (Confluent's cp-ansible playbooks) | Installing Confluent Platform on VMs or bare metal |
| **Confluent Cloud** (with Terraform) | Fully managed Kafka; infrastructure as code |

## Running apps in containers
- Brokers and **stateful Streams apps** need stable storage: a Kubernetes **StatefulSet** with a **persistent volume** for `log.dirs` or `state.dir`. Without it, every restart rebuilds state from the changelogs.
- Stateless consumers and producers run fine as an ordinary **Deployment**.
- Bake Connect **plugins** into the image, in a directory on `plugin.path`.
- Do **rolling restarts** one broker at a time, and wait until UnderReplicatedPartitions is back to 0 before the next.

## Configs to know
| Setting | Default | What it does |
|---|---|---|
| `num.stream.threads` | 1 | Streams threads per instance |
| `num.io.threads` / `num.network.threads` | 8 / 3 | Broker request and network threads |
| `tasks.max` | 1 | Connect parallelism per connector |
| `plugin.path` | none | Where Connect looks for plugins |

## Exam traps
- Adding consumers beyond the partition count doesn't help.
- New brokers get no existing partitions until you reassign them.
- Strimzi and CFK are operators for running Kafka on Kubernetes. They aren't client libraries.
- A stateful Streams app on Kubernetes needs persistent volumes, or standby replicas, to restart fast.

## Recap
- Horizontal: more instances, capped by partitions. Vertical: more resources or threads per instance.
- Docker and Compose locally. Operators (Strimzi, CFK) on Kubernetes. Ansible on VMs. Or Confluent Cloud.
- Persistent volumes for brokers and stateful apps; rolling restarts one broker at a time.
