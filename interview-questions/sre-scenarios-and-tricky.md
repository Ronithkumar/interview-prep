# SRE · 24 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/sre.md) · [Concepts](sre.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Measurement and budget interpretation](#topic-1) · 14 questions · [Scenarios](#sr401) / [Tricky questions](#sr501)
- [2. Service signals, release safeguards and sustainable operations](#topic-2) · 10 questions · [Scenarios](#sr406) / [Tricky questions](#sr509)

<a name="topic-1"></a>
## 1. Measurement and budget interpretation

**Scenarios**

<a name="sr401"></a>
### 1. The service meets availability but users complain. What next?

**Situation and task**

HTTP success remains above SLO, but customers report slow quote creation or incomplete results.

**Action**

Check affected users, routes and times. Compare end-to-end transaction success, p95/p99 latency and application-level correctness against the current request success check. Distinguish actual failures from blind spots in the SLI. If a release changed the affected cohort, use a safe approved mitigation and verify the user journey; then propose a latency or correctness SLO.

**Result to verify**

Representative quote transactions return correct results and latency improves in the affected cohort; track the old SLI alongside the proposed new one.

**Rollback boundary**

If a suspect release is supported by cohort evidence and compatible with existing data, restore the known-good version using change control.

**Follow-up — What if p95 is normal?**

Inspect p99, individual routes, locations, sample requests and correctness.

**Prevent recurrence**

User-journey monitoring, explicit good-event definition, cohort coverage and latency objective.

[Commands and interpretation](../cheatsheets/sre.md#case-sr401)

*References:* P0 · Original scenario · [implementing slos](https://sre.google/workbook/implementing-slos/) · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [histograms](https://prometheus.io/docs/practices/histograms/)

<a name="sr402"></a>
### 2. The budget is consumed early this month. What do you do?

**Situation and task**

A 30-day request SLO has already spent more than the agreed budget and the release team wants to proceed.

**Action**

Confirm denominator, objective, affected scope and data coverage. Assess whether impact is ongoing. Use the pre-agreed policy to pause risky releases if appropriate, allow separately approved mitigations or urgent security fixes, and assign reliability work. Communicate with product owners and set conditions to resume.

**Result to verify**

User impact returns to acceptable levels, budget trend is understood and policy-based resumption is agreed.

**Rollback boundary**

Abort an approved risky rollout if guardrails fail; use compatible rollback or forward fix according to the change plan.

**Follow-up — Does a green build override exhausted budget?**

No. Release quality and budget policy are independent checks.

**Prevent recurrence**

Maintain agreed policy, alert at significant burn, invest in causes of repeated losses.

[Commands and interpretation](../cheatsheets/sre.md#case-sr402)

*References:* P0 · Original scenario · [error budget policy](https://sre.google/workbook/error-budget-policy/) · [implementing slos](https://sre.google/workbook/implementing-slos/) · [alerting on slos](https://sre.google/workbook/alerting-on-slos/)

<a name="sr403"></a>
### 3. The error rate suddenly reaches 2% on a 99.9% SLO. How urgent is it?

**Situation and task**

A request-based service shows 2% bad events over recent windows.

**Action**

Allowed bad rate is 0.1%, so burn is 20. Assess counts, affected routes and whether both short and long windows indicate ongoing impact. A constant demand rate would exhaust a full 30-day budget in about 36 hours, but remaining budget and traffic are variable. Page if agreed urgent threshold and evidence support it, and mitigate the identified failure safely.

**Result to verify**

Bad-event fraction declines across short windows, request outcomes recover and longer-window budget records remain accurate.

**Rollback boundary**

Undo the approved causal change only when evidence supports reversal and data are compatible.

**Follow-up — How long if half of budget remains at the same representative traffic?**

Approximately 18 hours under the constant-rate approximation, not a forecast guarantee.

**Prevent recurrence**

Multi-window burn alerts, meaningful cohort dimensions and pre-release checks.

[Commands and interpretation](../cheatsheets/sre.md#case-sr403)

*References:* P0 · Original scenario · [alerting on slos](https://sre.google/workbook/alerting-on-slos/) · [implementing slos](https://sre.google/workbook/implementing-slos/)

<a name="sr404"></a>
### 4. One region is failing but the global SLO remains green. What next?

**Situation and task**

A low-volume region has high errors while global request-weighted success remains acceptable.

**Action**

Compare region-level good and total counts, scope of users, contractual requirements and the intended objective. Establish whether routing or dependency is isolated. Escalate the user-impacting region even if global aggregate is green. Use approved, capacity-aware mitigation rather than blindly moving traffic.

**Result to verify**

Affected region recovers; global and per-region latency, errors and capacity remain acceptable.

**Rollback boundary**

Reverse approved traffic movement if destination latency or saturation rises.

**Follow-up — Can a global target still be technically met?**

Yes, and the region may still need action; aggregate compliance does not erase impact.

**Prevent recurrence**

Critical cohort objectives, dashboards, alert routing and regional failure rehearsals.

[Commands and interpretation](../cheatsheets/sre.md#case-sr404)

*References:* P0 · Original scenario · [implementing slos](https://sre.google/workbook/implementing-slos/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/)

<a name="sr405"></a>
### 5. An SLO dashboard says 100% success but traffic has disappeared. What next?

**Situation and task**

No eligible traffic is recorded and the display renders a green success status.

**Action**

Treat the result as unknown. Compare request ingress, collection health, scrape timestamps and independent synthetic paths. Determine whether traffic truly stopped or instrumentation is missing, and mark data quality problems explicitly. Avoid relying on a fabricated zero-error rate for release decisions.

**Result to verify**

Collection and denominator integrity recover; compare expected and observed counts and annotate the gap.

**Rollback boundary**

Revert a known faulty telemetry change if approved and preserve independent evidence.

**Follow-up — When does zero traffic prove success?**

It does not prove a request-based objective because there were no measured eligible requests.

**Prevent recurrence**

Alert on missing series or scrape health, document zero traffic handling and test instrumentation.

[Commands and interpretation](../cheatsheets/sre.md#case-sr405)

*References:* P0 · Original scenario · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [implementing slos](https://sre.google/workbook/implementing-slos/) · [functions](https://prometheus.io/docs/prometheus/latest/querying/functions/)

<a name="sr411"></a>
### 6. A teammate suggests excluding failed requests from the denominator. What would you say?

**Situation and task**

A dashboard misses its target; a proposed definition change removes service-caused failures.

**Action**

Review the agreed good and eligible definitions and check whether the proposed exclusion reflects true product requirements. Do not alter past results solely to make the objective green. If classification was genuinely wrong, document correction, stakeholders' agreement, prior and new definitions, and historical comparability.

**Result to verify**

Cross-check the measure against representative business transactions and report the difference between old and new views.

**Rollback boundary**

Restore the previous measurement definition if the approved update unexpectedly hides real user impact.

**Follow-up — Can planned maintenance be excluded?**

Only if the agreed measure or contract defines it, and internal user-impact measurement can still track it.

**Prevent recurrence**

Versioned SLI definitions, data quality tests and review process.

[Commands and interpretation](../cheatsheets/sre.md#case-sr411)

*References:* P0 · Original scenario · [implementing slos](https://sre.google/workbook/implementing-slos/) · [error budget policy](https://sre.google/workbook/error-budget-policy/) · [slo document](https://sre.google/workbook/slo-document/)

**Tricky questions**

<a name="sr501"></a>
### 7. Can error budgets be converted directly to downtime?

**Interview answer**

Only for a suitable time-based availability objective. For a request-based SLO, allowed failure is measured in eligible requests, so a minute with heavy traffic can consume much more budget than a quiet hour. For a 30-day time-based target of 99.9%, the allowed unavailability is 43.2 minutes, assuming the defined window is exactly 30 days.

**Follow-up — Can I use 43.2 minutes for every calendar month?**

No; calendar months differ in length and the objective may be event-based.

*References:* P1 · Documentation-based · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [implementing slos](https://sre.google/workbook/implementing-slos/) · [embracing risk](https://sre.google/sre-book/embracing-risk/)

<a name="sr502"></a>
### 8. Is a 200 HTTP status always a successful request?

**Interview answer**

No. A response can contain wrong information, an application-level error, or a missing required result despite a 200 status. I would define good events in terms of user outcomes, possibly using a validated business metric or representative synthetic transaction. Status codes are useful evidence, not a universal guarantee.

**Follow-up — Can every individual business result be verified by monitoring?**

Not necessarily; use practical proxies with known coverage gaps.

*References:* P1 · Documentation-based · [implementing slos](https://sre.google/workbook/implementing-slos/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

<a name="sr503"></a>
### 9. If a service is available for 99.9% of time, does it meet a 99.9% request objective?

**Interview answer**

Not necessarily. The outage may happen at peak usage, when many requests fail, or during quiet periods, when very few requests fail. The measurements have different denominators. I report the objective using its agreed definition and show the other measure separately if helpful.

**Follow-up — Which one is always better?**

Neither; choose based on actual user interaction and contractual commitments.

*References:* P1 · Documentation-based · [embracing risk](https://sre.google/sre-book/embracing-risk/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

<a name="sr504"></a>
### 10. Should a failed request retried successfully count as one good event?

**Interview answer**

It depends on the boundary. If the objective tracks end-user transactions, a retry that finishes within the user contract could count as one good transaction. At the dependency attempt boundary, the failed attempt is a separate bad event. I define the unit clearly and use both signals to identify reliability problems.

**Follow-up — Could retries hide resource pressure?**

Yes; monitor attempt rates, latency and saturation.

*References:* P1 · Documentation-based · [implementing slos](https://sre.google/workbook/implementing-slos/) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)

<a name="sr505"></a>
### 11. Can you average availability percentages from several regions?

**Interview answer**

Only if equal weighting matches the intended objective, such as equal-sized groups. For event-based global availability I sum all good events divided by all eligible events. An unweighted mean distorts regions with different request counts. I would still report region-specific outcomes so a small region is visible.

**Follow-up — What if there are no eligible events in a region?**

Report undefined or follow the documented zero-traffic policy; do not fabricate 100%.

*References:* P1 · Documentation-based · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [implementing slos](https://sre.google/workbook/implementing-slos/)

<a name="sr506"></a>
### 12. Does a healthy monthly SLO mean an ongoing incident is harmless?

**Interview answer**

No. A large historical volume of good events can mask a current wave of failures. I inspect short-window burn and actual current user impact, then escalate according to severity. The monthly objective helps quantify cumulative impact; it does not replace real-time incident response.

**Follow-up — Can short windows also mislead?**

Yes, especially with small samples, so check counts and corroborating signals.

*References:* P1 · Documentation-based · [alerting on slos](https://sre.google/workbook/alerting-on-slos/) · [implementing slos](https://sre.google/workbook/implementing-slos/)

<a name="sr507"></a>
### 13. Can a low average latency prove the tail is healthy?

**Interview answer**

No. A mean can stay low when a small fraction of requests take far longer. I inspect p95/p99 or a latency-threshold fraction and its count, often broken down by route. I also check measurement boundaries to avoid missing client-side waiting.

**Follow-up — Should failed requests be excluded from latency charts entirely?**

Keep failure latency separate or define eligibility explicitly; fast failures can distort combined latency.

*References:* P1 · Documentation-based · [histograms](https://prometheus.io/docs/practices/histograms/) · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/)

<a name="sr508"></a>
### 14. Is a missed SLO always an SLA breach?

**Interview answer**

No. An internal objective and customer agreement can have different thresholds, windows, exclusions and measurement locations. I would report the SLO miss, then independently calculate the contract-defined SLA result before making a statement about obligations.

**Follow-up — Can an SLA breach occur even when a different internal SLO meets target?**

Yes, if the internal measure misses the contractual condition.

*References:* P1 · Documentation-based · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [implementing slos](https://sre.google/workbook/implementing-slos/)

<a name="topic-2"></a>
## 2. Service signals, release safeguards and sustainable operations

**Scenarios**

<a name="sr406"></a>
### 15. A downstream API fails often. How do you protect the user-facing service?

**Situation and task**

A required downstream dependency's failures rise; the user-facing journey may retry or fall back.

**Action**

First measure end-to-end effect and dependency call rates, timeouts, retry amplification and contract. Determine whether the dependency is mandatory or optional. Bound retries and concurrency, allow safe degradation only if correctness and business requirements permit, and coordinate with dependency owners. Do not automatically roll back a component without evidence.

**Result to verify**

Successful user journeys and acceptable tail latency recover while retry volume and dependency saturation normalize.

**Rollback boundary**

Reverse a newly enabled fallback or retry setting if incorrect results, queue pressure or failure worsens.

**Follow-up — Can a fallback be good if it returns stale data?**

Only if the formal user outcome and product requirements allow that freshness.

**Prevent recurrence**

Timeout budgets, bounded retry policies, dependency SLOs, load testing and fallback correctness checks.

[Commands and interpretation](../cheatsheets/sre.md#case-sr406)

*References:* P0 · Original scenario · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/) · [handling overload](https://sre.google/sre-book/handling-overload/) · [implementing slos](https://sre.google/workbook/implementing-slos/) · [E91](../research/INTERVIEW-EXPERIENCES.md#e91)

<a name="sr407"></a>
### 16. The on-call gets many duplicate alerts. What should change?

**Situation and task**

A single service incident triggers dozens of near-identical pages.

**Action**

Review representative alert instances, grouping labels, routes and action taken. Keep user-impact pages and improve grouping and inhibition for genuinely related downstream alerts. Tune noisy thresholds using historical incidents; use short time-limited maintenance silences only as authorized. Check other independent failures still alert.

**Result to verify**

Replay synthetic and historical conditions in a test environment; one coherent page appears for the incident and separate incidents remain visible.

**Rollback boundary**

Undo rule or routing updates if an independent actionable alert disappears.

**Follow-up — Does grouping mean underlying alerts are deleted?**

No; grouping manages notification delivery, not necessarily the underlying alert state.

**Prevent recurrence**

Alert rule review, runbook ownership, per-rotation alert metrics and test routing.

[Commands and interpretation](../cheatsheets/sre.md#case-sr407)

*References:* P0 · Original scenario · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [alerting on slos](https://sre.google/workbook/alerting-on-slos/) · [alertmanager](https://prometheus.io/docs/alerting/latest/alertmanager/) · [being on call](https://sre.google/sre-book/being-on-call/)

<a name="sr408"></a>
### 17. A customer-facing canary has high latency but overall service is healthy. What now?

**Situation and task**

A small release cohort has worse p95/p99 while the baseline is healthy.

**Action**

Verify the candidate and control see comparable traffic and that sample count is sufficient. Compare route and cohort latency thresholds, error rate and user outcome. Stop promotion when the agreed threshold is breached. Recover with approved compatible rollback if needed, investigate changes and retest before increasing traffic.

**Result to verify**

Candidate exposure stops or known-good traffic resumes; affected cohort improves and baseline remains safe.

**Rollback boundary**

Revert only the authorized canary exposure if guardrail breach persists; handle incompatible data separately.

**Follow-up — Why not wait until global SLO fails?**

A small canary can harm its users while aggregate metrics hide it.

**Prevent recurrence**

Representative canary cohorts, guardrail tests and version-tagged telemetry.

[Commands and interpretation](../cheatsheets/sre.md#case-sr408)

*References:* P0 · Original scenario · [canarying releases](https://sre.google/workbook/canarying-releases/) · [implementing slos](https://sre.google/workbook/implementing-slos/) · [histograms](https://prometheus.io/docs/practices/histograms/) · [E92](../research/INTERVIEW-EXPERIENCES.md#e92)

<a name="sr409"></a>
### 18. The team spends three hours daily on a manual report. What would you do?

**Situation and task**

An operations task consumes recurring engineer time and frequently needs corrections.

**Action**

Measure time, reasons for corrections, manual input, downstream consumers and required approval. Prioritize automating the repetitive steps with validation, retries bounded by idempotency, clear ownership and a manual fallback. Test on synthetic data before approved rollout, and measure time and correctness after adoption.

**Result to verify**

Correctness matches approved reference reports, failures are visible and recurring engineer-hours decline.

**Rollback boundary**

Use the documented manual procedure if automation produces invalid output.

**Follow-up — Is saving 15 hours each week guaranteed?**

No; estimate total adoption and ongoing maintenance cost; measure actual value.

**Prevent recurrence**

Test fixtures, monitoring, documentation and clear handover.

[Commands and interpretation](../cheatsheets/sre.md#case-sr409)

*References:* P0 · Original scenario · [eliminating toil](https://sre.google/sre-book/eliminating-toil/) · [eliminating toil](https://sre.google/workbook/eliminating-toil/)

<a name="sr410"></a>
### 19. Peak demand is approaching and current utilization seems low. What do you check?

**Situation and task**

A business event is expected to double demand; average CPU is low.

**Action**

Check peak request profiles, sustainable throughput per instance at acceptable latency, dependency capacity, pools, queue depth, failure reserves and readiness delays. Use a controlled nonproduction load rehearsal with a realistic request mix. Prepare approved capacity changes and safe demand controls before the event.

**Result to verify**

Successful throughput and latency objectives stay healthy during peak assumptions and recovery; dependency queues remain bounded.

**Rollback boundary**

Reverse approved capacity or rate-limit changes if verified dependency saturation or customer errors worsen.

**Follow-up — Is average CPU sufficient?**

No; useful throughput and bottleneck headroom are more important.

**Prevent recurrence**

Capacity forecasts, performance baselines, failure reserves and warm-up planning.

[Commands and interpretation](../cheatsheets/sre.md#case-sr410)

*References:* P0 · Original scenario · [non abstract design](https://sre.google/workbook/non-abstract-design/) · [handling overload](https://sre.google/sre-book/handling-overload/) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)

<a name="sr412"></a>
### 20. The same alert keeps firing after an incident is marked resolved. What next?

**Situation and task**

An incident's service appears recovered, but pages continue.

**Action**

Check whether it is long-window budget consumption, delayed telemetry, a genuinely recurring failure or an alert reset/routing problem. Compare short and long windows, current user outcomes and alert labels; coordinate with the on-call owner. If user impact persists, reopen/escalate; if only historical budget remains, use the agreed nonurgent reporting path.

**Result to verify**

Current user signals recover, alert behaves as designed and historical budget remains visible.

**Rollback boundary**

Revert an approved alert change if it suppresses a real ongoing failure.

**Follow-up — Should we reset the error budget to stop the alert?**

No; fix the notification logic if wrong, retain true budget history.

**Prevent recurrence**

Multi-window logic, recovery tests and runbook explaining alert reset conditions.

[Commands and interpretation](../cheatsheets/sre.md#case-sr412)

*References:* P0 · Original scenario · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [alerting on slos](https://sre.google/workbook/alerting-on-slos/) · [being on call](https://sre.google/sre-book/being-on-call/)

**Tricky questions**

<a name="sr509"></a>
### 21. Does high CPU always mean poor reliability?

**Interview answer**

No. High utilization can be efficient and stable if useful throughput and latency stay acceptable. I would look at saturation, resource throttling, queue growth, failed requests and how much headroom remains. A resource can be near exhaustion even if overall CPU is low.

**Follow-up — What evidence would make CPU urgent?**

Sustained saturation or imminent exhaustion with actionable user or service risk.

*References:* P1 · Documentation-based · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [handling overload](https://sre.google/sre-book/handling-overload/)

<a name="sr510"></a>
### 22. Can an error budget authorize deliberately causing failures?

**Interview answer**

No. It is a way to manage acceptable reliability risk, not permission to waste customer trust or violate policies. Releases still need normal change controls and safety checks. Deliberate fault testing requires separate authorization and appropriate isolated environments or well-governed experiments.

**Follow-up — Does a healthy budget remove approval requirements?**

No.

*References:* P1 · Documentation-based · [error budget policy](https://sre.google/workbook/error-budget-policy/) · [embracing risk](https://sre.google/sre-book/embracing-risk/) · [canarying releases](https://sre.google/workbook/canarying-releases/)

<a name="sr511"></a>
### 23. Does blameless postmortem mean ignoring a bad decision?

**Interview answer**

No. It means understanding conditions, knowledge and system safeguards behind a decision without stopping at personal blame. A review should honestly describe errors, verify evidence and assign accountable corrective actions. This helps the next engineer avoid the same trap.

**Follow-up — Should a postmortem list only the technical trigger?**

No; detection, communication, contributing conditions and recovery can all matter.

*References:* P1 · Documentation-based · [postmortem culture](https://sre.google/sre-book/postmortem-culture/)

<a name="sr512"></a>
### 24. Is zero alert count a sign of a healthy service?

**Interview answer**

Not on its own. It may mean the service is healthy, but it may also mean monitoring stopped, routing is wrong, or alert thresholds are ineffective. I check coverage, scrape and notification health, independent synthetic signals and whether recent interruptions were detected. A quiet on-call rotation should come from good engineering, not blindness.

**Follow-up — Can testing an alert prove every possible failure is covered?**

No; it proves a specific tested path.

*References:* P1 · Documentation-based · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [alertmanager](https://prometheus.io/docs/alerting/latest/alertmanager/) · [being on call](https://sre.google/sre-book/being-on-call/)

## Labs

Run `python3 tools/check_sre_fixtures.py` locally, Python standard library only. All data are synthetic; no real monitoring services or production access.

### Lab 1 — Measure the actual success ratio
For one million eligible requests and a 99.9% target, determine the budget and which failure count breaches the SLO. Compare global request-weighted and unweighted regional success; decide how zero traffic should be reported.
**Acceptance criteria**
Exactly 1,000 bad events are budgeted; 1,001 breach. 999 good out of 1,010 equals about 98.91%, not the mean of the two region percentages. Zero eligible events is undefined. Run the check; 6 assertions.


### Lab 2 — Calculate burn and downtime
Calculate the burn rate for 1% and 2% bad events against a 99.9% objective. Approximate full-budget exhaustion under constant traffic, and compare 30- and 31-day time-based allowances.
**Acceptance criteria**
Burn rates 10 and 20; at burn 20 the illustrative full 30-day budget lasts 36 hours at constant traffic. Time-based allowances 43.2 and 44.64 minutes respectively. Event-based budgets cannot be converted directly to minutes. Run 6 assertions.


### Lab 3 — Simulate multi-window alert decisions
Given short/long burns of (20,15), (20,10), (5,20), (unknown,20) or (14.4,14.4), predict the output of the example strict greater-than 14.4 rule.
**Acceptance criteria**
Only the first pair triggers this specific rule. Missing data needs a separate visibility alert. The example does not emulate Prometheus, traffic-volume effects or routing. Run 5 assertions.


### Lab 4 — Dependency assumptions and toil
Determine the theoretical success probability of two required independent serial services each at 99.9% and estimate weekly time spent on a ten-minute repetitive task performed 30 times.
**Acceptance criteria**
99.8001% only under the independent serial assumptions; five hours of manual effort weekly. Neither proves observed service reliability or actual automation savings. Run 2 assertions.



[Home](../README.md) · [Concepts](sre.md) · [Scenarios and tricky](sre-scenarios-and-tricky.md) · [Debug](../cheatsheets/sre.md)
