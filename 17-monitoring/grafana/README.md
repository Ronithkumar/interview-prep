# Grafana

[Home](../../README.md) · [Answer strategy](../../SPEAKING.md) · [Safety](../../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**How do you build a useful Grafana dashboard?**

I’d start with a user question such as whether requests are slow or failing. I’d show volume, error ratio and latency together, then link to per-service evidence. Every panel needs clear scope, units and time range.

## Intermediate

P1 · Decision follow-up

**A panel is empty. Where do you start?**

I’d check selected time, variables, data source and the rendered query. Then I’d inspect the raw response before changing the visualization.

## Advanced

P2 · Trade-off follow-up

**How can a dashboard hide a real problem?**

Aggregation can dilute failures confined to one zone or version. I’d compare the global view with a bounded breakdown and verify the denominator before interpreting a ratio.

## Scenario

P0 · Original practice incident

**The graph becomes flat after an edit. What next?**

I’d compare the query and raw values with the last dashboard revision. If the data varies but the graph does not, I’d inspect transformations and units.

**Rollback** — I’d restore the prior panel revision if the edit conceals a known incident.

**Result I’d verify** — I’d replay the incident window, compare raw and displayed values and save a regression example for future edits.

## Tricky

P1 · Challenge the assumption

**Does a dashboard gap prove an outage?**

No. A data-source error, transformation or time filter can create the same display.

## Debugging

**R** — Panel inspector shows the query and returned data. Check variable substitution and time boundaries before touching ingestion.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X30](https://grafana.com/docs/grafana/latest/panels-visualizations/panel-inspector/) · [X29](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/)

- [The panel inspect view | Grafana documentation](https://grafana.com/docs/grafana/latest/panels-visualizations/panel-inspector/)
- [Alerting rules | Prometheus](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/)


---

[Prometheus](../../17-monitoring/prometheus/README.md) · [Log aggregation](../../18-logging/README.md)
