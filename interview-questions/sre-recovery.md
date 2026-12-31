# Backups and disaster recovery · 25 interview questions

<!-- expanded-subject: sre-recovery -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/sre-recovery.md) · [Scenarios and tricky](sre-recovery-scenarios-and-tricky.md)

This chapter starts with business-defined recovery objectives, then moves to backup consistency, testing, architecture, controlled cutover and resilience. All examples use hypothetical systems and synthetic data. Explain why you choose a recovery method and what evidence proves it worked, rather than claiming professional DR incidents you have not owned.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](sre-recovery-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/sre-recovery.md).
- [1. Recovery objectives and service continuity](#topic-1) · 6 questions · [Basic](#dr101) / [Intermediate](#dr203) / [Advanced](#dr305)
- [2. Backups, snapshots, retention and consistent restores](#topic-2) · 9 questions · [Basic](#dr103) / [Intermediate](#dr204) / [Advanced](#dr301)
- [3. Replication, disaster recovery architecture and traffic handover](#topic-3) · 8 questions · [Basic](#dr106) / [Intermediate](#dr201) / [Advanced](#dr302)
- [4. Backup security and independent recovery access](#topic-4) · 2 questions · [Basic](#dr107) / [Intermediate](#dr208)

<a name="topic-1"></a>
## 1. Recovery objectives and service continuity

**Basic**

<a name="basic"></a>
<a name="dr101"></a>
### 1. How do you translate recovery goals into a backup plan?

**Interview answer**

I first ask the business how much data loss is acceptable and how long a critical service can be unavailable. The recovery point objective, or RPO, is the maximum acceptable age of the recovered data. The recovery time objective, or RTO, is the target for restoring the service after disruption. A quote API might need no more than 5 minutes of lost transactions and 30 minutes of outage. I would design data protection, dependency recovery and cutover around those targets, then rehearse and measure both.

**Follow-up — Who sets the objectives?**

The service and business owners agree on impact and constraints; engineers demonstrate a feasible recovery design.

*References:* P0 · Original on a reported topic · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html) · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [business continuity plan bcp](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/business-continuity-plan-bcp.html) · [E101](../research/INTERVIEW-EXPERIENCES.md#e101)

<a name="dr102"></a>
### 2. How are high availability, disaster recovery and business continuity different?

**Interview answer**

High availability keeps a workload functioning through component failures, while disaster recovery restores it after an outage beyond its normal redundancy. Business continuity is broader and includes people, processes, communications and alternative ways to operate. A database across two availability zones can help during a zone failure; a separate backup copy and recovery environment help if a wider event damages the workload. I choose the boundary based on what we must survive.

**Follow-up — Can a service be highly available but poorly recoverable?**

Yes. Two live replicas can share a destructive failure or lack a usable recovery point.

*References:* P0 · Original on a reported topic · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html) · [business continuity plan bcp](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/business-continuity-plan-bcp.html) · [E103](../research/INTERVIEW-EXPERIENCES.md#e103)

<a name="dr108"></a>
### 3. What belongs in a complete recovery plan besides data?

**Interview answer**

I include software artifacts, infrastructure configuration, networking, certificates, access roles, dependency order, secrets and key recovery, plus a documented decision and communication process. Restoring a database is not enough when the application code or identity provider is unavailable. For example, the recovery environment should have access to a compatible application build and DNS routing as well as a valid database endpoint.

**Follow-up — Should plaintext credentials be committed into the DR IaC repository?**

No. Use access-controlled secret mechanisms and test recovery access independently.

*References:* P0 · Documentation-based · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html) · [business continuity plan bcp](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/business-continuity-plan-bcp.html) · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)

**Intermediate**

<a name="dr203"></a>
### 4. How do you measure achieved RTO and RPO during a drill?

**Interview answer**

I record the agreed incident start or disruption point, the latest consistent recovery point, and the time the defined service acceptance check passes. If the outage began at 10:00, the latest recovered valid transaction is at 09:57 and the service passes at 10:28, the observed data gap is 3 minutes and elapsed recovery is 28 minutes. I compare both against their objectives and record what wasn't tested.

**Follow-up — If restore job succeeded at 10:15 but customers couldn't transact until 10:28, which matters?**

The service acceptance time, 10:28, for end-to-end RTO; track restore-job duration separately.

*References:* P1 · Documentation-based · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html) · [restore testing](https://docs.aws.amazon.com/aws-backup/latest/devguide/restore-testing.html)

<a name="dr209"></a>
### 5. How do you recover dependencies in the correct order?

**Interview answer**

I map critical dependencies and define a recovery graph rather than firing every task at once. For example, restore networking and identity access, then databases and queues, then compatible application services, validate the end-to-end business transaction and only then route customer traffic. Where possible, pre-provision essentials and run independent steps in parallel. A hidden dependency on the failed regional control plane can destroy the whole schedule.

**Follow-up — How would you handle services that depend on each other?**

Define bootstrap and readiness stages, use safe degraded modes if supported, and test the actual dependency cycle.

*References:* P1 · Documentation-based · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html) · [business continuity plan bcp](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/business-continuity-plan-bcp.html) · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)

**Advanced**

<a name="dr305"></a>
### 6. How do you balance disaster recovery cost and reliability?

**Interview answer**

I classify services by business impact and compare the measured time and data gap of each recovery option with its continuing cost. A lower priority reporting workload might use backup and restore while a critical transactional system needs warm standby or a more resilient architecture. I include replication, storage, idle compute, licensing, rehearsals and recovery operational effort in the comparison. A costly design is justified only if it actually meets the business need.

**Follow-up — Should every service use multi-region active-active?**

No. It can add significant cost and complex failure modes; use where the impact and objectives justify it.

*References:* P1 · Documentation-based · [business continuity plan bcp](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/business-continuity-plan-bcp.html) · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [multi region architecture](https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture/multi-region-architecture.html)

<a name="topic-2"></a>
## 2. Backups, snapshots, retention and consistent restores

**Basic**

<a name="dr103"></a>
### 7. What are full, incremental and differential backups?

**Interview answer**

A full backup captures the complete selected dataset. A traditional incremental captures changes since the previous backup; a differential captures changes since the last full backup. Restore chains differ: traditional increments may require the full backup and all later increments, whereas a differential typically needs the full backup and the chosen differential. A managed service can hide this chaining; an EBS snapshot is incremental in storage but provides a complete usable volume recovery point.

**Follow-up — Does incremental mean only changed files?**

Not necessarily; some products track changed blocks or use another internal representation.

*References:* P0 · Documentation-based · [ebs snapshots](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html) · [continuous archiving](https://www.postgresql.org/docs/18/continuous-archiving.html) · [app pgbasebackup](https://www.postgresql.org/docs/18/app-pgbasebackup.html)

<a name="dr104"></a>
### 8. What is a snapshot and how is it different from a logical database dump?

**Interview answer**

A volume snapshot captures the stored blocks of a volume at a point in time. A logical dump exports database definitions and data so they can be rebuilt in a compatible database. A snapshot is useful for fast whole-volume recovery; a dump is useful for selectively restoring database objects. Neither automatically gives application-consistent recovery across independent stores. I would use database-supported methods and choose based on the restore need.

**Follow-up — Can a pg_dump archive be replayed with PostgreSQL WAL for PITR?**

No. Continuous archive recovery needs a compatible physical base backup and the required WAL sequence.

*References:* P0 · Documentation-based · [ebs snapshots](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html) · [ebs creating snapshot](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-creating-snapshot.html) · [app pgrestore](https://www.postgresql.org/docs/current/app-pgrestore.html) · [continuous archiving](https://www.postgresql.org/docs/18/continuous-archiving.html)

<a name="dr105"></a>
### 9. What is point-in-time recovery?

**Interview answer**

Point-in-time recovery restores data to a specific recoverable moment, often by using a base backup plus a continuous transaction log sequence. If a bad update committed at 14:10, I might recover to a validated point just before it in a separate database. That lets me inspect the recovered records without immediately replacing the live source. I must check the actual available recovery window and how later legitimate changes will be reconciled.

**Follow-up — Does PITR guarantee the exact requested time?**

Only if the target is supported and the necessary backup and log history exist; verify which point was reached.

*References:* P0 · Documentation-based · [continuous archiving](https://www.postgresql.org/docs/18/continuous-archiving.html) · [USER_PIT](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html) · [AutomatedBackups.PiTR](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/AutomatedBackups.PiTR.html)

<a name="dr109"></a>
### 10. What is backup retention?

**Interview answer**

Retention determines how long recovery points remain available and which versions are removed over time. It must cover realistic detection delays, business needs and applicable data retention obligations, not just storage cost. If corruption goes unnoticed for three weeks, a seven-day retention window is not enough to recover before it. I set tiered retention, verify dependency chains and use authorized lifecycle rules.

**Follow-up — Is longer retention always better?**

No. Balance recoverability, cost, data minimization and applicable obligations; seek policy-owner approval.

*References:* P0 · Documentation-based · [vault lock](https://docs.aws.amazon.com/aws-backup/latest/devguide/vault-lock.html) · [continuous archiving](https://www.postgresql.org/docs/18/continuous-archiving.html) · [delete marker replication](https://docs.aws.amazon.com/AmazonS3/latest/userguide/delete-marker-replication.html)

**Intermediate**

<a name="dr204"></a>
### 11. How do you choose the backup frequency for a strict RPO?

**Interview answer**

I work backward from the maximum data-loss window. With a 15-minute RPO, making a backup every 15 minutes is not sufficient by itself: failed jobs, completion lag, replication delays and unusable copies can increase the actual gap. I choose a suitable continuous log or frequent backup method, monitor the newest verified recoverable timestamp, and alert before exceeding the objective. The restore drill tells me whether the protection path really works.

**Follow-up — What would you monitor on the destination?**

Latest recoverable point, copy completion, lag, recovery point integrity and recent restore test status.

*References:* P1 · Documentation-based · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html) · [continuous archiving](https://www.postgresql.org/docs/18/continuous-archiving.html) · [restore testing](https://docs.aws.amazon.com/aws-backup/latest/devguide/restore-testing.html)

<a name="dr205"></a>
### 12. What is crash consistency versus application consistency?

**Interview answer**

A crash-consistent backup represents the storage state as if a machine lost power. A database may recover using its own journal, but in-memory changes and cross-service relationships are not guaranteed. Application consistency coordinates the application or database backup procedure so data is in a valid recoverable state. With multiple volumes I use the supported grouped-snapshot or database mechanism and test the result. I don't call a single snapshot an application-level guarantee.

**Follow-up — Does pausing writes always solve distributed consistency?**

No. Coordinate all relevant writers and stores or use a valid transaction and reconciliation design.

*References:* P1 · Documentation-based · [ebs creating snapshot](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-creating-snapshot.html) · [continuous archiving](https://www.postgresql.org/docs/18/continuous-archiving.html)

<a name="dr206"></a>
### 13. How would you choose logical dumps versus physical backup and WAL archiving for PostgreSQL?

**Interview answer**

I use a logical dump when I need selected tables, portable definitions or a supported migration between versions. A physical base backup plus archived WAL is for whole-cluster recovery and point-in-time restoration. For a critical self-managed database I might keep physical backups and WAL for rapid DR, plus periodic logical exports for scoped recovery. I check compatible server versions, required extensions, roles and tablespace layout in an isolated restore.

**Follow-up — Can I restore a logical dump without reviewing its contents?**

Not from an untrusted source. Restore can run SQL and other code; review and use a restricted isolated environment.

*References:* P1 · Documentation-based · [app pgrestore](https://www.postgresql.org/docs/current/app-pgrestore.html) · [continuous archiving](https://www.postgresql.org/docs/18/continuous-archiving.html) · [app pgbasebackup](https://www.postgresql.org/docs/18/app-pgbasebackup.html)

<a name="dr207"></a>
### 14. How do you verify that a backup is restorable?

**Interview answer**

I first check backup status, recovery point metadata, expected scope and checksums or manifests where supported. Then I actually restore into a segregated environment, bring up the service with correct compatible configuration, validate data and run representative business transactions. A backup-verification utility can detect missing or changed files, but cannot prove every application invariant. I record restore time and recovery point, then handle temporary resources under policy.

**Follow-up — Is comparing row counts enough?**

No. Incorrect values, missing relationships or duplicates can keep counts equal; check business invariants and representative records too.

*References:* P1 · Documentation-based · [app pgverifybackup](https://www.postgresql.org/docs/18/app-pgverifybackup.html) · [restore testing](https://docs.aws.amazon.com/aws-backup/latest/devguide/restore-testing.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html)

**Advanced**

<a name="advanced"></a>
<a name="dr301"></a>
### 15. Why is replication insufficient by itself?

**Interview answer**

Replication helps maintain current data in another place, but a mistaken update or corruption can be copied to that place too. Shared credentials or a shared control plane may also expose both sites to the same failure. I use independent, protected recovery points with enough retention, separate access and rehearsed restoration. For example, a replica may help during a server outage, while a prior known-good backup helps recover an accidental deletion.

**Follow-up — Do synchronous writes eliminate this concern?**

No. They can replicate the bad change just as reliably as a good change.

*References:* P1 · Documentation-based · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [delete marker replication](https://docs.aws.amazon.com/AmazonS3/latest/userguide/delete-marker-replication.html) · [StopRansomware Guide%20508.pdf](https://www.cisa.gov/sites/default/files/2025-03/StopRansomware-Guide%20508.pdf)

<a name="topic-3"></a>
## 3. Replication, disaster recovery architecture and traffic handover

**Basic**

<a name="dr106"></a>
### 16. What is the difference between synchronous and asynchronous replication?

**Interview answer**

With synchronous replication, a write is acknowledged according to a configured remote acknowledgment guarantee; it can improve durability but may add latency or reduce availability during link failure. Asynchronous replication allows the primary to acknowledge before the remote copy has caught up, so it can be faster but there may be a data-loss window. I verify the actual acknowledgment semantics and replica lag rather than just assuming the product name guarantees zero loss.

**Follow-up — Why keep backups even if writes are synchronously replicated?**

Incorrect writes can still reach both replicas; separate recoverable history is needed.

*References:* P0 · Documentation-based · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [multi region architecture](https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture/multi-region-architecture.html)

**Intermediate**

<a name="intermediate"></a>
<a name="dr201"></a>
### 17. When would you choose warm standby?

**Interview answer**

I choose warm standby when a backup-only rebuild cannot reliably meet the service RTO, but operating two fully scaled live sites is unnecessary. The recovery site runs a smaller functional application stack and keeps data replicated. During failover I validate the data, scale the standby and switch traffic. I measure startup and scaling delay, replication lag and dependency readiness before stating the design meets its targets.

**Follow-up — What is the difference from pilot light?**

Pilot light keeps essential components available but must start or deploy more application infrastructure; warm standby already runs a functional smaller stack.

*References:* P1 · Documentation-based · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html)

<a name="dr202"></a>
### 18. Compare the four common disaster recovery strategies.

**Interview answer**

Backup and restore stores data and deployable artifacts for reconstruction. Pilot light maintains critical data and core services while other components are started when needed. Warm standby runs a smaller complete service ready to scale. Active-active serves traffic from multiple live sites. These generally trade higher steady cost and complexity for shorter recovery objectives. I pick based on tested workload recovery, including data corruption, not a generic vendor chart.

**Follow-up — Which approach is always cheapest?**

Backup and restore often has lower standing cost, but actual storage, capacity, licensing and recovery costs must be estimated.

*References:* P1 · Original on a reported topic · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html) · [multi region architecture](https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture/multi-region-architecture.html) · [E102](../research/INTERVIEW-EXPERIENCES.md#e102)

<a name="dr210"></a>
### 19. How do planned switchover and emergency failover differ?

**Interview answer**

A planned switchover is a controlled change in serving site, ideally after write quiescence or a coordinated handover and verified synchronization. An emergency failover responds to an unavailable or unhealthy primary, possibly with some data lag. I check the source of truth and recovery point, prevent competing writes, validate the standby, then move traffic. The decision must balance service loss against integrity.

**Follow-up — Does switching DNS promote the database?**

No. Database ownership and routing are separate steps; both must be coordinated.

*References:* P1 · Documentation-based · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html) · [dns failover types](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover-types.html)

<a name="dr211"></a>
### 20. What should a failback plan include?

**Interview answer**

Failback returns service to a recovered site after failover. I treat the current serving site as authoritative, rebuild or re-seed the original site safely, synchronize data, check integrity and capacity, and plan a controlled traffic and write handover. If verification fails, stay on the healthy recovery site. Merely bringing the old primary back online is not permission to accept writes.

**Follow-up — Can failback happen automatically as soon as health checks pass?**

Usually don't assume so. Reconciliation, write ownership and application readiness must be proven first.

*References:* P1 · Documentation-based · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html) · [best practices dns](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/best-practices-dns.html)

**Advanced**

<a name="dr302"></a>
### 21. How do active-active systems avoid conflicting writes?

**Interview answer**

An active-active application must decide which writes can happen in more than one location. Some workloads partition ownership by key or region; some use a single writer or quorum-based coordination; some support well-defined conflict resolution. During a partition, I prioritize the consistency required by the business rather than promising that every site can always accept writes. Test duplicate requests, partitions and reconciliation with realistic traffic.

**Follow-up — Can a global load balancer solve data consistency?**

No. It routes requests; the application and data layer must enforce write and conflict rules.

*References:* P1 · Documentation-based · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html) · [multi region architecture](https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture/multi-region-architecture.html)

<a name="dr303"></a>
### 22. How do DNS failover, TTL and client retries affect RTO?

**Interview answer**

DNS can redirect new lookups toward a recovery site, but existing cached records or long-lived connections can remain on previous endpoints. Health checks are also only as good as the endpoint and dependency signals they measure. I use an appropriate TTL chosen ahead of time, design clients with bounded retries and reconnection, and validate from several real access points. I include the observed traffic transition in the end-to-end RTO.

**Follow-up — Does a 60-second TTL guarantee every client moves within 60 seconds?**

No. Resolver behavior, client caching, health detection and long-lived sessions can vary.

*References:* P1 · Documentation-based · [best practices dns](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/best-practices-dns.html) · [dns failover types](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover-types.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html)

<a name="dr304"></a>
### 23. How do you design recovery for a region-wide loss without depending on that region?

**Interview answer**

I identify everything recovery requires: data copies, infrastructure state, software artifacts, keys and secret references, service quotas, DNS, networking and operational access. I keep enough of those prerequisites reachable independently of the primary and test the recovery path using that failure assumption. I avoid requiring a new resource or control-plane action in the unavailable region during recovery. The exact architecture follows the workload RTO and RPO.

**Follow-up — Does copying snapshots to a different region alone achieve this?**

No. The recovery account must also access data, keys and services and have sufficient capacity and compatible application configuration.

*References:* P1 · Documentation-based · [multi region architecture](https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture/multi-region-architecture.html) · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html) · [best practices dns](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/best-practices-dns.html)

<a name="topic-4"></a>
## 4. Backup security and independent recovery access

**Basic**

<a name="dr107"></a>
### 24. What does the 3-2-1 backup principle mean?

**Interview answer**

A common backup principle is to maintain three copies including the live data, on at least two distinct media or independent storage types, with at least one off-site. The important part is independence from shared failures, not just counting copies. For example, keep live data, a local recovery copy and an encrypted off-site recovery copy with separate access. I also test a restore and protect at least one copy against unauthorized deletion or modification.

**Follow-up — Are three folders in the same writable bucket enough?**

No. They share storage, credentials and potentially the same failure or deletion path.

*References:* P0 · Documentation-based · [StopRansomware Guide%20508.pdf](https://www.cisa.gov/sites/default/files/2025-03/StopRansomware-Guide%20508.pdf) · [logicallyairgappedvault](https://docs.aws.amazon.com/aws-backup/latest/devguide/logicallyairgappedvault.html)

**Intermediate**

<a name="dr208"></a>
### 25. How do you protect backup data and recovery credentials?

**Interview answer**

I use encrypted backups in transit and at rest, least-privilege roles, separate administrative boundaries and protected retention. I keep copies in a failure domain independent of the primary workload and test that authorized recovery staff can decrypt and restore them. Where available, an appropriately configured immutable vault reduces deletion risk. A logically isolated cloud vault is not literally offline; check its threat model and supported resources.

**Follow-up — Can encryption make a backup unusable?**

Yes. If the required key is inaccessible, deleted or the restore role lacks permissions, the encrypted backup cannot be used.

*References:* P1 · Documentation-based · [StopRansomware Guide%20508.pdf](https://www.cisa.gov/sites/default/files/2025-03/StopRansomware-Guide%20508.pdf) · [logicallyairgappedvault](https://docs.aws.amazon.com/aws-backup/latest/devguide/logicallyairgappedvault.html) · [vault lock](https://docs.aws.amazon.com/aws-backup/latest/devguide/vault-lock.html) · [backup feature availability](https://docs.aws.amazon.com/aws-backup/latest/devguide/backup-feature-availability.html)

## Quick revision

- [How do you translate recovery goals into a backup plan?](#dr101) · [How do you measure achieved RTO and RPO during a drill?](#dr203) · [How do you balance disaster recovery cost and reliability?](#dr305)
- [What are full, incremental and differential backups?](#dr103) · [How do you choose the backup frequency for a strict RPO?](#dr204) · [Why is replication insufficient by itself?](#dr301)
- [What is the difference between synchronous and asynchronous replication?](#dr106) · [When would you choose warm standby?](#dr201) · [How do active-active systems avoid conflicting writes?](#dr302)
- [What does the 3-2-1 backup principle mean?](#dr107) · [How do you protect backup data and recovery credentials?](#dr208)

## References

Official technical references reviewed in this chapter.

- [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)
- [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html)
- [business continuity plan bcp](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/business-continuity-plan-bcp.html)
- [ebs snapshots](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html)
- [ebs creating snapshot](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-creating-snapshot.html)
- [continuous archiving](https://www.postgresql.org/docs/18/continuous-archiving.html)
- [app pgverifybackup](https://www.postgresql.org/docs/18/app-pgverifybackup.html)
- [app pgbasebackup](https://www.postgresql.org/docs/18/app-pgbasebackup.html)
- [app pgrestore](https://www.postgresql.org/docs/current/app-pgrestore.html)
- [USER_PIT](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html)
- [AutomatedBackups.PiTR](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/AutomatedBackups.PiTR.html)
- [restore testing](https://docs.aws.amazon.com/aws-backup/latest/devguide/restore-testing.html)
- [logicallyairgappedvault](https://docs.aws.amazon.com/aws-backup/latest/devguide/logicallyairgappedvault.html)
- [vault lock](https://docs.aws.amazon.com/aws-backup/latest/devguide/vault-lock.html)
- [backup feature availability](https://docs.aws.amazon.com/aws-backup/latest/devguide/backup-feature-availability.html)
- [StopRansomware Guide%20508.pdf](https://www.cisa.gov/sites/default/files/2025-03/StopRansomware-Guide%20508.pdf)
- [delete marker replication](https://docs.aws.amazon.com/AmazonS3/latest/userguide/delete-marker-replication.html)
- [best practices dns](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/best-practices-dns.html)
- [dns failover types](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover-types.html)
- [multi region architecture](https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture/multi-region-architecture.html)

[Home](../README.md) · [Concepts](sre-recovery.md) · [Scenarios and tricky](sre-recovery-scenarios-and-tricky.md) · [Debug](../cheatsheets/sre-recovery.md)
