# Load balancing and Auto Scaling

[Home](../../README.md) · [Answer strategy](../../SPEAKING.md) · [Safety](../../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**How do a load balancer and Auto Scaling work together?**

The load balancer routes requests across registered targets. An Auto Scaling group manages instance count and replacement. I’d configure health sources deliberately so routing and replacement decisions match the service.

## Intermediate

P1 · Decision follow-up

**Why might a running instance be unhealthy?**

The check uses a specific protocol, port, path, timeout and response matcher. I’d test that exact contract from the approved path.

## Advanced

P2 · Trade-off follow-up

**Why might replacement repeat endlessly?**

Bad bootstrap, an unsuitable grace period or missing dependency can affect every replacement. I’d inspect launch activities, availability and the launch template before increasing desired capacity.

## Scenario

P0 · Original practice incident

**A new rollout leaves no healthy targets. What next?**

I’d compare reason codes and check path, listener, security rules and application readiness. I’d restore the known-good launch version and preserve capacity while new targets warm up.

**Rollback** — I’d stop the rollout if the healthy target count falls further and shift traffic to a compatible healthy pool.

**Result I’d verify** — I’d verify healthy capacity per zone, real requests and stable scaling activity. I’d test readiness before further promotion.

## Tricky

P1 · Challenge the assumption

**Will an ALB always stop routing when every target is unhealthy?**

No. In the documented all-unhealthy case it can fail open. I’d avoid relying on health checks as an isolation control.

## Debugging

**R** — Read target health reason codes and scaling activities. A timeout, response-code mismatch and failed launch imply different next checks.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X20](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [X38](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-checks-overview.html) · [Y21](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html) · [Y22](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ts-as-instancelaunchfailure.html)

- [Health checks for Application Load Balancer target groups - Elastic Load Balancing](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)
- [About the health checks for your Auto Scaling group - Amazon EC2 Auto Scaling](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-checks-overview.html)
- [Troubleshoot your Application Load Balancers - Elastic Load Balancing](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html)
- [Troubleshoot Amazon EC2 Auto Scaling: EC2 instance launch failures - Amazon EC2 Auto Scaling](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ts-as-instancelaunchfailure.html)


---

[S3](../../13-aws/s3/README.md) · [Route 53 and CloudFront](../../13-aws/dns-cdn/README.md)
