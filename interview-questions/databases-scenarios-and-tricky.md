# Databases · 22 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/databases.md) · [Concepts](databases.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Connection and query investigation](#topic-1) · 10 questions · [Scenarios](#db401) / [Tricky questions](#db501)
- [2. Locking, transactions and migration](#topic-2) · 6 questions · [Scenarios](#db404) / [Tricky questions](#db504)
- [3. Replication, storage and recovery](#topic-3) · 6 questions · [Scenarios](#db406) / [Tricky questions](#db506)

<a name="topic-1"></a>
## 1. Connection and query investigation

**Scenarios**

<a name="db401"></a>
### 1. Requests time out waiting for a connection. What next?

**Situation and task**

An API starts timing out on connection checkout after a deployment.

**Action**

Check whether the failure is checkout, connect or statement timeout. Compare checked-out, available and pending pool clients with database sessions, wait events, oldest transactions and replica count. Review client release paths and recent changes. If a leak or slow transaction is confirmed, correct that cause and bound concurrency; coordinate with the database owner before terminating anything.

**Result to verify**

Checkout latency and API errors return to baseline; active sessions and transaction age normalize; representative writes complete correctly.

**Rollback boundary**

Restore previous pool or replica configuration only if evidence supports change as cause and rollback will not increase overload; stop any mitigation that reduces useful throughput.

**Follow-up — Why not increase max_connections immediately?**

It may increase resource use and hide contention or a leak.

**Prevent recurrence**

Aggregate connection budget, checkout alarms, release clients reliably and load-test autoscaling.

[Commands and interpretation](../cheatsheets/databases.md#case-db401)

*References:* P0 · Original scenario · [pooling](https://node-postgres.com/features/pooling) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [runtime config connection](https://www.postgresql.org/docs/current/runtime-config-connection.html) · [explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html) · [CHAP_Troubleshooting](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Troubleshooting.html)

<a name="db402"></a>
### 2. The API is slow but database CPU looks normal. How do you investigate?

**Situation and task**

A quote API latency rises from one sec to eight sec; CPU is 20%.

**Action**

Correlate request traces with pool wait, SQL duration and network timing. Inspect wait-event type, blocking sessions and I/O timing for the affected window. If long transactions are blocking writers, coordinate with the service owner to stop the confirmed offending work safely. If database activity is normal, follow the trace into external API or application code.

**Result to verify**

p95/p99 and error rates normalize for affected routes; verify database and dependency timing separately.

**Rollback boundary**

Revert a suspect compatible release or workload toggle with approval; do not blindly change server settings.

**Follow-up — Can idle CPU prove a network issue?**

No. Locks and slow I/O can also result in low CPU.

**Prevent recurrence**

Set separate checkout, statement and end-to-end metrics; bound transactions and instrument external calls.

[Commands and interpretation](../cheatsheets/databases.md#case-db402)

*References:* P0 · Original scenario · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html) · [using explain](https://www.postgresql.org/docs/current/using-explain.html) · [pooling](https://node-postgres.com/features/pooling) · [E105](../research/INTERVIEW-EXPERIENCES.md#e105)

<a name="db403"></a>
### 3. A query became slow after a schema or application release. What do you check?

**Situation and task**

A previously fast search query slows following deployment; no confirmed root cause.

**Action**

Compare exact query shape and execution before/after. Use an estimated plan for a representative parameter on an approved test target; compare data volume, selectivity, joins, index availability, statistics and locks. Use EXPLAIN ANALYZE only on a safe isolated workload because it executes the statement. Test a targeted fix, review migration lock impact and deploy gradually.

**Result to verify**

Check correct returned records and query latency, useful throughput and write overhead for representative request shapes.

**Rollback boundary**

Restore compatible application query behavior, not a destructive reverse migration; use forward fix if data/schema no longer support rollback.

**Follow-up — Is a sequential scan always bad?**

No. It may be the cheapest plan for many rows or a small table.

**Prevent recurrence**

Record plan baselines, performance budgets and migration review.

[Commands and interpretation](../cheatsheets/databases.md#case-db403)

*References:* P0 · Original scenario · [using explain](https://www.postgresql.org/docs/current/using-explain.html) · [sql explain](https://www.postgresql.org/docs/current/sql-explain.html) · [indexes](https://www.postgresql.org/docs/current/indexes.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [ddl alter](https://www.postgresql.org/docs/current/ddl-alter.html)

<a name="db405"></a>
### 4. Application pods cannot connect to the database after a release. What would you check?

**Situation and task**

New pods report connection failures; old pods may work.

**Action**

Compare affected pods with last known good network path, endpoint DNS resolution, target port, TLS trust, application role, database name, secrets version and pool settings. Separate refused connections, timeouts and authentication failures. Test from the affected network using a least-privileged approved identity; do not expose credential values. Roll back the specific compatible configuration or application image if evidence supports it.

**Result to verify**

New pods connect with verified TLS and allowed role; readiness and representative reads/writes succeed; old credentials are not exposed.

**Rollback boundary**

Restore last usable secret reference or config and reconnect only with security approval; never restore a revoked secret.

**Follow-up — If port 5432 is reachable, is authentication working?**

No. TCP success does not prove TLS, auth, permissions or the intended database.

**Prevent recurrence**

Configuration checks, environment-specific secrets, staged rollout and connection smoke tests.

[Commands and interpretation](../cheatsheets/databases.md#case-db405)

*References:* P0 · Original scenario · [runtime config connection](https://www.postgresql.org/docs/current/runtime-config-connection.html) · [client authentication](https://www.postgresql.org/docs/current/client-authentication.html) · [libpq ssl](https://www.postgresql.org/docs/current/libpq-ssl.html) · [pooling](https://node-postgres.com/features/pooling) · [E104](../research/INTERVIEW-EXPERIENCES.md#e104)

<a name="db411"></a>
### 5. A release doubles database connections even though traffic is flat. What do you check?

**Situation and task**

Connections jump from 45 to 90 during a rolling deployment.

**Action**

Review replica and process counts including old/new rollout overlap. Compare configured per-process pool sizes, connection creation metrics and checkout/release behavior. Check other clients and sessions, then cap aggregate demand using a safe rollout or proven pool rollback. Never assume all sessions are safe to disconnect.

**Result to verify**

Connection count stays within budget during rollout; checkout latency and API throughput maintain baseline.

**Rollback boundary**

Restore previous compatible rollout or pool config only with known capacity, validate before proceeding with further replicas.

**Follow-up — Could a pool have more than one connection per pod?**

Yes. It is per pool/process, and multiple pools/processes may exist in one pod.

**Prevent recurrence**

Budget for autoscaling and rollout surge; test connection usage and alert on remaining useful capacity.

[Commands and interpretation](../cheatsheets/databases.md#case-db411)

*References:* P0 · Original scenario · [pooling](https://node-postgres.com/features/pooling) · [runtime config connection](https://www.postgresql.org/docs/current/runtime-config-connection.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html)

**Tricky questions**

<a name="db501"></a>
### 6. Does idle always mean harmless?

**Interview answer**

No. An ordinary idle connection may consume a connection slot; an idle-in-transaction session also has an open transaction and can retain locks or a snapshot. I check state, transaction age and owner rather than inferring from CPU. For a connection incident, blindly terminating idle sessions can disrupt work or trigger reconnection storms.

**Follow-up — What is the difference between idle and idle in transaction?**

Idle waits for a command outside a transaction; idle in transaction waits with an open transaction.

*References:* P1 · Documentation-based · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html) · [routine vacuuming](https://www.postgresql.org/docs/current/routine-vacuuming.html)

<a name="db502"></a>
### 7. Does adding more application replicas always improve database performance?

**Interview answer**

No. Extra replicas may multiply connections and concurrent queries against the same database. I calculate a shared connection budget and compare useful throughput and latency before scaling. If the database is already saturated, more app replicas can make the outage worse.

**Follow-up — What about rolling deployments?**

Include overlap from old and new replicas as well as autoscaling maximums.

*References:* P1 · Documentation-based · [pooling](https://node-postgres.com/features/pooling) · [runtime config connection](https://www.postgresql.org/docs/current/runtime-config-connection.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html)

<a name="db503"></a>
### 8. Does EXPLAIN ANALYZE only estimate a query?

**Interview answer**

No. EXPLAIN without ANALYZE estimates a plan. ANALYZE executes the statement to measure actual behavior and can perform writes or expensive reads. Even rolling back is not a universal guarantee against external side effects. I use it on an isolated representative test system.

**Follow-up — Can a SELECT be expensive?**

Yes, and user-defined functions may have side effects; read syntax is not a blanket safety guarantee.

*References:* P1 · Documentation-based · [sql explain](https://www.postgresql.org/docs/current/sql-explain.html) · [using explain](https://www.postgresql.org/docs/current/using-explain.html)

<a name="db505"></a>
### 9. Is every index useful?

**Interview answer**

No. An index creates overhead for storage and writes. A duplicate or rarely useful index can make maintenance more expensive, and the planner may prefer another access method. I evaluate actual queries and index usage over representative windows before proposing an approved index change.

**Follow-up — Can an apparently unused index be important?**

Yes. Rare critical queries or constraints may depend on it; statistics alone do not justify dropping it.

*References:* P1 · Documentation-based · [indexes](https://www.postgresql.org/docs/current/indexes.html) · [using explain](https://www.postgresql.org/docs/current/using-explain.html)

<a name="db508"></a>
### 10. Is a successful ping enough to prove database connectivity?

**Interview answer**

No. Ping checks an ICMP path if supported, not the correct database port or authentication. I check DNS, network routing, transport, TLS identity, database authentication and a permitted representative query from the application network. A server can respond to ping while rejecting all database logins.

**Follow-up — Does successful SELECT 1 prove full application access?**

No. It establishes a connection and minimal query capability, not permissions on required objects.

*References:* P1 · Documentation-based · [runtime config connection](https://www.postgresql.org/docs/current/runtime-config-connection.html) · [client authentication](https://www.postgresql.org/docs/current/client-authentication.html) · [libpq ssl](https://www.postgresql.org/docs/current/libpq-ssl.html)

<a name="topic-2"></a>
## 2. Locking, transactions and migration

**Scenarios**

<a name="db404"></a>
### 11. A transaction is blocked. How do you locate the blocker?

**Situation and task**

Writes to a table stop completing while other queries work.

**Action**

Inspect waiting and blocking session IDs, transaction age and state. Correlate them with application identity and exact incident window. Contact the owning team to complete or roll back the offending transaction through the approved process. Do not kill a session simply because it is old; review possible rollback impact and data correctness.

**Result to verify**

Lock wait duration and queue size fall, writes finish correctly, no duplicate downstream side effects.

**Rollback boundary**

If a paused worker is not the cause, restore it gradually. If a transaction was terminated by the owner, confirm database rollback and reconcile external side effects.

**Follow-up — Does pg_blocking_pids require executing a blocked statement?**

No, it inspects blocking relationships for an existing process ID.

**Prevent recurrence**

Short transactions, consistent lock ordering, timeouts appropriate to the workload, clear ownership.

[Commands and interpretation](../cheatsheets/databases.md#case-db404)

*References:* P0 · Original scenario · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html) · [functions admin](https://www.postgresql.org/docs/current/functions-admin.html) · [transaction iso](https://www.postgresql.org/docs/current/transaction-iso.html)

<a name="db408"></a>
### 12. How would you handle a production migration that is waiting on a lock?

**Situation and task**

An approved schema migration has not completed and new requests begin to queue.

**Action**

Confirm its statement, lock conflicts, migration owner and user impact. Check that the old application is compatible with current schema. Coordinate with migration and database owners to cancel or defer only if safe, accounting for database-specific transactional DDL and any partial data changes. Replan for lower traffic or a less blocking migration method.

**Result to verify**

Queue falls and old/new compatible application requests complete with correct data; schema version is known.

**Rollback boundary**

Stop or roll back only according to the migration plan, and use forward repair for non-reversible data changes.

**Follow-up — What if DDL is transactional in PostgreSQL?**

Many statements are, but not all operations support transaction blocks; review exact command and rollback cost.

**Prevent recurrence**

Estimate locks in staging, apply lock timeout where appropriate, version migrations and use expand-and-contract.

[Commands and interpretation](../cheatsheets/databases.md#case-db408)

*References:* P0 · Original scenario · [ddl alter](https://www.postgresql.org/docs/current/ddl-alter.html) · [explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [functions admin](https://www.postgresql.org/docs/current/functions-admin.html)

<a name="db412"></a>
### 13. Database deadlocks increase after introducing parallel workers. How do you respond?

**Situation and task**

Order processing shows deadlock victim errors after a worker concurrency increase.

**Action**

Identify the affected transaction patterns and lock sequence in restricted, approved evidence. Confirm deadlock rather than simple wait. Reduce worker concurrency if supported by evidence and use consistent row acquisition order, shorter transactions and bounded retry from the transaction boundary. Preserve idempotency for irreversible external actions.

**Result to verify**

Deadlock errors return to acceptable baseline and queue lag, throughput and duplicate-side-effect tests remain healthy.

**Rollback boundary**

Restore the previous worker count or compatible code while maintaining queue processing and transaction correctness.

**Follow-up — Should every error be retried as a deadlock?**

No. Use the exact transient error classification and ensure the whole unit of work is retry-safe.

**Prevent recurrence**

Concurrency tests, consistent lock order and retry policies.

[Commands and interpretation](../cheatsheets/databases.md#case-db412)

*References:* P0 · Original scenario · [explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html) · [transaction iso](https://www.postgresql.org/docs/current/transaction-iso.html) · [innodb deadlocks](https://dev.mysql.com/doc/refman/8.4/en/innodb-deadlocks.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html)

**Tricky questions**

<a name="db504"></a>
### 14. Do all NoSQL deployments have the same consistency and failover behavior?

**Interview answer**

No. Consistency and failover behavior depend on database engine, replication topology and read/write configuration. During an incident I verify which node serves reads, whether replicas are lagging and what the configured acknowledgement or consistency contract promises. I avoid assuming stale data is always expected or always a defect; compare with business and recovery requirements.

**Follow-up — How would you validate recovery?**

Use an authorized representative read/write path and compare replica health and expected consistency behavior.

*References:* P1 · Documentation-based · [best practices](https://www.mongodb.com/docs/manual/data-modeling/best-practices/) · [replication](https://www.mongodb.com/docs/manual/replication/) · [transactions](https://www.mongodb.com/docs/manual/core/transactions/)

<a name="db507"></a>
### 15. Can you always roll back a deployment by restoring the previous app image?

**Interview answer**

No. A schema migration may have dropped or reinterpreted data required by the old code. I check whether the old version remains compatible with current schema and data. Expand-and-contract migrations deliberately preserve compatibility during rollout; destructive changes happen separately.

**Follow-up — Should a reverse migration be automatic?**

Only when explicitly designed, tested and approved for the exact data change; irreversible changes need a different plan.

*References:* P1 · Documentation-based · [ddl alter](https://www.postgresql.org/docs/current/ddl-alter.html) · [ddl constraints](https://www.postgresql.org/docs/current/ddl-constraints.html)

<a name="db510"></a>
### 16. Can you always retry a timed-out write safely?

**Interview answer**

No. A timeout may leave the client uncertain whether the transaction committed. A blind retry can duplicate a payment or other side effect even if the first response was lost. I use a transaction or business idempotency key, check the authoritative state and retry only according to the client protocol and transaction design.

**Follow-up — Does an HTTP timeout prove rollback?**

No. The server may still have completed the work.

*References:* P1 · Documentation-based · [transaction iso](https://www.postgresql.org/docs/current/transaction-iso.html) · [ddl constraints](https://www.postgresql.org/docs/current/ddl-constraints.html) · [explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html)

<a name="topic-3"></a>
## 3. Replication, storage and recovery

**Scenarios**

<a name="db406"></a>
### 17. The application reads stale data after a successful update. What do you do?

**Situation and task**

A user updates a record then immediately reads the old value from another request.

**Action**

Confirm update really committed and review request routing and caches. Compare primary and replica positions, lag metrics and read preference. If the stale read comes from an asynchronous replica, route consistency-sensitive reads to the primary or use the application’s designed consistency mechanism. Diagnose lag with workload and replica resources.

**Result to verify**

Affected workflow observes expected committed state and error/latency metrics remain within target.

**Rollback boundary**

Revert routing changes if primary saturates, using compatible traffic controls; do not disable replication blindly.

**Follow-up — Does a healthy replica mean fresh data?**

No; healthy asynchronous replication may still lag.

**Prevent recurrence**

Document read-after-write needs and lag thresholds; keep fallback capacity.

[Commands and interpretation](../cheatsheets/databases.md#case-db406)

*References:* P0 · Original scenario · [warm standby](https://www.postgresql.org/docs/current/warm-standby.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [replication](https://www.mongodb.com/docs/manual/replication/)

<a name="db407"></a>
### 18. Disk usage on a database server is rising quickly. What do you investigate?

**Situation and task**

Database storage approaches exhaustion; writes may fail.

**Action**

Escalate imminent exhaustion and identify the growing component: database tables/indexes, WAL, logs, temp files, replication slots or archive backlog. Check long transactions, write rate and storage trends. Coordinate capacity extension or safe reduction of proven workload with the database owner. Never manually delete database files or WAL; do not blindly run VACUUM FULL.

**Result to verify**

Measure safe storage runway, healthy writes, archive and replication progress and data integrity.

**Rollback boundary**

Stop unhelpful workload changes and restore business traffic gradually after headroom is stable; no manual removal of recovery files.

**Follow-up — Does normal VACUUM necessarily free filesystem space?**

No. It typically makes space reusable within the table.

**Prevent recurrence**

Growth forecast, capacity thresholds, maintenance and backup/archive health checks.

[Commands and interpretation](../cheatsheets/databases.md#case-db407)

*References:* P0 · Original scenario · [wal](https://www.postgresql.org/docs/current/wal.html) · [routine vacuuming](https://www.postgresql.org/docs/current/routine-vacuuming.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [view pg replication slots](https://www.postgresql.org/docs/current/view-pg-replication-slots.html) · [backup](https://www.postgresql.org/docs/current/backup.html) · [E104](../research/INTERVIEW-EXPERIENCES.md#e104)

<a name="db409"></a>
### 19. The primary database fails during business traffic. How do you respond?

**Situation and task**

Applications fail writes; monitoring reports a possible primary outage.

**Action**

Confirm customer impact, primary reachability and failover manager status. Compare replicas and replication progress, validate an eligible candidate with the database owner and fence the old writer. Execute only approved failover, then validate endpoint routing and app reconnection. Establish possible data loss and reconcile confirmed ambiguous transactions.

**Result to verify**

Exactly one valid writer, correct synthetic writes and reads, bounded latency, known data-loss window and recovery time.

**Rollback boundary**

Do not automatically switch back to the former primary. Preserve evidence and plan controlled failback after consistency is understood.

**Follow-up — What if an API timed out before seeing commit response?**

Transaction outcome may be ambiguous; reconcile idempotency or business transaction IDs before retrying.

**Prevent recurrence**

Regular failover drills, monitoring, documented routing and fencing.

[Commands and interpretation](../cheatsheets/databases.md#case-db409)

*References:* P0 · Original scenario · [warm standby](https://www.postgresql.org/docs/current/warm-standby.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [replication](https://www.mongodb.com/docs/manual/replication/) · [E104](../research/INTERVIEW-EXPERIENCES.md#e104)

<a name="db410"></a>
### 20. A backup job succeeded but a restore test failed. What next?

**Situation and task**

A restore into an isolated environment fails or recovered data is incomplete.

**Action**

Capture precise restore error and backup identifiers. Check declared compatibility, permissions, encryption keys, artifact completeness, required WAL history or logical backup scope. Do not overwrite production trying to fix a failed test. Work with owner to establish a known good recovery chain, then rerun an isolated restore and verify data and dependency compatibility.

**Result to verify**

Successful isolated restore, integrity and representative read validation, measured recovery point and time against targets.

**Rollback boundary**

Retain failing artifacts and previous usable backups; revert only the faulty backup job configuration safely.

**Follow-up — Can a replica be used instead of this restore test?**

No. It may contain the same logical error and does not prove the backup is recoverable.

**Prevent recurrence**

Periodic restore drills, retention and key checks, backup format and dependency documentation.

[Commands and interpretation](../cheatsheets/databases.md#case-db410)

*References:* P0 · Original scenario · [backup](https://www.postgresql.org/docs/current/backup.html) · [wal](https://www.postgresql.org/docs/current/wal.html) · [warm standby](https://www.postgresql.org/docs/current/warm-standby.html)

**Tricky questions**

<a name="db506"></a>
### 21. If a read replica is available, can it replace backups?

**Interview answer**

No. Replication is a data availability mechanism, not an independent time-based recovery mechanism. A bad deployment that deletes records can propagate its changes to healthy replicas. I use independently retained recoverable copies and test restores.

**Follow-up — What about delayed replicas?**

They may help recover from certain mistakes, but still do not replace independently tested backups.

*References:* P1 · Documentation-based · [warm standby](https://www.postgresql.org/docs/current/warm-standby.html) · [backup](https://www.postgresql.org/docs/current/backup.html)

<a name="db509"></a>
### 22. Can you delete transaction logs to fix a full database disk?

**Interview answer**

No. Transaction logs may be essential for crash recovery, backups and replicas. Deleting them manually can leave a database unrecoverable. I identify why retention or generation is rising, work with the database owner and use supported recovery, archiving or capacity actions with a verified plan.

**Follow-up — Can a replication slot contribute to WAL retention?**

Yes. An inactive or lagging consumer can retain WAL; verify its purpose before any approved action.

*References:* P1 · Documentation-based · [wal](https://www.postgresql.org/docs/current/wal.html) · [backup](https://www.postgresql.org/docs/current/backup.html) · [view pg replication slots](https://www.postgresql.org/docs/current/view-pg-replication-slots.html) · [warm standby](https://www.postgresql.org/docs/current/warm-standby.html)

## Labs

Run `python3 tools/check_database_fixtures.py` locally. Python standard library, in-memory SQLite only, no database service, credentials, network or filesystem data.

### Lab 1 — Connection budget
Calculate remaining connection capacity with server limit 100, 15 administration reserve and 10 other-client connections. Compare 10 replicas with 12 replicas during deployment; determine maximum per-replica cap at 20 replicas.
**Acceptance criteria:** budget 75; 10 × 7 = 70 fits; surge 12 × 7 = 84 does not; 20 replicas permit at most 3 each (4 assertions).

### Lab 2 — Plan comparison on synthetic data
Predict why a selective lookup without an index may scan the table, then inspect before/after SQLite query plans. Explain added write overhead and check unchanged results.
**Acceptance criteria:** before plan identifies a scan, after plan uses idx_customer, customer 1 still has 100 quotes (3 assertions). SQLite plan format is not PostgreSQL EXPLAIN output.

### Lab 3 — Transaction rollback and referential integrity
Change one fictional quote amount inside a transaction, then roll back; attempt an insert pointing to a nonexistent customer.
**Acceptance criteria:** uncommitted new value is visible within the current transaction, rollback restores 101, foreign-key enforcement rejects invalid customer (3 assertions).

### Lab 4 — Backward-compatible expansion
Add a nullable currency field; verify the explicitly projected old query still works; check the new field before and after a synthetic backfill.
**Acceptance criteria:** old query returns same ID and amount, new field starts null, synthetic backfill fills all 100 rows and no nulls remain (4 assertions). This is SQLite fixture behavior, not a claim about PostgreSQL DDL locking or production migration safety.

[Home](../README.md) · [Concepts](databases.md) · [Scenarios and tricky](databases-scenarios-and-tricky.md) · [Debug](../cheatsheets/databases.md)
