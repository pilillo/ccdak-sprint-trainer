# Running Connect through REST

**Why it matters:** in distributed mode, the REST API is how you create, change, inspect and fix connectors.

<div class="dia"><svg viewBox="0 0 640 170" role="img" aria-label="Connector states: RUNNING can go to PAUSED or STOPPED and back; a task can become FAILED and needs a restart."><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="f"/></marker></defs><rect class="y" x="240" y="60" width="140" height="50"/><text class="ty" x="262" y="90">RUNNING</text><rect class="b" x="20" y="20" width="140" height="44"/><text x="42" y="47">PAUSED</text><rect class="b" x="20" y="106" width="140" height="44"/><text x="42" y="133">STOPPED</text><rect class="r" x="470" y="60" width="150" height="50"/><text class="ty" x="492" y="90">FAILED task</text><path class="ln" d="M236 75L164 46" marker-end="url(#a)"/><path class="ln" d="M236 98L164 126" marker-end="url(#a)"/><path class="ln" d="M384 85H466" marker-end="url(#a)"/><text x="400" y="140" class="m">restart to recover</text></svg></div>

## Endpoints to know (port 8083)
| Call | Does |
|---|---|
| `GET /connectors` | List connectors |
| `POST /connectors` | Create one (`{"name":…, "config":{…}}`) |
| `GET /connectors/{name}/status` | State of the connector and each task, with the error trace if one failed |
| `GET` / `PUT /connectors/{name}/config` | Read or replace the config. PUT creates the connector if it doesn't exist |
| `PUT /connectors/{name}/pause`, `/resume` | Pause or resume, keeping config and offsets |
| `PUT /connectors/{name}/stop` | Stop it and release its tasks (Kafka 3.5+) |
| `POST /connectors/{name}/restart?includeTasks=true&onlyFailed=true` | Restart the connector and its failed tasks |
| `POST /connectors/{name}/tasks/{id}/restart` | Restart one task |
| `DELETE /connectors/{name}` | Remove it |
| `GET /connector-plugins` | Installed plugins |
| `PUT /connector-plugins/{class}/config/validate` | Check a config without creating anything |
| `GET /connectors/{name}/offsets` | Read offsets (Kafka 3.5+). Change or reset them while the connector is stopped |

## Example
```
curl -X PUT -H "Content-Type: application/json" localhost:8083/connectors/orders-sink/config -d '{
  "connector.class": "io.confluent.connect.jdbc.JdbcSinkConnector",
  "tasks.max": "2",
  "topics": "orders",
  "connection.url": "jdbc:postgresql://db:5432/shop"
}'
```

## Exam traps
- A failed task **doesn't restart itself**. Check `/status`, fix the cause, then restart it.
- Changing the config with PUT replaces the **whole** config, so send every field.
- Pause keeps the tasks assigned; stop releases them.

## Recap
- Create and update with PUT /connectors/{name}/config.
- Diagnose with /status; fix with restart.
- Validate before you create.
