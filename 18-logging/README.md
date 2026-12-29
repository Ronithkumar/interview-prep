# Log aggregation

[Home](../README.md) · [Answer strategy](../SPEAKING.md) · [Safety](../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**How do you structure logs so they are useful on call?**

I’d capture timestamp, severity, service, environment, event and a correlation identifier. I’d redact sensitive fields before shipping and choose bounded labels for indexing. That lets me narrow a search without reading an entire stream.

## Intermediate

P1 · Decision follow-up

**Should a request ID be a Loki label?**

Usually no. Its high cardinality can create many tiny streams. I’d keep it as structured metadata or a searchable field and select streams by stable dimensions.

## Advanced

P2 · Trade-off follow-up

**How do you control logging cost without losing evidence?**

I’d identify the largest sources, remove duplicates and tune noisy debug output while preserving security, failure and audit requirements. I’d measure ingestion volume after each change.

## Scenario

P0 · Original practice incident

**Logs vanish after a collector update. What next?**

I’d follow a synthetic marker from source to receiver, filters, exporter and query. I’d fix the first stage where the marker disappears.

**Rollback** — I’d restore the previous pipeline if the marker remains missing or buffers continue to grow.

**Result I’d verify** — I’d confirm timely delivery and bounded duplication and add a low-rate heartbeat for each critical pipeline.

## Tricky

P1 · Challenge the assumption

**Does successful ingestion prove the query can find the event?**

No. Time parsing, tenant context and labels can send it outside the chosen view.

## Debugging

**R** — Compare source timestamps, dropped-record counters, queue growth and destination labels. Avoid displaying raw customer payloads.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X31](https://grafana.com/docs/loki/latest/get-started/labels/) · [X32](https://opentelemetry.io/docs/collector/troubleshooting/)

- [Understand labels | Grafana Loki documentation](https://grafana.com/docs/loki/latest/get-started/labels/)
- [Troubleshooting | OpenTelemetry](https://opentelemetry.io/docs/collector/troubleshooting/)


---

[Grafana](../17-monitoring/grafana/README.md) · [OpenTelemetry](../19-observability/README.md)
