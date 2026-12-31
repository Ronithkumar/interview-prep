# Grafana · 12 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/grafana.md) · [Concepts](grafana.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Missing data, query and visualization issues](#topic-1) · 6 questions · [Scenarios](#gr401) / [Tricky questions](#gr501)
- [2. Provisioning, policy and notifications](#topic-2) · 6 questions · [Scenarios](#gr404) / [Tricky questions](#gr503)

<a name="topic-1"></a>
## 1. Missing data, query and visualization issues

**Scenarios**

<a name="gr401"></a>
### 1. The graph becomes flat after an edit. What next?

**Situation and task**

Preserve last known dashboard version and compare the exact affected time window.

**Action**

Compare rendered query and raw data with the prior version. If raw values vary but graph is flat, inspect transformations, reducer, axis and units. If query changed, compare backend result before modifying visualization.

**Result to verify**

Replay the incident window and verify displayed values against raw response.

**Rollback boundary**

Restore prior panel revision if edited graph hides a known incident.

**Follow-up — Can setting a different unit change how a graph appears?**

Yes; units, axes and transformations can alter perception without changing source values.

**Prevent recurrence**

Keep regression examples and version-controlled panel changes.

[Commands and interpretation](../cheatsheets/grafana.md#case-gr401)

*References:* P0 · Original scenario · [panel inspector](https://grafana.com/docs/grafana/latest/panels-visualizations/panel-inspector/) · [transform data](https://grafana.com/docs/grafana/latest/visualizations/panels-visualizations/query-transform-data/transform-data/) · [configure standard options](https://grafana.com/docs/grafana/latest/panels-visualizations/configure-standard-options/)

<a name="gr402"></a>
### 2. A dashboard panel is empty only for one environment. What next?

**Situation and task**

Scope affected environment, panel, datasource and time range.

**Action**

Inspect variable selection and interpolated label matchers. Check raw response against a known matching query, datasource mapping and backend telemetry for that environment. Correct the proven environment-specific selection or provisioning error rather than changing ingestion globally.

**Result to verify**

Expected source/labels return data for affected environment, healthy environments still display correctly.

**Rollback boundary**

Restore prior variable or datasource mapping if other environments become incorrect.

**Follow-up — Could variable all values hide the problem?**

Yes; selecting all may obscure the missing environment.

**Prevent recurrence**

Test variable substitutions and per-environment datasource configuration.

[Commands and interpretation](../cheatsheets/grafana.md#case-gr402)

*References:* P0 · Original scenario · [variables](https://grafana.com/docs/grafana/latest/dashboards/variables/) · [panel inspector](https://grafana.com/docs/grafana/latest/panels-visualizations/panel-inspector/) · [datasources](https://grafana.com/docs/grafana/latest/datasources/)

<a name="gr403"></a>
### 3. An error panel says 0% while logs show customer errors. How do you investigate?

**Situation and task**

Align to affected endpoint, service, version and incident window.

**Action**

Validate numerator and denominator query and metric instrumentation. Check whether missing data was converted to zero, percent units scaled incorrectly or transformations averaged per-instance ratios. Compare raw measurements and logs against representative request outcomes.

**Result to verify**

Displayed ratio matches underlying request counts and labels, plus independent evidence of customer symptoms.

**Rollback boundary**

Restore a known correct panel and keep independent alert visible until discrepancy resolved.

**Follow-up — Could logs and metrics represent different events?**

Yes; verify scope and instrumentation coverage.

**Prevent recurrence**

Test zero denominator and missing telemetry cases; document measure definition.

[Commands and interpretation](../cheatsheets/grafana.md#case-gr403)

*References:* P0 · Original scenario · [panel inspector](https://grafana.com/docs/grafana/latest/panels-visualizations/panel-inspector/) · [transform data](https://grafana.com/docs/grafana/latest/visualizations/panels-visualizations/query-transform-data/transform-data/) · [query editor](https://grafana.com/docs/grafana/latest/datasources/prometheus/query-editor/)

<a name="gr406"></a>
### 4. A dashboard suddenly loads slowly after adding new panels. What next?

**Situation and task**

Identify changed panel count, refresh interval and affected backend query latency before altering all dashboards.

**Action**

Use inspector to compare duration, sample/series count, range/step and repeated queries. Narrow unnecessary labels and long windows, use recording rules if supported and retain required incident detail. Test dashboard performance across normal and incident windows.

**Result to verify**

Page loads within objective and critical panels show equivalent results.

**Rollback boundary**

Restore previous dashboard if load harms shared telemetry backend or hides data.

**Follow-up — Does shorter time interval always make queries faster?**

Often reduces data, but query complexity, label cardinality and backend cache also matter.

**Prevent recurrence**

Review query cost and refresh intervals for dashboard changes.

[Commands and interpretation](../cheatsheets/grafana.md#case-gr406)

*References:* P0 · Original scenario · [panel inspector](https://grafana.com/docs/grafana/latest/panels-visualizations/panel-inspector/) · [query editor](https://grafana.com/docs/grafana/latest/datasources/prometheus/query-editor/) · [dashboards](https://grafana.com/docs/grafana/latest/dashboards/)

**Tricky questions**

<a name="gr501"></a>
### 5. Does a dashboard gap prove an outage?

**Interview answer**

No. A gap can result from missing telemetry, query error, time filtering, interpolation, transformation or visualization settings. I compare the exact raw query response, scrape/data source health and independent user-facing signals before claiming an outage. If there was no measurement, I report that uncertainty and check the actual service path.

**Follow-up — Should a gap be connected visually as if nothing happened?**

Only when appropriate and clearly understood; otherwise it may hide telemetry loss.

*References:* P1 · Documentation-based · [panel inspector](https://grafana.com/docs/grafana/latest/panels-visualizations/panel-inspector/) · [use dashboards](https://grafana.com/docs/grafana/latest/dashboards/use-dashboards/) · [datasources](https://grafana.com/docs/grafana/latest/datasources/)

<a name="gr502"></a>
### 6. Does changing Grafana panel units change the raw metric value?

**Interview answer**

No. Standard display options affect how a field is rendered, such as showing a fraction as a percent, but do not change the source measurement. A transformation or query can separately modify returned data. I use known reference values and inspect raw response when converting between units.

**Follow-up — What if 0.5 displays as 50%?**

That may be correct for a fractional percentage format; verify the selected unit.

*References:* P1 · Documentation-based · [configure standard options](https://grafana.com/docs/grafana/latest/panels-visualizations/configure-standard-options/) · [panel inspector](https://grafana.com/docs/grafana/latest/panels-visualizations/panel-inspector/)

<a name="topic-2"></a>
## 2. Provisioning, policy and notifications

**Scenarios**

<a name="gr404"></a>
### 7. A dashboard edit disappears after Grafana restarts. What would you do?

**Situation and task**

Confirm dashboard UID, provisioning owner and edit time; preserve the desired approved change.

**Action**

Inspect provisioning or Git synchronization source and logs. If the source is authoritative, apply change there through review and let reconciliation update the dashboard. Do not disable provisioning just to persist an untracked edit.

**Result to verify**

Dashboard retains intended change after provisioning cycle and correct UID/datasource references remain.

**Rollback boundary**

Restore previously reviewed dashboard source if change obscures key evidence.

**Follow-up — Will allowUiUpdates always persist changes after source changes?**

No; a later provisioning source update can overwrite database dashboard changes.

**Prevent recurrence**

Document authoritative source and review dashboard-as-code changes.

[Commands and interpretation](../cheatsheets/grafana.md#case-gr404)

*References:* P0 · Original scenario · [provisioning](https://grafana.com/docs/grafana/latest/administration/provisioning/) · [view dashboard json model](https://grafana.com/docs/grafana/latest/dashboards/build-dashboards/view-dashboard-json-model/)

<a name="gr405"></a>
### 8. A Grafana-managed alert shows Error state instead of Firing. What next?

**Situation and task**

Identify rule, evaluation timestamp, source query and expected notification policy.

**Action**

Inspect rule evaluation error, datasource reachability, query syntax and permission. Distinguish successful empty responses from evaluation failures. Follow configured policy for No Data/Error and repair the actual query/backend path rather than treating error as a service outage automatically.

**Result to verify**

Rule evaluation returns valid expected results and configured outage/error behavior is verified in test.

**Rollback boundary**

Restore prior valid rule/source configuration if newly introduced issue affects evaluation.

**Follow-up — Does an Error state always mean a production service is down?**

No; the monitoring query path may fail independently.

**Prevent recurrence**

Monitor evaluation errors, datasource health and notification route.

[Commands and interpretation](../cheatsheets/grafana.md#case-gr405)

*References:* P0 · Original scenario · [nodata and error states](https://grafana.com/docs/grafana/latest/alerting/fundamentals/alert-rule-evaluation/nodata-and-error-states/) · [alerting](https://grafana.com/docs/grafana/latest/alerting/) · [datasources](https://grafana.com/docs/grafana/latest/datasources/)

<a name="gr407"></a>
### 9. A critical alert reaches the wrong on-call team. What do you investigate?

**Situation and task**

Confirm alert identity, label set, receiving team and intended escalation owner.

**Action**

Trace alert rule contact point or notification policy matchers, inherited grouping and timing, then identify first incorrect routing decision. Correct approved routing labels or policy narrowly. Test a non-production receiver and maintain alternate on-call contact if risk persists.

**Result to verify**

Controlled alert reaches intended test receiver and unrelated policy remains unaffected.

**Rollback boundary**

Restore last reviewed policy if unrelated alerts route incorrectly.

**Follow-up — Can an alert be configured to use a contact point directly?**

Yes, depending on rule configuration; routing may not traverse expected policy tree.

**Prevent recurrence**

Review ownership labels and test notification routes for representative incidents.

[Commands and interpretation](../cheatsheets/grafana.md#case-gr407)

*References:* P0 · Original scenario · [notifications](https://grafana.com/docs/grafana/latest/alerting/fundamentals/notifications/) · [alert rules](https://grafana.com/docs/grafana/latest/alerting/fundamentals/alert-rules/)

**Tricky questions**

<a name="gr503"></a>
### 10. Does a dashboard saved in the UI become the authoritative version automatically?

**Interview answer**

No. In a provisioned file or Git-managed dashboard, the external source may remain authoritative and overwrite later UI edits. I identify the provisioning or synchronization mechanism, update the approved source and verify that the dashboard remains correct after reconciliation. A local save is not evidence that source control contains the change.

**Follow-up — Can UID changes create a duplicate dashboard?**

They can affect identity and references; preserve stable approved UIDs where appropriate.

*References:* P1 · Documentation-based · [provisioning](https://grafana.com/docs/grafana/latest/administration/provisioning/)

<a name="gr504"></a>
### 11. Can an alert's dynamic numeric value safely be a routing label?

**Interview answer**

Usually not. Labels identify alert instances and are used for routing. A numeric value that changes continually can create new alert identities or unpredictable grouping, disrupting pending state and notification behavior. I keep stable service/team/severity labels and place changing measurements in annotations or message templates. I test actual rule and notification identities.

**Follow-up — Can a label value legitimately change during a classified incident?**

Yes, but understand alert identity and routing impact; don't do it accidentally.

*References:* P1 · Documentation-based · [alert rules](https://grafana.com/docs/grafana/latest/alerting/fundamentals/alert-rules/) · [notifications](https://grafana.com/docs/grafana/latest/alerting/fundamentals/notifications/)

<a name="gr505"></a>
### 12. Does viewing a Grafana dashboard grant unrestricted data-source access safely?

**Interview answer**

No. A dashboard is a visualization and permission boundary within Grafana, not necessarily the only control over underlying data. Data-source/query authorization and the backend connection identity determine what information can be obtained, depending on configuration and available features. I enforce least-privilege access at the source and avoid exposing sensitive fields even through hidden panels.

**Follow-up — Can you protect private logs just by hiding a panel?**

No; secure the actual data access path.

*References:* P1 · Documentation-based · [manage dashboard permissions](https://grafana.com/docs/grafana/latest/administration/user-management/manage-dashboard-permissions/) · [datasources](https://grafana.com/docs/grafana/latest/datasources/)

## Labs

These fixtures use synthetic arrays, not a Grafana instance or a backend query.

### Lab 1. Raw results versus displayed graph

```bash
python3 tools/check_grafana_reasoning.py
```

Compare a missing response, empty points, changing raw samples reduced to a constant and unmodified display. Explain whether to inspect source/query or transformation/formatting. Actual Grafana transformations and query results require a disposable configured dashboard test.

### Lab 2. Percentage and missing traffic

The same fixture illustrates fraction versus displayed percentage, aggregate error ratio and undefined zero-traffic result. Compare an incident example of one error in 100 requests to a mixed traffic set. No real alert or data source queried.

[Home](../README.md) · [Concepts](grafana.md) · [Scenarios and tricky](grafana-scenarios-and-tricky.md) · [Debug](../cheatsheets/grafana.md)
