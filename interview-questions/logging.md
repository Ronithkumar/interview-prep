# Log aggregation · 23 interview questions

<!-- expanded-subject: logging -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/logging.md) · [Scenarios and tricky](logging-scenarios-and-tricky.md)

Follow an event from application to collector, backend and query. Learn structured logs, Loki and Elastic storage distinctions, privacy, rotation and backpressure before practicing incident evidence.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](logging-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/logging.md).
- [1. Log fundamentals, collection and backend models](#topic-1) · 10 questions · [Basic](#lg101)
- [2. Parsing, label scope and secure delivery](#topic-2) · 10 questions · [Intermediate](#lg201) / [Advanced](#lg302)
- [3. Retention, cost and incident design](#topic-3) · 3 questions · [Intermediate](#lg208) / [Advanced](#lg301)

<a name="topic-1"></a>
## 1. Log fundamentals, collection and backend models

**Basic**

<a name="basic"></a>
<a name="lg101"></a>
### 1. How do you structure logs so they are useful on call?

**Interview answer**

I use consistent fields such as event timestamp, severity, service, environment, event name and a correlation identifier. For example an API error log can include a route, status and trace ID without the customer's message or token. I redact sensitive fields before shipping and choose bounded index labels. This lets an engineer find related events quickly and compare them against metrics.

**Follow-up — Should every log include the entire request body?**

No; record only necessary approved diagnostic context.

*References:* P0 · Documentation-based · [data model](https://opentelemetry.io/docs/specs/otel/logs/data-model/) · [ecs](https://www.elastic.co/docs/reference/ecs) · [Logging_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

<a name="lg102"></a>
### 2. What is centralized log aggregation?

**Interview answer**

Centralized logging collects logs from different processes, hosts or containers and forwards them to a searchable backend. A collector reads events, applies processing and sends them to storage or indexing. This avoids logging into every instance during an incident and helps retain data from terminated workloads. I monitor the pipeline itself because centralized search only helps if records reach it reliably.

**Follow-up — Does collecting all logs eliminate need for application metrics?**

No; metrics summarize trends and logs explain individual events.

*References:* P0 · Original on a reported topic · [architecture](https://grafana.com/docs/loki/latest/get-started/architecture/) · [logging](https://kubernetes.io/docs/concepts/cluster-administration/logging/) · [data streams](https://www.elastic.co/docs/manage-data/data-store/data-streams) · [E1](../research/INTERVIEW-EXPERIENCES.md#e1)

<a name="lg103"></a>
### 3. How do logs, metrics and traces complement each other?

**Interview answer**

A metric shows numerical behavior over time, a log records details of an event and a trace shows the path of a request through components. I start with metric symptoms, narrow the affected request or service, then inspect correlated logs and traces. For example rising API errors may require a trace to identify a slow database call and logs to explain why it failed.

**Follow-up — Can a trace ID be included in structured logs?**

Yes, where available and appropriate for privacy policy.

*References:* P0 · Documentation-based · [data model](https://opentelemetry.io/docs/specs/otel/logs/data-model/) · [troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/)

<a name="lg104"></a>
### 4. What are structured logs compared with plain-text logs?

**Interview answer**

Structured logs represent fields with consistent names and types, commonly using JSON. Plain text can be readable but may require parsing messages to extract fields. I use a stable schema so severity, service and correlation ID can be queried reliably. I also handle schema and parser errors, and avoid blindly logging arbitrary nested payloads containing credentials or personal data.

**Follow-up — Does JSON alone ensure logs are useful?**

No; fields must be meaningful, consistently typed and safe to collect.

*References:* P0 · Documentation-based · [data model](https://opentelemetry.io/docs/specs/otel/logs/data-model/) · [ecs](https://www.elastic.co/docs/reference/ecs)

<a name="lg105"></a>
### 5. What is a typical Kubernetes logging path?

**Interview answer**

Containers commonly write application output to stdout and stderr, which the node runtime records and makes available through Kubernetes logging interfaces. A node-level collector can read container log files, enrich them with metadata and send them centrally. I preserve logs independently of Pod lifetime and configure local rotation. kubectl logs is useful for immediate debugging but does not replace long-term centralized storage.

**Follow-up — What about logs from a previous container instance?**

Where available, kubectl logs --previous can show the previous terminated container's logs.

*References:* P0 · Documentation-based · [logging](https://kubernetes.io/docs/concepts/cluster-administration/logging/)

<a name="lg106"></a>
### 6. How do log collectors and backends differ?

**Interview answer**

A collector reads from sources such as files, stdout or protocols, processes events and forwards them. The backend stores and retrieves data, potentially using labels, indexes or object storage. I troubleshoot each interface separately: source, collector receiver, processing, transport, ingestion, storage and query. A healthy collector process does not prove events are successfully indexed or searchable.

**Follow-up — Can one collector send to multiple destinations?**

Often yes; verify routing, buffering and scope so protected logs reach only authorized backends.

*References:* P0 · Documentation-based · [tail](https://docs.fluentbit.io/manual/pipeline/inputs/tail) · [loki.source.file](https://grafana.com/docs/alloy/latest/reference/components/loki/loki.source.file/) · [architecture](https://grafana.com/docs/loki/latest/get-started/architecture/) · [data streams](https://www.elastic.co/docs/manage-data/data-store/data-streams)

<a name="lg107"></a>
### 7. How does Loki store and query logs at a high level?

**Interview answer**

Loki groups log entries into streams identified by index labels and stores compressed log data separately from label index information. Queries select relevant streams first and then filter or parse entries. This differs from systems that heavily index message fields. I keep labels stable and bounded so the query scans useful streams without creating huge numbers of tiny streams.

**Follow-up — Does Loki require parsing every JSON key at ingestion?**

No; fields can be parsed at query time or stored as structured metadata where supported.

*References:* P0 · Documentation-based · [labels](https://grafana.com/docs/loki/latest/get-started/labels/) · [architecture](https://grafana.com/docs/loki/latest/get-started/architecture/) · [log_queries](https://grafana.com/docs/loki/latest/query/log_queries/)

<a name="lg108"></a>
### 8. What is the Elastic Stack logging approach?

**Interview answer**

Elasticsearch stores and searches indexed documents, with structured field mappings controlling how values are indexed and queried. A logging pipeline can collect, process and forward events into time-oriented data streams, with Kibana used for exploration. I choose useful mappings and lifecycle policies rather than dynamically indexing arbitrarily growing fields. The collected schema should support operational questions without indexing sensitive fields.

**Follow-up — What does ECS mean here?**

Elastic Common Schema, not Amazon Elastic Container Service.

*References:* P0 · Documentation-based · [data streams](https://www.elastic.co/docs/manage-data/data-store/data-streams) · [mapping](https://www.elastic.co/docs/manage-data/data-store/mapping) · [ecs](https://www.elastic.co/docs/reference/ecs)

<a name="lg109"></a>
### 9. What is log rotation and why does it matter?

**Interview answer**

Rotation limits the growth of local log files by moving, truncating or replacing files according to policy. A collector must follow the appropriate file identity and read offsets so it does not miss the final lines or reread everything. I check the actual log rotation mode and collector checkpoint behavior before changing settings, especially on a busy node.

**Follow-up — Can copytruncate cause potential gaps?**

Yes; there can be races between copying and truncation; test actual collector and rotation behavior.

*References:* P0 · Documentation-based · [tail](https://docs.fluentbit.io/manual/pipeline/inputs/tail) · [logging](https://kubernetes.io/docs/concepts/cluster-administration/logging/)

<a name="lg110"></a>
### 10. What replaces Promtail for new Loki log collection setups?

**Interview answer**

Promtail historically collected and forwarded logs to Loki. Grafana's current documentation says Promtail reached end of life on March 2, 2026, and recommends migration to Grafana Alloy or another supported client. I plan a controlled migration, comparing labels, parsing and positions/offset behavior so events remain complete and duplicates are bounded. I avoid starting new unsupported agents.

**Follow-up — Does this deprecation include lambda-promtail?**

The official Promtail page explicitly excludes lambda-promtail.

*References:* P0 · Documentation-based · [promtail](https://grafana.com/docs/loki/latest/send-data/promtail/) · [loki.source.file](https://grafana.com/docs/alloy/latest/reference/components/loki/loki.source.file/) · [loki.process](https://grafana.com/docs/alloy/latest/reference/components/loki/loki.process/)

<a name="topic-2"></a>
## 2. Parsing, label scope and secure delivery

**Intermediate**

<a name="intermediate"></a>
<a name="lg201"></a>
### 11. Should a request ID be a Loki label?

**Interview answer**

Usually no. A unique request ID can create a different indexed stream for nearly every request, increasing churn, storage overhead and query inefficiency. I keep it in a parsed field or supported structured metadata and select streams using bounded labels such as service and environment. I check version and schema support before relying on structured metadata filtering.

**Follow-up — What makes structured metadata useful?**

It can retain frequently searched high-cardinality attributes without making them index labels.

*References:* P1 · Documentation-based · [labels](https://grafana.com/docs/loki/latest/get-started/labels/) · [structured metadata](https://grafana.com/docs/loki/latest/get-started/labels/structured-metadata/)

<a name="lg202"></a>
### 12. How do you query JSON logs in Loki?

**Interview answer**

I first select the correct stream with stable label matchers, then narrow the time window and filter or parse lines with LogQL stages. For example I select service=api, filter errors and use the json parser to inspect structured severity or request details. I check parser errors and exact field names rather than assuming all lines share the schema.

**Follow-up — Why select streams before parsing?**

It limits the amount of log data that must be scanned.

*References:* P1 · Documentation-based · [log_queries](https://grafana.com/docs/loki/latest/query/log_queries/) · [labels](https://grafana.com/docs/loki/latest/get-started/labels/)

<a name="lg203"></a>
### 13. What is multiline parsing for stack traces?

**Interview answer**

Many stack traces span several physical lines but represent one application event. A multiline parser combines related lines using format-specific start and continuation rules. I keep reliable timestamps and event boundaries, test concurrent stack traces and set suitable buffering and size limits. An incorrect multiline rule can merge unrelated events or delay delivery.

**Follow-up — Is every newline a separate error event?**

Not necessarily; application format and framing determine event boundaries.

*References:* P1 · Documentation-based · [multiline parsing](https://docs.fluentbit.io/manual/administration/configuring-fluent-bit/multiline-parsing) · [tail](https://docs.fluentbit.io/manual/pipeline/inputs/tail)

<a name="lg204"></a>
### 14. How do buffering, batching and retries affect log delivery?

**Interview answer**

Collectors buffer records to smooth temporary output failure, send batches for efficiency and may retry transient errors. Queue and storage limits still apply, and retries can produce duplicates or delays. I monitor queue size, oldest data age and dropped events, then size buffers for realistic outages and fix downstream capacity. I avoid treating retries as unlimited durable storage.

**Follow-up — Does HTTP success always guarantee a record will be queryable?**

No; storage, indexing, timestamps and destination scope still matter.

*References:* P1 · Documentation-based · [buffering and storage](https://docs.fluentbit.io/manual/administration/buffering-and-storage) · [troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/)

<a name="lg205"></a>
### 15. How do you prevent secrets or private data from being logged?

**Interview answer**

I prevent unnecessary collection at the application and redact known sensitive fields before export. I enforce access controls, encryption and retention appropriate to the data, and use tests with synthetic secrets to verify filters. Masking in the query UI is insufficient if raw sensitive records reach storage. I treat exposed credentials as potential incidents requiring authorized recovery.

**Follow-up — Can regex masking catch every possible token?**

No; use structured field allowlists/redaction and validate transformations and edge cases.

*References:* P1 · Documentation-based · [Logging_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · [loki.process](https://grafana.com/docs/alloy/latest/reference/components/loki/loki.process/)

<a name="lg206"></a>
### 16. What is event time versus ingestion time?

**Interview answer**

Event time is when the source says the event occurred; ingestion or observed time is when a collector or backend processes it. Clock skew, buffering and parsing may make them differ. During an incident I query the expected event window and compare observed time and source timezone. Misparsed timestamps can send logs far outside the panel's visible period.

**Follow-up — Should all timestamps omit timezone?**

No; use unambiguous formats and verify timezone parsing.

*References:* P1 · Documentation-based · [data model](https://opentelemetry.io/docs/specs/otel/logs/data-model/) · [log_queries](https://grafana.com/docs/loki/latest/query/log_queries/)

<a name="lg207"></a>
### 17. How do Elastic mappings affect logging pipelines?

**Interview answer**

A mapping specifies how document fields are interpreted, such as dates, keywords and numeric values. Inconsistent types for the same field can reject indexing or make searches and aggregations misleading. I use stable schemas and appropriate templates, review changes in a disposable index, and correct producers rather than changing types randomly in live indexes.

**Follow-up — Can mapping of an existing field always be changed in place?**

No; some changes require a new index and controlled reindexing.

*References:* P1 · Documentation-based · [mapping](https://www.elastic.co/docs/manage-data/data-store/mapping) · [ecs](https://www.elastic.co/docs/reference/ecs)

<a name="lg209"></a>
### 18. What is tenant separation in centralized logging?

**Interview answer**

Tenancy separates logs and access for different users or environments. Loki can distinguish tenants by an appropriate tenant identifier, commonly passed through a trusted authentication layer. I ensure collectors use the intended tenant and viewers have only authorized access. A valid query against the wrong tenant may return no data or unrelated information. I validate isolation deliberately.

**Follow-up — Should clients supply any tenant ID without authentication?**

No; enforce tenant identity at trusted access boundaries.

*References:* P1 · Documentation-based · [multi tenancy](https://grafana.com/docs/loki/latest/operations/multi-tenancy/) · [Logging_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

**Advanced**

<a name="lg302"></a>
### 19. How do you prevent duplicated or lost logs after collector restart?

**Interview answer**

I inspect the collector's offset/checkpoint persistence, file rotation identity, delivery retries and backend handling. Durable buffers and checkpoints can reduce loss, but retries or ambiguous delivery acknowledgements may repeat events. I test a synthetic unique marker across a controlled restart and compare expected deliveries. I avoid clearing positions or deleting buffers before understanding whether they hold unsent data.

**Follow-up — Does at-least-once delivery mean no duplicates?**

No; repeats can occur and need appropriate processing or query handling.

*References:* P1 · Documentation-based · [tail](https://docs.fluentbit.io/manual/pipeline/inputs/tail) · [loki.source.file](https://grafana.com/docs/alloy/latest/reference/components/loki/loki.source.file/) · [buffering and storage](https://docs.fluentbit.io/manual/administration/buffering-and-storage)

<a name="lg303"></a>
### 20. How do you find where log loss occurs in a pipeline?

**Interview answer**

I choose a harmless unique test marker, record its event time and follow it stage by stage from source to receiver, parsers/filters, queue, exporter, backend acceptance and query. I inspect counters for drops, errors and retries at the first boundary where it is missing. I test a narrow fix and compare delivery delay and duplicates.

**Follow-up — Can checking the final dashboard alone establish the failing stage?**

No; it only proves the selected view cannot display the record.

*References:* P1 · Documentation-based · [troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/) · [buffering and storage](https://docs.fluentbit.io/manual/administration/buffering-and-storage) · [request validation rate limits](https://grafana.com/docs/loki/latest/operations/request-validation-rate-limits/)

<a name="topic-3"></a>
## 3. Retention, cost and incident design

**Intermediate**

<a name="lg208"></a>
### 21. How do you manage retention and storage lifecycle?

**Interview answer**

I choose retention by incident-response, security, legal and cost needs. Lifecycle rules can move older data to appropriate storage tiers or remove it after retention periods. Loki and Elasticsearch implement these mechanisms differently, so I review configuration and deletion consequences explicitly. I preserve required audit data and avoid assuming filesystem cleanup is a valid backend retention procedure.

**Follow-up — Can deleting a source file remove existing centralized logs?**

No; central retention is controlled independently.

*References:* P1 · Documentation-based · [retention](https://grafana.com/docs/loki/latest/operations/storage/retention/) · [index lifecycle management](https://www.elastic.co/docs/manage-data/lifecycle/index-lifecycle-management) · [data streams](https://www.elastic.co/docs/manage-data/data-store/data-streams)

**Advanced**

<a name="advanced"></a>
<a name="lg301"></a>
### 22. How do you control logging cost without losing evidence?

**Interview answer**

I measure the largest log-producing sources and why they are expensive, including duplicate shipping, overly verbose debug output and excessive indexed labels. I tune scope and retention gradually while protecting security, failure and audit requirements. For instance I can reduce repetitive success debug messages but retain error details and correlation IDs. I compare ingestion volume and verify important incident queries still work.

**Follow-up — Should you sample security audit events arbitrarily?**

No; follow approved audit and retention rules.

*References:* P1 · Documentation-based · [retention](https://grafana.com/docs/loki/latest/operations/storage/retention/) · [Logging_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · [labels](https://grafana.com/docs/loki/latest/get-started/labels/)

<a name="lg304"></a>
### 23. How do you design logs for incident investigation across microservices?

**Interview answer**

I standardize event fields and propagate suitable trace or correlation context through service boundaries. I record operation name, outcome, duration and relevant service identity, while avoiding unnecessary customer payloads. Logs, metrics and traces use compatible identifiers and timestamps, so I can start from a failing request and follow related events. I monitor collection health and keep consistent retention.

**Follow-up — Is one correlation ID enough to establish causality?**

No; inspect events, timestamps, trace relationships and actual failure evidence.

*References:* P1 · Documentation-based · [data model](https://opentelemetry.io/docs/specs/otel/logs/data-model/) · [ecs](https://www.elastic.co/docs/reference/ecs) · [Logging_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

## Quick revision

- [How do you structure logs so they are useful on call?](#lg101)
- [Should a request ID be a Loki label?](#lg201) · [How do you prevent duplicated or lost logs after collector restart?](#lg302)
- [How do you manage retention and storage lifecycle?](#lg208) · [How do you control logging cost without losing evidence?](#lg301)

## References

Official technical references reviewed in this chapter.

- [labels](https://grafana.com/docs/loki/latest/get-started/labels/)
- [architecture](https://grafana.com/docs/loki/latest/get-started/architecture/)
- [structured metadata](https://grafana.com/docs/loki/latest/get-started/labels/structured-metadata/)
- [log_queries](https://grafana.com/docs/loki/latest/query/log_queries/)
- [request validation rate limits](https://grafana.com/docs/loki/latest/operations/request-validation-rate-limits/)
- [retention](https://grafana.com/docs/loki/latest/operations/storage/retention/)
- [multi tenancy](https://grafana.com/docs/loki/latest/operations/multi-tenancy/)
- [loki.source.file](https://grafana.com/docs/alloy/latest/reference/components/loki/loki.source.file/)
- [loki.process](https://grafana.com/docs/alloy/latest/reference/components/loki/loki.process/)
- [buffering and storage](https://docs.fluentbit.io/manual/administration/buffering-and-storage)
- [tail](https://docs.fluentbit.io/manual/pipeline/inputs/tail)
- [multiline parsing](https://docs.fluentbit.io/manual/administration/configuring-fluent-bit/multiline-parsing)
- [troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/)
- [data model](https://opentelemetry.io/docs/specs/otel/logs/data-model/)
- [data streams](https://www.elastic.co/docs/manage-data/data-store/data-streams)
- [ecs](https://www.elastic.co/docs/reference/ecs)
- [mapping](https://www.elastic.co/docs/manage-data/data-store/mapping)
- [index lifecycle management](https://www.elastic.co/docs/manage-data/lifecycle/index-lifecycle-management)
- [logging](https://kubernetes.io/docs/concepts/cluster-administration/logging/)
- [Logging_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
- [promtail](https://grafana.com/docs/loki/latest/send-data/promtail/)

[Home](../README.md) · [Concepts](logging.md) · [Scenarios and tricky](logging-scenarios-and-tricky.md) · [Debug](../cheatsheets/logging.md)
