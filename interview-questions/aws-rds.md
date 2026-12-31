# AWS RDS and Aurora · 36 interview questions

<!-- expanded-subject: aws-rds -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/aws-rds.md) · [Scenarios and tricky](aws-rds-scenarios-and-tricky.md)

Study by topic. RDS managed DB instances, Multi-AZ DB clusters, read replicas and Aurora have different deployment and endpoint behavior. These original interview responses are not a claim of personal production experience.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](aws-rds-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/aws-rds.md).
- [1. RDS basics, deployment, instance storage and Aurora](#topic-1) · 10 questions · [Basic](#rd101) / [Intermediate](#rd202) / [Advanced](#rd301)
- [2. Connection architecture, subnet groups, authentication and encryption](#topic-2) · 13 questions · [Basic](#rd102) / [Intermediate](#rd201) / [Advanced](#rd302)
- [3. Backups, recovery and cross-Region design](#topic-3) · 4 questions · [Basic](#rd107) / [Intermediate](#rd205) / [Advanced](#rd303)
- [4. Parameter groups, maintenance and safe upgrades](#topic-4) · 6 questions · [Basic](#rd109) / [Intermediate](#rd211) / [Advanced](#rd307)
- [5. Monitoring, performance and cost](#topic-5) · 3 questions · [Intermediate](#rd210) / [Advanced](#rd305)

<a name="topic-1"></a>
## 1. RDS basics, deployment, instance storage and Aurora

**Basic**

<a name="rd101"></a>
### 1. What is Amazon RDS, and what does AWS manage for you?

**Interview answer**

Amazon RDS is a managed relational database service. It lets me run supported engines such as PostgreSQL, MySQL, MariaDB, SQL Server, Oracle and Db2 without maintaining the underlying database host myself. AWS manages infrastructure and offers automated backups, patching and high availability features. I remain responsible for schema, SQL performance, database permissions, network access, configuration and recovery decisions. RDS is managed, not maintenance-free.

**Follow-up — Can you SSH to a normal managed RDS database?**

No; use supported database and AWS management interfaces.

*References:* P0 · Original on a reported topic · [Welcome](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Welcome.html) · [USER_UpgradeDBInstance.Maintenance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_UpgradeDBInstance.Maintenance.html) · [USER_WorkingWithAutomatedBackups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.html) · [E80](../research/INTERVIEW-EXPERIENCES.md#e80)

<a name="rd103"></a>
### 2. What is an RDS DB instance class?

**Interview answer**

The DB instance class determines the compute and memory resources available to a database instance, subject to engine and Region support. I choose based on actual CPU, memory, connections and workload needs rather than always selecting the largest class. Storage performance is a separate dimension, so increasing class size may not fix a disk or query problem. I test performance and cost before and after resizing.

**Follow-up — Is changing class the same as increasing allocated storage?**

No.

*References:* P0 · Documentation-based · [Concepts.DBInstanceClass](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.DBInstanceClass.html) · [Welcome](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Welcome.html)

<a name="rd104"></a>
### 3. What storage options are available for RDS?

**Interview answer**

RDS supports storage types depending on engine, including general-purpose SSD, provisioned IOPS SSD and legacy options. I pick a storage type and allocated size based on capacity, I/O latency, throughput, IOPS and cost. Some RDS instances support storage autoscaling with an upper limit, but it grows storage rather than shrinking it. I monitor free space and I/O pressure independently from CPU.

**Follow-up — Does storage autoscaling automatically increase DB instance CPU?**

No.

*References:* P0 · Documentation-based · [CHAP_Storage](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Storage.html) · [USER_PIOPS.Autoscaling](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIOPS.Autoscaling.html) · [pricing](https://aws.amazon.com/rds/pricing/)

<a name="rd105"></a>
### 4. What is the difference between Single-AZ and Multi-AZ RDS?

**Interview answer**

Single-AZ has one DB instance without a managed standby failover deployment. A traditional Multi-AZ DB instance adds a synchronous standby in another AZ for availability, not normal read scaling. Multi-AZ DB clusters use a writer and two readable instances in three zones with semisynchronous replication. I select deployment type based on failure tolerance, read needs, supported engines and cost.

**Follow-up — Does Multi-AZ eliminate all downtime?**

No; failover and maintenance can cause interruptions.

*References:* P0 · Original on a reported topic · [Concepts.MultiAZ](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.html) · [Concepts.MultiAZSingleStandby](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZSingleStandby.html) · [multi az db clusters concepts](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts.html) · [E82](../research/INTERVIEW-EXPERIENCES.md#e82)

<a name="rd106"></a>
### 5. What is an RDS read replica?

**Interview answer**

A read replica is an additional database instance used to serve reads or support a recovery strategy. RDS DB instance read replicas usually use asynchronous replication, so a replica may be behind its source. I route read-only workloads that tolerate lag there, and keep writes and consistency-critical reads on the writer. A replica can sometimes be promoted through a controlled recovery process, but that is not the same as traditional Multi-AZ automatic failover.

**Follow-up — Can I always read a just-written record from a read replica?**

No; replication lag can exist.

*References:* P0 · Documentation-based · [USER_ReadRepl](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html) · [USER_ReadRepl.Monitoring](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.Monitoring.html)

**Intermediate**

<a name="rd202"></a>
### 6. How does RDS Multi-AZ failover work?

**Interview answer**

For a traditional Multi-AZ DB instance, RDS maintains a standby in another AZ and automatically switches to it for certain failures or maintenance events. It updates the database endpoint DNS target, and existing clients need to reconnect. Actual duration depends on database state and recovery activity; I don't promise zero downtime. I verify RDS events, new connections and safe transaction behavior before declaring recovery.

**Follow-up — Can an automatically failed-over transaction be blindly retried?**

No; the original commit outcome may be ambiguous.

*References:* P1 · Documentation-based · [Concepts.MultiAZSingleStandby](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZSingleStandby.html) · [Concepts.MultiAZ.Failover](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.Failover.html) · [USER_Events](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_Events.html)

<a name="rd203"></a>
### 7. How do you design for read scaling and read-after-write correctness?

**Interview answer**

I identify which reads can tolerate stale data and route those to read replicas or an appropriate reader endpoint. Writes and reads immediately dependent on the write go to the writer unless the database design offers and verifies the required consistency guarantee. I monitor lag and remove unhealthy or lagging read capacity from service under approved controls. Read scaling does not automatically improve write throughput.

**Follow-up — Would you use a lagging replica for a customer's just-updated balance?**

No; use the writer or validated consistency design.

*References:* P1 · Documentation-based · [USER_ReadRepl](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html) · [USER_ReadRepl.Monitoring](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.Monitoring.html) · [multi az db clusters concepts](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts.html) · [multi az db clusters concepts connection management](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts-connection-management.html) · [Aurora.Overview.Endpoints](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Overview.Endpoints.html)

<a name="rd204"></a>
### 8. What is the difference between RDS and Aurora?

**Interview answer**

RDS is the broader managed relational database family, and Aurora is an AWS-designed relational engine compatible with MySQL or PostgreSQL. Traditional RDS instances use their configured instance storage, while Aurora separates cluster storage from database compute and replicates storage across Availability Zones. Aurora uses writer and reader endpoints and its replica behavior differs from ordinary RDS DB instance replicas. I compare compatibility, failover, performance, cost and recovery requirements before choosing.

**Follow-up — Is an RDS Multi-AZ DB cluster the same product as Aurora?**

No; deployment and storage architectures differ.

*References:* P1 · Documentation-based · [Welcome](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Welcome.html) · [Aurora.Overview](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Overview.html) · [Aurora.Replication](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Replication.html) · [Aurora.Overview.Endpoints](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Overview.Endpoints.html)

**Advanced**

<a name="advanced"></a>
<a name="rd301"></a>
### 9. Does Multi-AZ solve read scaling?

**Interview answer**

A traditional Multi-AZ DB instance has a standby for availability. Read replicas and Multi-AZ DB clusters have different read capabilities. I’d identify the exact deployment first. For read-heavy workloads I assess expected lag, reader capacity and routing; for availability I plan automatic failover and client reconnection. A traditional standby isn't a readable replica for the app.

**Follow-up — Can two readable nodes exist in an RDS Multi-AZ DB cluster?**

Yes; the cluster has a writer and two readable instances across three AZs.

*References:* P1 · Documentation-based · [Concepts.MultiAZSingleStandby](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZSingleStandby.html) · [multi az db clusters concepts](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts.html) · [USER_ReadRepl](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html) · [multi az db clusters concepts connection management](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts-connection-management.html)

<a name="rd306"></a>
### 10. How do you cope with storage full or I/O bottlenecks in RDS?

**Interview answer**

I check free storage trend, allocated size, autoscaling ceiling, latency, IOPS and workload behavior. If storage is near exhaustion, I coordinate a safe capacity increase or documented cleanup of unnecessary data under approval, never delete arbitrary database files. For I/O limits I investigate query patterns, instance and volume throughput and storage type before tuning. I verify available space and database health afterward.

**Follow-up — Can RDS storage autoscaling shrink allocated storage later?**

No.

*References:* P1 · Documentation-based · [CHAP_Storage](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Storage.html) · [USER_PIOPS.Autoscaling](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIOPS.Autoscaling.html) · [rds metrics](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-metrics.html) · [USER_LogAccess](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_LogAccess.html)

<a name="topic-2"></a>
## 2. Connection architecture, subnet groups, authentication and encryption

**Basic**

<a name="basic"></a>
<a name="rd102"></a>
### 11. How do you design an application connection to RDS?

**Interview answer**

I’d use the intended database endpoint and port, private connectivity, verified TLS and a scoped application identity. I’d bound the connection pool and plan reconnection during a failover. For example, the database security group can allow traffic from the app security group on its engine port, while the database remains non-public. I test both actual app connectivity and denied access from an unrelated source.

**Follow-up — Would you give an app the master user credentials?**

No, create a least-privilege database identity.

*References:* P0 · Documentation-based · [USER_ConnectToInstance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ConnectToInstance.html) · [USER_VPC.WorkingWithRDSInstanceinaVPC](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_VPC.WorkingWithRDSInstanceinaVPC.html) · [Overview.RDSSecurityGroups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.RDSSecurityGroups.html) · [UsingWithRDS.SSL](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.SSL.html) · [rds proxy](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy.html)

<a name="rd108"></a>
### 12. What is an RDS DB subnet group?

**Interview answer**

A DB subnet group tells RDS which VPC subnets can be used for database placement. For a typical regional RDS DB instance subnet group, I include subnets in at least two Availability Zones, usually private ones. For a Multi-AZ DB cluster I check its separate three-AZ subnet requirements. I verify free IP capacity and correct VPC, while security groups separately control actual traffic.

**Follow-up — Does a subnet group itself permit port 5432 access?**

No.

*References:* P0 · Documentation-based · [USER_VPC.WorkingWithRDSInstanceinaVPC](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_VPC.WorkingWithRDSInstanceinaVPC.html) · [Overview.RDSSecurityGroups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.RDSSecurityGroups.html)

<a name="rd111"></a>
### 13. How do you encrypt RDS data?

**Interview answer**

RDS encryption at rest uses AWS KMS for the supported database deployment, including associated storage, backups and snapshots. TLS protects the application connection in transit. I verify that the actual instance is encrypted, that the key is usable and that the application validates the server certificate. Encryption does not replace private connectivity or database privileges.

**Follow-up — Does encryption at rest automatically protect the network session?**

No.

*References:* P0 · Documentation-based · [Overview.Encryption](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.Encryption.html) · [UsingWithRDS.SSL](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.SSL.html)

<a name="rd112"></a>
### 14. What is RDS Proxy?

**Interview answer**

RDS Proxy is a managed database proxy that can pool and reuse connections between applications and supported RDS or Aurora database engines. It helps workloads with bursts of connections, such as serverless functions, avoid opening too many backend connections. It can also improve connection handling during failover. I still set application limits, monitor proxy waits and handle transaction failures safely.

**Follow-up — Does RDS Proxy cache SQL query results?**

No.

*References:* P0 · Documentation-based · [rds proxy](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy.html) · [rds proxy connections](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy-connections.html)

**Intermediate**

<a name="intermediate"></a>
<a name="rd201"></a>
### 15. Should the app use a fixed IP?

**Interview answer**

I’d use the managed endpoint because its address can change. I’d test how the driver handles DNS caching, stale pooled sessions and reconnection. For a traditional Multi-AZ DB instance, failover changes the underlying endpoint DNS target to the promoted standby. I keep the hostname in application configuration, use proper certificate verification, and don't assume existing database sockets migrate with the DNS name.

**Follow-up — Does the managed endpoint guarantee no connection interruption during failover?**

No.

*References:* P1 · Documentation-based · [Concepts.MultiAZ.Failover](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.Failover.html) · [USER_ConnectToInstance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ConnectToInstance.html) · [multi az db clusters concepts connection management](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts-connection-management.html) · [Aurora.Overview.Endpoints](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Overview.Endpoints.html)

<a name="rd206"></a>
### 16. How do you secure access from EC2 or ECS to an RDS database?

**Interview answer**

I keep the database private and allow the database port from the application security group or approved network source. I check routing and subnet ACLs where relevant, enable TLS verification and give the application a limited database user with credentials from an approved secret mechanism. I do not enable public access or open the database to every IP to solve a timeout.

**Follow-up — Is an IAM role on EC2 enough to connect to a database?**

No; network access and database authentication/authorization must also allow it.

*References:* P1 · Documentation-based · [Overview.RDSSecurityGroups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.RDSSecurityGroups.html) · [USER_VPC.WorkingWithRDSInstanceinaVPC](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_VPC.WorkingWithRDSInstanceinaVPC.html) · [UsingWithRDS.SSL](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.SSL.html) · [USER_ConnectToInstance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ConnectToInstance.html) · [rds secrets manager](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-secrets-manager.html)

<a name="rd207"></a>
### 17. How does IAM database authentication differ from an RDS IAM policy?

**Interview answer**

IAM policies for the RDS service control AWS management actions, such as describing and modifying resources. IAM database authentication can instead authenticate supported MariaDB, MySQL and PostgreSQL database users using a short-lived signed token and appropriate IAM plus database configuration. The resulting session remains subject to database permissions. I use the actual supported endpoint and TLS and avoid generating excessive new connections.

**Follow-up — Does a token's 15-minute validity close an existing session after 15 minutes?**

No; token validity is for establishing the connection.

*References:* P1 · Documentation-based · [UsingWithRDS.IAMDBAuth](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.IAMDBAuth.html) · [UsingWithRDS.IAMDBAuth.Connecting](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.IAMDBAuth.Connecting.html)

<a name="rd208"></a>
### 18. How would you manage and rotate database passwords?

**Interview answer**

I keep passwords out of source code, CI logs and container images. I use Secrets Manager with narrow access, choose supported managed rotation or an approved rotation workflow, and ensure the application can refresh its credentials rather than indefinitely reusing a secret value. I test new and existing connections during planned rotation and avoid sharing credentials while troubleshooting.

**Follow-up — Does rotating the master password automatically rotate every application user's password?**

No.

*References:* P1 · Documentation-based · [rds secrets manager](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-secrets-manager.html) · [rotating secrets](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html) · [rds proxy](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy.html)

<a name="rd209"></a>
### 19. How do you tune RDS connection limits safely?

**Interview answer**

I calculate the total worst-case connection demand from app replicas, workers and per-process pools, leaving headroom for operations and database internals. I compare current connections with wait times, memory and real throughput. I first fix pool leaks, excessive concurrency and retries; I don't blindly increase max_connections because every connection consumes resources. A supported RDS Proxy can help when compatible with the workload.

**Follow-up — If the database has 100 available slots, should four app replicas each use a 100-connection pool?**

No.

*References:* P1 · Documentation-based · [runtime config connection](https://www.postgresql.org/docs/current/runtime-config-connection.html) · [rds proxy connections](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy-connections.html) · [rds proxy](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy.html) · [CHAP_Monitoring](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Monitoring.html)

<a name="rd213"></a>
### 20. How do RDS Proxy pooling and session pinning work?

**Interview answer**

The proxy can reuse backend database connections across compatible client activity. Some database features or session-specific state require a client to stay associated with one backend connection, called pinning. If many sessions are pinned, the proxy has less opportunity to reuse connections, which can increase waits and backend usage. I monitor borrow latency and pinned-connection metrics and review session behavior.

**Follow-up — Does adding a proxy always reduce backend connections dramatically?**

No; pinning and workload patterns matter.

*References:* P1 · Documentation-based · [rds proxy](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy.html) · [rds proxy pinning](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy-pinning.html) · [rds proxy connections](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy-connections.html) · [rds proxy.monitoring](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy.monitoring.html)

<a name="rd214"></a>
### 21. How do you identify which database endpoint an application should use?

**Interview answer**

I establish the exact deployment first. A traditional RDS Multi-AZ DB instance has a managed instance endpoint that follows failover; a read replica has its own endpoint. A Multi-AZ DB cluster or Aurora cluster can expose separate writer and reader endpoints and individual instance endpoints. I direct write traffic to the intended writer and lag-tolerant reads to the reader path, with failover-aware clients.

**Follow-up — Does a reader endpoint guarantee statement-level balancing over every query?**

No; endpoint routing is normally connection-based.

*References:* P1 · Documentation-based · [USER_ConnectToInstance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ConnectToInstance.html) · [Concepts.MultiAZSingleStandby](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZSingleStandby.html) · [multi az db clusters concepts connection management](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts-connection-management.html) · [Aurora.Overview.Endpoints](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Overview.Endpoints.html)

**Advanced**

<a name="rd302"></a>
### 22. How would you handle a database connection storm?

**Interview answer**

I correlate connection counts, proxy borrow latency, database health and application rollout or retry behavior. I reduce unnecessary connection concurrency, set bounded pools and backoff with jitter, and protect the database from retry amplification. If the workload fits, I use RDS Proxy with sufficient backend capacity headroom. I monitor actual successful transactions, not only a lower connection count.

**Follow-up — Is restarting all app pods simultaneously a good general fix?**

No; it can create another burst of connections.

*References:* P1 · Documentation-based · [rds proxy](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy.html) · [rds proxy connections](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy-connections.html) · [rds proxy.monitoring](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy.monitoring.html) · [rds proxy pinning](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy-pinning.html) · [rds metrics](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-metrics.html)

<a name="rd309"></a>
### 23. What should you do when an RDS KMS key becomes unavailable?

**Interview answer**

I check database events, encryption configuration and approved KMS key state with the owner. Some eligible RDS instances may enter a recoverable state, while certain deployments can become terminally inaccessible. I restore intended key access promptly when possible and follow documented recovery state rules; if in-place recovery is unavailable I use a verified recoverable snapshot or backup with authorized key access. I never delete or replace a key to troubleshoot.

**Follow-up — Can changing the configured KMS key in place decrypt an already encrypted RDS instance?**

No; use an approved migration or restore design.

*References:* P1 · Documentation-based · [Overview.Encryption](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.Encryption.html) · [USER_RestoreFromSnapshot](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_RestoreFromSnapshot.html) · [USER_CopySnapshot](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_CopySnapshot.html)

<a name="topic-3"></a>
## 3. Backups, recovery and cross-Region design

**Basic**

<a name="rd107"></a>
### 24. What are automated backups and manual snapshots?

**Interview answer**

Automated backups retain database backups and transaction information for a configured period and enable point-in-time recovery. A manual DB snapshot is a recovery point that stays until it is deleted under applicable controls; it is not a continuously updated backup. I choose retention based on recovery requirements and verify restorations. Restoring creates a new database resource rather than rewriting a running database automatically.

**Follow-up — Does changing automated backup retention delete every manual snapshot?**

No.

*References:* P0 · Documentation-based · [USER_WorkingWithAutomatedBackups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.html) · [USER_CreateSnapshot](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_CreateSnapshot.html) · [USER_WorkingWithAutomatedBackups.BackupRetention](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.BackupRetention.html) · [USER_RestoreFromSnapshot](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_RestoreFromSnapshot.html)

**Intermediate**

<a name="rd205"></a>
### 25. How does point-in-time recovery work?

**Interview answer**

Point-in-time recovery uses retained automated backups and transaction logs to restore the database to an eligible time within its recovery window. I identify the last safe timestamp, verify earliest and latest restorable time, and restore to a new database with a planned network and parameter configuration. I validate data and reconcile later legitimate writes before cutover. Recovery to a point in time is not the same as reversing just one bad SQL statement.

**Follow-up — Can PITR guarantee a restore to any date in the past?**

No; it is limited by retention and the actual available recovery range.

*References:* P1 · Documentation-based · [USER_PIT](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html) · [USER_WorkingWithAutomatedBackups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.html) · [USER_WorkingWithAutomatedBackups.BackupRetention](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.BackupRetention.html)

**Advanced**

<a name="rd303"></a>
### 26. How would you design RDS disaster recovery across Regions?

**Interview answer**

I agree the target recovery point and recovery time, then choose supported cross-region automated backup replication, cross-region snapshot copies or read replicas based on those goals. I verify destination KMS, network, credentials, application dependencies and recovery procedures. Availability across AZs and disaster recovery across Regions solve different failure scopes. I rehearse recovery and reconcile changes before failback.

**Follow-up — Does traditional Multi-AZ protect against an entire Region outage?**

No.

*References:* P1 · Documentation-based · [USER_ReplicateBackups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReplicateBackups.html) · [USER_ReadRepl](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html) · [USER_CopySnapshot](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_CopySnapshot.html) · [USER_PIT](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html) · [Overview.Encryption](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.Encryption.html)

<a name="rd304"></a>
### 27. How do you recover from an accidental destructive SQL change?

**Interview answer**

I stop further harmful operations through approved incident controls and preserve evidence. I identify the exact transaction time, assess whether targeted correction is safe, and restore a separate database to a verified pre-incident point if required. I validate affected data and reconcile subsequent legitimate writes instead of indiscriminately replacing production. I coordinate the cutover and keep rollback to the original preserved database.

**Follow-up — Should you immediately overwrite the live database with an old snapshot?**

No; restore separately and validate first.

*References:* P1 · Documentation-based · [USER_PIT](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html) · [USER_RestoreFromSnapshot](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_RestoreFromSnapshot.html) · [USER_WorkingWithAutomatedBackups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html)

<a name="topic-4"></a>
## 4. Parameter groups, maintenance and safe upgrades

**Basic**

<a name="rd109"></a>
### 28. What is an RDS parameter group?

**Interview answer**

A parameter group is a collection of database engine settings applied to supported instances or clusters. It lets me manage settings such as logging or resource limits without modifying system files directly. Some parameters take effect dynamically and others require a restart; I check the engine family and apply status. I use a dedicated custom group when testing changes, because changing a shared group can affect multiple databases.

**Follow-up — Can I use a PostgreSQL parameter group with MySQL?**

No.

*References:* P0 · Documentation-based · [USER_WorkingWithParamGroups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithParamGroups.html) · [parameter groups overview](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/parameter-groups-overview.html)

<a name="rd110"></a>
### 29. What is an RDS option group?

**Interview answer**

An option group enables optional engine-specific features supported by RDS, such as integrations or capabilities for certain database engines. I distinguish it from a parameter group, which tunes engine settings. Option availability and compatibility depend on the engine and version; some options persist or have constraints on removal. I check the documented impact before adding, removing or upgrading options.

**Follow-up — Are option groups equally relevant for every RDS engine?**

No.

*References:* P0 · Documentation-based · [USER_WorkingWithOptionGroups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithOptionGroups.html)

**Intermediate**

<a name="rd211"></a>
### 30. How do you perform an RDS engine upgrade?

**Interview answer**

I first review engine versions, application and extension compatibility, support windows, parameter and option groups, and maintenance impact. I validate a restored test environment or supported blue/green deployment before scheduling production. I capture recovery points and a cutover/rollback plan. Engine upgrades may cause downtime and cannot always be downgraded in place, so I verify data and critical queries after the change.

**Follow-up — Would you rely on pressing downgrade after a major upgrade fails?**

No; plan a separate tested recovery path.

*References:* P1 · Documentation-based · [USER_UpgradeDBInstance.Upgrading](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_UpgradeDBInstance.Upgrading.html) · [USER_UpgradeDBInstance.Maintenance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_UpgradeDBInstance.Maintenance.html) · [blue green deployments](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/blue-green-deployments.html) · [USER_UpgradeDBInstance.PostgreSQL](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_UpgradeDBInstance.PostgreSQL.html)

<a name="rd212"></a>
### 31. What is an RDS maintenance window?

**Interview answer**

The maintenance window is when eligible scheduled maintenance operations can occur. I inspect pending changes and release calendars rather than assuming every change waits for that window: some immediate modifications or urgent maintenance can happen differently. I communicate expected impact, validate backup and recovery readiness, and monitor RDS events and application health afterward.

**Follow-up — Does choosing Multi-AZ guarantee all maintenance is uninterrupted?**

No.

*References:* P1 · Documentation-based · [USER_UpgradeDBInstance.Maintenance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_UpgradeDBInstance.Maintenance.html) · [USER_UpgradeDBInstance.Upgrading](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_UpgradeDBInstance.Upgrading.html) · [USER_Events](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_Events.html)

<a name="rd215"></a>
### 32. How do you change RDS parameters with minimal risk?

**Interview answer**

I inspect engine family, parameter scope and whether the parameter is dynamic or static. I create or use a dedicated test group, measure expected effect, review which instances share it and schedule any restart under change control. After applying, I verify actual engine setting and pending-reboot status. I keep saved prior values and a planned rollback instead of blindly editing defaults.

**Follow-up — Does pending-reboot mean the setting is already active?**

No; inspect the effective setting and apply status.

*References:* P1 · Documentation-based · [USER_WorkingWithParamGroups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithParamGroups.html) · [parameter groups overview](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/parameter-groups-overview.html) · [multi az db clusters concepts](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts.html)

**Advanced**

<a name="rd307"></a>
### 33. How would you keep RDS upgrade or migration downtime low?

**Interview answer**

For a supported engine and change I consider blue/green deployment, which creates a synchronized green environment for testing while production remains blue. I verify replication health, data compatibility and app behavior, then schedule the managed switchover with monitoring and a fallback plan. Switchover can interrupt connections; after writes go to green, rolling back may require reconciliation. I don't treat it as automatic zero-downtime rollback.

**Follow-up — Can every engine or upgrade use RDS Blue/Green Deployments?**

No; verify current engine/version and deployment support.

*References:* P1 · Documentation-based · [blue green deployments](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/blue-green-deployments.html) · [blue green deployments switching](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/blue-green-deployments-switching.html) · [USER_UpgradeDBInstance.Upgrading](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_UpgradeDBInstance.Upgrading.html) · [USER_WorkingWithAutomatedBackups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.html)

<a name="topic-5"></a>
## 5. Monitoring, performance and cost

**Intermediate**

<a name="rd210"></a>
### 34. How do you monitor RDS performance?

**Interview answer**

I use CloudWatch metrics such as CPU utilization, free memory, free storage, connections and storage latency. Enhanced Monitoring provides operating-system metrics where configured, while CloudWatch Database Insights helps examine database load by waits and SQL statements where supported. I correlate RDS events and logs with application latency and errors. One high metric is a clue, not a diagnosis.

**Follow-up — Does high CPU automatically mean the instance is undersized?**

No; examine query load and changes first.

*References:* P1 · Documentation-based · [rds metrics](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-metrics.html) · [USER_Monitoring.OS](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_Monitoring.OS.html) · [Database Insights](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Database-Insights.html) · [USER_DatabaseInsights](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_DatabaseInsights.html) · [USER_LogAccess](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_LogAccess.html) · [USER_Events](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_Events.html)

**Advanced**

<a name="rd305"></a>
### 35. How do you diagnose slow RDS queries before increasing instance size?

**Interview answer**

I correlate application latency with database load, waits, CPU, memory, I/O, connections and lock behavior. I identify slow query patterns and recent changes, then work with the owner to review bounded execution plans and indexes in a safe environment. If resource constraints remain after query or connection improvements, I consider measured scaling. I verify actual user operations, latency and errors.

**Follow-up — Would you run EXPLAIN ANALYZE on an unknown destructive statement in production?**

No; it can execute the statement. Use safe review and approved testing.

*References:* P1 · Documentation-based · [Database Insights](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Database-Insights.html) · [USER_DatabaseInsights](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_DatabaseInsights.html) · [rds metrics](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-metrics.html) · [USER_Monitoring.OS](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_Monitoring.OS.html) · [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html)

<a name="rd308"></a>
### 36. How do you reduce RDS cost without risking availability or data?

**Interview answer**

I review actual utilization and cost by class, storage, IOPS, backups, additional replicas, data transfer and optional features. I rightsize based on sustained demand and peak headroom, clean up unused test resources only with owner approval, and consider applicable pricing options for predictable workloads. I do not remove a required standby or backup simply because it costs money. I verify reliability and recovery after changes.

**Follow-up — Does stopping an eligible DB instance remove all its costs?**

No; storage and backups can continue to incur charges.

*References:* P1 · Documentation-based · [pricing](https://aws.amazon.com/rds/pricing/) · [Concepts.DBInstanceClass](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.DBInstanceClass.html) · [CHAP_Storage](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Storage.html) · [USER_WorkingWithAutomatedBackups.BackupRetention](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.BackupRetention.html) · [Database Insights](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Database-Insights.html)

## Quick revision

- [What is Amazon RDS, and what does AWS manage for you?](#rd101) · [How does RDS Multi-AZ failover work?](#rd202) · [Does Multi-AZ solve read scaling?](#rd301)
- [How do you design an application connection to RDS?](#rd102) · [Should the app use a fixed IP?](#rd201) · [How would you handle a database connection storm?](#rd302)
- [What are automated backups and manual snapshots?](#rd107) · [How does point-in-time recovery work?](#rd205) · [How would you design RDS disaster recovery across Regions?](#rd303)
- [What is an RDS parameter group?](#rd109) · [How do you perform an RDS engine upgrade?](#rd211) · [How would you keep RDS upgrade or migration downtime low?](#rd307)
- [How do you monitor RDS performance?](#rd210) · [How do you diagnose slow RDS queries before increasing instance size?](#rd305)

## References

Official technical references reviewed in this chapter.

- [Welcome](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Welcome.html)
- [Concepts.DBInstanceClass](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.DBInstanceClass.html)
- [CHAP_Storage](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Storage.html)
- [USER_PIOPS.Autoscaling](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIOPS.Autoscaling.html)
- [Concepts.MultiAZ](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.html)
- [Concepts.MultiAZSingleStandby](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZSingleStandby.html)
- [multi az db clusters concepts](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts.html)
- [Concepts.MultiAZ.Failover](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.Failover.html)
- [USER_ReadRepl](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html)
- [USER_ReadRepl.Monitoring](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.Monitoring.html)
- [USER_WorkingWithAutomatedBackups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.html)
- [USER_CreateSnapshot](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_CreateSnapshot.html)
- [USER_RestoreFromSnapshot](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_RestoreFromSnapshot.html)
- [USER_PIT](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html)
- [USER_WorkingWithAutomatedBackups.BackupRetention](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.BackupRetention.html)
- [USER_WorkingWithParamGroups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithParamGroups.html)
- [USER_WorkingWithOptionGroups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithOptionGroups.html)
- [USER_VPC.WorkingWithRDSInstanceinaVPC](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_VPC.WorkingWithRDSInstanceinaVPC.html)
- [Overview.RDSSecurityGroups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.RDSSecurityGroups.html)
- [USER_ConnectToInstance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ConnectToInstance.html)
- [UsingWithRDS.SSL](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.SSL.html)
- [UsingWithRDS.IAMDBAuth](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.IAMDBAuth.html)
- [UsingWithRDS.IAMDBAuth](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.IAMDBAuth.html)
- [rds secrets manager](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-secrets-manager.html)
- [Overview.Encryption](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.Encryption.html)
- [rds proxy](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy.html)
- [rds proxy.monitoring](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy.monitoring.html)
- [rds proxy pinning](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy-pinning.html)
- [rds proxy connections](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy-connections.html)
- [CHAP_Monitoring](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Monitoring.html)
- [rds metrics](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-metrics.html)
- [USER_Monitoring.OS](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_Monitoring.OS.html)
- [Database Insights](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Database-Insights.html)
- [USER_PerfInsights](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PerfInsights.html)
- [USER_Events](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_Events.html)
- [USER_UpgradeDBInstance.Maintenance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_UpgradeDBInstance.Maintenance.html)
- [USER_UpgradeDBInstance.Upgrading](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_UpgradeDBInstance.Upgrading.html)
- [blue green deployments](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/blue-green-deployments.html)
- [CHAP_Troubleshooting](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Troubleshooting.html)
- [pricing](https://aws.amazon.com/rds/pricing/)
- [runtime config connection](https://www.postgresql.org/docs/current/runtime-config-connection.html)
- [USER_LogAccess](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_LogAccess.html)
- [UsingWithRDS.SSL certificate rotation](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.SSL-certificate-rotation.html)
- [USER_RenameInstance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_RenameInstance.html)
- [USER_DeleteInstance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_DeleteInstance.html)
- [USER_ReplicateBackups](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReplicateBackups.html)
- [Aurora.Overview](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Overview.html)
- [Aurora.Overview.Endpoints](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Overview.Endpoints.html)
- [Aurora.Replication](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Replication.html)
- [Aurora.Managing.Backups](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Managing.Backups.html)
- [multi az db clusters concepts connection management](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts-connection-management.html)
- [parameter groups overview](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/parameter-groups-overview.html)
- [USER_LogAccess.Procedural.UploadtoCloudWatch](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_LogAccess.Procedural.UploadtoCloudWatch.html)
- [blue green deployments switching](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/blue-green-deployments-switching.html)
- [USER_CopySnapshot](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_CopySnapshot.html)
- [rotating secrets](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html)
- [UsingWithRDS.IAMDBAuth.Connecting](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.IAMDBAuth.Connecting.html)
- [USER_UpgradeDBInstance.PostgreSQL](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_UpgradeDBInstance.PostgreSQL.html)
- [monitoring stats](https://www.postgresql.org/docs/current/monitoring-stats.html)
- [USER_DatabaseInsights](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_DatabaseInsights.html)
- [describe events](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-events.html)
- [describe db instances](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instances.html)
- [describe secret](https://docs.aws.amazon.com/cli/latest/reference/secretsmanager/describe-secret.html)
- [describe db proxy target groups](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-proxy-target-groups.html)
- [describe db parameters](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-parameters.html)
- [describe db engine versions](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-engine-versions.html)
- [describe db instance automated backups](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-instance-automated-backups.html)
- [describe db clusters](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-db-clusters.html)

[Home](../README.md) · [Concepts](aws-rds.md) · [Scenarios and tricky](aws-rds-scenarios-and-tricky.md) · [Debug](../cheatsheets/aws-rds.md)
