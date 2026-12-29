# Prometheus

[Home](../../README.md) · [Answer strategy](../../SPEAKING.md) · [Safety](../../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**How does a Prometheus alert reach an engineer?**

Prometheus evaluates a rule against time series. A matching result can become pending and then firing after its configured duration. Alertmanager handles routing, grouping and suppression before a receiver delivers the notification.

## Intermediate

P1 · Decision follow-up

**Why use a for duration?**

I’d use it to avoid paging on short spikes. For a severe outage I’d choose a delay that still fits the response objective and account for evaluation intervals.

## Advanced

P2 · Trade-off follow-up

**Why might an alert never finish pending?**

Its expression may stop returning the same label set between evaluations. I’d examine the exact series, data gaps and changing labels before reducing the duration.

## Scenario

P0 · Original practice incident

**An alert is firing but nobody was notified. What next?**

I’d trace it through Alertmanager, matching routes, silences, inhibition and receiver logs. I’d correct the first failed routing condition.

**Rollback** — I’d restore the previous routing rules and maintain an alternate contact path until delivery is proven.

**Result I’d verify** — I’d send a controlled test to the intended receiver and verify both notification and resolution. I’d keep an end-to-end delivery check.

## Tricky

P1 · Challenge the assumption

**Is an empty result equivalent to zero errors?**

No. Missing series and a measured zero are different. I’d monitor telemetry availability independently.

## Debugging

**R** — Compare the expression at the failure time with target health, rule state and the matching Alertmanager route.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X29](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/) · [Y16](https://prometheus.io/docs/alerting/latest/alertmanager/)

- [Alerting rules | Prometheus](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/)
- [Alertmanager | Prometheus](https://prometheus.io/docs/alerting/latest/alertmanager/)


---

[GitOps and Argo CD](../../16-gitops/README.md) · [Grafana](../../17-monitoring/grafana/README.md)
