# Backups and disaster recovery · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/sre-recovery.md) · [Scenarios](../interview-questions/sre-recovery-scenarios-and-tricky.md) · [Safety guide](README.md)

R diagnostic commands are examples for authorized sandbox/test resources only; confirm the active account, profile and Region before running any AWS CLI command. Never use production recovery credentials or actual customer data for practice. Commands only inspect metadata or synthetic files; cloud rehearsals, provisioning, failover, role changes and restore operations are P/C actions requiring owner approval, isolated destination, cost checks and precise rollback boundaries. No destructive command, malware simulation or real failover is included. Handle sensitive output privately. A restored application must not send customer emails, payments or other external messages during testing.

## Find the symptom

- [The backup succeeded but a restore fails. What next?](#case-dr401)
- [An accidental database update corrupted customer data. How do you recover without losing good transactions?](#case-dr402)
- [A regional outage affects an RTO of 15 minutes and an RPO of 5 minutes. How would you respond?](#case-dr403)
- [The primary site returns while the secondary is accepting writes. How do you fail back?](#case-dr404)
- [A backup is encrypted but the restore role cannot decrypt it. What do you investigate?](#case-dr405)
- [A suspected ransomware event affects application data. How would you recover safely?](#case-dr406)
- [A recovery drill misses RTO even though data restored within RPO. What do you fix?](#case-dr407)
- [The database backup is valid, but dependent object storage appears inconsistent. What next?](#case-dr408)

## Case DR401

[DR401 · The backup succeeded but a restore fails. What next?](../interview-questions/sre-recovery-scenarios-and-tricky.md#dr401)

**Scope** — A nightly backup job completed without error, but a scheduled restore rehearsal fails before the database opens.

**R/P · Evidence and commands** —

```bash
# R: synthetic local archive listing only (not a restore). Use a trusted test dump.
pg_restore --list ./test-dump.backup
```

**Interpret** — Lists archive TOC if the file can be read. A missing or malformed archive may fail before actual data restore; listing success is not proof the database restores.

**Mitigate · C** — Keep the source and prior recovery points unchanged. Gather the restore job error, point ID, timestamps, expected size, engine/version, encryption-key status and permissions. Separate missing artifacts or WAL from missing access, incompatible software, storage/quota or network problems. Re-attempt only the diagnosed issue in isolation under approval; otherwise test the newest independently verified consistent point. Escalate if the available data gap would exceed RPO.

**Rollback** — Stop the cutover if integrity checks fail. Preserve the source and failed restore for investigation; discard test resources only using the approved lifecycle.

**Verify** — Check DB starts, records reconcile, representative transaction succeeds; measure recovered timestamp and actual end-to-end service RTO.

**Prevent** — Automated restore drills, job failure alerts, recovery-point inventory, compatible artifacts, independently available keys and signed-off business invariants.

[restore testing](https://docs.aws.amazon.com/aws-backup/latest/devguide/restore-testing.html) · [app pgverifybackup](https://www.postgresql.org/docs/18/app-pgverifybackup.html) · [continuous archiving](https://www.postgresql.org/docs/18/continuous-archiving.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html)

## Case DR402

[DR402 · An accidental database update corrupted customer data. How do you recover without losing good transactions?](../interview-questions/sre-recovery-scenarios-and-tricky.md#dr402)

**Scope** — At 14:10 UTC a bad release changed a subset of records. Good transactions continued until the incident was detected at 14:25.

**R/P · Evidence and commands** —

```bash
# R: on an authorized AWS account, inspect RDS recovery window metadata only.
aws rds describe-db-instances --db-instance-identifier YOUR_SANDBOX_DB --query 'DBInstances[0].[DBInstanceStatus,LatestRestorableTime,BackupRetentionPeriod]' --output table
```

**Interpret** — Check status, latest restorable timestamp and retention; verify correct region/account first. This does not select a recovery point or prove integrity. RDS DB instance examples differ from Aurora.

**Mitigate · C** — Confirm scope and corruption timestamp from trusted audit/transaction evidence; coordinate stopping relevant incorrect writes. Record the current authoritative data and preserve evidence. Pick a supported PITR before the bad transaction, restore into a new isolated instance, compare affected records and identify good changes after that point. Choose a reviewed targeted repair or controlled cutover with business owner approval. Do not blindly restore over live data.

**Rollback** — If affected rows cannot be reconstructed reliably or the chosen recovery point is not proven, hold recovery and preserve live/isolated databases. Rollback requires a tested reversible repair or other approved recovery strategy.

**Verify** — Verify repaired business invariants and affected transactions; reconcile later valid changes, measure data gap and service recovery time.

**Prevent** — Pre-change recovery points, continuous logs, business invariants, safer migration controls, clear selective-recovery policy.

[continuous archiving](https://www.postgresql.org/docs/18/continuous-archiving.html) · [USER_PIT](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html)

## Case DR403

[DR403 · A regional outage affects an RTO of 15 minutes and an RPO of 5 minutes. How would you respond?](../interview-questions/sre-recovery-scenarios-and-tricky.md#dr403)

**Scope** — The primary region is unreachable. A scaled-down recovery region is configured; current recovery point and capacity are unknown.

**R/P · Evidence and commands** —

```bash
# Offline probe: compute from declared synthetic timestamps.
python3 -c 'from datetime import datetime as d; f=d.fromisoformat; print((f("2026-12-31T10:00:00+00:00")-f("2026-12-31T09:52:00+00:00")).total_seconds()/60)'
```

**Interpret** — Prints 8 minutes of data gap; this does not measure an actual service. Compare with 5-minute RPO.

**Mitigate · C** — Declare incident and verify failure scope and fallback independence. Retrieve latest recovery-point/replication-lag evidence from the destination, confirm identity/keys and the authoritative write state, and check available capacity. Follow the approved warm-standby or alternative plan, stop conflicting writes, scale and validate representative data and transactions before diverting traffic. Communicate any RTO/RPO miss explicitly rather than claim targets based on the design.

**Rollback** — If recovery data is stale beyond RPO or service checks fail, do not promote blindly. The business owner may approve a degraded or delayed recovery; retain safe read-only modes where supported.

**Verify** — Check traffic actually reaches the healthy site, write ownership is unique, transactions succeed and recovery timestamp/end-to-end time meet goals.

**Prevent** — Independent recovery dependencies, realistic scaling rehearsals, replication lag alarms and traffic cutover validation.

[disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html) · [multi region architecture](https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture/multi-region-architecture.html) · [best practices dns](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/best-practices-dns.html)

## Case DR404

[DR404 · The primary site returns while the secondary is accepting writes. How do you fail back?](../interview-questions/sre-recovery-scenarios-and-tricky.md#dr404)

**Scope** — The recovery site has accepted live transactions for two hours; the original primary shows healthy compute but stale data.

**R/P · Evidence and commands** —

```bash
# R: inspect DNS in an authorized lab zone only.
dig +noall +answer api.example.test A
```

**Interpret** — Shows DNS answers and TTL when a record exists. An answer alone does not validate database synchronization or whether all clients stopped reaching an old site.

**Mitigate · C** — Keep traffic on the recovery site and ensure the old primary remains fenced from writes. Determine recovery-site authoritative history and replication or re-seeding requirements. Rebuild the original as a consistent target, test matching schemas and data, check lag and capacity, then arrange a planned controlled cutover with source-of-truth transfer and verification. Avoid an automatic DNS reversal based only on a basic endpoint's health.

**Rollback** — Keep the recovery site serving if consistency, capacity or readiness checks fail. After a cutover, rollback needs a valid plan for writes accepted after the switch; do not reverse blindly.

**Verify** — Observe one writer or the defined ownership scheme, no duplicate/lost critical transactions, working user journeys, error/latency and successful routing.

**Prevent** — Document authority and fencing, implement bounded cutover steps, include failback in game days and test divergence reconciliation.

[disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html) · [best practices dns](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/best-practices-dns.html)

## Case DR405

[DR405 · A backup is encrypted but the restore role cannot decrypt it. What do you investigate?](../interview-questions/sre-recovery-scenarios-and-tricky.md#dr405)

**Scope** — All expected backup objects appear present, but recovery fails with an access/decrypt error after moving to another account.

**R/P · Evidence and commands** —

```bash
# R: on authorized sandbox account, key metadata only.
aws kms describe-key --key-id YOUR_SANDBOX_KEY_ID --query 'KeyMetadata.[KeyState,KeyUsage,KeyManager]' --output table
```

**Interpret** — Inspect state and type but don't assume Enabled means the restore role is authorized. Read-only metadata may still need permission and reveal identifiers; avoid public logs.

**Mitigate · C** — Identify the actual encryption key, account/region and recovery role from backup metadata and error records. Verify IAM role assumptions, trust, key policy, grant requirements, key state and resource-specific copy/restore support. Request a narrowly scoped authorized fix, not full admin rights or unencrypted exports. Try an isolated restore under the intended role; escalate if a required key is unavailable.

**Rollback** — Stop changing permission if the key/backup owner or scope is uncertain; revert any approved test-only grant that was not needed according to change controls. Preserve all backups.

**Verify** — Authorized role decrypts and restores into isolated environment, and unauthorized identities cannot access the backup as tested by the approved security process.

**Prevent** — Independent recovery roles and key handling, cross-account restore tests, documented key lifecycle and encrypted-copy inventory.

[logicallyairgappedvault](https://docs.aws.amazon.com/aws-backup/latest/devguide/logicallyairgappedvault.html) · [vault lock](https://docs.aws.amazon.com/aws-backup/latest/devguide/vault-lock.html) · [backup feature availability](https://docs.aws.amazon.com/aws-backup/latest/devguide/backup-feature-availability.html) · [restore testing](https://docs.aws.amazon.com/aws-backup/latest/devguide/restore-testing.html)

## Case DR406

[DR406 · A suspected ransomware event affects application data. How would you recover safely?](../interview-questions/sre-recovery-scenarios-and-tricky.md#dr406)

**Scope** — A security incident raises concern that live data and accessible copies may no longer be trustworthy. Do not simulate malware.

**R/P · Evidence and commands** —

```bash
# Offline fixture check only; no attack simulation or live systems.
python3 tools/check_recovery_fixtures.py
```

**Interpret** — Fixture tests illustrate age and checksum logic only; they cannot establish absence of compromise in a real recovery.

**Mitigate · C** — Coordinate with the incident commander and security team immediately; contain affected systems, preserve evidence and follow organizational investigation guidance. Identify independently protected recovery points from before the suspected compromise, validate them using trusted procedures, and rebuild in a segregated trusted environment with approved access and secret recovery. Reconnect only after security and service owners approve remediation, integrity and user checks.

**Rollback** — Keep restored systems isolated if security validation, provenance or integrity is unresolved; retain protected recovery points and incident evidence according to policy.

**Verify** — Confirm recovery environment is approved, business invariants and representative operations pass, data and access are trustworthy within investigation limits, and monitoring is active.

**Prevent** — Independent offline/isolated encrypted backups, protected retention, separation of privileges, tested recovery, and documented incident coordination.

[StopRansomware Guide%20508.pdf](https://www.cisa.gov/sites/default/files/2025-03/StopRansomware-Guide%20508.pdf) · [logicallyairgappedvault](https://docs.aws.amazon.com/aws-backup/latest/devguide/logicallyairgappedvault.html) · [vault lock](https://docs.aws.amazon.com/aws-backup/latest/devguide/vault-lock.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html)

## Case DR407

[DR407 · A recovery drill misses RTO even though data restored within RPO. What do you fix?](../interview-questions/sre-recovery-scenarios-and-tricky.md#dr407)

**Scope** — A backup was 3 minutes old at outage time, meeting the five-minute RPO. Restore finished in 20 minutes, but user access returned only after 50 minutes against a 30-minute RTO.

**R/P · Evidence and commands** —

```bash
# Offline calculation of elapsed service recovery in minutes.
python3 -c 'print(50-30, "minutes over RTO")'
```

**Interpret** — Prints 20 minutes over objective; data gap of 3 minutes is evaluated separately.

**Mitigate · C** — Break the timeline into detection, decision, credential/network availability, restore, infrastructure start, dependencies, validation and user traffic transition. Find the actual critical path rather than optimizing the backup step blindly. Consider pre-provisioning, parallel independent steps, improving DNS/client reconnection, or a different DR strategy. Re-run the drill to measure the changed end-to-end result.

**Rollback** — If an optimization skips data integrity or access checks or increases unacceptable cost, undo it through change review and choose a safer alternative.

**Verify** — The next representative service drill passes both time and data-gap objectives with integrity gates intact.

**Prevent** — Measure task timestamps, document bottlenecks, capacity-test standby resources and assign action ownership.

[rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html) · [restore testing](https://docs.aws.amazon.com/aws-backup/latest/devguide/restore-testing.html) · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)

## Case DR408

[DR408 · The database backup is valid, but dependent object storage appears inconsistent. What next?](../interview-questions/sre-recovery-scenarios-and-tricky.md#dr408)

**Scope** — Database metadata restored successfully, but some synthetic invoice records reference missing object versions and processing jobs could replay.

**R/P · Evidence and commands** —

```bash
# R: inventory versions in your authorized test bucket, not data content.
aws s3api list-object-versions --bucket YOUR_SANDBOX_BUCKET --prefix recovery-lab/ --max-items 10 --query '[Versions[].{Key:Key,Version:VersionId,Latest:IsLatest},DeleteMarkers[].{Key:Key,Version:VersionId}]'
```

**Interpret** — Inspect available versions/delete markers and separately reconcile against trusted test metadata. Listing can reveal object names; do not share production output.

**Mitigate · C** — Restore dependencies into isolation at documented recovery points. Check object version inventory and database references, queue/checkpoint offsets, and the recovery timeline for each store. Avoid enabling consumers until authoritative data relationships are understood. Use approved reconciliation rules, idempotent replay where supported and business-owner decisions for missing data. Escalate any inconsistent global recovery point.

**Rollback** — No production cutover if cross-store invariants or replay safety fail. Stop replay and retain known-good isolated copies for a revised reconciliation.

**Verify** — Representative records resolve to correct objects, no duplicates or missing relationships, replay checkpoints match the approved plan, and customer flows pass.

**Prevent** — Coordinated backup/checkpoint metadata, versioning, tested reconciliation, idempotency and documented dependency recovery order.

[continuous archiving](https://www.postgresql.org/docs/18/continuous-archiving.html) · [delete marker replication](https://docs.aws.amazon.com/AmazonS3/latest/userguide/delete-marker-replication.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html)
