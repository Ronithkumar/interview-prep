# VPC

[Home](../../README.md) · [Answer strategy](../../SPEAKING.md) · [Safety](../../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**What makes an AWS subnet public?**

Its route table has a path to an internet gateway. For direct IPv4 internet communication an instance also needs public addressing and appropriate traffic policy. I’d verify all three separately.

## Intermediate

P1 · Decision follow-up

**How does a private instance reach external IPv4 services?**

A common design sends its default route to a public NAT gateway with an internet gateway path. Private service endpoints can keep supported calls off that path.

## Advanced

P2 · Trade-off follow-up

**Why can only one subnet lose connectivity?**

Route table associations, more-specific routes, ACLs and zonal infrastructure can differ. I’d trace the selected path from the affected interface and back.

## Scenario

P0 · Original practice incident

**Private builds cannot download dependencies. What next?**

I’d separate DNS from connection failures, compare working and failing route associations, check NAT state and return ACLs, then correct the confirmed route regression.

**Rollback** — I’d restore the saved association if other destinations lose reachability and keep the subnet private.

**Result I’d verify** — I’d repeat the approved download and verify the original isolation policy. I’d test egress per subnet after network changes.

## Tricky

P1 · Challenge the assumption

**Does a NAT gateway accept unsolicited inbound connections to private hosts?**

No. It supports replies for initiated flows. I’d use a separate approved inbound design.

## Debugging

**R** — Inspect the associated route table and actual destination prefix, then the NAT subnet’s exit route and return policy.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X18](https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html) · [Y20](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html) · [N19](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [N20](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)

- [How route priority works - Amazon Virtual Private Cloud](https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html)
- [NAT gateways - Amazon Virtual Private Cloud](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html)
- [Control subnet traffic with network access control lists - Amazon Virtual Private Cloud](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html)
- [Control traffic to your AWS resources using security groups - Amazon Virtual Private Cloud](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)


---

[EC2, EBS and AMIs](../../13-aws/ec2/README.md) · [S3](../../13-aws/s3/README.md)
