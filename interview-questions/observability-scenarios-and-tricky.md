# OpenTelemetry · 24 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/observability.md) · [Concepts](observability.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Trace and signal diagnosis](#topic-1) · 11 questions · [Scenarios](#ot401) / [Tricky questions](#ot501)
- [2. Capacity, sampling, security and configuration](#topic-2) · 13 questions · [Scenarios](#ot405) / [Tricky questions](#ot502)

<a name="topic-1"></a>
## 1. Trace and signal diagnosis

**Scenarios**

<a name="ot401"></a>
### 1. The Collector runs but traces disappear. What next?

**Situation and task**

The process is healthy, but the tracing backend no longer shows expected spans.

**Action**

Confirm scope and time. Trace one approved synthetic request, inspect SDK export, active traces pipeline, receiver accepted/refused spans, filtering/sampling and exporter queue/errors. Compare with backend ingestion and time/tenant filters. Use the exact configured protocol and make one reversible fix if authorized.

**Result to verify**

Synthetic trace appears with expected spans, exporter errors decline and steady-state user latency stays healthy.

**Rollback boundary**

Restore last healthy configuration if drops increase or application impact appears; preserve diagnostic evidence.

**Follow-up — Why not restart immediately?**

It may erase buffered data or evidence and not address the broken pipeline.

**Prevent recurrence**

End-to-end synthetic tracing and Collector internal telemetry outside the failing pipeline.

[Commands and interpretation](../cheatsheets/observability.md#case-ot401)

*References:* P0 · Original scenario · [troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/) · [configuration](https://opentelemetry.io/docs/collector/configuration/) · [internal telemetry](https://opentelemetry.io/docs/collector/internal-telemetry/)

<a name="ot402"></a>
### 2. The application exporter receives connection refused. What next?

**Situation and task**

SDK attempts to export but reports refused connections.

**Action**

Confirm intended protocol, endpoint host/port, receiver availability and DNS or service name. From an authorized observation point, inspect listener and service routing; determine whether only one workload or all are affected. Check config version and whether receiver is enabled. Do not expose an unauthenticated receiver to fix connectivity.

**Result to verify**

Approved synthetic span is accepted at the expected receiver and reaches the backend.

**Rollback boundary**

Revert the verified erroneous endpoint or approved receiver route; retain TLS and access control.

**Follow-up — Can the port be open but still fail?**

Yes, protocol/TLS/authentication may mismatch.

**Prevent recurrence**

Endpoint contract and smoke test using correct protocol, authentication and TLS.

[Commands and interpretation](../cheatsheets/observability.md#case-ot402)

*References:* P0 · Original scenario · [otlp exporter](https://opentelemetry.io/docs/languages/sdk-configuration/otlp-exporter/) · [otlp](https://opentelemetry.io/docs/specs/otlp/) · [troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/)

<a name="ot403"></a>
### 3. The exporter reports HTTP 404 or gRPC UNIMPLEMENTED. What next?

**Situation and task**

The target is reachable but refuses the requested export operation.

**Action**

Compare exporter protocol and configured endpoint with the documented receiver. For HTTP inspect exact signal path, such as /v1/traces, versus base endpoint behavior. For gRPC confirm service implementation and HTTP/2 path through proxy. Check that the signal is supported. Inspect approved logs without exposing credentials.

**Result to verify**

Synthetic request of correct signal reaches the intended backend without protocol error.

**Rollback boundary**

Restore prior verified endpoint and transport under change control.

**Follow-up — Does changing ports alone fix the problem?**

No; actual protocol, path and implementation need to agree.

**Prevent recurrence**

Validate signal routes, proxy and exporter compatibility in staging.

[Commands and interpretation](../cheatsheets/observability.md#case-ot403)

*References:* P0 · Original scenario · [otlp](https://opentelemetry.io/docs/specs/otlp/) · [otlp exporter](https://opentelemetry.io/docs/languages/sdk-configuration/otlp-exporter/) · [troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/)

<a name="ot404"></a>
### 4. A downstream service begins a new trace after a queue. What next?

**Situation and task**

Producer traces exist, but consumer processing appears under an unrelated trace ID.

**Action**

Follow one synthetic message with approved non-sensitive identifiers. Confirm producer injection and consumer extraction in message metadata, propagation library compatibility and asynchronous context lifecycle. Inspect parent and span links using relevant messaging conventions. Check SDK sampling and export separately.

**Result to verify**

Synthetic producer and consumer are connected by the expected parent or link relationship and business processing remains correct.

**Rollback boundary**

Restore previous instrumentation or propagation configuration if it breaks the consumer or exposes context unexpectedly.

**Follow-up — Does same trace ID prove message authorization?**

No; propagation and security identity are independent.

**Prevent recurrence**

Message propagation contract tests across producer/consumer boundaries.

[Commands and interpretation](../cheatsheets/observability.md#case-ot404)

*References:* P0 · Original scenario · [context propagation](https://opentelemetry.io/docs/concepts/context-propagation/) · [messaging spans](https://opentelemetry.io/docs/specs/semconv/messaging/messaging-spans/) · [api](https://opentelemetry.io/docs/specs/otel/trace/api/)

<a name="ot409"></a>
### 5. Logs exist for a trace ID but the trace is missing. What next?

**Situation and task**

A backend log contains a trace ID but search cannot locate spans.

**Action**

Confirm tenant, time range, retention and exact trace ID format. Inspect instrumentation export and SDK sampling, then Collector filtering, tail sampling and queue failures. A log can include a valid ID even when corresponding spans are intentionally not exported. Use a controlled test with known sample policy to narrow the boundary.

**Result to verify**

Synthetic sampled trace and correlated log are searchable as expected and documented sampling behavior holds.

**Rollback boundary**

Restore a misconfigured approved sampling or export path if evidence supports it; don't turn on unlimited sampling in production.

**Follow-up — Can all logs be used to reconstruct complete traces?**

No; logs may omit timing, links, attributes and span structure.

**Prevent recurrence**

Correlated field tests, sample-policy visibility and backend retention review.

[Commands and interpretation](../cheatsheets/observability.md#case-ot409)

*References:* P0 · Original scenario · [logs](https://opentelemetry.io/docs/concepts/signals/logs/) · [traces](https://opentelemetry.io/docs/concepts/signals/traces/) · [sampling](https://opentelemetry.io/docs/concepts/sampling/) · [troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/)

<a name="ot412"></a>
### 6. Traces arrive but metrics are absent. What next?

**Situation and task**

The same Collector receives traces but expected application metrics are missing.

**Action**

Check metric SDK/instrument initialization and export reader, signal-specific exporter endpoint, active metrics receiver/pipeline and processor compatibility. Inspect metric points accepted/refused and backend ingestion. Confirm expected instrument and temporality or transformation, and whether the dashboard searches the right resource attributes.

**Result to verify**

Synthetic metric increments and appears with correct identity and intended aggregation; traces continue working.

**Rollback boundary**

Restore validated metrics pipeline configuration if a release removed or misrouted it.

**Follow-up — Does OTLP trace export imply metrics export is enabled?**

No; the signals have distinct SDK and pipeline settings.

**Prevent recurrence**

Per-signal smoke tests, schema checks and pipeline validation.

[Commands and interpretation](../cheatsheets/observability.md#case-ot412)

*References:* P0 · Original scenario · [configuration](https://opentelemetry.io/docs/collector/configuration/) · [sdk](https://opentelemetry.io/docs/specs/otel/metrics/sdk/) · [otlp exporter](https://opentelemetry.io/docs/languages/sdk-configuration/otlp-exporter/) · [troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/)

**Tricky questions**

<a name="ot501"></a>
### 7. Does defining a receiver enable it?

**Interview answer**

No. It must be referenced in the active service pipeline for the supported signal. A receiver defined in configuration may remain unused, or be attached only to metrics while the expected traces never arrive. I check the effective pipeline and the selected distribution's component support.

**Follow-up — What about extensions?**

They are activated through the service extensions configuration.

*References:* P1 · Documentation-based · [configuration](https://opentelemetry.io/docs/collector/configuration/) · [troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/)

<a name="ot503"></a>
### 8. Is every exported span part of a complete trace?

**Interview answer**

No. Context may be broken, spans may have been sampled out or dropped, or some services may be uninstrumented. A backend can display partial traces. I verify expected service boundaries and compare with an approved synthetic transaction.

**Follow-up — Can a successful root span prove every child span arrived?**

No.

*References:* P1 · Documentation-based · [traces](https://opentelemetry.io/docs/concepts/signals/traces/) · [sampling](https://opentelemetry.io/docs/concepts/sampling/) · [README.md](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/processor/tailsamplingprocessor/README.md)

<a name="ot504"></a>
### 9. Does setting sampled flag mean a span is guaranteed to appear?

**Interview answer**

No. The flag communicates a sampling decision, not delivery confirmation. SDK export, pipeline filters, queue failures, backend limits and retention still affect whether the span is visible.

**Follow-up — Can a trace ID exist even if no span is exported?**

Yes; context propagation and actual delivery are different.

*References:* P1 · Documentation-based · [trace context](https://www.w3.org/TR/trace-context/) · [api](https://opentelemetry.io/docs/specs/otel/trace/api/) · [sampling](https://opentelemetry.io/docs/concepts/sampling/)

<a name="ot505"></a>
### 10. Can you sum all span durations to get the request duration?

**Interview answer**

Not generally. Parent spans may include children, and concurrent calls overlap. Summing every span double-counts elapsed time. I measure the root or relevant request interval and inspect the critical path and concurrency for bottlenecks.

**Follow-up — Can two parallel 100ms child spans add only 100ms elapsed time?**

Yes, if they fully overlap; exact wall-clock timing depends on the timeline.

*References:* P1 · Documentation-based · [traces](https://opentelemetry.io/docs/concepts/signals/traces/) · [api](https://opentelemetry.io/docs/specs/otel/trace/api/)

<a name="ot506"></a>
### 11. Does baggage automatically become metric labels or span attributes?

**Interview answer**

No. Baggage is separate propagated context; instrumentation or processors must explicitly copy selected values. I only do that for allowed fields, because exposing sensitive data or high-cardinality values can cause privacy and cost problems.

**Follow-up — Is baggage encrypted independently from transport?**

No; rely on suitable transport and avoid sensitive baggage altogether.

*References:* P1 · Documentation-based · [baggage](https://opentelemetry.io/docs/concepts/signals/baggage/) · [context propagation](https://opentelemetry.io/docs/concepts/context-propagation/)

<a name="topic-2"></a>
## 2. Capacity, sampling, security and configuration

**Scenarios**

<a name="ot405"></a>
### 12. The Collector memory rises and queues fill. What do you check?

**Situation and task**

Collector memory and queue utilization spike during peak telemetry volume.

**Action**

Check received rates, memory limiter refusals, exporter queue growth, send failure and backend latency. Determine if ingestion exceeds sustainable egress, if a destination is throttling, or if new labels/sampling expand memory. Use the smallest approved mitigation such as reducing approved noncritical telemetry or improving bottleneck capacity. Avoid unbounded queues.

**Result to verify**

Memory remains within safe limits, queues drain, intended signals arrive and request latency is unaffected.

**Rollback boundary**

Undo a queue or sampling tweak if memory, data loss or application latency worsens.

**Follow-up — Does increasing queue size improve export throughput?**

Not by itself. It increases available buffering but egress bottleneck remains.

**Prevent recurrence**

Capacity rehearsal, bounded queues, memory limiter and alerts.

[Commands and interpretation](../cheatsheets/observability.md#case-ot405)

*References:* P0 · Original scenario · [internal telemetry](https://opentelemetry.io/docs/collector/internal-telemetry/) · [scaling](https://opentelemetry.io/docs/collector/scaling/) · [resiliency](https://opentelemetry.io/docs/collector/resiliency/) · [performance](https://opentelemetry.io/docs/collector/performance/)

<a name="ot406"></a>
### 13. The telemetry backend is unavailable. What is your recovery plan?

**Situation and task**

A backend outage leaves exporters retrying and queues expanding.

**Action**

Confirm destination outage via approved health and export evidence. Observe queued data, capacity, retries and application performance. Prevent telemetry pressure from affecting requests; prioritize approved critical signals and consider an already authorized destination if available. Preserve queues when possible instead of restarting blindly. Coordinate when backend can accept backlog.

**Result to verify**

Backlog drains within destination capacity, permanent failure counts stabilize, synthetic data arrives and services stay healthy.

**Rollback boundary**

Return routing/limits to original validated values after recovery when safe; do not cut over to unauthorized endpoints.

**Follow-up — Does every send failure represent lost data?**

No; some failures may be retried, depending on metric and exporter behavior.

**Prevent recurrence**

Retry and buffer limits, durable queues where justified, tested recovery and explicit loss policy.

[Commands and interpretation](../cheatsheets/observability.md#case-ot406)

*References:* P0 · Original scenario · [resiliency](https://opentelemetry.io/docs/collector/resiliency/) · [README.md](https://github.com/open-telemetry/opentelemetry-collector/blob/main/exporter/exporterhelper/README.md) · [internal telemetry](https://opentelemetry.io/docs/collector/internal-telemetry/) · [E93](../research/INTERVIEW-EXPERIENCES.md#e93)

<a name="ot407"></a>
### 14. Tail sampling keeps incomplete traces after adding Collector replicas. What next?

**Situation and task**

Sampling gateway was scaled horizontally and traces are missing expected spans.

**Action**

Verify routing by trace ID and replica membership, then compare accepted traces, sampler decision timing, late spans, upstream sampling and memory limits. Ordinary round-robin can split a trace across instances. If supported, correct consistent trace routing in a controlled change and test with synthetic multi-service spans.

**Result to verify**

Expected spans of synthetic traces arrive together at intended sampling instance, sampler metrics and drops improve.

**Rollback boundary**

Revert faulty routing or scaling change when it causes additional data loss; don't assume lost spans can be recreated.

**Follow-up — Can increasing decision wait solve random routing?**

No; spans on another instance remain unavailable to that decision.

**Prevent recurrence**

Trace-aware routing, capacity estimates, migration/drain planning and sampling tests.

[Commands and interpretation](../cheatsheets/observability.md#case-ot407)

*References:* P0 · Original scenario · [README.md](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/processor/tailsamplingprocessor/README.md) · [scaling](https://opentelemetry.io/docs/collector/scaling/) · [sampling](https://opentelemetry.io/docs/concepts/sampling/)

<a name="ot408"></a>
### 15. Telemetry cost spikes after adding a request-ID attribute to metrics. What next?

**Situation and task**

Time-series count and Collector memory increase after instrumentation update.

**Action**

Correlate growth with deployment and distinct dimension values. Confirm whether unique IDs are on metric data points or resource attributes. Remove or restrict unnecessary dimensions using an approved instrumentation correction or supported aggregation/filtering, ensuring distinct streams do not merge incorrectly. Keep diagnostic identifiers in approved trace/log locations when necessary.

**Result to verify**

Unique series count and memory reduce while metric totals and key dashboards remain valid.

**Rollback boundary**

Revert the dimension change if it breaks metric accuracy or critical dashboards; correct aggregation explicitly.

**Follow-up — Can dropping a label double-count metrics?**

Improper merging or incompatible aggregation may corrupt interpretation; validate totals.

**Prevent recurrence**

Dimension budgets, schema review and synthetic high-cardinality tests.

[Commands and interpretation](../cheatsheets/observability.md#case-ot408)

*References:* P0 · Original scenario · [sdk](https://opentelemetry.io/docs/specs/otel/metrics/sdk/) · [performance](https://opentelemetry.io/docs/collector/performance/) · [semconv](https://opentelemetry.io/docs/specs/semconv/)

<a name="ot410"></a>
### 16. A Collector configuration starts failing after upgrade. What next?

**Situation and task**

An updated image fails validation or cannot instantiate a configured component.

**Action**

Compare exact image/version/distribution with the last known working build. Validate the effective approved configuration, component identifiers and supported options. Investigate version-specific renames or removed components and confirm actual pipeline activation. Test the correction on an isolated instance.

**Result to verify**

Exact intended config validates with the matching binary; synthetic traces, metrics and logs reach their approved backends.

**Rollback boundary**

Restore the known-good compatible image/config pair if the rollout cannot safely start.

**Follow-up — Does the same YAML always work across distributions?**

No; components and settings vary.

**Prevent recurrence**

Pinned versions, update review and configuration/integration validation.

[Commands and interpretation](../cheatsheets/observability.md#case-ot410)

*References:* P0 · Original scenario · [configuration](https://opentelemetry.io/docs/collector/configuration/) · [troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/) · [components](https://opentelemetry.io/docs/concepts/components/)

<a name="ot411"></a>
### 17. Sensitive information appears in traces. What should you do?

**Situation and task**

An approved review detects a sensitive attribute being attached to telemetry.

**Action**

Treat the exposure according to internal security policy. Stop further collection of the field at source as soon as an approved change permits, inspect baggage and downstream copies, and coordinate with security and data owners for retained data handling. Add tested filtering or redaction as defense in depth. Do not export or print the sensitive value during diagnosis.

**Result to verify**

Synthetic forbidden field is absent from all approved outputs, required safe fields remain, and affected data handling is recorded by authorized owners.

**Rollback boundary**

If a redaction change breaks critical telemetry, preserve the privacy boundary and use an approved safe alternative; never restore sensitive collection merely for convenience.

**Follow-up — Can deleting one dashboard remove all copies?**

No; storage, exports and retention are separate.

**Prevent recurrence**

Attribute allowlists, secure transport, access restrictions and regression fixtures.

[Commands and interpretation](../cheatsheets/observability.md#case-ot411)

*References:* P0 · Original scenario · [handling sensitive data](https://opentelemetry.io/docs/security/handling-sensitive-data/) · [config best practices](https://opentelemetry.io/docs/security/config-best-practices/) · [baggage](https://opentelemetry.io/docs/concepts/signals/baggage/)

**Tricky questions**

<a name="ot502"></a>
### 18. Does the Collector store telemetry forever?

**Interview answer**

No. It is a processing and delivery component. Some exporters support bounded memory or persistent queues to hold pending data, but that is not long-term observability storage. A backend handles retention and queries. Queue capacity and retry rules can cause loss.

**Follow-up — Can restarting a Collector lose telemetry?**

Yes, especially with memory queues, in-flight data or unsupported durability.

*References:* P1 · Documentation-based · [collector](https://opentelemetry.io/docs/collector/) · [resiliency](https://opentelemetry.io/docs/collector/resiliency/)

<a name="ot507"></a>
### 19. Can tail sampling recover spans dropped by SDK head sampling?

**Interview answer**

No; the Collector can only make decisions from data it receives. If early sampling removed spans, the tail sampler cannot reconstruct them. Design upstream selection and tail policy together based on coverage, capacity and privacy.

**Follow-up — Can a tail sampler always know every trace is complete?**

No; late spans and missing instrumentation can prevent that.

*References:* P1 · Documentation-based · [sampling](https://opentelemetry.io/docs/concepts/sampling/) · [README.md](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/processor/tailsamplingprocessor/README.md)

<a name="ot508"></a>
### 20. Does a full exporter queue mean all records are permanently lost?

**Interview answer**

No. Some records may still be queued or retried, but new enqueue attempts can be rejected and items may ultimately be lost due to capacity, retry limits or storage failure. I inspect queue occupancy and failure categories rather than equating backlog with loss.

**Follow-up — Can bounded queues protect the workload?**

Yes when applied appropriately, but blocking and upstream retries must also be considered.

*References:* P1 · Documentation-based · [resiliency](https://opentelemetry.io/docs/collector/resiliency/) · [README.md](https://github.com/open-telemetry/opentelemetry-collector/blob/main/exporter/exporterhelper/README.md) · [internal telemetry](https://opentelemetry.io/docs/collector/internal-telemetry/)

<a name="ot509"></a>
### 21. Can you use a debug exporter on all production traffic to inspect failures?

**Interview answer**

Not safely by default. Debug export may print attributes or sensitive payloads and consume resources. I prefer approved synthetic traffic in an isolated test configuration with bounded output and restricted access. In production only use specific authorized diagnostics and redaction.

**Follow-up — Does a debug exporter send to the intended backend?**

No; it provides local debug output, depending on configuration.

*References:* P1 · Documentation-based · [troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/) · [config best practices](https://opentelemetry.io/docs/security/config-best-practices/) · [handling sensitive data](https://opentelemetry.io/docs/security/handling-sensitive-data/)

<a name="ot510"></a>
### 22. Does OTLP guarantee exactly-once delivery across the entire pipeline?

**Interview answer**

No. OTLP defines exchange and retry behavior between endpoints, but a multi-hop pipeline can lose or duplicate data, particularly on retries or crashes. A successful response may only mean that hop accepted data. I verify end-to-end delivery separately and choose appropriate durability.

**Follow-up — Does persistence remove the need for retry limits?**

No; disk capacity, availability and operational requirements still matter.

*References:* P1 · Documentation-based · [otlp](https://opentelemetry.io/docs/specs/otlp/) · [resiliency](https://opentelemetry.io/docs/collector/resiliency/) · [README.md](https://github.com/open-telemetry/opentelemetry-collector/blob/main/exporter/exporterhelper/README.md)

<a name="ot511"></a>
### 23. Can unique trace IDs be used as metric dimensions freely?

**Interview answer**

No. A distinct value per request can cause enormous cardinality and increase memory and storage cost. I prefer limited dimensions such as templated route or result category and use approved trace/log correlation for individual requests.

**Follow-up — Are exemplars the same as labeling every metric point with a trace ID?**

No. Exemplars associate representative measurements with context without creating a regular series for each trace ID.

*References:* P1 · Documentation-based · [sdk](https://opentelemetry.io/docs/specs/otel/metrics/sdk/) · [semconv](https://opentelemetry.io/docs/specs/semconv/) · [performance](https://opentelemetry.io/docs/collector/performance/)

<a name="ot512"></a>
### 24. Does OpenTelemetry remove all backend-vendor differences?

**Interview answer**

No. It standardizes instrumentation and exchange, but backends differ in feature support, aggregation, storage, query languages and cost. I test mappings, semantic convention handling and alert migration before switching. Vendor-neutral telemetry reduces coupling, not all migration risk.

**Follow-up — What happens if a backend cannot accept one signal?**

Use an explicitly supported destination or conversion with tested semantics; never assume automatic compatibility.

*References:* P1 · Documentation-based · [what is opentelemetry](https://opentelemetry.io/docs/what-is-opentelemetry/) · [collector](https://opentelemetry.io/docs/collector/) · [otlp](https://opentelemetry.io/docs/specs/otlp/)

## Labs

Run `python3 tools/check_otel_fixtures.py` using standard Python. Synthetic models only, no SDK, Collector, network or credentials.

### Lab 1 — Validate basic trace-context syntax
Inspect valid and invalid W3C version 00 synthetic headers; predict which contain valid nonzero trace/parent IDs and lowercase hex.
**Acceptance criteria** Valid sample passes; zero trace ID and parent ID or uppercase hex fail. 4 checks. This is only a limited v00 syntax fixture, not full propagation implementation.

### Lab 2 — Find inactive Collector receiver
Given a dictionary representing a traces pipeline, identify the defined-but-unused receiver and the absent metrics pipeline.
**Acceptance criteria** Only the configured OTLP traces receiver is considered active; other combinations fail. 4 checks. No full YAML/component validation.

### Lab 3 — Predict cardinality, privacy and routing
Compare unique route/request ID combinations against route-only dimensions, remove synthetic sensitive fields, and inspect a fixed-shard trace-affinity model.
**Acceptance criteria** 1000 combinations reduce to one route, the allowlisted records contain only the route and a trace ID maps deterministically within a fixed shard set. 5 checks. Real load-balancing exporters, metrics aggregation and redaction are not modeled.

### Lab 4 — Reason about bounded buffering
A queue holds 100 units. Model arrivals during a destination outage, overflow, then backlog drain.
**Acceptance criteria** 70 accepted, then 30 rejected on a second arrival of 60; queue at 100; drain by 60 then remaining 40. 4 checks. Ordering and units are synthetic; actual Collector settings depend on exporter implementation, batches, blocking and retry policy.

[Home](../README.md) · [Concepts](observability.md) · [Scenarios and tricky](observability-scenarios-and-tricky.md) · [Debug](../cheatsheets/observability.md)
