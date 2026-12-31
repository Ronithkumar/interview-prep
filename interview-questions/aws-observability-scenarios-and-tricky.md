# AWS CloudWatch and CloudTrail · 31 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/aws-observability.md) · [Concepts](aws-observability.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Metric gaps, alarm evaluation and notification delivery](#topic-1) · 15 questions · [Scenarios](#ao401) / [Tricky questions](#ao502)
- [2. Logs and customer impact](#topic-2) · 6 questions · [Scenarios](#ao403) / [Tricky questions](#ao512)
- [3. Changes, audit evidence and security alerts](#topic-3) · 10 questions · [Scenarios](#ao409) / [Tricky questions](#ao501)

<a name="topic-1"></a>
## 1. Metric gaps, alarm evaluation and notification delivery

**Scenarios**

<a name="ao401"></a>
### 1. An outage produced no alarm. What next?

**Situation and task**

A service experienced real customer errors within a known UTC time range, but the on-call recipient saw no alarm.

**Action**

I would first verify the actual user-impact signal and compare it with the alarm's configured namespace, name and dimensions. Then I replay the evaluation window and check statistic, period, threshold and missing-data treatment. If the alarm never transitioned, fix detection; if it transitioned but notification didn't arrive, inspect action history, SNS subscription and delivery. I would repair the first failed boundary with a controlled change and test end-to-end rather than immediately lower every threshold.

**Result to verify**

A controlled approved signal reaches the intended receiver, returns to OK correctly and telemetry freshness is independently observed.

**Rollback boundary**

Restore the previous known-good alarm or notification configuration if the change causes noise or hides failure. Maintain alternate monitoring during testing.

**Follow-up — What if the metric itself has no samples?**

Treat that as a separate telemetry investigation; zero and missing are not the same.

**Prevent recurrence**

Incident simulations, action-delivery tests, ownership and alert review.

[Commands and interpretation](../cheatsheets/aws-observability.md#case-ao401)

*References:* P0 · Original scenario · [AlarmThatSendsEmail](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html) · [alarm evaluation](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarm-evaluation.html) · [alarms and missing data](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarms-and-missing-data.html) · [sns getting started](https://docs.aws.amazon.com/sns/latest/dg/sns-getting-started.html) · [describe alarms](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/describe-alarms.html) · [describe alarm history](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/describe-alarm-history.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html) · [list subscriptions by topic](https://docs.aws.amazon.com/cli/latest/reference/sns/list-subscriptions-by-topic.html)

<a name="ao402"></a>
### 2. The EC2 dashboard shows no memory metric after installing the agent. What do you check?

**Situation and task**

Memory is absent on a newly instrumented EC2 server; standard EC2 metrics still appear.

**Action**

I would check the agent status and configuration on the approved host, including whether memory metrics are enabled and whether the role and network can publish telemetry. Then I compare the published namespace, dimensions and metric name with the dashboard. If the agent is reporting under CWAgent with extra dimensions, an AWS/EC2 query may legitimately show nothing. I would fix just the failing config or path and validate a fresh data sample.

**Result to verify**

Recent memory values appear under intended dimensions; match direction with safe guest OS evidence and confirm other metrics/logs still work.

**Rollback boundary**

Restore the approved prior agent configuration or dashboard widget if the new change caused data loss. Preserve existing log collection.

**Follow-up — Can a running process still fail to publish?**

Yes; check agent errors, identity, network and destination.

**Prevent recurrence**

Versioned agent configuration, namespace/dimension inventory and agent freshness alarms.

[Commands and interpretation](../cheatsheets/aws-observability.md#case-ao402)

*References:* P0 · Original scenario · [viewing_metrics_with_cloudwatch](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/viewing_metrics_with_cloudwatch.html) · [metrics collected by CloudWatch agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/metrics-collected-by-CloudWatch-agent.html) · [CloudWatch Agent Configuration File Details](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Agent-Configuration-File-Details.html) · [prerequisites](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/prerequisites.html) · [troubleshooting CloudWatch Agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/troubleshooting-CloudWatch-Agent.html) · [list metrics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/list-metrics.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html)

<a name="ao405"></a>
### 3. A CloudWatch alarm transitions to ALARM but no SNS email arrives. What do you inspect?

**Situation and task**

Alarm console shows ALARM; designated receiver did not get a notification.

**Action**

I would inspect alarm action history to see whether SNS was invoked and check that actions are enabled with the right topic ARN. Then I confirm the topic subscription is active rather than pending confirmation, and review topic policy/encryption and supported delivery evidence. If needed I coordinate an authorized low-impact test notification to the intended receiver. I don't change the subscription to a personal address or grant broad topic access just to test.

**Result to verify**

Controlled authorized notification is received by the intended receiver; status and actual delivery agree.

**Rollback boundary**

Restore prior topic or alarm action settings if delivery worsens, and keep a verified alternate incident channel.

**Follow-up — Does alarm action success guarantee a person's inbox displayed the message?**

No. SNS delivery and downstream mail/recipient filtering are separate boundaries.

**Prevent recurrence**

Regular delivery drills and documented subscriber ownership.

[Commands and interpretation](../cheatsheets/aws-observability.md#case-ao405)

*References:* P0 · Original scenario · [AlarmThatSendsEmail](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html) · [sns getting started](https://docs.aws.amazon.com/sns/latest/dg/sns-getting-started.html) · [sns monitoring using cloudwatch](https://docs.aws.amazon.com/sns/latest/dg/sns-monitoring-using-cloudwatch.html) · [describe alarm history](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/describe-alarm-history.html) · [describe alarms](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/describe-alarms.html) · [list subscriptions by topic](https://docs.aws.amazon.com/cli/latest/reference/sns/list-subscriptions-by-topic.html) · [get topic attributes](https://docs.aws.amazon.com/cli/latest/reference/sns/get-topic-attributes.html)

<a name="ao406"></a>
### 4. Your dashboard shows a flat line but users report intermittent slow responses. How do you investigate?

**Situation and task**

Reported latency spikes are intermittent; aggregate dashboard appears normal.

**Action**

I would check the graph's time range, period, statistic and dimensions. A five-minute average or fleet aggregate may hide a slow endpoint or individual instance. Then I compare p95 or maximum at a supported resolution, actual request counts, errors and relevant application logs or traces. I would update the monitor only after confirming which signal exposed the problem, then investigate the affected dependency.

**Result to verify**

Representative latency distributions match actual request observations and expose the affected slice.

**Rollback boundary**

Restore prior widgets if changes misrepresent the service; don't change production behavior just to fix a graph.

**Follow-up — Can a low average rule out a tail-latency incident?**

No. A small fraction of very slow requests can matter greatly.

**Prevent recurrence**

Track latency percentiles by suitable route/service and sample count, not just host CPU.

[Commands and interpretation](../cheatsheets/aws-observability.md#case-ao406)

*References:* P0 · Original scenario · [cloudwatch_concepts](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html) · [Statistics definitions](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Statistics-definitions.html) · [CloudWatch Application Signals](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Application-Signals.html) · [AnalyzingLogData](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/AnalyzingLogData.html) · [get dashboard](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-dashboard.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html)

<a name="ao407"></a>
### 5. An error-rate alarm fires when there are almost no requests. What next?

**Situation and task**

Low-traffic hours produce noisy percentage alerts; a single failure raises the rate sharply.

**Action**

I would inspect the derived metric's numerator, denominator and period together. One failed request out of one is 100 percent, but its operational significance differs from a sustained customer issue. I would define a threshold combined with sensible traffic/sample context or use an agreed separate low-traffic check. I would explicitly consider zero total requests as unknown or no demand according to the service contract, and avoid hiding total traffic loss.

**Result to verify**

Noise declines without missing known high-impact events; zero-demand and traffic-loss cases are tested separately.

**Rollback boundary**

Revert expression or threshold if known real failures no longer trigger; keep individual health and traffic signals visible.

**Follow-up — Does setting the rate to zero whenever denominator is zero prove health?**

No. Zero denominator may mean no demand or broken instrumentation.

**Prevent recurrence**

Workload-specific SLOs, minimum request volumes and telemetry freshness checks.

[Commands and interpretation](../cheatsheets/aws-observability.md#case-ao407)

*References:* P0 · Original scenario · [using metric math](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/using-metric-math.html) · [Statistics definitions](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Statistics-definitions.html) · [alarm evaluation](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarm-evaluation.html) · [alarms and missing data](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarms-and-missing-data.html) · [describe alarms](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/describe-alarms.html) · [describe alarm history](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/describe-alarm-history.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html)

<a name="ao408"></a>
### 6. An alarm flips between OK, ALARM and INSUFFICIENT_DATA after a telemetry change. What do you do?

**Situation and task**

Deployment changes metric cadence or dimensions, then alarms flap or go silent.

**Action**

I would compare the period and expected cadence against actual samples with exact dimensions and UTC windows. I would check whether the telemetry publisher changed the metric identity, if data arrived late, and how the missing-data policy behaves. I would restore known-good publishing or adjust the alarm after understanding the signal semantics, testing with representative missing and recovered samples.

**Result to verify**

Metric sample freshness and alarm transitions become consistent; controlled failures are detected and recovery clears the alarm.

**Rollback boundary**

Rollback the collector or alarm config that regressed detection; preserve backup alerting.

**Follow-up — Would setting ignore stop state changes forever?**

No; actual breaching/nonbreaching observations can update state. Missing-data behavior is just one part of evaluation.

**Prevent recurrence**

Monitor publisher cadence, schema/dimension changes and test missing-data choices.

[Commands and interpretation](../cheatsheets/aws-observability.md#case-ao408)

*References:* P0 · Original scenario · [alarm evaluation](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarm-evaluation.html) · [alarms and missing data](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarms-and-missing-data.html) · [AlarmThatSendsEmail](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html) · [describe alarms](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/describe-alarms.html) · [describe alarm history](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/describe-alarm-history.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html)

<a name="ao415"></a>
### 7. A new custom metric appears on one host but not on another. How do you isolate the difference?

**Situation and task**

One instrumented EC2 host publishes an expected metric; another host's dashboard widget is empty.

**Action**

I would compare metric namespace, name, dimensions, units and publish cadence between the known-good and affected host. Then I compare collector or application configuration, actual network/IAM path and timestamp. If there is a new hostname dimension, the query needs to select that exact series or the publisher needs a deliberate aggregation design. I would fix the approved configuration and verify new datapoints before changing the alarm.

**Result to verify**

Both sources publish recent correct values; aggregate and per-host views reflect intended identities.

**Rollback boundary**

Restore previous publisher config or exact query if a rollout created incompatible metric identities.

**Follow-up — If list-metrics returns nothing right after a new metric is published, what would you do?**

Allow for metric discovery delay; query the exact known metric directly for recent datapoints.

**Prevent recurrence**

Versioned metric schema and dimension conventions, rollout checks and stale-series detection.

[Commands and interpretation](../cheatsheets/aws-observability.md#case-ao415)

*References:* P0 · Original scenario · [publishingMetrics](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/publishingMetrics.html) · [cloudwatch_concepts](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html) · [working_with_metrics](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/working_with_metrics.html) · [CloudWatch Agent Configuration File Details](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Agent-Configuration-File-Details.html) · [troubleshooting CloudWatch Agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/troubleshooting-CloudWatch-Agent.html) · [list metrics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/list-metrics.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html)

<a name="ao417"></a>
### 8. Monitoring shows normal aggregate across accounts, but one production account is silent. How do you check?

**Situation and task**

Central dashboard shows healthy fleet aggregate while a single account recently stopped reporting.

**Action**

I would first verify the monitoring account and intended source account linkage and Region. Then I compare a known source metric/log group with the central widget and check each source's sample freshness, permissions and telemetry selection. Aggregation can conceal a missing contributor. I would repair only that account's approved sharing or publishing setting and verify fresh telemetry before relying on overall status.

**Result to verify**

Fresh data from every required source account appears and a per-account freshness alarm detects a missing source.

**Rollback boundary**

Restore prior sharing configuration if it broadened access or hid another source; keep source-local monitoring active.

**Follow-up — Does a dashboard aggregate returning zero errors prove every source is connected?**

No; missing sources can be excluded or represented differently by expressions.

**Prevent recurrence**

Cross-account onboarding checks, explicit source identities, per-account coverage and least-privilege links.

[Commands and interpretation](../cheatsheets/aws-observability.md#case-ao417)

*References:* P0 · Original scenario · [CloudWatch Unified Cross Account](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Unified-Cross-Account.html) · [CloudWatch_Dashboards](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Dashboards.html) · [working_with_metrics](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/working_with_metrics.html) · [Working with log groups and streams](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Working-with-log-groups-and-streams.html) · [creating trail organization](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/creating-trail-organization.html) · [get dashboard](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-dashboard.html) · [list metrics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/list-metrics.html) · [describe log groups](https://docs.aws.amazon.com/cli/latest/reference/logs/describe-log-groups.html)

**Tricky questions**

<a name="ao502"></a>
### 9. Does an alarm in OK prove the application is healthy?

**Interview answer**

No. OK means the configured criterion is not in alarm according to the metric and evaluation policy. It does not prove that the metric is fresh or that every business request succeeds. I would check the signal's actual recent datapoints and separate user-path monitoring. An alarm configured to treat missing data as not breaching can stay clear for a reason unrelated to application health.

**Follow-up — What should complement a resource alarm?**

A real user-visible success/error/latency signal and telemetry freshness monitoring.

*References:* P1 · Documentation-based · [AlarmThatSendsEmail](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html) · [alarm evaluation](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarm-evaluation.html) · [alarms and missing data](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarms-and-missing-data.html)

<a name="ao503"></a>
### 10. Can CloudWatch collect guest free disk space without an agent on EC2?

**Interview answer**

The standard EC2/EBS service metrics do not normally expose guest filesystem free space. A supported agent or application/custom publisher is needed for that data. I would check that actual filesystem metrics are collected with the proper device or path dimensions and not assume volume I/O shows filesystem utilization.

**Follow-up — Can EBS size or IOPS prove disk is not full?**

No. Check filesystem metrics and guest evidence.

*References:* P1 · Documentation-based · [viewing_metrics_with_cloudwatch](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/viewing_metrics_with_cloudwatch.html) · [metrics collected by CloudWatch agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/metrics-collected-by-CloudWatch-agent.html)

<a name="ao504"></a>
### 11. If an SNS topic exists, does that prove CloudWatch emails will arrive?

**Interview answer**

No. The alarm must have actions enabled and the intended action configured, the SNS topic policy and any encryption configuration must permit delivery, and the email subscription must be confirmed. I would compare alarm action history, subscription state and actual receiver delivery. I would verify a controlled notification end to end, not just visually inspect the topic.

**Follow-up — Will a metric alarm usually send repeated SNS notifications every minute as long as ALARM persists?**

No; typical SNS alarm actions occur on state transitions, while some actions such as Auto Scaling behave differently.

*References:* P1 · Documentation-based · [sns getting started](https://docs.aws.amazon.com/sns/latest/dg/sns-getting-started.html) · [AlarmThatSendsEmail](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html) · [sns monitoring using cloudwatch](https://docs.aws.amazon.com/sns/latest/dg/sns-monitoring-using-cloudwatch.html) · [list subscriptions by topic](https://docs.aws.amazon.com/cli/latest/reference/sns/list-subscriptions-by-topic.html)

<a name="ao505"></a>
### 12. Does a metric query using Average always reveal a spike?

**Interview answer**

No. Averages can hide short spikes because values are aggregated over a period. I would examine maximum, smaller compatible time buckets and sample information, as well as the actual publishing cadence. If a data source only publishes one value every five minutes, a one-minute query can't reconstruct the values between samples.

**Follow-up — Will zooming the chart recover raw data that has aged beyond its resolution retention?**

No. CloudWatch rolls up retained data according to its storage-resolution rules.

*References:* P1 · Documentation-based · [Statistics definitions](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Statistics-definitions.html) · [cloudwatch_concepts](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html) · [API_GetMetricStatistics](https://docs.aws.amazon.com/AmazonCloudWatch/latest/APIReference/API_GetMetricStatistics.html)

<a name="ao506"></a>
### 13. Are CloudWatch metric names unique within a Region regardless of dimensions?

**Interview answer**

No. A metric series is identified by its namespace, metric name and dimension combination, in the relevant account and Region. A metric named CPUUtilization for one InstanceId is not the same series as another instance. Custom metrics published with additional dimensions may need exact matching; I use list-metrics or the source configuration to avoid querying the wrong series.

**Follow-up — Does CloudWatch automatically aggregate all custom dimensions?**

Not generally. Publish/query the intended aggregate or use supported math/query options.

*References:* P1 · Documentation-based · [cloudwatch_concepts](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html) · [working_with_metrics](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/working_with_metrics.html)

<a name="ao511"></a>
### 14. Can a health-check metric use zero and missing interchangeably?

**Interview answer**

No. Zero is an actual datapoint; missing means the service has no datapoint for that timestamp. For a heartbeat, zero or missing may have different operational meanings depending on how it is published. I would decide those meanings before creating an alarm and test cases for successful checks, real failures and collector loss.

**Follow-up — What if a rare error-only metric is missing because there are no errors?**

It can be legitimate, so use a separate freshness or request-volume signal to detect telemetry loss.

*References:* P1 · Documentation-based · [alarms and missing data](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarms-and-missing-data.html) · [cloudwatch_concepts](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html) · [alarm evaluation](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarm-evaluation.html)

<a name="ao513"></a>
### 15. Can CloudWatch alarms automatically fix every detected problem?

**Interview answer**

No. Alarms can trigger supported actions such as notifications, scaling or approved automation, but the action must match the failure and have guardrails. A high latency alarm might be caused by a slow shared database; simply adding compute could worsen it. I prefer automatic mitigation only for well-tested, bounded cases with verification and a recovery path.

**Follow-up — Why avoid unconditional reboot on an alarm?**

It may destroy useful evidence, interrupt traffic or create a loop without solving the root cause.

*References:* P1 · Documentation-based · [AlarmThatSendsEmail](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html) · [Create_Composite_Alarm](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Create_Composite_Alarm.html) · [sns getting started](https://docs.aws.amazon.com/sns/latest/dg/sns-getting-started.html) · [eb service event cloudtrail](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-service-event-cloudtrail.html)

<a name="topic-2"></a>
## 2. Logs and customer impact

**Scenarios**

<a name="ao403"></a>
### 16. A log group stopped receiving production logs. How would you investigate?

**Situation and task**

Production log flow apparently stopped after a deployment; local process may still serve users.

**Action**

I would confirm which log group, source streams, account, Region and UTC time are affected. I would check whether applications still write the expected logs, the collector's service status and permissions to read files, and whether its IAM identity and network can publish. If paths changed during deployment or credentials were removed, I restore the verified scoped configuration and retest one host before fleet-wide promotion.

**Result to verify**

New sanitized events from the intended source arrive with near-current event and ingestion times; service remains healthy.

**Rollback boundary**

Restore working agent config or log driver; don't delete log groups or rotate away evidence to start fresh.

**Follow-up — Can absence of recent CloudWatch Logs prove the app isn't running?**

No. Application may be running and collector or query scope may be broken.

**Prevent recurrence**

Collector heartbeat, path/config tests, retention and permission controls.

[Commands and interpretation](../cheatsheets/aws-observability.md#case-ao403)

*References:* P0 · Original scenario · [Working with log groups and streams](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Working-with-log-groups-and-streams.html) · [troubleshooting CloudWatch Agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/troubleshooting-CloudWatch-Agent.html) · [CloudWatch Agent Configuration File Details](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Agent-Configuration-File-Details.html) · [iam access control overview cwl](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/iam-access-control-overview-cwl.html) · [describe log streams](https://docs.aws.amazon.com/cli/latest/reference/logs/describe-log-streams.html) · [filter log events](https://docs.aws.amazon.com/cli/latest/reference/logs/filter-log-events.html) · [describe log groups](https://docs.aws.amazon.com/cli/latest/reference/logs/describe-log-groups.html)

<a name="ao404"></a>
### 17. An application logs ERROR but a metric filter alarm never triggers. What next?

**Situation and task**

An engineer sees errors in recent logs, but an error-count alarm remains OK.

**Action**

I would confirm the exact log group and structured error format, then inspect the filter pattern, metric transformation and dimensions. I would compare matching incoming events with the metric's actual recent datapoints and alarm evaluation window. If the pattern targets a different field or namespace, I fix that narrowly and test a safe representative event. I would avoid turning a broad string match into an alert for every irrelevant debug line.

**Result to verify**

Expected new matching events emit the intended metric, alarm transitions under controlled conditions, and false matches remain excluded.

**Rollback boundary**

Restore known-good pattern and alarm settings if noise rises; ensure alternate detection remains active.

**Follow-up — Will adding a filter now process an error logged yesterday?**

No. Use a historical query for old events; a metric filter applies to new incoming events.

**Prevent recurrence**

Versioned structured logging contract, filter test cases, independent freshness monitoring.

[Commands and interpretation](../cheatsheets/aws-observability.md#case-ao404)

*References:* P0 · Original scenario · [MonitoringLogData](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/MonitoringLogData.html) · [FilterAndPatternSyntax](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/FilterAndPatternSyntax.html) · [AlarmThatSendsEmail](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html) · [alarm evaluation](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarm-evaluation.html) · [describe metric filters](https://docs.aws.amazon.com/cli/latest/reference/logs/describe-metric-filters.html) · [filter log events](https://docs.aws.amazon.com/cli/latest/reference/logs/filter-log-events.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html) · [describe alarms](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/describe-alarms.html)

<a name="ao414"></a>
### 18. CloudWatch log costs suddenly increase while request volume is steady. What do you do?

**Situation and task**

Observability charges spike even though normal application request traffic appears stable.

**Action**

I would separate billing dimensions such as ingestion, stored bytes, query scans, subscriptions and custom metrics. Then compare relevant log group usage and recent deploy changes, checking for verbose log levels, retry loops, duplicated collection or expanded audit event scope. I would propose targeted noise reduction at source with the service owner while preserving security and incident-relevant records. I would not immediately reduce retention below an agreed compliance requirement.

**Result to verify**

Usage and cost trend toward expected levels while incident and audit monitoring continue to work.

**Rollback boundary**

Restore approved log level or collector config if change removes necessary evidence; avoid deleting existing records.

**Follow-up — Can describe-log-groups storedBytes alone identify most recent ingestion charges?**

No; it is storage metadata, not a complete billing or ingestion breakdown. Compare billing/usage metrics.

**Prevent recurrence**

Volume alarms, log-level review, cost allocation and sensitive-data redaction.

[Commands and interpretation](../cheatsheets/aws-observability.md#case-ao414)

*References:* P0 · Original scenario · [pricing](https://aws.amazon.com/cloudwatch/pricing/) · [Working with log groups and streams](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Working-with-log-groups-and-streams.html) · [Subscriptions](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Subscriptions.html) · [AnalyzingLogData](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/AnalyzingLogData.html) · [cloudwatch_concepts](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html) · [describe log groups](https://docs.aws.amazon.com/cli/latest/reference/logs/describe-log-groups.html) · [describe subscription filters](https://docs.aws.amazon.com/cli/latest/reference/logs/describe-subscription-filters.html) · [filter log events](https://docs.aws.amazon.com/cli/latest/reference/logs/filter-log-events.html)

<a name="ao416"></a>
### 19. A user reports API failure but EC2 CPU and checks are normal. How do you use AWS telemetry?

**Situation and task**

Application endpoint intermittently returns errors; infrastructure metrics are normal.

**Action**

I would use actual request counts, error rates and latency to identify an affected endpoint or time window. Then I search approved application logs for correlation identifiers and dependency timeouts, and inspect traces if instrumented. I compare recent application/runtime configuration and supported CloudTrail changes when relevant. If evidence points to a specific dependency or rollout, I mitigate that boundary under the incident plan rather than restart all healthy servers.

**Result to verify**

Representative user requests succeed and error/latency signals return to target; root cause and mitigation are recorded.

**Rollback boundary**

Restore the verified previous release or dependency route when compatible; avoid destructive reloads and preserve evidence.

**Follow-up — Can a healthy EC2 status check rule out database connection exhaustion?**

No; guest infrastructure and application dependency health are separate.

**Prevent recurrence**

Service-level monitoring, structured request IDs and dependency telemetry rather than relying on CPU alone.

[Commands and interpretation](../cheatsheets/aws-observability.md#case-ao416)

*References:* P0 · Original scenario · [WhatIsCloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html) · [CloudWatch Application Signals](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Application-Signals.html) · [WhatIsCloudWatchLogs](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/WhatIsCloudWatchLogs.html) · [AnalyzingLogData](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/AnalyzingLogData.html) · [CWL_QuerySyntax](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CWL_QuerySyntax.html) · [filter log events](https://docs.aws.amazon.com/cli/latest/reference/logs/filter-log-events.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html) · [get query results](https://docs.aws.amazon.com/cli/latest/reference/logs/get-query-results.html) · [E84](../research/INTERVIEW-EXPERIENCES.md#e84)

**Tricky questions**

<a name="ao512"></a>
### 20. Does a Logs Insights query that returned no rows prove no incident happened?

**Interview answer**

No. The query only examines selected log groups, time range, query criteria and events that were received and retained. I would first verify raw recent logs exist, check timestamps and field parsing, then narrow or broaden filters carefully. Missing application logs can itself be a clue, but no results are not proof that no requests failed.

**Follow-up — Could logs arrive late?**

Yes; compare event time and ingestion evidence when investigating delay.

*References:* P1 · Documentation-based · [AnalyzingLogData](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/AnalyzingLogData.html) · [CWL_QuerySyntax](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CWL_QuerySyntax.html) · [Working with log groups and streams](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Working-with-log-groups-and-streams.html)

<a name="ao514"></a>
### 21. Can you see the actual password or secret value used in CloudTrail?

**Interview answer**

Do not expect or attempt to recover secret values from audit logs. Services redact or omit sensitive request/response fields according to their event formats, and logs may still contain private metadata. I use event identity, timestamps, API actions and redacted resource context for investigation, never disclose credential-related content or query it casually.

**Follow-up — If a secret appears in logs accidentally, what should you do?**

Follow the authorized incident response process: restrict access, preserve evidence, rotate affected credentials as directed and prevent recurrence.

*References:* P1 · Documentation-based · [cloudtrail event reference record contents](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-record-contents.html) · [cloudtrail event reference user identity](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-user-identity.html) · [mask sensitive log data](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/mask-sensitive-log-data.html)

<a name="topic-3"></a>
## 3. Changes, audit evidence and security alerts

**Scenarios**

<a name="ao409"></a>
### 22. A service outage starts just after a security group change. How do you investigate safely?

**Situation and task**

CloudWatch shows customer failures shortly after an infrastructure configuration deployment.

**Action**

I would place the start of increased errors on a UTC timeline, then query CloudTrail supported management events for the relevant resource, account and Region. I inspect the action identity and whether it succeeded, compare actual network rules and the expected path, and validate the causal link with permitted probes. If the authorized change is confirmed as the issue I restore the known-good specific rule, not open networking broadly.

**Result to verify**

Real traffic, target health and latency recover while network security remains scoped; new change is recorded.

**Rollback boundary**

Revert only the harmful change under approval. If errors don't improve, stop and reconsider the hypothesis rather than widen access.

**Follow-up — Can an API call near the outage prove causation?**

No. Match resource, actual effect, plausible failure mechanism and independent telemetry.

**Prevent recurrence**

Infrastructure change review, targeted canary reachability tests and a correlated incident timeline.

[Commands and interpretation](../cheatsheets/aws-observability.md#case-ao409)

*References:* P0 · Original scenario · [view cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html) · [cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-events.html) · [cloudtrail event reference record contents](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-record-contents.html) · [cloudtrail event reference user identity](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-user-identity.html) · [WhatIsCloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html) · [lookup events](https://docs.aws.amazon.com/cli/latest/reference/cloudtrail/lookup-events.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html)

<a name="ao410"></a>
### 23. You suspect an EC2 instance was terminated unintentionally. How do you find out?

**Situation and task**

A production instance has disappeared or changed lifecycle state and ownership is unclear.

**Action**

I would confirm the intended account, Region, instance ID and time from the incident. Then I inspect relevant CloudTrail management events, including TerminateInstances or a related automation action, and check session identity, resource IDs and outcome. I would compare the Auto Scaling or deployment history rather than blame a user because an assumed role appears. Then I coordinate restoration of approved service capacity and preserve the evidence.

**Result to verify**

Service health is restored, audit evidence preserved, and actual actor/action path documented with uncertainty when needed.

**Rollback boundary**

Don't recreate or overwrite state blindly; restore compatible service capacity only from verified recovery points and configuration.

**Follow-up — Can CloudTrail always identify a human behind an assumed role?**

Not by role name alone. Correlate session information with trusted identity/change logs.

**Prevent recurrence**

Deletion guardrails, change tracking and an alert for relevant critical API actions.

[Commands and interpretation](../cheatsheets/aws-observability.md#case-ao410)

*References:* P0 · Original scenario · [view cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html) · [cloudtrail event reference user identity](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-user-identity.html) · [cloudtrail event reference record contents](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-record-contents.html) · [cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-events.html) · [lookup events](https://docs.aws.amazon.com/cli/latest/reference/cloudtrail/lookup-events.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)

<a name="ao411"></a>
### 24. An S3 object disappeared but CloudTrail Event history has no object delete. What next?

**Situation and task**

An object appears missing; default Event history contains no object-level DeleteObject event.

**Action**

I would check bucket, key, version and access path with the approved S3 owner, then determine whether the trail was configured to collect data events for that bucket at the time. Default event history is a management-event view, so no object delete there proves very little. If matching data events exist in the protected archive, use the authorized retrieval/query method. If no relevant collection existed, state the historical gap honestly and recover from an approved version or backup if available.

**Result to verify**

Expected object/version restored and access tested; event scope documented without inventing attribution.

**Rollback boundary**

Do not overwrite versions or delete evidence while recovering. Restore only a verified object/version under the data owner's procedure.

**Follow-up — Can enabling data events now recover last week's uncollected events?**

No. It can capture future supported activity, not reconstruct missing history.

**Prevent recurrence**

Enable scoped data-event logging where required; versioning and protected recovery processes.

[Commands and interpretation](../cheatsheets/aws-observability.md#case-ao411)

*References:* P0 · Original scenario · [logging data events with cloudtrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html) · [view cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html) · [cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-events.html) · [cloudtrail concepts](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-concepts.html) · [get event selectors](https://docs.aws.amazon.com/cli/latest/reference/cloudtrail/get-event-selectors.html) · [get trail status](https://docs.aws.amazon.com/cli/latest/reference/cloudtrail/get-trail-status.html)

<a name="ao412"></a>
### 25. CloudTrail stopped writing to the expected S3 archive. What do you investigate?

**Situation and task**

Audit archive appears to stop receiving new files; event history still shows recent management events.

**Action**

I would confirm the relevant trail and home Region, inspect IsLogging and delivery status, and verify the configured destination and event selectors. I would look for delivery errors related to bucket ownership/policy, KMS, or destination changes, using approved audit evidence. I would restore the specific intended permissions or trail configuration under change control. I would preserve existing logs and not recreate or disable the trail as a quick fix.

**Result to verify**

Recent new files arrive at intended destination, trail status recovers without delivery errors, and integrity/retention requirements are validated.

**Rollback boundary**

Revert the change that interrupted delivery; preserve the archive and keep an alternate audit mechanism if feasible.

**Follow-up — Does IsLogging=true prove the archive received every intended event?**

No. Check actual delivery, selectors, time scope and archive evidence.

**Prevent recurrence**

Trail delivery failure alerts, separate protected archive administration and policy drift review.

[Commands and interpretation](../cheatsheets/aws-observability.md#case-ao412)

*References:* P0 · Original scenario · [cloudtrail concepts](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-concepts.html) · [receive cloudtrail log files from multiple regions](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/receive-cloudtrail-log-files-from-multiple-regions.html) · [encrypting cloudtrail log files with aws kms](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/encrypting-cloudtrail-log-files-with-aws-kms.html) · [cloudtrail log file validation intro](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-log-file-validation-intro.html) · [describe trails](https://docs.aws.amazon.com/cli/latest/reference/cloudtrail/describe-trails.html) · [get trail status](https://docs.aws.amazon.com/cli/latest/reference/cloudtrail/get-trail-status.html) · [get event selectors](https://docs.aws.amazon.com/cli/latest/reference/cloudtrail/get-event-selectors.html)

<a name="ao413"></a>
### 26. An audit-based alert does not detect a selected IAM policy change. What do you inspect?

**Situation and task**

An approved IAM configuration change happened, but the expected security notification was missing.

**Action**

I would confirm whether the relevant supported management event exists in the correct account and Region, including service-specific handling of global events. Then I check trail delivery to CloudWatch Logs or the configured EventBridge path, the filter or event pattern, alarm action and destination. I would repair the first missing boundary and use a safely approved test event or known historical sample to verify pattern logic. I would not loosen unrelated IAM permissions.

**Result to verify**

Approved controlled signal reaches designated responder with correct metadata, and genuine unrelated events do not create unnecessary alerts.

**Rollback boundary**

Restore previous known-good alert filter/route if new logic introduces noise or silence; maintain audit collection.

**Follow-up — Why might a filter for an IAM event fail despite an active trail?**

Wrong Region/account, event type/pattern mismatch, delivery integration or action settings may block it.

**Prevent recurrence**

Test detection rules against realistic event schemas, document global-event context and monitor delivery.

[Commands and interpretation](../cheatsheets/aws-observability.md#case-ao413)

*References:* P0 · Original scenario · [monitor cloudtrail log files with cloudwatch logs](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/monitor-cloudtrail-log-files-with-cloudwatch-logs.html) · [eb service event cloudtrail](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-service-event-cloudtrail.html) · [cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-events.html) · [MonitoringLogData](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/MonitoringLogData.html) · [sns getting started](https://docs.aws.amazon.com/sns/latest/dg/sns-getting-started.html) · [lookup events](https://docs.aws.amazon.com/cli/latest/reference/cloudtrail/lookup-events.html) · [describe metric filters](https://docs.aws.amazon.com/cli/latest/reference/logs/describe-metric-filters.html) · [get trail status](https://docs.aws.amazon.com/cli/latest/reference/cloudtrail/get-trail-status.html) · [describe alarms](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/describe-alarms.html)

**Tricky questions**

<a name="ao501"></a>
### 27. Does an empty event history prove nothing changed?

**Interview answer**

No. CloudTrail event history is limited to supported management events in the selected Region and the last 90 days, subject to filters and permissions. A data event might not be collected in your trail, or the change could be in another account or service. I would verify all those boundaries before concluding the change did not happen. I would also examine delivery and selectors for the persistent audit trail.

**Follow-up — Can I find every object-level S3 delete without having collected data events?**

No. Event availability depends on the event class and configuration; don't invent missing evidence.

*References:* P1 · Documentation-based · [view cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html) · [cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-events.html) · [receive cloudtrail log files from multiple regions](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/receive-cloudtrail-log-files-from-multiple-regions.html) · [logging data events with cloudtrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html)

<a name="ao507"></a>
### 28. Does CloudWatch Logs retention control CloudTrail event history retention?

**Interview answer**

No. Log group retention determines how long the log events stored in that group are retained. CloudTrail event history has its own 90-day management-event window. A trail's S3 archive retention follows its destination controls. I would validate each retention policy independently rather than change one and assume all audit records follow it.

**Follow-up — Can deleting a CloudWatch log group delete the CloudTrail S3 archive?**

Not inherently; it may remove that log-group copy, but S3 trail log retention is managed separately.

*References:* P1 · Documentation-based · [Working with log groups and streams](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Working-with-log-groups-and-streams.html) · [view cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html) · [cloudtrail concepts](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-concepts.html)

<a name="ao508"></a>
### 29. Does CloudTrail prove every API call succeeded?

**Interview answer**

No. A record can describe a failed call, including error codes and messages when recorded. I would inspect the action, identity, parameters and error/response fields, then compare current resource state or additional evidence before claiming a change occurred. Similarly, some event fields can be absent or service-specific, so I don't assume absence has a universal meaning.

**Follow-up — Does an AccessDenied record prove someone compromised the account?**

No. It records a denied request; responsible investigation requires identity and activity context.

*References:* P1 · Documentation-based · [cloudtrail event reference record contents](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-record-contents.html) · [cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-events.html) · [cloudtrail event reference user identity](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-user-identity.html)

<a name="ao509"></a>
### 30. If CloudTrail delivered no S3 object data events, is it a CloudTrail outage?

**Interview answer**

Not necessarily. S3 object-level activity is data event collection, which is not enabled by default in trails. I would inspect the event selectors and scope, distinguish management events from object operations, and then check delivery status if the intended events were configured. If collection wasn't enabled at the time, we cannot simply reconstruct the missing audit history.

**Follow-up — Can a trail use selectors scoped to specific buckets or prefixes?**

Supported data event selectors allow resource filtering; verify documented resource type and configuration.

*References:* P1 · Documentation-based · [logging data events with cloudtrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html) · [logging management events with cloudtrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-management-events-with-cloudtrail.html) · [cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-events.html) · [cloudtrail concepts](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-concepts.html)

<a name="ao510"></a>
### 31. Does AWS Config provide the same information as CloudTrail?

**Interview answer**

No. CloudTrail focuses on supported events and API activity, while AWS Config focuses on resource configurations, history and compliance for supported resources and enabled recorders. I would use CloudTrail to investigate who or what made a supported change, and Config evidence or service state to see configuration evolution. Both require checking account, region and collection scope.

**Follow-up — Does CloudTrail show the full previous and new configuration of every resource?**

No. It records supported event fields; use configuration snapshots/history and change records when needed.

*References:* P1 · Documentation-based · [cloudtrail user guide](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html) · [cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-events.html) · [cloudtrail event reference record contents](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-record-contents.html) · [WhatIsConfig](https://docs.aws.amazon.com/config/latest/developerguide/WhatIsConfig.html)

## Labs

The offline fixture requires Python 3 only and makes no AWS calls. Run from the repository root:

```bash
python3 tools/check_aws_observability_fixtures.py
```

### Lab 1 · Compare alarm evaluation windows

Given complete, synthetic one-minute samples, identify whether three of five values at or above threshold breach. Then introduce a missing value and explain why zero, missing and historical re-evaluation are distinct.

**Hints and validation**

From repository root run `python3 tools/check_aws_observability_fixtures.py`. Fixture 1 checks four simple cases. It intentionally does not emulate CloudWatch's additional datapoint retrieval, missing-data policy or supported alarm evaluation modes. Use the alarm documentation to validate real behavior.



### Lab 2 · Find the first failed notification boundary

For five hypothetical incidents, determine whether missing telemetry, lack of threshold transition, disabled/missing action or a receiver delivery failure is the first observable boundary.

**Hints and validation**

Fixture 2 models five evidence chains. A valid full chain requires observation at the destination, not just a metric and state change.



### Lab 3 · Structured log filter exercise

Compare sample JSON event dictionaries where the structured level is ERROR versus text mentioning the word ERROR. Decide what a matched count would mean and how to distinguish no matching lines from no ingestion.

**Hints and validation**

Fixture 3 checks three simple cases with a local exact-field match. It is not an AWS Logs filter engine and an empty list is not proof of healthy telemetry. For an approved CloudWatch Logs metric filter, inspect the pattern syntax reference and use the service's supported preview/check facility.



### Lab 4 · Interpret audit events cautiously

Use a fictional audit event record and test a mismatched resource, mismatched action, explicit error and candidate successful request. State which additional evidence would establish actual user impact and causation.

**Hints and validation**

Fixture 4 checks four decision branches. The synthetic example intentionally does not represent actual CloudTrail resource/identity JSON structure; examine official record definitions before using a real audit event.



### Optional practical rehearsal (not executed)

In a separately authorized disposable AWS environment with explicit cost guardrails, publish a harmless custom metric, validate its identity and cadence, configure a test alarm and an authorized SNS test recipient, and verify the controlled alarm and recovery notification. Configure a test log group with appropriate retention and a structured metric filter; test nonmatching and matching events, then a period with no log delivery. Examine supported management event history for an authorized lab-only configuration change without touching production or other accounts. Creating metrics, alarms, logs, queries, SNS and audit archives can incur charges; clean up only lab-owned resources with explicit approval. No live testing was performed for this chapter.

[Home](../README.md) · [Concepts](aws-observability.md) · [Scenarios and tricky](aws-observability-scenarios-and-tricky.md) · [Debug](../cheatsheets/aws-observability.md)
