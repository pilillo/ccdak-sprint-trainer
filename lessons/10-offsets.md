# Offsets and delivery semantics

**Why it matters:** at-most-once, at-least-once and exactly-once all come down to *when* you commit offsets.

<div class="dia"><svg viewBox="0 0 640 210" role="img" aria-label="A partition log showing the committed offset at 3, the consumer's position at 6, and the log end offset at 10. Lag is the distance from committed offset to log end."><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="f"/></marker></defs><g><rect class="g" x="20" y="70" width="52" height="44"/><rect class="g" x="76" y="70" width="52" height="44"/><rect class="g" x="132" y="70" width="52" height="44"/><rect class="y" x="188" y="70" width="52" height="44"/><rect class="y" x="244" y="70" width="52" height="44"/><rect class="y" x="300" y="70" width="52" height="44"/><rect class="b" x="356" y="70" width="52" height="44"/><rect class="b" x="412" y="70" width="52" height="44"/><rect class="b" x="468" y="70" width="52" height="44"/><rect class="b" x="524" y="70" width="52" height="44"/></g><text x="40" y="98" class="ty">0</text><text x="96" y="98" class="ty">1</text><text x="152" y="98" class="ty">2</text><text x="208" y="98" class="ty">3</text><text x="264" y="98" class="ty">4</text><text x="320" y="98" class="ty">5</text><text x="376" y="98">6</text><text x="432" y="98">7</text><text x="488" y="98">8</text><text x="544" y="98">9</text><path class="ln" d="M188 150V120" marker-end="url(#a)"/><text x="130" y="168">committed = 3</text><path class="ln" d="M356 150V120" marker-end="url(#a)"/><text x="310" y="168">position = 6</text><path class="ln" d="M580 40H586V66" /><text x="470" y="34">log end offset = 10</text><text x="20" y="200" class="m">green: processed and committed · yellow: processed, not yet committed · lag = 10 − 3 = 7</text></svg></div>

## Position vs committed offset
- **Position**: the next offset `poll()` will return. It's kept in memory.
- **Committed offset**: saved in the internal `__consumer_offsets` topic. After a restart or rebalance, reading resumes **from here**.

Always commit the **next** offset to read: last processed offset + 1.

## Commit options
- **Auto commit** (`enable.auto.commit=true`, the default): commits happen **inside `poll()`**, every `auto.commit.interval.ms` (5 s). If you finish processing before the next poll, that's at-least-once.
- **`commitSync()`**: blocks, and retries until it succeeds or hits a fatal error.
- **`commitAsync()`**: doesn't block and **doesn't retry** (a retry could overwrite a newer commit). A common pattern: commitAsync in the loop, commitSync on shutdown.
- Both accept a map of specific offsets for each partition.

## Delivery semantics
| Commit... | Gives | Crash between processing and commit means... |
|---|---|---|
| before processing | at-most-once | records are skipped |
| after processing | **at-least-once** | records are processed again |
| atomically with the output | exactly-once | transactions, or storing offsets with the results |

## Where to start
`auto.offset.reset` applies **only** when there's no committed offset, or it points to data that no longer exists:
- `earliest`: the oldest record still kept
- `latest` (the default): only new records
- `none`: throw an exception

To move by hand: `seek()`, `seekToBeginning()`, `seekToEnd()`, `offsetsForTimes()`. Or use the CLI: `kafka-consumer-groups --reset-offsets`, with the group stopped.

## Lag
**Lag** = log end offset − committed offset. Check it with `kafka-consumer-groups --describe`, or the `records-lag-max` metric. A consumer can only read up to the **high watermark**.

## Configs to know
| Setting | Default | What it does |
|---|---|---|
| `enable.auto.commit` | true | Commit automatically in poll() |
| `auto.commit.interval.ms` | 5000 | How often auto commit runs |
| `auto.offset.reset` | latest | Where to start with no committed offset |
| `offsets.retention.minutes` (broker) | 10080 (7 days) | How long an empty group's offsets are kept |

## Exam traps
- Auto commit is **not** at-most-once by default. It commits what earlier polls returned.
- `auto.offset.reset` is ignored when a committed offset exists.
- If a group stays empty longer than `offsets.retention.minutes`, its offsets expire, and `auto.offset.reset` applies again.

## Recap
- Commit last processed + 1.
- After processing = at-least-once; before = at-most-once.
- auto.offset.reset only when there's no valid committed offset.
