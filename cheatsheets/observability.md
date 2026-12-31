# OpenTelemetry · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/observability.md) · [Scenarios](../interview-questions/observability-scenarios-and-tricky.md) · [Safety guide](README.md)

Diagnostic examples are local or read-only on explicitly authorized systems. Internal metric identifiers and suffixes vary by Collector release/export format; confirm actual names and labels. Printed examples do not issue network requests. Use an installed matching Collector validation command only against isolated approved local config. Never expose private trace IDs, payloads or credentials; use approved synthetic traffic for debug exporter. Do not change sampling, routing, storage or production workloads without authorized change control. Avoid unlimited diagnostic traffic and debug output.

## Find the symptom

- [The Collector runs but traces disappear. What next?](#case-ot401)
- [The application exporter receives connection refused. What next?](#case-ot402)
- [The exporter reports HTTP 404 or gRPC UNIMPLEMENTED. What next?](#case-ot403)
- [A downstream service begins a new trace after a queue. What next?](#case-ot404)
- [The Collector memory rises and queues fill. What do you check?](#case-ot405)
- [The telemetry backend is unavailable. What is your recovery plan?](#case-ot406)
- [Tail sampling keeps incomplete traces after adding Collector replicas. What next?](#case-ot407)
- [Telemetry cost spikes after adding a request-ID attribute to metrics. What next?](#case-ot408)
- [Logs exist for a trace ID but the trace is missing. What next?](#case-ot409)
- [A Collector configuration starts failing after upgrade. What next?](#case-ot410)
- [Sensitive information appears in traces. What should you do?](#case-ot411)
- [Traces arrive but metrics are absent. What next?](#case-ot412)

## Case OT401

[OT401 · The Collector runs but traces disappear. What next?](../interview-questions/observability-scenarios-and-tricky.md#ot401)

**Scope** — The process is healthy, but the tracing backend no longer shows expected spans.

**R/P · Evidence and commands** — otelcol_receiver_accepted_spans; otelcol_receiver_refused_spans; otelcol_exporter_sent_spans; otelcol_exporter_send_failed_spans

**Interpret** — Illustrative internal metric base names, verify actual suffixes and available labels/version. Different stages may legitimately filter or retry.

**Mitigate · C** — Confirm scope and time. Trace one approved synthetic request, inspect SDK export, active traces pipeline, receiver accepted/refused spans, filtering/sampling and exporter queue/errors. Compare with backend ingestion and time/tenant filters. Use the exact configured protocol and make one reversible fix if authorized.

**Rollback** — Restore last healthy configuration if drops increase or application impact appears; preserve diagnostic evidence.

**Verify** — Synthetic trace appears with expected spans, exporter errors decline and steady-state user latency stays healthy.

**Prevent** — End-to-end synthetic tracing and Collector internal telemetry outside the failing pipeline.

[troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/) · [configuration](https://opentelemetry.io/docs/collector/configuration/) · [internal telemetry](https://opentelemetry.io/docs/collector/internal-telemetry/)

## Case OT402

[OT402 · The application exporter receives connection refused. What next?](../interview-questions/observability-scenarios-and-tricky.md#ot402)

**Scope** — SDK attempts to export but reports refused connections.

**P · Authorized diagnostic or offline fixture**

```bash
ss -lnt
```

**Interpret** — Read-only on an authorized Collector host; listener presence is not proof of end-to-end OTLP acceptance.

**Mitigate · C** — Confirm intended protocol, endpoint host/port, receiver availability and DNS or service name. From an authorized observation point, inspect listener and service routing; determine whether only one workload or all are affected. Check config version and whether receiver is enabled. Do not expose an unauthenticated receiver to fix connectivity.

**Rollback** — Revert the verified erroneous endpoint or approved receiver route; retain TLS and access control.

**Verify** — Approved synthetic span is accepted at the expected receiver and reaches the backend.

**Prevent** — Endpoint contract and smoke test using correct protocol, authentication and TLS.

[otlp exporter](https://opentelemetry.io/docs/languages/sdk-configuration/otlp-exporter/) · [otlp](https://opentelemetry.io/docs/specs/otlp/) · [troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/)

## Case OT403

[OT403 · The exporter reports HTTP 404 or gRPC UNIMPLEMENTED. What next?](../interview-questions/observability-scenarios-and-tricky.md#ot403)

**Scope** — The target is reachable but refuses the requested export operation.

**R/P · Evidence and commands** — OTLP/gRPC example 4317; OTLP/HTTP example 4318/v1/traces

**Interpret** — Prints conventional defaults only; real ports are configurable.

**Mitigate · C** — Compare exporter protocol and configured endpoint with the documented receiver. For HTTP inspect exact signal path, such as /v1/traces, versus base endpoint behavior. For gRPC confirm service implementation and HTTP/2 path through proxy. Check that the signal is supported. Inspect approved logs without exposing credentials.

**Rollback** — Restore prior verified endpoint and transport under change control.

**Verify** — Synthetic request of correct signal reaches the intended backend without protocol error.

**Prevent** — Validate signal routes, proxy and exporter compatibility in staging.

[otlp](https://opentelemetry.io/docs/specs/otlp/) · [otlp exporter](https://opentelemetry.io/docs/languages/sdk-configuration/otlp-exporter/) · [troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/)

## Case OT404

[OT404 · A downstream service begins a new trace after a queue. What next?](../interview-questions/observability-scenarios-and-tricky.md#ot404)

**Scope** — Producer traces exist, but consumer processing appears under an unrelated trace ID.

**R/P · Evidence and commands** — synthetic traceparent: 00-0123456789abcdef0123456789abcdef-0123456789abcdef-01

**Interpret** — Prints a syntactically plausible v00 example; inspect actual synthetic carrier and links only in approved test environment.

**Mitigate · C** — Follow one synthetic message with approved non-sensitive identifiers. Confirm producer injection and consumer extraction in message metadata, propagation library compatibility and asynchronous context lifecycle. Inspect parent and span links using relevant messaging conventions. Check SDK sampling and export separately.

**Rollback** — Restore previous instrumentation or propagation configuration if it breaks the consumer or exposes context unexpectedly.

**Verify** — Synthetic producer and consumer are connected by the expected parent or link relationship and business processing remains correct.

**Prevent** — Message propagation contract tests across producer/consumer boundaries.

[context propagation](https://opentelemetry.io/docs/concepts/context-propagation/) · [messaging spans](https://opentelemetry.io/docs/specs/semconv/messaging/messaging-spans/) · [api](https://opentelemetry.io/docs/specs/otel/trace/api/)

## Case OT405

[OT405 · The Collector memory rises and queues fill. What do you check?](../interview-questions/observability-scenarios-and-tricky.md#ot405)

**Scope** — Collector memory and queue utilization spike during peak telemetry volume.

**R/P · Evidence and commands** — otelcol_exporter_queue_size; otelcol_exporter_queue_capacity; otelcol_exporter_enqueue_failed_spans; otelcol_receiver_refused_spans

**Interpret** — Inspect actual metric names and queue units; compare occupancy to rates and system memory.

**Mitigate · C** — Check received rates, memory limiter refusals, exporter queue growth, send failure and backend latency. Determine if ingestion exceeds sustainable egress, if a destination is throttling, or if new labels/sampling expand memory. Use the smallest approved mitigation such as reducing approved noncritical telemetry or improving bottleneck capacity. Avoid unbounded queues.

**Rollback** — Undo a queue or sampling tweak if memory, data loss or application latency worsens.

**Verify** — Memory remains within safe limits, queues drain, intended signals arrive and request latency is unaffected.

**Prevent** — Capacity rehearsal, bounded queues, memory limiter and alerts.

[internal telemetry](https://opentelemetry.io/docs/collector/internal-telemetry/) · [scaling](https://opentelemetry.io/docs/collector/scaling/) · [resiliency](https://opentelemetry.io/docs/collector/resiliency/) · [performance](https://opentelemetry.io/docs/collector/performance/)

## Case OT406

[OT406 · The telemetry backend is unavailable. What is your recovery plan?](../interview-questions/observability-scenarios-and-tricky.md#ot406)

**Scope** — A backend outage leaves exporters retrying and queues expanding.

**R/P · Evidence and commands** — otelcol_exporter_queue_size; otelcol_exporter_send_failed_spans; otelcol_exporter_sent_spans

**Interpret** — Use time series and exporter logs, not a single value; data may still be queued, filtered or lost.

**Mitigate · C** — Confirm destination outage via approved health and export evidence. Observe queued data, capacity, retries and application performance. Prevent telemetry pressure from affecting requests; prioritize approved critical signals and consider an already authorized destination if available. Preserve queues when possible instead of restarting blindly. Coordinate when backend can accept backlog.

**Rollback** — Return routing/limits to original validated values after recovery when safe; do not cut over to unauthorized endpoints.

**Verify** — Backlog drains within destination capacity, permanent failure counts stabilize, synthetic data arrives and services stay healthy.

**Prevent** — Retry and buffer limits, durable queues where justified, tested recovery and explicit loss policy.

[resiliency](https://opentelemetry.io/docs/collector/resiliency/) · [README.md](https://github.com/open-telemetry/opentelemetry-collector/blob/main/exporter/exporterhelper/README.md) · [internal telemetry](https://opentelemetry.io/docs/collector/internal-telemetry/)

## Case OT407

[OT407 · Tail sampling keeps incomplete traces after adding Collector replicas. What next?](../interview-questions/observability-scenarios-and-tricky.md#ot407)

**Scope** — Sampling gateway was scaled horizontally and traces are missing expected spans.

**R/P · Evidence and commands** — Compare synthetic trace IDs at agent and sampling gateway; verify per-trace routing and timing

**Interpret** — No real trace IDs or services inspected; use approved synthetic fixture.

**Mitigate · C** — Verify routing by trace ID and replica membership, then compare accepted traces, sampler decision timing, late spans, upstream sampling and memory limits. Ordinary round-robin can split a trace across instances. If supported, correct consistent trace routing in a controlled change and test with synthetic multi-service spans.

**Rollback** — Revert faulty routing or scaling change when it causes additional data loss; don't assume lost spans can be recreated.

**Verify** — Expected spans of synthetic traces arrive together at intended sampling instance, sampler metrics and drops improve.

**Prevent** — Trace-aware routing, capacity estimates, migration/drain planning and sampling tests.

[README.md](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/processor/tailsamplingprocessor/README.md) · [scaling](https://opentelemetry.io/docs/collector/scaling/) · [sampling](https://opentelemetry.io/docs/concepts/sampling/)

## Case OT408

[OT408 · Telemetry cost spikes after adding a request-ID attribute to metrics. What next?](../interview-questions/observability-scenarios-and-tricky.md#ot408)

**Scope** — Time-series count and Collector memory increase after instrumentation update.

**P · Authorized diagnostic or offline fixture**

```bash
python3 -c 'print("unique route/request pairs:",len({("/quotes", i) for i in range(1000)})); print("route only:",len({"/quotes" for i in range(1000)}))'
```

**Interpret** — Local demonstration only; real backend storage cost depends on aggregation and retention.

**Mitigate · C** — Correlate growth with deployment and distinct dimension values. Confirm whether unique IDs are on metric data points or resource attributes. Remove or restrict unnecessary dimensions using an approved instrumentation correction or supported aggregation/filtering, ensuring distinct streams do not merge incorrectly. Keep diagnostic identifiers in approved trace/log locations when necessary.

**Rollback** — Revert the dimension change if it breaks metric accuracy or critical dashboards; correct aggregation explicitly.

**Verify** — Unique series count and memory reduce while metric totals and key dashboards remain valid.

**Prevent** — Dimension budgets, schema review and synthetic high-cardinality tests.

[sdk](https://opentelemetry.io/docs/specs/otel/metrics/sdk/) · [performance](https://opentelemetry.io/docs/collector/performance/) · [semconv](https://opentelemetry.io/docs/specs/semconv/)

## Case OT409

[OT409 · Logs exist for a trace ID but the trace is missing. What next?](../interview-questions/observability-scenarios-and-tricky.md#ot409)

**Scope** — A backend log contains a trace ID but search cannot locate spans.

**R/P · Evidence and commands** — Inspect synthetic trace flags, SDK sampling, collector span acceptance, backend tenant/time filters

**Interpret** — No private record accessed; sample intent may not guarantee eventual export.

**Mitigate · C** — Confirm tenant, time range, retention and exact trace ID format. Inspect instrumentation export and SDK sampling, then Collector filtering, tail sampling and queue failures. A log can include a valid ID even when corresponding spans are intentionally not exported. Use a controlled test with known sample policy to narrow the boundary.

**Rollback** — Restore a misconfigured approved sampling or export path if evidence supports it; don't turn on unlimited sampling in production.

**Verify** — Synthetic sampled trace and correlated log are searchable as expected and documented sampling behavior holds.

**Prevent** — Correlated field tests, sample-policy visibility and backend retention review.

[logs](https://opentelemetry.io/docs/concepts/signals/logs/) · [traces](https://opentelemetry.io/docs/concepts/signals/traces/) · [sampling](https://opentelemetry.io/docs/concepts/sampling/) · [troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/)

## Case OT410

[OT410 · A Collector configuration starts failing after upgrade. What next?](../interview-questions/observability-scenarios-and-tricky.md#ot410)

**Scope** — An updated image fails validation or cannot instantiate a configured component.

**P · Authorized diagnostic or offline fixture**

```bash
${OTELCOL_BIN:?set installed collector binary} validate --config="${APPROVED_TEST_CONFIG:?set isolated approved config path}"
```

**Interpret** — Illustrative current Collector validate subcommand; check installed version and use only approved synthetic local configuration. No Collector runtime tested.

**Mitigate · C** — Compare exact image/version/distribution with the last known working build. Validate the effective approved configuration, component identifiers and supported options. Investigate version-specific renames or removed components and confirm actual pipeline activation. Test the correction on an isolated instance.

**Rollback** — Restore the known-good compatible image/config pair if the rollout cannot safely start.

**Verify** — Exact intended config validates with the matching binary; synthetic traces, metrics and logs reach their approved backends.

**Prevent** — Pinned versions, update review and configuration/integration validation.

[configuration](https://opentelemetry.io/docs/collector/configuration/) · [troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/) · [components](https://opentelemetry.io/docs/concepts/components/)

## Case OT411

[OT411 · Sensitive information appears in traces. What should you do?](../interview-questions/observability-scenarios-and-tricky.md#ot411)

**Scope** — An approved review detects a sensitive attribute being attached to telemetry.

**P · Authorized diagnostic or offline fixture**

```bash
python3 -c 'a={"route":"/quotes","fake_secret":"fixture-only"}; print({k:v for k,v in a.items() if k in {"route"}})'
```

**Interpret** — Synthetic allowlist demonstration, not a Collector processor configuration.

**Mitigate · C** — Treat the exposure according to internal security policy. Stop further collection of the field at source as soon as an approved change permits, inspect baggage and downstream copies, and coordinate with security and data owners for retained data handling. Add tested filtering or redaction as defense in depth. Do not export or print the sensitive value during diagnosis.

**Rollback** — If a redaction change breaks critical telemetry, preserve the privacy boundary and use an approved safe alternative; never restore sensitive collection merely for convenience.

**Verify** — Synthetic forbidden field is absent from all approved outputs, required safe fields remain, and affected data handling is recorded by authorized owners.

**Prevent** — Attribute allowlists, secure transport, access restrictions and regression fixtures.

[handling sensitive data](https://opentelemetry.io/docs/security/handling-sensitive-data/) · [config best practices](https://opentelemetry.io/docs/security/config-best-practices/) · [baggage](https://opentelemetry.io/docs/concepts/signals/baggage/)

## Case OT412

[OT412 · Traces arrive but metrics are absent. What next?](../interview-questions/observability-scenarios-and-tricky.md#ot412)

**Scope** — The same Collector receives traces but expected application metrics are missing.

**R/P · Evidence and commands** — otelcol_receiver_accepted_metric_points; otelcol_receiver_refused_metric_points; otelcol_exporter_sent_metric_points

**Interpret** — Use actual version-specific internal names and signal labels; accepted points alone do not establish backend queryability.

**Mitigate · C** — Check metric SDK/instrument initialization and export reader, signal-specific exporter endpoint, active metrics receiver/pipeline and processor compatibility. Inspect metric points accepted/refused and backend ingestion. Confirm expected instrument and temporality or transformation, and whether the dashboard searches the right resource attributes.

**Rollback** — Restore validated metrics pipeline configuration if a release removed or misrouted it.

**Verify** — Synthetic metric increments and appears with correct identity and intended aggregation; traces continue working.

**Prevent** — Per-signal smoke tests, schema checks and pipeline validation.

[configuration](https://opentelemetry.io/docs/collector/configuration/) · [sdk](https://opentelemetry.io/docs/specs/otel/metrics/sdk/) · [otlp exporter](https://opentelemetry.io/docs/languages/sdk-configuration/otlp-exporter/) · [troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/)
