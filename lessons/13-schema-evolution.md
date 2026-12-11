# Schema evolution and compatibility

**Why it matters:** expect several questions of the form "which change is allowed under X?" and "who upgrades first?".

<div class="dia"><svg viewBox="0 0 640 200" role="img" aria-label="BACKWARD: the new schema reads old data, so upgrade consumers first. FORWARD: the old schema reads new data, so upgrade producers first. FULL: both."><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="f"/></marker></defs><rect class="y" x="20" y="20" width="190" height="160"/><text class="ty" x="32" y="46">BACKWARD (default)</text><text class="ty" x="32" y="80">new reader</text><text class="ty" x="32" y="100">← old data</text><text class="ty" x="32" y="140">upgrade</text><text class="ty" x="32" y="160">consumers first</text><rect class="b" x="225" y="20" width="190" height="160"/><text x="237" y="46">FORWARD</text><text x="237" y="80">old reader</text><text x="237" y="100">← new data</text><text x="237" y="140">upgrade</text><text x="237" y="160">producers first</text><rect class="b" x="430" y="20" width="190" height="160"/><text x="442" y="46">FULL</text><text x="442" y="80">both directions</text><text x="442" y="140">any order</text></svg></div>

## The modes
| Mode | Guarantee | Upgrade first | Allowed changes (Avro) |
|---|---|---|---|
| **BACKWARD** (default) | The new schema reads data written with the last one | Consumers | Delete fields · add fields **with defaults** |
| **FORWARD** | The last schema reads data written with the new one | Producers | Add fields · delete fields **with defaults** |
| **FULL** | Both | Either | Add or delete fields **with defaults** only |
| **NONE** | No checks | — | Anything (risky) |

Each mode has a **_TRANSITIVE** version (BACKWARD_TRANSITIVE and so on) that checks against **every** earlier version, not just the latest.

## Why defaults matter
- A **new reader** meets old data that lacks a field. It needs a **default** to fill it in, which is why BACKWARD requires defaults on added fields.
- An **old reader** meets new data with a field it doesn't know. It simply **ignores** it, which is why FORWARD allows adding fields.
- An old reader meets data that lacks a field it expects. It needs a default in **its** schema, which is why FORWARD only lets you delete fields that have defaults.

A common pattern for optional fields: a union with null, defaulting to null: `{"name":"email","type":["null","string"],"default":null}`.

## Type changes
Avro allows **promotions**: int → long, float or double; long → float or double; float → double; string ↔ bytes. Anything else, such as int → string, is incompatible. Renaming a field breaks compatibility unless you add an **alias**.

For Protobuf, never reuse field numbers. Mark removed fields as `reserved`.

## Changing the mode
- Per subject: `PUT /config/{subject}` with `{"compatibility":"FULL"}`
- Globally: `PUT /config`
- Test a schema first: `POST /compatibility/subjects/{subject}/versions/latest`

## Exam traps
- The default is **BACKWARD**, not FULL.
- BACKWARD means **consumers** upgrade first. It sounds like the opposite.
- Adding a field **without** a default fails BACKWARD but passes FORWARD.
- TRANSITIVE checks all earlier versions, not only the newest one.

## Recap
- BACKWARD: new reads old, consumers first. FORWARD: old reads new, producers first.
- Defaults make add and delete safe.
- Only Avro promotions count as safe type changes.
