# AWS · production checks

[Interview round](../interview-questions/aws.md) · [Home](../README.md) · [Safety and rollback](README.md)

[Identity](#identity) · [Instance](#instance) · [Load balancing](#load-balancing) · [Scaling](#scaling)

## Identity

**P** All AWS CLI examples make audited read requests. Use a designated diagnostic role. Confirm profile, Region and account with your change record. Replace examples including the target group variable. Do not share resource IDs or policy output publicly.

```bash
aws sts get-caller-identity --profile lab
```

An unexpected role or account changes every subsequent conclusion. Stop and correct local context. For an expected identity with AccessDenied, record the API action, resource and request ID. Compare effective policies and conditions. **C** Revert unintended grants immediately, verify least privilege with permitted and negative tests. [IAM round](../interview-questions/aws-iam.md) · [S3 round](../interview-questions/aws-s3.md)

## Instance

```bash
aws ec2 describe-instance-status --profile lab --region ap-south-2   --instance-ids i-0123456789abcdef0 --include-all-instances
```

Separate system, instance and attached-volume health where available. A healthy status does not test SSH. For a timeout, trace routes, return ACLs and security groups. For failed guest boot, inspect console evidence before touching disks. **C** Use a compatible replacement and retain the original recovery point. Cut back only to a verified healthy instance. Check data and the user path. [EC2 recovery](../interview-questions/aws-ec2.md) · [VPC](../interview-questions/aws-vpc.md)

## Load balancing

```bash
aws elbv2 describe-target-health --profile lab --region ap-south-2   --target-group-arn "${TARGET_GROUP_ARN:?set approved target group ARN}"
```

The parameter check stops the example if unset. Run in a disposable shell. Read the reason for each target. ResponseCodeMismatch suggests path, host or matcher differences. Timeout suggests reachability or slow handling. A healthy target with failing traffic shifts focus to listener rules, TLS and real operations. **C** Canary the corrected mapping. Restore prior weights if user errors rise. Confirm healthy capacity across zones.

## Scaling

```bash
aws autoscaling describe-scaling-activities --profile lab   --region ap-south-2 --auto-scaling-group-name demo --max-items 10
```

Compare desired, running and healthy counts. A launch error points to capacity, quotas, permissions or template assumptions. Repeated successful launches followed by removals point to bootstrap or health evaluation. **C** Restore the approved launch template and watch a replacement reach readiness. Pause a harmful rollout and keep verified targets serving if churn continues. [Scaling round](../interview-questions/aws-load-balancing.md) · [Telemetry](../interview-questions/aws-observability.md)

## Technical reading

- [get-caller-identity — AWS CLI 2.44.4 Command Reference](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)
- [describe-instance-status — AWS CLI 2.44.5 Command Reference](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-instance-status.html)
- [describe-target-health — AWS CLI 2.44.4 Command Reference](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html)
- [describe-scaling-activities — AWS CLI 2.44.5 Command Reference](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-scaling-activities.html)
- [Health checks for Application Load Balancer target groups - Elastic Load Balancing](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)
- [About the health checks for your Auto Scaling group - Amazon EC2 Auto Scaling](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-checks-overview.html)
- [Troubleshoot Amazon EC2 Auto Scaling: EC2 instance launch failures - Amazon EC2 Auto Scaling](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ts-as-instancelaunchfailure.html)
- [Policy evaluation logic - AWS Identity and Access Management](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)
- [Troubleshoot your Application Load Balancers - Elastic Load Balancing](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html)
