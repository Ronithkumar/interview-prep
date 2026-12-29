# IAM

[Home](../../README.md) · [Answer strategy](../../SPEAKING.md) · [Safety](../../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**How would you explain least privilege in IAM?**

I’d grant a workload identity only the operations it needs on the intended resources, with conditions where appropriate. I’d prefer temporary role credentials and verify both allowed and denied behavior.

## Intermediate

P1 · Decision follow-up

**What is a role trust policy for?**

It specifies who can assume the role under which conditions. Permissions policies then help determine what that role session can do.

## Advanced

P2 · Trade-off follow-up

**How does an explicit deny affect an allow?**

An applicable explicit deny wins. I’d trace the principal, resource policy, boundaries, session restrictions and organization policies. The exact evaluation depends on the principal and grant type.

## Scenario

P0 · Original practice incident

**A Jenkins deployment gets AccessDenied. What next?**

I’d capture the actual caller, action, resource ARN, request ID and conditions. I’d compare with the intended release role and correct the specific missing grant or condition through review.

**Rollback** — I’d revert the policy revision if unrelated resources become accessible and keep the deploy paused.

**Result I’d verify** — I’d repeat the required operation in a test scope and confirm an unrelated operation remains denied. I’d add policy regression tests.

## Tricky

P1 · Challenge the assumption

**Would you grant administrator access to diagnose it?**

No. That widens exposure and obscures which permission is actually required.

## Debugging

**P** — `aws sts get-caller-identity` confirms the session. R Review the denied action and request context in authorized audit records without copying credentials.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X16](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html) · [X59](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html) · [X50](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html)

- [Policy evaluation logic - AWS Identity and Access Management](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)
- [get-caller-identity — AWS CLI 2.44.4 Command Reference](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)
- [Working with CloudTrail event history - AWS CloudTrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html)


---

[AWS foundations](../../13-aws/foundations/README.md) · [EC2, EBS and AMIs](../../13-aws/ec2/README.md)
