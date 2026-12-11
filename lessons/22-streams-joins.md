# Joins and co-partitioning

**Why it matters:** every join question comes down to two things: is the join windowed, and do the inputs need to be co-partitioned?

<div class="dia"><svg viewBox="0 0 640 200" role="img" aria-label="Co-partitioning: two topics with the same partition count and the same keys, so partition 0 of orders meets partition 0 of customers in the same task."><text x="20" y="26">Co-partitioned inputs: same partition count, same keys</text><text x="20" y="70">orders</text><rect class="b" x="120" y="50" width="90" height="32"/><text x="130" y="72">P0: c1, c4</text><rect class="b" x="220" y="50" width="90" height="32"/><text x="230" y="72">P1: c2</text><rect class="b" x="320" y="50" width="90" height="32"/><text x="330" y="72">P2: c3</text><text x="20" y="130">customers</text><rect class="b" x="120" y="110" width="90" height="32"/><text x="130" y="132">P0: c1, c4</text><rect class="b" x="220" y="110" width="90" height="32"/><text x="230" y="132">P1: c2</text><rect class="b" x="320" y="110" width="90" height="32"/><text x="330" y="132">P2: c3</text><rect class="y" x="440" y="70" width="180" height="56"/><text class="ty" x="452" y="96">task 0 joins P0 + P0</text><text class="ty" x="452" y="116">locally</text></svg></div>

## The join types
| Join | Windowed? | Inner / Left / Outer | Output when… |
|---|---|---|---|
| KStream–KStream | **Yes** (`JoinWindows`) | all three | either side gets a record that matches inside the window |
| KStream–KTable | No | inner, left | a **stream** record arrives (table updates alone emit nothing) |
| KTable–KTable | No | all three | either side updates |
| KTable–KTable foreign key | No | inner, left | either side updates; **no co-partitioning needed** |
| KStream–GlobalKTable | No | inner, left | a stream record arrives; you pick the lookup key |

## Co-partitioning
For every join except GlobalKTable and foreign-key joins, both inputs must be **co-partitioned**:
- the same **number of partitions**
- the same **key** and the same **partitioner**

Then matching keys sit in the same partition number, and one task can join them locally. If they don't match, change the key or call `repartition()` first. Streams checks the partition counts at startup.

## GlobalKTable
Every instance reads **all** partitions of the table's topic, and the table is loaded before processing starts. The join can look up by a key taken from the stream's **value**. It suits small, slowly changing data. Memory and disk use grow with every instance.

## Null keys
Records with a null key, or a null join key, can't be matched in key-based joins, so they're dropped (or passed through unmatched in a left join, depending on the type and version).

## Exam traps
- Stream–stream joins **must** be windowed.
- In a stream–table join, a change to the table doesn't produce output by itself.
- GlobalKTable joins don't need co-partitioning; KTable joins do (except foreign-key joins).

## Recap
- Stream–stream = windowed; stream–table = lookup on arrival.
- Co-partition: same partition count + same keying.
- GlobalKTable: full copy, any lookup key, no co-partitioning.
