# EC2, EBS and AMIs

[Home](../../README.md) · [Answer strategy](../../SPEAKING.md) · [Safety](../../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**How do EC2, EBS and AMIs relate?**

EC2 provides compute, EBS provides block volumes and an AMI describes what to launch. An EBS-backed AMI can use snapshots for its volume contents. I’d keep runtime data and machine-image recovery plans explicit.

## Intermediate

P1 · Decision follow-up

**Which health check failed?**

A system check points toward underlying AWS infrastructure, an instance check toward guest reachability. Supported instances can also expose attached EBS checks. I’d use the exact status before acting.

## Advanced

P2 · Trade-off follow-up

**How would you make a consistent recovery point?**

I’d coordinate application writes and related volumes, choose a supported backup method and validate a separate restore. A crash-consistent snapshot may still require database recovery.

## Scenario

P0 · Original practice incident

**An instance is unreachable after a kernel update. What next?**

I’d compare status checks, console output and boot evidence. For a guest boot regression I’d launch a known-good replacement and recover data from a protected copy.

**Rollback** — I’d keep the old volume and instance isolated until the replacement passes checks. I’d switch traffic back only to a healthy compatible target.

**Result I’d verify** — I’d verify mounts, application reads and a controlled transaction. I’d rehearse the restore before future patch waves.

## Tricky

P1 · Challenge the assumption

**Does an AMI recreate the full service?**

No. Identity, networking, external data, secrets and routing need their own configuration.

## Debugging

**R** — Compare EC2 status checks with console boot messages and attached-volume health. Guest login failure alone cannot classify the fault.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X17](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-system-instance-status-check.html) · [X51](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/AMIs.html) · [X57](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html) · [Y17](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/creating-an-ami-ebs.html)

- [Status checks for Amazon EC2 instances - Amazon Elastic Compute Cloud](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-system-instance-status-check.html)
- [Amazon Machine Images in Amazon EC2 - Amazon Elastic Compute Cloud](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/AMIs.html)
- [Amazon EBS snapshots - Amazon EBS](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html)
- [Create an Amazon EBS-backed AMI - Amazon Elastic Compute Cloud](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/creating-an-ami-ebs.html)


---

[IAM](../../13-aws/iam/README.md) · [VPC](../../13-aws/vpc/README.md)
