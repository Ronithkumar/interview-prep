# Databases

[Home](../README.md) · [Answer strategy](../SPEAKING.md) · [Safety](../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**What problem does a database connection pool solve?**

A pool reuses connections and limits concurrent database work. I’d size it across all application replicas, leaving room for maintenance and other clients. I’d monitor how long requests wait to borrow a connection.

## Intermediate

P1 · Decision follow-up

**How do you separate slow queries from pool exhaustion?**

I’d compare application checkout wait with database activity, transaction age and wait events. A connection held idle inside a transaction can still block useful work.

## Advanced

P2 · Trade-off follow-up

**Why can a larger pool hurt throughput?**

More concurrent queries can add lock contention, memory pressure and scheduling overhead. I’d measure throughput and waiting time before changing the total connection budget.

## Scenario

P0 · Original practice incident

**Requests time out waiting for a connection. What next?**

I’d inspect pool usage and session state, separate leaked checkouts from lock waits and check for a recent replica increase. I’d cap concurrency and correct the confirmed leak or slow transaction.

**Rollback** — I’d restore the prior pool and replica settings if useful throughput falls. I’d involve the database owner before terminating sessions.

**Result I’d verify** — I’d confirm checkout latency recovers, sessions return to baseline and transactions complete correctly. I’d add a saturation alert.

## Tricky

P1 · Challenge the assumption

**Does idle always mean harmless?**

No. Idle in transaction can retain locks or snapshots. I’d inspect transaction age and ownership.

## Debugging

**R** — In PostgreSQL use `SELECT state, count(*) FROM pg_stat_activity GROUP BY state;` for a coarse view. Visibility depends on privileges. Avoid exposing query text.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X39](https://www.postgresql.org/docs/current/monitoring-stats.html) · [Y15](https://www.postgresql.org/docs/current/runtime-config-connection.html) · [X22](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Troubleshooting.html)

- [PostgreSQL: Documentation: 19: 27.2. The Cumulative Statistics System](https://www.postgresql.org/docs/current/monitoring-stats.html)
- [PostgreSQL: Documentation: 19: 19.3. Connections and Authentication](https://www.postgresql.org/docs/current/runtime-config-connection.html)
- [Troubleshooting for Amazon RDS - Amazon Relational Database Service](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Troubleshooting.html)


---

[Availability and scalability](../21-sre/availability/README.md) · [Nginx and reverse proxies](../23-nginx/README.md)
