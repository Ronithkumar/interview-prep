# AWS RDS and Aurora · 33 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/aws-rds.md) · [Concepts](aws-rds.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Availability and connection troubleshooting](#topic-1) · 14 questions · [Scenarios](#rd401) / [Tricky questions](#rd501)
- [2. Authentication, TLS and encryption](#topic-2) · 7 questions · [Scenarios](#rd403) / [Tricky questions](#rd508)
- [3. Performance and operational changes](#topic-3) · 7 questions · [Scenarios](#rd405) / [Tricky questions](#rd507)
- [4. Backup and verified restore](#topic-4) · 5 questions · [Scenarios](#rd409) / [Tricky questions](#rd505)

<a name="topic-1"></a>
## 1. Availability and connection troubleshooting

**Scenarios**

<a name="rd401"></a>
### 1. Connections time out after a failover. What next?

**Situation and task**

A Multi-AZ failover completed but some app processes still report connection timeouts.

**Action**

I’d compare RDS events, endpoint resolution, routes, security policy, connection counts and pool age. I’d refresh stale connections gradually to avoid a reconnect storm. I distinguish socket creation from waiting to borrow an existing pooled connection and keep retries bounded.

**Result to verify**

I’d verify new sessions and safe transactions across replicas and test the next failover with bounded retries. Use writer for safe transaction tests and reader endpoints only for approved read-only checks, where the deployment supports them.

**Rollback boundary**

I’d revert any new pool settings and throttle reconnects if load spikes or errors spread.

**Follow-up — Does failover preserve existing connection sockets?**

No; the client generally must reconnect.

**Prevent recurrence**

Keep DNS cache settings, connection lifecycle and controlled failover tests in the application runbook.

[Commands and interpretation](../cheatsheets/aws-rds.md#case-rd401)

*References:* P0 · Original scenario · [Concepts.MultiAZ.Failover](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.Failover.html) · [USER_Events](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_Events.html) · [rds metrics](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-metrics.html) · [rds proxy connections](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy-connections.html) · [describe events](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-events.html)

<a name="rd402"></a>
### 2. A new application cannot connect to a private RDS instance.

**Situation and task**

A newly deployed app reports connection timeout while an older app still works.

**Action**

Confirm exact DB endpoint and port; compare source subnet/ENI and intended security group, routes, return ACLs and DNS. Check whether the error is transport, TLS or authentication. Correct only the confirmed source rule or endpoint configuration, never open public ingress as a test.

**Result to verify**

Verify a bounded approved connection and read-only health operation from intended role; unrelated source remains denied.

**Rollback boundary**

Restore previous narrow SG or app configuration if newly permitted traffic is wider than intended.

**Follow-up — Would changing a database password solve a TCP timeout?**

Not if the problem is network reachability.

**Prevent recurrence**

Use per-environment connection tests and IaC security group references.

[Commands and interpretation](../cheatsheets/aws-rds.md#case-rd402)

*References:* P0 · Original scenario · [USER_VPC.WorkingWithRDSInstanceinaVPC](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_VPC.WorkingWithRDSInstanceinaVPC.html) · [Overview.RDSSecurityGroups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.RDSSecurityGroups.html) · [USER_ConnectToInstance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ConnectToInstance.html) · [UsingWithRDS.SSL](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.SSL.html) · [CHAP_Troubleshooting](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Troubleshooting.html) · [describe db instances](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instances.html) · [E81](../research/INTERVIEW-EXPERIENCES.md#e81)

<a name="rd407"></a>
### 3. Database connections are exhausted after application scaling.

**Situation and task**

A scale-out added replicas; users report connection pool checkout timeouts or too many connections.

**Action**

Calculate total pool maximum across app replicas and worker processes; compare observed DB connections, memory and workload. Throttle retries and concurrency under approved control, reduce excessive per-process pool size, and look for leaks or slow transactions. Don't raise max_connections without checking resource impact.

**Result to verify**

Verify bounded sessions, connection acquisition time and real transactions.

**Rollback boundary**

Restore previous stable app scaling/pool config and stagger reconnects if errors grow.

**Follow-up — Is pool checkout timeout proof of a new TCP connection failure?**

No.

**Prevent recurrence**

Set pool budget per service plus DB headroom; enforce rollout surge limits.

[Commands and interpretation](../cheatsheets/aws-rds.md#case-rd407)

*References:* P0 · Original scenario · [rds metrics](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-metrics.html) · [rds proxy connections](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy-connections.html) · [rds proxy](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy.html) · [runtime config connection](https://www.postgresql.org/docs/current/runtime-config-connection.html) · [describe db instances](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instances.html)

<a name="rd408"></a>
### 4. A read replica returns stale data for newly updated records.

**Situation and task**

A write appears successful but a following read through replica returns old values.

**Action**

Identify the exact writer and reader endpoints, write commit success and observed replica lag. Route consistency-critical operation to writer while investigating lag, check replica load/events and replication health. Keep read scaling for workloads that tolerate staleness.

**Result to verify**

Verify expected read-after-write from writer and lag-tolerant reads from healthy reader.

**Rollback boundary**

Restore prior reader routing if writer pressure becomes unsafe; maintain correctness by approved fallback.

**Follow-up — Does adding more replicas guarantee faster write processing?**

No.

**Prevent recurrence**

Document consistency requirements per API and monitor replica lag.

[Commands and interpretation](../cheatsheets/aws-rds.md#case-rd408)

*References:* P0 · Original scenario · [USER_ReadRepl](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html) · [USER_ReadRepl.Monitoring](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.Monitoring.html) · [multi az db clusters concepts connection management](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts-connection-management.html) · [Aurora.Overview.Endpoints](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Overview.Endpoints.html) · [describe db instances](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instances.html)

<a name="rd411"></a>
### 5. RDS Proxy borrow latency increases despite moderate database CPU.

**Situation and task**

Application waits for proxy connections and DB CPU is not saturated.

**Action**

Inspect proxy target health, connection limits, borrow latency, pinned connections and actual work duration. Determine whether session pinning, limited backend capacity, slow transactions or application concurrency reduces available proxy connections. Tune the confirmed factor under approval; avoid bypassing proxy without a capacity plan.

**Result to verify**

Verify borrow latency and app p95 errors while preserving transaction correctness.

**Rollback boundary**

Restore prior pool limits/behavior if connection pressure worsens.

**Follow-up — Does low database CPU rule out exhausted connections?**

No.

**Prevent recurrence**

Review session state and load test proxy behavior safely.

[Commands and interpretation](../cheatsheets/aws-rds.md#case-rd411)

*References:* P0 · Original scenario · [rds proxy connections](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy-connections.html) · [rds proxy.monitoring](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy.monitoring.html) · [rds proxy pinning](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy-pinning.html) · [rds proxy](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy.html) · [describe db proxy target groups](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-proxy-target-groups.html)

<a name="rd418"></a>
### 6. Database writes fail after switching to a new cluster endpoint.

**Situation and task**

A read operation succeeds after cutover but write attempts fail or target read-only instance.

**Action**

Inspect configured hostname, actual deployment and endpoint purpose. Compare writer/read endpoints, cluster membership, failover events, and SQL user permissions; do not assume every successful connection targets the writer. Correct app routing to approved writer and consider ambiguous commit/retry behavior.

**Result to verify**

Check approved safe write-path test in isolation or authorized environment and expected reads.

**Rollback boundary**

Restore verified prior app configuration only if data consistency and write ownership are protected.

**Follow-up — Does a reader endpoint automatically grant write access after failover?**

No; use correct endpoint for writes.

**Prevent recurrence**

Separate writer and reader settings, verify role after failover and migration.

[Commands and interpretation](../cheatsheets/aws-rds.md#case-rd418)

*References:* P0 · Original scenario · [multi az db clusters concepts connection management](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts-connection-management.html) · [Aurora.Overview.Endpoints](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Overview.Endpoints.html) · [multi az db clusters concepts](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts.html) · [CHAP_Troubleshooting](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Troubleshooting.html) · [describe db clusters](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-clusters.html)

**Tricky questions**

<a name="rd501"></a>
### 7. Does authentication failure mean a network timeout?

**Interview answer**

No. A database authentication response usually shows the service was reached. Investigate the identity and method. I distinguish DNS, TCP connect, TLS negotiation, database authentication and query authorization so I troubleshoot the right layer. A connection timeout can come from networking or other delays; an explicit database login rejection generally points toward credentials or auth configuration.

**Follow-up — Does an authenticated connection mean every query is allowed?**

No; database privileges are separate.

*References:* P1 · Documentation-based · [USER_ConnectToInstance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ConnectToInstance.html) · [CHAP_Troubleshooting](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Troubleshooting.html) · [runtime config connection](https://www.postgresql.org/docs/current/runtime-config-connection.html)

<a name="rd502"></a>
### 8. Can the standby in a traditional Multi-AZ RDS instance serve read queries?

**Interview answer**

No. The traditional Multi-AZ DB instance standby provides high availability rather than a read endpoint for ordinary client queries. For read scaling I can consider read replicas or a supported Multi-AZ DB cluster, which has two readable DB instances. I always establish the deployment model first, because Aurora and RDS DB clusters have different storage and replica behavior.

**Follow-up — Do all Multi-AZ configurations have an unreadable standby?**

No.

*References:* P1 · Documentation-based · [Concepts.MultiAZSingleStandby](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZSingleStandby.html) · [multi az db clusters concepts](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts.html) · [USER_ReadRepl](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html)

<a name="rd503"></a>
### 9. Is a read replica a guaranteed up-to-date copy of the writer?

**Interview answer**

No. Ordinary RDS DB instance replica replication is usually asynchronous, and lag can increase under workload or failures. I monitor lag and route reads that need immediate consistency to the writer or a verified consistency path. A replica is useful for appropriate read capacity, but not a universal source of real-time truth.

**Follow-up — Can promoting an async replica lose changes not replicated yet?**

Potentially yes.

*References:* P1 · Documentation-based · [USER_ReadRepl](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html) · [USER_ReadRepl.Monitoring](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.Monitoring.html)

<a name="rd504"></a>
### 10. Does Multi-AZ guarantee zero downtime and replace backups?

**Interview answer**

No. Multi-AZ improves availability through redundancy and failover, but existing client connections may fail during switchover. It also does not prevent accidental data changes from being replicated. I keep automated backups or snapshots and test application reconnection and recovery separately. Planned upgrades and database failures need their own procedures.

**Follow-up — Can a standby alone recover data from yesterday after a destructive change?**

No; use a suitable backup/PITR strategy.

*References:* P1 · Documentation-based · [Concepts.MultiAZ](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.html) · [Concepts.MultiAZ.Failover](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.Failover.html) · [USER_WorkingWithAutomatedBackups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.html)

<a name="rd510"></a>
### 11. Does RDS Proxy guarantee unlimited connections?

**Interview answer**

No. RDS Proxy can reuse connections and handle bursts more efficiently, but backend connection capacity is finite. Session pinning, busy transactions and configured limits can cause borrowing waits. I monitor proxy and DB metrics, keep application concurrency under control and choose suitable pool settings. Adding a proxy does not increase the database's capacity without limit.

**Follow-up — Can pinned sessions reduce multiplexing benefits?**

Yes.

*References:* P1 · Documentation-based · [rds proxy](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy.html) · [rds proxy connections](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy-connections.html) · [rds proxy pinning](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy-pinning.html)

<a name="rd511"></a>
### 12. Does RDS Proxy or a driver automatically retry failed writes safely?

**Interview answer**

No. Failover-aware connection handling can improve reconnection, but the application still needs to understand transaction outcomes. If the connection drops during commit, I may not know whether the transaction succeeded. I use verified operation state, idempotency where appropriate and bounded retries rather than blindly replaying financial or other non-idempotent writes.

**Follow-up — Can retrying an ambiguous checkout create duplicate records?**

Yes, without the required idempotency safeguards.

*References:* P1 · Documentation-based · [rds proxy](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy.html) · [Concepts.MultiAZ.Failover](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.Failover.html)

<a name="rd513"></a>
### 13. Is it safe to assume Aurora and an RDS Multi-AZ DB cluster share the same storage design?

**Interview answer**

No. Aurora has a distributed cluster-storage architecture separate from its compute instances. An RDS Multi-AZ DB cluster uses a writer and two readable DB instances with the engine's semisynchronous replication design. Both can support high availability and reads, but the storage and replication details differ. I verify engine, deployment and endpoint model first.

**Follow-up — Does Aurora reader routing guarantee zero replica lag under all conditions?**

No.

*References:* P1 · Documentation-based · [Aurora.Overview](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Overview.html) · [multi az db clusters concepts](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts.html) · [Aurora.Replication](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Replication.html)

<a name="rd514"></a>
### 14. Does opening the database port to the internet solve private connectivity safely?

**Interview answer**

No. It can introduce serious exposure while leaving the actual network or auth issue unresolved. I diagnose the intended source path and allow only the approved application SG or specific network source. I preserve private addressing, TLS and database permissions. For administration I use supported private access methods where appropriate, not broad public database access.

**Follow-up — Does PubliclyAccessible by itself guarantee any internet client can log in?**

No; routing, security and database authentication also matter.

*References:* P1 · Documentation-based · [Overview.RDSSecurityGroups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.RDSSecurityGroups.html) · [USER_VPC.WorkingWithRDSInstanceinaVPC](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_VPC.WorkingWithRDSInstanceinaVPC.html) · [UsingWithRDS.SSL](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.SSL.html)

<a name="topic-2"></a>
## 2. Authentication, TLS and encryption

**Scenarios**

<a name="rd403"></a>
### 15. Password rotation is followed by application authentication errors.

**Situation and task**

Existing sessions still work but new connections fail following managed or configured secret rotation.

**Action**

Check application logs without disclosing passwords, secret identifier/version metadata, credential refresh behavior, and database account/authentication method. Compare changed credential workflow with existing authorized config. Fix stale credential caching or coordinated rotation issue with owner rather than resetting all users.

**Result to verify**

Verify new connections after refresh and expected least-privilege SQL operations.

**Rollback boundary**

Use approved secret-rotation rollback only after checking version compatibility and keeping new credential path secure.

**Follow-up — Does an existing pooled connection prove the application has the new password?**

No.

**Prevent recurrence**

Test rotation with new sessions and monitor authentication failures.

[Commands and interpretation](../cheatsheets/aws-rds.md#case-rd403)

*References:* P0 · Original scenario · [rds secrets manager](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-secrets-manager.html) · [rotating secrets](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html) · [USER_ConnectToInstance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ConnectToInstance.html) · [describe secret](https://docs.aws.amazon.com/cli/latest/reference/secretsmanager/describe-secret.html)

<a name="rd404"></a>
### 16. An IAM database token cannot authenticate.

**Situation and task**

Application uses IAM auth but database rejects new connection.

**Action**

Check supported engine/version, enabled IAM authentication, exact endpoint/port/Region, role permission and database IAM-user configuration. Verify token creation/expiry and TLS; do not print the token. Check whether a proxy endpoint or direct DB endpoint is intended and use its corresponding auth setup.

**Result to verify**

Create an authorized new session through intended method and run a safe read.

**Rollback boundary**

Restore approved application auth configuration if changed; don't substitute master credentials.

**Follow-up — Does a still-running session expire when the token reaches 15 minutes?**

No.

**Prevent recurrence**

Test token expiry, driver configuration and role access during deployment.

[Commands and interpretation](../cheatsheets/aws-rds.md#case-rd404)

*References:* P0 · Original scenario · [UsingWithRDS.IAMDBAuth](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.IAMDBAuth.html) · [UsingWithRDS.IAMDBAuth.Connecting](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.IAMDBAuth.Connecting.html) · [UsingWithRDS.SSL](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.SSL.html) · [describe db instances](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instances.html)

<a name="rd412"></a>
### 17. Database TLS connections fail after certificate rotation.

**Situation and task**

New connections report certificate verification failure after a CA change.

**Action**

Inspect engine endpoint, certificate identifier and intended trust bundle; check exact error and client driver certificate settings. Verify the supported current CA bundle from official source and coordinate rollout of trusted material. Never turn off hostname or certificate verification to restore production.

**Result to verify**

Verify new TLS connections with certificate and hostname validation enabled.

**Rollback boundary**

Return to approved compatible trust configuration where valid, not insecure TLS settings.

**Follow-up — Does a TCP handshake prove TLS certificate validation succeeds?**

No.

**Prevent recurrence**

Track CA expiration and rotate client trust before changing database certificate.

[Commands and interpretation](../cheatsheets/aws-rds.md#case-rd412)

*References:* P0 · Original scenario · [UsingWithRDS.SSL certificate rotation](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.SSL-certificate-rotation.html) · [UsingWithRDS.SSL](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.SSL.html) · [USER_ConnectToInstance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ConnectToInstance.html) · [describe db instances](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instances.html)

<a name="rd416"></a>
### 18. RDS status reports inaccessible encryption credentials.

**Situation and task**

A KMS key change coincides with loss of database availability.

**Action**

Identify exact DB status and KMS key, inspect events and consult the KMS/database owner. If recoverable, restore authorized access within the documented window and follow supported recovery workflow. For terminal state, verify usable backups and authorized key access and plan separate restoration. Never rotate or delete keys as a diagnostic.

**Result to verify**

Verify key state, DB availability and approved safe transactions; test backup accessibility.

**Rollback boundary**

Revert unintended key-policy or disable action where authorized and retain encrypted recovery evidence.

**Follow-up — Can all RDS instances recover in place from inaccessible credentials?**

No; certain deployments may reach terminal state.

**Prevent recurrence**

Guard KMS changes and monitor DB dependencies.

[Commands and interpretation](../cheatsheets/aws-rds.md#case-rd416)

*References:* P0 · Original scenario · [Overview.Encryption](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.Encryption.html) · [USER_Events](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_Events.html) · [USER_CopySnapshot](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_CopySnapshot.html) · [describe db instances](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instances.html)

**Tricky questions**

<a name="rd508"></a>
### 19. Does an IAM permission to modify RDS grant SQL query permissions?

**Interview answer**

No. IAM permissions govern AWS service control-plane operations. Database authentication and database roles govern data-plane actions. Even IAM database authentication only establishes identity for supported engines; SQL access is still governed by database grants. I use separate least-privilege operational and application identities and don't attach broad RDS permissions to compensate for a database role issue.

**Follow-up — Can a managed DB user have permissions without AWS IAM management access?**

Yes.

*References:* P1 · Documentation-based · [UsingWithRDS.IAMDBAuth](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.IAMDBAuth.html) · [runtime config connection](https://www.postgresql.org/docs/current/runtime-config-connection.html)

<a name="rd509"></a>
### 20. Does generating an IAM token every 15 minutes keep an existing DB connection alive?

**Interview answer**

No. The token expires after 15 minutes for authentication but does not determine the life of a successfully opened database session. I use a valid token when opening new supported connections and a correctly bounded pool to reuse existing sessions. I handle actual disconnects, credential refresh and idle timeouts separately.

**Follow-up — Does IAM token auth eliminate the need for database user configuration?**

No.

*References:* P1 · Documentation-based · [UsingWithRDS.IAMDBAuth](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.IAMDBAuth.html) · [UsingWithRDS.IAMDBAuth.Connecting](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.IAMDBAuth.Connecting.html)

<a name="rd515"></a>
### 21. Does an encrypted RDS database stay accessible if its KMS key is disabled?

**Interview answer**

Not necessarily. RDS needs access to its encryption key, and loss of access can make a database unavailable or terminal depending on deployment and state. I monitor key changes and coordinate approved recovery quickly, checking retained backups and key usability. I don't promise re-enabling a key will always recover every deployment in place.

**Follow-up — Can a new unrelated KMS key decrypt old data on demand?**

No.

*References:* P1 · Documentation-based · [Overview.Encryption](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.Encryption.html) · [USER_RestoreFromSnapshot](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_RestoreFromSnapshot.html)

<a name="topic-3"></a>
## 3. Performance and operational changes

**Scenarios**

<a name="rd405"></a>
### 22. RDS CPU is high and application response time has increased.

**Situation and task**

The database still responds but requests slow down after workload growth or a release.

**Action**

Correlate CPU, DB load, wait categories, top SQL patterns, connections, latency and recent changes. Determine if workload, bad execution plan, locking or capacity is responsible. Involve DB owner to test fixes, throttle harmful demand if approved and consider scaling only based on remaining evidence.

**Result to verify**

Verify user latency, query errors, CPU and database load under representative traffic.

**Rollback boundary**

Revert new query/release or measured scaling settings under approved recovery plan.

**Follow-up — Can a CPU metric alone identify which SQL caused the issue?**

No.

**Prevent recurrence**

Review query performance before release and monitor load and SLOs.

[Commands and interpretation](../cheatsheets/aws-rds.md#case-rd405)

*References:* P0 · Original scenario · [rds metrics](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-metrics.html) · [USER_DatabaseInsights](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_DatabaseInsights.html) · [Database Insights](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Database-Insights.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [describe db instances](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instances.html)

<a name="rd406"></a>
### 23. RDS free storage is falling rapidly.

**Situation and task**

FreeStorageSpace declines and writes may soon fail.

**Action**

Check actual storage growth, autoscaling state and ceiling, pending storage modification and engine logs or query activity. Coordinate safe capacity increase if urgent and investigate cause, such as logs, large ingestion or retention. Do not delete database files or reduce storage without a migration plan.

**Result to verify**

Verify free capacity and healthy write operations; track disk trend and latency.

**Rollback boundary**

Keep expanded allocated storage; if remediation is incorrect undo only the associated workload change, since in-place shrink is unsupported.

**Follow-up — Does autoscaling guarantee protection from sudden disk exhaustion?**

No; thresholds, delay and upper limit matter.

**Prevent recurrence**

Alarm on time-to-full, autoscaling ceiling and bursts rather than only fixed percentage.

[Commands and interpretation](../cheatsheets/aws-rds.md#case-rd406)

*References:* P0 · Original scenario · [CHAP_Storage](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Storage.html) · [USER_PIOPS.Autoscaling](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIOPS.Autoscaling.html) · [rds metrics](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-metrics.html) · [USER_LogAccess](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_LogAccess.html) · [describe db instances](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instances.html)

<a name="rd413"></a>
### 24. A parameter group change remains pending-reboot.

**Situation and task**

Application assumes a parameter was changed but database behavior is unchanged.

**Action**

Confirm engine family, parameter apply type, current DBParameterGroups status, shared group consumers and actual database setting through approved metadata. If reboot is required, schedule it only through approved maintenance with failover/recovery review. Do not force an immediate reboot simply to clear status.

**Result to verify**

Confirm effective engine value and application behavior after approved change.

**Rollback boundary**

Restore previous parameter value/group and schedule required reboot if needed under change control.

**Follow-up — Does changing a static parameter always take effect immediately?**

No.

**Prevent recurrence**

Record apply method and reboot requirements in config review.

[Commands and interpretation](../cheatsheets/aws-rds.md#case-rd413)

*References:* P0 · Original scenario · [USER_WorkingWithParamGroups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithParamGroups.html) · [parameter groups overview](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/parameter-groups-overview.html) · [USER_UpgradeDBInstance.Maintenance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_UpgradeDBInstance.Maintenance.html) · [describe db parameters](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-parameters.html)

<a name="rd414"></a>
### 25. A planned major version upgrade fails compatibility tests.

**Situation and task**

A restored test or green environment shows extension, SQL or driver incompatibilities.

**Action**

Stop the production cutover; compare supported engine upgrade path, application and extension compatibility, parameter and option groups and error logs. Fix through test environment, ensure a usable recovery point and only reschedule after verification.

**Result to verify**

Pass application and data compatibility tests, recovery check and performance comparison.

**Rollback boundary**

Keep existing production version and route until a new approved plan is proven.

**Follow-up — Can you reliably downgrade a major RDS version in place?**

No; plan a recovery or alternate migration path.

**Prevent recurrence**

Treat engine upgrade as a tested release; document unsupported features.

[Commands and interpretation](../cheatsheets/aws-rds.md#case-rd414)

*References:* P0 · Original scenario · [USER_UpgradeDBInstance.Upgrading](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_UpgradeDBInstance.Upgrading.html) · [USER_UpgradeDBInstance.PostgreSQL](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_UpgradeDBInstance.PostgreSQL.html) · [blue green deployments](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/blue-green-deployments.html) · [USER_RestoreFromSnapshot](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_RestoreFromSnapshot.html) · [describe db engine versions](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-engine-versions.html)

<a name="rd417"></a>
### 26. RDS spending increases without proportional traffic growth.

**Situation and task**

Monthly cost rises after scaling or retention changes.

**Action**

Review current cost dimensions by instance class, read replicas, storage and provisioned IOPS, backups, optional features and transfer. Compare instance utilization and business recovery requirements. Propose measurable rightsizing or verified cleanup of unused nonproduction resources; never remove standby or retention blindly.

**Result to verify**

Verify steady-state latency, reliability, retention and billing trend over sufficient time.

**Rollback boundary**

Undo performance/cost config change only if safe; do not permanently delete required backups.

**Follow-up — Does a stopped database have zero ongoing cost?**

No.

**Prevent recurrence**

Include cost and recovery policy in IaC sizing reviews.

[Commands and interpretation](../cheatsheets/aws-rds.md#case-rd417)

*References:* P0 · Original scenario · [pricing](https://aws.amazon.com/rds/pricing/) · [Concepts.DBInstanceClass](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.DBInstanceClass.html) · [CHAP_Storage](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Storage.html) · [USER_WorkingWithAutomatedBackups.BackupRetention](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.BackupRetention.html) · [USER_ReadRepl](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html) · [describe db instances](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instances.html)

**Tricky questions**

<a name="rd507"></a>
### 27. Does RDS storage autoscaling shrink storage when demand falls?

**Interview answer**

No. RDS storage autoscaling for supported instances increases allocated storage according to thresholds and the configured ceiling. It does not shrink allocated storage later. To reduce provisioned size an approved migration or restore design may be required depending on engine and support. I forecast growth, set capacity headroom and monitor free space instead of relying on scaling alone.

**Follow-up — Can you safely delete system database files to reduce allocated storage?**

No.

*References:* P1 · Documentation-based · [USER_PIOPS.Autoscaling](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIOPS.Autoscaling.html) · [CHAP_Storage](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Storage.html)

<a name="rd512"></a>
### 28. Does changing a parameter group always update the database immediately?

**Interview answer**

No. Dynamic parameters may apply without restart, while static settings require a reboot and may show pending-reboot. Some settings or apply methods are engine-specific. I check the actual parameter apply type and database status and verify effective values after approved maintenance. Changing a shared group may also affect more databases than expected.

**Follow-up — Should you restart all production databases attached to a group to clear pending-reboot?**

No; plan affected instances and change scope.

*References:* P1 · Documentation-based · [USER_WorkingWithParamGroups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithParamGroups.html) · [parameter groups overview](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/parameter-groups-overview.html)

<a name="topic-4"></a>
## 4. Backup and verified restore

**Scenarios**

<a name="rd409"></a>
### 29. An accidental DELETE damaged application data.

**Situation and task**

Approved incident evidence indicates a data-changing SQL operation occurred.

**Action**

Restrict further harmful writes through incident procedure, preserve audit evidence, establish transaction/time scope and compare targeted correction with PITR. Restore a separate instance to an eligible known-safe time with scoped access; validate affected rows and reconcile later legitimate writes. Approve cutover separately.

**Result to verify**

Verify representative safe reads, consistency and reconciled changes with owner.

**Rollback boundary**

Retain original database and recovery candidate until business validation; never overwrite live data blindly.

**Follow-up — Does PITR automatically preserve all valid writes after the recovery timestamp?**

No; reconcile those separately.

**Prevent recurrence**

Least-privilege DB roles, change review and restore drills.

[Commands and interpretation](../cheatsheets/aws-rds.md#case-rd409)

*References:* P0 · Original scenario · [USER_PIT](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html) · [USER_RestoreFromSnapshot](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_RestoreFromSnapshot.html) · [USER_WorkingWithAutomatedBackups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [describe db instances](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instances.html)

<a name="rd410"></a>
### 30. A recovered RDS snapshot instance cannot be accessed by its application.

**Situation and task**

Restored database exists but its endpoint or application connection fails.

**Action**

Compare new endpoint, VPC, subnet group, security groups, engine/version, parameter/option settings and intended credentials/TLS. Restore operations produce a new resource and may use defaults unless specified. Keep original serving database unchanged while restoring the missing approved configuration.

**Result to verify**

Validate new DB application read tests, recovery content and denied unrelated access before cutover.

**Rollback boundary**

Redirect test app back to original endpoint and retain the recovery instance privately for diagnosis.

**Follow-up — Can you assume a restored instance uses the source's same endpoint?**

No.

**Prevent recurrence**

Document restore checklist including network, parameters and credentials.

[Commands and interpretation](../cheatsheets/aws-rds.md#case-rd410)

*References:* P0 · Original scenario · [USER_RestoreFromSnapshot](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_RestoreFromSnapshot.html) · [USER_VPC.WorkingWithRDSInstanceinaVPC](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_VPC.WorkingWithRDSInstanceinaVPC.html) · [Overview.RDSSecurityGroups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.RDSSecurityGroups.html) · [UsingWithRDS.SSL](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.SSL.html) · [USER_WorkingWithParamGroups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithParamGroups.html) · [describe db instances](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instances.html)

<a name="rd415"></a>
### 31. RDS backup retention is unexpectedly disabled or insufficient.

**Situation and task**

Audit shows recent recovery objectives may not be achievable.

**Action**

Confirm current retention, available automated backups, latest restorable time, existing manual snapshots and deployment type. Escalate recovery exposure; restore approved retention under change control and create permitted recovery coverage, but don't claim prior missing backups have been recreated.

**Result to verify**

Verify fresh recoverable backup range and a controlled restore exercise.

**Rollback boundary**

Restore only policy-compliant settings; retain any existing snapshots.

**Follow-up — Can you disable automated backups by setting retention to zero on a Multi-AZ DB cluster?**

No.

**Prevent recurrence**

Policy-check backup settings and alert when backup coverage falls short.

[Commands and interpretation](../cheatsheets/aws-rds.md#case-rd415)

*References:* P0 · Original scenario · [USER_WorkingWithAutomatedBackups.BackupRetention](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.BackupRetention.html) · [USER_WorkingWithAutomatedBackups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.html) · [USER_PIT](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html) · [USER_Events](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_Events.html) · [describe db instance automated backups](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instance-automated-backups.html)

**Tricky questions**

<a name="rd505"></a>
### 32. Can you restore an RDS snapshot directly over an existing production instance?

**Interview answer**

No. Standard RDS snapshot or point-in-time restore creates a new DB instance with its own endpoint. I validate recovered data and configuration before arranging an approved app cutover. This protects the original database and makes rollback and reconciliation possible. A restore is not simply an undo operation on the running database.

**Follow-up — Does the new instance necessarily inherit every network setting?**

No; verify restore settings explicitly.

*References:* P1 · Documentation-based · [USER_RestoreFromSnapshot](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_RestoreFromSnapshot.html) · [USER_PIT](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html)

<a name="rd506"></a>
### 33. Does setting backup retention to zero always work?

**Interview answer**

No. A traditional RDS DB instance can have zero-day retention where supported, which disables automated backups, but not if it has read replicas. A Multi-AZ DB cluster requires a positive retention period. I check deployment type and business recovery policy before changing backup configuration, because disabling backups can remove access to expected point-in-time recovery.

**Follow-up — Do manual snapshots automatically expire with automated backup retention?**

No.

*References:* P1 · Documentation-based · [USER_WorkingWithAutomatedBackups.BackupRetention](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.BackupRetention.html)

## Labs

### Lab 1 — Offline RDS decision reasoning (executed)

Run from the repository root:

```bash
python3 tools/check_rds_triage.py
```

 Models deployment distinctions, worst-case pool budget, synthetic driver error classification, replica consistency and eligible recovery timestamps. Not a live AWS or database model.

### Lab 2 — Private database design (paper)

Sketch application and DB subnets, SG references, endpoint, TLS and least-privilege identity. Define positive and negative tests, connection budget and failure handling. No RDS instance or network resources are deployed.

### Lab 3 — Recovery and cutover (paper)

Select last safe eligible PITR timestamp, propose separate restore network/security configuration, content validation, later legitimate write reconciliation and rollback. Include reader versus writer checks. No database restored or queried.

[Home](../README.md) · [Concepts](aws-rds.md) · [Scenarios and tricky](aws-rds-scenarios-and-tricky.md) · [Debug](../cheatsheets/aws-rds.md)
