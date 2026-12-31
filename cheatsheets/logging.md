# Log aggregation · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/logging.md) · [Scenarios](../interview-questions/logging-scenarios-and-tricky.md) · [Safety guide](README.md)

Use only authorized log sources, tenants and query scope. Never expose raw credentials, customer payloads or protected audit records in incident tickets. Collector config changes, deleting logs/checkpoints, and retention changes require approved scope and recovery.

## Example LogQL queries (fictional lab labels)

Check the selected tenant, time window and authorized data source before querying. Narrow streams with stable labels; keep request IDs as parsed fields or structured metadata, not index labels.

```logql
{service="api", environment="lab"} |= "synthetic-marker"
```

```logql
{service="api", environment="lab"} | json | level="error" | request_id="fixture-123"
```

A line parser can fail if the source is not valid JSON. Inspect raw entries and parser/error labels privately before changing collection. Queries are documented examples and were not executed against a live Loki instance.

## Find the symptom

- [Logs vanish after a collector update. What next?](#case-lg401)
- [A log search misses an event the collector reports as accepted. What do you inspect?](#case-lg402)
- [Loki ingestion becomes expensive after adding request_id as a label. What next?](#case-lg403)
- [Logs become duplicated after rotation or collector restart. What do you check?](#case-lg404)
- [Multiline Java stack traces are split or merged incorrectly. What next?](#case-lg405)
- [Log buffers grow and the backend starts returning rate-limit errors. What next?](#case-lg406)
- [A credential appears in centralized logs. How do you respond?](#case-lg407)
- [Elasticsearch rejects logs after a field's type changes. What next?](#case-lg408)

## Case LG401

[LG401 · Logs vanish after a collector update. What next?](../interview-questions/logging-scenarios-and-tricky.md#lg401)

**Scope** — Identify affected sources and time window, and preserve the current collector config revision.

**R/P · Evidence and commands** — Inspect synthetic marker at each stage, sanitized source labels, queue/drop metrics and backend errors.

**Interpret** — Locate first missing boundary; distinguish no source data, processing drop and export failure.

**Mitigate · C** — Send or identify a synthetic marker in an approved fixture source and follow source, receiver, parser/filter, output queue, destination and query. Compare old/new configuration and internal errors. Fix the first boundary where evidence disappears.

**Rollback** — Restore previous collector pipeline if marker remains missing or buffers continue growing.

**Verify** — Marker reaches the intended tenant/stream on time and duplicates are bounded; verify critical pipelines with a heartbeat.

**Prevent** — Test collector upgrades against representative fixtures and monitor drop/retry counters.

[troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/) · [buffering and storage](https://docs.fluentbit.io/manual/administration/buffering-and-storage) · [loki.process](https://grafana.com/docs/alloy/latest/reference/components/loki/loki.process/)

## Case LG402

[LG402 · A log search misses an event the collector reports as accepted. What do you inspect?](../interview-questions/logging-scenarios-and-tricky.md#lg402)

**Scope** — Confirm exact event, event time, tenant and expected service/environment labels.

**R/P · Evidence and commands** — Inspect approved event timestamp, observed time, tenant, labels and raw query results.

**Interpret** — A time or tenant mismatch differs from actual event loss.

**Mitigate · C** — Verify backend ingestion response or counters, then tenant, stream labels and query time boundaries. Search stable selectors over a bounded expanded window and check timestamp parsing and structured metadata. Correct the query or pipeline only after identifying mismatch.

**Rollback** — Restore prior parser or routing config if correction misclassifies other events.

**Verify** — Synthetic marker is searchable at expected time and intended tenant without cross-tenant exposure.

**Prevent** — Validate time parsing and destination labels in CI.

[log_queries](https://grafana.com/docs/loki/latest/query/log_queries/) · [data model](https://opentelemetry.io/docs/specs/otel/logs/data-model/) · [multi tenancy](https://grafana.com/docs/loki/latest/operations/multi-tenancy/)

## Case LG403

[LG403 · Loki ingestion becomes expensive after adding request_id as a label. What next?](../interview-questions/logging-scenarios-and-tricky.md#lg403)

**Scope** — Compare stream count, ingestion limits and resource pressure against the recent labeling change.

**R/P · Evidence and commands** — Inspect label cardinality/active streams, ingestion failures and collector labeling rules.

**Interpret** — One unique value per request produces stream churn; distinguish indexed labels from parsed metadata.

**Mitigate · C** — Identify unbounded label values, move high-cardinality fields to approved structured metadata or parsed content where supported. Keep stable service selectors and validate that incident searches still locate request IDs. Apply change gradually and inspect stream/ingestion trends.

**Rollback** — Restore required searchable fields if investigation capability regresses; do not revert to unsafe exposure unnecessarily.

**Verify** — Stream growth stabilizes and request correlation remains available without new high-cardinality labels.

**Prevent** — Review proposed labels and monitor streams/series growth.

[labels](https://grafana.com/docs/loki/latest/get-started/labels/) · [structured metadata](https://grafana.com/docs/loki/latest/get-started/labels/structured-metadata/) · [request validation rate limits](https://grafana.com/docs/loki/latest/operations/request-validation-rate-limits/)

## Case LG404

[LG404 · Logs become duplicated after rotation or collector restart. What do you check?](../interview-questions/logging-scenarios-and-tricky.md#lg404)

**Scope** — Identify same event IDs/timestamps, affected source files and restart/rotation timing.

**R/P · Evidence and commands** — Review source file identity and offset, agent inventory, restart and export retry records.

**Interpret** — Same event in multiple collectors or replay after checkpoint loss can look alike; trace path.

**Mitigate · C** — Inspect file identity, checkpoint persistence and rotation behavior, then delivery retries and duplicate collection paths. Verify that only intended agents collect a stream. Test a unique marker across a safe restart and correct the checkpoint or duplicate pipeline handling.

**Rollback** — Restore previous collector configuration if event delivery gaps appear; do not delete unread buffers.

**Verify** — Marker is delivered with bounded known duplication and no missing expected entries.

**Prevent** — Test rotation/restart, ensure durable checkpoint storage and avoid overlapping collectors.

[tail](https://docs.fluentbit.io/manual/pipeline/inputs/tail) · [loki.source.file](https://grafana.com/docs/alloy/latest/reference/components/loki/loki.source.file/) · [buffering and storage](https://docs.fluentbit.io/manual/administration/buffering-and-storage)

## Case LG405

[LG405 · Multiline Java stack traces are split or merged incorrectly. What next?](../interview-questions/logging-scenarios-and-tricky.md#lg405)

**Scope** — Capture a redacted representative stack trace and identify current parser framing.

**R/P · Evidence and commands** — Review sanitized original lines and parsed event boundaries, parser version and errors.

**Interpret** — Incorrect start condition can split one trace; broad continuation can absorb other events.

**Mitigate · C** — Inspect start/continuation expressions, timestamp format, source stream/container boundaries and flush/size limits. Reproduce on fictional logs containing two concurrent errors, fix the smallest parser rule and test for unrelated adjacent messages.

**Rollback** — Restore prior parser if candidate drops events or merges independent requests.

**Verify** — Expected traces are single events with correct timestamps and separate unrelated lines remain separate.

**Prevent** — Keep representative stack trace fixtures and size-bound parser tests.

[multiline parsing](https://docs.fluentbit.io/manual/administration/configuring-fluent-bit/multiline-parsing) · [tail](https://docs.fluentbit.io/manual/pipeline/inputs/tail) · [loki.process](https://grafana.com/docs/alloy/latest/reference/components/loki/loki.process/)

## Case LG406

[LG406 · Log buffers grow and the backend starts returning rate-limit errors. What next?](../interview-questions/logging-scenarios-and-tricky.md#lg406)

**Scope** — Confirm affected destination, error code, queue size, oldest record age and data-loss risk.

**R/P · Evidence and commands** — Inspect status/error reason, retry/backoff config, queue size, drop counters and destination rate limit.

**Interpret** — Growing queue plus 429 can indicate downstream capacity/limit; malformed events need different action.

**Mitigate · C** — Separate transient throttling from permanent invalid records; inspect backend tenant limits and ingestion trends. Reduce unnecessary duplicate/noisy traffic under approved policy, restore capacity or adjust reviewed batch/retry settings. Preserve required audit/error data and avoid blindly clearing queues.

**Rollback** — Restore previous collection rules if necessary evidence disappears; follow authorized recovery for any buffer data.

**Verify** — Backlog age and retries reduce, expected critical logs remain searchable and drops are controlled.

**Prevent** — Monitor queue occupancy, destination responses and traffic growth.

[buffering and storage](https://docs.fluentbit.io/manual/administration/buffering-and-storage) · [request validation rate limits](https://grafana.com/docs/loki/latest/operations/request-validation-rate-limits/) · [troubleshooting](https://opentelemetry.io/docs/collector/troubleshooting/)

## Case LG407

[LG407 · A credential appears in centralized logs. How do you respond?](../interview-questions/logging-scenarios-and-tricky.md#lg407)

**Scope** — Limit exposure and identify what credential was leaked and who could access the relevant records without repeating the value.

**R/P · Evidence and commands** — Review restricted access records, redaction configuration and approved credential rotation evidence.

**Interpret** — Treat logs as data exposure, not just a query formatting problem.

**Mitigate · C** — Notify the authorized incident owner, revoke/rotate credential as appropriate and review access/audit visibility. Stop unsafe source logging, add required redaction before export and handle historical data according to approved incident/legal retention policy. Test redaction with synthetic values, not the real credential.

**Rollback** — Restore only replacement credential access after safe change; do not re-expose original logs.

**Verify** — Old credential is invalid, new application path works and the synthetic test is not visible in stored/output data.

**Prevent** — Use allowlisted structured logging and restricted access, with secret tests at source and collector.

[Logging_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · [loki.process](https://grafana.com/docs/alloy/latest/reference/components/loki/loki.process/) · [retention](https://grafana.com/docs/loki/latest/operations/storage/retention/)

## Case LG408

[LG408 · Elasticsearch rejects logs after a field's type changes. What next?](../interview-questions/logging-scenarios-and-tricky.md#lg408)

**Scope** — Identify affected data stream/index, field name and mapping error without exposing event payloads.

**R/P · Evidence and commands** — Inspect sanitized indexing rejection and approved field mapping/template.

**Interpret** — Field type conflict can cause repeated record rejection despite healthy network transport.

**Mitigate · C** — Compare old/new event schema and mapping template. Correct producer/processor normalization or plan a reviewed new index/rollover and migration if a type change is intended. Do not alter live mappings blindly or discard failed records without reviewing durability.

**Rollback** — Restore prior compatible schema or route to approved quarantine if new format cannot be accepted safely.

**Verify** — Synthetic events index successfully with expected field types, search works and rejected-event count drops.

**Prevent** — Version schemas and validate representative payloads before deployment.

[mapping](https://www.elastic.co/docs/manage-data/data-store/mapping) · [data streams](https://www.elastic.co/docs/manage-data/data-store/data-streams) · [ecs](https://www.elastic.co/docs/reference/ecs)
