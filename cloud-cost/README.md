# FinOps

[Home](../README.md) · [Answer strategy](../SPEAKING.md) · [Safety](../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**How would you investigate an unexpected AWS bill increase?**

I’d compare equivalent periods and break the change down by account, service, Region and usage type. I’d separate changes in consumption from changes in effective rate and tie the largest contributor to an owner or release.

## Intermediate

P1 · Decision follow-up

**What would you optimize first?**

I’d look for confirmed waste with a reversible action and a measurable saving. For variable traffic I’d compare cost per successful operation alongside total cost.

## Advanced

P2 · Trade-off follow-up

**How do you avoid saving money at the cost of reliability?**

I’d model peak demand, redundancy, storage retention and recovery objectives before resizing. A utilization average can hide a short but critical burst.

## Scenario

P0 · Original practice incident

**Data transfer cost doubles after a release. What next?**

I’d check usage categories, traffic paths, cache hit rate and retry volume. If routing changed unexpectedly I’d pilot a correction on one traffic slice.

**Rollback** — I’d restore the old path if latency, availability or intended isolation gets worse.

**Result I’d verify** — I’d compare transferred bytes per request immediately and reconcile finalized cost data later. I’d add a usage anomaly alert.

## Tricky

P1 · Challenge the assumption

**Is today’s cost figure final?**

No. Billing data can arrive late or be revised. I’d avoid treating a partial day as a complete period.

## Debugging

**R** — Review existing Cost Explorer reports at matching granularity. Separate credits and one-time charges from recurring usage.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X41](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html) · [X1](https://dora.dev/guides/dora-metrics/)

- [Analyzing your costs and usage with AWS Cost Explorer - AWS Cost Management](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html)
- [DORA | DORA’s software delivery performance metrics](https://dora.dev/guides/dora-metrics/)


---

[Nginx and reverse proxies](../23-nginx/README.md) · [Python automation](../24-python/README.md)
