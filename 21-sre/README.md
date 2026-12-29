# SRE

[Home](../README.md) · [Answer strategy](../SPEAKING.md) · [Safety](../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**How would you explain an SLI, an SLO and an error budget?**

I’d measure a user outcome such as successful eligible requests. That measure is the indicator. The objective sets a target over a window, and the allowed shortfall gives us the budget for unreliability.

## Intermediate

P1 · Decision follow-up

**What does 99.9 percent mean over a million requests?**

With a request-based objective and exactly one million eligible requests, up to one thousand bad requests fit the budget. That is different from a time-based downtime allowance.

## Advanced

P2 · Trade-off follow-up

**How do you make an SLO useful for releases?**

I’d track how quickly the service consumes its budget and agree on responses before incidents. Fast sustained consumption can justify pausing risky changes while investigating.

## Scenario

P0 · Original practice incident

**The service meets availability but users complain. What next?**

I’d check whether slow or partial responses count as successful and break results down by route and client. I’d fix the affected path and propose a latency objective.

**Rollback** — I’d reverse the suspected release if the affected cohort worsens and the old version is compatible.

**Result I’d verify** — I’d verify the user journey and tail latency improve for the affected cohort. I’d keep the old measure visible while validating the new one.

## Tricky

P1 · Challenge the assumption

**Can error budgets be converted directly to downtime?**

Only for a suitable time-based objective. Request weighting changes the meaning.

## Debugging

**R** — Check the eligible-event definition, numerator, denominator, window, missing data and cohort distribution.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X35](https://sre.google/sre-book/service-level-objectives/) · [X1](https://dora.dev/guides/dora-metrics/)

- [Google SRE - Defining slo: service level objective meaning](https://sre.google/sre-book/service-level-objectives/)
- [DORA | DORA’s software delivery performance metrics](https://dora.dev/guides/dora-metrics/)

- [Related round · Incident management and RCA](../21-sre/incidents/README.md)
- [Related round · Backups and disaster recovery](../21-sre/recovery/README.md)
- [Related round · Availability and scalability](../21-sre/availability/README.md)

---

[Secrets and certificates](../20-devsecops/secrets/README.md) · [Incident management and RCA](../21-sre/incidents/README.md)
