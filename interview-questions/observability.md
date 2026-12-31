# OpenTelemetry · 33 interview questions

<!-- expanded-subject: observability -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/observability.md) · [Scenarios and tricky](observability-scenarios-and-tricky.md)

Learn the signals, instrument and connect a request, then work through Collector pipelines, sampling, resilience and privacy. Examples use fictional data and do not claim production OTel ownership. Generic log aggregation and Prometheus operations are covered in separate subjects.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](observability-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/observability.md).
- [1. OpenTelemetry signals and instrumentation](#topic-1) · 13 questions · [Basic](#ot101) / [Intermediate](#ot202) / [Advanced](#ot306)
- [2. Context propagation and sampling](#topic-2) · 5 questions · [Basic](#ot108) / [Intermediate](#ot201) / [Advanced](#ot302)
- [3. Collector pipelines and transport](#topic-3) · 10 questions · [Basic](#ot105) / [Intermediate](#ot207) / [Advanced](#ot304)
- [4. Collector capacity, delivery and privacy](#topic-4) · 5 questions · [Intermediate](#ot214) / [Advanced](#ot301)

<a name="topic-1"></a>
## 1. OpenTelemetry signals and instrumentation

**Basic**

<a name="basic"></a>
<a name="ot101"></a>
### 1. How does OpenTelemetry help diagnose a slow request?

**Interview answer**

OpenTelemetry provides a common way to instrument an application and export telemetry. For a slow quote API, I would trace the request from the frontend to the backend and database, using spans for each meaningful operation. Metrics tell me how widespread the latency is, and correlated logs can explain what happened in the slow span. The Collector can process and forward this data to the selected backend.

**Follow-up — Does OpenTelemetry itself store and visualize telemetry?**

No. A compatible backend provides storage, queries and dashboards.

*References:* P0 · Original on a reported topic · [what is opentelemetry](https://opentelemetry.io/docs/what-is-opentelemetry/) · [traces](https://opentelemetry.io/docs/concepts/signals/traces/) · [context propagation](https://opentelemetry.io/docs/concepts/context-propagation/) · [collector](https://opentelemetry.io/docs/collector/) · [E93](../research/INTERVIEW-EXPERIENCES.md#e93)

<a name="ot102"></a>
### 2. What is the difference between metrics, logs and traces?

**Interview answer**

Metrics show measured behavior over time, such as request count or latency distribution. Logs describe individual events and their context. Traces show the path of a specific operation across services. If an API slows down, I use metrics to assess impact, traces to identify slow boundaries, and logs to examine relevant details. Each signal is useful but incomplete by itself.

**Follow-up — Can tracing replace all application logs?**

No; not every event belongs to a trace and sampling can omit traces.

*References:* P0 · Original on a reported topic · [what is opentelemetry](https://opentelemetry.io/docs/what-is-opentelemetry/) · [metrics](https://opentelemetry.io/docs/concepts/signals/metrics/) · [logs](https://opentelemetry.io/docs/concepts/signals/logs/) · [traces](https://opentelemetry.io/docs/concepts/signals/traces/) · [E94](../research/INTERVIEW-EXPERIENCES.md#e94)

<a name="ot103"></a>
### 3. What is a trace and what is a span?

**Interview answer**

A trace represents a request or operation that can cross multiple services. A span records one unit of work with start and end times, attributes and optional events. Spans share a trace ID but have separate span IDs. A parent-child relationship helps show how operations relate. For example, a quote request might have a server span and separate validation, API client and database spans.

**Follow-up — Do all spans need one parent?**

A root span has no parent; links can represent other related operations.

*References:* P0 · Documentation-based · [traces](https://opentelemetry.io/docs/concepts/signals/traces/) · [api](https://opentelemetry.io/docs/specs/otel/trace/api/)

<a name="ot104"></a>
### 4. What are OpenTelemetry API, SDK and instrumentation libraries?

**Interview answer**

The API is the interface the application or instrumentation uses to create telemetry. The SDK implements the collection, sampling, processing and export behavior. Instrumentation libraries hook supported frameworks and libraries to produce useful spans and metrics. In Node.js I could initialize the SDK before loading Express and supplement automatic spans with custom business operations.

**Follow-up — Does the API by itself always export data?**

No; it needs configured implementations, commonly SDKs, plus the appropriate export path.

*References:* P0 · Original on a reported topic · [overview](https://opentelemetry.io/docs/specs/otel/overview/) · [components](https://opentelemetry.io/docs/concepts/components/) · [nodejs](https://opentelemetry.io/docs/languages/js/getting-started/nodejs/) · [E93](../research/INTERVIEW-EXPERIENCES.md#e93)

<a name="ot106"></a>
### 5. What is resource metadata in OpenTelemetry?

**Interview answer**

Resource attributes describe the entity that produced telemetry, such as the service name, service instance, deployment environment or Kubernetes pod. They help distinguish identical metric names or spans from different services and environments. I set a stable service name and use permitted resource detection for infrastructure identity. I avoid putting request-specific values in shared resource metadata.

**Follow-up — Is a user ID a suitable service resource attribute?**

No; it describes a request or user, not the telemetry-producing service.

*References:* P0 · Documentation-based · [resources](https://opentelemetry.io/docs/concepts/resources/) · [semconv](https://opentelemetry.io/docs/specs/semconv/)

**Intermediate**

<a name="ot202"></a>
### 6. How do you read a distributed trace without blaming the wrong service?

**Interview answer**

I start with the overall duration, errors and span timeline. Then I look for the slow critical path, such as a database operation or waiting for an upstream API. I don't sum overlapping child spans as if they were serial. I compare several traces and confirm with service metrics and logs before concluding that a particular component caused the delay.

**Follow-up — Does the longest span always identify the root cause?**

No; it may contain nested work or waiting on another component.

*References:* P1 · Documentation-based · [traces](https://opentelemetry.io/docs/concepts/signals/traces/) · [api](https://opentelemetry.io/docs/specs/otel/trace/api/) · [context propagation](https://opentelemetry.io/docs/concepts/context-propagation/)

<a name="ot203"></a>
### 7. What are span kinds, attributes, events and status?

**Interview answer**

Span kind describes the operation role, like server, client, producer, consumer or internal work. Attributes attach searchable metadata, events record noteworthy points in time, and status expresses the operation outcome when set. I use semantic conventions for predictable fields and only necessary metadata. An exception can be recorded as an event; the operation outcome still needs appropriate status handling.

**Follow-up — Is an unset span status always an error?**

No. Unset is the default; use the applicable conventions for success and error.

*References:* P1 · Documentation-based · [traces](https://opentelemetry.io/docs/concepts/signals/traces/) · [api](https://opentelemetry.io/docs/specs/otel/trace/api/) · [semconv](https://opentelemetry.io/docs/specs/semconv/)

<a name="ot205"></a>
### 8. How do trace IDs help correlate logs?

**Interview answer**

When logging within an active span, instrumentation or explicit logging integration can add the trace ID and span ID to structured records. Then I can jump from a slow trace to its logs, or locate a related trace from a log. I make sure the backend retains compatible field mappings and check whether a sampled-out trace may not exist.

**Follow-up — Does a log with trace ID prove its span was exported?**

No; sampling, collection errors or retention can omit the trace.

*References:* P1 · Documentation-based · [logs](https://opentelemetry.io/docs/concepts/signals/logs/) · [context propagation](https://opentelemetry.io/docs/concepts/context-propagation/) · [traces](https://opentelemetry.io/docs/concepts/signals/traces/)

<a name="ot206"></a>
### 9. How do automatic and manual instrumentation complement each other?

**Interview answer**

Automatic instrumentation covers supported HTTP clients, frameworks and libraries with minimal code changes. Manual instrumentation adds business-specific work not understood by generic libraries, such as quote calculation or validation. I start with automatic coverage, confirm initialization order and compatibility, and add a few meaningful custom spans or metrics. Too many custom spans can increase overhead and noise.

**Follow-up — Do I need to instrument every function?**

No. Measure meaningful boundaries and business outcomes.

*References:* P1 · Documentation-based · [components](https://opentelemetry.io/docs/concepts/components/) · [nodejs](https://opentelemetry.io/docs/languages/js/getting-started/nodejs/) · [traces](https://opentelemetry.io/docs/concepts/signals/traces/)

<a name="ot211"></a>
### 10. Why is high-cardinality telemetry expensive?

**Interview answer**

High cardinality means many unique attribute combinations, which increases metric aggregation state, time series and backend cost. For example, using a unique request ID as a metric label can produce a separate series for each request. I use stable route templates and limited outcome dimensions for metrics, and keep approved individual identifiers in traces or logs when necessary.

**Follow-up — Does removing a label always preserve metric meaning?**

No; aggregation must be compatible and distinct event streams may merge.

*References:* P1 · Documentation-based · [sdk](https://opentelemetry.io/docs/specs/otel/metrics/sdk/) · [semconv](https://opentelemetry.io/docs/specs/semconv/) · [performance](https://opentelemetry.io/docs/collector/performance/)

<a name="ot212"></a>
### 11. What is the difference between counters, up-down counters and histograms?

**Interview answer**

A counter records nonnegative increments, such as total quote requests. An up-down counter tracks values that can increase or decrease, such as active work. A histogram records a distribution of measurements, such as request duration. I choose an instrument that reflects the meaning and expected aggregation rather than sending every value as a gauge.

**Follow-up — What is a gauge for?**

A current measurement, for example observed memory or another instantaneous level, as supported by the SDK.

*References:* P1 · Documentation-based · [metrics](https://opentelemetry.io/docs/concepts/signals/metrics/) · [sdk](https://opentelemetry.io/docs/specs/otel/metrics/sdk/)

<a name="ot213"></a>
### 12. What is metric temporality and why does it matter?

**Interview answer**

Temporality indicates whether aggregated metric points represent changes within each interval or totals accumulated from a start time. A delta reports the interval's contribution, while cumulative data includes values since a start point. Switching or converting requires understanding resets, stream identity and backend compatibility. I would avoid treating both formats as interchangeable rates.

**Follow-up — Does a process restart always mean a service had zero activity?**

No. A cumulative series may reset; inspect start timestamps, instance labels and backend handling.

*References:* P1 · Documentation-based · [sdk](https://opentelemetry.io/docs/specs/otel/metrics/sdk/) · [otlp](https://opentelemetry.io/docs/specs/otlp/)

**Advanced**

<a name="ot306"></a>
### 13. How do you decide a sampling policy that retains important traces?

**Interview answer**

I start with questions the traces need to answer and a volume budget. I might keep a representative baseline sample and use tail rules for observed errors or slow traces, provided enough upstream spans are collected. I assess how the policy biases diagnostic analysis and avoid treating sampled trace counts as request totals. I validate against independent request metrics.

**Follow-up — Can I calculate an exact request error rate from sampled traces alone?**

Not in general, especially with outcome-biased sampling.

*References:* P1 · Documentation-based · [sampling](https://opentelemetry.io/docs/concepts/sampling/) · [README.md](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/processor/tailsamplingprocessor/README.md) · [handling sensitive data](https://opentelemetry.io/docs/security/handling-sensitive-data/) · [performance](https://opentelemetry.io/docs/collector/performance/)

<a name="topic-2"></a>
## 2. Context propagation and sampling

**Basic**

<a name="ot108"></a>
### 14. What is context propagation?

**Interview answer**

Context propagation carries tracing identifiers and associated context across process and service boundaries. For HTTP, instrumentation typically injects a W3C traceparent header on the caller and extracts it at the receiver. The downstream service then creates its span with the same trace ID and its own span ID. This connects otherwise separate operations into a trace.

**Follow-up — Do trace IDs authenticate a caller?**

No. Treat incoming context as untrusted across security boundaries.

*References:* P0 · Original on a reported topic · [context propagation](https://opentelemetry.io/docs/concepts/context-propagation/) · [trace context](https://www.w3.org/TR/trace-context/) · [api](https://opentelemetry.io/docs/specs/otel/trace/api/) · [E95](../research/INTERVIEW-EXPERIENCES.md#e95)

**Intermediate**

<a name="intermediate"></a>
<a name="ot201"></a>
### 15. Why can a trace stop at a queue?

**Interview answer**

Message producers and consumers run separately, so HTTP-style context is not automatically available unless the producer injects it into supported message metadata and the consumer extracts it. A broken asynchronous scope, unsupported instrumentation or sampling decision can also lead to missing spans. I would follow an approved synthetic message and inspect both ends, including parent or span-link information appropriate to the messaging model.

**Follow-up — Must each consumer span use the producer as its parent?**

Not always. Batch consumption, multiple producers and asynchronous relationships may use links according to the instrumentation model.

*References:* P1 · Documentation-based · [context propagation](https://opentelemetry.io/docs/concepts/context-propagation/) · [messaging spans](https://opentelemetry.io/docs/specs/semconv/messaging/messaging-spans/) · [api](https://opentelemetry.io/docs/specs/otel/trace/api/) · [sampling](https://opentelemetry.io/docs/concepts/sampling/)

<a name="ot204"></a>
### 16. What is baggage and why must you be careful with it?

**Interview answer**

Baggage carries key-value information across service boundaries alongside tracing context, so downstream code can choose to use it. It is not automatically attached to spans or metrics. I only propagate approved low-risk metadata, avoid tokens and personal data, and remove it at untrusted boundaries. It is visible in transport and potentially in telemetry if explicitly copied.

**Follow-up — Can baggage be used for authentication or authorization?**

No; it is not a trustworthy security identity.

*References:* P1 · Documentation-based · [baggage](https://opentelemetry.io/docs/concepts/signals/baggage/) · [context propagation](https://opentelemetry.io/docs/concepts/context-propagation/) · [handling sensitive data](https://opentelemetry.io/docs/security/handling-sensitive-data/)

<a name="ot210"></a>
### 17. What is the difference between head and tail sampling?

**Interview answer**

Head sampling decides early, often before the operation finishes, based on available context and a probability or parent decision. Tail sampling delays the decision to examine more of the trace, allowing retention based on errors or latency. Tail sampling costs memory and needs related spans together. I pick the approach based on required coverage, traffic and infrastructure budget.

**Follow-up — Can tail sampling recover spans dropped by head sampling?**

No; only received spans are available for the decision.

*References:* P1 · Documentation-based · [sampling](https://opentelemetry.io/docs/concepts/sampling/) · [README.md](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/processor/tailsamplingprocessor/README.md) · [traces](https://opentelemetry.io/docs/concepts/signals/traces/)

**Advanced**

<a name="ot302"></a>
### 18. How do you scale a Collector that performs tail sampling?

**Interview answer**

Tail sampling needs related spans together in the same sampling instance. If I add replicas behind ordinary random load balancing, a trace can split across them and decisions may be incomplete. I would route by trace ID to the sampling tier, size memory and wait windows for expected concurrent traces, and monitor late spans and drops during membership changes.

**Follow-up — Does enabling consistent trace routing guarantee complete traces?**

No. Upstream sampling, delays, missing spans and topology changes still matter.

*References:* P1 · Documentation-based · [README.md](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/processor/tailsamplingprocessor/README.md) · [scaling](https://opentelemetry.io/docs/collector/scaling/) · [sampling](https://opentelemetry.io/docs/concepts/sampling/)

<a name="topic-3"></a>
## 3. Collector pipelines and transport

**Basic**

<a name="ot105"></a>
### 19. What is the OpenTelemetry Collector?

**Interview answer**

The Collector is a vendor-neutral component that receives, processes and exports telemetry. It can receive OTLP from applications, filter or enrich approved attributes, buffer and send the data to compatible backends. I use it to centralize delivery concerns and keep applications less tied to a specific vendor. It is not mandatory for every deployment, but useful for production pipelines.

**Follow-up — Does the Collector automatically instrument application code?**

No. Application instrumentation or a suitable external receiver is needed to generate the desired telemetry.

*References:* P0 · Original on a reported topic · [collector](https://opentelemetry.io/docs/collector/) · [configuration](https://opentelemetry.io/docs/collector/configuration/) · [components](https://opentelemetry.io/docs/concepts/components/) · [E93](../research/INTERVIEW-EXPERIENCES.md#e93)

<a name="ot107"></a>
### 20. What is OTLP?

**Interview answer**

OTLP is the OpenTelemetry protocol for exchanging telemetry between compatible producers, Collectors and backends. It defines gRPC and HTTP transports using specified request formats. The common default ports are 4317 for gRPC and 4318 for HTTP, but configuration can change them. I match the exporter protocol, endpoint, security and signal path to the receiver.

**Follow-up — Are ports 4317 and 4318 interchangeable?**

Not by default. The protocol and receiver must match.

*References:* P0 · Original on a reported topic · [otlp](https://opentelemetry.io/docs/specs/otlp/) · [otlp exporter](https://opentelemetry.io/docs/languages/sdk-configuration/otlp-exporter/) · [E93](../research/INTERVIEW-EXPERIENCES.md#e93)

**Intermediate**

<a name="ot207"></a>
### 21. What do receivers, processors and exporters do?

**Interview answer**

A receiver accepts data in a supported protocol or reads it from a source. Processors transform, filter or batch data according to their configuration. Exporters deliver it to a destination. A service pipeline connects components for a specific signal. For example, an OTLP receiver feeds trace processing and an OTLP exporter sends traces to a compatible backend.

**Follow-up — Can one receiver serve multiple pipelines?**

Yes, where supported; configured signal and pipeline membership determine behavior.

*References:* P1 · Original on a reported topic · [configuration](https://opentelemetry.io/docs/collector/configuration/) · [collector](https://opentelemetry.io/docs/collector/) · [E93](../research/INTERVIEW-EXPERIENCES.md#e93)

<a name="ot208"></a>
### 22. How do you activate a Collector component?

**Interview answer**

Defining a receiver, exporter or processor gives it configuration, but it must also be referenced by a corresponding service pipeline for the intended signal. Extensions have their own service extension activation. I check the effective configuration, component availability in the selected distribution and trace, metric or log pipeline membership. This catches cases where a YAML definition exists but nothing uses it.

**Follow-up — Will all Collector builds contain every component?**

No; distributions package different components and feature versions.

*References:* P1 · Documentation-based · [configuration](https://opentelemetry.io/docs/collector/configuration/) · [troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/)

<a name="ot209"></a>
### 23. How do you choose between OTLP gRPC and HTTP?

**Interview answer**

I choose a transport the entire delivery path supports, including clients, proxies, load balancers and receivers. With HTTP exporters I verify the base URL versus a signal-specific endpoint such as /v1/traces. With gRPC I verify the host, port, HTTP/2 support and TLS settings. I avoid treating a reachable TCP port as proof the protocol works.

**Follow-up — Does an HTTP GET prove an OTLP ingest endpoint accepts telemetry?**

No. OTLP uses its specified export requests; a generic health check isn't sufficient.

*References:* P1 · Documentation-based · [otlp](https://opentelemetry.io/docs/specs/otlp/) · [otlp exporter](https://opentelemetry.io/docs/languages/sdk-configuration/otlp-exporter/)

<a name="ot215"></a>
### 24. How do agent and gateway Collector patterns differ?

**Interview answer**

An agent runs close to workloads, for example a DaemonSet for local host or container signals. A gateway receives data from applications or agents and centralizes processing and export. They can be combined, choosing what happens locally versus centrally. I account for permissions, network boundaries, buffering and scaling, and avoid gathering the same node data twice.

**Follow-up — Does every application need its own sidecar?**

No. Choose sidecar, node agent, direct export or gateway according to requirements.

*References:* P1 · Original on a reported topic · [deploy](https://opentelemetry.io/docs/collector/deploy/) · [collector](https://opentelemetry.io/docs/platforms/kubernetes/collector/) · [collector](https://opentelemetry.io/docs/collector/) · [E95](../research/INTERVIEW-EXPERIENCES.md#e95)

<a name="ot218"></a>
### 25. How do you export to multiple observability backends?

**Interview answer**

A Collector pipeline can send the same approved signal to several configured compatible exporters if the distribution supports them. I keep credentials and tenant routing separate, check backend-specific mappings and quantify cost, latency and failure behavior. For migrations I can compare synthetic delivery to both destinations before switching consumers.

**Follow-up — Can one failing exporter affect other pipelines?**

It can create shared resource pressure or fan-out failure behavior depending on components; test isolation.

*References:* P1 · Documentation-based · [configuration](https://opentelemetry.io/docs/collector/configuration/) · [collector](https://opentelemetry.io/docs/collector/) · [otlp](https://opentelemetry.io/docs/specs/otlp/)

**Advanced**

<a name="ot304"></a>
### 26. How would you design OpenTelemetry for many microservices?

**Interview answer**

I define shared service naming, semantic conventions and permitted data first, then use language-specific instrumentation and standardized OTLP endpoints. I choose local agents or gateway Collectors based on the signal and deployment model, isolate workloads as needed, manage queue and sampling limits, and measure end-to-end coverage. I introduce it gradually using synthetic traces and compare service latency and telemetry cost.

**Follow-up — What would you standardize before onboarding services?**

Identity, signal schemas, privacy rules, protocols, authentication, ownership and failure expectations.

*References:* P1 · Original on a reported topic · [components](https://opentelemetry.io/docs/concepts/components/) · [deploy](https://opentelemetry.io/docs/collector/deploy/) · [collector](https://opentelemetry.io/docs/platforms/kubernetes/collector/) · [config best practices](https://opentelemetry.io/docs/security/config-best-practices/) · [scaling](https://opentelemetry.io/docs/collector/scaling/) · [E93](../research/INTERVIEW-EXPERIENCES.md#e93)

<a name="ot305"></a>
### 27. How do you migrate an observability backend without rewriting the application?

**Interview answer**

I use standard instrumentation and OTLP where compatible, and manage backend-specific routing in the Collector. I test mappings, resource names, sampling decisions and feature compatibility with synthetic records; if approved, dual export a limited subset and compare data before switching dashboards and alerts. Vendor neutrality reduces application coupling but does not remove all migration effort.

**Follow-up — Will every backend render every OTLP field identically?**

No; storage models, aggregation, conventions and limits differ.

*References:* P1 · Documentation-based · [collector](https://opentelemetry.io/docs/collector/) · [configuration](https://opentelemetry.io/docs/collector/configuration/) · [otlp](https://opentelemetry.io/docs/specs/otlp/) · [semconv](https://opentelemetry.io/docs/specs/semconv/)

<a name="ot307"></a>
### 28. How do you validate changes to a Collector configuration safely?

**Interview answer**

I use the exact Collector image and distribution that will run the config, validate the configuration using its supported command, then test a small synthetic signal pipeline in isolation. I compare accepted and exported telemetry, processor effects, queue behavior, resource use and privacy. I roll out gradually with an approved rollback plan.

**Follow-up — Does successful config validation prove credentials or export connectivity?**

No; it checks config structure and component settings, not all runtime dependencies.

*References:* P1 · Documentation-based · [configuration](https://opentelemetry.io/docs/collector/configuration/) · [troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/) · [performance](https://opentelemetry.io/docs/collector/performance/) · [config best practices](https://opentelemetry.io/docs/security/config-best-practices/)

<a name="topic-4"></a>
## 4. Collector capacity, delivery and privacy

**Intermediate**

<a name="ot214"></a>
### 29. How does the Collector protect itself from excessive memory use?

**Interview answer**

I use a supported memory limiter early in the pipeline where appropriate and configure resource limits, bounded queues and batching settings. The limiter can refuse data when memory is too high; upstream may retry if supported. I watch memory, refused spans and exporter queue occupancy together. Higher memory limits alone can hide a throughput mismatch.

**Follow-up — Does the memory limiter guarantee no OOM?**

No; sudden spikes, settings and other allocations can still exhaust memory.

*References:* P1 · Documentation-based · [configuration](https://opentelemetry.io/docs/collector/configuration/) · [scaling](https://opentelemetry.io/docs/collector/scaling/) · [config best practices](https://opentelemetry.io/docs/security/config-best-practices/) · [internal telemetry](https://opentelemetry.io/docs/collector/internal-telemetry/)

<a name="ot216"></a>
### 30. How do you monitor the Collector itself?

**Interview answer**

I inspect internal telemetry: accepted and refused items at the receiver, queue size and capacity, enqueue and send failures, CPU and memory. I also check readiness and actual end-to-end synthetic delivery. A running process may not be delivering any data, so I prefer a monitoring path that can still report when the monitored telemetry pipeline fails.

**Follow-up — Does one successful export prove all signals are healthy?**

No. Check each relevant signal, pipeline and destination.

*References:* P1 · Original on a reported topic · [internal telemetry](https://opentelemetry.io/docs/collector/internal-telemetry/) · [scaling](https://opentelemetry.io/docs/collector/scaling/) · [troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/) · [E93](../research/INTERVIEW-EXPERIENCES.md#e93)

<a name="ot217"></a>
### 31. How do you protect sensitive telemetry?

**Interview answer**

I start by collecting only permitted attributes and never logging credentials, raw authorization headers or sensitive payloads. I secure transport, authenticate destinations and restrict access, then use tested filtering or redaction where supported as defense in depth. I review baggage and cross-boundary context as well, because sensitive values can propagate even if the final trace is sanitized.

**Follow-up — Does hashing all user identifiers make them anonymous?**

Not automatically; hashes can remain linkable or reversible with guesses.

*References:* P1 · Documentation-based · [config best practices](https://opentelemetry.io/docs/security/config-best-practices/) · [handling sensitive data](https://opentelemetry.io/docs/security/handling-sensitive-data/) · [baggage](https://opentelemetry.io/docs/concepts/signals/baggage/)

**Advanced**

<a name="advanced"></a>
<a name="ot301"></a>
### 32. How do you protect production when telemetry export fails?

**Interview answer**

I configure bounded queues, retries with time limits and appropriate batch sizes; watch queue occupancy, refusals and send failures; and make sure telemetry does not block business requests indefinitely. If the destination is down, I investigate whether to route to an approved alternative or use a durable queue for critical data. I prioritize restoring user service over exporting every diagnostic record.

**Follow-up — Does more buffering solve an indefinitely unavailable backend?**

No. It delays exhaustion and costs memory or disk; backlog must remain bounded.

*References:* P1 · Original on a reported topic · [resiliency](https://opentelemetry.io/docs/collector/resiliency/) · [README.md](https://github.com/open-telemetry/opentelemetry-collector/blob/main/exporter/exporterhelper/README.md) · [config best practices](https://opentelemetry.io/docs/security/config-best-practices/) · [performance](https://opentelemetry.io/docs/collector/performance/) · [E93](../research/INTERVIEW-EXPERIENCES.md#e93)

<a name="ot303"></a>
### 33. When would you use a persistent exporter queue?

**Interview answer**

An in-memory queue can be lost when a Collector crashes. A persistent queue can store queued items on disk and replay after restart, if the exporter and storage configuration support it. I would choose it when delivery importance justifies disk capacity, restricted permissions and operational overhead. It is still subject to full disks, retry limits and destination behavior.

**Follow-up — Does a persistent queue guarantee exactly-once delivery?**

No; retries and interrupted acknowledgements can create duplicates or losses.

*References:* P1 · Documentation-based · [resiliency](https://opentelemetry.io/docs/collector/resiliency/) · [README.md](https://github.com/open-telemetry/opentelemetry-collector/blob/main/exporter/exporterhelper/README.md)

## Quick revision

- [How does OpenTelemetry help diagnose a slow request?](#ot101) · [How do you read a distributed trace without blaming the wrong service?](#ot202) · [How do you decide a sampling policy that retains important traces?](#ot306)
- [What is context propagation?](#ot108) · [Why can a trace stop at a queue?](#ot201) · [How do you scale a Collector that performs tail sampling?](#ot302)
- [What is the OpenTelemetry Collector?](#ot105) · [What do receivers, processors and exporters do?](#ot207) · [How would you design OpenTelemetry for many microservices?](#ot304)
- [How does the Collector protect itself from excessive memory use?](#ot214) · [How do you protect production when telemetry export fails?](#ot301)

## References

Official technical references reviewed in this chapter.

- [what is opentelemetry](https://opentelemetry.io/docs/what-is-opentelemetry/)
- [components](https://opentelemetry.io/docs/concepts/components/)
- [traces](https://opentelemetry.io/docs/concepts/signals/traces/)
- [metrics](https://opentelemetry.io/docs/concepts/signals/metrics/)
- [logs](https://opentelemetry.io/docs/concepts/signals/logs/)
- [context propagation](https://opentelemetry.io/docs/concepts/context-propagation/)
- [baggage](https://opentelemetry.io/docs/concepts/signals/baggage/)
- [resources](https://opentelemetry.io/docs/concepts/resources/)
- [sampling](https://opentelemetry.io/docs/concepts/sampling/)
- [collector](https://opentelemetry.io/docs/collector/)
- [configuration](https://opentelemetry.io/docs/collector/configuration/)
- [troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/)
- [internal telemetry](https://opentelemetry.io/docs/collector/internal-telemetry/)
- [resiliency](https://opentelemetry.io/docs/collector/resiliency/)
- [scaling](https://opentelemetry.io/docs/collector/scaling/)
- [config best practices](https://opentelemetry.io/docs/security/config-best-practices/)
- [handling sensitive data](https://opentelemetry.io/docs/security/handling-sensitive-data/)
- [otlp](https://opentelemetry.io/docs/specs/otlp/)
- [otlp exporter](https://opentelemetry.io/docs/languages/sdk-configuration/otlp-exporter/)
- [overview](https://opentelemetry.io/docs/specs/otel/overview/)
- [api](https://opentelemetry.io/docs/specs/otel/trace/api/)
- [sdk](https://opentelemetry.io/docs/specs/otel/metrics/sdk/)
- [trace context](https://www.w3.org/TR/trace-context/)
- [collector](https://opentelemetry.io/docs/platforms/kubernetes/collector/)
- [deploy](https://opentelemetry.io/docs/collector/deploy/)
- [nodejs](https://opentelemetry.io/docs/languages/js/getting-started/nodejs/)
- [performance](https://opentelemetry.io/docs/collector/performance/)
- [semconv](https://opentelemetry.io/docs/specs/semconv/)
- [README.md](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/processor/tailsamplingprocessor/README.md)
- [README.md](https://github.com/open-telemetry/opentelemetry-collector/blob/main/exporter/exporterhelper/README.md)
- [messaging spans](https://opentelemetry.io/docs/specs/semconv/messaging/messaging-spans/)

[Home](../README.md) · [Concepts](observability.md) · [Scenarios and tricky](observability-scenarios-and-tricky.md) · [Debug](../cheatsheets/observability.md)
