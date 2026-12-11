# CLI essentials

**Why it matters:** some questions show a command and ask what it does, or ask which tool does a job. Every tool takes `--bootstrap-server`; the old `--zookeeper` flag is gone.

<div class="dia"><svg viewBox="0 0 640 190" role="img" aria-label="Which tool for which job: kafka-topics for topics, kafka-configs for settings, kafka-consumer-groups for groups and lag, kafka-console tools to read and write, kafka-acls for permissions."><rect class="b" x="20" y="20" width="190" height="64"/><text x="32" y="46">kafka-topics</text><text x="32" y="68" class="m">create · list · describe</text><rect class="b" x="225" y="20" width="190" height="64"/><text x="237" y="46">kafka-configs</text><text x="237" y="68" class="m">topic and broker settings</text><rect class="y" x="430" y="20" width="190" height="64"/><text class="ty" x="442" y="46">kafka-consumer-groups</text><text class="ty" x="442" y="68">lag · reset offsets</text><rect class="b" x="20" y="100" width="190" height="64"/><text x="32" y="126">kafka-console-*</text><text x="32" y="148" class="m">produce and consume</text><rect class="b" x="225" y="100" width="190" height="64"/><text x="237" y="126">kafka-acls</text><text x="237" y="148" class="m">permissions</text><rect class="b" x="430" y="100" width="190" height="64"/><text x="442" y="126">kafka-reassign-partitions</text><text x="442" y="148" class="m">move replicas</text></svg></div>

## Topics
```
kafka-topics --bootstrap-server b:9092 --create --topic orders --partitions 3 --replication-factor 2
kafka-topics --bootstrap-server b:9092 --list
kafka-topics --bootstrap-server b:9092 --describe --topic orders   # leader, replicas, ISR per partition
kafka-topics --bootstrap-server b:9092 --alter --topic orders --partitions 6   # only up, never down
kafka-topics --bootstrap-server b:9092 --delete --topic orders
```

## Configs
```
kafka-configs --bootstrap-server b:9092 --entity-type topics --entity-name orders \
  --alter --add-config retention.ms=1209600000
kafka-configs --bootstrap-server b:9092 --entity-type brokers --entity-name 1 --describe
```
Dynamic broker settings change without a restart. `--entity-default` applies a setting to all brokers.

## Console producer and consumer
```
kafka-console-producer --bootstrap-server b:9092 --topic orders \
  --property parse.key=true --property key.separator=:
kafka-console-consumer --bootstrap-server b:9092 --topic orders --from-beginning \
  --property print.key=true --group debug
```
Without `--group`, the console consumer joins a new random group and reads only **new** messages, unless you add `--from-beginning`. `--partition` with `--offset` reads from an exact spot.

## Consumer groups
```
kafka-consumer-groups --bootstrap-server b:9092 --list
kafka-consumer-groups --bootstrap-server b:9092 --describe --group billing   # CURRENT-OFFSET, LOG-END-OFFSET, LAG
kafka-consumer-groups --bootstrap-server b:9092 --group billing --topic orders \
  --reset-offsets --to-earliest --execute
```
Reset options: `--to-earliest`, `--to-latest`, `--to-offset`, `--shift-by`, `--to-datetime`. **Without `--execute` it's a dry run.** The group must have no active members.

## Other tools
- `kafka-reassign-partitions`: move replicas with a JSON plan (`--generate`, then `--execute`, then `--verify`)
- `kafka-leader-election --election-type preferred`: move leadership back to the preferred replicas
- `kafka-acls`: add, remove or list ACLs
- `kafka-dump-log --files …log`: read a segment file on disk
- `kafka-get-offsets`: earliest or latest offsets of a topic
- `kafka-storage`, `kafka-metadata-quorum`: KRaft setup and status
- `kafka-producer-perf-test`, `kafka-consumer-perf-test`: load tests
- `--command-config client.properties`: pass security settings to any tool

## Exam traps
- `--reset-offsets` without `--execute` changes nothing.
- Partition counts only go up with `--alter`.
- A console consumer without `--from-beginning` won't show old data.

## Recap
- topics, configs, consumer-groups cover most of it.
- Dry run unless --execute.
- --bootstrap-server everywhere; --command-config for secured clusters.
