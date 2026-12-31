# Databases · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/databases.md) · [Scenarios](../interview-questions/databases-scenarios-and-tricky.md) · [Safety guide](README.md)

Probes are PostgreSQL diagnostic illustrations, printed locally rather than executed, not universal SQL. Confirm engine version, view columns, approved database and role, permissions, environment and query cost before running diagnostics; use a read-only identity. Some monitoring views expose sensitive query or identity data; avoid collecting private query text, credentials and customer records. Never terminate sessions, alter indexes, fail over, delete WAL or restore over live data without explicit change approval, dependency ownership and verified recovery plan.

## Find the symptom

- [Requests time out waiting for a connection. What next?](#case-db401)
- [The API is slow but database CPU looks normal. How do you investigate?](#case-db402)
- [A query became slow after a schema or application release. What do you check?](#case-db403)
- [A transaction is blocked. How do you locate the blocker?](#case-db404)
- [Application pods cannot connect to the database after a release. What would you check?](#case-db405)
- [The application reads stale data after a successful update. What do you do?](#case-db406)
- [Disk usage on a database server is rising quickly. What do you investigate?](#case-db407)
- [How would you handle a production migration that is waiting on a lock?](#case-db408)
- [The primary database fails during business traffic. How do you respond?](#case-db409)
- [A backup job succeeded but a restore test failed. What next?](#case-db410)
- [A release doubles database connections even though traffic is flat. What do you check?](#case-db411)
- [Database deadlocks increase after introducing parallel workers. How do you respond?](#case-db412)

## Case DB401

[DB401 · Requests time out waiting for a connection. What next?](../interview-questions/databases-scenarios-and-tricky.md#db401)

**Scope** — An API starts timing out on connection checkout after a deployment.

**R/P · Evidence and commands** — Illustrative SQL (not executed; authorized read-only PostgreSQL context): SELECT state, count(*) FROM pg_stat_activity GROUP BY state;

**Interpret** — PostgreSQL example. Count state groups and compare with app checkout metrics and reserved connection budget; permissions limit session visibility. Idle sessions are not necessarily available to your process.

**Mitigate · C** — Check whether the failure is checkout, connect or statement timeout. Compare checked-out, available and pending pool clients with database sessions, wait events, oldest transactions and replica count. Review client release paths and recent changes. If a leak or slow transaction is confirmed, correct that cause and bound concurrency; coordinate with the database owner before terminating anything.

**Rollback** — Restore previous pool or replica configuration only if evidence supports change as cause and rollback will not increase overload; stop any mitigation that reduces useful throughput.

**Verify** — Checkout latency and API errors return to baseline; active sessions and transaction age normalize; representative writes complete correctly.

**Prevent** — Aggregate connection budget, checkout alarms, release clients reliably and load-test autoscaling.

[pooling](https://node-postgres.com/features/pooling) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [runtime config connection](https://www.postgresql.org/docs/current/runtime-config-connection.html) · [explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html) · [CHAP_Troubleshooting](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Troubleshooting.html)

## Case DB402

[DB402 · The API is slow but database CPU looks normal. How do you investigate?](../interview-questions/databases-scenarios-and-tricky.md#db402)

**Scope** — A quote API latency rises from one sec to eight sec; CPU is 20%.

**R/P · Evidence and commands** — Illustrative SQL (not executed; authorized read-only PostgreSQL context): SELECT wait_event_type, wait_event, count(*) FROM pg_stat_activity WHERE state = 'active' GROUP BY 1,2;

**Interpret** — Wait event is a point-in-time observation. Check trends and distinguish Lock, IO and other wait categories from CPU-running sessions.

**Mitigate · C** — Correlate request traces with pool wait, SQL duration and network timing. Inspect wait-event type, blocking sessions and I/O timing for the affected window. If long transactions are blocking writers, coordinate with the service owner to stop the confirmed offending work safely. If database activity is normal, follow the trace into external API or application code.

**Rollback** — Revert a suspect compatible release or workload toggle with approval; do not blindly change server settings.

**Verify** — p95/p99 and error rates normalize for affected routes; verify database and dependency timing separately.

**Prevent** — Set separate checkout, statement and end-to-end metrics; bound transactions and instrument external calls.

[monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html) · [using explain](https://www.postgresql.org/docs/current/using-explain.html) · [pooling](https://node-postgres.com/features/pooling)

## Case DB403

[DB403 · A query became slow after a schema or application release. What do you check?](../interview-questions/databases-scenarios-and-tricky.md#db403)

**Scope** — A previously fast search query slows following deployment; no confirmed root cause.

**R/P · Evidence and commands** — Illustrative SQL (not executed; authorized read-only PostgreSQL context): EXPLAIN SELECT quote_id FROM demo_quotes WHERE customer_id = 42;

**Interpret** — Fictional fixture name, use in an isolated approved PostgreSQL test database. Estimated cost is not milliseconds; compare access method and estimated rows.

**Mitigate · C** — Compare exact query shape and execution before/after. Use an estimated plan for a representative parameter on an approved test target; compare data volume, selectivity, joins, index availability, statistics and locks. Use EXPLAIN ANALYZE only on a safe isolated workload because it executes the statement. Test a targeted fix, review migration lock impact and deploy gradually.

**Rollback** — Restore compatible application query behavior, not a destructive reverse migration; use forward fix if data/schema no longer support rollback.

**Verify** — Check correct returned records and query latency, useful throughput and write overhead for representative request shapes.

**Prevent** — Record plan baselines, performance budgets and migration review.

[using explain](https://www.postgresql.org/docs/current/using-explain.html) · [sql explain](https://www.postgresql.org/docs/current/sql-explain.html) · [indexes](https://www.postgresql.org/docs/current/indexes.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [ddl alter](https://www.postgresql.org/docs/current/ddl-alter.html)

## Case DB404

[DB404 · A transaction is blocked. How do you locate the blocker?](../interview-questions/databases-scenarios-and-tricky.md#db404)

**Scope** — Writes to a table stop completing while other queries work.

**R/P · Evidence and commands** — Illustrative SQL (not executed; authorized read-only PostgreSQL context): SELECT pid, state, now() - xact_start AS tx_age, pg_blocking_pids(pid) AS blockers FROM pg_stat_activity WHERE cardinality(pg_blocking_pids(pid)) > 0;

**Interpret** — Restrict this to authorized diagnostic use; visibility and sampling vary. Repeated high-frequency calls add overhead.

**Mitigate · C** — Inspect waiting and blocking session IDs, transaction age and state. Correlate them with application identity and exact incident window. Contact the owning team to complete or roll back the offending transaction through the approved process. Do not kill a session simply because it is old; review possible rollback impact and data correctness.

**Rollback** — If a paused worker is not the cause, restore it gradually. If a transaction was terminated by the owner, confirm database rollback and reconcile external side effects.

**Verify** — Lock wait duration and queue size fall, writes finish correctly, no duplicate downstream side effects.

**Prevent** — Short transactions, consistent lock ordering, timeouts appropriate to the workload, clear ownership.

[monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html) · [functions admin](https://www.postgresql.org/docs/current/functions-admin.html) · [transaction iso](https://www.postgresql.org/docs/current/transaction-iso.html)

## Case DB405

[DB405 · Application pods cannot connect to the database after a release. What would you check?](../interview-questions/databases-scenarios-and-tricky.md#db405)

**Scope** — New pods report connection failures; old pods may work.

**R/P · Evidence and commands** — Illustrative SQL (not executed; authorized read-only PostgreSQL context): SELECT current_database(), current_user, inet_server_port();

**Interpret** — Run only after successful authorized connection; confirms database/session identity and server port, not complete permissions or TLS identity.

**Mitigate · C** — Compare affected pods with last known good network path, endpoint DNS resolution, target port, TLS trust, application role, database name, secrets version and pool settings. Separate refused connections, timeouts and authentication failures. Test from the affected network using a least-privileged approved identity; do not expose credential values. Roll back the specific compatible configuration or application image if evidence supports it.

**Rollback** — Restore last usable secret reference or config and reconnect only with security approval; never restore a revoked secret.

**Verify** — New pods connect with verified TLS and allowed role; readiness and representative reads/writes succeed; old credentials are not exposed.

**Prevent** — Configuration checks, environment-specific secrets, staged rollout and connection smoke tests.

[runtime config connection](https://www.postgresql.org/docs/current/runtime-config-connection.html) · [client authentication](https://www.postgresql.org/docs/current/client-authentication.html) · [libpq ssl](https://www.postgresql.org/docs/current/libpq-ssl.html) · [pooling](https://node-postgres.com/features/pooling)

## Case DB406

[DB406 · The application reads stale data after a successful update. What do you do?](../interview-questions/databases-scenarios-and-tricky.md#db406)

**Scope** — A user updates a record then immediately reads the old value from another request.

**R/P · Evidence and commands** — Illustrative SQL (not executed; authorized read-only PostgreSQL context): SELECT application_name, state, sync_state, sent_lsn, write_lsn, flush_lsn, replay_lsn FROM pg_stat_replication;

**Interpret** — Primary-side PostgreSQL view; compare LSN progress over time and avoid treating a one-off snapshot as complete lag evidence.

**Mitigate · C** — Confirm update really committed and review request routing and caches. Compare primary and replica positions, lag metrics and read preference. If the stale read comes from an asynchronous replica, route consistency-sensitive reads to the primary or use the application’s designed consistency mechanism. Diagnose lag with workload and replica resources.

**Rollback** — Revert routing changes if primary saturates, using compatible traffic controls; do not disable replication blindly.

**Verify** — Affected workflow observes expected committed state and error/latency metrics remain within target.

**Prevent** — Document read-after-write needs and lag thresholds; keep fallback capacity.

[warm standby](https://www.postgresql.org/docs/current/warm-standby.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [replication](https://www.mongodb.com/docs/manual/replication/)

## Case DB407

[DB407 · Disk usage on a database server is rising quickly. What do you investigate?](../interview-questions/databases-scenarios-and-tricky.md#db407)

**Scope** — Database storage approaches exhaustion; writes may fail.

**R/P · Evidence and commands** — Illustrative SQL (not executed; authorized read-only PostgreSQL context): SELECT slot_name, slot_type, active, restart_lsn FROM pg_replication_slots;

**Interpret** — PostgreSQL slot information can expose retention relationships; compare WAL generation and restart positions. Slots must not be dropped without understanding consumers.

**Mitigate · C** — Escalate imminent exhaustion and identify the growing component: database tables/indexes, WAL, logs, temp files, replication slots or archive backlog. Check long transactions, write rate and storage trends. Coordinate capacity extension or safe reduction of proven workload with the database owner. Never manually delete database files or WAL; do not blindly run VACUUM FULL.

**Rollback** — Stop unhelpful workload changes and restore business traffic gradually after headroom is stable; no manual removal of recovery files.

**Verify** — Measure safe storage runway, healthy writes, archive and replication progress and data integrity.

**Prevent** — Growth forecast, capacity thresholds, maintenance and backup/archive health checks.

[wal](https://www.postgresql.org/docs/current/wal.html) · [routine vacuuming](https://www.postgresql.org/docs/current/routine-vacuuming.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [view pg replication slots](https://www.postgresql.org/docs/current/view-pg-replication-slots.html) · [backup](https://www.postgresql.org/docs/current/backup.html)

## Case DB408

[DB408 · How would you handle a production migration that is waiting on a lock?](../interview-questions/databases-scenarios-and-tricky.md#db408)

**Scope** — An approved schema migration has not completed and new requests begin to queue.

**R/P · Evidence and commands** — Illustrative SQL (not executed; authorized read-only PostgreSQL context): SELECT pid, state, wait_event_type, wait_event, now() - xact_start AS tx_age FROM pg_stat_activity WHERE xact_start IS NOT NULL ORDER BY xact_start LIMIT 20;

**Interpret** — Shows transaction age and wait evidence, not which statement is safe to cancel. Do not expose query text or automatically terminate sessions.

**Mitigate · C** — Confirm its statement, lock conflicts, migration owner and user impact. Check that the old application is compatible with current schema. Coordinate with migration and database owners to cancel or defer only if safe, accounting for database-specific transactional DDL and any partial data changes. Replan for lower traffic or a less blocking migration method.

**Rollback** — Stop or roll back only according to the migration plan, and use forward repair for non-reversible data changes.

**Verify** — Queue falls and old/new compatible application requests complete with correct data; schema version is known.

**Prevent** — Estimate locks in staging, apply lock timeout where appropriate, version migrations and use expand-and-contract.

[ddl alter](https://www.postgresql.org/docs/current/ddl-alter.html) · [explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [functions admin](https://www.postgresql.org/docs/current/functions-admin.html)

## Case DB409

[DB409 · The primary database fails during business traffic. How do you respond?](../interview-questions/databases-scenarios-and-tricky.md#db409)

**Scope** — Applications fail writes; monitoring reports a possible primary outage.

**R/P · Evidence and commands** — Illustrative SQL (not executed; authorized read-only PostgreSQL context): SELECT pg_is_in_recovery();

**Interpret** — PostgreSQL reports recovery state for the connected instance; this is not alone sufficient evidence of safe failover or fencing.

**Mitigate · C** — Confirm customer impact, primary reachability and failover manager status. Compare replicas and replication progress, validate an eligible candidate with the database owner and fence the old writer. Execute only approved failover, then validate endpoint routing and app reconnection. Establish possible data loss and reconcile confirmed ambiguous transactions.

**Rollback** — Do not automatically switch back to the former primary. Preserve evidence and plan controlled failback after consistency is understood.

**Verify** — Exactly one valid writer, correct synthetic writes and reads, bounded latency, known data-loss window and recovery time.

**Prevent** — Regular failover drills, monitoring, documented routing and fencing.

[warm standby](https://www.postgresql.org/docs/current/warm-standby.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [replication](https://www.mongodb.com/docs/manual/replication/)

## Case DB410

[DB410 · A backup job succeeded but a restore test failed. What next?](../interview-questions/databases-scenarios-and-tricky.md#db410)

**Scope** — A restore into an isolated environment fails or recovered data is incomplete.

**R/P · Evidence and commands** — Illustrative SQL (not executed; authorized read-only PostgreSQL context): SELECT current_database(), pg_is_in_recovery();

**Interpret** — Only an identity/state check on an isolated restored instance, not proof of data completeness. Add expected fixture row and integrity checks.

**Mitigate · C** — Capture precise restore error and backup identifiers. Check declared compatibility, permissions, encryption keys, artifact completeness, required WAL history or logical backup scope. Do not overwrite production trying to fix a failed test. Work with owner to establish a known good recovery chain, then rerun an isolated restore and verify data and dependency compatibility.

**Rollback** — Retain failing artifacts and previous usable backups; revert only the faulty backup job configuration safely.

**Verify** — Successful isolated restore, integrity and representative read validation, measured recovery point and time against targets.

**Prevent** — Periodic restore drills, retention and key checks, backup format and dependency documentation.

[backup](https://www.postgresql.org/docs/current/backup.html) · [wal](https://www.postgresql.org/docs/current/wal.html) · [warm standby](https://www.postgresql.org/docs/current/warm-standby.html)

## Case DB411

[DB411 · A release doubles database connections even though traffic is flat. What do you check?](../interview-questions/databases-scenarios-and-tricky.md#db411)

**Scope** — Connections jump from 45 to 90 during a rolling deployment.

**R/P · Evidence and commands** — Illustrative SQL (not executed; authorized read-only PostgreSQL context): SELECT application_name, state, count(*) FROM pg_stat_activity GROUP BY application_name, state ORDER BY count(*) DESC;

**Interpret** — Application name may be missing or reused. Correlate with deployment identity and pool metrics; count includes states not equal to ongoing queries.

**Mitigate · C** — Review replica and process counts including old/new rollout overlap. Compare configured per-process pool sizes, connection creation metrics and checkout/release behavior. Check other clients and sessions, then cap aggregate demand using a safe rollout or proven pool rollback. Never assume all sessions are safe to disconnect.

**Rollback** — Restore previous compatible rollout or pool config only with known capacity, validate before proceeding with further replicas.

**Verify** — Connection count stays within budget during rollout; checkout latency and API throughput maintain baseline.

**Prevent** — Budget for autoscaling and rollout surge; test connection usage and alert on remaining useful capacity.

[pooling](https://node-postgres.com/features/pooling) · [runtime config connection](https://www.postgresql.org/docs/current/runtime-config-connection.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html)

## Case DB412

[DB412 · Database deadlocks increase after introducing parallel workers. How do you respond?](../interview-questions/databases-scenarios-and-tricky.md#db412)

**Scope** — Order processing shows deadlock victim errors after a worker concurrency increase.

**R/P · Evidence and commands** — Illustrative SQL (not executed; authorized read-only PostgreSQL context): SELECT datname, deadlocks FROM pg_stat_database;

**Interpret** — PostgreSQL cumulative deadlock count; compare deltas over aligned periods and account for statistics reset.

**Mitigate · C** — Identify the affected transaction patterns and lock sequence in restricted, approved evidence. Confirm deadlock rather than simple wait. Reduce worker concurrency if supported by evidence and use consistent row acquisition order, shorter transactions and bounded retry from the transaction boundary. Preserve idempotency for irreversible external actions.

**Rollback** — Restore the previous worker count or compatible code while maintaining queue processing and transaction correctness.

**Verify** — Deadlock errors return to acceptable baseline and queue lag, throughput and duplicate-side-effect tests remain healthy.

**Prevent** — Concurrency tests, consistent lock order and retry policies.

[explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html) · [transaction iso](https://www.postgresql.org/docs/current/transaction-iso.html) · [innodb deadlocks](https://dev.mysql.com/doc/refman/8.4/en/innodb-deadlocks.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html)
