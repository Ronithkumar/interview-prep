# Log aggregation · 14 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/logging.md) · [Concepts](logging.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Pipeline delivery, search and rotation](#topic-1) · 8 questions · [Scenarios](#lg401) / [Tricky questions](#lg501)
- [2. Cardinality, sensitive data and schema](#topic-2) · 6 questions · [Scenarios](#lg403) / [Tricky questions](#lg502)

<a name="topic-1"></a>
## 1. Pipeline delivery, search and rotation

**Scenarios**

<a name="lg401"></a>
### 1. Logs vanish after a collector update. What next?

**Situation and task**

Identify affected sources and time window, and preserve the current collector config revision.

**Action**

Send or identify a synthetic marker in an approved fixture source and follow source, receiver, parser/filter, output queue, destination and query. Compare old/new configuration and internal errors. Fix the first boundary where evidence disappears.

**Result to verify**

Marker reaches the intended tenant/stream on time and duplicates are bounded; verify critical pipelines with a heartbeat.

**Rollback boundary**

Restore previous collector pipeline if marker remains missing or buffers continue growing.

**Follow-up — Should you clear collector state to restart from scratch?**

Not blindly; positions and buffers may contain unsent records.

**Prevent recurrence**

Test collector upgrades against representative fixtures and monitor drop/retry counters.

[Commands and interpretation](../cheatsheets/logging.md#case-lg401)

*References:* P0 · Original scenario · [troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/) · [buffering and storage](https://docs.fluentbit.io/manual/administration/buffering-and-storage) · [loki.process](https://grafana.com/docs/alloy/latest/reference/components/loki/loki.process/)

<a name="lg402"></a>
### 2. A log search misses an event the collector reports as accepted. What do you inspect?

**Situation and task**

Confirm exact event, event time, tenant and expected service/environment labels.

**Action**

Verify backend ingestion response or counters, then tenant, stream labels and query time boundaries. Search stable selectors over a bounded expanded window and check timestamp parsing and structured metadata. Correct the query or pipeline only after identifying mismatch.

**Result to verify**

Synthetic marker is searchable at expected time and intended tenant without cross-tenant exposure.

**Rollback boundary**

Restore prior parser or routing config if correction misclassifies other events.

**Follow-up — Does accepted ingestion prove query success?**

No; query scope and record time may differ.

**Prevent recurrence**

Validate time parsing and destination labels in CI.

[Commands and interpretation](../cheatsheets/logging.md#case-lg402)

*References:* P0 · Original scenario · [log_queries](https://grafana.com/docs/loki/latest/query/log_queries/) · [data model](https://opentelemetry.io/docs/specs/otel/logs/data-model/) · [multi tenancy](https://grafana.com/docs/loki/latest/operations/multi-tenancy/)

<a name="lg404"></a>
### 3. Logs become duplicated after rotation or collector restart. What do you check?

**Situation and task**

Identify same event IDs/timestamps, affected source files and restart/rotation timing.

**Action**

Inspect file identity, checkpoint persistence and rotation behavior, then delivery retries and duplicate collection paths. Verify that only intended agents collect a stream. Test a unique marker across a safe restart and correct the checkpoint or duplicate pipeline handling.

**Result to verify**

Marker is delivered with bounded known duplication and no missing expected entries.

**Rollback boundary**

Restore previous collector configuration if event delivery gaps appear; do not delete unread buffers.

**Follow-up — Can a retry deliver an already accepted event?**

Yes; a lost acknowledgement can result in retransmission.

**Prevent recurrence**

Test rotation/restart, ensure durable checkpoint storage and avoid overlapping collectors.

[Commands and interpretation](../cheatsheets/logging.md#case-lg404)

*References:* P0 · Original scenario · [tail](https://docs.fluentbit.io/manual/pipeline/inputs/tail) · [loki.source.file](https://grafana.com/docs/alloy/latest/reference/components/loki/loki.source.file/) · [buffering and storage](https://docs.fluentbit.io/manual/administration/buffering-and-storage)

<a name="lg405"></a>
### 4. Multiline Java stack traces are split or merged incorrectly. What next?

**Situation and task**

Capture a redacted representative stack trace and identify current parser framing.

**Action**

Inspect start/continuation expressions, timestamp format, source stream/container boundaries and flush/size limits. Reproduce on fictional logs containing two concurrent errors, fix the smallest parser rule and test for unrelated adjacent messages.

**Result to verify**

Expected traces are single events with correct timestamps and separate unrelated lines remain separate.

**Rollback boundary**

Restore prior parser if candidate drops events or merges independent requests.

**Follow-up — Can one multiline rule work for every service?**

No; log formats and event boundaries differ.

**Prevent recurrence**

Keep representative stack trace fixtures and size-bound parser tests.

[Commands and interpretation](../cheatsheets/logging.md#case-lg405)

*References:* P0 · Original scenario · [multiline parsing](https://docs.fluentbit.io/manual/administration/configuring-fluent-bit/multiline-parsing) · [tail](https://docs.fluentbit.io/manual/pipeline/inputs/tail) · [loki.process](https://grafana.com/docs/alloy/latest/reference/components/loki/loki.process/)

<a name="lg406"></a>
### 5. Log buffers grow and the backend starts returning rate-limit errors. What next?

**Situation and task**

Confirm affected destination, error code, queue size, oldest record age and data-loss risk.

**Action**

Separate transient throttling from permanent invalid records; inspect backend tenant limits and ingestion trends. Reduce unnecessary duplicate/noisy traffic under approved policy, restore capacity or adjust reviewed batch/retry settings. Preserve required audit/error data and avoid blindly clearing queues.

**Result to verify**

Backlog age and retries reduce, expected critical logs remain searchable and drops are controlled.

**Rollback boundary**

Restore previous collection rules if necessary evidence disappears; follow authorized recovery for any buffer data.

**Follow-up — Does retrying faster fix throttling?**

Usually not; respect backoff and correct capacity or input volume.

**Prevent recurrence**

Monitor queue occupancy, destination responses and traffic growth.

[Commands and interpretation](../cheatsheets/logging.md#case-lg406)

*References:* P0 · Original scenario · [buffering and storage](https://docs.fluentbit.io/manual/administration/buffering-and-storage) · [request validation rate limits](https://grafana.com/docs/loki/latest/operations/request-validation-rate-limits/) · [troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/)

**Tricky questions**

<a name="lg501"></a>
### 6. Does successful ingestion prove the query can find the event?

**Interview answer**

No. A backend may accept an event but the timestamp, tenant, stream labels or parsed fields can differ from the query's selected scope. I verify the event time and destination identity and search a narrow stable selector before deciding it was lost. If storage or indexing failed after acknowledgement, inspect backend-specific evidence. A successful collector request is one stage only.

**Follow-up — Could an event be late rather than lost?**

Yes; check buffered delivery and observed versus source time.

*References:* P1 · Documentation-based · [log_queries](https://grafana.com/docs/loki/latest/query/log_queries/) · [data model](https://opentelemetry.io/docs/specs/otel/logs/data-model/) · [multi tenancy](https://grafana.com/docs/loki/latest/operations/multi-tenancy/)

<a name="lg503"></a>
### 7. Does a collector that is running guarantee no logs were dropped?

**Interview answer**

No. Its process can be healthy while filters drop records, queues overflow or exports fail. I monitor internal telemetry, destination acceptance and an independent synthetic marker through the pipeline. I distinguish expected intentional filters from unexpected drops and verify important event classes remain available.

**Follow-up — Should every dropped event be retried?**

No; intentional filtering or permanently invalid records require a different decision.

*References:* P1 · Documentation-based · [troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/) · [buffering and storage](https://docs.fluentbit.io/manual/administration/buffering-and-storage)

<a name="lg506"></a>
### 8. Does rotating a local file delete the centralized copy?

**Interview answer**

No. Local rotation changes files on the node, while an aggregation backend retains ingested events according to its own storage lifecycle rules. Local cleanup can still affect unread logs if the collector lags. I verify offsets and delivery before changing rotation and use backend-specific approved retention controls for centralized data.

**Follow-up — Does deleting the indexed event remove any separate archive?**

Not necessarily; verify actual retention and backup boundaries.

*References:* P1 · Documentation-based · [tail](https://docs.fluentbit.io/manual/pipeline/inputs/tail) · [retention](https://grafana.com/docs/loki/latest/operations/storage/retention/)

<a name="topic-2"></a>
## 2. Cardinality, sensitive data and schema

**Scenarios**

<a name="lg403"></a>
### 9. Loki ingestion becomes expensive after adding request_id as a label. What next?

**Situation and task**

Compare stream count, ingestion limits and resource pressure against the recent labeling change.

**Action**

Identify unbounded label values, move high-cardinality fields to approved structured metadata or parsed content where supported. Keep stable service selectors and validate that incident searches still locate request IDs. Apply change gradually and inspect stream/ingestion trends.

**Result to verify**

Stream growth stabilizes and request correlation remains available without new high-cardinality labels.

**Rollback boundary**

Restore required searchable fields if investigation capability regresses; do not revert to unsafe exposure unnecessarily.

**Follow-up — Can structured metadata contain secret request payloads safely just because not indexed?**

No; stored data still needs privacy and access controls.

**Prevent recurrence**

Review proposed labels and monitor streams/series growth.

[Commands and interpretation](../cheatsheets/logging.md#case-lg403)

*References:* P0 · Original scenario · [labels](https://grafana.com/docs/loki/latest/get-started/labels/) · [structured metadata](https://grafana.com/docs/loki/latest/get-started/labels/structured-metadata/) · [request validation rate limits](https://grafana.com/docs/loki/latest/operations/request-validation-rate-limits/)

<a name="lg407"></a>
### 10. A credential appears in centralized logs. How do you respond?

**Situation and task**

Limit exposure and identify what credential was leaked and who could access the relevant records without repeating the value.

**Action**

Notify the authorized incident owner, revoke/rotate credential as appropriate and review access/audit visibility. Stop unsafe source logging, add required redaction before export and handle historical data according to approved incident/legal retention policy. Test redaction with synthetic values, not the real credential.

**Result to verify**

Old credential is invalid, new application path works and the synthetic test is not visible in stored/output data.

**Rollback boundary**

Restore only replacement credential access after safe change; do not re-expose original logs.

**Follow-up — Can deleting the log guarantee nobody saw the credential?**

No; assess access before and after deletion and rotate as required.

**Prevent recurrence**

Use allowlisted structured logging and restricted access, with secret tests at source and collector.

[Commands and interpretation](../cheatsheets/logging.md#case-lg407)

*References:* P0 · Original scenario · [Logging_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · [loki.process](https://grafana.com/docs/alloy/latest/reference/components/loki/loki.process/) · [retention](https://grafana.com/docs/loki/latest/operations/storage/retention/)

<a name="lg408"></a>
### 11. Elasticsearch rejects logs after a field's type changes. What next?

**Situation and task**

Identify affected data stream/index, field name and mapping error without exposing event payloads.

**Action**

Compare old/new event schema and mapping template. Correct producer/processor normalization or plan a reviewed new index/rollover and migration if a type change is intended. Do not alter live mappings blindly or discard failed records without reviewing durability.

**Result to verify**

Synthetic events index successfully with expected field types, search works and rejected-event count drops.

**Rollback boundary**

Restore prior compatible schema or route to approved quarantine if new format cannot be accepted safely.

**Follow-up — Can you change any field type in an existing Elasticsearch mapping directly?**

No; incompatible changes often need a new index and controlled migration.

**Prevent recurrence**

Version schemas and validate representative payloads before deployment.

[Commands and interpretation](../cheatsheets/logging.md#case-lg408)

*References:* P0 · Original scenario · [mapping](https://www.elastic.co/docs/manage-data/data-store/mapping) · [data streams](https://www.elastic.co/docs/manage-data/data-store/data-streams) · [ecs](https://www.elastic.co/docs/reference/ecs)

**Tricky questions**

<a name="lg502"></a>
### 12. Does a high-cardinality field become cheap if it is not displayed?

**Interview answer**

No. An indexed Loki label creates stream identity regardless of whether a dashboard currently displays it. Unique values can create excessive streams and resource usage. I put high-cardinality request IDs into supported structured metadata or parsed fields instead and monitor ingest and queries. Display hiding does not reduce the label's indexing impact.

**Follow-up — Can structured metadata still affect query resources?**

Yes; efficient stream selection and appropriate filtering remain necessary.

*References:* P1 · Documentation-based · [labels](https://grafana.com/docs/loki/latest/get-started/labels/) · [structured metadata](https://grafana.com/docs/loki/latest/get-started/labels/structured-metadata/)

<a name="lg504"></a>
### 13. Does log level ERROR guarantee an application failure occurred?

**Interview answer**

No. Log severity is assigned by instrumentation, and its meaning may differ between libraries or applications. An error line may be handled or retried; a critical failure could be logged incorrectly at another level. I correlate logs with service outcome, status and actual error path instead of counting lines alone as customer failures.

**Follow-up — Are duplicate error lines equal to distinct failed requests?**

No; correlate and count actual user outcomes using appropriate telemetry.

*References:* P1 · Documentation-based · [data model](https://opentelemetry.io/docs/specs/otel/logs/data-model/) · [ecs](https://www.elastic.co/docs/reference/ecs)

<a name="lg505"></a>
### 14. Can you safely drop all debug logs to reduce cost?

**Interview answer**

Not without checking their purpose. Routine repetitive debug output is often a cost target, but diagnostic evidence may be required during specific incidents, and log classifications can be inconsistent. I identify largest sources, preserve security/audit obligations, tune verbosity with approved scope and test investigative queries. Shorter retention or bounded sampling may be safer than dropping a whole class blindly.

**Follow-up — Can a temporary scoped debug level be useful?**

Yes; authorized, time-limited and protected from sensitive content.

*References:* P1 · Documentation-based · [retention](https://grafana.com/docs/loki/latest/operations/storage/retention/) · [Logging_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

## Labs

Use fictional structured entries and an offline marker chain; no collector, backend or live customer payloads.

### Lab 1. Structured fields, labels and redaction

```bash
python3 tools/check_logging_pipeline.py
```

Compare streams selected by service/environment versus unique request IDs. Confirm the simple example removes the synthetic secret field and retains required correlation values. This is not a complete redaction engine or backend indexing implementation.

### Lab 2. Marker tracing and duplicates

The same fixture determines the first stage missing a fictional marker in several pipeline chains, and verifies repeated records can exist. In an authorized disposable collector setup, independently send a harmless marker across source, parser, exporter and query and compare timestamp/duplicates. No live delivery was tested here.

[Home](../README.md) · [Concepts](logging.md) · [Scenarios and tricky](logging-scenarios-and-tricky.md) · [Debug](../cheatsheets/logging.md)
