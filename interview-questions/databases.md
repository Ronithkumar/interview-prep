# Databases · 28 interview questions

<!-- expanded-subject: databases -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/databases.md) · [Scenarios and tricky](databases-scenarios-and-tricky.md)

Focus on database operations in DevOps: connection health, capacity, monitoring, query plans, locks, secure access, migrations, replication and recovery. Query and constraint concepts appear only where they diagnose production behavior.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](databases-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/databases.md).
- [1. Database engine, query and transaction operations](#topic-1) · 8 questions · [Basic](#db102) / [Intermediate](#db204)
- [2. Connections, transactions and access](#topic-2) · 7 questions · [Basic](#db101) / [Intermediate](#db201) / [Advanced](#db301)
- [3. Plans, metrics, maintenance and performance](#topic-3) · 5 questions · [Intermediate](#db203) / [Advanced](#db305)
- [4. Recovery, replication and release compatibility](#topic-4) · 8 questions · [Basic](#db107) / [Intermediate](#db208) / [Advanced](#db302)

<a name="topic-1"></a>
## 1. Database engine, query and transaction operations

**Basic**

<a name="db102"></a>
### 1. What differences between relational and NoSQL databases matter for DevOps operations?

**Interview answer**

For operations I focus on connection behavior, consistency and failover, storage growth, backup/restore tools and monitoring. A relational database often needs attention to transactions, locks and query plans; a distributed document database may require replica or shard health and read/write concern checks. I use the actual engine and topology instead of assuming one database family has the same behavior everywhere.

**Follow-up — How would this change incident diagnosis?**

Use engine-specific metrics and verify actual replication, consistency and recovery contracts.

*References:* P0 · Documentation-based · [tutorial sql](https://www.postgresql.org/docs/current/tutorial-sql.html) · [ddl constraints](https://www.postgresql.org/docs/current/ddl-constraints.html) · [best practices](https://www.mongodb.com/docs/manual/data-modeling/best-practices/) · [transactions](https://www.mongodb.com/docs/manual/core/transactions/)

<a name="db103"></a>
### 2. How can database constraints cause a failed deployment or migration?

**Interview answer**

An application or schema change can violate a uniqueness, foreign-key or non-null constraint. I inspect the exact database error, migration status, affected records and previous schema contract, then coordinate a bounded compatible fix. Constraints help protect data integrity, so I do not disable them just to make a rollout green. I verify existing data and representative writes before proceeding.

**Follow-up — Should you remove a failing constraint to restore service?**

Not without reviewed compatibility and data-integrity evidence.

*References:* P0 · Documentation-based · [ddl constraints](https://www.postgresql.org/docs/current/ddl-constraints.html)

<a name="db104"></a>
### 3. How can a slow join appear as a production database performance incident?

**Interview answer**

I check whether a recently changed query joins large tables, scans more rows or waits on a lock. I compare the approved query plan, execution time and database load against the last healthy version, and route details to the database/application owner. I do not rewrite production queries or add indexes blindly; first verify the actual bottleneck and test a scoped candidate.

**Follow-up — What evidence separates a join plan problem from connection pool waits?**

Compare query execution time and plan with pool checkout latency and wait events.

*References:* P0 · Original on a reported topic · [tutorial sql](https://www.postgresql.org/docs/current/tutorial-sql.html) · [ddl constraints](https://www.postgresql.org/docs/current/ddl-constraints.html) · [E105](../research/INTERVIEW-EXPERIENCES.md#e105)

<a name="db105"></a>
### 4. What is a database transaction and what does ACID mean?

**Interview answer**

A transaction groups operations into a unit of work. Atomicity means all or none; consistency means defined invariants are maintained; isolation controls what concurrent transactions can observe; durability means committed data survives failures according to the configured guarantees. If an order and its payment record must be created together, I commit after both succeed, else roll back. I keep transactions short and handle failures explicitly.

**Follow-up — Does ACID stop every business logic error?**

No. Constraints and correctly designed transactions enforce declared invariants, not all business rules.

*References:* P0 · Documentation-based · [transaction iso](https://www.postgresql.org/docs/current/transaction-iso.html) · [ddl constraints](https://www.postgresql.org/docs/current/ddl-constraints.html) · [wal](https://www.postgresql.org/docs/current/wal.html)

<a name="db106"></a>
### 5. What is a database index?

**Interview answer**

An index is an additional data structure that helps the database find matching rows without scanning everything. A B-tree index on quote ID can make a selective lookup much cheaper. Indexes take disk space and add maintenance work on inserts, updates and deletes, so I would choose them based on real query patterns and verify the query plan and workload before and after.

**Follow-up — Why might a query ignore an index?**

A large matching fraction, small table, stale statistics or a query expression that does not match the index can make another plan cheaper.

*References:* P0 · Documentation-based · [indexes](https://www.postgresql.org/docs/current/indexes.html) · [using explain](https://www.postgresql.org/docs/current/using-explain.html)

**Intermediate**

<a name="db204"></a>
### 6. What is a composite index and why does column order matter?

**Interview answer**

A composite index contains more than one column. I choose column order for the actual equality, range and ordering patterns. For example, an index on customer_id and created_at can support lookup within a customer and sorting by creation time. A query filtering only on the second column may be less efficient depending on engine version and chosen plan. I inspect real plans instead of relying on absolute leftmost-column rules.

**Follow-up — Should every filtered column be indexed separately?**

No. Query pattern, selectivity, update cost and existing indexes determine the useful design.

*References:* P1 · Documentation-based · [indexes](https://www.postgresql.org/docs/current/indexes.html) · [using explain](https://www.postgresql.org/docs/current/using-explain.html)

<a name="db205"></a>
### 7. What is the difference between a lock wait and a deadlock?

**Interview answer**

A lock wait occurs when one transaction needs a resource held by another. It can finish when the owner commits or rolls back. A deadlock is a cycle: each of two or more transactions waits for a resource the other holds, so they cannot all proceed. The database typically detects the cycle and aborts a victim. I inspect the blocking relationships and design transactions to acquire resources in a consistent order.

**Follow-up — Should an application retry a deadlock?**

Often yes, with bounded backoff and a full transaction retry designed to avoid duplicated external side effects.

*References:* P1 · Documentation-based · [explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html) · [innodb deadlocks](https://dev.mysql.com/doc/refman/8.4/en/innodb-deadlocks.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html)

<a name="db206"></a>
### 8. How do isolation levels affect concurrent requests?

**Interview answer**

Isolation controls which changes a transaction can see and which concurrency anomalies are allowed. In PostgreSQL Read Committed, each statement sees a snapshot of data committed before it starts. Repeatable Read uses a stable transaction snapshot with its specific guarantees, while Serializable checks for outcomes inconsistent with serial execution and may require retry. Higher isolation is not a replacement for short transactions and correct application logic.

**Follow-up — Does Serializable mean transactions execute one by one?**

No. They may run concurrently; the database enforces results consistent with a serial ordering, or aborts conflicting work.

*References:* P1 · Documentation-based · [transaction iso](https://www.postgresql.org/docs/current/transaction-iso.html) · [explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html)

<a name="topic-2"></a>
## 2. Connections, transactions and access

**Basic**

<a name="basic"></a>
<a name="db101"></a>
### 9. What problem does a database connection pool solve?

**Interview answer**

Opening a new database connection for every request costs time and server resources. A pool keeps a limited number of reusable connections, letting requests borrow and return them. In a Node.js API I would create a shared pool per process rather than one per request, release borrowed clients in a finally block and monitor checkout wait. The combined pool limits across all replicas must fit the database connection budget.

**Follow-up — How does a pool protect a database?**

It bounds concurrent connections per pool; a queue or timeout prevents unlimited checkout, but you also need an overall budget across replicas.

*References:* P0 · Documentation-based · [pooling](https://node-postgres.com/features/pooling) · [runtime config connection](https://www.postgresql.org/docs/current/runtime-config-connection.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html)

<a name="db109"></a>
### 10. What is the difference between a database connection timeout and a query timeout?

**Interview answer**

A connection timeout limits how long a client waits to connect to the database, including the driver’s connection establishment behavior. A pool checkout timeout is a separate wait for an available pooled client. A statement timeout limits execution of a statement on the database. I check exactly which timer expired rather than increasing all timeouts because they indicate different problems.

**Follow-up — Which timeout can happen with a healthy database network?**

Pool checkout or query timeout, for example because all clients are busy or a lock blocks a statement.

*References:* P0 · Documentation-based · [pooling](https://node-postgres.com/features/pooling) · [runtime config connection](https://www.postgresql.org/docs/current/runtime-config-connection.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html)

**Intermediate**

<a name="intermediate"></a>
<a name="db201"></a>
### 11. How do you separate slow queries from pool exhaustion?

**Interview answer**

I start by comparing request timing for pool checkout, SQL execution and other application work. If checkout is slow while database execution is normal, I look for leaked clients, too-small pool limits or connections tied up by unrelated work. If query duration is slow or sessions are waiting on a lock, pool exhaustion may be a symptom because clients stay busy longer. I correlate those times with recent deployments, traffic and database wait events before tuning.

**Follow-up — Does database CPU at 20% rule out database problems?**

No. Lock waits, storage latency, connection limits or network problems can occur with low CPU.

*References:* P1 · Documentation-based · [pooling](https://node-postgres.com/features/pooling) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [using explain](https://www.postgresql.org/docs/current/using-explain.html)

<a name="db202"></a>
### 12. How do you calculate a connection budget across application replicas?

**Interview answer**

I start with the database connection limit and reserve capacity for administration, background jobs, other services and emergency access. Suppose the limit is 100 and 25 are reserved or allocated elsewhere. With 10 application replicas, a pool cap of 7 per replica consumes up to 70, leaving 5 slots in this budget. I include worker processes, rolling-deploy overlap and autoscaling maximums, and validate load behavior before changing caps.

**Follow-up — If replicas increase to 20, does that budget still work?**

No. At 7 per replica they could demand 140 connections, beyond even the raw server limit.

*References:* P1 · Documentation-based · [pooling](https://node-postgres.com/features/pooling) · [runtime config connection](https://www.postgresql.org/docs/current/runtime-config-connection.html)

<a name="db207"></a>
### 13. Why is a long-running transaction a problem?

**Interview answer**

A long transaction may hold locks and prevent cleanup of row versions needed by its snapshot. In PostgreSQL that can increase bloat and create contention, even when the session looks idle. I inspect transaction age, state and wait events without exposing query text, then identify the owning application. I fix slow work or missing transaction cleanup with the owner rather than killing sessions automatically.

**Follow-up — What is idle in transaction?**

A session has an open transaction but is not currently executing a statement.

*References:* P1 · Documentation-based · [routine vacuuming](https://www.postgresql.org/docs/current/routine-vacuuming.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html)

<a name="db212"></a>
### 14. How should applications securely connect to a database?

**Interview answer**

I use a private or appropriately restricted network path, verified TLS where supported, a separate least-privilege application identity and secrets supplied through the approved secret manager or runtime mechanism. I avoid putting passwords in images, Git, shell arguments or logs. I test the connection using the application network and identity, not an unrelated administrator machine. Rotation requires a plan to reconnect existing pooled clients safely.

**Follow-up — Does encrypted traffic always verify the server identity?**

No. Configure certificate trust and hostname verification, not encryption alone.

*References:* P1 · Documentation-based · [client authentication](https://www.postgresql.org/docs/current/client-authentication.html) · [libpq ssl](https://www.postgresql.org/docs/current/libpq-ssl.html) · [runtime config connection](https://www.postgresql.org/docs/current/runtime-config-connection.html)

**Advanced**

<a name="advanced"></a>
<a name="db301"></a>
### 15. Why can a larger pool hurt throughput?

**Interview answer**

A bigger pool can let more queries run concurrently than the database can serve efficiently. That may increase lock contention, memory pressure, disk queueing and scheduling overhead. Throughput can flatten or fall while latency grows. I measure query duration, checkout wait, active sessions and useful transactions per second under representative load. I would cap concurrency and change settings gradually instead of assuming more connections mean more work completed.

**Follow-up — Would you ever increase a pool limit?**

Yes, when checkout is the proven bottleneck, database capacity and aggregate limits permit it, and testing shows better useful throughput.

*References:* P1 · Documentation-based · [pooling](https://node-postgres.com/features/pooling) · [runtime config connection](https://www.postgresql.org/docs/current/runtime-config-connection.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html)

<a name="topic-3"></a>
## 3. Plans, metrics, maintenance and performance

**Intermediate**

<a name="db203"></a>
### 16. How do you read an execution plan?

**Interview answer**

I look at how the database intends to access and combine records: sequential scan, index scan, join method, estimated rows and costs. PostgreSQL EXPLAIN estimates a plan; EXPLAIN ANALYZE actually executes it, providing actual timings and row counts. I compare estimates and actual rows on representative safe test data, checking where work expands. I do not run expensive analysis against a production workload without approval.

**Follow-up — What can a large estimate versus actual mismatch indicate?**

Statistics may be stale, or predicates may have correlations not captured by the planner.

*References:* P1 · Documentation-based · [using explain](https://www.postgresql.org/docs/current/using-explain.html) · [sql explain](https://www.postgresql.org/docs/current/sql-explain.html)

<a name="db210"></a>
### 17. How would you monitor database health?

**Interview answer**

I monitor user-facing query and checkout latency, error rates, connection counts, active versus idle sessions, locks, transaction age, I/O latency, CPU, memory, storage and replication status. For example, rising checkout wait and long lock waits while CPU stays normal point me toward contention rather than CPU sizing. I use trends and workload baselines because a single metric is rarely enough.

**Follow-up — What should be alerted first?**

Customer-impacting errors or latency and imminent exhaustion such as rapidly falling disk space, with actionable context.

*References:* P1 · Original on a reported topic · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [runtime config connection](https://www.postgresql.org/docs/current/runtime-config-connection.html) · [using explain](https://www.postgresql.org/docs/current/using-explain.html) · [routine vacuuming](https://www.postgresql.org/docs/current/routine-vacuuming.html) · [E105](../research/INTERVIEW-EXPERIENCES.md#e105)

<a name="db211"></a>
### 18. What is autovacuum in PostgreSQL?

**Interview answer**

PostgreSQL uses multi-version concurrency, and updates or deletes can leave old row versions. Vacuum makes reusable space available and helps prevent transaction ID wraparound; autovacuum performs maintenance automatically according to configuration and activity. ANALYZE updates planner statistics. I check maintenance activity and old transactions before considering tuning. Ordinary vacuum does not necessarily shrink the operating-system file.

**Follow-up — Is VACUUM FULL the same as regular VACUUM?**

No. It rewrites a table and takes an exclusive lock; treat it as a planned, approved operation.

*References:* P1 · Documentation-based · [routine vacuuming](https://www.postgresql.org/docs/current/routine-vacuuming.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html)

**Advanced**

<a name="db305"></a>
### 19. How do you diagnose a database with high CPU?

**Interview answer**

I correlate CPU with customer latency, throughput, recent releases and query workload. I inspect approved aggregated query statistics and execution plans, looking for expensive scans, poor joins, plan changes or traffic changes. I check I/O and locks too, since high CPU can occur alongside another bottleneck. I reduce proven avoidable work or roll back the suspect change if safe, then verify useful throughput and latency.

**Follow-up — Would you create an index immediately?**

No. Test its effect on representative data, check write and DDL impact, and apply through change control.

*References:* P1 · Original on a reported topic · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [using explain](https://www.postgresql.org/docs/current/using-explain.html) · [sql explain](https://www.postgresql.org/docs/current/sql-explain.html) · [E104](../research/INTERVIEW-EXPERIENCES.md#e104)

<a name="db306"></a>
### 20. When would you use read replicas or partitioning instead of scaling up?

**Interview answer**

I consider read replicas when read volume is high and some reads can tolerate replication lag. Partitioning can separate a large table into manageable ranges or other keys and help queries that filter on the partition key. Scaling up can be simpler when a server has a resource bottleneck. I choose after measuring read/write mix, query plans, latency, maintenance cost and recovery requirements. None of these automatically fixes a bad query.

**Follow-up — Can partitioning help every query?**

No. Queries without useful partition pruning can touch many partitions, and partition count adds planning and maintenance costs.

*References:* P1 · Original on a reported topic · [warm standby](https://www.postgresql.org/docs/current/warm-standby.html) · [indexes](https://www.postgresql.org/docs/current/indexes.html) · [using explain](https://www.postgresql.org/docs/current/using-explain.html) · [E104](../research/INTERVIEW-EXPERIENCES.md#e104)

<a name="topic-4"></a>
## 4. Recovery, replication and release compatibility

**Basic**

<a name="db107"></a>
### 21. What is database replication?

**Interview answer**

Replication keeps copies of data on other database servers. A typical primary accepts writes and replicas receive changes; readable replicas can serve some reads. This improves redundancy and may reduce primary read load. Asynchronous replication can lag, so recently written data may not appear on a replica yet. I monitor replication health and design failover rather than assuming adding replicas automatically provides it.

**Follow-up — Is replication a backup?**

No. Deletions or corruption can propagate; independently recoverable, tested backups are still required.

*References:* P0 · Documentation-based · [warm standby](https://www.postgresql.org/docs/current/warm-standby.html) · [replication](https://www.mongodb.com/docs/manual/replication/)

<a name="db108"></a>
### 22. What is a database backup and what does a restore prove?

**Interview answer**

A database backup captures data and necessary recovery information so it can be recovered if records or a server are lost. Logical backups represent database objects and rows; physical backups copy database storage in a supported consistent way. A restore test on an isolated target verifies that the data can actually be recovered within the expected time. For continuous recovery I also need the required transaction log history.

**Follow-up — Do successful backup jobs prove recoverability?**

No. Test restores, integrity checks and measured recovery duration are needed.

*References:* P0 · Documentation-based · [backup](https://www.postgresql.org/docs/current/backup.html) · [wal](https://www.postgresql.org/docs/current/wal.html)

<a name="db110"></a>
### 23. What is a database schema migration?

**Interview answer**

A schema migration is a controlled change to database objects such as tables, columns, indexes or constraints. It belongs in version-controlled release work with ownership, prechecks and a compatibility plan. For example, I would add a nullable column first, deploy compatible code, backfill in controlled batches and only later enforce or remove old fields. The exact locking and transaction behavior depends on the database and statement.

**Follow-up — Would you run migration from every application pod?**

No; normally one coordinated migration job or owner applies the change with a locking/version mechanism.

*References:* P0 · Documentation-based · [ddl alter](https://www.postgresql.org/docs/current/ddl-alter.html) · [ddl constraints](https://www.postgresql.org/docs/current/ddl-constraints.html)

**Intermediate**

<a name="db208"></a>
### 24. What is WAL and why does it matter?

**Interview answer**

Write-ahead logging records changes before affected data pages are permanently written. PostgreSQL uses WAL for crash recovery, streaming changes to physical replicas and continuous archive recovery. WAL consumption can grow during heavy writes or when an archive or replication dependency falls behind. I monitor generation, archive health and remaining storage; I would never manually delete WAL files to free disk.

**Follow-up — Does WAL alone recover any database from an empty server?**

No. Physical recovery needs a compatible base backup plus the required WAL sequence.

*References:* P1 · Documentation-based · [wal](https://www.postgresql.org/docs/current/wal.html) · [warm standby](https://www.postgresql.org/docs/current/warm-standby.html) · [backup](https://www.postgresql.org/docs/current/backup.html)

<a name="db209"></a>
### 25. What is replica lag and how does it affect an application?

**Interview answer**

Replica lag means a replica has not received or replayed all changes from the primary. With asynchronous replication, a user may update a record then read old data from a replica. I separate receive, write, flush and replay progress and compare the workload and resource bottlenecks. I route consistency-sensitive reads to an appropriate writer or consistency-aware path rather than hiding the problem with retries.

**Follow-up — Does replication lag of zero in a dashboard guarantee every read is fresh?**

No. Sample age, measurement type, new writes and routing decisions all matter.

*References:* P1 · Documentation-based · [warm standby](https://www.postgresql.org/docs/current/warm-standby.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html)

**Advanced**

<a name="db302"></a>
### 26. How would you plan safe database failover?

**Interview answer**

I first confirm a genuine primary failure and the replication state, then use the approved failover mechanism to pick a safe candidate. I ensure the old writer cannot accept competing writes, update routing and confirm applications reconnect. I verify authoritative writes, read correctness and the amount of possible lost data. I never promote an arbitrary replica just because its network responds. Failback is a separate planned operation.

**Follow-up — Why is fencing the old primary important?**

It prevents two independent writers from accepting conflicting data during a partition or recovery.

*References:* P1 · Documentation-based · [warm standby](https://www.postgresql.org/docs/current/warm-standby.html) · [replication](https://www.mongodb.com/docs/manual/replication/) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html)

<a name="db303"></a>
### 27. How do synchronous and asynchronous replication trade off consistency and performance?

**Interview answer**

Asynchronous replication lets a primary acknowledge work without waiting for a replica to confirm it, which can lower commit latency but permits data loss after failure. Synchronous replication waits for the configured acknowledgement level, reducing some loss risk at the cost of network latency and potentially blocked writes. I match the replication and acknowledgement settings to recovery objectives and verify actual failover behavior rather than promising zero loss.

**Follow-up — Does synchronous replication replace a disaster recovery plan?**

No; acknowledgement policy does not cover every disaster, logical deletion or backup requirement.

*References:* P1 · Documentation-based · [warm standby](https://www.postgresql.org/docs/current/warm-standby.html) · [replication](https://www.mongodb.com/docs/manual/replication/)

<a name="db304"></a>
### 28. How would you deploy a backward-compatible schema change?

**Interview answer**

I use an expand-and-contract approach. First add a compatible schema element, then release code that can handle both old and new structures. Backfill in monitored batches if needed, validate data and application behavior, and remove old structures only when old versions are gone. I assess DDL locks and runtime before rollout, and define the application rollback boundary separately from irreversible data changes.

**Follow-up — Can you roll back code after dropping a column it needs?**

Not safely; restoration or forward-compatible repair may be required, so delay destructive changes.

*References:* P1 · Documentation-based · [ddl alter](https://www.postgresql.org/docs/current/ddl-alter.html) · [ddl constraints](https://www.postgresql.org/docs/current/ddl-constraints.html) · [explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html)

## Quick revision

- [What differences between relational and NoSQL databases matter for DevOps operations?](#db102) · [What is a composite index and why does column order matter?](#db204)
- [What problem does a database connection pool solve?](#db101) · [How do you separate slow queries from pool exhaustion?](#db201) · [Why can a larger pool hurt throughput?](#db301)
- [How do you read an execution plan?](#db203) · [How do you diagnose a database with high CPU?](#db305)
- [What is database replication?](#db107) · [What is WAL and why does it matter?](#db208) · [How would you plan safe database failover?](#db302)

## References

Official technical references reviewed in this chapter.

- [pooling](https://node-postgres.com/features/pooling)
- [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html)
- [runtime config connection](https://www.postgresql.org/docs/current/runtime-config-connection.html)
- [CHAP_Troubleshooting](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Troubleshooting.html)
- [indexes](https://www.postgresql.org/docs/current/indexes.html)
- [using explain](https://www.postgresql.org/docs/current/using-explain.html)
- [sql explain](https://www.postgresql.org/docs/current/sql-explain.html)
- [explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html)
- [transaction iso](https://www.postgresql.org/docs/current/transaction-iso.html)
- [warm standby](https://www.postgresql.org/docs/current/warm-standby.html)
- [backup](https://www.postgresql.org/docs/current/backup.html)
- [ddl alter](https://www.postgresql.org/docs/current/ddl-alter.html)
- [ddl constraints](https://www.postgresql.org/docs/current/ddl-constraints.html)
- [routine vacuuming](https://www.postgresql.org/docs/current/routine-vacuuming.html)
- [functions admin](https://www.postgresql.org/docs/current/functions-admin.html)
- [libpq ssl](https://www.postgresql.org/docs/current/libpq-ssl.html)
- [best practices](https://www.mongodb.com/docs/manual/data-modeling/best-practices/)
- [replication](https://www.mongodb.com/docs/manual/replication/)
- [transactions](https://www.mongodb.com/docs/manual/core/transactions/)
- [innodb deadlocks](https://dev.mysql.com/doc/refman/8.4/en/innodb-deadlocks.html)
- [tutorial sql](https://www.postgresql.org/docs/current/tutorial-sql.html)
- [client authentication](https://www.postgresql.org/docs/current/client-authentication.html)
- [wal](https://www.postgresql.org/docs/current/wal.html)
- [view pg replication slots](https://www.postgresql.org/docs/current/view-pg-replication-slots.html)

[Home](../README.md) · [Concepts](databases.md) · [Scenarios and tricky](databases-scenarios-and-tricky.md) · [Debug](../cheatsheets/databases.md)
