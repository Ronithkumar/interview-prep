# Availability and scalability

[Home](../../README.md) · [Answer strategy](../../SPEAKING.md) · [Safety](../../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**How would you design a highly available service?**

I’d identify failure domains and dependencies, distribute replicas, use meaningful health checks and reserve enough capacity for the failures we intend to survive. I’d test how the service behaves when one domain disappears.

## Intermediate

P1 · Decision follow-up

**Scale up or out?**

I’d consider a larger instance for a resource-bound single process. For parallel stateless work I’d usually scale out, provided the database and queues can absorb the added concurrency.

## Advanced

P2 · Trade-off follow-up

**Why might adding instances make an outage worse?**

Each replica can add connections and retries to an already saturated dependency. I’d bound concurrency, shed nonessential work and use a signal tied to useful throughput.

## Scenario

P0 · Original practice incident

**Traffic spikes while scaling is delayed. What next?**

I’d check desired versus ready capacity, launch failures and dependency queues. I’d use proven spare capacity and throttle lower-priority work before increasing pressure.

**Rollback** — I’d undo the scaling-policy change and limit demand if database waits or errors worsen.

**Result I’d verify** — I’d verify successful throughput, tail latency and backlog recovery. I’d include warm-up time in a load rehearsal.

## Tricky

P1 · Challenge the assumption

**Do three replicas guarantee zone resilience?**

No. Placement, remaining capacity and shared dependencies decide the outcome.

## Debugging

**R** — Compare per-zone healthy targets, current and desired capacity, launch activity, warm-up and saturation.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X38](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-checks-overview.html) · [X43](https://sre.google/sre-book/handling-overload/) · [X20](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)

- [About the health checks for your Auto Scaling group - Amazon EC2 Auto Scaling](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-checks-overview.html)
- [Google SRE: Load Balancing with Client Side Throttling](https://sre.google/sre-book/handling-overload/)
- [Health checks for Application Load Balancer target groups - Elastic Load Balancing](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)


---

[Backups and disaster recovery](../../21-sre/recovery/README.md) · [Databases](../../22-databases/README.md)
