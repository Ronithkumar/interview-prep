# DevOps and SDLC

[Home](../README.md) · [Answer strategy](../SPEAKING.md) · [Safety](../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**What does DevOps change in a team?**

I’d give people building a service a share in how it runs. A release needs automated feedback, an owner and a way to recover. For a small API, I’d start by making the build repeatable and its user errors visible to the team.

## Intermediate

P1 · Decision follow-up

**Which metric would you start with?**

I’d pair lead time with failure and recovery measures. Faster delivery has limited value if every change creates manual repair work.

## Advanced

P2 · Trade-off follow-up

**How would you improve delivery safely?**

I’d shrink change size, shorten feedback loops and compare outcomes for the same service over time. Comparing unrelated teams can reward the wrong behavior.

## Scenario

P0 · Original practice incident

**Releases are faster but more incidents occur. What would you do?**

I’d match incidents to deployments and inspect the first failed control. If skipped tests explain the rise, I’d reinstate that gate for risky changes.

**Rollback** — Restore the previous release process if the pilot increases disruption.

**Result I’d verify** — I’d compare failed deployments and recovery time over comparable release windows, then keep a regression check for the missed failure.

## Tricky

P1 · Challenge the assumption

**Is deployment frequency a target for individuals?**

No. It describes a delivery system. A higher count alone says little about customer outcomes.

## Debugging

**R** — Compare change, deployment and incident IDs in the same service and period. Distinguish rollbacks from unrelated alerts.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X1](https://dora.dev/guides/dora-metrics/) · [X36](https://sre.google/sre-book/managing-incidents/)

- [DORA | DORA’s software delivery performance metrics](https://dora.dev/guides/dora-metrics/)
- [Google SRE - Incident Management: Key to Restore Operations](https://sre.google/sre-book/managing-incidents/)


---

[Home](../README.md) · [Answer strategy](../SPEAKING.md) · [Safety](../troubleshooting/README.md#risk-labels)
