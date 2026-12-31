# Incident management and RCA · 24 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/sre-incidents.md) · [Concepts](sre-incidents.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Incident coordination and user-impact response](#topic-1) · 11 questions · [Scenarios](#ir401) / [Tricky questions](#ir503)
- [2. Recovery, causal analysis and recurrence prevention](#topic-2) · 13 questions · [Scenarios](#ir404) / [Tricky questions](#ir501)

<a name="topic-1"></a>
## 1. Incident coordination and user-impact response

**Scenarios**

<a name="ir401"></a>
### 1. Several engineers want to change production at once. What do you do?

**Situation and task**

During a user-impacting incident, several teams propose different production fixes.

**Action**

Establish the incident commander and one coordinated change owner. Allow parallel read-only investigation, document competing hypotheses and select one minimal reversible mitigation based on evidence and authorization. State expected effect and abort criteria, communicate what is being changed, and record results before another intervention.

**Result to verify**

Affected transactions recover, owners confirm the change status, and timestamped evidence supports what happened.

**Rollback boundary**

If the approved change worsens impact, stop and return to the last safe state when compatible; coordinate any alternate recovery path.

**Follow-up — Can independent changes proceed concurrently?**

Only if their scopes and interactions are understood, coordinated and authorized; avoid conflicting interventions.

**Prevent recurrence**

Clear change ownership, role rehearsals, reversible rollout patterns and shared incident record.

[Commands and interpretation](../cheatsheets/sre-incidents.md#case-ir401)

*References:* P0 · Original scenario · [managing incidents](https://sre.google/sre-book/managing-incidents/) · [incident response](https://sre.google/workbook/incident-response/) · [canarying releases](https://sre.google/workbook/canarying-releases/)

<a name="ir402"></a>
### 2. An API begins returning widespread 5xx errors. How do you lead the investigation?

**Situation and task**

A quote API suddenly has high 5xx error rate across several clients.

**Action**

Verify impact from request metrics and representative customer journeys. Declare severity, assign owners and compare time, route, version and region with healthy cohorts. Inspect load balancer target responses, application errors, dependency health and recent changes. Prioritize the safest evidence-supported mitigation while recording the timeline and updating stakeholders.

**Result to verify**

Successful transaction rate, errors and latency recover; compare results across previously affected cohorts.

**Rollback boundary**

Revert a verified regression using the approved change plan if the previous version is compatible; otherwise use coordinated forward mitigation.

**Follow-up — What if 5xx errors began before the recent release?**

Treat the deployment hypothesis as weaker and investigate the earlier change or dependency.

**Prevent recurrence**

Actionable alerts, dependency instrumentation, release guardrails and testable incident playbook.

[Commands and interpretation](../cheatsheets/sre-incidents.md#case-ir402)

*References:* P0 · Original scenario · [effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/) · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [managing incidents](https://sre.google/sre-book/managing-incidents/) · [E98](../research/INTERVIEW-EXPERIENCES.md#e98)

<a name="ir403"></a>
### 3. Users report latency during peak hours but no alert has fired. What next?

**Situation and task**

Customers report slow transactions at peak demand while availability remains green.

**Action**

Confirm actual journey latency and affected scope. Compare current and normal demand, percentiles, queue depth and downstream resource saturation, checking whether alert definitions miss tail latency or correct transactions. Escalate based on customer impact, not alert count. Coordinate safe demand relief or capacity mitigation with dependency owners as supported by evidence.

**Result to verify**

Affected journey meets latency and correctness expectations; queues drain and telemetry captures the prior symptom.

**Rollback boundary**

Reverse approved capacity or throttling changes if user errors or dependency pressure worsen.

**Follow-up — Should you enlarge every connection pool immediately?**

No. That can overload downstream systems; measure bottleneck and useful throughput.

**Prevent recurrence**

Latency SLO, alert coverage review, capacity rehearsals and cohort dashboards.

[Commands and interpretation](../cheatsheets/sre-incidents.md#case-ir403)

*References:* P0 · Original scenario · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/) · [handling overload](https://sre.google/sre-book/handling-overload/) · [E97](../research/INTERVIEW-EXPERIENCES.md#e97)

<a name="ir405"></a>
### 4. Your shift is ending while a severe outage is still active. What do you do?

**Situation and task**

The current primary responder has reached the scheduled handoff.

**Action**

Prepare concise current impact and severity, timeline, hypotheses, tests, in-flight changes, change owner, rollback and next update. Introduce the incoming responder in the shared channel and have them confirm explicit acceptance and access. Ensure no open action loses ownership. Stay involved until agreed transfer or escalate staffing gap.

**Result to verify**

Incident record shows new responsible owner and next decisions, with all actions assigned and stakeholders informed.

**Rollback boundary**

If incoming owner cannot accept, coordinate backup coverage rather than silently leaving.

**Follow-up — Does clock time alone transfer ownership?**

No. Confirm explicit acceptance and role assignment.

**Prevent recurrence**

Handoff template, documented backups and regular rotation rehearsal.

[Commands and interpretation](../cheatsheets/sre-incidents.md#case-ir405)

*References:* P0 · Original scenario · [being on call](https://sre.google/sre-book/being-on-call/) · [incident response](https://sre.google/workbook/incident-response/) · [managing incidents](https://sre.google/sre-book/managing-incidents/)

<a name="ir406"></a>
### 5. Two alerts appear in different services at the same time. How do you decide if they are connected?

**Situation and task**

API latency and payment dependency errors rise during the same interval.

**Action**

Compare affected user journeys, shared dependencies, timestamps and change history. Identify whether one failure explains both, or separate incidents happened concurrently. Establish owners for both technical investigations and coordinate common changes; do not merge solely because metrics rise together. If evidence supports shared cause, use coordinated command and mitigate the shared boundary.

**Result to verify**

Both journeys recover, and the evidence supports shared or independent incident classification.

**Rollback boundary**

Undo any approved shared mitigation if it worsens an independently healthy service.

**Follow-up — Does identical timing prove one root cause?**

No. It is a hypothesis, not proof.

**Prevent recurrence**

Dependency maps, consistent timelines and cross-service alert grouping with clear rules.

[Commands and interpretation](../cheatsheets/sre-incidents.md#case-ir406)

*References:* P0 · Original scenario · [managing incidents](https://sre.google/sre-book/managing-incidents/) · [effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)

<a name="ir407"></a>
### 6. A dependency team says its dashboard is green but your users still fail. What do you do?

**Situation and task**

Your API experiences dependency timeouts, while the owning team's global metrics appear normal.

**Action**

Gather specific affected request examples, times, endpoint or tenant scope and client-side errors. Verify network path, timeouts, sampling and dependency metric definition. Ask the dependency team to compare the exact cohort and trace evidence instead of arguing over different dashboards. Mitigate the user journey safely while owners investigate together.

**Result to verify**

Affected request paths succeed and dependency and client measures agree about recovery.

**Rollback boundary**

Reverse an approved fallback if it violates business correctness or increases pressure.

**Follow-up — Could both teams be correct?**

Yes, a global dependency metric may hide a small affected cohort or client-side network failure.

**Prevent recurrence**

Cross-team service contracts, request correlation and cohort-aware monitoring.

[Commands and interpretation](../cheatsheets/sre-incidents.md#case-ir407)

*References:* P0 · Original scenario · [effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [incident response](https://sre.google/workbook/incident-response/)

<a name="ir409"></a>
### 7. A manager asks for an exact restoration ETA before the cause is known. What do you say?

**Situation and task**

During an outage, stakeholders request a restoration promise that engineers cannot substantiate.

**Action**

State current verified impact, mitigation being evaluated, known constraints and uncertainty. Give the next update time rather than an invented ETA. If an approved recovery action has a reliable expected completion, communicate a qualified estimate and dependencies. Keep internal investigation and approved external updates coordinated.

**Result to verify**

Updates remain accurate; stakeholder expectations reflect actual status and recovery confirmation is timely.

**Rollback boundary**

If a proposed recovery approach fails, communicate changed plan and conditions instead of promising a new arbitrary time.

**Follow-up — Is it acceptable to say we do not know yet?**

Yes, if accompanied by known facts, actions and next update time.

**Prevent recurrence**

Communication templates, agreed update cadence and rehearsed escalation.

[Commands and interpretation](../cheatsheets/sre-incidents.md#case-ir409)

*References:* P0 · Original scenario · [incident response](https://sre.google/workbook/incident-response/) · [managing incidents](https://sre.google/sre-book/managing-incidents/)

**Tricky questions**

<a name="ir503"></a>
### 8. Does an incident have to be severe enough to miss an SLO before it is declared?

**Interview answer**

No. Individual critical users, a growing incident or a data integrity risk can justify declaring before an objective is breached. The cumulative SLO is evidence, not a substitute for severity and operational judgment. Follow the organization's declaration criteria.

**Follow-up — Can severity decrease later?**

Yes; reassess when scope and verified impact change.

*References:* P1 · Documentation-based · [managing incidents](https://sre.google/sre-book/managing-incidents/) · [incident response](https://sre.google/workbook/incident-response/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

<a name="ir505"></a>
### 9. Does a passing health check mean users can use the service?

**Interview answer**

No. The health check might only prove that a process responds while database calls, authorization, business calculations or certain regions fail. I verify representative transactions and indicators from the affected cohort to establish actual recovery.

**Follow-up — Are health checks useless then?**

No; they are useful signals with defined scope, not full user experience guarantees.

*References:* P1 · Documentation-based · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

<a name="ir506"></a>
### 10. Do you need a complete RCA before restoring service?

**Interview answer**

No. Restore users safely and preserve sufficient evidence. Deep causal analysis can continue after service recovery. I don't delay a justified reversible mitigation solely to complete a perfect explanation. I document what was known at the time of decisions.

**Follow-up — What if a proposed mitigation risks losing critical evidence?**

Escalate and coordinate restoration with the authorized investigation owners.

*References:* P1 · Documentation-based · [managing incidents](https://sre.google/sre-book/managing-incidents/) · [effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/) · [postmortem culture](https://sre.google/sre-book/postmortem-culture/)

<a name="ir507"></a>
### 11. Should customers be told the suspected root cause immediately?

**Interview answer**

Share approved confirmed facts about impact and response, not unsupported technical conclusions. A suspected cause can be labeled uncertainty in appropriate internal communication. External updates should be coordinated with the communications owner and policy.

**Follow-up — Can you share an estimated next update without an ETA?**

Yes; a clear update cadence is helpful even when restoration time is unknown.

*References:* P1 · Documentation-based · [incident response](https://sre.google/workbook/incident-response/) · [managing incidents](https://sre.google/sre-book/managing-incidents/)

<a name="topic-2"></a>
## 2. Recovery, causal analysis and recurrence prevention

**Scenarios**

<a name="ir404"></a>
### 12. A recent deployment is suspected, but database migrations are irreversible. What now?

**Situation and task**

Version B increases errors after a schema change; version A may not understand current state.

**Action**

Confirm scope and exact artifact/config/schema versions. Stop further promotion if authorized and involve release and data owners. Check whether the previous version is genuinely compatible with current schema and writes. If not, prefer an approved forward fix, compatible configuration or isolation of the affected route rather than blindly rolling back.

**Result to verify**

Representative reads/writes succeed, data consistency is verified, previous failure conditions are absent and rollout state is recorded.

**Rollback boundary**

Do not run reverse migration without validated recovery plan, authority and data preservation. Restore only independently compatible components where safe.

**Follow-up — Can you roll back code only?**

Only if compatibility with current data and dependent services is proven.

**Prevent recurrence**

Backward-compatible migrations, tested rollback and business invariants in release checks.

[Commands and interpretation](../cheatsheets/sre-incidents.md#case-ir404)

*References:* P0 · Original scenario · [canarying releases](https://sre.google/workbook/canarying-releases/) · [effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/) · [managing incidents](https://sre.google/sre-book/managing-incidents/)

<a name="ir408"></a>
### 13. A recurring incident recovers after restarting a service every week. How do you stop recurrence?

**Situation and task**

A service often becomes unresponsive and an approved restart restores it temporarily.

**Action**

Treat restart as a workaround, not the established cause. Compare prior incident timelines, memory/connection growth, resource limits, release history and relevant stack or logs while preserving sufficient evidence before restart when safe. Open a tracked problem investigation. Implement and test a durable fix or detection safeguard addressing the demonstrated mechanism.

**Result to verify**

Recurrence mechanism is reproduced in isolation and corrected; observe representative load and sustained service behavior over an agreed period.

**Rollback boundary**

Retain approved recovery procedure if a proposed fix causes new impact; use compatible rollback only.

**Follow-up — Does restarting prove a memory leak?**

No. It resets many kinds of state; verify the actual failure mechanism.

**Prevent recurrence**

Track patterns, remove repetitive work, add regression tests and explicit action owners.

[Commands and interpretation](../cheatsheets/sre-incidents.md#case-ir408)

*References:* P0 · Original scenario · [postmortem culture](https://sre.google/sre-book/postmortem-culture/) · [postmortem culture](https://sre.google/workbook/postmortem-culture/) · [ops07 bp01](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops07-bp01.html)

<a name="ir410"></a>
### 14. A dashboard seems recovered but backlog and failed transactions remain. Can you close the incident?

**Situation and task**

Live request error rate improves after mitigation, while earlier transaction backlog remains.

**Action**

Check full business recovery criteria, not only fresh traffic. Coordinate with the data and service owners to verify whether pending work can be safely processed, whether duplicate or partial effects exist, and whether queues are draining within limits. Keep incident active or communicate a residual recovery phase according to policy. Do not replay blindly.

**Result to verify**

Live and delayed transactions meet agreed correctness, latency and backlog criteria; unresolved cases have owners.

**Rollback boundary**

Pause approved backlog replay if duplicate, integrity or dependency saturation checks fail.

**Follow-up — Does normal 5xx rate alone prove recovery?**

No; prior failed or queued transactions may still require action.

**Prevent recurrence**

End-to-end reconciliation, idempotent processing, backlog metrics and closure checklist.

[Commands and interpretation](../cheatsheets/sre-incidents.md#case-ir410)

*References:* P0 · Original scenario · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [managing incidents](https://sre.google/sre-book/managing-incidents/)

<a name="ir411"></a>
### 15. The RCA says human error caused the incident. What would you improve?

**Situation and task**

An operator entered an incorrect production setting; the draft review blames the individual.

**Action**

Ask what made the action possible and reasonable: unclear procedure, missing validation, misleading UI, excessive permissions, weak review or monitoring. Verify which conditions actually contributed using evidence. Document the action factually, then prioritize a guardrail such as tested configuration validation and safer rollout with measurable follow-up.

**Result to verify**

A synthetic invalid configuration is rejected; legitimate change still works; corrective actions have owners and evidence.

**Rollback boundary**

If an approved safeguard introduces unwanted failures, use a safe alternative and retain appropriate protection while fixing it.

**Follow-up — Does blameless mean ignoring responsibility?**

No. It focuses responsibility on evidence and durable action instead of personal accusation.

**Prevent recurrence**

Blameless reviews, validated defaults, scoped permissions and rehearsal.

[Commands and interpretation](../cheatsheets/sre-incidents.md#case-ir411)

*References:* P0 · Original scenario · [postmortem culture](https://sre.google/sre-book/postmortem-culture/) · [postmortem culture](https://sre.google/workbook/postmortem-culture/) · [five whys](https://asq.org/quality-resources/five-whys) · [ops07 bp01](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops07-bp01.html) · [E96](../research/INTERVIEW-EXPERIENCES.md#e96)

<a name="ir412"></a>
### 16. You suspect customer data was modified incorrectly during an outage. What now?

**Situation and task**

A rollback restored API availability but a potential integrity issue remains.

**Action**

Declare the appropriate separate risk and escalate immediately to authorized data/security owners. Preserve relevant evidence within approved systems, limit risky writes or conflicting recovery according to approved procedures, and establish authoritative data state and business invariants. Coordinate restoration and communication through authorized channels; do not run broad repair scripts blindly.

**Result to verify**

Data owners verify consistency and business transactions; incident communications reflect any remaining impact; evidence handling follows policy.

**Rollback boundary**

Stop any approved repair or cutover on failed integrity checks; preserve authoritative data and evidence.

**Follow-up — Can availability recovery close the integrity issue?**

No. Data impact and recovery require independent verification.

**Prevent recurrence**

Data-integrity checks, reversible migrations, tested recovery plans and clear access controls.

[Commands and interpretation](../cheatsheets/sre-incidents.md#case-ir412)

*References:* P0 · Original scenario · [final](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · [managing incidents](https://sre.google/sre-book/managing-incidents/) · [responding to events](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/responding-to-events.html)

**Tricky questions**

<a name="ir501"></a>
### 17. Does the last deployment automatically become the root cause?

**Interview answer**

No. Timing creates a hypothesis. I compare affected and healthy versions, dependency behavior, configuration and earlier events. If a safe rollback restores service, that strengthens a release-related hypothesis, but may not identify the exact mechanism. A credible RCA needs supporting evidence and must consider alternatives.

**Follow-up — Can the most recent change be unrelated?**

Yes; it may coincide with an independent dependency or demand problem.

*References:* P1 · Documentation-based · [effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/) · [postmortem culture](https://sre.google/sre-book/postmortem-culture/) · [canarying releases](https://sre.google/workbook/canarying-releases/)

<a name="ir502"></a>
### 18. Does the highest CPU metric identify the failing component?

**Interview answer**

No. It can be a symptom of retry loops or legitimate demand, not the cause. I compare useful throughput, errors, queues, dependency health and other measurements before concluding bottleneck location. A low CPU component may still be blocked on an exhausted pool.

**Follow-up — Should you scale it immediately?**

Only when evidence and approved change control support that mitigation.

*References:* P1 · Documentation-based · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/)

<a name="ir504"></a>
### 19. Is restarting a failed service always the fastest safe solution?

**Interview answer**

No. It can remove evidence, interrupt transactions, empty caches or add load to dependencies. I inspect minimal evidence and choose a known supported recovery step when conditions are appropriate. Sometimes replacing an unhealthy stateless component is safer than attempting repair, but stateful risks need additional care.

**Follow-up — Is a restart ever reasonable?**

Yes, when the approved runbook and observed failure support it and verification is planned.

*References:* P1 · Documentation-based · [effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/) · [managing incidents](https://sre.google/sre-book/managing-incidents/) · [responding to events](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/responding-to-events.html)

<a name="ir508"></a>
### 20. Does a rollback always prove the exact failure mechanism?

**Interview answer**

No. Recovery after rollback strengthens evidence that a change or combination of changes was related. It may also reset state or change traffic. I need additional comparisons or reproduction to identify the mechanism and contributing conditions.

**Follow-up — Can rollback itself fail?**

Yes; configuration, data compatibility and other dependencies can block recovery.

*References:* P1 · Documentation-based · [effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/) · [postmortem culture](https://sre.google/sre-book/postmortem-culture/) · [canarying releases](https://sre.google/workbook/canarying-releases/)

<a name="ir509"></a>
### 21. Does a blameless postmortem forbid naming decisions or mistakes?

**Interview answer**

No. A review should accurately record decisions, conditions and outcomes. Blameless means not reducing the explanation to personal fault, and seeking system improvements. Accountability remains through clear ownership and action follow-through.

**Follow-up — Should sensitive details be posted to every team?**

No; follow evidence access and privacy requirements.

*References:* P1 · Documentation-based · [postmortem culture](https://sre.google/sre-book/postmortem-culture/) · [postmortem culture](https://sre.google/workbook/postmortem-culture/)

<a name="ir510"></a>
### 22. Does Five Whys require exactly five answers and one root cause?

**Interview answer**

No. It is a questioning technique to explore causal conditions. Some incidents have multiple branches, and evidence may stop before or after five questions. I document uncertainty rather than generating a forced story and choose actions based on substantiated findings.

**Follow-up — What is a useful alternative when several factors interact?**

A causal map or timeline that shows relationships and contributing conditions.

*References:* P1 · Documentation-based · [five whys](https://asq.org/quality-resources/five-whys) · [postmortem culture](https://sre.google/workbook/postmortem-culture/)

<a name="ir511"></a>
### 23. If recovery is fast, does the incident not need follow-up?

**Interview answer**

Not necessarily. A fast recovery can conceal a recurring weakness, near miss or substantial user impact. Use the organization's review criteria and consider severity, repeat risk and lessons. A small corrective action may prevent repeated incidents even when mitigation was easy.

**Follow-up — Is ticket closure proof a corrective action works?**

No; verify with a regression check or appropriate outcome measure.

*References:* P1 · Documentation-based · [ops07 bp01](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops07-bp01.html) · [postmortem culture](https://sre.google/workbook/postmortem-culture/)

<a name="ir512"></a>
### 24. Is MTTR always calculated using the same timestamps?

**Interview answer**

No. MTTR can refer to mean time to restore, repair, respond or resolve depending on the organization. DORA's failed deployment recovery time is specifically tied to failed changes. I define the start, end, incident population and aggregation method before comparing metrics.

**Follow-up — Can I compare a recovery metric across teams without checking definitions?**

No. Different definitions and incident populations can make the comparison misleading.

*References:* P1 · Documentation-based · [ops_evolve_ops_perform_rca_process](https://docs.aws.amazon.com/wellarchitected/2025-02-25/framework/ops_evolve_ops_perform_rca_process.html) · [ops07 bp01](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops07-bp01.html) · [dora metrics](https://dora.dev/guides/dora-metrics/)

## Labs

Run `python3 tools/check_incident_fixtures.py` locally. Fictional incidents only; no production services or credentials.

### Lab 1 — Build an incident timeline
Timeline: impact 10:00 UTC, detection 10:04, response engaged 10:10, mitigation started 10:20, recovery 10:34. Compute each interval and label its start/end instead of relying on an ambiguous MTTR acronym.
**Acceptance criteria** Detection delay 4 min; detection-to-engagement 6 min; engagement-to-mitigation 10 min; impact-to-recovery 34 min; mitigation-to-recovery 14 min. Five assertions.

### Lab 2 — Transfer incident ownership
Review a fictional handoff and identify whether incoming ownership, impact, active change, abort/rollback and next update are documented.
**Acceptance criteria** Complete accepted handoff passes; three missing-field variants fail. Four assertions. A written field does not substitute for real acknowledgement.

### Lab 3 — Verify recovery
Decide whether to close when the user journey, backlog, integrity, sustained observation or ownership confirmation fails.
**Acceptance criteria** Only all five present permits closure in this synthetic policy. Six assertions. Real criteria are set by service owners.

### Lab 4 — Turn findings into corrective actions
A fictional configuration error lacked a validation check; write a specific action, owner, due date and regression validation.
**Acceptance criteria** Complete record passes; missing owner or validation fails. Three assertions. No causal proof is established by field completeness.

[Home](../README.md) · [Concepts](sre-incidents.md) · [Scenarios and tricky](sre-incidents-scenarios-and-tricky.md) · [Debug](../cheatsheets/sre-incidents.md)
