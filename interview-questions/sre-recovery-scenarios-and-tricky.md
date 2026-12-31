# Backups and disaster recovery · 17 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/sre-recovery.md) · [Concepts](sre-recovery.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Restore and data correctness](#topic-1) · 10 questions · [Scenarios](#dr401) / [Tricky questions](#dr501)
- [2. Regional recovery and cutover](#topic-2) · 4 questions · [Scenarios](#dr403) / [Tricky questions](#dr506)
- [3. Protection, encryption and incident response](#topic-3) · 3 questions · [Scenarios](#dr405) / [Tricky questions](#dr505)

<a name="topic-1"></a>
## 1. Restore and data correctness

**Scenarios**

<a name="dr401"></a>
### 1. The backup succeeded but a restore fails. What next?

**Situation and task**

A nightly backup job completed without error, but a scheduled restore rehearsal fails before the database opens.

**Action**

Keep the source and prior recovery points unchanged. Gather the restore job error, point ID, timestamps, expected size, engine/version, encryption-key status and permissions. Separate missing artifacts or WAL from missing access, incompatible software, storage/quota or network problems. Re-attempt only the diagnosed issue in isolation under approval; otherwise test the newest independently verified consistent point. Escalate if the available data gap would exceed RPO.

**Result to verify**

Check DB starts, records reconcile, representative transaction succeeds; measure recovered timestamp and actual end-to-end service RTO.

**Rollback boundary**

Stop the cutover if integrity checks fail. Preserve the source and failed restore for investigation; discard test resources only using the approved lifecycle.

**Follow-up — Can I declare success when the backup job is green?**

No. Backup creation and service recovery are different success criteria.

**Prevent recurrence**

Automated restore drills, job failure alerts, recovery-point inventory, compatible artifacts, independently available keys and signed-off business invariants.

[Commands and interpretation](../cheatsheets/sre-recovery.md#case-dr401)

*References:* P0 · Original scenario · [restore testing](https://docs.aws.amazon.com/aws-backup/latest/devguide/restore-testing.html) · [app pgverifybackup](https://www.postgresql.org/docs/18/app-pgverifybackup.html) · [continuous archiving](https://www.postgresql.org/docs/18/continuous-archiving.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html)

<a name="dr402"></a>
### 2. An accidental database update corrupted customer data. How do you recover without losing good transactions?

**Situation and task**

At 14:10 UTC a bad release changed a subset of records. Good transactions continued until the incident was detected at 14:25.

**Action**

Confirm scope and corruption timestamp from trusted audit/transaction evidence; coordinate stopping relevant incorrect writes. Record the current authoritative data and preserve evidence. Pick a supported PITR before the bad transaction, restore into a new isolated instance, compare affected records and identify good changes after that point. Choose a reviewed targeted repair or controlled cutover with business owner approval. Do not blindly restore over live data.

**Result to verify**

Verify repaired business invariants and affected transactions; reconcile later valid changes, measure data gap and service recovery time.

**Rollback boundary**

If affected rows cannot be reconstructed reliably or the chosen recovery point is not proven, hold recovery and preserve live/isolated databases. Rollback requires a tested reversible repair or other approved recovery strategy.

**Follow-up — Why not immediately switch to the most recent backup?**

It may already contain the corruption, and a whole-database switch could lose unrelated legitimate changes.

**Prevent recurrence**

Pre-change recovery points, continuous logs, business invariants, safer migration controls, clear selective-recovery policy.

[Commands and interpretation](../cheatsheets/sre-recovery.md#case-dr402)

*References:* P0 · Original scenario · [continuous archiving](https://www.postgresql.org/docs/18/continuous-archiving.html) · [USER_PIT](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html)

<a name="dr408"></a>
### 3. The database backup is valid, but dependent object storage appears inconsistent. What next?

**Situation and task**

Database metadata restored successfully, but some synthetic invoice records reference missing object versions and processing jobs could replay.

**Action**

Restore dependencies into isolation at documented recovery points. Check object version inventory and database references, queue/checkpoint offsets, and the recovery timeline for each store. Avoid enabling consumers until authoritative data relationships are understood. Use approved reconciliation rules, idempotent replay where supported and business-owner decisions for missing data. Escalate any inconsistent global recovery point.

**Result to verify**

Representative records resolve to correct objects, no duplicates or missing relationships, replay checkpoints match the approved plan, and customer flows pass.

**Rollback boundary**

No production cutover if cross-store invariants or replay safety fail. Stop replay and retain known-good isolated copies for a revised reconciliation.

**Follow-up — Why isn't separately restoring every store to its newest point always correct?**

Their recovered states can disagree about relationships and transaction order.

**Prevent recurrence**

Coordinated backup/checkpoint metadata, versioning, tested reconciliation, idempotency and documented dependency recovery order.

[Commands and interpretation](../cheatsheets/sre-recovery.md#case-dr408)

*References:* P0 · Original scenario · [continuous archiving](https://www.postgresql.org/docs/18/continuous-archiving.html) · [delete marker replication](https://docs.aws.amazon.com/AmazonS3/latest/userguide/delete-marker-replication.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html)

**Tricky questions**

<a name="dr501"></a>
### 4. Does a daily schedule guarantee a 24-hour RPO?

**Interview answer**

No. A once-per-day schedule only describes intended job start times. If today's backup fails, remains incomplete or cannot be restored, the last usable recovery point might be more than a day old. I measure the current gap using the newest valid recovery point in the relevant failure domain, monitor job and copy lag, and periodically validate actual restoration.

**Follow-up — What if yesterday's backup is valid but today's copy has not finished?**

For a failure needing the destination copy, use its latest usable point, not the unfinished source job.

*References:* P1 · Documentation-based · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html) · [restore testing](https://docs.aws.amazon.com/aws-backup/latest/devguide/restore-testing.html)

<a name="dr502"></a>
### 5. Can a successful restore job be declared a disaster recovery success?

**Interview answer**

A successful restore job confirms the service reported completion of one step. It doesn't prove correct data, connected dependencies, available capacity, safe traffic routing or acceptable RTO and RPO. I validate the actual service using agreed business checks and record the full timeline. If one critical dependency is still unavailable, recovery is incomplete.

**Follow-up — What evidence would you show an interviewer?**

Restore job result, a verified recovery point, representative end-to-end transactions, integrity checks and time measurements.

*References:* P1 · Documentation-based · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html) · [restore testing](https://docs.aws.amazon.com/aws-backup/latest/devguide/restore-testing.html) · [app pgverifybackup](https://www.postgresql.org/docs/18/app-pgverifybackup.html)

<a name="dr503"></a>
### 6. Are EBS snapshots only recoverable on the original volume or availability zone?

**Interview answer**

No. Within the region, a snapshot contains the information needed to create a new volume in any of that region's availability zones. For another region, use a supported snapshot copy process and verify encryption/access and destination availability. Creation of a new volume and restoring the workload are different steps, so I measure performance and application readiness before serving users.

**Follow-up — Does the managed incremental storage model require me to manually apply every older snapshot?**

No. Each snapshot can be used to create its volume using the managed service.

*References:* P1 · Documentation-based · [ebs snapshots](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html) · [ebs creating snapshot](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-creating-snapshot.html)

<a name="dr504"></a>
### 7. If an RDS instance uses PITR, does recovery overwrite the running database?

**Interview answer**

For Amazon RDS DB instances, point-in-time recovery creates a new DB instance. The live source is not magically replaced. I specify a suitable isolated network and compatible configuration, validate the recovered data, then decide how to reconcile and cut over. Aurora cluster recovery uses related but different APIs and writer provisioning behavior.

**Follow-up — Should the existing application's connection string be changed immediately?**

No. Validate the new target first, secure connectivity and coordinate a controlled cutover.

*References:* P1 · Documentation-based · [USER_PIT](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html) · [AutomatedBackups.PiTR](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/AutomatedBackups.PiTR.html)

<a name="dr507"></a>
### 8. If a backup has a matching checksum, can I skip restore testing?

**Interview answer**

No. A checksum proves the tested bytes match the expected fingerprint under the checksum method; it cannot prove that the data represents a valid application state, that keys work, or that the recovery procedure meets RTO. A corrupt source can be faithfully backed up and checksummed. I validate the restore independently.

**Follow-up — Does a checksum detect corruption that happened before backup creation?**

Not if the checksum was calculated over those already-corrupted bytes.

*References:* P1 · Documentation-based · [app pgverifybackup](https://www.postgresql.org/docs/18/app-pgverifybackup.html) · [restore testing](https://docs.aws.amazon.com/aws-backup/latest/devguide/restore-testing.html)

<a name="dr508"></a>
### 9. Can S3 replication be treated as an independent backup if versioning is enabled?

**Interview answer**

Not by itself. S3 replication copies eligible objects asynchronously and has configurable deletion behavior; a delete marker may be replicated when that option is enabled. Versioning helps preserve history, but access, lifecycle, retained versions and recovery evidence still matter. I keep appropriately isolated protected versions and test that the intended version can be restored.

**Follow-up — Do S3 delete markers always replicate?**

No. The behavior depends on replication rule configuration; verify the actual rule and versions.

*References:* P1 · Documentation-based · [delete marker replication](https://docs.aws.amazon.com/AmazonS3/latest/userguide/delete-marker-replication.html) · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [StopRansomware Guide%20508.pdf](https://www.cisa.gov/sites/default/files/2025-03/StopRansomware-Guide%20508.pdf)

<a name="dr509"></a>
### 10. Can I measure data loss as outage minutes multiplied by average request rate?

**Interview answer**

Only as a rough planning estimate under assumptions. A window without new requests may contain no lost transactions, while a burst can contain many. Measure the latest recovered valid transaction or authoritative event position and reconcile real missing business operations. RPO is usually expressed as a time gap; transaction loss count is a separate observed metric.

**Follow-up — What if a service receives only read requests in the gap?**

No new stored data may be lost, but recovery point age still needs measurement and outage impact still exists.

*References:* P1 · Documentation-based · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html) · [continuous archiving](https://www.postgresql.org/docs/18/continuous-archiving.html)

<a name="topic-2"></a>
## 2. Regional recovery and cutover

**Scenarios**

<a name="dr403"></a>
### 11. A regional outage affects an RTO of 15 minutes and an RPO of 5 minutes. How would you respond?

**Situation and task**

The primary region is unreachable. A scaled-down recovery region is configured; current recovery point and capacity are unknown.

**Action**

Declare incident and verify failure scope and fallback independence. Retrieve latest recovery-point/replication-lag evidence from the destination, confirm identity/keys and the authoritative write state, and check available capacity. Follow the approved warm-standby or alternative plan, stop conflicting writes, scale and validate representative data and transactions before diverting traffic. Communicate any RTO/RPO miss explicitly rather than claim targets based on the design.

**Result to verify**

Check traffic actually reaches the healthy site, write ownership is unique, transactions succeed and recovery timestamp/end-to-end time meet goals.

**Rollback boundary**

If recovery data is stale beyond RPO or service checks fail, do not promote blindly. The business owner may approve a degraded or delayed recovery; retain safe read-only modes where supported.

**Follow-up — What if the latest recovery point is 8 minutes behind?**

The 5-minute RPO is breached; escalate for a documented decision and do not hide it.

**Prevent recurrence**

Independent recovery dependencies, realistic scaling rehearsals, replication lag alarms and traffic cutover validation.

[Commands and interpretation](../cheatsheets/sre-recovery.md#case-dr403)

*References:* P0 · Original scenario · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html) · [multi region architecture](https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture/multi-region-architecture.html) · [best practices dns](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/best-practices-dns.html) · [E101](../research/INTERVIEW-EXPERIENCES.md#e101)

<a name="dr404"></a>
### 12. The primary site returns while the secondary is accepting writes. How do you fail back?

**Situation and task**

The recovery site has accepted live transactions for two hours; the original primary shows healthy compute but stale data.

**Action**

Keep traffic on the recovery site and ensure the old primary remains fenced from writes. Determine recovery-site authoritative history and replication or re-seeding requirements. Rebuild the original as a consistent target, test matching schemas and data, check lag and capacity, then arrange a planned controlled cutover with source-of-truth transfer and verification. Avoid an automatic DNS reversal based only on a basic endpoint's health.

**Result to verify**

Observe one writer or the defined ownership scheme, no duplicate/lost critical transactions, working user journeys, error/latency and successful routing.

**Rollback boundary**

Keep the recovery site serving if consistency, capacity or readiness checks fail. After a cutover, rollback needs a valid plan for writes accepted after the switch; do not reverse blindly.

**Follow-up — Why is a working HTTP health endpoint insufficient?**

It proves a route responds, not that the old site has current authoritative data or safe write capacity.

**Prevent recurrence**

Document authority and fencing, implement bounded cutover steps, include failback in game days and test divergence reconciliation.

[Commands and interpretation](../cheatsheets/sre-recovery.md#case-dr404)

*References:* P0 · Original scenario · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html) · [best practices dns](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/best-practices-dns.html)

<a name="dr407"></a>
### 13. A recovery drill misses RTO even though data restored within RPO. What do you fix?

**Situation and task**

A backup was 3 minutes old at outage time, meeting the five-minute RPO. Restore finished in 20 minutes, but user access returned only after 50 minutes against a 30-minute RTO.

**Action**

Break the timeline into detection, decision, credential/network availability, restore, infrastructure start, dependencies, validation and user traffic transition. Find the actual critical path rather than optimizing the backup step blindly. Consider pre-provisioning, parallel independent steps, improving DNS/client reconnection, or a different DR strategy. Re-run the drill to measure the changed end-to-end result.

**Result to verify**

The next representative service drill passes both time and data-gap objectives with integrity gates intact.

**Rollback boundary**

If an optimization skips data integrity or access checks or increases unacceptable cost, undo it through change review and choose a safer alternative.

**Follow-up — Does a green restore-job timer prove the RTO?**

No. The workload must pass the agreed service acceptance check.

**Prevent recurrence**

Measure task timestamps, document bottlenecks, capacity-test standby resources and assign action ownership.

[Commands and interpretation](../cheatsheets/sre-recovery.md#case-dr407)

*References:* P0 · Original scenario · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html) · [restore testing](https://docs.aws.amazon.com/aws-backup/latest/devguide/restore-testing.html) · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)

**Tricky questions**

<a name="dr506"></a>
### 14. Does active-active guarantee both zero data loss and zero downtime?

**Interview answer**

No. It reduces dependency on one site but correctness and data durability depend on the data layer's write ownership, acknowledgment semantics, failure handling, client routing and tested behavior. A bad application change can affect all sites; logical corruption may require point-in-time recovery. Define recovery objectives explicitly and measure them, rather than treating an architecture label as a guarantee.

**Follow-up — What changes if replicas are asynchronous?**

There may be an unreplicated write window when the initial site fails.

*References:* P1 · Documentation-based · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [multi region architecture](https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture/multi-region-architecture.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html)

<a name="topic-3"></a>
## 3. Protection, encryption and incident response

**Scenarios**

<a name="dr405"></a>
### 15. A backup is encrypted but the restore role cannot decrypt it. What do you investigate?

**Situation and task**

All expected backup objects appear present, but recovery fails with an access/decrypt error after moving to another account.

**Action**

Identify the actual encryption key, account/region and recovery role from backup metadata and error records. Verify IAM role assumptions, trust, key policy, grant requirements, key state and resource-specific copy/restore support. Request a narrowly scoped authorized fix, not full admin rights or unencrypted exports. Try an isolated restore under the intended role; escalate if a required key is unavailable.

**Result to verify**

Authorized role decrypts and restores into isolated environment, and unauthorized identities cannot access the backup as tested by the approved security process.

**Rollback boundary**

Stop changing permission if the key/backup owner or scope is uncertain; revert any approved test-only grant that was not needed according to change controls. Preserve all backups.

**Follow-up — Why does seeing a recovery point not mean you can restore it?**

Catalog visibility and data decrypt/restore access are distinct permissions; both must work.

**Prevent recurrence**

Independent recovery roles and key handling, cross-account restore tests, documented key lifecycle and encrypted-copy inventory.

[Commands and interpretation](../cheatsheets/sre-recovery.md#case-dr405)

*References:* P0 · Original scenario · [logicallyairgappedvault](https://docs.aws.amazon.com/aws-backup/latest/devguide/logicallyairgappedvault.html) · [vault lock](https://docs.aws.amazon.com/aws-backup/latest/devguide/vault-lock.html) · [backup feature availability](https://docs.aws.amazon.com/aws-backup/latest/devguide/backup-feature-availability.html) · [restore testing](https://docs.aws.amazon.com/aws-backup/latest/devguide/restore-testing.html)

<a name="dr406"></a>
### 16. A suspected ransomware event affects application data. How would you recover safely?

**Situation and task**

A security incident raises concern that live data and accessible copies may no longer be trustworthy. Do not simulate malware.

**Action**

Coordinate with the incident commander and security team immediately; contain affected systems, preserve evidence and follow organizational investigation guidance. Identify independently protected recovery points from before the suspected compromise, validate them using trusted procedures, and rebuild in a segregated trusted environment with approved access and secret recovery. Reconnect only after security and service owners approve remediation, integrity and user checks.

**Result to verify**

Confirm recovery environment is approved, business invariants and representative operations pass, data and access are trustworthy within investigation limits, and monitoring is active.

**Rollback boundary**

Keep restored systems isolated if security validation, provenance or integrity is unresolved; retain protected recovery points and incident evidence according to policy.

**Follow-up — Should I restore the latest accessible snapshot immediately?**

No. Establish a trusted recovery point and clean destination with security and service-owner approval.

**Prevent recurrence**

Independent offline/isolated encrypted backups, protected retention, separation of privileges, tested recovery, and documented incident coordination.

[Commands and interpretation](../cheatsheets/sre-recovery.md#case-dr406)

*References:* P0 · Original scenario · [StopRansomware Guide%20508.pdf](https://www.cisa.gov/sites/default/files/2025-03/StopRansomware-Guide%20508.pdf) · [logicallyairgappedvault](https://docs.aws.amazon.com/aws-backup/latest/devguide/logicallyairgappedvault.html) · [vault lock](https://docs.aws.amazon.com/aws-backup/latest/devguide/vault-lock.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html)

**Tricky questions**

<a name="dr505"></a>
### 17. Can a backup be immutable but still fail to meet RPO?

**Interview answer**

Yes. Immutability limits deletion or modification over an agreed period, but it doesn't guarantee backups are recent, complete or recoverable. For example, a protected copy taken two days ago is not sufficient for a five-minute data-loss target. I monitor freshness and copy status, test restoration and set retention carefully.

**Follow-up — Can we treat compliance vault lock as an easily reversible test setting?**

No. After its grace period, changes are severely constrained while protected recovery points exist; verify costs and obtain approval.

*References:* P1 · Documentation-based · [vault lock](https://docs.aws.amazon.com/aws-backup/latest/devguide/vault-lock.html) · [logicallyairgappedvault](https://docs.aws.amazon.com/aws-backup/latest/devguide/logicallyairgappedvault.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html)

## Labs

Run `python3 tools/check_recovery_fixtures.py` locally using Python 3; standard library only. Every record, checksum and time in these exercises is synthetic, and nothing connects to a service.

### Lab 1 — Calculate recovery objectives
Incident begins at 10:00 UTC; newest valid recovered point is 09:52 UTC; end-to-end service check passes at 10:28 UTC. Objectives are 5-minute RPO and 30-minute RTO.
**Acceptance criteria:** Data gap 8 minutes, service recovery 28 minutes; RTO met, RPO missed by 3 minutes. Four assertions.

### Lab 2 — Choose a usable recovery point
Compare an old verified destination copy with a newer copy in the primary only, an unfinished copy and a completed but unvalidated copy. Then add a future point and a genuinely usable fresh copy.
**Acceptance criteria:** The old 30-minute destination copy is the only verified eligible point in the first case; no eligible point is unknown, not zero lag; future points cannot qualify for this failure time. A valid one-minute-old point wins when added. Four assertions. The fixture conservatively requires previous restore validation of the exact point; real recovery validation depends on the service and risk policy.

### Lab 3 — Validate bytes independently
Calculate the expected SHA-256 of a synthetic byte string and check matching and changed fixtures.
**Acceptance criteria:** Exact bytes match; both changes fail. Three assertions. A checksum check does not establish application correctness, provenance or absence of compromise.

### Lab 4 — Verify cross-store consistency
Two synthetic quote records reference two object IDs. Change one ID into a duplicate, one object reference into a missing object, and one amount into a negative amount. Record counts stay the same.
**Acceptance criteria:** Only the correct set passes; all three modifications fail. Four assertions. In real systems business invariants must be agreed by owners and should cover more than these examples.

### Mixed mock — defend the recovery design
A quote application has a 30-minute RTO, 5-minute RPO and a delayed corruption report. Explain how you choose recovery architecture, protect access, choose a trustworthy point, reconcile valid later transactions, and prove recovery. Score 0–2 each for objective definitions, design trade-offs, consistency/safety, diagnostic evidence and end-to-end validation (10 total). Changed assumption: newest site is up but still contains stale data; explain why healthy compute alone cannot justify failback.


[Home](../README.md) · [Concepts](sre-recovery.md) · [Scenarios and tricky](sre-recovery-scenarios-and-tricky.md) · [Debug](../cheatsheets/sre-recovery.md)
