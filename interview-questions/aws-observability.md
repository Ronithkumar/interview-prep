# AWS CloudWatch and CloudTrail · 35 interview questions

<!-- expanded-subject: aws-observability -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/aws-observability.md) · [Scenarios and tricky](aws-observability-scenarios-and-tricky.md)

Think from the user-facing symptom to the actual metric and its freshness, then to application evidence, audit timing and safe mitigation. Explain a hypothetical diagnostic approach, never present it as personal experience that did not happen.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](aws-observability-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/aws-observability.md).
- [1. Metrics, host and application telemetry](#topic-1) · 11 questions · [Basic](#ao101) / [Intermediate](#ao201) / [Advanced](#ao307)
- [2. Alarm design, evaluation and incident notification](#topic-2) · 8 questions · [Basic](#ao105) / [Intermediate](#ao205) / [Advanced](#ao301)
- [3. Log collection, querying and retention](#topic-3) · 7 questions · [Basic](#ao104) / [Intermediate](#ao206) / [Advanced](#ao305)
- [4. API audit, event scope and governance](#topic-4) · 9 questions · [Basic](#ao107) / [Intermediate](#ao215) / [Advanced](#ao302)

<a name="topic-1"></a>
## 1. Metrics, host and application telemetry

**Basic**

<a name="basic"></a>
<a name="ao101"></a>
### 1. When do you use CloudWatch and CloudTrail?

**Interview answer**

CloudWatch helps me understand what is happening to the workload: latency, errors, resource usage and application logs. CloudTrail records supported AWS account activity, including who called an API and when. For example, when an application goes down I first check CloudWatch to establish impact and time, then look for related AWS configuration changes in CloudTrail. I correlate the timestamps, but I don't assume the latest change caused the incident without supporting evidence.

**Follow-up — Does CloudTrail collect every application's internal log?**

No. CloudTrail records supported AWS events; application telemetry is collected separately.

*References:* P0 · Original on a reported topic · [WhatIsCloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html) · [cloudtrail user guide](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html) · [cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-events.html) · [E83](../research/INTERVIEW-EXPERIENCES.md#e83)

<a name="ao102"></a>
### 2. What is a CloudWatch metric?

**Interview answer**

A metric is a time series of numerical measurements. CloudWatch groups metrics by namespace, metric name and dimensions, such as AWS/EC2, CPUUtilization and an InstanceId. I can view its values over a particular period and calculate statistics such as average or maximum. For a web service I might track request count, error rate and latency, because resource metrics alone do not tell me what a user experienced.

**Follow-up — Is a metric the same as an application log?**

No. A metric is an aggregated numeric signal; a log is an individual event or record.

*References:* P0 · Documentation-based · [cloudwatch_concepts](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html) · [working_with_metrics](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/working_with_metrics.html) · [Statistics definitions](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Statistics-definitions.html)

<a name="ao103"></a>
### 3. What are namespace, dimensions, statistic and period?

**Interview answer**

A namespace separates metrics from different services or custom publishers. Dimensions identify a specific time series, for example one EC2 instance. A period is the time bucket used for evaluation, and a statistic describes how samples within that bucket are summarized. A five-minute CPU average for one instance is different evidence from the maximum or the average across a fleet. I always verify these fields when a graph looks surprising.

**Follow-up — Can I query a different set of dimensions and expect the same custom metric?**

No. Each unique metric name and dimension combination identifies a distinct time series.

*References:* P0 · Documentation-based · [cloudwatch_concepts](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html) · [Statistics definitions](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Statistics-definitions.html)

<a name="ao106"></a>
### 4. What is a CloudWatch dashboard?

**Interview answer**

A dashboard brings related metrics and other supported widgets together so engineers can inspect a service quickly. For an API I would place request count, error rate, p95 latency, target health, instance capacity and relevant links together. That helps distinguish high demand from a failing dependency. A dashboard is for visibility; I still define meaningful alarms and test that someone receives them.

**Follow-up — Will creating a dashboard automatically publish missing metrics?**

No. The data must already be collected and the widget must query the correct time series.

*References:* P0 · Original on a reported topic · [CloudWatch_Dashboards](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Dashboards.html) · [working_with_metrics](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/working_with_metrics.html) · [cloudwatch_concepts](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html) · [E85](../research/INTERVIEW-EXPERIENCES.md#e85)

**Intermediate**

<a name="intermediate"></a>
<a name="ao201"></a>
### 5. Why is memory absent from my EC2 dashboard?

**Interview answer**

The usual EC2 metrics come from the infrastructure layer and do not normally include guest operating-system memory or filesystem utilization. I would install or configure the CloudWatch agent through an approved process to publish those guest metrics, then check whether the agent is running, its IAM role and network access, and the exact metric namespace and dimensions. A dashboard pointing at AWS/EC2 will not automatically show a metric published under CWAgent.

**Follow-up — Does EBS VolumeReadOps tell me how full a filesystem is?**

No. EBS I/O metrics measure volume activity; filesystem utilization requires guest/application telemetry.

*References:* P1 · Documentation-based · [viewing_metrics_with_cloudwatch](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/viewing_metrics_with_cloudwatch.html) · [metrics collected by CloudWatch agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/metrics-collected-by-CloudWatch-agent.html) · [Install CloudWatch Agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Install-CloudWatch-Agent.html) · [CloudWatch Agent Configuration File Details](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Agent-Configuration-File-Details.html)

<a name="ao202"></a>
### 6. How would you select CloudWatch metrics for an EC2-hosted API?

**Interview answer**

I would start with service-level outcomes: request volume, errors and latency. Then I add resource saturation such as EC2 CPU, guest memory and disk utilization, and health checks for underlying infrastructure. I also collect application logs and possibly traces to explain behavior. If users report slow quotes while CPU is low, that tells me to check application and dependency timings rather than scale CPU immediately.

**Follow-up — Why not monitor only CPU?**

CPU can be low while I/O, locks, database calls or network dependencies are slow.

*References:* P1 · Original on a reported topic · [viewing_metrics_with_cloudwatch](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/viewing_metrics_with_cloudwatch.html) · [metrics collected by CloudWatch agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/metrics-collected-by-CloudWatch-agent.html) · [WhatIsCloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html) · [cloudwatch_concepts](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html) · [CloudWatch Application Signals](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Application-Signals.html) · [E84](../research/INTERVIEW-EXPERIENCES.md#e84)

<a name="ao203"></a>
### 7. What is the difference between basic, detailed and high-resolution monitoring?

**Interview answer**

For many EC2 metrics, basic monitoring reports at five-minute periods and detailed monitoring at one-minute periods; some service metrics have their own cadence. Custom CloudWatch metrics can use standard one-minute resolution or high-resolution data where configured. I choose the cadence based on detection needs and cost. For a short-lived traffic spike, a five-minute average can hide a problem that a finer measurement exposes.

**Follow-up — Does setting an alarm to a one-minute period make missing high-frequency metrics appear?**

No. The metric must actually be published at a compatible cadence.

*References:* P1 · Documentation-based · [viewing_metrics_with_cloudwatch](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/viewing_metrics_with_cloudwatch.html) · [cloudwatch_concepts](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html) · [publishingMetrics](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/publishingMetrics.html) · [pricing](https://aws.amazon.com/cloudwatch/pricing/)

<a name="ao204"></a>
### 8. When would you use Average, Maximum, Sum or p95?

**Interview answer**

I use average for typical values, maximum for peak behavior, sum for count-like measurements over a time window, and p95 latency to see how slow a meaningful tail of requests is. I would check units and metric meaning first; a sum of CPU percentages is usually not a useful utilization signal. I also check sample counts because percentile measurements can be misleading when traffic is very low.

**Follow-up — Can I calculate global p95 by averaging each instance's p95?**

No; percentiles generally require the underlying distribution or an appropriate aggregated percentile source.

*References:* P1 · Documentation-based · [Statistics definitions](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Statistics-definitions.html) · [cloudwatch_concepts](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html) · [API_GetMetricStatistics](https://docs.aws.amazon.com/AmazonCloudWatch/latest/APIReference/API_GetMetricStatistics.html)

<a name="ao210"></a>
### 9. What are common ways to monitor application latency and errors in AWS?

**Interview answer**

I use request metrics and service logs to measure errors, throughput and latency, with tracing or Application Signals where supported to identify slow dependencies. A Synthetics canary can make controlled checks of an approved endpoint, while RUM measures real browser-side experience when instrumented. I combine user-visible signals with backend telemetry so we can see a failure even when a single host still looks healthy.

**Follow-up — Does a synthetic health check prove the whole business flow works?**

No. The check only covers the behavior it actually exercises.

*References:* P1 · Documentation-based · [CloudWatch Application Signals](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Application-Signals.html) · [CloudWatch_Synthetics_Canaries](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Synthetics_Canaries.html) · [CloudWatch RUM](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-RUM.html) · [WhatIsCloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html)

<a name="ao211"></a>
### 10. How do you collect CPU, memory, disk and application logs with the CloudWatch agent?

**Interview answer**

For approved EC2 hosts I configure the agent to collect only the required operating-system metrics and log file paths, then publish them into the agreed namespace and log groups. The agent needs the appropriate instance role and reachable AWS endpoints. I use managed configuration or infrastructure automation to keep hosts consistent, validate the configuration on a test instance and check a recent datapoint or log event. Agent install success alone does not prove delivery.

**Follow-up — What if the agent is running but logs are absent?**

Check file path, permissions, actual writes, agent errors, log group and network/IAM access.

*References:* P1 · Documentation-based · [Install CloudWatch Agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Install-CloudWatch-Agent.html) · [CloudWatch Agent Configuration File Details](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Agent-Configuration-File-Details.html) · [metrics collected by CloudWatch agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/metrics-collected-by-CloudWatch-agent.html) · [prerequisites](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/prerequisites.html) · [troubleshooting CloudWatch Agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/troubleshooting-CloudWatch-Agent.html)

**Advanced**

<a name="ao307"></a>
### 11. How do you monitor a container workload using AWS telemetry?

**Interview answer**

For ECS or EKS I would first check the supported Container Insights collection and application logging configuration for that compute mode. I want desired versus running or ready capacity, task or Pod failures, resource pressure and request-level symptoms. Then I correlate container logs and runtime events to find failures such as restarts or initialization errors. Prometheus or tracing may provide additional evidence, but I avoid assuming one enabled integration captures every workload metric.

**Follow-up — Does enabling Container Insights automatically replace all application instrumentation?**

No. Business-level success, traces and log quality still need explicit collection.

*References:* P1 · Documentation-based · [ContainerInsights](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/ContainerInsights.html) · [CloudWatch Application Signals](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Application-Signals.html) · [WhatIsCloudWatchLogs](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/WhatIsCloudWatchLogs.html) · [WhatIsCloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html)

<a name="topic-2"></a>
## 2. Alarm design, evaluation and incident notification

**Basic**

<a name="ao105"></a>
### 12. What is a CloudWatch alarm?

**Interview answer**

A CloudWatch alarm evaluates a metric or supported expression against a threshold or another configured rule over time. It transitions among states such as OK, ALARM and INSUFFICIENT_DATA and can invoke configured actions, including notifying an SNS topic. I would use it for sustained customer errors or resource exhaustion, not every individual log line. Its usefulness depends on the measurement, evaluation and validated delivery path.

**Follow-up — Does receiving an alert mean we know the root cause?**

No. It tells us the configured condition was met; investigation still requires context.

*References:* P0 · Documentation-based · [AlarmThatSendsEmail](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html) · [alarm evaluation](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarm-evaluation.html) · [sns getting started](https://docs.aws.amazon.com/sns/latest/dg/sns-getting-started.html)

<a name="ao108"></a>
### 13. What is SNS and why use it with CloudWatch or CloudTrail?

**Interview answer**

SNS is a publish-and-subscribe messaging service. CloudWatch can send an alarm action to an SNS topic, and subscribed destinations receive the configured notifications. CloudTrail records AWS events but doesn't replace the notification channel. For example, I can detect selected audit events with an appropriate filter or EventBridge rule and route alerts to a designated response team. I verify the subscription and receiver rather than assume recording creates an alert.

**Follow-up — Does CloudTrail itself guarantee an email on every API call?**

No. Configure and test an appropriate event detection and notification workflow.

*References:* P0 · Original on a reported topic · [sns getting started](https://docs.aws.amazon.com/sns/latest/dg/sns-getting-started.html) · [AlarmThatSendsEmail](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html) · [monitor cloudtrail log files with cloudwatch logs](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/monitor-cloudtrail-log-files-with-cloudwatch-logs.html) · [eb service event cloudtrail](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-service-event-cloudtrail.html) · [E83](../research/INTERVIEW-EXPERIENCES.md#e83)

**Intermediate**

<a name="ao205"></a>
### 14. How do alarm period and evaluation periods work?

**Interview answer**

The period sets each metric evaluation time bucket. EvaluationPeriods defines how many recent periods the alarm considers, and DatapointsToAlarm is the number of breaching datapoints needed, often called M out of N. For example, 3 out of 5 one-minute periods can tolerate two nonbreaching observations while catching sustained faults. I would choose values based on actual signal cadence and the time we must detect user impact.

**Follow-up — Must the M breaches be consecutive?**

Not for a normal M-out-of-N evaluation; they must satisfy the alarm's configured evaluation window and missing-data rules.

*References:* P1 · Documentation-based · [alarm evaluation](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarm-evaluation.html) · [AlarmThatSendsEmail](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html)

<a name="ao212"></a>
### 15. What is CloudWatch metric math used for?

**Interview answer**

Metric math calculates a derived time series from existing metrics, such as error rate equals errors divided by total requests. I prefer an error percentage over absolute error count when traffic changes significantly. I would choose aligned dimensions and periods, decide what zero traffic means and test the expression on historical windows. A formula can be technically valid and still mislead if the inputs do not represent the same workload.

**Follow-up — How should you handle a period with zero requests?**

Make its meaning explicit; avoid interpreting an undefined rate as healthy service without a separate traffic or freshness signal.

*References:* P1 · Documentation-based · [using metric math](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/using-metric-math.html) · [cloudwatch_concepts](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html) · [AlarmThatSendsEmail](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html)

<a name="ao213"></a>
### 16. What is a composite alarm and when does it help?

**Interview answer**

A composite alarm combines states of other alarms with logical rules so the team can receive a useful higher-level notification rather than many alerts for the same symptom. For example I might page on high error rate together with another service-health condition while keeping individual metrics visible. I would choose conditions that don't hide real user impact and check supported composite action types and dependencies before using one.

**Follow-up — Can a composite alarm create missing source metrics?**

No. It combines alarm state; the underlying telemetry and evaluation still need to work.

*References:* P1 · Documentation-based · [Create_Composite_Alarm](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Create_Composite_Alarm.html) · [AlarmThatSendsEmail](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html)

<a name="ao214"></a>
### 17. What is CloudWatch anomaly detection?

**Interview answer**

Anomaly detection builds an expected range from the metric's historical behavior, which can be useful when demand varies by hour or day. An alarm can evaluate whether recent values fall outside that range. I would use it when a fixed threshold is too noisy or misses unusual changes, but keep clear thresholds for hard limits and user SLOs. During a new deployment or seasonality shift I would review whether the learned baseline still represents normal behavior.

**Follow-up — Can anomaly detection guarantee it catches an outage?**

No. It detects deviations from a learned pattern, not every user-impact condition.

*References:* P1 · Documentation-based · [CloudWatch_Anomaly_Detection](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Anomaly_Detection.html) · [AlarmThatSendsEmail](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html)

**Advanced**

<a name="advanced"></a>
<a name="ao301"></a>
### 18. How do you handle missing data?

**Interview answer**

Missing does not always mean zero or healthy. A regularly published heartbeat going silent is an important failure signal, while a sparse error-only metric may legitimately have no datapoint. For a metric alarm I choose the missing-data treatment based on what silence means: breaching, notBreaching, ignore or missing, plus the actual service's documented behavior. I also test the evaluation window and add telemetry freshness monitoring so an outage cannot disappear because the collector stopped publishing.

**Follow-up — Is setting notBreaching always safe for missing telemetry?**

No. It can hide a broken heartbeat or collector. Choose policy per signal.

*References:* P1 · Documentation-based · [AlarmThatSendsEmail](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html) · [alarm evaluation](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarm-evaluation.html) · [alarms and missing data](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarms-and-missing-data.html) · [cloudwatch_concepts](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html)

<a name="ao306"></a>
### 19. How do you choose actionable alarms and avoid alert fatigue?

**Interview answer**

I would page on symptoms that require timely action, such as sustained user error or latency, and use supporting resource alerts to guide diagnosis. I set meaningful thresholds and time windows, consider M-out-of-N for noise, and group related alarms when appropriate. Each alert should have an owner, clear next steps and tested delivery. I periodically compare alerts with incidents so silent failures and noisy alerts are corrected.

**Follow-up — Why not page whenever CPU hits 80% once?**

It may be expected transient load with no user impact; measure sustained risk and choose thresholds accordingly.

*References:* P1 · Original on a reported topic · [AlarmThatSendsEmail](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html) · [alarm evaluation](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarm-evaluation.html) · [Create_Composite_Alarm](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Create_Composite_Alarm.html) · [using metric math](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/using-metric-math.html) · [CloudWatch_Anomaly_Detection](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Anomaly_Detection.html) · [E84](../research/INTERVIEW-EXPERIENCES.md#e84)

<a name="topic-3"></a>
## 3. Log collection, querying and retention

**Basic**

<a name="ao104"></a>
### 20. What is the difference between CloudWatch Logs log groups and streams?

**Interview answer**

A log group organizes related logs and defines settings like retention and access. A log stream represents a sequence of events often associated with a particular source, such as an EC2 host or application instance. I would create separate logical groups for a service and environment, keeping source streams identifiable. This helps isolate production events, apply retention and search related sources consistently.

**Follow-up — Do log groups automatically collect host files?**

No. A supported publisher, agent or service integration must send log events.

*References:* P0 · Documentation-based · [WhatIsCloudWatchLogs](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/WhatIsCloudWatchLogs.html) · [Working with log groups and streams](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Working-with-log-groups-and-streams.html)

**Intermediate**

<a name="ao206"></a>
### 21. How do you create a useful metric from application logs?

**Interview answer**

If an application writes structured errors, I can configure a CloudWatch Logs metric filter that matches a meaningful pattern and emits a numeric metric, then define an alarm for sustained error volume or rate. I would test the pattern using representative events and ensure the log group receives the relevant environment's events. I would prefer a structured level or error code to a broad word like 'ERROR', which could match unrelated text.

**Follow-up — Do metric filters reprocess all historical stored logs?**

No. They apply to incoming matching events after creation; use Logs Insights for historical investigation. A default zero only covers periods where logs are ingested but no match is found; it does not manufacture data when no logs arrive.

*References:* P1 · Documentation-based · [MonitoringLogData](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/MonitoringLogData.html) · [FilterAndPatternSyntax](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/FilterAndPatternSyntax.html) · [Working with log groups and streams](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Working-with-log-groups-and-streams.html) · [AlarmThatSendsEmail](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html)

<a name="ao207"></a>
### 22. How do Logs Insights and metric filters differ?

**Interview answer**

Logs Insights is for searching and analyzing stored log events, for example grouping 5xx responses by endpoint over the last 15 minutes. A metric filter turns newly received matching log events into a metric for ongoing monitoring. I use Insights when investigating a new symptom and a metric/filter when the team has agreed an ongoing signal matters. I also limit the query time range and group selection because scanned data costs money.

**Follow-up — Does viewing a query create an alarm?**

No. An alarm requires a separate configured metric or supported log-alarm mechanism.

*References:* P1 · Documentation-based · [AnalyzingLogData](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/AnalyzingLogData.html) · [CWL_QuerySyntax](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CWL_QuerySyntax.html) · [MonitoringLogData](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/MonitoringLogData.html) · [pricing](https://aws.amazon.com/cloudwatch/pricing/) · [alarm log](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarm-log.html)

<a name="ao208"></a>
### 23. How do you manage log retention and cost?

**Interview answer**

I would set retention based on incident investigation, compliance and business requirements instead of keeping every application log indefinitely. In CloudWatch Logs log groups can retain logs indefinitely unless a retention setting is configured. I would filter sensitive or low-value noisy records at source, keep appropriate archive copies where required and use narrow query windows. I would never shorten production retention without the owners approving the loss implications.

**Follow-up — Does reducing retention immediately free all storage?**

Expired events are marked for deletion and physical deletion may take time; verify the documented retention behavior.

*References:* P1 · Original on a reported topic · [Working with log groups and streams](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Working-with-log-groups-and-streams.html) · [pricing](https://aws.amazon.com/cloudwatch/pricing/) · [S3Export](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/S3Export.html) · [E83](../research/INTERVIEW-EXPERIENCES.md#e83)

<a name="ao209"></a>
### 24. How do log subscription filters work?

**Interview answer**

A subscription filter streams matching newly ingested log events to a supported destination for near-real-time processing, such as a Lambda function, Kinesis or Firehose, depending on configuration. I would use it for a centralized processing workflow rather than running repeated historical searches. I would make the destination permission and throughput explicit, watch delivery errors and avoid forwarding sensitive content or creating a self-referential logging loop.

**Follow-up — Does subscription replay older logs automatically?**

No. It processes newly received events under the configured subscription; historical export or query is separate.

*References:* P1 · Documentation-based · [Subscriptions](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Subscriptions.html) · [MonitoringLogData](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/MonitoringLogData.html) · [iam access control overview cwl](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/iam-access-control-overview-cwl.html)

<a name="ao219"></a>
### 25. How do you choose a log query, metric-filter alarm or scheduled log alarm?

**Interview answer**

I choose by detection need. Logs Insights is for investigating stored records. A metric filter continuously converts matching incoming events into a metric, which is useful for repeated threshold monitoring. A supported log alarm can evaluate a scheduled Logs Insights query for more complex log-based conditions. I would confirm the feature and permissions in the account, use focused queries, estimate cost and test sparse results versus missing telemetry.

**Follow-up — Can a scheduled log alarm scan every log group with no cost or privacy impact?**

No. Bound the query and use a scoped role; log scanning and alert configuration can incur charges and expose sensitive data.

*References:* P1 · Documentation-based · [AnalyzingLogData](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/AnalyzingLogData.html) · [MonitoringLogData](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/MonitoringLogData.html) · [alarm log](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarm-log.html) · [alarm data queries](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarm-data-queries.html)

**Advanced**

<a name="ao305"></a>
### 26. How do you reduce observability costs without losing useful monitoring?

**Interview answer**

I measure which usage drives cost: custom metric cardinality, high-resolution datapoints, alarm count, log ingestion and retention, scanned data, subscriptions and additional audit event volume. I would reduce unnecessary dimensions, noisy log volume and wide queries, and set retention with compliance approval. I would preserve the signals that detect user impact and protected audit evidence. Costs depend on service, account, region and usage, not just how many dashboards exist.

**Follow-up — Is deleting old audit logs a cost-saving default?**

No. Retention, compliance and recovery requirements must be explicit and approved.

*References:* P1 · Documentation-based · [pricing](https://aws.amazon.com/cloudwatch/pricing/) · [pricing](https://aws.amazon.com/cloudtrail/pricing/) · [cloudwatch_concepts](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html) · [Working with log groups and streams](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Working-with-log-groups-and-streams.html) · [Subscriptions](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Subscriptions.html)

<a name="topic-4"></a>
## 4. API audit, event scope and governance

**Basic**

<a name="ao107"></a>
### 27. What is CloudTrail event history?

**Interview answer**

Event history provides a searchable record of supported management events for the last 90 days in the selected AWS Region. It's useful when I need to investigate an unexpected security group change or EC2 operation. For longer retention and additional event types I would configure a trail or supported data store according to audit needs. Event history is not a permanent archive or a complete record of all application activity.

**Follow-up — Does event history show S3 GetObject calls by default?**

No. Those are data events; configure appropriate additional collection if required.

*References:* P0 · Original on a reported topic · [view cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html) · [cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-events.html) · [cloudtrail concepts](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-concepts.html) · [E83](../research/INTERVIEW-EXPERIENCES.md#e83)

**Intermediate**

<a name="ao215"></a>
### 28. How are CloudTrail management, data, network activity and Insights events different?

**Interview answer**

Management events describe control-plane activity, such as modifying an EC2 security group or role. Data events describe supported resource-level operations, such as S3 GetObject or Lambda Invoke, when configured. Network activity events capture supported API activity through VPC endpoints under applicable settings, and Insights detects specific unusual API patterns. I would define which events the audit objective requires and confirm the selector and costs, since trails do not collect every event class by default.

**Follow-up — Which one appears in default event history?**

Supported management events within the last 90 days in the selected Region.

*References:* P1 · Documentation-based · [cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-events.html) · [logging management events with cloudtrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-management-events-with-cloudtrail.html) · [logging data events with cloudtrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html) · [logging network events with cloudtrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-network-events-with-cloudtrail.html) · [logging insights events with cloudtrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-insights-events-with-cloudtrail.html)

<a name="ao216"></a>
### 29. What is the difference between CloudTrail event history and a trail?

**Interview answer**

Event history is the quick regional 90-day view of management activity. A trail collects configured events and delivers log files to an S3 destination, with optional integration into CloudWatch Logs. A multi-Region trail is useful when activity can occur in multiple Regions, and retention depends on the destination and its policy. I would verify that logging is enabled, delivery succeeds and the event selectors meet audit requirements.

**Follow-up — Can I create a trail today and assume it delivers last year's events?**

No. Configure an archive before those events occur; history has a limited window.

*References:* P1 · Documentation-based · [view cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html) · [cloudtrail concepts](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-concepts.html) · [receive cloudtrail log files from multiple regions](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/receive-cloudtrail-log-files-from-multiple-regions.html) · [cloudtrail user guide](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html)

<a name="ao217"></a>
### 30. How do you read who performed an AWS action in CloudTrail?

**Interview answer**

I check eventTime, eventName, eventSource, AWS Region, affected resources or request parameters and userIdentity. For an assumed role, I examine the role session and session issuer rather than treating the role name as a person's name. I check errorCode and relevant response information to determine whether the API succeeded. I correlate with approved deployments, identity logs and request IDs before attributing a real person or intent.

**Follow-up — Does sourceIPAddress identify a person with certainty?**

No; proxies, service calls, shared networks and role sessions can make it insufficient by itself.

*References:* P1 · Documentation-based · [cloudtrail event reference record contents](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-record-contents.html) · [cloudtrail event reference user identity](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-user-identity.html) · [cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-events.html) · [view cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html)

<a name="ao218"></a>
### 31. How do you alert on an unexpected AWS configuration change?

**Interview answer**

CloudTrail records supported AWS API activity. For a selected event like a security group rule change, I can route it through an approved EventBridge rule or CloudTrail-to-CloudWatch Logs workflow with a matching filter. Then I deliver a notification to the responsible team and include the resource, timestamp and action needed. I would test a safe authorized example and avoid automatically reverting arbitrary changes because some are legitimate.

**Follow-up — Should you alert on all management API calls?**

Usually no. Match relevant change types and risk context; keep broad audit logging separately.

*References:* P1 · Documentation-based · [monitor cloudtrail log files with cloudwatch logs](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/monitor-cloudtrail-log-files-with-cloudwatch-logs.html) · [eb service event cloudtrail](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-service-event-cloudtrail.html) · [sns getting started](https://docs.aws.amazon.com/sns/latest/dg/sns-getting-started.html) · [MonitoringLogData](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/MonitoringLogData.html) · [cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-events.html)

<a name="ao220"></a>
### 32. How does CloudTrail Lake differ from a trail?

**Interview answer**

A trail delivers selected CloudTrail events to an S3 destination and can optionally integrate with CloudWatch Logs. CloudTrail Lake provides event data stores and SQL-based querying for existing eligible customers. AWS documentation says Lake is no longer open to new customers starting May 31, 2026, so I would verify account eligibility before proposing it. For new designs I would retain audit events in a protected trail destination and use approved query tooling appropriate to the requirements.

**Follow-up — Does creating an event data store produce events that were never recorded?**

No. Historical recovery depends on existing records and supported import mechanisms; missing source events cannot be inferred.

*References:* P1 · Documentation-based · [cloudtrail concepts](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-concepts.html) · [cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-events.html) · [view cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html) · [cloudtrail lake](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-lake.html)

**Advanced**

<a name="ao302"></a>
### 33. How would you correlate CloudWatch telemetry with an AWS configuration change?

**Interview answer**

First establish user impact from CloudWatch error, latency and traffic data and note the UTC time window. Then I find relevant CloudTrail management events in the right account and Region, compare resource identifiers and inspect the changed configuration. A nearby timestamp is a hypothesis, not proof; I look for a plausible failure mechanism and verify it against logs and health checks. If a change is confirmed as harmful, I use its approved rollback path.

**Follow-up — Can CloudTrail tell exactly how long an application request took?**

Not normally. Application request latency belongs to application telemetry or supported service metrics.

*References:* P1 · Original on a reported topic · [view cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html) · [cloudtrail event reference record contents](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-record-contents.html) · [cloudtrail event reference user identity](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-user-identity.html) · [WhatIsCloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html) · [working_with_metrics](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/working_with_metrics.html) · [E86](../research/INTERVIEW-EXPERIENCES.md#e86)

<a name="ao303"></a>
### 34. How do you establish centralized monitoring across AWS accounts?

**Interview answer**

I would separate a monitoring account from workload accounts and use supported cross-account observability links to access the relevant telemetry within its documented scope. For audit I would configure appropriate organization or multi-account trails and a protected centralized S3 destination. I would keep read access scoped so monitoring users do not gain production modification rights. I verify one source account's metrics, logs and audit events reach the intended destination.

**Follow-up — Does cross-account dashboards automatically make a centralized CloudTrail archive?**

No. Observability sharing and audit delivery/retention are separate configurations.

*References:* P1 · Documentation-based · [CloudWatch Unified Cross Account](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Unified-Cross-Account.html) · [CloudWatch_Dashboards](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Dashboards.html) · [creating trail organization](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/creating-trail-organization.html) · [receive cloudtrail log files from multiple regions](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/receive-cloudtrail-log-files-from-multiple-regions.html) · [monitor cloudtrail log files with cloudwatch logs](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/monitor-cloudtrail-log-files-with-cloudwatch-logs.html)

<a name="ao304"></a>
### 35. How do you protect CloudWatch logs and CloudTrail evidence?

**Interview answer**

I use least-privilege access to logs, configured retention, encryption and sensitive-data protection when supported. CloudTrail log delivery should go to a protected archive with controlled bucket and KMS access and log-file integrity validation when required. I avoid putting secrets in logs in the first place and audit access to sensitive records. During an incident I preserve evidence and never delete the source logs as a quick fix.

**Follow-up — Does enabling CloudTrail integrity validation automatically block deletion?**

No. It supports integrity verification; separate storage protections and access controls matter.

*References:* P1 · Documentation-based · [encrypt log data kms](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/encrypt-log-data-kms.html) · [mask sensitive log data](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/mask-sensitive-log-data.html) · [iam access control overview cwl](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/iam-access-control-overview-cwl.html) · [encrypting cloudtrail log files with aws kms](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/encrypting-cloudtrail-log-files-with-aws-kms.html) · [cloudtrail log file validation intro](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-log-file-validation-intro.html) · [creating trail organization](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/creating-trail-organization.html)

## Quick revision

- [When do you use CloudWatch and CloudTrail?](#ao101) · [Why is memory absent from my EC2 dashboard?](#ao201) · [How do you monitor a container workload using AWS telemetry?](#ao307)
- [What is a CloudWatch alarm?](#ao105) · [How do alarm period and evaluation periods work?](#ao205) · [How do you handle missing data?](#ao301)
- [What is the difference between CloudWatch Logs log groups and streams?](#ao104) · [How do you create a useful metric from application logs?](#ao206) · [How do you reduce observability costs without losing useful monitoring?](#ao305)
- [What is CloudTrail event history?](#ao107) · [How are CloudTrail management, data, network activity and Insights events different?](#ao215) · [How would you correlate CloudWatch telemetry with an AWS configuration change?](#ao302)

## References

Official technical references reviewed in this chapter.

- [WhatIsCloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html)
- [cloudwatch_concepts](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html)
- [working_with_metrics](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/working_with_metrics.html)
- [publishingMetrics](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/publishingMetrics.html)
- [API_GetMetricData](https://docs.aws.amazon.com/AmazonCloudWatch/latest/APIReference/API_GetMetricData.html)
- [Statistics definitions](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Statistics-definitions.html)
- [AlarmThatSendsEmail](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html)
- [alarm evaluation](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarm-evaluation.html)
- [Create_Composite_Alarm](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Create_Composite_Alarm.html)
- [using metric math](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/using-metric-math.html)
- [CloudWatch_Anomaly_Detection](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Anomaly_Detection.html)
- [CloudWatch_Dashboards](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Dashboards.html)
- [Install CloudWatch Agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Install-CloudWatch-Agent.html)
- [metrics collected by CloudWatch agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/metrics-collected-by-CloudWatch-agent.html)
- [CloudWatch Agent Configuration File Details](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Agent-Configuration-File-Details.html)
- [prerequisites](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/prerequisites.html)
- [troubleshooting CloudWatch Agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/troubleshooting-CloudWatch-Agent.html)
- [viewing_metrics_with_cloudwatch](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/viewing_metrics_with_cloudwatch.html)
- [WhatIsCloudWatchLogs](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/WhatIsCloudWatchLogs.html)
- [Working with log groups and streams](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Working-with-log-groups-and-streams.html)
- [MonitoringLogData](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/MonitoringLogData.html)
- [FilterAndPatternSyntax](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/FilterAndPatternSyntax.html)
- [AnalyzingLogData](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/AnalyzingLogData.html)
- [CWL_QuerySyntax](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CWL_QuerySyntax.html)
- [CWL_QuerySyntax operations functions](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CWL_QuerySyntax-operations-functions.html)
- [Subscriptions](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Subscriptions.html)
- [encrypt log data kms](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/encrypt-log-data-kms.html)
- [mask sensitive log data](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/mask-sensitive-log-data.html)
- [S3Export](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/S3Export.html)
- [iam access control overview cwl](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/iam-access-control-overview-cwl.html)
- [ContainerInsights](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/ContainerInsights.html)
- [CloudWatch_Synthetics_Canaries](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Synthetics_Canaries.html)
- [CloudWatch RUM](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-RUM.html)
- [CloudWatch Unified Cross Account](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Unified-Cross-Account.html)
- [pricing](https://aws.amazon.com/cloudwatch/pricing/)
- [cloudtrail user guide](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html)
- [cloudtrail concepts](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-concepts.html)
- [cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-events.html)
- [view cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html)
- [cloudtrail event reference record contents](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-record-contents.html)
- [cloudtrail event reference user identity](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-user-identity.html)
- [logging management events with cloudtrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-management-events-with-cloudtrail.html)
- [logging data events with cloudtrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html)
- [logging network events with cloudtrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-network-events-with-cloudtrail.html)
- [logging insights events with cloudtrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-insights-events-with-cloudtrail.html)
- [creating trail organization](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/creating-trail-organization.html)
- [receive cloudtrail log files from multiple regions](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/receive-cloudtrail-log-files-from-multiple-regions.html)
- [cloudtrail log file validation intro](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-log-file-validation-intro.html)
- [encrypting cloudtrail log files with aws kms](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/encrypting-cloudtrail-log-files-with-aws-kms.html)
- [monitor cloudtrail log files with cloudwatch logs](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/monitor-cloudtrail-log-files-with-cloudwatch-logs.html)
- [pricing](https://aws.amazon.com/cloudtrail/pricing/)
- [sns getting started](https://docs.aws.amazon.com/sns/latest/dg/sns-getting-started.html)
- [sns monitoring using cloudwatch](https://docs.aws.amazon.com/sns/latest/dg/sns-monitoring-using-cloudwatch.html)
- [sns topic attributes](https://docs.aws.amazon.com/sns/latest/dg/sns-topic-attributes.html)
- [eb service event cloudtrail](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-service-event-cloudtrail.html)
- [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html)
- [get metric data](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-data.html)
- [list metrics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/list-metrics.html)
- [describe alarms](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/describe-alarms.html)
- [describe alarm history](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/describe-alarm-history.html)
- [get dashboard](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-dashboard.html)
- [describe log groups](https://docs.aws.amazon.com/cli/latest/reference/logs/describe-log-groups.html)
- [describe log streams](https://docs.aws.amazon.com/cli/latest/reference/logs/describe-log-streams.html)
- [describe metric filters](https://docs.aws.amazon.com/cli/latest/reference/logs/describe-metric-filters.html)
- [filter log events](https://docs.aws.amazon.com/cli/latest/reference/logs/filter-log-events.html)
- [describe subscription filters](https://docs.aws.amazon.com/cli/latest/reference/logs/describe-subscription-filters.html)
- [lookup events](https://docs.aws.amazon.com/cli/latest/reference/cloudtrail/lookup-events.html)
- [describe trails](https://docs.aws.amazon.com/cli/latest/reference/cloudtrail/describe-trails.html)
- [get trail status](https://docs.aws.amazon.com/cli/latest/reference/cloudtrail/get-trail-status.html)
- [get event selectors](https://docs.aws.amazon.com/cli/latest/reference/cloudtrail/get-event-selectors.html)
- [list subscriptions by topic](https://docs.aws.amazon.com/cli/latest/reference/sns/list-subscriptions-by-topic.html)
- [get topic attributes](https://docs.aws.amazon.com/cli/latest/reference/sns/get-topic-attributes.html)
- [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)
- [CloudWatch_Alarms](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Alarms.html)
- [alarms and missing data](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarms-and-missing-data.html)
- [CloudWatch Application Signals](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Application-Signals.html)
- [API_GetMetricStatistics](https://docs.aws.amazon.com/AmazonCloudWatch/latest/APIReference/API_GetMetricStatistics.html)
- [start query](https://docs.aws.amazon.com/cli/latest/reference/logs/start-query.html)
- [get query results](https://docs.aws.amazon.com/cli/latest/reference/logs/get-query-results.html)
- [WhatIsConfig](https://docs.aws.amazon.com/config/latest/developerguide/WhatIsConfig.html)
- [alarm log](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarm-log.html)
- [cloudtrail lake](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-lake.html)
- [alarm data queries](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarm-data-queries.html)

[Home](../README.md) · [Concepts](aws-observability.md) · [Scenarios and tricky](aws-observability-scenarios-and-tricky.md) · [Debug](../cheatsheets/aws-observability.md)
