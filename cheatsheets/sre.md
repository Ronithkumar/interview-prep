# SRE · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/sre.md) · [Scenarios](../interview-questions/sre-scenarios-and-tricky.md) · [Safety guide](README.md)

All examples are read-only diagnostic ideas or local synthetic arithmetic. PromQL queries are illustrations with fictional instrument names and labels: confirm metric types, counters, histogram buckets, dimensions, eligible-event definitions, sampling and time window before querying an authorized monitoring environment. The shell examples print queries rather than contact a server. Avoid exposing private logs or labels; do not alter alert routing, silence incidents, run load tests, change production or deploy/rollback without explicit authorization and change control.

## Find the symptom

- [The service meets availability but users complain. What next?](#case-sr401)
- [The budget is consumed early this month. What do you do?](#case-sr402)
- [The error rate suddenly reaches 2% on a 99.9% SLO. How urgent is it?](#case-sr403)
- [One region is failing but the global SLO remains green. What next?](#case-sr404)
- [An SLO dashboard says 100% success but traffic has disappeared. What next?](#case-sr405)
- [A downstream API fails often. How do you protect the user-facing service?](#case-sr406)
- [The on-call gets many duplicate alerts. What should change?](#case-sr407)
- [A customer-facing canary has high latency but overall service is healthy. What now?](#case-sr408)
- [The team spends three hours daily on a manual report. What would you do?](#case-sr409)
- [Peak demand is approaching and current utilization seems low. What do you check?](#case-sr410)
- [A teammate suggests excluding failed requests from the denominator. What would you say?](#case-sr411)
- [The same alert keeps firing after an incident is marked resolved. What next?](#case-sr412)

## Case SR401

[SR401 · The service meets availability but users complain. What next?](../interview-questions/sre-scenarios-and-tricky.md#sr401)

**Scope** — HTTP success remains above SLO, but customers report slow quote creation or incomplete results.

**R/P · Evidence and commands** —

```bash
# Read-only example PromQL, print locally; execute only in an approved monitoring UI.
printf '%s\n' 'sum by (route) (rate(http_request_duration_seconds_bucket{le="0.5"}[5m])) / sum by (route) (rate(http_request_duration_seconds_count[5m]))'
```

**Interpret** — Illustrative classic histogram fraction at 500ms; verify bucket and labels exist, units and eligibility. This metric alone does not capture correctness.

**Mitigate · C** — Check affected users, routes and times. Compare end-to-end transaction success, p95/p99 latency and application-level correctness against the current request success check. Distinguish actual failures from blind spots in the SLI. If a release changed the affected cohort, use a safe approved mitigation and verify the user journey; then propose a latency or correctness SLO.

**Rollback** — If a suspect release is supported by cohort evidence and compatible with existing data, restore the known-good version using change control.

**Verify** — Representative quote transactions return correct results and latency improves in the affected cohort; track the old SLI alongside the proposed new one.

**Prevent** — User-journey monitoring, explicit good-event definition, cohort coverage and latency objective.

[implementing slos](https://sre.google/workbook/implementing-slos/) · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [histograms](https://prometheus.io/docs/practices/histograms/)

## Case SR402

[SR402 · The budget is consumed early this month. What do you do?](../interview-questions/sre-scenarios-and-tricky.md#sr402)

**Scope** — A 30-day request SLO has already spent more than the agreed budget and the release team wants to proceed.

**R/P · Evidence and commands** —

```bash
# Read-only example PromQL, print locally; execute only in an approved monitoring UI.
printf '%s\n' 'sum(increase(sli_bad_events_total[30d])) / sum(increase(sli_eligible_events_total[30d]))'
```

**Interpret** — Compare against allowed bad fraction; this example uses counters and a rolling window, not calendar-month contractual reporting.

**Mitigate · C** — Confirm denominator, objective, affected scope and data coverage. Assess whether impact is ongoing. Use the pre-agreed policy to pause risky releases if appropriate, allow separately approved mitigations or urgent security fixes, and assign reliability work. Communicate with product owners and set conditions to resume.

**Rollback** — Abort an approved risky rollout if guardrails fail; use compatible rollback or forward fix according to the change plan.

**Verify** — User impact returns to acceptable levels, budget trend is understood and policy-based resumption is agreed.

**Prevent** — Maintain agreed policy, alert at significant burn, invest in causes of repeated losses.

[error budget policy](https://sre.google/workbook/error-budget-policy/) · [implementing slos](https://sre.google/workbook/implementing-slos/) · [alerting on slos](https://sre.google/workbook/alerting-on-slos/)

## Case SR403

[SR403 · The error rate suddenly reaches 2% on a 99.9% SLO. How urgent is it?](../interview-questions/sre-scenarios-and-tricky.md#sr403)

**Scope** — A request-based service shows 2% bad events over recent windows.

**R/P · Evidence and commands** —

```bash
# Read-only example PromQL, print locally; execute only in an approved monitoring UI.
printf '%s\n' 'sum(rate(sli_bad_events_total[5m])) / sum(rate(sli_eligible_events_total[5m])) / 0.001'
```

**Interpret** — A value of 20 corresponds to 2% bad events. No or low traffic requires separate treatment.

**Mitigate · C** — Allowed bad rate is 0.1%, so burn is 20. Assess counts, affected routes and whether both short and long windows indicate ongoing impact. A constant demand rate would exhaust a full 30-day budget in about 36 hours, but remaining budget and traffic are variable. Page if agreed urgent threshold and evidence support it, and mitigate the identified failure safely.

**Rollback** — Undo the approved causal change only when evidence supports reversal and data are compatible.

**Verify** — Bad-event fraction declines across short windows, request outcomes recover and longer-window budget records remain accurate.

**Prevent** — Multi-window burn alerts, meaningful cohort dimensions and pre-release checks.

[alerting on slos](https://sre.google/workbook/alerting-on-slos/) · [implementing slos](https://sre.google/workbook/implementing-slos/)

## Case SR404

[SR404 · One region is failing but the global SLO remains green. What next?](../interview-questions/sre-scenarios-and-tricky.md#sr404)

**Scope** — A low-volume region has high errors while global request-weighted success remains acceptable.

**R/P · Evidence and commands** —

```bash
# Read-only example PromQL, print locally; execute only in an approved monitoring UI.
printf '%s\n' 'sum by (region) (rate(sli_bad_events_total[5m])) / sum by (region) (rate(sli_eligible_events_total[5m]))'
```

**Interpret** — Check each denominator and cardinality; small regions may need absolute event counts and independent synthetic checks.

**Mitigate · C** — Compare region-level good and total counts, scope of users, contractual requirements and the intended objective. Establish whether routing or dependency is isolated. Escalate the user-impacting region even if global aggregate is green. Use approved, capacity-aware mitigation rather than blindly moving traffic.

**Rollback** — Reverse approved traffic movement if destination latency or saturation rises.

**Verify** — Affected region recovers; global and per-region latency, errors and capacity remain acceptable.

**Prevent** — Critical cohort objectives, dashboards, alert routing and regional failure rehearsals.

[implementing slos](https://sre.google/workbook/implementing-slos/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/)

## Case SR405

[SR405 · An SLO dashboard says 100% success but traffic has disappeared. What next?](../interview-questions/sre-scenarios-and-tricky.md#sr405)

**Scope** — No eligible traffic is recorded and the display renders a green success status.

**R/P · Evidence and commands** —

```bash
# Read-only example PromQL, print locally; execute only in an approved monitoring UI.
printf '%s\n' 'sum(rate(sli_eligible_events_total[5m])) ; absent_over_time(sli_eligible_events_total[10m])'
```

**Interpret** — Two separate illustrative queries: distinguish zero request rate from absent series; absence does not rule out partial collection gaps.

**Mitigate · C** — Treat the result as unknown. Compare request ingress, collection health, scrape timestamps and independent synthetic paths. Determine whether traffic truly stopped or instrumentation is missing, and mark data quality problems explicitly. Avoid relying on a fabricated zero-error rate for release decisions.

**Rollback** — Revert a known faulty telemetry change if approved and preserve independent evidence.

**Verify** — Collection and denominator integrity recover; compare expected and observed counts and annotate the gap.

**Prevent** — Alert on missing series or scrape health, document zero traffic handling and test instrumentation.

[monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [implementing slos](https://sre.google/workbook/implementing-slos/) · [functions](https://prometheus.io/docs/prometheus/latest/querying/functions/)

## Case SR406

[SR406 · A downstream API fails often. How do you protect the user-facing service?](../interview-questions/sre-scenarios-and-tricky.md#sr406)

**Scope** — A required downstream dependency's failures rise; the user-facing journey may retry or fall back.

**R/P · Evidence and commands** —

```bash
# Read-only example PromQL, print locally; execute only in an approved monitoring UI.
printf '%s\n' 'sum by (dependency) (rate(dependency_requests_total[5m])) ; sum by (dependency) (rate(dependency_errors_total[5m]))'
```

**Interpret** — Compare call rate with normal user demand to identify possible amplification; this alone does not identify exact causal paths.

**Mitigate · C** — First measure end-to-end effect and dependency call rates, timeouts, retry amplification and contract. Determine whether the dependency is mandatory or optional. Bound retries and concurrency, allow safe degradation only if correctness and business requirements permit, and coordinate with dependency owners. Do not automatically roll back a component without evidence.

**Rollback** — Reverse a newly enabled fallback or retry setting if incorrect results, queue pressure or failure worsens.

**Verify** — Successful user journeys and acceptable tail latency recover while retry volume and dependency saturation normalize.

**Prevent** — Timeout budgets, bounded retry policies, dependency SLOs, load testing and fallback correctness checks.

[addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/) · [handling overload](https://sre.google/sre-book/handling-overload/) · [implementing slos](https://sre.google/workbook/implementing-slos/)

## Case SR407

[SR407 · The on-call gets many duplicate alerts. What should change?](../interview-questions/sre-scenarios-and-tricky.md#sr407)

**Scope** — A single service incident triggers dozens of near-identical pages.

**R/P · Evidence and commands** —

```bash
# Read-only example PromQL, print locally; execute only in an approved monitoring UI.
printf '%s\n' 'count by (alertname, service) (ALERTS{alertstate="firing"})'
```

**Interpret** — Illustrative Prometheus alert-state series. Compare label sets and Alertmanager notification history; counts do not equal page counts.

**Mitigate · C** — Review representative alert instances, grouping labels, routes and action taken. Keep user-impact pages and improve grouping and inhibition for genuinely related downstream alerts. Tune noisy thresholds using historical incidents; use short time-limited maintenance silences only as authorized. Check other independent failures still alert.

**Rollback** — Undo rule or routing updates if an independent actionable alert disappears.

**Verify** — Replay synthetic and historical conditions in a test environment; one coherent page appears for the incident and separate incidents remain visible.

**Prevent** — Alert rule review, runbook ownership, per-rotation alert metrics and test routing.

[monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [alerting on slos](https://sre.google/workbook/alerting-on-slos/) · [alertmanager](https://prometheus.io/docs/alerting/latest/alertmanager/) · [being on call](https://sre.google/sre-book/being-on-call/)

## Case SR408

[SR408 · A customer-facing canary has high latency but overall service is healthy. What now?](../interview-questions/sre-scenarios-and-tricky.md#sr408)

**Scope** — A small release cohort has worse p95/p99 while the baseline is healthy.

**R/P · Evidence and commands** —

```bash
# Read-only example PromQL, print locally; execute only in an approved monitoring UI.
printf '%s\n' 'sum by (version) (rate(http_request_duration_seconds_bucket{le="0.5"}[5m])) / sum by (version) (rate(http_request_duration_seconds_count[5m]))'
```

**Interpret** — Compare equivalent versions and route mix; bucket existence and sample counts matter.

**Mitigate · C** — Verify the candidate and control see comparable traffic and that sample count is sufficient. Compare route and cohort latency thresholds, error rate and user outcome. Stop promotion when the agreed threshold is breached. Recover with approved compatible rollback if needed, investigate changes and retest before increasing traffic.

**Rollback** — Revert only the authorized canary exposure if guardrail breach persists; handle incompatible data separately.

**Verify** — Candidate exposure stops or known-good traffic resumes; affected cohort improves and baseline remains safe.

**Prevent** — Representative canary cohorts, guardrail tests and version-tagged telemetry.

[canarying releases](https://sre.google/workbook/canarying-releases/) · [implementing slos](https://sre.google/workbook/implementing-slos/) · [histograms](https://prometheus.io/docs/practices/histograms/)

## Case SR409

[SR409 · The team spends three hours daily on a manual report. What would you do?](../interview-questions/sre-scenarios-and-tricky.md#sr409)

**Scope** — An operations task consumes recurring engineer time and frequently needs corrections.

**R/P · Evidence and commands** — python3 -c 'print("weekly manual hours:", 3 * 5)'

**Interpret** — 15 hours assuming one worker and five days per week; it does not include automation maintenance.

**Mitigate · C** — Measure time, reasons for corrections, manual input, downstream consumers and required approval. Prioritize automating the repetitive steps with validation, retries bounded by idempotency, clear ownership and a manual fallback. Test on synthetic data before approved rollout, and measure time and correctness after adoption.

**Rollback** — Use the documented manual procedure if automation produces invalid output.

**Verify** — Correctness matches approved reference reports, failures are visible and recurring engineer-hours decline.

**Prevent** — Test fixtures, monitoring, documentation and clear handover.

[eliminating toil](https://sre.google/sre-book/eliminating-toil/) · [eliminating toil](https://sre.google/workbook/eliminating-toil/)

## Case SR410

[SR410 · Peak demand is approaching and current utilization seems low. What do you check?](../interview-questions/sre-scenarios-and-tricky.md#sr410)

**Scope** — A business event is expected to double demand; average CPU is low.

**R/P · Evidence and commands** —

```bash
# Read-only example PromQL, print locally; execute only in an approved monitoring UI.
printf '%s\n' 'sum(rate(sli_eligible_events_total[5m])) ; sum(rate(sli_bad_events_total[5m])) / sum(rate(sli_eligible_events_total[5m]))'
```

**Interpret** — These queries are part of capacity evidence, not a load test; inspect per-instance and dependency signals as well.

**Mitigate · C** — Check peak request profiles, sustainable throughput per instance at acceptable latency, dependency capacity, pools, queue depth, failure reserves and readiness delays. Use a controlled nonproduction load rehearsal with a realistic request mix. Prepare approved capacity changes and safe demand controls before the event.

**Rollback** — Reverse approved capacity or rate-limit changes if verified dependency saturation or customer errors worsen.

**Verify** — Successful throughput and latency objectives stay healthy during peak assumptions and recovery; dependency queues remain bounded.

**Prevent** — Capacity forecasts, performance baselines, failure reserves and warm-up planning.

[non abstract design](https://sre.google/workbook/non-abstract-design/) · [handling overload](https://sre.google/sre-book/handling-overload/) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)

## Case SR411

[SR411 · A teammate suggests excluding failed requests from the denominator. What would you say?](../interview-questions/sre-scenarios-and-tricky.md#sr411)

**Scope** — A dashboard misses its target; a proposed definition change removes service-caused failures.

**R/P · Evidence and commands** — python3 -c 'print("correct success ratio:", 990/1000, "misleading excluded failures:", 990/990)'

**Interpret** — 990 good and 10 bad yield 99%, not 100% when failures are silently excluded.

**Mitigate · C** — Review the agreed good and eligible definitions and check whether the proposed exclusion reflects true product requirements. Do not alter past results solely to make the objective green. If classification was genuinely wrong, document correction, stakeholders' agreement, prior and new definitions, and historical comparability.

**Rollback** — Restore the previous measurement definition if the approved update unexpectedly hides real user impact.

**Verify** — Cross-check the measure against representative business transactions and report the difference between old and new views.

**Prevent** — Versioned SLI definitions, data quality tests and review process.

[implementing slos](https://sre.google/workbook/implementing-slos/) · [error budget policy](https://sre.google/workbook/error-budget-policy/) · [slo document](https://sre.google/workbook/slo-document/)

## Case SR412

[SR412 · The same alert keeps firing after an incident is marked resolved. What next?](../interview-questions/sre-scenarios-and-tricky.md#sr412)

**Scope** — An incident's service appears recovered, but pages continue.

**R/P · Evidence and commands** —

```bash
# Read-only example PromQL, print locally; execute only in an approved monitoring UI.
printf '%s\n' 'sum(rate(sli_bad_events_total[5m])) / sum(rate(sli_eligible_events_total[5m])) ; sum(rate(sli_bad_events_total[1h])) / sum(rate(sli_eligible_events_total[1h]))'
```

**Interpret** — Compare separate windows with counts and telemetry health; the long window may remain elevated after recovery.

**Mitigate · C** — Check whether it is long-window budget consumption, delayed telemetry, a genuinely recurring failure or an alert reset/routing problem. Compare short and long windows, current user outcomes and alert labels; coordinate with the on-call owner. If user impact persists, reopen/escalate; if only historical budget remains, use the agreed nonurgent reporting path.

**Rollback** — Revert an approved alert change if it suppresses a real ongoing failure.

**Verify** — Current user signals recover, alert behaves as designed and historical budget remains visible.

**Prevent** — Multi-window logic, recovery tests and runbook explaining alert reset conditions.

[monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [alerting on slos](https://sre.google/workbook/alerting-on-slos/) · [being on call](https://sre.google/sre-book/being-on-call/)
