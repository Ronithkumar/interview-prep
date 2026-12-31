# Prometheus · 15 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/prometheus.md) · [Concepts](prometheus.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Scrapes, query correctness and data growth](#topic-1) · 11 questions · [Scenarios](#pm402) / [Tricky questions](#pm501)
- [2. Alert routing and reliability](#topic-2) · 4 questions · [Scenarios](#pm401) / [Tricky questions](#pm505)

<a name="topic-1"></a>
## 1. Scrapes, query correctness and data growth

**Scenarios**

<a name="pm402"></a>
### 1. Prometheus shows up=0 for one exporter. How do you investigate?

**Situation and task**

Identify target address, job, last successful scrape and exact scrape error.

**Action**

Inspect target discovery/labeling, DNS, network reachability, HTTP endpoint and TLS/auth from approved scraper path. Check exporter service readiness and scrape timeout. Repair only the proven failing path; do not expose metrics publicly.

**Result to verify**

Target up returns 1 and expected metric samples resume; application health verified separately.

**Rollback boundary**

Restore prior scrape or exporter config if the change widens access or breaks healthy targets.

**Follow-up — Can up=0 mean service is down?**

It indicates scrape failure; determine whether exporter or actual app is affected.

**Prevent recurrence**

Monitor target errors, scrape latency and expected target inventory.

[Commands and interpretation](../cheatsheets/prometheus.md#case-pm402)

*References:* P0 · Original scenario · [configuration](https://prometheus.io/docs/prometheus/latest/configuration/configuration/) · [overview](https://prometheus.io/docs/introduction/overview/)

<a name="pm404"></a>
### 2. A dashboard shows a zero error rate but users report failures. What do you do?

**Situation and task**

Compare affected user endpoint, dashboard query and actual traffic in same window.

**Action**

Check expected targets, raw request/error series, denominator and whether absent values were forced to zero. Verify labels and status instrumentation, inspect independent logs/traces and test user path. Correct query or telemetry before judging service healthy.

**Result to verify**

Dashboard and independent user signals match, and telemetry loss generates visible warning.

**Rollback boundary**

Restore previous trusted query if new aggregation masks customer errors.

**Follow-up — What if there is really no traffic?**

No measured errors with zero traffic is not strong evidence of availability.

**Prevent recurrence**

Alert on expected telemetry and test zero vs absent query cases.

[Commands and interpretation](../cheatsheets/prometheus.md#case-pm404)

*References:* P0 · Original scenario · [basics](https://prometheus.io/docs/prometheus/latest/querying/basics/) · [functions](https://prometheus.io/docs/prometheus/latest/querying/functions/) · [instrumentation](https://prometheus.io/docs/practices/instrumentation/)

<a name="pm405"></a>
### 3. Prometheus storage and memory usage suddenly grow. What next?

**Situation and task**

Identify affected server, series growth, ingestion rate and recent instrumentation changes.

**Action**

Inspect TSDB/target metrics, label cardinality and newly introduced raw IDs or paths. Scope highest-growth metric families, correct emitter labels or reviewed metric relabeling, and estimate retention capacity. Avoid deleting storage as an automatic fix.

**Result to verify**

Series growth and resource pressure stabilize, important queries and alerts still work.

**Rollback boundary**

Revert instrumentation/relabel changes that remove required signals; recover only through authorized storage procedures.

**Follow-up — Could a longer scrape interval solve cardinality?**

It reduces sample frequency but does not remove distinct label combinations.

**Prevent recurrence**

Bound labels, review instrumentation and track TSDB resource signals.

[Commands and interpretation](../cheatsheets/prometheus.md#case-pm405)

*References:* P0 · Original scenario · [storage](https://prometheus.io/docs/prometheus/latest/storage/) · [naming](https://prometheus.io/docs/practices/naming/) · [instrumentation](https://prometheus.io/docs/practices/instrumentation/)

<a name="pm406"></a>
### 4. A p95 latency metric decreases unexpectedly after aggregating replicas. What do you check?

**Situation and task**

Confirm raw metric type, query, units and replica set; compare independent request logs.

**Action**

Check whether client-side quantiles were averaged, classic buckets aggregated without le or mismatched bucket definitions were combined. Use appropriate histogram aggregation and rate before sum, then compare against known test distribution.

**Result to verify**

Synthetic distribution and representative test traffic produce expected p95 trend.

**Rollback boundary**

Restore last technically correct query and alert thresholds while reviewing the change.

**Follow-up — Can you average p95 from replicas?**

No; the aggregate quantile depends on the complete distribution.

**Prevent recurrence**

Document metric type/units and regression-test PromQL expressions.

[Commands and interpretation](../cheatsheets/prometheus.md#case-pm406)

*References:* P0 · Original scenario · [histograms](https://prometheus.io/docs/practices/histograms/) · [functions](https://prometheus.io/docs/prometheus/latest/querying/functions/) · [operators](https://prometheus.io/docs/prometheus/latest/querying/operators/)

<a name="pm407"></a>
### 5. Remote storage dashboard has stale values but local Prometheus looks current. What next?

**Situation and task**

Compare latest local sample timestamp with remote destination for same series.

**Action**

Inspect remote write queue growth, send errors, network/auth and destination ingestion limits. Determine backlog and potential loss under WAL/retention behavior. Repair the authorized connection or capacity bottleneck and track catchup.

**Result to verify**

Remote sample lag returns to agreed range, local collection remains healthy and gaps are assessed.

**Rollback boundary**

Restore prior vetted remote write settings if new configuration causes rejection or resource starvation.

**Follow-up — If remote write fails does scraping stop immediately?**

Not necessarily; separate local scrape health and remote pipeline behavior.

**Prevent recurrence**

Alert on remote write lag, failed samples and queue pressure.

[Commands and interpretation](../cheatsheets/prometheus.md#case-pm407)

*References:* P0 · Original scenario · [remote_write](https://prometheus.io/docs/practices/remote_write/) · [storage](https://prometheus.io/docs/prometheus/latest/storage/)

<a name="pm409"></a>
### 6. A recording rule stops producing a series after a query change. What next?

**Situation and task**

Identify rule name, revised expression, evaluation state and dependent alerts/dashboard.

**Action**

Run expression for same recorded time with expected source series, check rule evaluation errors and labels, validate syntax and unit-test representative inputs. Fix mismatched selection or evaluation dependency instead of forcing absent output to zero.

**Result to verify**

Recording series resumes with expected labels and downstream alerts/dashboard evaluate correctly.

**Rollback boundary**

Restore previous reviewed rule if required downstream queries remain broken.

**Follow-up — Can a valid expression produce no samples?**

Yes; selection or vector matching can yield empty result.

**Prevent recurrence**

Track rule failures and test output contract and missing inputs.

[Commands and interpretation](../cheatsheets/prometheus.md#case-pm409)

*References:* P0 · Original scenario · [recording_rules](https://prometheus.io/docs/prometheus/latest/configuration/recording_rules/) · [basics](https://prometheus.io/docs/prometheus/latest/querying/basics/) · [unit_testing_rules](https://prometheus.io/docs/prometheus/latest/configuration/unit_testing_rules/)

**Tricky questions**

<a name="pm501"></a>
### 7. Is an empty result equivalent to zero errors?

**Interview answer**

No. An empty result means no series matched at that evaluation, whereas a measured zero is an observed value. Metrics may be absent because a target disappeared, scrape failed, label changed or instrumentation omitted the series. I inspect target and raw input health and distinguish no traffic from zero error rate. Missing critical data should be detected independently.

**Follow-up — Can absent_over_time detect missing measurements?**

Yes, for the label matchers and duration provided; define expected target identities.

*References:* P1 · Documentation-based · [basics](https://prometheus.io/docs/prometheus/latest/querying/basics/) · [functions](https://prometheus.io/docs/prometheus/latest/querying/functions/)

<a name="pm502"></a>
### 8. Does up=1 guarantee a service is healthy?

**Interview answer**

No. It indicates successful metrics scraping for that target. The application may expose its metrics endpoint while user-facing requests fail or an external dependency is unavailable. I combine scrape health with requests, error ratio, latency and representative availability probes. Exporter health and product availability are different signals.

**Follow-up — Is up=0 proof the service crashed?**

No; network, auth and exporter failures can break only scraping.

*References:* P1 · Documentation-based · [overview](https://prometheus.io/docs/introduction/overview/) · [configuration](https://prometheus.io/docs/prometheus/latest/configuration/configuration/)

<a name="pm503"></a>
### 9. Does a counter decreasing always mean the metric is wrong?

**Interview answer**

No. Counters are cumulative across a process lifetime and may reset when the process restarts. PromQL rate and increase account for typical resets. I examine process restart and instrumentation context, especially when multiple label sets exist. If a raw measurement is expected to go up and down during normal operation, a gauge is more appropriate.

**Follow-up — Why do rate calculations need multiple samples?**

They depend on observed counter changes over an interval.

*References:* P1 · Documentation-based · [metric_types](https://prometheus.io/docs/concepts/metric_types/) · [functions](https://prometheus.io/docs/prometheus/latest/querying/functions/)

<a name="pm504"></a>
### 10. Can the average of p95 values from different instances represent fleet p95?

**Interview answer**

Generally no. Quantiles are not additive, and a low-traffic instance should not receive the same weight as a busy instance. I use appropriately aggregatable histograms and combine bucket observations, then calculate the quantile. Accuracy depends on bucket resolution, sample size and consistent metric type and units.

**Follow-up — Can averaging instance means be wrong too?**

Yes unless counts are equal; use summed durations divided by summed counts.

*References:* P1 · Documentation-based · [histograms](https://prometheus.io/docs/practices/histograms/)

<a name="pm506"></a>
### 11. Does recording a metric make its source healthier?

**Interview answer**

No. Recording rules calculate reusable derived series; they do not improve source availability or fix incorrect instrumentation. If required input becomes missing or evaluation fails, the recorded result may disappear or become stale. I monitor rule evaluation and underlying data, validate labels and check representative customer behavior separately.

**Follow-up — Can a recorded aggregate hide individual errors?**

Yes; preserve useful grouping and have targeted diagnostic queries.

*References:* P1 · Documentation-based · [recording_rules](https://prometheus.io/docs/prometheus/latest/configuration/recording_rules/)

<a name="topic-2"></a>
## 2. Alert routing and reliability

**Scenarios**

<a name="pm401"></a>
### 12. An alert is firing but nobody was notified. What next?

**Situation and task**

Identify alert labels, firing time, expected receiver and incident impact; use alternate approved on-call path if urgent.

**Action**

Trace Prometheus alert state and Alertmanager receipt, route matching, silences, inhibition, group wait and receiver delivery errors. Correct the first proven failure; send a controlled test only to the authorized test receiver.

**Result to verify**

Controlled test reaches intended receiver and expected resolved behavior is verified.

**Rollback boundary**

Restore prior routing rules if correction changes intended recipients or suppression; keep alternate contact path.

**Follow-up — Does a firing alert prove Alertmanager has received it?**

No; inspect transfer and receiver evidence.

**Prevent recurrence**

Maintain end-to-end notification checks and route tests.

[Commands and interpretation](../cheatsheets/prometheus.md#case-pm401)

*References:* P0 · Original scenario · [alertmanager](https://prometheus.io/docs/alerting/latest/alertmanager/) · [configuration](https://prometheus.io/docs/alerting/latest/configuration/) · [alerting_rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/)

<a name="pm403"></a>
### 13. An alert never progresses from pending to firing. What next?

**Situation and task**

Examine exact alert expression, labels, timestamps, and evaluation interval.

**Action**

Evaluate the expression at successive times, check missing series or changing label sets, and confirm whether duration remains continuously satisfied. If a dynamic annotation value was used as a label, correct identity. Do not shorten for without evidence.

**Result to verify**

Synthetic sustained fixture fires after duration, intermittent fixture does not, and exact alert identity stays stable.

**Rollback boundary**

Restore prior rule if the modification generates pages on short noise or hides sustained failure.

**Follow-up — Can aggregation change alert identity?**

Yes; changing output label set creates a distinct alert instance.

**Prevent recurrence**

Add unit tests for labels, timing and missing samples.

[Commands and interpretation](../cheatsheets/prometheus.md#case-pm403)

*References:* P0 · Original scenario · [alerting_rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/) · [basics](https://prometheus.io/docs/prometheus/latest/querying/basics/)

<a name="pm408"></a>
### 14. New deployment causes hundreds of near-identical pages. What do you do?

**Situation and task**

Confirm user impact and whether alerts refer to one shared failure or several independent incidents.

**Action**

Inspect label sets and route grouping, inhibition and repeated notifications. Use an authorized narrow silence only if alternate visibility and ownership maintained. Fix alert labels and grouping to reflect incident ownership, verifying distinct severe conditions remain routed.

**Result to verify**

One intended grouped notification arrives for shared condition and unrelated severe case still notifies.

**Rollback boundary**

Restore known-good routing if independent critical alerts become suppressed.

**Follow-up — Should you globally silence all alerts?**

No; prevent loss of unrelated critical signals.

**Prevent recurrence**

Test route tree, grouping and inhibition against synthetic alert sets.

[Commands and interpretation](../cheatsheets/prometheus.md#case-pm408)

*References:* P0 · Original scenario · [alertmanager](https://prometheus.io/docs/alerting/latest/alertmanager/) · [configuration](https://prometheus.io/docs/alerting/latest/configuration/) · [alerting_rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/)

**Tricky questions**

<a name="pm505"></a>
### 15. Does a silence disable an alerting rule?

**Interview answer**

No. A silence matches and suppresses alert notifications in Alertmanager; Prometheus can still evaluate the rule and send firing alerts. I use time-limited, scoped silences for approved maintenance or incident handling, preserve alternate visibility and confirm expiry. Disabling rules or modifying expressions is a separate reviewed action.

**Follow-up — Does inhibition have the same purpose?**

It suppresses matching alerts while a related source alert is active, not necessarily for a specified time.

*References:* P1 · Documentation-based · [alertmanager](https://prometheus.io/docs/alerting/latest/alertmanager/) · [alerting_rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/)

## Labs

The local fixture demonstrates selected arithmetic and evidence distinctions; it is not an implementation of PromQL or Alertmanager.

### Lab 1. Counter resets and ratios

```bash
python3 tools/check_prometheus_reasoning.py
```

Compare synthetic counter observations before and after a reset, aggregate numerator/denominator across instances and identify undefined zero-traffic error rates. Prometheus rate and increase also apply extrapolation and time-window semantics; this miniature arithmetic model does not implement them.

### Lab 2. Telemetry and customer behavior

Use the same fixture to distinguish absent metrics, failed scrape, no traffic and measured data. In a separate approved Prometheus lab, test actual rule expressions using promtool and a known sample series, then test a controlled non-production receiver. These runtime checks are not performed here.

[Home](../README.md) · [Concepts](prometheus.md) · [Scenarios and tricky](prometheus-scenarios-and-tricky.md) · [Debug](../cheatsheets/prometheus.md)
