# Security: TLS, SASL and ACLs

**Why it matters:** the exam checks that you keep three things apart: **encryption**, **authentication** and **authorization**.

<div class="dia"><svg viewBox="0 0 640 200" role="img" aria-label="Three layers: TLS encrypts traffic, SASL or mutual TLS proves who the client is, and ACLs decide what that principal may do."><rect class="b" x="20" y="20" width="190" height="150"/><text x="32" y="46">Encryption</text><text x="32" y="80" class="m">Is the traffic private?</text><text x="32" y="130">TLS (SSL)</text><rect class="b" x="225" y="20" width="190" height="150"/><text x="237" y="46">Authentication</text><text x="237" y="80" class="m">Who are you?</text><text x="237" y="120">SASL or</text><text x="237" y="140">mutual TLS</text><rect class="y" x="430" y="20" width="190" height="150"/><text class="ty" x="442" y="46">Authorization</text><text class="ty" x="442" y="80">What may you do?</text><text class="ty" x="442" y="130">ACLs</text></svg></div>

## security.protocol
| Value | Encrypted | Authenticated |
|---|---|---|
| `PLAINTEXT` (default) | No | No |
| `SSL` | Yes | Server always; client only with mutual TLS |
| `SASL_PLAINTEXT` | No | Yes (SASL) |
| `SASL_SSL` | Yes | Yes (SASL) |

Brokers can expose several listeners, each with its own protocol (`listener.security.protocol.map`).

## TLS
- **Keystore**: your own certificate and private key (`ssl.keystore.location` / `ssl.keystore.password`).
- **Truststore**: the CA certificates you trust (`ssl.truststore.location`). Every client needs one to check the broker.
- `ssl.client.auth=required` on the broker means **mutual TLS**: clients must present a certificate. Other values are `requested` and `none` (the default).
- TLS turns off zero-copy transfer, because data must be encrypted in the JVM. Kafka doesn't encrypt data at rest.

## SASL mechanisms
| Mechanism | What it is |
|---|---|
| `PLAIN` | Username and password. Only safe over TLS |
| `SCRAM-SHA-256/512` | Salted password challenge; credentials stored in the cluster |
| `GSSAPI` | Kerberos (also set `sasl.kerberos.service.name`) |
| `OAUTHBEARER` | OAuth tokens |

`sasl.mechanism` picks one, and `sasl.jaas.config` holds the login module and credentials.

## ACLs
An ACL says: principal (`User:alice`) **Allow/Deny** operation (Read, Write, Create, Describe, Alter…) on resource (Topic, Group, Cluster, TransactionalId) from host. Resource names can be literal or a prefix.

Typical sets:
- **Consumer**: Read on the topic **and** Read on the consumer group.
- **Producer**: Write (and Describe) on the topic; Write on the TransactionalId if it uses transactions.

```
kafka-acls --bootstrap-server b:9092 --add --allow-principal User:app \
  --operation Read --topic orders --group billing
```

A denied client gets an authorization error such as `TopicAuthorizationException`. `super.users` bypass ACLs. With `allow.everyone.if.no.acl.found=false` (the default), anything not explicitly allowed is denied. In KRaft, ACLs live in the metadata log (`StandardAuthorizer`).

## Exam traps
- SASL authenticates; it doesn't encrypt. Use SASL_SSL for both.
- A consumer needs **Group** Read as well as Topic Read.
- Keystore = me; truststore = whom I trust.

## Recap
- TLS encrypts; SASL or mTLS authenticates; ACLs authorize.
- PLAINTEXT, SSL, SASL_PLAINTEXT, SASL_SSL.
- Consumers: Read on topic + group. Producers: Write on topic.
