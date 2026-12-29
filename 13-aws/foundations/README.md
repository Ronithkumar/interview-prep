# AWS foundations

[Home](../../README.md) · [Answer strategy](../../SPEAKING.md) · [Safety](../../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**What do you confirm before changing an AWS workload?**

I’d establish the account, role, Region and environment, then identify which services and data belong to the workload. That prevents a correct change in the wrong place and helps me judge the impact.

## Intermediate

P1 · Decision follow-up

**Why use multiple Availability Zones?**

They let me distribute capacity across distinct failure domains inside a Region. I still need routing and enough healthy capacity when one zone is impaired.

## Advanced

P2 · Trade-off follow-up

**What would justify a second Region?**

I’d compare recovery objectives and regional dependencies with the cost and complexity of replication, data consistency and operational testing.

## Scenario

P0 · Original practice incident

**A resource suddenly looks missing. What next?**

I’d confirm account and Region with an independent inventory record, check permissions and review recent events before considering recreation.

**Rollback** — I’d restore the known-good profile and suspend changes if the identity or inventory still disagrees.

**Result I’d verify** — I’d confirm the original resource ID, ownership and health, then add an account check to deployment jobs.

## Tricky

P1 · Challenge the assumption

**Does configuring a profile guarantee it is active?**

No. Credential and configuration precedence matter. I’d verify the resolved caller.

## Debugging

**P** — `aws sts get-caller-identity` calls STS. Compare Account and Arn privately with the deployment record. Verify Region separately.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X15](https://docs.aws.amazon.com/wellarchitected/latest/framework/definitions.html) · [X59](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html) · [Z16](https://docs.aws.amazon.com/whitepapers/latest/aws-fault-isolation-boundaries/availability-zones.html) · [Z24](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_fault_isolation_multiaz_region_system.html) · [Z15](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html)

- [Definitions - AWS Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/definitions.html)
- [get-caller-identity — AWS CLI 2.44.4 Command Reference](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)
- [Availability Zones - AWS Fault Isolation Boundaries](https://docs.aws.amazon.com/whitepapers/latest/aws-fault-isolation-boundaries/availability-zones.html)
- [REL10-BP01 Deploy the workload to multiple locations - Reliability Pillar](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_fault_isolation_multiaz_region_system.html)
- [Subnets for your VPC - Amazon Virtual Private Cloud](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html)


---

[Helm](../../12-helm/README.md) · [IAM](../../13-aws/iam/README.md)
