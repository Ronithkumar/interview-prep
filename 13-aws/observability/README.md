# CloudWatch and CloudTrail

[Home](../../README.md) · [Answer strategy](../../SPEAKING.md) · [Safety](../../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**When do you use CloudWatch and CloudTrail?**

I’d use CloudWatch metrics and logs to see how a workload behaved and CloudTrail to investigate recorded AWS API activity. I’d align timestamps so an apparent change can be checked against actual impact.

## Intermediate

P1 · Decision follow-up

**Why is memory absent from my EC2 dashboard?**

Standard host-level metrics do not normally include guest memory usage. I’d verify the guest agent, configuration, permissions, namespace and dimensions.

## Advanced

P2 · Trade-off follow-up

**How do you handle missing data?**

I’d decide whether silence means healthy, unknown or broken telemetry for that metric. A heartbeat and a rare error counter need different policies.

## Scenario

P0 · Original practice incident

**An outage produced no alarm. What next?**

I’d replay the evaluation window against actual samples, dimensions, missing-data treatment and action delivery. I’d repair the first failed boundary.

**Rollback** — I’d restore the previous alarm and keep alternate monitoring if the repair causes noise or hides a known failure.

**Result I’d verify** — I’d verify a controlled signal reaches the intended receiver and clears correctly. I’d add a separate telemetry freshness check.

## Tricky

P1 · Challenge the assumption

**Does an empty event history prove nothing changed?**

No. Region, event type, retention and collection scope limit what appears.

## Debugging

**R** — Compare metric timestamps, alarm state history, notification status and relevant management events in the same account and Region.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X24](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html) · [X50](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html) · [Y14](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/metrics-collected-by-CloudWatch-agent.html)

- [Using Amazon CloudWatch alarms - Amazon CloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html)
- [Working with CloudTrail event history - AWS CloudTrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html)
- [Metrics collected by the CloudWatch agent - Amazon CloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/metrics-collected-by-CloudWatch-agent.html)


---

[ECR, ECS and EKS](../../13-aws/containers/README.md) · [AWS delivery services](../../13-aws/delivery/README.md)
