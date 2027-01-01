# Prometheus · 26 interview questions

<!-- expanded-subject: prometheus -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/prometheus.md) · [Scenarios and tricky](prometheus-scenarios-and-tricky.md)

Start with how Prometheus collects and identifies metrics, then practice interpreting PromQL counters, histograms and labels. Finish with alert rules, Alertmanager and evidence-first incident diagnosis.

## Follow an observability signal

```mermaid
flowchart TD
  A["Application metrics"] --> B["Prometheus scrape"]
  B --> C["Time series and queries"]
  C --> D["Alert rule evaluation"]
  D --> E["Alertmanager routing"]
```

In a common pull-based setup, Prometheus scrapes targets and evaluates rules. Alertmanager groups/routes notifications. Dashboards query metrics independently.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](prometheus-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/prometheus.md).
- [1. Metrics, scraping and time series](#topic-1) · 10 questions · [Basic](#pm102) / [Intermediate](#pm206)
- [2. PromQL, aggregation and data interpretation](#topic-2) · 7 questions · [Basic](#pm107) / [Intermediate](#pm202) / [Advanced](#pm302)
- [3. Alerting, notification and storage](#topic-3) · 9 questions · [Basic](#pm101) / [Intermediate](#pm201) / [Advanced](#pm301)

<a name="topic-1"></a>
## 1. Metrics, scraping and time series

**Basic**

<a name="pm102"></a>
### 1. What is Prometheus and how does its pull model work?

**Interview answer**

Prometheus is a monitoring system that stores time-series samples and evaluates queries. It typically scrapes HTTP metrics endpoints of discovered or configured targets at intervals. Exporters expose measurements for systems that are not instrumented directly. I define target labels, scrape settings, recording and alert rules, and monitor whether scraping is healthy. Pull also lets the server detect a failed scrape.

**Follow-up — Can applications push metrics directly?**

Other ingestion paths exist, and Pushgateway is intended for selected short-lived batch job metrics.

*References:* P0 · Original on a reported topic · [overview](https://prometheus.io/docs/introduction/overview/) · [configuration](https://prometheus.io/docs/prometheus/latest/configuration/configuration/) · [E1](../research/INTERVIEW-EXPERIENCES.md#e1)

<a name="pm103"></a>
### 2. What is a metric, label, time series and sample?

**Interview answer**

A metric name identifies a measurement family, labels distinguish dimensions such as service or status, and each distinct metric-name/label-set combination identifies a time series. A sample contains a timestamp and value or supported composite sample. I choose labels with bounded values so grouping and filtering are useful without creating a series for every request.

**Follow-up — Is request ID a good metric label?**

Usually no; request IDs create unbounded cardinality.

*References:* P0 · Documentation-based · [data_model](https://prometheus.io/docs/concepts/data_model/) · [naming](https://prometheus.io/docs/practices/naming/)

<a name="pm104"></a>
### 3. How are counters and gauges different?

**Interview answer**

A counter represents an accumulating number that only increases except resets, such as requests served. A gauge can increase or decrease, like memory usage or active connections. I use rate or increase for counters over a time window, and direct gauge readings or appropriate time aggregations for current state. Mixing their semantics can produce misleading queries.

**Follow-up — Can a request rate gauge go down?**

Yes; a rate is derived and may decrease even though the raw counter accumulates.

*References:* P0 · Documentation-based · [metric_types](https://prometheus.io/docs/concepts/metric_types/)

<a name="pm105"></a>
### 4. What are histograms and summaries?

**Interview answer**

A classic histogram counts observations in cumulative buckets and also records total count and sum. A summary can expose configured client-side quantiles plus count and sum. Native histograms store a composite sample with bucket information. For fleet latency I favor an appropriate aggregatable histogram because independent client quantiles generally cannot be combined correctly.

**Follow-up — Can histogram quantiles be exact?**

They can be estimates; accuracy depends on bucket representation and distribution.

*References:* P0 · Documentation-based · [metric_types](https://prometheus.io/docs/concepts/metric_types/) · [histograms](https://prometheus.io/docs/practices/histograms/)

<a name="pm106"></a>
### 5. What are jobs and instances?

**Interview answer**

A scrape job describes a collection of targets with common scrape configuration. An instance identifies a target endpoint within a job, often its address unless relabeling changes it. I use job and instance labels to group or locate observations, while stable application labels help identify services across dynamic environments.

**Follow-up — Does an instance label always identify a physical server?**

No; it may represent a container, endpoint or relabeled target.

*References:* P0 · Documentation-based · [overview](https://prometheus.io/docs/introduction/overview/) · [configuration](https://prometheus.io/docs/prometheus/latest/configuration/configuration/)

<a name="pm108"></a>
### 6. What is an exporter and when do you need one?

**Interview answer**

An exporter exposes metrics in a format Prometheus can scrape. Node Exporter exposes operating-system and hardware metrics, while applications may expose their own metrics through client libraries. I choose an exporter appropriate to the target and configure scrape access. Exporter success alone does not guarantee the underlying application is serving users safely.

**Follow-up — Should every server expose metrics publicly?**

No; protect metrics endpoints and restrict scrape access.

*References:* P0 · Documentation-based · [overview](https://prometheus.io/docs/introduction/overview/) · [node exporter](https://prometheus.io/docs/guides/node-exporter/)

<a name="pm109"></a>
### 7. What does the up metric tell you?

**Interview answer**

Prometheus generally writes up=1 for a successful scrape of a target and up=0 for a failed scrape of that active target. This helps monitor the telemetry path. It does not directly prove user-facing availability, and a target disappearing from discovery may leave no current up series. I combine target health, service instrumentation and representative probes.

**Follow-up — What if up is absent?**

Check discovery, staleness and scrape history rather than treating absence as zero.

*References:* P0 · Documentation-based · [overview](https://prometheus.io/docs/introduction/overview/) · [configuration](https://prometheus.io/docs/prometheus/latest/configuration/configuration/)

<a name="pm110"></a>
### 8. What are scrape interval and evaluation interval?

**Interview answer**

The scrape interval controls how often Prometheus fetches metrics, while evaluation interval determines how often rule expressions are evaluated. They influence detection delay, sample resolution and resource cost. I choose based on service objectives and query windows, not the smallest possible value. A rule can evaluate before fresh data has arrived, so expect timing and gaps.

**Follow-up — Does setting a 10 second rule interval make a five minute rate instantaneous?**

No; the query still depends on its lookback window and available samples.

*References:* P0 · Documentation-based · [configuration](https://prometheus.io/docs/prometheus/latest/configuration/configuration/) · [alerting_rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/)

**Intermediate**

<a name="pm206"></a>
### 9. What is label cardinality and why does it matter?

**Interview answer**

Cardinality is the number of distinct time series created by label combinations. Unbounded user IDs, raw URLs or unique request IDs can multiply series and increase storage, memory and query cost. I use normalized route names and bounded labels for metrics, and put per-request details into logs or traces. I monitor series growth and correct the source of high-cardinality labels.

**Follow-up — Does removing a high-cardinality label always preserve meaning?**

No; review aggregation semantics and uniqueness so unrelated series do not collide.

*References:* P1 · Documentation-based · [naming](https://prometheus.io/docs/practices/naming/) · [instrumentation](https://prometheus.io/docs/practices/instrumentation/) · [storage](https://prometheus.io/docs/prometheus/latest/storage/)

<a name="pm207"></a>
### 10. What is the difference between target relabeling and metric relabeling?

**Interview answer**

Target relabeling modifies or filters discovered targets and labels before scraping. Metric relabeling modifies or drops samples after scraping and before storing them, subject to the applicable metric behavior. I use these stages differently: target relabeling limits what is scraped, metric relabeling controls ingested metrics. I test changes because incorrect relabeling can make important telemetry vanish.

**Follow-up — Does metric relabeling apply to Prometheus-generated up?**

The configuration docs distinguish automatically generated series such as up.

*References:* P1 · Documentation-based · [configuration](https://prometheus.io/docs/prometheus/latest/configuration/configuration/)

<a name="topic-2"></a>
## 2. PromQL, aggregation and data interpretation

**Basic**

<a name="pm107"></a>
### 11. What is PromQL?

**Interview answer**

PromQL is Prometheus's query language for selecting and evaluating time series. I use metric names and label matchers to select data, time windows for functions like rate and aggregation for service-level signals. For example I can derive a request-per-second measurement from a cumulative requests counter. The correct query depends on measurement semantics and labels.

**Follow-up — What is the difference between instant and range queries?**

Instant query evaluates at one timestamp; range query evaluates at a sequence of steps.

*References:* P0 · Documentation-based · [basics](https://prometheus.io/docs/prometheus/latest/querying/basics/)

**Intermediate**

<a name="pm202"></a>
### 12. How do rate, increase and irate differ?

**Interview answer**

Rate estimates average per-second change of a counter over a range and handles counter resets. Increase estimates the increase over that range, while irate uses the last two samples to estimate short-term rate. I usually use rate for alerts and longer trends, because irate can be too sensitive to spikes. Query windows should include enough samples and reflect the question.

**Follow-up — Should rate be applied to every gauge?**

No; it is designed for counters or counter histograms.

*References:* P1 · Documentation-based · [functions](https://prometheus.io/docs/prometheus/latest/querying/functions/)

<a name="pm203"></a>
### 13. Why apply rate before sum when aggregating counters?

**Interview answer**

Counters can reset independently when processes restart. Rate has to detect those resets on each original time series, then I can sum the per-series rates. If I sum cumulative counters first, one reset can be obscured by another counter's increase. For example sum(rate(http_requests_total[5m])) gives an aggregate request rate with per-series reset handling.

**Follow-up — Why retain a service label in aggregation?**

Use by(service) when rates should remain distinct between services.

*References:* P1 · Documentation-based · [functions](https://prometheus.io/docs/prometheus/latest/querying/functions/) · [operators](https://prometheus.io/docs/prometheus/latest/querying/operators/)

<a name="pm204"></a>
### 14. How would you compute HTTP error rate?

**Interview answer**

I calculate the rate of error responses divided by the rate of all responses over the same interval and grouping. I only alert on meaningful traffic volume and handle absent metrics or zero denominator explicitly. For example I group both numerator and denominator by service. Summing counts or rates before calculating the ratio avoids giving low-traffic instances the same weight as busy ones.

**Follow-up — Do I average percentages from each instance?**

Usually no; aggregate error and total rates separately to weight by request count.

*References:* P1 · Documentation-based · [operators](https://prometheus.io/docs/prometheus/latest/querying/operators/) · [functions](https://prometheus.io/docs/prometheus/latest/querying/functions/) · [instrumentation](https://prometheus.io/docs/practices/instrumentation/)

<a name="pm205"></a>
### 15. How do you use histogram_quantile for fleet p95 latency?

**Interview answer**

For classic histograms I take the rate of bucket counters, aggregate matching buckets across instances while keeping the le label, and use histogram_quantile with 0.95. This estimates latency quantile for combined traffic. Native histograms use their composite sample form and different aggregation shape. I verify consistent metric units and bucket layouts and avoid averaging per-instance p95s.

**Follow-up — Why keep le for classic histograms?**

It identifies the cumulative bucket boundaries required for calculation.

*References:* P1 · Documentation-based · [histograms](https://prometheus.io/docs/practices/histograms/) · [functions](https://prometheus.io/docs/prometheus/latest/querying/functions/)

<a name="pm208"></a>
### 16. What are recording rules?

**Interview answer**

A recording rule evaluates a PromQL expression periodically and stores its result as a new named series. This can make repeated expensive dashboard queries faster and provide standardized aggregation. I set an appropriate evaluation interval, use consistent names and verify output and input labels. Rules have cost too, and missing input produces missing output rather than magically filling data.

**Follow-up — Are recorded values real-time at every instant?**

They are evaluated at rule times; query resolution and data freshness still matter.

*References:* P1 · Documentation-based · [recording_rules](https://prometheus.io/docs/prometheus/latest/configuration/recording_rules/)

**Advanced**

<a name="pm302"></a>
### 17. How do you handle missing telemetry and staleness?

**Interview answer**

A missing series means no current sample matches the query, not that the measured value is zero. I inspect target discovery, scrape health and lookback/staleness semantics, then use absent or absent_over_time for expected telemetry. I define the expected identity set carefully so missing individual targets are detectable. Alerting should distinguish no traffic from instrumentation failure.

**Follow-up — Can or vector(0) fix missing data?**

Only for a carefully defined query; it can mask telemetry outages or lose grouping meaning.

*References:* P1 · Documentation-based · [basics](https://prometheus.io/docs/prometheus/latest/querying/basics/) · [functions](https://prometheus.io/docs/prometheus/latest/querying/functions/)

<a name="topic-3"></a>
## 3. Alerting, notification and storage

**Basic**

<a name="basic"></a>
<a name="pm101"></a>
### 18. How does a Prometheus alert reach an engineer?

**Interview answer**

Prometheus evaluates an alerting rule against time series. A matching label set can become pending and then firing after its configured duration. Prometheus sends firing alerts to Alertmanager, which groups, routes and suppresses notifications through configured receivers. I check the query, alert state, target and notification path independently, because a firing alert is not proof a page reached the engineer.

**Follow-up — What can suppress a firing alert?**

Matching silence, inhibition, time interval or routing behavior in Alertmanager.

*References:* P0 · Documentation-based · [alerting_rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/) · [alertmanager](https://prometheus.io/docs/alerting/latest/alertmanager/)

**Intermediate**

<a name="intermediate"></a>
<a name="pm201"></a>
### 19. Why use a for duration?

**Interview answer**

The for duration requires the same alert instance to remain active across evaluations for the configured time before firing. It filters short spikes and avoids unnecessary paging. I choose a duration based on severity, expected noise and response objective, considering scrape and evaluation intervals. For a severe outage, a long delay might be unacceptable.

**Follow-up — What does keep_firing_for do?**

It can keep an alert firing for a configured period after the last matching condition.

*References:* P1 · Documentation-based · [alerting_rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/)

<a name="pm209"></a>
### 20. What are grouping, silences and inhibition in Alertmanager?

**Interview answer**

Grouping combines matching alerts into a notification according to selected labels. A silence temporarily mutes alerts matching its criteria. Inhibition suppresses certain alerts when another related higher-level alert is active. I configure these carefully so a cluster failure does not create hundreds of duplicate pages, while critical independent alerts still reach the on-call engineer.

**Follow-up — Does a silence stop Prometheus rule evaluation?**

No; it suppresses notification handling for matching alerts.

*References:* P1 · Documentation-based · [alertmanager](https://prometheus.io/docs/alerting/latest/alertmanager/) · [configuration](https://prometheus.io/docs/alerting/latest/configuration/)

<a name="pm210"></a>
### 21. How do you test alert and recording rules?

**Interview answer**

I use promtool configuration and rule checks plus unit tests with synthetic time series and expected alert labels or recorded samples. I include success, failure, reset, missing data and duration boundary cases. I then validate the real scrape and notification paths in a controlled environment because local rule tests do not exercise actual Alertmanager routing or receiver availability.

**Follow-up — Can unit tests prove a pager receives messages?**

No; controlled end-to-end notification testing is separate.

*References:* P1 · Documentation-based · [unit_testing_rules](https://prometheus.io/docs/prometheus/latest/configuration/unit_testing_rules/) · [alerting_rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/) · [recording_rules](https://prometheus.io/docs/prometheus/latest/configuration/recording_rules/)

**Advanced**

<a name="advanced"></a>
<a name="pm301"></a>
### 22. Why might an alert never finish pending?

**Interview answer**

The expression may intermittently stop returning the same series or the labels identifying the alert instance may change. Each identity must satisfy its duration continuously across evaluations. I inspect the exact query result, label sets, evaluation errors and gaps rather than reducing for immediately. For example attaching a changing value as a label can produce new alert identities and continually restart pending state.

**Follow-up — Where should changing numeric values go?**

Usually annotations, not labels used to identify the alert instance.

*References:* P1 · Documentation-based · [alerting_rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/) · [basics](https://prometheus.io/docs/prometheus/latest/querying/basics/)

<a name="pm303"></a>
### 23. How does local Prometheus storage and remote write differ?

**Interview answer**

Prometheus stores local time-series data with configured retention and a write-ahead log. Remote write forwards samples to a compatible remote system. I size local disk and retention, monitor remote queue health and distinguish scrape failures from delayed remote ingestion. Remote write alone is not equivalent to a backup or guarantee of infinite durable retention.

**Follow-up — What if remote destination goes offline?**

Queue/WAL behavior and retention determine buffering; monitor lag/failures rather than assuming no loss.

*References:* P1 · Documentation-based · [storage](https://prometheus.io/docs/prometheus/latest/storage/) · [remote_write](https://prometheus.io/docs/practices/remote_write/)

<a name="pm304"></a>
### 24. How do you monitor a large multi-cluster environment with Prometheus?

**Interview answer**

I separate scrape domains and choose local Prometheus instances per workload or cluster as appropriate. Federation can scrape selected aggregated series from other Prometheus servers, while remote storage can centralize samples for broader querying. I preserve cluster and replica identity and plan deduplication deliberately. Alert rules should remain reliable when remote network or storage is impaired.

**Follow-up — Does federation automatically deduplicate HA replicas?**

No; deduplication requires explicit compatible design.

*References:* P1 · Documentation-based · [federation](https://prometheus.io/docs/prometheus/latest/federation/) · [remote_write](https://prometheus.io/docs/practices/remote_write/) · [storage](https://prometheus.io/docs/prometheus/latest/storage/)

<a name="pm305"></a>
### 25. How do you choose alert thresholds for reliability rather than raw CPU?

**Interview answer**

I begin with user-impact signals such as error ratio, latency and traffic volume, then choose a threshold and duration aligned to expected behavior and response objectives. CPU or saturation metrics help diagnose cause, but may not represent customer impact by themselves. For important services I combine symptom-based paging with actionable labels, runbook references and suitable severity.

**Follow-up — Can a severe infrastructure risk need an alert before users suffer?**

Yes; choose actionable signals with a clear mitigation and appropriate urgency.

*References:* P1 · Documentation-based · [alerting_rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/) · [instrumentation](https://prometheus.io/docs/practices/instrumentation/) · [histograms](https://prometheus.io/docs/practices/histograms/)

<a name="pm306"></a>
### 26. When should you use Pushgateway?

**Interview answer**

Pushgateway is intended for certain service-level batch jobs that finish before Prometheus can reliably scrape their result. The job pushes metrics, then Prometheus scrapes the gateway. I manage metric lifecycle because pushed series may remain after a producer disappears, and I avoid treating it as a generic push replacement for long-running services.

**Follow-up — Does up for Pushgateway show a batch job succeeded?**

No; it indicates scrape health of the gateway; use job result and freshness metrics.

*References:* P1 · Documentation-based · [pushing](https://prometheus.io/docs/practices/pushing/)

## Quick revision

- [What is Prometheus and how does its pull model work?](#pm102) · [What is label cardinality and why does it matter?](#pm206)
- [What is PromQL?](#pm107) · [How do rate, increase and irate differ?](#pm202) · [How do you handle missing telemetry and staleness?](#pm302)
- [How does a Prometheus alert reach an engineer?](#pm101) · [Why use a for duration?](#pm201) · [Why might an alert never finish pending?](#pm301)

## References

Official technical references reviewed in this chapter.

- [overview](https://prometheus.io/docs/introduction/overview/)
- [data_model](https://prometheus.io/docs/concepts/data_model/)
- [metric_types](https://prometheus.io/docs/concepts/metric_types/)
- [basics](https://prometheus.io/docs/prometheus/latest/querying/basics/)
- [functions](https://prometheus.io/docs/prometheus/latest/querying/functions/)
- [operators](https://prometheus.io/docs/prometheus/latest/querying/operators/)
- [configuration](https://prometheus.io/docs/prometheus/latest/configuration/configuration/)
- [alerting_rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/)
- [recording_rules](https://prometheus.io/docs/prometheus/latest/configuration/recording_rules/)
- [alertmanager](https://prometheus.io/docs/alerting/latest/alertmanager/)
- [configuration](https://prometheus.io/docs/alerting/latest/configuration/)
- [histograms](https://prometheus.io/docs/practices/histograms/)
- [naming](https://prometheus.io/docs/practices/naming/)
- [instrumentation](https://prometheus.io/docs/practices/instrumentation/)
- [storage](https://prometheus.io/docs/prometheus/latest/storage/)
- [api](https://prometheus.io/docs/prometheus/latest/querying/api/)
- [pushing](https://prometheus.io/docs/practices/pushing/)
- [federation](https://prometheus.io/docs/prometheus/latest/federation/)
- [remote_write](https://prometheus.io/docs/practices/remote_write/)
- [unit_testing_rules](https://prometheus.io/docs/prometheus/latest/configuration/unit_testing_rules/)
- [node exporter](https://prometheus.io/docs/guides/node-exporter/)
- [https](https://prometheus.io/docs/prometheus/latest/configuration/https/)

[Home](../README.md) · [Concepts](prometheus.md) · [Scenarios and tricky](prometheus-scenarios-and-tricky.md) · [Debug](../cheatsheets/prometheus.md)
