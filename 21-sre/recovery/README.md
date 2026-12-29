# Backups and disaster recovery

[Home](../../README.md) · [Answer strategy](../../SPEAKING.md) · [Safety](../../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**How do you translate recovery goals into a backup plan?**

I’d ask how much recent data the business can lose and how long the service can be unavailable. RPO sets the recovery point requirement and RTO sets the time objective. I’d design and rehearse the recovery path against both.

## Intermediate

P1 · Decision follow-up

**When would you choose warm standby?**

I’d consider it when rebuilding from backups alone misses the time objective and the workload justifies ongoing standby cost. I’d include data lag and scale-up time in the test.

## Advanced

P2 · Trade-off follow-up

**Why is replication insufficient by itself?**

It can propagate mistakes or unwanted data changes. I’d keep independent recoverable versions, test access to required keys and verify consistency across dependent stores.

## Scenario

P0 · Original practice incident

**The backup succeeded but a restore fails. What next?**

I’d preserve the original data, restore into an isolated environment and check the recovery point, permissions, keys and compatible engine version. I’d use the latest verified consistent copy.

**Rollback** — I’d stop cutover on failed integrity checks and keep the current authoritative source isolated from conflicting writes.

**Result I’d verify** — I’d reconcile record counts and business invariants, run a representative transaction and measure actual recovery time and data loss against objectives.

## Tricky

P1 · Challenge the assumption

**Does a daily schedule guarantee a 24-hour RPO?**

No. Failed or unusable backups and completion delays can leave a larger gap.

## Debugging

**R** — Compare the last successful backup with the last proven restore. P Rehearsals consume storage and compute. Keep restored data isolated.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X37](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [X57](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html)

- [Disaster recovery options in the cloud - Disaster Recovery of Workloads on AWS: Recovery in the Cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)
- [Amazon EBS snapshots - Amazon EBS](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html)


---

[Incident management and RCA](../../21-sre/incidents/README.md) · [Availability and scalability](../../21-sre/availability/README.md)
