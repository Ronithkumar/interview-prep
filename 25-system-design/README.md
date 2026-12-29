# System design

[Home](../README.md) · [Answer strategy](../SPEAKING.md) · [Safety](../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**How would you design a reliable order-processing system?**

I’d clarify throughput, latency, durability and duplicate-handling requirements first. I’d keep the request path small, store accepted work durably, and process asynchronous tasks with bounded workers and observable retries. I’d make completion visible to the caller.

## Intermediate

P1 · Decision follow-up

**How do you handle duplicate deliveries?**

I’d use a stable operation key and enforce uniqueness with the state change where possible. A lost acknowledgment can cause the same message to return even after successful work.

## Advanced

P2 · Trade-off follow-up

**How do you handle overload gracefully?**

I’d set queue and concurrency limits, prioritize essential work and reject excess demand early with clear retry guidance. I’d watch oldest-message age and completion throughput.

## Scenario

P0 · Original practice incident

**Backlog grows while worker CPU stays low. What next?**

I’d compare arrival and completion rates with database waits and downstream latency. If the dependency is saturated, I’d bound concurrency and defer noncritical work.

**Rollback** — I’d restore prior limits gradually if throttling starves essential requests and verify capacity before scaling.

**Result I’d verify** — I’d confirm the backlog drains, accepted orders reconcile and tail latency stabilizes. I’d test a slow dependency under load.

## Tricky

P1 · Challenge the assumption

**Does a durable queue guarantee exactly-once business effects?**

No. Delivery and external side effects can fail independently. I’d design for duplicate handling.

## Debugging

**R** — Compare ingress, successful completions, retries, oldest work age and dependency latency over the same window.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X43](https://sre.google/sre-book/handling-overload/) · [X35](https://sre.google/sre-book/service-level-objectives/) · [X37](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)

- [Google SRE: Load Balancing with Client Side Throttling](https://sre.google/sre-book/handling-overload/)
- [Google SRE - Defining slo: service level objective meaning](https://sre.google/sre-book/service-level-objectives/)
- [Disaster recovery options in the cloud - Disaster Recovery of Workloads on AWS: Recovery in the Cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)

- [Related round · Deployment strategies](../25-system-design/deployments/README.md)

---

[Python automation](../24-python/README.md) · [Deployment strategies](../25-system-design/deployments/README.md)
