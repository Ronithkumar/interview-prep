# Grafana · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/grafana.md) · [Scenarios](../interview-questions/grafana-scenarios-and-tricky.md) · [Safety guide](README.md)

Use approved dashboards and data sources. Inspector output and provisioned JSON can include private query strings, labels and sensitive values. Do not disclose data-source credentials, send live pages or mutate shared dashboard/provisioning sources without authorized scope.

## Find the symptom

- [The graph becomes flat after an edit. What next?](#case-gr401)
- [A dashboard panel is empty only for one environment. What next?](#case-gr402)
- [An error panel says 0% while logs show customer errors. How do you investigate?](#case-gr403)
- [A dashboard edit disappears after Grafana restarts. What would you do?](#case-gr404)
- [A Grafana-managed alert shows Error state instead of Firing. What next?](#case-gr405)
- [A dashboard suddenly loads slowly after adding new panels. What next?](#case-gr406)
- [A critical alert reaches the wrong on-call team. What do you investigate?](#case-gr407)

## Case GR401

[GR401 · The graph becomes flat after an edit. What next?](../interview-questions/grafana-scenarios-and-tricky.md#gr401)

**Scope** — Preserve last known dashboard version and compare the exact affected time window.

**R/P · Evidence and commands** — Panel inspect query/raw data; compare panel JSON, time range and transformation order.

**Interpret** — Raw variation with flat display suggests downstream transformation or formatting; raw flat points to query/input.

**Mitigate · C** — Compare rendered query and raw data with the prior version. If raw values vary but graph is flat, inspect transformations, reducer, axis and units. If query changed, compare backend result before modifying visualization.

**Rollback** — Restore prior panel revision if edited graph hides a known incident.

**Verify** — Replay the incident window and verify displayed values against raw response.

**Prevent** — Keep regression examples and version-controlled panel changes.

[panel inspector](https://grafana.com/docs/grafana/latest/panels-visualizations/panel-inspector/) · [transform data](https://grafana.com/docs/grafana/latest/visualizations/panels-visualizations/query-transform-data/transform-data/) · [configure standard options](https://grafana.com/docs/grafana/latest/panels-visualizations/configure-standard-options/)

## Case GR402

[GR402 · A dashboard panel is empty only for one environment. What next?](../interview-questions/grafana-scenarios-and-tricky.md#gr402)

**Scope** — Scope affected environment, panel, datasource and time range.

**R/P · Evidence and commands** — Inspect query response, selected variables and data source UID.

**Interpret** — If raw query matches no series for selection, distinguish label mismatch from missing data.

**Mitigate · C** — Inspect variable selection and interpolated label matchers. Check raw response against a known matching query, datasource mapping and backend telemetry for that environment. Correct the proven environment-specific selection or provisioning error rather than changing ingestion globally.

**Rollback** — Restore prior variable or datasource mapping if other environments become incorrect.

**Verify** — Expected source/labels return data for affected environment, healthy environments still display correctly.

**Prevent** — Test variable substitutions and per-environment datasource configuration.

[variables](https://grafana.com/docs/grafana/latest/dashboards/variables/) · [panel inspector](https://grafana.com/docs/grafana/latest/panels-visualizations/panel-inspector/) · [datasources](https://grafana.com/docs/grafana/latest/datasources/)

## Case GR403

[GR403 · An error panel says 0% while logs show customer errors. How do you investigate?](../interview-questions/grafana-scenarios-and-tricky.md#gr403)

**Scope** — Align to affected endpoint, service, version and incident window.

**R/P · Evidence and commands** — Inspect raw numerator, denominator, transformations and display units.

**Interpret** — A zero display may reflect absent data handling, mismatched scope or actual measured zero.

**Mitigate · C** — Validate numerator and denominator query and metric instrumentation. Check whether missing data was converted to zero, percent units scaled incorrectly or transformations averaged per-instance ratios. Compare raw measurements and logs against representative request outcomes.

**Rollback** — Restore a known correct panel and keep independent alert visible until discrepancy resolved.

**Verify** — Displayed ratio matches underlying request counts and labels, plus independent evidence of customer symptoms.

**Prevent** — Test zero denominator and missing telemetry cases; document measure definition.

[panel inspector](https://grafana.com/docs/grafana/latest/panels-visualizations/panel-inspector/) · [transform data](https://grafana.com/docs/grafana/latest/visualizations/panels-visualizations/query-transform-data/transform-data/) · [query editor](https://grafana.com/docs/grafana/latest/datasources/prometheus/query-editor/)

## Case GR404

[GR404 · A dashboard edit disappears after Grafana restarts. What would you do?](../interview-questions/grafana-scenarios-and-tricky.md#gr404)

**Scope** — Confirm dashboard UID, provisioning owner and edit time; preserve the desired approved change.

**R/P · Evidence and commands** — Inspect dashboard provisioning source, UID and update logs.

**Interpret** — UI saves may not update the external authoritative definition.

**Mitigate · C** — Inspect provisioning or Git synchronization source and logs. If the source is authoritative, apply change there through review and let reconciliation update the dashboard. Do not disable provisioning just to persist an untracked edit.

**Rollback** — Restore previously reviewed dashboard source if change obscures key evidence.

**Verify** — Dashboard retains intended change after provisioning cycle and correct UID/datasource references remain.

**Prevent** — Document authoritative source and review dashboard-as-code changes.

[provisioning](https://grafana.com/docs/grafana/latest/administration/provisioning/) · [view dashboard json model](https://grafana.com/docs/grafana/latest/dashboards/build-dashboards/view-dashboard-json-model/)

## Case GR405

[GR405 · A Grafana-managed alert shows Error state instead of Firing. What next?](../interview-questions/grafana-scenarios-and-tricky.md#gr405)

**Scope** — Identify rule, evaluation timestamp, source query and expected notification policy.

**R/P · Evidence and commands** — Inspect alert rule evaluation logs/status and sanitized datasource error.

**Interpret** — Separate data source error from rule result and notification delivery.

**Mitigate · C** — Inspect rule evaluation error, datasource reachability, query syntax and permission. Distinguish successful empty responses from evaluation failures. Follow configured policy for No Data/Error and repair the actual query/backend path rather than treating error as a service outage automatically.

**Rollback** — Restore prior valid rule/source configuration if newly introduced issue affects evaluation.

**Verify** — Rule evaluation returns valid expected results and configured outage/error behavior is verified in test.

**Prevent** — Monitor evaluation errors, datasource health and notification route.

[nodata and error states](https://grafana.com/docs/grafana/latest/alerting/fundamentals/alert-rule-evaluation/nodata-and-error-states/) · [alerting](https://grafana.com/docs/grafana/latest/alerting/) · [datasources](https://grafana.com/docs/grafana/latest/datasources/)

## Case GR406

[GR406 · A dashboard suddenly loads slowly after adding new panels. What next?](../interview-questions/grafana-scenarios-and-tricky.md#gr406)

**Scope** — Identify changed panel count, refresh interval and affected backend query latency before altering all dashboards.

**R/P · Evidence and commands** — Inspect per-query statistics, series count, range/step and backend resource pressure.

**Interpret** — A slow rendering transformation differs from an expensive backend query.

**Mitigate · C** — Use inspector to compare duration, sample/series count, range/step and repeated queries. Narrow unnecessary labels and long windows, use recording rules if supported and retain required incident detail. Test dashboard performance across normal and incident windows.

**Rollback** — Restore previous dashboard if load harms shared telemetry backend or hides data.

**Verify** — Page loads within objective and critical panels show equivalent results.

**Prevent** — Review query cost and refresh intervals for dashboard changes.

[panel inspector](https://grafana.com/docs/grafana/latest/panels-visualizations/panel-inspector/) · [query editor](https://grafana.com/docs/grafana/latest/datasources/prometheus/query-editor/) · [dashboards](https://grafana.com/docs/grafana/latest/dashboards/)

## Case GR407

[GR407 · A critical alert reaches the wrong on-call team. What do you investigate?](../interview-questions/grafana-scenarios-and-tricky.md#gr407)

**Scope** — Confirm alert identity, label set, receiving team and intended escalation owner.

**R/P · Evidence and commands** — Inspect alert label set, contact point/policy tree, grouping and notification logs.

**Interpret** — Wrong labels or direct receiver assignment may bypass intended route.

**Mitigate · C** — Trace alert rule contact point or notification policy matchers, inherited grouping and timing, then identify first incorrect routing decision. Correct approved routing labels or policy narrowly. Test a non-production receiver and maintain alternate on-call contact if risk persists.

**Rollback** — Restore last reviewed policy if unrelated alerts route incorrectly.

**Verify** — Controlled alert reaches intended test receiver and unrelated policy remains unaffected.

**Prevent** — Review ownership labels and test notification routes for representative incidents.

[notifications](https://grafana.com/docs/grafana/latest/alerting/fundamentals/notifications/) · [alert rules](https://grafana.com/docs/grafana/latest/alerting/fundamentals/alert-rules/)
