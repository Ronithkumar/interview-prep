# OpenTelemetry

[Home](../README.md) · [Answer strategy](../SPEAKING.md) · [Safety](../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**How does OpenTelemetry help diagnose a slow request?**

I’d propagate trace context across services and record spans around meaningful work. A Collector can receive, process and export telemetry. I’d use the trace to locate the slow boundary and metrics to assess how widespread it is.

## Intermediate

P1 · Decision follow-up

**Why can a trace stop at a queue?**

The producer and consumer may fail to inject or extract context, or sampling can discard related spans. I’d follow one synthetic message and inspect both endpoints.

## Advanced

P2 · Trade-off follow-up

**How do you protect production when telemetry export fails?**

I’d bound queues and retries, monitor drops and isolate telemetry pressure from request processing. I’d decide which signals require stronger delivery guarantees.

## Scenario

P0 · Original practice incident

**The Collector runs but traces disappear. What next?**

I’d check the active traces pipeline, receiver acceptance, processor filtering and exporter failures. I’d correct the broken endpoint or pipeline reference on one instance.

**Rollback** — I’d restore the last healthy configuration if drop rates rise or application impact appears.

**Result I’d verify** — I’d verify one synthetic trace crosses the expected services, exporter errors fall and the backend receives spans again.

## Tricky

P1 · Challenge the assumption

**Does defining a receiver enable it?**

No. It must participate in the active service pipeline for the signal.

## Debugging

**R** — Check Collector service telemetry and export errors. P Restrict any debug exporter to synthetic traffic because it can print sensitive attributes.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X32](https://opentelemetry.io/docs/collector/troubleshooting/)

- [Troubleshooting | OpenTelemetry](https://opentelemetry.io/docs/collector/troubleshooting/)


---

[Log aggregation](../18-logging/README.md) · [DevSecOps](../20-devsecops/README.md)
