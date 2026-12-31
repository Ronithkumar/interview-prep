# Prometheus · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/prometheus.md) · [Scenarios](../interview-questions/prometheus-scenarios-and-tricky.md) · [Safety guide](README.md)

Use approved monitoring endpoints and sanitized labels or receiver records. Queries can be expensive and reveal operational details; avoid exposing metrics or credentials publicly. Do not send actual pages or change silences/routing without authorized test scope.

## Compact PromQL evidence examples

The metric names, labels and instance below are fictional examples. Confirm the actual instrumentation and target before using them. Inspect missing series and zero-traffic denominators separately; an empty query result is not a healthy result.

```promql
up{job="api"}
```

```promql
sum by (service) (rate(http_requests_total{code=~"5.."}[5m]))
/
sum by (service) (rate(http_requests_total[5m]))
```

```promql
histogram_quantile(0.95,
  sum by (service, le) (rate(http_request_duration_seconds_bucket[5m])))
```

For a specific expected target, check whether the up series is absent:

```promql
absent(up{job="api",instance="api:8080"})
```

These queries were reviewed against Prometheus documentation, not executed against a live query engine.

## Find the symptom

- [An alert is firing but nobody was notified. What next?](#case-pm401)
- [Prometheus shows up=0 for one exporter. How do you investigate?](#case-pm402)
- [An alert never progresses from pending to firing. What next?](#case-pm403)
- [A dashboard shows a zero error rate but users report failures. What do you do?](#case-pm404)
- [Prometheus storage and memory usage suddenly grow. What next?](#case-pm405)
- [A p95 latency metric decreases unexpectedly after aggregating replicas. What do you check?](#case-pm406)
- [Remote storage dashboard has stale values but local Prometheus looks current. What next?](#case-pm407)
- [New deployment causes hundreds of near-identical pages. What do you do?](#case-pm408)
- [A recording rule stops producing a series after a query change. What next?](#case-pm409)

## Case PM401

[PM401 · An alert is firing but nobody was notified. What next?](../interview-questions/prometheus-scenarios-and-tricky.md#pm401)

**Scope** — Identify alert labels, firing time, expected receiver and incident impact; use alternate approved on-call path if urgent.

**R/P · Evidence and commands** — Read Prometheus alerts/rules, Alertmanager active alert, matching route and receiver logs.

**Interpret** — Firing at rule level with no Alertmanager receipt points upstream; received but silent points to routing/suppression/receiver.

**Mitigate · C** — Trace Prometheus alert state and Alertmanager receipt, route matching, silences, inhibition, group wait and receiver delivery errors. Correct the first proven failure; send a controlled test only to the authorized test receiver.

**Rollback** — Restore prior routing rules if correction changes intended recipients or suppression; keep alternate contact path.

**Verify** — Controlled test reaches intended receiver and expected resolved behavior is verified.

**Prevent** — Maintain end-to-end notification checks and route tests.

[alertmanager](https://prometheus.io/docs/alerting/latest/alertmanager/) · [configuration](https://prometheus.io/docs/alerting/latest/configuration/) · [alerting_rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/)

## Case PM402

[PM402 · Prometheus shows up=0 for one exporter. How do you investigate?](../interview-questions/prometheus-scenarios-and-tricky.md#pm402)

**Scope** — Identify target address, job, last successful scrape and exact scrape error.

**R/P · Evidence and commands** — Use target page/error, scrape_duration_seconds and approved HTTP/path probe.

**Interpret** — Distinguish network failure, timeout, HTTP non-2xx, authentication and parse error.

**Mitigate · C** — Inspect target discovery/labeling, DNS, network reachability, HTTP endpoint and TLS/auth from approved scraper path. Check exporter service readiness and scrape timeout. Repair only the proven failing path; do not expose metrics publicly.

**Rollback** — Restore prior scrape or exporter config if the change widens access or breaks healthy targets.

**Verify** — Target up returns 1 and expected metric samples resume; application health verified separately.

**Prevent** — Monitor target errors, scrape latency and expected target inventory.

[configuration](https://prometheus.io/docs/prometheus/latest/configuration/configuration/) · [overview](https://prometheus.io/docs/introduction/overview/)

## Case PM403

[PM403 · An alert never progresses from pending to firing. What next?](../interview-questions/prometheus-scenarios-and-tricky.md#pm403)

**Scope** — Examine exact alert expression, labels, timestamps, and evaluation interval.

**R/P · Evidence and commands** — Inspect rule expression, labels, ALERTS series and evaluation errors.

**Interpret** — Changing label sets can create fresh pending instances even when underlying symptom persists.

**Mitigate · C** — Evaluate the expression at successive times, check missing series or changing label sets, and confirm whether duration remains continuously satisfied. If a dynamic annotation value was used as a label, correct identity. Do not shorten for without evidence.

**Rollback** — Restore prior rule if the modification generates pages on short noise or hides sustained failure.

**Verify** — Synthetic sustained fixture fires after duration, intermittent fixture does not, and exact alert identity stays stable.

**Prevent** — Add unit tests for labels, timing and missing samples.

[alerting_rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/) · [basics](https://prometheus.io/docs/prometheus/latest/querying/basics/)

## Case PM404

[PM404 · A dashboard shows a zero error rate but users report failures. What do you do?](../interview-questions/prometheus-scenarios-and-tricky.md#pm404)

**Scope** — Compare affected user endpoint, dashboard query and actual traffic in same window.

**R/P · Evidence and commands** — Inspect up, raw totals/rates and query grouping; check zero denominator and absence.

**Interpret** — Empty vector, denominator zero and measured error count zero are not identical.

**Mitigate · C** — Check expected targets, raw request/error series, denominator and whether absent values were forced to zero. Verify labels and status instrumentation, inspect independent logs/traces and test user path. Correct query or telemetry before judging service healthy.

**Rollback** — Restore previous trusted query if new aggregation masks customer errors.

**Verify** — Dashboard and independent user signals match, and telemetry loss generates visible warning.

**Prevent** — Alert on expected telemetry and test zero vs absent query cases.

[basics](https://prometheus.io/docs/prometheus/latest/querying/basics/) · [functions](https://prometheus.io/docs/prometheus/latest/querying/functions/) · [instrumentation](https://prometheus.io/docs/practices/instrumentation/)

## Case PM405

[PM405 · Prometheus storage and memory usage suddenly grow. What next?](../interview-questions/prometheus-scenarios-and-tricky.md#pm405)

**Scope** — Identify affected server, series growth, ingestion rate and recent instrumentation changes.

**R/P · Evidence and commands** — Inspect ingestion rate, series count, target labels and storage retention settings.

**Interpret** — Rapid series growth after changing an unbounded label points toward cardinality.

**Mitigate · C** — Inspect TSDB/target metrics, label cardinality and newly introduced raw IDs or paths. Scope highest-growth metric families, correct emitter labels or reviewed metric relabeling, and estimate retention capacity. Avoid deleting storage as an automatic fix.

**Rollback** — Revert instrumentation/relabel changes that remove required signals; recover only through authorized storage procedures.

**Verify** — Series growth and resource pressure stabilize, important queries and alerts still work.

**Prevent** — Bound labels, review instrumentation and track TSDB resource signals.

[storage](https://prometheus.io/docs/prometheus/latest/storage/) · [naming](https://prometheus.io/docs/practices/naming/) · [instrumentation](https://prometheus.io/docs/practices/instrumentation/)

## Case PM406

[PM406 · A p95 latency metric decreases unexpectedly after aggregating replicas. What do you check?](../interview-questions/prometheus-scenarios-and-tricky.md#pm406)

**Scope** — Confirm raw metric type, query, units and replica set; compare independent request logs.

**R/P · Evidence and commands** — Inspect histogram bucket labels, query aggregation and exporter versions.

**Interpret** — Lost le, mixed units or averaging quantiles can bias results.

**Mitigate · C** — Check whether client-side quantiles were averaged, classic buckets aggregated without le or mismatched bucket definitions were combined. Use appropriate histogram aggregation and rate before sum, then compare against known test distribution.

**Rollback** — Restore last technically correct query and alert thresholds while reviewing the change.

**Verify** — Synthetic distribution and representative test traffic produce expected p95 trend.

**Prevent** — Document metric type/units and regression-test PromQL expressions.

[histograms](https://prometheus.io/docs/practices/histograms/) · [functions](https://prometheus.io/docs/prometheus/latest/querying/functions/) · [operators](https://prometheus.io/docs/prometheus/latest/querying/operators/)

## Case PM407

[PM407 · Remote storage dashboard has stale values but local Prometheus looks current. What next?](../interview-questions/prometheus-scenarios-and-tricky.md#pm407)

**Scope** — Compare latest local sample timestamp with remote destination for same series.

**R/P · Evidence and commands** — Inspect local timestamp, remote write queue/failed samples, destination status and auth errors.

**Interpret** — Current local with stale remote narrows investigation to forwarding or destination path.

**Mitigate · C** — Inspect remote write queue growth, send errors, network/auth and destination ingestion limits. Determine backlog and potential loss under WAL/retention behavior. Repair the authorized connection or capacity bottleneck and track catchup.

**Rollback** — Restore prior vetted remote write settings if new configuration causes rejection or resource starvation.

**Verify** — Remote sample lag returns to agreed range, local collection remains healthy and gaps are assessed.

**Prevent** — Alert on remote write lag, failed samples and queue pressure.

[remote_write](https://prometheus.io/docs/practices/remote_write/) · [storage](https://prometheus.io/docs/prometheus/latest/storage/)

## Case PM408

[PM408 · New deployment causes hundreds of near-identical pages. What do you do?](../interview-questions/prometheus-scenarios-and-tricky.md#pm408)

**Scope** — Confirm user impact and whether alerts refer to one shared failure or several independent incidents.

**R/P · Evidence and commands** — Review active alerts, route group_by, source/target inhibition matchers and existing silences.

**Interpret** — Different labels may prevent grouping or create repeated notification identities.

**Mitigate · C** — Inspect label sets and route grouping, inhibition and repeated notifications. Use an authorized narrow silence only if alternate visibility and ownership maintained. Fix alert labels and grouping to reflect incident ownership, verifying distinct severe conditions remain routed.

**Rollback** — Restore known-good routing if independent critical alerts become suppressed.

**Verify** — One intended grouped notification arrives for shared condition and unrelated severe case still notifies.

**Prevent** — Test route tree, grouping and inhibition against synthetic alert sets.

[alertmanager](https://prometheus.io/docs/alerting/latest/alertmanager/) · [configuration](https://prometheus.io/docs/alerting/latest/configuration/) · [alerting_rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/)

## Case PM409

[PM409 · A recording rule stops producing a series after a query change. What next?](../interview-questions/prometheus-scenarios-and-tricky.md#pm409)

**Scope** — Identify rule name, revised expression, evaluation state and dependent alerts/dashboard.

**R/P · Evidence and commands** — Review rules status and query for expected exact input label sets.

**Interpret** — Syntax success does not establish semantic matches.

**Mitigate · C** — Run expression for same recorded time with expected source series, check rule evaluation errors and labels, validate syntax and unit-test representative inputs. Fix mismatched selection or evaluation dependency instead of forcing absent output to zero.

**Rollback** — Restore previous reviewed rule if required downstream queries remain broken.

**Verify** — Recording series resumes with expected labels and downstream alerts/dashboard evaluate correctly.

**Prevent** — Track rule failures and test output contract and missing inputs.

[recording_rules](https://prometheus.io/docs/prometheus/latest/configuration/recording_rules/) · [basics](https://prometheus.io/docs/prometheus/latest/querying/basics/) · [unit_testing_rules](https://prometheus.io/docs/prometheus/latest/configuration/unit_testing_rules/)
