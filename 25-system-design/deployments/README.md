# Deployment strategies

[Home](../../README.md) · [Answer strategy](../../SPEAKING.md) · [Safety](../../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**How do you choose rolling, blue-green or canary delivery?**

I’d start with blast radius, spare capacity and version compatibility. Rolling updates gradually replace replicas. Blue-green keeps two environments for a switch. A canary exposes a limited audience while I compare behavior.

## Intermediate

P1 · Decision follow-up

**What makes a useful canary?**

I’d define comparable cohorts, adequate traffic, a baseline and explicit abort signals. Errors, latency and business outcomes matter more than a readiness flag alone.

## Advanced

P2 · Trade-off follow-up

**What if both versions share a database?**

I’d expand the schema compatibly, deploy readers and writers that tolerate both versions and defer destructive cleanup until rollback no longer needs the old representation.

## Scenario

P0 · Original practice incident

**A canary doubles failures only for one route. What next?**

I’d stop expansion, compare the same route on stable and candidate versions and inspect a failed trace. If the candidate is responsible I’d remove its traffic safely.

**Rollback** — I’d restore prior weights and verify the stable version can handle the load. A schema incompatibility needs a coordinated forward fix.

**Result I’d verify** — I’d verify route-level error recovery and data integrity, then require that route in the next rollout gate.

## Tricky

P1 · Challenge the assumption

**Does a Kubernetes rolling update automatically provide precise traffic percentages?**

No. Replica counts and traffic distribution are different. Explicit routing may be necessary.

## Debugging

**R** — Compare rollout conditions and ready replicas with per-version request metrics. Check surge and unavailable settings against actual headroom.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X44](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [X20](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [X35](https://sre.google/sre-book/service-level-objectives/)

- [Deployments | Kubernetes](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [Health checks for Application Load Balancer target groups - Elastic Load Balancing](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)
- [Google SRE - Defining slo: service level objective meaning](https://sre.google/sre-book/service-level-objectives/)


---

[System design](../../25-system-design/README.md) · [Platform engineering](../../26-platform-engineering/README.md)
