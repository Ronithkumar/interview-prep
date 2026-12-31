# AWS RDS and Aurora · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/aws-rds.md) · [Scenarios](../interview-questions/aws-rds-scenarios-and-tricky.md) · [Safety guide](README.md)

P: every provided AWS CLI snippet reads approved metadata only. First verify role/account via `aws sts get-caller-identity --profile lab`, Region and designated resource ID. Keep returned endpoint names, account/resource IDs, SQL logs and configuration private. Never obtain or display passwords or tokens for troubleshooting. Do not perform failovers, reboot, user/parameter changes, connection attempts or SQL, snapshot/restore, deletion, engine upgrades, KMS changes or secret rotation without approved change scope and rollback. Use existing metrics and non-sensitive test evidence; recovery actions require separate authorization.

## Find the symptom

- [Connections time out after a failover. What next?](#case-rd401)
- [A new application cannot connect to a private RDS instance.](#case-rd402)
- [Password rotation is followed by application authentication errors.](#case-rd403)
- [An IAM database token cannot authenticate.](#case-rd404)
- [RDS CPU is high and application response time has increased.](#case-rd405)
- [RDS free storage is falling rapidly.](#case-rd406)
- [Database connections are exhausted after application scaling.](#case-rd407)
- [A read replica returns stale data for newly updated records.](#case-rd408)
- [An accidental DELETE damaged application data.](#case-rd409)
- [A recovered RDS snapshot instance cannot be accessed by its application.](#case-rd410)
- [RDS Proxy borrow latency increases despite moderate database CPU.](#case-rd411)
- [Database TLS connections fail after certificate rotation.](#case-rd412)
- [A parameter group change remains pending-reboot.](#case-rd413)
- [A planned major version upgrade fails compatibility tests.](#case-rd414)
- [RDS backup retention is unexpectedly disabled or insufficient.](#case-rd415)
- [RDS status reports inaccessible encryption credentials.](#case-rd416)
- [RDS spending increases without proportional traffic growth.](#case-rd417)
- [Database writes fail after switching to a new cluster endpoint.](#case-rd418)

## Case RD401

[RD401 · Connections time out after a failover. What next?](../interview-questions/aws-rds-scenarios-and-tricky.md#rd401)

**Scope** — A Multi-AZ failover completed but some app processes still report connection timeouts.

**P · Evidence command**

```bash
aws rds describe-events --profile lab --region ap-south-2 --source-type db-instance --source-identifier "${DB_ID:?set approved DB instance ID}" --duration 60
```

**Interpret** — Check event time/reason and correlate with client errors; for DB clusters inspect cluster events and member state.

**Mitigate · C** — I’d compare RDS events, endpoint resolution, routes, security policy, connection counts and pool age. I’d refresh stale connections gradually to avoid a reconnect storm. I distinguish socket creation from waiting to borrow an existing pooled connection and keep retries bounded.

**Rollback** — I’d revert any new pool settings and throttle reconnects if load spikes or errors spread.

**Verify** — I’d verify new sessions and safe transactions across replicas and test the next failover with bounded retries. Use writer for safe transaction tests and reader endpoints only for approved read-only checks, where the deployment supports them.

**Prevent** — Keep DNS cache settings, connection lifecycle and controlled failover tests in the application runbook.

[Concepts.MultiAZ.Failover](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.Failover.html) · [USER_Events](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_Events.html) · [rds metrics](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-metrics.html) · [rds proxy connections](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy-connections.html) · [describe events](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-events.html)

## Case RD402

[RD402 · A new application cannot connect to a private RDS instance.](../interview-questions/aws-rds-scenarios-and-tricky.md#rd402)

**Scope** — A newly deployed app reports connection timeout while an older app still works.

**P · Evidence command**

```bash
aws rds describe-db-instances --profile lab --region ap-south-2 --db-instance-identifier "${DB_ID:?set approved DB instance ID}" --query 'DBInstances[0].{Endpoint:Endpoint,Status:DBInstanceStatus,Public:PubliclyAccessible,Groups:VpcSecurityGroups,SubnetGroup:DBSubnetGroup.DBSubnetGroupName}'
```

**Interpret** — Compare endpoint, actual attached SG IDs and private flag; inspect source path and SG rules separately.

**Mitigate · C** — Confirm exact DB endpoint and port; compare source subnet/ENI and intended security group, routes, return ACLs and DNS. Check whether the error is transport, TLS or authentication. Correct only the confirmed source rule or endpoint configuration, never open public ingress as a test.

**Rollback** — Restore previous narrow SG or app configuration if newly permitted traffic is wider than intended.

**Verify** — Verify a bounded approved connection and read-only health operation from intended role; unrelated source remains denied.

**Prevent** — Use per-environment connection tests and IaC security group references.

[USER_VPC.WorkingWithRDSInstanceinaVPC](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_VPC.WorkingWithRDSInstanceinaVPC.html) · [Overview.RDSSecurityGroups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.RDSSecurityGroups.html) · [USER_ConnectToInstance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ConnectToInstance.html) · [UsingWithRDS.SSL](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.SSL.html) · [CHAP_Troubleshooting](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Troubleshooting.html) · [describe db instances](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instances.html)

## Case RD403

[RD403 · Password rotation is followed by application authentication errors.](../interview-questions/aws-rds-scenarios-and-tricky.md#rd403)

**Scope** — Existing sessions still work but new connections fail following managed or configured secret rotation.

**P · Evidence command**

```bash
aws secretsmanager describe-secret --profile lab --region ap-south-2 --secret-id "${SECRET_ID:?set approved secret ID}"
```

**Interpret** — Inspect rotation metadata/version stages, not secret contents; compare application behavior and DB auth separately.

**Mitigate · C** — Check application logs without disclosing passwords, secret identifier/version metadata, credential refresh behavior, and database account/authentication method. Compare changed credential workflow with existing authorized config. Fix stale credential caching or coordinated rotation issue with owner rather than resetting all users.

**Rollback** — Use approved secret-rotation rollback only after checking version compatibility and keeping new credential path secure.

**Verify** — Verify new connections after refresh and expected least-privilege SQL operations.

**Prevent** — Test rotation with new sessions and monitor authentication failures.

[rds secrets manager](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-secrets-manager.html) · [rotating secrets](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html) · [USER_ConnectToInstance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ConnectToInstance.html) · [describe secret](https://docs.aws.amazon.com/cli/latest/reference/secretsmanager/describe-secret.html)

## Case RD404

[RD404 · An IAM database token cannot authenticate.](../interview-questions/aws-rds-scenarios-and-tricky.md#rd404)

**Scope** — Application uses IAM auth but database rejects new connection.

**P · Evidence command**

```bash
aws rds describe-db-instances --profile lab --region ap-south-2 --db-instance-identifier "${DB_ID:?set approved DB instance ID}" --query 'DBInstances[0].{Endpoint:Endpoint,IAMEnabled:IAMDatabaseAuthenticationEnabled,Engine:Engine,EngineVersion:EngineVersion}'
```

**Interpret** — Check instance IAM auth setting and endpoint; relevant IAM policy and database user auth require separate verification.

**Mitigate · C** — Check supported engine/version, enabled IAM authentication, exact endpoint/port/Region, role permission and database IAM-user configuration. Verify token creation/expiry and TLS; do not print the token. Check whether a proxy endpoint or direct DB endpoint is intended and use its corresponding auth setup.

**Rollback** — Restore approved application auth configuration if changed; don't substitute master credentials.

**Verify** — Create an authorized new session through intended method and run a safe read.

**Prevent** — Test token expiry, driver configuration and role access during deployment.

[UsingWithRDS.IAMDBAuth](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.IAMDBAuth.html) · [UsingWithRDS.IAMDBAuth.Connecting](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.IAMDBAuth.Connecting.html) · [UsingWithRDS.SSL](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.SSL.html) · [describe db instances](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instances.html)

## Case RD405

[RD405 · RDS CPU is high and application response time has increased.](../interview-questions/aws-rds-scenarios-and-tricky.md#rd405)

**Scope** — The database still responds but requests slow down after workload growth or a release.

**P · Evidence command**

```bash
aws rds describe-db-instances --profile lab --region ap-south-2 --db-instance-identifier "${DB_ID:?set approved DB instance ID}" --query 'DBInstances[0].{Class:DBInstanceClass,Engine:Engine,Insight:DatabaseInsightsMode}'
```

**Interpret** — Establish class/engine/monitoring configuration; use existing CloudWatch/Database Insights evidence for root cause.

**Mitigate · C** — Correlate CPU, DB load, wait categories, top SQL patterns, connections, latency and recent changes. Determine if workload, bad execution plan, locking or capacity is responsible. Involve DB owner to test fixes, throttle harmful demand if approved and consider scaling only based on remaining evidence.

**Rollback** — Revert new query/release or measured scaling settings under approved recovery plan.

**Verify** — Verify user latency, query errors, CPU and database load under representative traffic.

**Prevent** — Review query performance before release and monitor load and SLOs.

[rds metrics](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-metrics.html) · [USER_DatabaseInsights](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_DatabaseInsights.html) · [Database Insights](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Database-Insights.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [describe db instances](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instances.html)

## Case RD406

[RD406 · RDS free storage is falling rapidly.](../interview-questions/aws-rds-scenarios-and-tricky.md#rd406)

**Scope** — FreeStorageSpace declines and writes may soon fail.

**P · Evidence command**

```bash
aws rds describe-db-instances --profile lab --region ap-south-2 --db-instance-identifier "${DB_ID:?set approved DB instance ID}" --query 'DBInstances[0].{Allocated:AllocatedStorage,Max:MaxAllocatedStorage,StorageType:StorageType,Pending:PendingModifiedValues,Status:DBInstanceStatus}'
```

**Interpret** — Check allocated and maximum storage and pending modification; FreeStorageSpace trend is separate.

**Mitigate · C** — Check actual storage growth, autoscaling state and ceiling, pending storage modification and engine logs or query activity. Coordinate safe capacity increase if urgent and investigate cause, such as logs, large ingestion or retention. Do not delete database files or reduce storage without a migration plan.

**Rollback** — Keep expanded allocated storage; if remediation is incorrect undo only the associated workload change, since in-place shrink is unsupported.

**Verify** — Verify free capacity and healthy write operations; track disk trend and latency.

**Prevent** — Alarm on time-to-full, autoscaling ceiling and bursts rather than only fixed percentage.

[CHAP_Storage](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Storage.html) · [USER_PIOPS.Autoscaling](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIOPS.Autoscaling.html) · [rds metrics](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-metrics.html) · [USER_LogAccess](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_LogAccess.html) · [describe db instances](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instances.html)

## Case RD407

[RD407 · Database connections are exhausted after application scaling.](../interview-questions/aws-rds-scenarios-and-tricky.md#rd407)

**Scope** — A scale-out added replicas; users report connection pool checkout timeouts or too many connections.

**P · Evidence command**

```bash
aws rds describe-db-instances --profile lab --region ap-south-2 --db-instance-identifier "${DB_ID:?set approved DB instance ID}" --query 'DBInstances[0].{Class:DBInstanceClass,ParameterGroups:DBParameterGroups,Status:DBInstanceStatus}'
```

**Interpret** — Identify effective class and parameter groups; compare existing DB and app pool metrics separately.

**Mitigate · C** — Calculate total pool maximum across app replicas and worker processes; compare observed DB connections, memory and workload. Throttle retries and concurrency under approved control, reduce excessive per-process pool size, and look for leaks or slow transactions. Don't raise max_connections without checking resource impact.

**Rollback** — Restore previous stable app scaling/pool config and stagger reconnects if errors grow.

**Verify** — Verify bounded sessions, connection acquisition time and real transactions.

**Prevent** — Set pool budget per service plus DB headroom; enforce rollout surge limits.

[rds metrics](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-metrics.html) · [rds proxy connections](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy-connections.html) · [rds proxy](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy.html) · [runtime config connection](https://www.postgresql.org/docs/current/runtime-config-connection.html) · [describe db instances](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instances.html)

## Case RD408

[RD408 · A read replica returns stale data for newly updated records.](../interview-questions/aws-rds-scenarios-and-tricky.md#rd408)

**Scope** — A write appears successful but a following read through replica returns old values.

**P · Evidence command**

```bash
aws rds describe-db-instances --profile lab --region ap-south-2 --db-instance-identifier "${REPLICA_ID:?set approved replica ID}" --query 'DBInstances[0].{Source:ReadReplicaSourceDBInstanceIdentifier,Endpoint:Endpoint,Status:DBInstanceStatus,StatusInfos:StatusInfos}'
```

**Interpret** — Check source and status metadata; correlate actual ReplicaLag metric and correct deployment-specific identifiers.

**Mitigate · C** — Identify the exact writer and reader endpoints, write commit success and observed replica lag. Route consistency-critical operation to writer while investigating lag, check replica load/events and replication health. Keep read scaling for workloads that tolerate staleness.

**Rollback** — Restore prior reader routing if writer pressure becomes unsafe; maintain correctness by approved fallback.

**Verify** — Verify expected read-after-write from writer and lag-tolerant reads from healthy reader.

**Prevent** — Document consistency requirements per API and monitor replica lag.

[USER_ReadRepl](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html) · [USER_ReadRepl.Monitoring](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.Monitoring.html) · [multi az db clusters concepts connection management](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts-connection-management.html) · [Aurora.Overview.Endpoints](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Overview.Endpoints.html) · [describe db instances](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instances.html)

## Case RD409

[RD409 · An accidental DELETE damaged application data.](../interview-questions/aws-rds-scenarios-and-tricky.md#rd409)

**Scope** — Approved incident evidence indicates a data-changing SQL operation occurred.

**P · Evidence command**

```bash
aws rds describe-db-instances --profile lab --region ap-south-2 --db-instance-identifier "${DB_ID:?set approved DB instance ID}" --query 'DBInstances[0].{Retention:BackupRetentionPeriod,Latest:LatestRestorableTime,Status:DBInstanceStatus}'
```

**Interpret** — Check retention and latest restorable time; earliest eligible time and source history from backup inventory.

**Mitigate · C** — Restrict further harmful writes through incident procedure, preserve audit evidence, establish transaction/time scope and compare targeted correction with PITR. Restore a separate instance to an eligible known-safe time with scoped access; validate affected rows and reconcile later legitimate writes. Approve cutover separately.

**Rollback** — Retain original database and recovery candidate until business validation; never overwrite live data blindly.

**Verify** — Verify representative safe reads, consistency and reconciled changes with owner.

**Prevent** — Least-privilege DB roles, change review and restore drills.

[USER_PIT](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html) · [USER_RestoreFromSnapshot](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_RestoreFromSnapshot.html) · [USER_WorkingWithAutomatedBackups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html) · [describe db instances](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instances.html)

## Case RD410

[RD410 · A recovered RDS snapshot instance cannot be accessed by its application.](../interview-questions/aws-rds-scenarios-and-tricky.md#rd410)

**Scope** — Restored database exists but its endpoint or application connection fails.

**P · Evidence command**

```bash
aws rds describe-db-instances --profile lab --region ap-south-2 --db-instance-identifier "${RESTORE_DB_ID:?set approved restored DB ID}" --query 'DBInstances[0].{Status:DBInstanceStatus,Endpoint:Endpoint,Subnet:DBSubnetGroup.DBSubnetGroupName,Groups:VpcSecurityGroups,Params:DBParameterGroups}'
```

**Interpret** — Compare recovery DB configuration against approved recovery plan.

**Mitigate · C** — Compare new endpoint, VPC, subnet group, security groups, engine/version, parameter/option settings and intended credentials/TLS. Restore operations produce a new resource and may use defaults unless specified. Keep original serving database unchanged while restoring the missing approved configuration.

**Rollback** — Redirect test app back to original endpoint and retain the recovery instance privately for diagnosis.

**Verify** — Validate new DB application read tests, recovery content and denied unrelated access before cutover.

**Prevent** — Document restore checklist including network, parameters and credentials.

[USER_RestoreFromSnapshot](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_RestoreFromSnapshot.html) · [USER_VPC.WorkingWithRDSInstanceinaVPC](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_VPC.WorkingWithRDSInstanceinaVPC.html) · [Overview.RDSSecurityGroups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.RDSSecurityGroups.html) · [UsingWithRDS.SSL](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.SSL.html) · [USER_WorkingWithParamGroups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithParamGroups.html) · [describe db instances](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instances.html)

## Case RD411

[RD411 · RDS Proxy borrow latency increases despite moderate database CPU.](../interview-questions/aws-rds-scenarios-and-tricky.md#rd411)

**Scope** — Application waits for proxy connections and DB CPU is not saturated.

**P · Evidence command**

```bash
aws rds describe-db-proxy-target-groups --profile lab --region ap-south-2 --db-proxy-name "${PROXY_NAME:?set approved proxy name}"
```

**Interpret** — Inspect connection pool limits; existing proxy CloudWatch metrics and target health are separate.

**Mitigate · C** — Inspect proxy target health, connection limits, borrow latency, pinned connections and actual work duration. Determine whether session pinning, limited backend capacity, slow transactions or application concurrency reduces available proxy connections. Tune the confirmed factor under approval; avoid bypassing proxy without a capacity plan.

**Rollback** — Restore prior pool limits/behavior if connection pressure worsens.

**Verify** — Verify borrow latency and app p95 errors while preserving transaction correctness.

**Prevent** — Review session state and load test proxy behavior safely.

[rds proxy connections](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy-connections.html) · [rds proxy.monitoring](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy.monitoring.html) · [rds proxy pinning](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy-pinning.html) · [rds proxy](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy.html) · [describe db proxy target groups](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-proxy-target-groups.html)

## Case RD412

[RD412 · Database TLS connections fail after certificate rotation.](../interview-questions/aws-rds-scenarios-and-tricky.md#rd412)

**Scope** — New connections report certificate verification failure after a CA change.

**P · Evidence command**

```bash
aws rds describe-db-instances --profile lab --region ap-south-2 --db-instance-identifier "${DB_ID:?set approved DB instance ID}" --query 'DBInstances[0].{Endpoint:Endpoint,CA:CACertificateIdentifier,CertificateDetails:CertificateDetails}'
```

**Interpret** — Check server certificate identifier and expiry metadata; client trust bundle and actual error separately.

**Mitigate · C** — Inspect engine endpoint, certificate identifier and intended trust bundle; check exact error and client driver certificate settings. Verify the supported current CA bundle from official source and coordinate rollout of trusted material. Never turn off hostname or certificate verification to restore production.

**Rollback** — Return to approved compatible trust configuration where valid, not insecure TLS settings.

**Verify** — Verify new TLS connections with certificate and hostname validation enabled.

**Prevent** — Track CA expiration and rotate client trust before changing database certificate.

[UsingWithRDS.SSL certificate rotation](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.SSL-certificate-rotation.html) · [UsingWithRDS.SSL](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.SSL.html) · [USER_ConnectToInstance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ConnectToInstance.html) · [describe db instances](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instances.html)

## Case RD413

[RD413 · A parameter group change remains pending-reboot.](../interview-questions/aws-rds-scenarios-and-tricky.md#rd413)

**Scope** — Application assumes a parameter was changed but database behavior is unchanged.

**P · Evidence command**

```bash
aws rds describe-db-parameters --profile lab --region ap-south-2 --db-parameter-group-name "${PARAM_GROUP:?set approved group}" --max-items 20
```

**Interpret** — Review relevant parameter metadata and apply type; bounded page may omit the desired parameter.

**Mitigate · C** — Confirm engine family, parameter apply type, current DBParameterGroups status, shared group consumers and actual database setting through approved metadata. If reboot is required, schedule it only through approved maintenance with failover/recovery review. Do not force an immediate reboot simply to clear status.

**Rollback** — Restore previous parameter value/group and schedule required reboot if needed under change control.

**Verify** — Confirm effective engine value and application behavior after approved change.

**Prevent** — Record apply method and reboot requirements in config review.

[USER_WorkingWithParamGroups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithParamGroups.html) · [parameter groups overview](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/parameter-groups-overview.html) · [USER_UpgradeDBInstance.Maintenance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_UpgradeDBInstance.Maintenance.html) · [describe db parameters](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-parameters.html)

## Case RD414

[RD414 · A planned major version upgrade fails compatibility tests.](../interview-questions/aws-rds-scenarios-and-tricky.md#rd414)

**Scope** — A restored test or green environment shows extension, SQL or driver incompatibilities.

**P · Evidence command**

```bash
aws rds describe-db-engine-versions --profile lab --region ap-south-2 --engine "${ENGINE:?set approved engine}" --engine-version "${ENGINE_VERSION:?set current version}" --query 'DBEngineVersions[].ValidUpgradeTarget[]'
```

**Interpret** — Check documented available upgrade targets; engine/feature compatibility still needs testing.

**Mitigate · C** — Stop the production cutover; compare supported engine upgrade path, application and extension compatibility, parameter and option groups and error logs. Fix through test environment, ensure a usable recovery point and only reschedule after verification.

**Rollback** — Keep existing production version and route until a new approved plan is proven.

**Verify** — Pass application and data compatibility tests, recovery check and performance comparison.

**Prevent** — Treat engine upgrade as a tested release; document unsupported features.

[USER_UpgradeDBInstance.Upgrading](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_UpgradeDBInstance.Upgrading.html) · [USER_UpgradeDBInstance.PostgreSQL](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_UpgradeDBInstance.PostgreSQL.html) · [blue green deployments](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/blue-green-deployments.html) · [USER_RestoreFromSnapshot](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_RestoreFromSnapshot.html) · [describe db engine versions](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-engine-versions.html)

## Case RD415

[RD415 · RDS backup retention is unexpectedly disabled or insufficient.](../interview-questions/aws-rds-scenarios-and-tricky.md#rd415)

**Scope** — Audit shows recent recovery objectives may not be achievable.

**P · Evidence command**

```bash
aws rds describe-db-instance-automated-backups --profile lab --region ap-south-2 --db-instance-identifier "${DB_ID:?set approved DB instance ID}" --max-items 10
```

**Interpret** — Inspect available backup entries and restore windows; current DB configuration is separate evidence.

**Mitigate · C** — Confirm current retention, available automated backups, latest restorable time, existing manual snapshots and deployment type. Escalate recovery exposure; restore approved retention under change control and create permitted recovery coverage, but don't claim prior missing backups have been recreated.

**Rollback** — Restore only policy-compliant settings; retain any existing snapshots.

**Verify** — Verify fresh recoverable backup range and a controlled restore exercise.

**Prevent** — Policy-check backup settings and alert when backup coverage falls short.

[USER_WorkingWithAutomatedBackups.BackupRetention](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.BackupRetention.html) · [USER_WorkingWithAutomatedBackups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.html) · [USER_PIT](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html) · [USER_Events](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_Events.html) · [describe db instance automated backups](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instance-automated-backups.html)

## Case RD416

[RD416 · RDS status reports inaccessible encryption credentials.](../interview-questions/aws-rds-scenarios-and-tricky.md#rd416)

**Scope** — A KMS key change coincides with loss of database availability.

**P · Evidence command**

```bash
aws rds describe-db-instances --profile lab --region ap-south-2 --db-instance-identifier "${DB_ID:?set approved DB instance ID}" --query 'DBInstances[0].{Status:DBInstanceStatus,Encrypted:StorageEncrypted,KmsKey:KmsKeyId}'
```

**Interpret** — Check state and exact key ID; KMS key status/policy needs separate authorized review.

**Mitigate · C** — Identify exact DB status and KMS key, inspect events and consult the KMS/database owner. If recoverable, restore authorized access within the documented window and follow supported recovery workflow. For terminal state, verify usable backups and authorized key access and plan separate restoration. Never rotate or delete keys as a diagnostic.

**Rollback** — Revert unintended key-policy or disable action where authorized and retain encrypted recovery evidence.

**Verify** — Verify key state, DB availability and approved safe transactions; test backup accessibility.

**Prevent** — Guard KMS changes and monitor DB dependencies.

[Overview.Encryption](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.Encryption.html) · [USER_Events](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_Events.html) · [USER_CopySnapshot](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_CopySnapshot.html) · [describe db instances](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instances.html)

## Case RD417

[RD417 · RDS spending increases without proportional traffic growth.](../interview-questions/aws-rds-scenarios-and-tricky.md#rd417)

**Scope** — Monthly cost rises after scaling or retention changes.

**P · Evidence command**

```bash
aws rds describe-db-instances --profile lab --region ap-south-2 --db-instance-identifier "${DB_ID:?set approved DB instance ID}" --query 'DBInstances[0].{Class:DBInstanceClass,MultiAZ:MultiAZ,Storage:AllocatedStorage,IOPS:Iops,Replicas:ReadReplicaDBInstanceIdentifiers}'
```

**Interpret** — Inventory major cost drivers but use existing billing data for actual charges.

**Mitigate · C** — Review current cost dimensions by instance class, read replicas, storage and provisioned IOPS, backups, optional features and transfer. Compare instance utilization and business recovery requirements. Propose measurable rightsizing or verified cleanup of unused nonproduction resources; never remove standby or retention blindly.

**Rollback** — Undo performance/cost config change only if safe; do not permanently delete required backups.

**Verify** — Verify steady-state latency, reliability, retention and billing trend over sufficient time.

**Prevent** — Include cost and recovery policy in IaC sizing reviews.

[pricing](https://aws.amazon.com/rds/pricing/) · [Concepts.DBInstanceClass](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.DBInstanceClass.html) · [CHAP_Storage](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Storage.html) · [USER_WorkingWithAutomatedBackups.BackupRetention](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.BackupRetention.html) · [USER_ReadRepl](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html) · [describe db instances](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instances.html)

## Case RD418

[RD418 · Database writes fail after switching to a new cluster endpoint.](../interview-questions/aws-rds-scenarios-and-tricky.md#rd418)

**Scope** — A read operation succeeds after cutover but write attempts fail or target read-only instance.

**P · Evidence command**

```bash
aws rds describe-db-clusters --profile lab --region ap-south-2 --db-cluster-identifier "${CLUSTER_ID:?set approved DB cluster ID}" --query 'DBClusters[0].{Status:Status,Writer:Endpoint,Reader:ReaderEndpoint,Members:DBClusterMembers}'
```

**Interpret** — Check writer/member roles and endpoint; distinguish Aurora and RDS Multi-AZ DB cluster architecture.

**Mitigate · C** — Inspect configured hostname, actual deployment and endpoint purpose. Compare writer/read endpoints, cluster membership, failover events, and SQL user permissions; do not assume every successful connection targets the writer. Correct app routing to approved writer and consider ambiguous commit/retry behavior.

**Rollback** — Restore verified prior app configuration only if data consistency and write ownership are protected.

**Verify** — Check approved safe write-path test in isolation or authorized environment and expected reads.

**Prevent** — Separate writer and reader settings, verify role after failover and migration.

[multi az db clusters concepts connection management](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts-connection-management.html) · [Aurora.Overview.Endpoints](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Overview.Endpoints.html) · [multi az db clusters concepts](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts.html) · [CHAP_Troubleshooting](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Troubleshooting.html) · [describe db clusters](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-clusters.html)
