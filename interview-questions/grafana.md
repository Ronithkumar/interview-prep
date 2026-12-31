# Grafana · 19 interview questions

<!-- expanded-subject: grafana -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/grafana.md) · [Scenarios and tricky](grafana-scenarios-and-tricky.md)

Learn dashboard construction, data sources, variables and panels first. Then practice following raw query data through transformations, provisioning and alert routing so graphs remain reliable during real incidents.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](grafana-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/grafana.md).
- [1. Dashboard and data source foundations](#topic-1) · 10 questions · [Basic](#gr101) / [Intermediate](#gr201)
- [2. Query interpretation and panel transformations](#topic-2) · 5 questions · [Intermediate](#gr203) / [Advanced](#gr301)
- [3. Provisioning, alerts and access](#topic-3) · 4 questions · [Intermediate](#gr205)

<a name="topic-1"></a>
## 1. Dashboard and data source foundations

**Basic**

<a name="basic"></a>
<a name="gr101"></a>
### 1. How do you build a useful Grafana dashboard?

**Interview answer**

I start with a question users or operators need answered, such as whether requests are slow or failing. I show traffic, error ratio and latency together and provide a path to per-service detail. Each panel should have a defined scope, units and time range. I test known healthy and failed windows so a beautiful graph does not conceal an incident.

**Follow-up — Why show traffic with error ratio?**

Because a ratio at zero or very low request volume has different meaning from high-volume failure.

*References:* P0 · Documentation-based · [dashboards](https://grafana.com/docs/grafana/latest/dashboards/) · [panels visualizations](https://grafana.com/docs/grafana/latest/panels-visualizations/) · [configure standard options](https://grafana.com/docs/grafana/latest/panels-visualizations/configure-standard-options/)

<a name="gr102"></a>
### 2. What is Grafana and how does it relate to Prometheus?

**Interview answer**

Grafana visualizes and explores information from configured data sources such as Prometheus, Loki or databases. Prometheus collects and queries its time-series data; Grafana sends queries and presents results in panels. Grafana can also manage alerts, depending on configuration. I use Prometheus for metric semantics and Grafana for the operator's view, instead of assuming visualization automatically fixes missing measurements.

**Follow-up — Does Grafana store all Prometheus samples itself?**

No; Prometheus or the configured backend stores its own metrics.

*References:* P0 · Original on a reported topic · [dashboards](https://grafana.com/docs/grafana/latest/dashboards/) · [datasources](https://grafana.com/docs/grafana/latest/datasources/) · [query editor](https://grafana.com/docs/grafana/latest/datasources/prometheus/query-editor/) · [E1](../research/INTERVIEW-EXPERIENCES.md#e1)

<a name="gr103"></a>
### 3. What is a dashboard, panel and data source?

**Interview answer**

A dashboard is a collection of views for a particular purpose. A panel presents data with a query and visualization settings. A data source is the backend connection used to obtain the information. For an API dashboard I might query Prometheus from time-series panels and use a logs data source for linked details. I make sure panel data source and scope are explicit.

**Follow-up — Can a dashboard contain panels from multiple data sources?**

Yes; verify each panel's query and permissions separately.

*References:* P0 · Documentation-based · [dashboards](https://grafana.com/docs/grafana/latest/dashboards/) · [panels visualizations](https://grafana.com/docs/grafana/latest/panels-visualizations/) · [datasources](https://grafana.com/docs/grafana/latest/datasources/)

<a name="gr104"></a>
### 4. What are dashboard variables?

**Interview answer**

Variables provide selectable values such as environment, cluster or service that can be referenced in queries and other dashboard fields. They allow one dashboard to cover multiple targets without duplicating panels. I choose bounded values and verify how interpolation and all/multi-selection expand into the backend query. I do not expose secret values in dashboard variables.

**Follow-up — Can a selected variable change the result to no data?**

Yes; check exact interpolated labels and whether the backend contains matching series.

*References:* P0 · Documentation-based · [variables](https://grafana.com/docs/grafana/latest/dashboards/variables/)

<a name="gr105"></a>
### 5. Why are time range, time zone and query step important?

**Interview answer**

The dashboard time range controls which observations are displayed, while the query step determines sampling of range query evaluations. Time zone affects displayed timestamps; relative ranges can shift with refresh. I use the exact incident UTC window and compare with raw query timestamps when troubleshooting. A coarse step can miss a brief spike or change how data is visualized.

**Follow-up — Does zooming out always preserve every brief spike?**

No; query sampling and aggregation can hide short events.

*References:* P0 · Documentation-based · [use dashboards](https://grafana.com/docs/grafana/latest/dashboards/use-dashboards/) · [query editor](https://grafana.com/docs/grafana/latest/datasources/prometheus/query-editor/) · [panel inspector](https://grafana.com/docs/grafana/latest/panels-visualizations/panel-inspector/)

<a name="gr106"></a>
### 6. What are units, thresholds and field overrides?

**Interview answer**

Standard field options define how values are displayed, such as units, decimals or thresholds. Overrides allow selected fields to use different display settings. I use consistent semantics: seconds versus milliseconds, fraction versus percent, and suitable thresholds. A visualization unit may format data rather than convert its underlying meaning, so I compare raw values for accuracy.

**Follow-up — Does changing panel unit rewrite underlying stored metrics?**

No; display configuration is separate from source data.

*References:* P0 · Documentation-based · [configure standard options](https://grafana.com/docs/grafana/latest/panels-visualizations/configure-standard-options/) · [panels visualizations](https://grafana.com/docs/grafana/latest/panels-visualizations/)

<a name="gr107"></a>
### 7. What is a dashboard annotation?

**Interview answer**

An annotation marks an event in the dashboard's time context, such as a deployment or incident. It helps correlate changes in latency or errors with release activity. I attach a clear timestamp and reference to trustworthy records and remember temporal correlation does not prove causation. Annotations complement investigation instead of replacing it.

**Follow-up — Can a deployment coincide with an unrelated outage?**

Yes; confirm causes using independent evidence.

*References:* P0 · Documentation-based · [annotations](https://grafana.com/docs/grafana/latest/dashboards/annotations/)

<a name="gr108"></a>
### 8. How are dashboards and alerts related but different?

**Interview answer**

Dashboards show trends and support investigation. Alert rules continuously evaluate defined conditions according to their configured schedule, then route notifications when appropriate. A useful visual threshold is not necessarily an operational paging threshold. I define alert ownership and action separately, and verify alert expressions and delivery paths independently of dashboard appearance.

**Follow-up — Will an alert always use the current dashboard time picker?**

No; its own queries and evaluation settings govern it.

*References:* P0 · Documentation-based · [dashboards](https://grafana.com/docs/grafana/latest/dashboards/) · [alerting](https://grafana.com/docs/grafana/latest/alerting/) · [alerting_rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/)

**Intermediate**

<a name="intermediate"></a>
<a name="gr201"></a>
### 9. A panel is empty. Where do you start?

**Interview answer**

I check selected time, variable values, source connection and rendered query. In panel inspector I compare raw response and query request with a known working panel. I distinguish no returned series from a data-source error and from a later transformation or visualization issue. I only investigate ingestion if the raw query demonstrates the expected measurement is missing.

**Follow-up — Should I immediately restart Prometheus?**

No; identify the failing layer before changing a backend.

*References:* P1 · Documentation-based · [panel inspector](https://grafana.com/docs/grafana/latest/panels-visualizations/panel-inspector/) · [datasources](https://grafana.com/docs/grafana/latest/datasources/) · [use dashboards](https://grafana.com/docs/grafana/latest/dashboards/use-dashboards/)

<a name="gr202"></a>
### 10. What does panel inspector help you diagnose?

**Interview answer**

Panel inspector exposes information about the query, returned data, panel and relevant errors or statistics. I use it to see what Grafana actually requested and received before interpreting the graph. For example a variable might interpolate into a label matcher that returns no series. I compare raw data to displayed results while protecting any sensitive labels or results.

**Follow-up — Can it show a source query timeout?**

Yes, inspect available query and response details; backend logs can corroborate the cause.

*References:* P1 · Documentation-based · [panel inspector](https://grafana.com/docs/grafana/latest/panels-visualizations/panel-inspector/)

<a name="topic-2"></a>
## 2. Query interpretation and panel transformations

**Intermediate**

<a name="gr203"></a>
### 11. What are transformations in Grafana?

**Interview answer**

Transformations operate on query results before final visualization, for example filtering fields, joining results or reducing values. Their order matters because each transformation receives output from previous ones. I keep transformations simple and inspect intermediate results when a graph changes unexpectedly. I avoid using a client-side reduce function if the real question requires time-series detail or correct weighted aggregation.

**Follow-up — Do transforms change stored Prometheus metrics?**

No; they modify returned data for the configured visualization.

*References:* P1 · Documentation-based · [transform data](https://grafana.com/docs/grafana/latest/visualizations/panels-visualizations/query-transform-data/transform-data/)

<a name="gr204"></a>
### 12. How do you build comparable service and instance views?

**Interview answer**

I use stable labels and matching time windows so service-level aggregates can be broken down by version, zone or instance. I display request volume and denominator together with ratios to avoid misleading comparisons. A dashboard variable should preserve meaningful selection and not silently switch sources. I use consistent units and links from the overview to diagnostic panels.

**Follow-up — Should every metric retain every label in a dashboard query?**

No; preserve decision-relevant dimensions and avoid unbounded detail.

*References:* P1 · Documentation-based · [variables](https://grafana.com/docs/grafana/latest/dashboards/variables/) · [query editor](https://grafana.com/docs/grafana/latest/datasources/prometheus/query-editor/) · [dashboards](https://grafana.com/docs/grafana/latest/dashboards/)

**Advanced**

<a name="advanced"></a>
<a name="gr301"></a>
### 13. How can a dashboard hide a real problem?

**Interview answer**

Global aggregation may dilute failures restricted to a specific zone, endpoint or release version. A reduction or incorrect unit can also flatten meaningful data. I compare the overview against representative bounded breakdowns and inspect raw query values, traffic and denominator. I test known failure windows before trusting a redesigned dashboard to guide incident decisions.

**Follow-up — Is averaging per-instance p95 a valid fleet p95?**

Generally no; aggregate suitable histogram data instead.

*References:* P1 · Documentation-based · [transform data](https://grafana.com/docs/grafana/latest/visualizations/panels-visualizations/query-transform-data/transform-data/) · [histograms](https://prometheus.io/docs/practices/histograms/) · [query editor](https://grafana.com/docs/grafana/latest/datasources/prometheus/query-editor/)

<a name="gr302"></a>
### 14. How do you diagnose an incorrectly computed error ratio dashboard?

**Interview answer**

I verify metric semantics and query both error count rate and total request rate over the same window and dimensions. I examine zero denominators and missing series, then inspect transformations and field units. A panel might show the wrong percentage if ratios are averaged across instances or a fraction is displayed as a whole number. I test against known values.

**Follow-up — Which result represents 1 error out of 100 requests?**

A fraction 0.01, equivalent to 1%, depending on display units.

*References:* P1 · Documentation-based · [query editor](https://grafana.com/docs/grafana/latest/datasources/prometheus/query-editor/) · [transform data](https://grafana.com/docs/grafana/latest/visualizations/panels-visualizations/query-transform-data/transform-data/) · [panel inspector](https://grafana.com/docs/grafana/latest/panels-visualizations/panel-inspector/)

<a name="gr303"></a>
### 15. How do you improve slow dashboard queries safely?

**Interview answer**

I inspect query duration, returned series and range/step. A large time window, high-cardinality labels or many repeated panels can overload the backend. I reduce unnecessary series and choose appropriate step, scoped variables and recording rules where suitable, then compare query correctness and responsiveness. I don't simply remove the detail needed for incident diagnosis.

**Follow-up — Can refreshing every second create more load?**

Yes; align refresh frequency to data freshness and operational needs.

*References:* P1 · Documentation-based · [panel inspector](https://grafana.com/docs/grafana/latest/panels-visualizations/panel-inspector/) · [query editor](https://grafana.com/docs/grafana/latest/datasources/prometheus/query-editor/) · [dashboards](https://grafana.com/docs/grafana/latest/dashboards/)

<a name="topic-3"></a>
## 3. Provisioning, alerts and access

**Intermediate**

<a name="gr205"></a>
### 16. How do you provision dashboards as code?

**Interview answer**

I store reviewed dashboard definitions and datasource references in version control and apply them through the organization's provisioning mechanism. I use stable dashboard UIDs and environment-specific datasource mappings, excluding credentials. If file provisioning owns a dashboard, changes saved through the UI can be overwritten by updates to source files. I inspect the provisioned source and document ownership.

**Follow-up — Does saving in UI always update Git?**

No; this depends on a configured separate sync workflow.

*References:* P1 · Documentation-based · [provisioning](https://grafana.com/docs/grafana/latest/administration/provisioning/) · [view dashboard json model](https://grafana.com/docs/grafana/latest/dashboards/build-dashboards/view-dashboard-json-model/)

<a name="gr206"></a>
### 17. How do Grafana alert instances and notification policies work?

**Interview answer**

A rule may evaluate to multiple alert instances distinguished by their label sets. Grafana notifications can be directed to a contact point or routed through policies that match labels and group related alerts. I use stable routing labels like service, team and severity, then verify the exact receiver path and silence behavior with an authorized test.

**Follow-up — Where should dynamic current metric value go?**

Generally in an annotation or notification template rather than an identity label.

*References:* P1 · Documentation-based · [alert rules](https://grafana.com/docs/grafana/latest/alerting/fundamentals/alert-rules/) · [notifications](https://grafana.com/docs/grafana/latest/alerting/fundamentals/notifications/)

<a name="gr207"></a>
### 18. How do No Data and Error states differ in Grafana-managed alerts?

**Interview answer**

No Data means a successful alert query returns no data points of the expected kind, while Error indicates evaluation cannot complete due to a query or data-source problem. Grafana-managed rule configuration can define how those outcomes are handled, including separate alert behavior. I choose explicitly based on monitoring risk so missing telemetry does not silently become healthy.

**Follow-up — Is a zero metric value the same as No Data?**

No; zero is a returned measurement.

*References:* P1 · Documentation-based · [nodata and error states](https://grafana.com/docs/grafana/latest/alerting/fundamentals/alert-rule-evaluation/nodata-and-error-states/) · [alerting](https://grafana.com/docs/grafana/latest/alerting/)

<a name="gr208"></a>
### 19. How do you limit dashboard and data access?

**Interview answer**

I use folders and dashboard permissions to control who can view or edit definitions and configure data-source authorization according to the deployment and available features. A user who can view a dashboard may not automatically have unrestricted access to every underlying system, and dashboard access alone should not be the only data boundary. I give data sources narrowly scoped backend credentials.

**Follow-up — Can hiding a panel secure its data?**

No; enforce authorization at the data access layer.

*References:* P1 · Documentation-based · [manage dashboard permissions](https://grafana.com/docs/grafana/latest/administration/user-management/manage-dashboard-permissions/) · [datasources](https://grafana.com/docs/grafana/latest/datasources/)

## Quick revision

- [How do you build a useful Grafana dashboard?](#gr101) · [A panel is empty. Where do you start?](#gr201)
- [What are transformations in Grafana?](#gr203) · [How can a dashboard hide a real problem?](#gr301)
- [How do you provision dashboards as code?](#gr205)

## References

Official technical references reviewed in this chapter.

- [dashboards](https://grafana.com/docs/grafana/latest/dashboards/)
- [panels visualizations](https://grafana.com/docs/grafana/latest/panels-visualizations/)
- [panel inspector](https://grafana.com/docs/grafana/latest/panels-visualizations/panel-inspector/)
- [datasources](https://grafana.com/docs/grafana/latest/datasources/)
- [transform data](https://grafana.com/docs/grafana/latest/visualizations/panels-visualizations/query-transform-data/transform-data/)
- [configure standard options](https://grafana.com/docs/grafana/latest/panels-visualizations/configure-standard-options/)
- [variables](https://grafana.com/docs/grafana/latest/dashboards/variables/)
- [use dashboards](https://grafana.com/docs/grafana/latest/dashboards/use-dashboards/)
- [provisioning](https://grafana.com/docs/grafana/latest/administration/provisioning/)
- [alerting](https://grafana.com/docs/grafana/latest/alerting/)
- [nodata and error states](https://grafana.com/docs/grafana/latest/alerting/fundamentals/alert-rule-evaluation/nodata-and-error-states/)
- [notifications](https://grafana.com/docs/grafana/latest/alerting/fundamentals/notifications/)
- [alert rules](https://grafana.com/docs/grafana/latest/alerting/fundamentals/alert-rules/)
- [manage dashboard permissions](https://grafana.com/docs/grafana/latest/administration/user-management/manage-dashboard-permissions/)
- [annotations](https://grafana.com/docs/grafana/latest/dashboards/annotations/)
- [alerting_rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/)
- [query editor](https://grafana.com/docs/grafana/latest/datasources/prometheus/query-editor/)
- [histograms](https://prometheus.io/docs/practices/histograms/)
- [view dashboard json model](https://grafana.com/docs/grafana/latest/dashboards/build-dashboards/view-dashboard-json-model/)

[Home](../README.md) · [Concepts](grafana.md) · [Scenarios and tricky](grafana-scenarios-and-tricky.md) · [Debug](../cheatsheets/grafana.md)
