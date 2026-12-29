# Incident management and RCA

[Home](../../README.md) · [Answer strategy](../../SPEAKING.md) · [Safety](../../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**How would you lead the first minutes of an incident?**

I’d state user impact and uncertainty, establish ownership and a communication channel, then separate coordination, technical investigation and updates. I’d preserve a timeline and prioritize a safe way to restore service.

## Intermediate

P1 · Decision follow-up

**When do you escalate?**

I’d escalate early if impact grows, a dependency needs a different owner or we risk losing evidence or data. I’d give the next team a specific question and the evidence already collected.

## Advanced

P2 · Trade-off follow-up

**What makes an RCA useful?**

I’d separate the trigger from contributing conditions, explain why detection or recovery lagged and give each preventive change an owner and a validation test. I’d avoid unsupported conclusions.

## Scenario

P0 · Original practice incident

**Several engineers want to change production at once. What do you do?**

I’d assign one change owner, allow parallel observation and choose the smallest reversible mitigation with an explicit abort condition.

**Rollback** — If impact worsens, I’d have the owner reverse that one change and record the outcome before another intervention.

**Result I’d verify** — I’d confirm recovery with user-visible signals and affected teams, then retain an action tracker and conduct a blameless review.

## Tricky

P1 · Challenge the assumption

**Does the last deployment automatically become the root cause?**

No. Timing creates a hypothesis. A comparison, rollback result or reproducible failure strengthens it.

## Debugging

**R** — Build a UTC timeline with deployments, alerts, sample request IDs and decision owners. Preserve sensitive evidence only in approved systems.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X36](https://sre.google/sre-book/managing-incidents/) · [X35](https://sre.google/sre-book/service-level-objectives/) · [E11](../../research/INTERVIEW-EXPERIENCES.md#e11)

- [Google SRE - Incident Management: Key to Restore Operations](https://sre.google/sre-book/managing-incidents/)
- [Google SRE - Defining slo: service level objective meaning](https://sre.google/sre-book/service-level-objectives/)


---

[SRE](../../21-sre/README.md) · [Backups and disaster recovery](../../21-sre/recovery/README.md)
