# AWS delivery services

[Home](../../README.md) · [Answer strategy](../../SPEAKING.md) · [Safety](../../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**How do CodePipeline, CodeBuild and CodeDeploy divide the work?**

I’d use CodePipeline to coordinate delivery stages, CodeBuild to run build and test commands and CodeDeploy for supported deployment workflows. I’d trace a release through revision, artifact and deployment identifiers.

## Intermediate

P1 · Decision follow-up

**A stage failed. Which log comes first?**

I’d start at the failed action and follow its execution ID. A source access failure needs a different owner from a build command failure or a failed lifecycle hook.

## Advanced

P2 · Trade-off follow-up

**How do you make a retry safe?**

I’d verify artifact immutability, completed side effects and whether hooks can safely run twice. For migrations I’d check a durable migration record before retrying.

## Scenario

P0 · Original practice incident

**The build succeeds but deployment fails. What next?**

I’d confirm the artifact layout, AppSpec, target eligibility, agent status where applicable and the first failing hook. I’d fix the exact contract in a tested revision.

**Rollback** — I’d redeploy the last compatible artifact through the approved rollback path if the new hook still fails.

**Result I’d verify** — I’d verify deployment status, target health and a user transaction, then add an artifact-layout test.

## Tricky

P1 · Challenge the assumption

**Does a retry always use the latest source?**

I’d inspect that execution’s revision and artifact. Assuming a retry picked up a fix can repeat the same failure.

## Debugging

**R** — Follow the failed action from its pipeline execution to build logs or deployment events. Compare the artifact revision at each boundary.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X25](https://docs.aws.amazon.com/codepipeline/latest/userguide/troubleshooting.html) · [X54](https://docs.aws.amazon.com/codebuild/latest/userguide/troubleshooting.html) · [X55](https://docs.aws.amazon.com/codedeploy/latest/userguide/troubleshooting-deployments.html)

- [Troubleshooting CodePipeline - AWS CodePipeline](https://docs.aws.amazon.com/codepipeline/latest/userguide/troubleshooting.html)
- [Troubleshooting AWS CodeBuild - AWS CodeBuild](https://docs.aws.amazon.com/codebuild/latest/userguide/troubleshooting.html)
- [Troubleshoot EC2/On-Premises deployment issues - AWS CodeDeploy](https://docs.aws.amazon.com/codedeploy/latest/userguide/troubleshooting-deployments.html)


---

[CloudWatch and CloudTrail](../../13-aws/observability/README.md) · [Terraform](../../14-terraform/README.md)
