# AWS CloudWatch and CloudTrail · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/aws-observability.md) · [Scenarios](../interview-questions/aws-observability-scenarios-and-tricky.md) · [Safety guide](README.md)

**P** AWS CLI examples are scoped API reads. Verify the approved account/profile/Region using STS caller identity; provide exact approved dimensions, resource IDs, log group and UTC time range. Commands using get-metric-statistics show a 60-second single-dimension example; adapt the period to publishing cadence and retention, and include all exact dimensions (or omit dimension arguments when appropriate). Dashboard/metric IDs, audit events and logs may expose sensitive data; use bounded reads, sanitize outputs and never retrieve or share credentials. Read queries can have cost/privacy impact: use existing authorized query results, narrow time range, and approved budgets for new Insights or log-processing queries. **C** Changes to alarm thresholds or actions, SNS subscriptions, agent settings, log retention, trail collection/permissions and automated remediation require an approved plan, impact/retention checks and rollback. Don't delete audit evidence, disable monitoring broadly, grant unrestricted access or send test notifications to real on-call recipients without authorization.

## Find the symptom

- [An outage produced no alarm. What next?](#case-ao401)
- [The EC2 dashboard shows no memory metric after installing the agent. What do you check?](#case-ao402)
- [A log group stopped receiving production logs. How would you investigate?](#case-ao403)
- [An application logs ERROR but a metric filter alarm never triggers. What next?](#case-ao404)
- [A CloudWatch alarm transitions to ALARM but no SNS email arrives. What do you inspect?](#case-ao405)
- [Your dashboard shows a flat line but users report intermittent slow responses. How do you investigate?](#case-ao406)
- [An error-rate alarm fires when there are almost no requests. What next?](#case-ao407)
- [An alarm flips between OK, ALARM and INSUFFICIENT_DATA after a telemetry change. What do you do?](#case-ao408)
- [A service outage starts just after a security group change. How do you investigate safely?](#case-ao409)
- [You suspect an EC2 instance was terminated unintentionally. How do you find out?](#case-ao410)
- [An S3 object disappeared but CloudTrail Event history has no object delete. What next?](#case-ao411)
- [CloudTrail stopped writing to the expected S3 archive. What do you investigate?](#case-ao412)
- [An audit-based alert does not detect a selected IAM policy change. What do you inspect?](#case-ao413)
- [CloudWatch log costs suddenly increase while request volume is steady. What do you do?](#case-ao414)
- [A new custom metric appears on one host but not on another. How do you isolate the difference?](#case-ao415)
- [A user reports API failure but EC2 CPU and checks are normal. How do you use AWS telemetry?](#case-ao416)
- [Monitoring shows normal aggregate across accounts, but one production account is silent. How do you check?](#case-ao417)

## Case AO401

[AO401 · An outage produced no alarm. What next?](../interview-questions/aws-observability-scenarios-and-tricky.md#ao401)

**Scope** — A service experienced real customer errors within a known UTC time range, but the on-call recipient saw no alarm.

**R/P · Evidence and commands** —

```bash
aws cloudwatch describe-alarms --alarm-names "${ALARM_NAME:?set approved ALARM_NAME}" --query 'MetricAlarms[].{Name:AlarmName,State:StateValue,Reason:StateReason,Namespace:Namespace,Metric:MetricName,Dimensions:Dimensions,Period:Period,Evaluation:EvaluationPeriods,M:DatapointsToAlarm,Threshold:Threshold,Operator:ComparisonOperator,Metrics:Metrics,Missing:TreatMissingData,Enabled:ActionsEnabled,Actions:AlarmActions}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudwatch describe-alarm-history --alarm-name "${ALARM_NAME:?set approved ALARM_NAME}" --start-date "${START_UTC:?set approved START_UTC}" --end-date "${END_UTC:?set approved END_UTC}" --max-items 20 --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudwatch get-metric-statistics --namespace "${NAMESPACE:?set approved NAMESPACE}" --metric-name "${METRIC_NAME:?set approved METRIC_NAME}" --dimensions Name="${DIMENSION_NAME:?set approved dimension name}",Value="${DIMENSION_VALUE:?set approved DIMENSION_VALUE}" --start-time "${START_UTC:?set approved START_UTC}" --end-time "${END_UTC:?set approved END_UTC}" --period 60 --statistics Average --query 'Datapoints' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws sns list-subscriptions-by-topic --topic-arn "${TOPIC_ARN:?set approved TOPIC_ARN}" --query 'Subscriptions[].{Protocol:Protocol,Arn:SubscriptionArn}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — An alarm history state transition is evidence detection ran. Action result and actual receiver receipt are different evidence. For metrics with multiple dimensions specify all exact dimensions; use period compatible with cadence.

**Mitigate · C** — I would first verify the actual user-impact signal and compare it with the alarm's configured namespace, name and dimensions. Then I replay the evaluation window and check statistic, period, threshold and missing-data treatment. If the alarm never transitioned, fix detection; if it transitioned but notification didn't arrive, inspect action history, SNS subscription and delivery. I would repair the first failed boundary with a controlled change and test end-to-end rather than immediately lower every threshold.

**Rollback** — Restore the previous known-good alarm or notification configuration if the change causes noise or hides failure. Maintain alternate monitoring during testing.

**Verify** — A controlled approved signal reaches the intended receiver, returns to OK correctly and telemetry freshness is independently observed.

**Prevent** — Incident simulations, action-delivery tests, ownership and alert review.

[AlarmThatSendsEmail](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html) · [alarm evaluation](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarm-evaluation.html) · [alarms and missing data](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarms-and-missing-data.html) · [sns getting started](https://docs.aws.amazon.com/sns/latest/dg/sns-getting-started.html) · [describe alarms](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/describe-alarms.html) · [describe alarm history](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/describe-alarm-history.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html) · [list subscriptions by topic](https://docs.aws.amazon.com/cli/latest/reference/sns/list-subscriptions-by-topic.html)

## Case AO402

[AO402 · The EC2 dashboard shows no memory metric after installing the agent. What do you check?](../interview-questions/aws-observability-scenarios-and-tricky.md#ao402)

**Scope** — Memory is absent on a newly instrumented EC2 server; standard EC2 metrics still appear.

**R/P · Evidence and commands** —

```bash
/opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl -m ec2 -a status
free -m
aws cloudwatch list-metrics --namespace "${NAMESPACE:?set approved NAMESPACE}" --metric-name "${METRIC_NAME:?set approved METRIC_NAME}" --dimensions Name=InstanceId,Value="${INSTANCE_ID:?set approved INSTANCE_ID}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudwatch get-metric-statistics --namespace "${NAMESPACE:?set approved NAMESPACE}" --metric-name "${METRIC_NAME:?set approved METRIC_NAME}" --dimensions Name="${DIMENSION_NAME:?set approved dimension name}",Value="${DIMENSION_VALUE:?set approved DIMENSION_VALUE}" --start-time "${START_UTC:?set approved START_UTC}" --end-time "${END_UTC:?set approved END_UTC}" --period 60 --statistics Average --query 'Datapoints' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Agent status is local and not proof of delivery. list-metrics finds matching descriptions but data retrieval needs the exact dimension combination. Linux package path may differ; do not install or start the agent in this diagnostic example.

**Mitigate · C** — I would check the agent status and configuration on the approved host, including whether memory metrics are enabled and whether the role and network can publish telemetry. Then I compare the published namespace, dimensions and metric name with the dashboard. If the agent is reporting under CWAgent with extra dimensions, an AWS/EC2 query may legitimately show nothing. I would fix just the failing config or path and validate a fresh data sample.

**Rollback** — Restore the approved prior agent configuration or dashboard widget if the new change caused data loss. Preserve existing log collection.

**Verify** — Recent memory values appear under intended dimensions; match direction with safe guest OS evidence and confirm other metrics/logs still work.

**Prevent** — Versioned agent configuration, namespace/dimension inventory and agent freshness alarms.

[viewing_metrics_with_cloudwatch](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/viewing_metrics_with_cloudwatch.html) · [metrics collected by CloudWatch agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/metrics-collected-by-CloudWatch-agent.html) · [CloudWatch Agent Configuration File Details](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Agent-Configuration-File-Details.html) · [prerequisites](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/prerequisites.html) · [troubleshooting CloudWatch Agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/troubleshooting-CloudWatch-Agent.html) · [list metrics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/list-metrics.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html)

## Case AO403

[AO403 · A log group stopped receiving production logs. How would you investigate?](../interview-questions/aws-observability-scenarios-and-tricky.md#ao403)

**Scope** — Production log flow apparently stopped after a deployment; local process may still serve users.

**R/P · Evidence and commands** —

```bash
aws logs describe-log-groups --log-group-name-prefix "${LOG_GROUP:?set approved LOG_GROUP}" --query 'logGroups[].{Name:logGroupName,Retention:retentionInDays,Stored:storedBytes,Kms:kmsKeyId}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws logs describe-log-streams --log-group-name "${LOG_GROUP:?set approved LOG_GROUP}" --order-by LastEventTime --descending --max-items 10 --query 'logStreams[].{Name:logStreamName,LastEvent:lastEventTimestamp,LastIngest:lastIngestionTime}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws logs filter-log-events --log-group-name "${LOG_GROUP:?set approved LOG_GROUP}" --start-time "${START_EPOCH_MS:?set approved START_EPOCH_MS}" --end-time "${END_EPOCH_MS:?set approved END_EPOCH_MS}" --max-items 25 --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Last-event/ingestion fields can be eventually consistent; inspect actual bounded events and approved local evidence. Logs may contain customer data; keep output private.

**Mitigate · C** — I would confirm which log group, source streams, account, Region and UTC time are affected. I would check whether applications still write the expected logs, the collector's service status and permissions to read files, and whether its IAM identity and network can publish. If paths changed during deployment or credentials were removed, I restore the verified scoped configuration and retest one host before fleet-wide promotion.

**Rollback** — Restore working agent config or log driver; don't delete log groups or rotate away evidence to start fresh.

**Verify** — New sanitized events from the intended source arrive with near-current event and ingestion times; service remains healthy.

**Prevent** — Collector heartbeat, path/config tests, retention and permission controls.

[Working with log groups and streams](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Working-with-log-groups-and-streams.html) · [troubleshooting CloudWatch Agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/troubleshooting-CloudWatch-Agent.html) · [CloudWatch Agent Configuration File Details](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Agent-Configuration-File-Details.html) · [iam access control overview cwl](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/iam-access-control-overview-cwl.html) · [describe log streams](https://docs.aws.amazon.com/cli/latest/reference/logs/describe-log-streams.html) · [filter log events](https://docs.aws.amazon.com/cli/latest/reference/logs/filter-log-events.html) · [describe log groups](https://docs.aws.amazon.com/cli/latest/reference/logs/describe-log-groups.html)

## Case AO404

[AO404 · An application logs ERROR but a metric filter alarm never triggers. What next?](../interview-questions/aws-observability-scenarios-and-tricky.md#ao404)

**Scope** — An engineer sees errors in recent logs, but an error-count alarm remains OK.

**R/P · Evidence and commands** —

```bash
aws logs describe-metric-filters --log-group-name "${LOG_GROUP:?set approved LOG_GROUP}" --query 'metricFilters[].{Name:filterName,Pattern:filterPattern,Metrics:metricTransformations}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws logs filter-log-events --log-group-name "${LOG_GROUP:?set approved LOG_GROUP}" --start-time "${START_EPOCH_MS:?set approved START_EPOCH_MS}" --end-time "${END_EPOCH_MS:?set approved END_EPOCH_MS}" --max-items 25 --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudwatch get-metric-statistics --namespace "${NAMESPACE:?set approved NAMESPACE}" --metric-name "${METRIC_NAME:?set approved METRIC_NAME}" --dimensions Name="${DIMENSION_NAME:?set approved dimension name}",Value="${DIMENSION_VALUE:?set approved DIMENSION_VALUE}" --start-time "${START_UTC:?set approved START_UTC}" --end-time "${END_UTC:?set approved END_UTC}" --period 60 --statistics Average --query 'Datapoints' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudwatch describe-alarms --alarm-names "${ALARM_NAME:?set approved ALARM_NAME}" --query 'MetricAlarms[].{Name:AlarmName,State:StateValue,Reason:StateReason,Namespace:Namespace,Metric:MetricName,Dimensions:Dimensions,Period:Period,Evaluation:EvaluationPeriods,M:DatapointsToAlarm,Threshold:Threshold,Operator:ComparisonOperator,Metrics:Metrics,Missing:TreatMissingData,Enabled:ActionsEnabled,Actions:AlarmActions}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Match a representative event and actual emitted metric. Default zero is meaningful only when logs are received but no matching event occurs; absence can mean collector failure.

**Mitigate · C** — I would confirm the exact log group and structured error format, then inspect the filter pattern, metric transformation and dimensions. I would compare matching incoming events with the metric's actual recent datapoints and alarm evaluation window. If the pattern targets a different field or namespace, I fix that narrowly and test a safe representative event. I would avoid turning a broad string match into an alert for every irrelevant debug line.

**Rollback** — Restore known-good pattern and alarm settings if noise rises; ensure alternate detection remains active.

**Verify** — Expected new matching events emit the intended metric, alarm transitions under controlled conditions, and false matches remain excluded.

**Prevent** — Versioned structured logging contract, filter test cases, independent freshness monitoring.

[MonitoringLogData](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/MonitoringLogData.html) · [FilterAndPatternSyntax](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/FilterAndPatternSyntax.html) · [AlarmThatSendsEmail](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html) · [alarm evaluation](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarm-evaluation.html) · [describe metric filters](https://docs.aws.amazon.com/cli/latest/reference/logs/describe-metric-filters.html) · [filter log events](https://docs.aws.amazon.com/cli/latest/reference/logs/filter-log-events.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html) · [describe alarms](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/describe-alarms.html)

## Case AO405

[AO405 · A CloudWatch alarm transitions to ALARM but no SNS email arrives. What do you inspect?](../interview-questions/aws-observability-scenarios-and-tricky.md#ao405)

**Scope** — Alarm console shows ALARM; designated receiver did not get a notification.

**R/P · Evidence and commands** —

```bash
aws cloudwatch describe-alarms --alarm-names "${ALARM_NAME:?set approved ALARM_NAME}" --query 'MetricAlarms[].{Name:AlarmName,State:StateValue,Reason:StateReason,Namespace:Namespace,Metric:MetricName,Dimensions:Dimensions,Period:Period,Evaluation:EvaluationPeriods,M:DatapointsToAlarm,Threshold:Threshold,Operator:ComparisonOperator,Metrics:Metrics,Missing:TreatMissingData,Enabled:ActionsEnabled,Actions:AlarmActions}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudwatch describe-alarm-history --alarm-name "${ALARM_NAME:?set approved ALARM_NAME}" --start-date "${START_UTC:?set approved START_UTC}" --end-date "${END_UTC:?set approved END_UTC}" --max-items 20 --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws sns list-subscriptions-by-topic --topic-arn "${TOPIC_ARN:?set approved TOPIC_ARN}" --query 'Subscriptions[].{Protocol:Protocol,Arn:SubscriptionArn}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws sns get-topic-attributes --topic-arn "${TOPIC_ARN:?set approved TOPIC_ARN}" --query 'Attributes.{Confirmed:SubscriptionsConfirmed,Pending:SubscriptionsPending,Kms:KmsMasterKeyId}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — PendingConfirmation or wrong topic is actionable evidence. Action success is not proof of recipient inbox. Use read inspection only; publishing test messages requires authorization.

**Mitigate · C** — I would inspect alarm action history to see whether SNS was invoked and check that actions are enabled with the right topic ARN. Then I confirm the topic subscription is active rather than pending confirmation, and review topic policy/encryption and supported delivery evidence. If needed I coordinate an authorized low-impact test notification to the intended receiver. I don't change the subscription to a personal address or grant broad topic access just to test.

**Rollback** — Restore prior topic or alarm action settings if delivery worsens, and keep a verified alternate incident channel.

**Verify** — Controlled authorized notification is received by the intended receiver; status and actual delivery agree.

**Prevent** — Regular delivery drills and documented subscriber ownership.

[AlarmThatSendsEmail](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html) · [sns getting started](https://docs.aws.amazon.com/sns/latest/dg/sns-getting-started.html) · [sns monitoring using cloudwatch](https://docs.aws.amazon.com/sns/latest/dg/sns-monitoring-using-cloudwatch.html) · [describe alarm history](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/describe-alarm-history.html) · [describe alarms](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/describe-alarms.html) · [list subscriptions by topic](https://docs.aws.amazon.com/cli/latest/reference/sns/list-subscriptions-by-topic.html) · [get topic attributes](https://docs.aws.amazon.com/cli/latest/reference/sns/get-topic-attributes.html)

## Case AO406

[AO406 · Your dashboard shows a flat line but users report intermittent slow responses. How do you investigate?](../interview-questions/aws-observability-scenarios-and-tricky.md#ao406)

**Scope** — Reported latency spikes are intermittent; aggregate dashboard appears normal.

**R/P · Evidence and commands** —

```bash
aws cloudwatch get-dashboard --dashboard-name "${DASHBOARD_NAME:?set approved DASHBOARD_NAME}" --query 'DashboardBody' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudwatch get-metric-statistics --namespace "${NAMESPACE:?set approved NAMESPACE}" --metric-name "${METRIC_NAME:?set approved METRIC_NAME}" --dimensions Name="${DIMENSION_NAME:?set approved dimension name}",Value="${DIMENSION_VALUE:?set approved DIMENSION_VALUE}" --start-time "${START_UTC:?set approved START_UTC}" --end-time "${END_UTC:?set approved END_UTC}" --period 60 --statistics Average --query 'Datapoints' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudwatch get-metric-statistics --namespace "${NAMESPACE:?set approved NAMESPACE}" --metric-name "${METRIC_NAME:?set approved METRIC_NAME}" --dimensions Name="${DIMENSION_NAME:?set approved dimension name}",Value="${DIMENSION_VALUE:?set approved DIMENSION_VALUE}" --start-time "${START_UTC:?set approved START_UTC}" --end-time "${END_UTC:?set approved END_UTC}" --period 60 --extended-statistics p95 --query 'Datapoints' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Average and p95 differ by design. Percentiles only apply where supported by the source data. Dashboard body may include internal IDs and queries; do not disclose it.

**Mitigate · C** — I would check the graph's time range, period, statistic and dimensions. A five-minute average or fleet aggregate may hide a slow endpoint or individual instance. Then I compare p95 or maximum at a supported resolution, actual request counts, errors and relevant application logs or traces. I would update the monitor only after confirming which signal exposed the problem, then investigate the affected dependency.

**Rollback** — Restore prior widgets if changes misrepresent the service; don't change production behavior just to fix a graph.

**Verify** — Representative latency distributions match actual request observations and expose the affected slice.

**Prevent** — Track latency percentiles by suitable route/service and sample count, not just host CPU.

[cloudwatch_concepts](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html) · [Statistics definitions](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Statistics-definitions.html) · [CloudWatch Application Signals](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Application-Signals.html) · [AnalyzingLogData](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/AnalyzingLogData.html) · [get dashboard](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-dashboard.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html)

## Case AO407

[AO407 · An error-rate alarm fires when there are almost no requests. What next?](../interview-questions/aws-observability-scenarios-and-tricky.md#ao407)

**Scope** — Low-traffic hours produce noisy percentage alerts; a single failure raises the rate sharply.

**R/P · Evidence and commands** —

```bash
aws cloudwatch describe-alarms --alarm-names "${ALARM_NAME:?set approved ALARM_NAME}" --query 'MetricAlarms[].{Name:AlarmName,State:StateValue,Reason:StateReason,Namespace:Namespace,Metric:MetricName,Dimensions:Dimensions,Period:Period,Evaluation:EvaluationPeriods,M:DatapointsToAlarm,Threshold:Threshold,Operator:ComparisonOperator,Metrics:Metrics,Missing:TreatMissingData,Enabled:ActionsEnabled,Actions:AlarmActions}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudwatch describe-alarm-history --alarm-name "${ALARM_NAME:?set approved ALARM_NAME}" --start-date "${START_UTC:?set approved START_UTC}" --end-date "${END_UTC:?set approved END_UTC}" --max-items 20 --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudwatch get-metric-statistics --namespace "${NAMESPACE:?set approved NAMESPACE}" --metric-name "${METRIC_NAME:?set approved METRIC_NAME}" --dimensions Name="${DIMENSION_NAME:?set approved dimension name}",Value="${DIMENSION_VALUE:?set approved DIMENSION_VALUE}" --start-time "${START_UTC:?set approved START_UTC}" --end-time "${END_UTC:?set approved END_UTC}" --period 60 --statistics Average --query 'Datapoints' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Inspect actual configured metric math via describe-alarms and retrieve numerator and denominator with their exact dimensions; value ratio itself doesn't show sample size.

**Mitigate · C** — I would inspect the derived metric's numerator, denominator and period together. One failed request out of one is 100 percent, but its operational significance differs from a sustained customer issue. I would define a threshold combined with sensible traffic/sample context or use an agreed separate low-traffic check. I would explicitly consider zero total requests as unknown or no demand according to the service contract, and avoid hiding total traffic loss.

**Rollback** — Revert expression or threshold if known real failures no longer trigger; keep individual health and traffic signals visible.

**Verify** — Noise declines without missing known high-impact events; zero-demand and traffic-loss cases are tested separately.

**Prevent** — Workload-specific SLOs, minimum request volumes and telemetry freshness checks.

[using metric math](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/using-metric-math.html) · [Statistics definitions](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Statistics-definitions.html) · [alarm evaluation](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarm-evaluation.html) · [alarms and missing data](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarms-and-missing-data.html) · [describe alarms](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/describe-alarms.html) · [describe alarm history](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/describe-alarm-history.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html)

## Case AO408

[AO408 · An alarm flips between OK, ALARM and INSUFFICIENT_DATA after a telemetry change. What do you do?](../interview-questions/aws-observability-scenarios-and-tricky.md#ao408)

**Scope** — Deployment changes metric cadence or dimensions, then alarms flap or go silent.

**R/P · Evidence and commands** —

```bash
aws cloudwatch describe-alarms --alarm-names "${ALARM_NAME:?set approved ALARM_NAME}" --query 'MetricAlarms[].{Name:AlarmName,State:StateValue,Reason:StateReason,Namespace:Namespace,Metric:MetricName,Dimensions:Dimensions,Period:Period,Evaluation:EvaluationPeriods,M:DatapointsToAlarm,Threshold:Threshold,Operator:ComparisonOperator,Metrics:Metrics,Missing:TreatMissingData,Enabled:ActionsEnabled,Actions:AlarmActions}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudwatch describe-alarm-history --alarm-name "${ALARM_NAME:?set approved ALARM_NAME}" --start-date "${START_UTC:?set approved START_UTC}" --end-date "${END_UTC:?set approved END_UTC}" --max-items 20 --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudwatch get-metric-statistics --namespace "${NAMESPACE:?set approved NAMESPACE}" --metric-name "${METRIC_NAME:?set approved METRIC_NAME}" --dimensions Name="${DIMENSION_NAME:?set approved dimension name}",Value="${DIMENSION_VALUE:?set approved DIMENSION_VALUE}" --start-time "${START_UTC:?set approved START_UTC}" --end-time "${END_UTC:?set approved END_UTC}" --period 60 --statistics Average --query 'Datapoints' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — A timestamp gap plus changed dimensions/cadence points at telemetry collection rather than necessarily genuine service failure.

**Mitigate · C** — I would compare the period and expected cadence against actual samples with exact dimensions and UTC windows. I would check whether the telemetry publisher changed the metric identity, if data arrived late, and how the missing-data policy behaves. I would restore known-good publishing or adjust the alarm after understanding the signal semantics, testing with representative missing and recovered samples.

**Rollback** — Rollback the collector or alarm config that regressed detection; preserve backup alerting.

**Verify** — Metric sample freshness and alarm transitions become consistent; controlled failures are detected and recovery clears the alarm.

**Prevent** — Monitor publisher cadence, schema/dimension changes and test missing-data choices.

[alarm evaluation](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarm-evaluation.html) · [alarms and missing data](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarms-and-missing-data.html) · [AlarmThatSendsEmail](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html) · [describe alarms](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/describe-alarms.html) · [describe alarm history](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/describe-alarm-history.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html)

## Case AO409

[AO409 · A service outage starts just after a security group change. How do you investigate safely?](../interview-questions/aws-observability-scenarios-and-tricky.md#ao409)

**Scope** — CloudWatch shows customer failures shortly after an infrastructure configuration deployment.

**R/P · Evidence and commands** —

```bash
aws cloudwatch get-metric-statistics --namespace "${NAMESPACE:?set approved NAMESPACE}" --metric-name "${METRIC_NAME:?set approved METRIC_NAME}" --dimensions Name="${DIMENSION_NAME:?set approved dimension name}",Value="${DIMENSION_VALUE:?set approved DIMENSION_VALUE}" --start-time "${START_UTC:?set approved START_UTC}" --end-time "${END_UTC:?set approved END_UTC}" --period 60 --statistics Average --query 'Datapoints' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudtrail lookup-events --lookup-attributes AttributeKey=ResourceName,AttributeValue="${RESOURCE_ID:?set approved RESOURCE_ID}" --start-time "${START_UTC:?set approved START_UTC}" --end-time "${END_UTC:?set approved END_UTC}" --max-items 20 --query 'Events[].{Time:EventTime,Name:EventName,ID:EventId,User:Username,ReadOnly:ReadOnly,Resources:Resources}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventName,AttributeValue="${EVENT_NAME:?set approved EVENT_NAME}" --start-time "${START_UTC:?set approved START_UTC}" --end-time "${END_UTC:?set approved END_UTC}" --max-items 20 --query 'Events[].{Time:EventTime,Name:EventName,ID:EventId,User:Username,ReadOnly:ReadOnly,Resources:Resources}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Event summary identifies candidate events. Inspect full event privately when necessary, including userIdentity and errorCode. lookup-events allows one lookup attribute per request.

**Mitigate · C** — I would place the start of increased errors on a UTC timeline, then query CloudTrail supported management events for the relevant resource, account and Region. I inspect the action identity and whether it succeeded, compare actual network rules and the expected path, and validate the causal link with permitted probes. If the authorized change is confirmed as the issue I restore the known-good specific rule, not open networking broadly.

**Rollback** — Revert only the harmful change under approval. If errors don't improve, stop and reconsider the hypothesis rather than widen access.

**Verify** — Real traffic, target health and latency recover while network security remains scoped; new change is recorded.

**Prevent** — Infrastructure change review, targeted canary reachability tests and a correlated incident timeline.

[view cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html) · [cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-events.html) · [cloudtrail event reference record contents](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-record-contents.html) · [cloudtrail event reference user identity](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-user-identity.html) · [WhatIsCloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html) · [lookup events](https://docs.aws.amazon.com/cli/latest/reference/cloudtrail/lookup-events.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html)

## Case AO410

[AO410 · You suspect an EC2 instance was terminated unintentionally. How do you find out?](../interview-questions/aws-observability-scenarios-and-tricky.md#ao410)

**Scope** — A production instance has disappeared or changed lifecycle state and ownership is unclear.

**R/P · Evidence and commands** —

```bash
aws sts get-caller-identity  --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudtrail lookup-events --lookup-attributes AttributeKey=ResourceName,AttributeValue="${INSTANCE_ID:?set approved INSTANCE_ID}" --start-time "${START_UTC:?set approved START_UTC}" --end-time "${END_UTC:?set approved END_UTC}" --max-items 20 --query 'Events[].{Time:EventTime,Name:EventName,ID:EventId,User:Username,ReadOnly:ReadOnly,Resources:Resources}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventName,AttributeValue="${EVENT_NAME:?set approved EVENT_NAME}" --start-time "${START_UTC:?set approved START_UTC}" --end-time "${END_UTC:?set approved END_UTC}" --max-items 20 --query 'Events[].{Time:EventTime,Name:EventName,ID:EventId,User:Username,ReadOnly:ReadOnly,Resources:Resources}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Matching TerminateInstances or automation event is evidence of recorded API request; check error/result and actual resource state before claiming successful termination.

**Mitigate · C** — I would confirm the intended account, Region, instance ID and time from the incident. Then I inspect relevant CloudTrail management events, including TerminateInstances or a related automation action, and check session identity, resource IDs and outcome. I would compare the Auto Scaling or deployment history rather than blame a user because an assumed role appears. Then I coordinate restoration of approved service capacity and preserve the evidence.

**Rollback** — Don't recreate or overwrite state blindly; restore compatible service capacity only from verified recovery points and configuration.

**Verify** — Service health is restored, audit evidence preserved, and actual actor/action path documented with uncertainty when needed.

**Prevent** — Deletion guardrails, change tracking and an alert for relevant critical API actions.

[view cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html) · [cloudtrail event reference user identity](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-user-identity.html) · [cloudtrail event reference record contents](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-record-contents.html) · [cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-events.html) · [lookup events](https://docs.aws.amazon.com/cli/latest/reference/cloudtrail/lookup-events.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)

## Case AO411

[AO411 · An S3 object disappeared but CloudTrail Event history has no object delete. What next?](../interview-questions/aws-observability-scenarios-and-tricky.md#ao411)

**Scope** — An object appears missing; default Event history contains no object-level DeleteObject event.

**R/P · Evidence and commands** —

```bash
aws cloudtrail get-event-selectors --trail-name "${TRAIL_ARN:?set approved TRAIL_ARN}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudtrail get-trail-status --name "${TRAIL_ARN:?set approved TRAIL_ARN}" --query '{Logging:IsLogging,LatestDelivery:LatestDeliveryTime,DeliveryError:LatestDeliveryError,CloudWatchDelivery:LatestCloudWatchLogsDeliveryTime,CloudWatchError:LatestCloudWatchLogsDeliveryError}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventName,AttributeValue="${EVENT_NAME:?set approved EVENT_NAME}" --start-time "${START_UTC:?set approved START_UTC}" --end-time "${END_UTC:?set approved END_UTC}" --max-items 20 --query 'Events[].{Time:EventTime,Name:EventName,ID:EventId,User:Username,ReadOnly:ReadOnly,Resources:Resources}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Event selector and delivery are current configuration, not necessarily historical proof. lookup-events searches recent management events, not data-event archive.

**Mitigate · C** — I would check bucket, key, version and access path with the approved S3 owner, then determine whether the trail was configured to collect data events for that bucket at the time. Default event history is a management-event view, so no object delete there proves very little. If matching data events exist in the protected archive, use the authorized retrieval/query method. If no relevant collection existed, state the historical gap honestly and recover from an approved version or backup if available.

**Rollback** — Do not overwrite versions or delete evidence while recovering. Restore only a verified object/version under the data owner's procedure.

**Verify** — Expected object/version restored and access tested; event scope documented without inventing attribution.

**Prevent** — Enable scoped data-event logging where required; versioning and protected recovery processes.

[logging data events with cloudtrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html) · [view cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html) · [cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-events.html) · [cloudtrail concepts](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-concepts.html) · [get event selectors](https://docs.aws.amazon.com/cli/latest/reference/cloudtrail/get-event-selectors.html) · [get trail status](https://docs.aws.amazon.com/cli/latest/reference/cloudtrail/get-trail-status.html)

## Case AO412

[AO412 · CloudTrail stopped writing to the expected S3 archive. What do you investigate?](../interview-questions/aws-observability-scenarios-and-tricky.md#ao412)

**Scope** — Audit archive appears to stop receiving new files; event history still shows recent management events.

**R/P · Evidence and commands** —

```bash
aws cloudtrail describe-trails --trail-name-list "${TRAIL_ARN:?set approved TRAIL_ARN}" --include-shadow-trails --query 'trailList[].{Name:Name,HomeRegion:HomeRegion,MultiRegion:IsMultiRegion,S3:S3BucketName,CloudWatch:CloudWatchLogsLogGroupArn,Validation:LogFileValidationEnabled}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudtrail get-trail-status --name "${TRAIL_ARN:?set approved TRAIL_ARN}" --query '{Logging:IsLogging,LatestDelivery:LatestDeliveryTime,DeliveryError:LatestDeliveryError,CloudWatchDelivery:LatestCloudWatchLogsDeliveryTime,CloudWatchError:LatestCloudWatchLogsDeliveryError}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudtrail get-event-selectors --trail-name "${TRAIL_ARN:?set approved TRAIL_ARN}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Use trail home Region for regional operations where required. Delivery errors point toward intended destination configuration; selectors affect coverage.

**Mitigate · C** — I would confirm the relevant trail and home Region, inspect IsLogging and delivery status, and verify the configured destination and event selectors. I would look for delivery errors related to bucket ownership/policy, KMS, or destination changes, using approved audit evidence. I would restore the specific intended permissions or trail configuration under change control. I would preserve existing logs and not recreate or disable the trail as a quick fix.

**Rollback** — Revert the change that interrupted delivery; preserve the archive and keep an alternate audit mechanism if feasible.

**Verify** — Recent new files arrive at intended destination, trail status recovers without delivery errors, and integrity/retention requirements are validated.

**Prevent** — Trail delivery failure alerts, separate protected archive administration and policy drift review.

[cloudtrail concepts](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-concepts.html) · [receive cloudtrail log files from multiple regions](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/receive-cloudtrail-log-files-from-multiple-regions.html) · [encrypting cloudtrail log files with aws kms](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/encrypting-cloudtrail-log-files-with-aws-kms.html) · [cloudtrail log file validation intro](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-log-file-validation-intro.html) · [describe trails](https://docs.aws.amazon.com/cli/latest/reference/cloudtrail/describe-trails.html) · [get trail status](https://docs.aws.amazon.com/cli/latest/reference/cloudtrail/get-trail-status.html) · [get event selectors](https://docs.aws.amazon.com/cli/latest/reference/cloudtrail/get-event-selectors.html)

## Case AO413

[AO413 · An audit-based alert does not detect a selected IAM policy change. What do you inspect?](../interview-questions/aws-observability-scenarios-and-tricky.md#ao413)

**Scope** — An approved IAM configuration change happened, but the expected security notification was missing.

**R/P · Evidence and commands** —

```bash
aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventName,AttributeValue="${EVENT_NAME:?set approved EVENT_NAME}" --start-time "${START_UTC:?set approved START_UTC}" --end-time "${END_UTC:?set approved END_UTC}" --max-items 20 --query 'Events[].{Time:EventTime,Name:EventName,ID:EventId,User:Username,ReadOnly:ReadOnly,Resources:Resources}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudtrail get-trail-status --name "${TRAIL_ARN:?set approved TRAIL_ARN}" --query '{Logging:IsLogging,LatestDelivery:LatestDeliveryTime,DeliveryError:LatestDeliveryError,CloudWatchDelivery:LatestCloudWatchLogsDeliveryTime,CloudWatchError:LatestCloudWatchLogsDeliveryError}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws logs describe-metric-filters --log-group-name "${LOG_GROUP:?set approved LOG_GROUP}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudwatch describe-alarms --alarm-names "${ALARM_NAME:?set approved ALARM_NAME}" --query 'MetricAlarms[].{Name:AlarmName,State:StateValue,Reason:StateReason,Namespace:Namespace,Metric:MetricName,Dimensions:Dimensions,Period:Period,Evaluation:EvaluationPeriods,M:DatapointsToAlarm,Threshold:Threshold,Operator:ComparisonOperator,Metrics:Metrics,Missing:TreatMissingData,Enabled:ActionsEnabled,Actions:AlarmActions}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Applies to trail-to-Logs metric filter design; for EventBridge use its corresponding rule/event pattern and target diagnostics. Current configuration alone cannot prove historic delivery.

**Mitigate · C** — I would confirm whether the relevant supported management event exists in the correct account and Region, including service-specific handling of global events. Then I check trail delivery to CloudWatch Logs or the configured EventBridge path, the filter or event pattern, alarm action and destination. I would repair the first missing boundary and use a safely approved test event or known historical sample to verify pattern logic. I would not loosen unrelated IAM permissions.

**Rollback** — Restore previous known-good alert filter/route if new logic introduces noise or silence; maintain audit collection.

**Verify** — Approved controlled signal reaches designated responder with correct metadata, and genuine unrelated events do not create unnecessary alerts.

**Prevent** — Test detection rules against realistic event schemas, document global-event context and monitor delivery.

[monitor cloudtrail log files with cloudwatch logs](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/monitor-cloudtrail-log-files-with-cloudwatch-logs.html) · [eb service event cloudtrail](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-service-event-cloudtrail.html) · [cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-events.html) · [MonitoringLogData](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/MonitoringLogData.html) · [sns getting started](https://docs.aws.amazon.com/sns/latest/dg/sns-getting-started.html) · [lookup events](https://docs.aws.amazon.com/cli/latest/reference/cloudtrail/lookup-events.html) · [describe metric filters](https://docs.aws.amazon.com/cli/latest/reference/logs/describe-metric-filters.html) · [get trail status](https://docs.aws.amazon.com/cli/latest/reference/cloudtrail/get-trail-status.html) · [describe alarms](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/describe-alarms.html)

## Case AO414

[AO414 · CloudWatch log costs suddenly increase while request volume is steady. What do you do?](../interview-questions/aws-observability-scenarios-and-tricky.md#ao414)

**Scope** — Observability charges spike even though normal application request traffic appears stable.

**R/P · Evidence and commands** —

```bash
aws logs describe-log-groups --log-group-name-prefix "${LOG_GROUP:?set approved LOG_GROUP}" --query 'logGroups[].{Name:logGroupName,Retention:retentionInDays,Stored:storedBytes,Kms:kmsKeyId}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws logs describe-subscription-filters --log-group-name "${LOG_GROUP:?set approved LOG_GROUP}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws logs filter-log-events --log-group-name "${LOG_GROUP:?set approved LOG_GROUP}" --start-time "${START_EPOCH_MS:?set approved START_EPOCH_MS}" --end-time "${END_EPOCH_MS:?set approved END_EPOCH_MS}" --max-items 25 --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Use bounded sampled logs and approved cost data. Never print large production logs or delete them for troubleshooting.

**Mitigate · C** — I would separate billing dimensions such as ingestion, stored bytes, query scans, subscriptions and custom metrics. Then compare relevant log group usage and recent deploy changes, checking for verbose log levels, retry loops, duplicated collection or expanded audit event scope. I would propose targeted noise reduction at source with the service owner while preserving security and incident-relevant records. I would not immediately reduce retention below an agreed compliance requirement.

**Rollback** — Restore approved log level or collector config if change removes necessary evidence; avoid deleting existing records.

**Verify** — Usage and cost trend toward expected levels while incident and audit monitoring continue to work.

**Prevent** — Volume alarms, log-level review, cost allocation and sensitive-data redaction.

[pricing](https://aws.amazon.com/cloudwatch/pricing/) · [Working with log groups and streams](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Working-with-log-groups-and-streams.html) · [Subscriptions](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Subscriptions.html) · [AnalyzingLogData](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/AnalyzingLogData.html) · [cloudwatch_concepts](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html) · [describe log groups](https://docs.aws.amazon.com/cli/latest/reference/logs/describe-log-groups.html) · [describe subscription filters](https://docs.aws.amazon.com/cli/latest/reference/logs/describe-subscription-filters.html) · [filter log events](https://docs.aws.amazon.com/cli/latest/reference/logs/filter-log-events.html)

## Case AO415

[AO415 · A new custom metric appears on one host but not on another. How do you isolate the difference?](../interview-questions/aws-observability-scenarios-and-tricky.md#ao415)

**Scope** — One instrumented EC2 host publishes an expected metric; another host's dashboard widget is empty.

**R/P · Evidence and commands** —

```bash
aws cloudwatch list-metrics --namespace "${NAMESPACE:?set approved NAMESPACE}" --metric-name "${METRIC_NAME:?set approved METRIC_NAME}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudwatch get-metric-statistics --namespace "${NAMESPACE:?set approved NAMESPACE}" --metric-name "${METRIC_NAME:?set approved METRIC_NAME}" --dimensions Name="${DIMENSION_NAME:?set approved dimension name}",Value="${DIMENSION_VALUE:?set approved DIMENSION_VALUE}" --start-time "${START_UTC:?set approved START_UTC}" --end-time "${END_UTC:?set approved END_UTC}" --period 60 --statistics Average --query 'Datapoints' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — list-metrics is discovery and can lag or omit inactive series; direct metric data with correct identity is stronger evidence.

**Mitigate · C** — I would compare metric namespace, name, dimensions, units and publish cadence between the known-good and affected host. Then I compare collector or application configuration, actual network/IAM path and timestamp. If there is a new hostname dimension, the query needs to select that exact series or the publisher needs a deliberate aggregation design. I would fix the approved configuration and verify new datapoints before changing the alarm.

**Rollback** — Restore previous publisher config or exact query if a rollout created incompatible metric identities.

**Verify** — Both sources publish recent correct values; aggregate and per-host views reflect intended identities.

**Prevent** — Versioned metric schema and dimension conventions, rollout checks and stale-series detection.

[publishingMetrics](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/publishingMetrics.html) · [cloudwatch_concepts](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html) · [working_with_metrics](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/working_with_metrics.html) · [CloudWatch Agent Configuration File Details](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Agent-Configuration-File-Details.html) · [troubleshooting CloudWatch Agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/troubleshooting-CloudWatch-Agent.html) · [list metrics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/list-metrics.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html)

## Case AO416

[AO416 · A user reports API failure but EC2 CPU and checks are normal. How do you use AWS telemetry?](../interview-questions/aws-observability-scenarios-and-tricky.md#ao416)

**Scope** — Application endpoint intermittently returns errors; infrastructure metrics are normal.

**R/P · Evidence and commands** —

```bash
aws cloudwatch get-metric-statistics --namespace "${NAMESPACE:?set approved NAMESPACE}" --metric-name "${METRIC_NAME:?set approved METRIC_NAME}" --dimensions Name="${DIMENSION_NAME:?set approved dimension name}",Value="${DIMENSION_VALUE:?set approved DIMENSION_VALUE}" --start-time "${START_UTC:?set approved START_UTC}" --end-time "${END_UTC:?set approved END_UTC}" --period 60 --statistics Average --query 'Datapoints' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws logs filter-log-events --log-group-name "${LOG_GROUP:?set approved LOG_GROUP}" --start-time "${START_EPOCH_MS:?set approved START_EPOCH_MS}" --end-time "${END_EPOCH_MS:?set approved END_EPOCH_MS}" --max-items 25 --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws logs get-query-results --query-id "${APPROVED_EXISTING_QUERY_ID:?set approved APPROVED_EXISTING_QUERY_ID}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Use existing authorized Logs Insights query result only if available. Example query text for an approved bounded JSON log sample: fields @timestamp, status, route | filter status >= 500 | stats count(*) as failures by route. Query execution can incur scan charges; do not run it indiscriminately.

**Mitigate · C** — I would use actual request counts, error rates and latency to identify an affected endpoint or time window. Then I search approved application logs for correlation identifiers and dependency timeouts, and inspect traces if instrumented. I compare recent application/runtime configuration and supported CloudTrail changes when relevant. If evidence points to a specific dependency or rollout, I mitigate that boundary under the incident plan rather than restart all healthy servers.

**Rollback** — Restore the verified previous release or dependency route when compatible; avoid destructive reloads and preserve evidence.

**Verify** — Representative user requests succeed and error/latency signals return to target; root cause and mitigation are recorded.

**Prevent** — Service-level monitoring, structured request IDs and dependency telemetry rather than relying on CPU alone.

[WhatIsCloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html) · [CloudWatch Application Signals](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Application-Signals.html) · [WhatIsCloudWatchLogs](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/WhatIsCloudWatchLogs.html) · [AnalyzingLogData](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/AnalyzingLogData.html) · [CWL_QuerySyntax](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CWL_QuerySyntax.html) · [filter log events](https://docs.aws.amazon.com/cli/latest/reference/logs/filter-log-events.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html) · [get query results](https://docs.aws.amazon.com/cli/latest/reference/logs/get-query-results.html)

## Case AO417

[AO417 · Monitoring shows normal aggregate across accounts, but one production account is silent. How do you check?](../interview-questions/aws-observability-scenarios-and-tricky.md#ao417)

**Scope** — Central dashboard shows healthy fleet aggregate while a single account recently stopped reporting.

**R/P · Evidence and commands** —

```bash
aws cloudwatch get-dashboard --dashboard-name "${DASHBOARD_NAME:?set approved DASHBOARD_NAME}" --query 'DashboardBody' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudwatch list-metrics --namespace "${NAMESPACE:?set approved NAMESPACE}" --metric-name "${METRIC_NAME:?set approved METRIC_NAME}" --include-linked-accounts --owning-account "${SOURCE_ACCOUNT:?set approved SOURCE_ACCOUNT}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudwatch get-metric-statistics --namespace "${NAMESPACE:?set approved NAMESPACE}" --metric-name "${METRIC_NAME:?set approved METRIC_NAME}" --dimensions Name="${DIMENSION_NAME:?set approved dimension name}",Value="${DIMENSION_VALUE:?set approved DIMENSION_VALUE}" --start-time "${START_UTC:?set approved START_UTC}" --end-time "${END_UTC:?set approved END_UTC}" --period 60 --statistics Average --query 'Datapoints' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — For supported monitoring account links and linked metrics discovery, include owning account. A direct get-metric-statistics command only verifies data under its current approved source context; for cross-account use appropriate GetMetricData AccountId/monitoring configuration.

**Mitigate · C** — I would first verify the monitoring account and intended source account linkage and Region. Then I compare a known source metric/log group with the central widget and check each source's sample freshness, permissions and telemetry selection. Aggregation can conceal a missing contributor. I would repair only that account's approved sharing or publishing setting and verify fresh telemetry before relying on overall status.

**Rollback** — Restore prior sharing configuration if it broadened access or hid another source; keep source-local monitoring active.

**Verify** — Fresh data from every required source account appears and a per-account freshness alarm detects a missing source.

**Prevent** — Cross-account onboarding checks, explicit source identities, per-account coverage and least-privilege links.

[CloudWatch Unified Cross Account](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Unified-Cross-Account.html) · [CloudWatch_Dashboards](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Dashboards.html) · [working_with_metrics](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/working_with_metrics.html) · [Working with log groups and streams](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Working-with-log-groups-and-streams.html) · [creating trail organization](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/creating-trail-organization.html) · [get dashboard](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-dashboard.html) · [list metrics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/list-metrics.html) · [describe log groups](https://docs.aws.amazon.com/cli/latest/reference/logs/describe-log-groups.html)
