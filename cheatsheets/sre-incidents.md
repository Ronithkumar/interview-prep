# Incident management and RCA · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/sre-incidents.md) · [Scenarios](../interview-questions/sre-incidents-scenarios-and-tricky.md) · [Safety guide](README.md)

All executable samples here are local synthetic exercises or print-only response checklists. In real incidents read only authorized evidence, collect minimal bounded logs, redact private/customer information and record UTC timestamps with uncertainty. Do not change production, reroute, restart, replay transactions, repair records, perform security containment or send external updates without authorization and approved process. Preserve sensitive evidence in authorized systems; data integrity and suspected security incidents require designated ownership. Checklists describe evidence and decisions to collect, not universal shell commands. Do not send incident communications or alter systems unless authorized.

## Find the symptom

- [Several engineers want to change production at once. What do you do?](#case-ir401)
- [An API begins returning widespread 5xx errors. How do you lead the investigation?](#case-ir402)
- [Users report latency during peak hours but no alert has fired. What next?](#case-ir403)
- [A recent deployment is suspected, but database migrations are irreversible. What now?](#case-ir404)
- [Your shift is ending while a severe outage is still active. What do you do?](#case-ir405)
- [Two alerts appear in different services at the same time. How do you decide if they are connected?](#case-ir406)
- [A dependency team says its dashboard is green but your users still fail. What do you do?](#case-ir407)
- [A recurring incident recovers after restarting a service every week. How do you stop recurrence?](#case-ir408)
- [A manager asks for an exact restoration ETA before the cause is known. What do you say?](#case-ir409)
- [A dashboard seems recovered but backlog and failed transactions remain. Can you close the incident?](#case-ir410)
- [The RCA says human error caused the incident. What would you improve?](#case-ir411)
- [You suspect customer data was modified incorrectly during an outage. What now?](#case-ir412)

## Case IR401

[IR401 · Several engineers want to change production at once. What do you do?](../interview-questions/sre-incidents-scenarios-and-tricky.md#ir401)

**Scope** — During a user-impacting incident, several teams propose different production fixes.

**R/P · Evidence and commands** — Record UTC time; change owner; affected scope; expected result; abort threshold; verified outcome

**Interpret** — Local checklist only. Incident commander coordinates action; a printed checklist does not authorize any change.

**Mitigate · C** — Establish the incident commander and one coordinated change owner. Allow parallel read-only investigation, document competing hypotheses and select one minimal reversible mitigation based on evidence and authorization. State expected effect and abort criteria, communicate what is being changed, and record results before another intervention.

**Rollback** — If the approved change worsens impact, stop and return to the last safe state when compatible; coordinate any alternate recovery path.

**Verify** — Affected transactions recover, owners confirm the change status, and timestamped evidence supports what happened.

**Prevent** — Clear change ownership, role rehearsals, reversible rollout patterns and shared incident record.

[managing incidents](https://sre.google/sre-book/managing-incidents/) · [incident response](https://sre.google/workbook/incident-response/) · [canarying releases](https://sre.google/workbook/canarying-releases/)

## Case IR402

[IR402 · An API begins returning widespread 5xx errors. How do you lead the investigation?](../interview-questions/sre-incidents-scenarios-and-tricky.md#ir402)

**Scope** — A quote API suddenly has high 5xx error rate across several clients.

**R/P · Evidence and commands** — Compare 5xx by route, version, region and minute; inspect a bounded authorized request example

**Interpret** — Illustrative checklist; different layers may produce identical status codes, so locate the failing boundary.

**Mitigate · C** — Verify impact from request metrics and representative customer journeys. Declare severity, assign owners and compare time, route, version and region with healthy cohorts. Inspect load balancer target responses, application errors, dependency health and recent changes. Prioritize the safest evidence-supported mitigation while recording the timeline and updating stakeholders.

**Rollback** — Revert a verified regression using the approved change plan if the previous version is compatible; otherwise use coordinated forward mitigation.

**Verify** — Successful transaction rate, errors and latency recover; compare results across previously affected cohorts.

**Prevent** — Actionable alerts, dependency instrumentation, release guardrails and testable incident playbook.

[effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/) · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [managing incidents](https://sre.google/sre-book/managing-incidents/)

## Case IR403

[IR403 · Users report latency during peak hours but no alert has fired. What next?](../interview-questions/sre-incidents-scenarios-and-tricky.md#ir403)

**Scope** — Customers report slow transactions at peak demand while availability remains green.

**R/P · Evidence and commands** — Compare p95/p99, traffic, saturation, timeout and affected cohort; verify synthetic journey

**Interpret** — Read-only investigation guidance. Metrics names and thresholds depend on instrumentation.

**Mitigate · C** — Confirm actual journey latency and affected scope. Compare current and normal demand, percentiles, queue depth and downstream resource saturation, checking whether alert definitions miss tail latency or correct transactions. Escalate based on customer impact, not alert count. Coordinate safe demand relief or capacity mitigation with dependency owners as supported by evidence.

**Rollback** — Reverse approved capacity or throttling changes if user errors or dependency pressure worsen.

**Verify** — Affected journey meets latency and correctness expectations; queues drain and telemetry captures the prior symptom.

**Prevent** — Latency SLO, alert coverage review, capacity rehearsals and cohort dashboards.

[monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/) · [handling overload](https://sre.google/sre-book/handling-overload/)

## Case IR404

[IR404 · A recent deployment is suspected, but database migrations are irreversible. What now?](../interview-questions/sre-incidents-scenarios-and-tricky.md#ir404)

**Scope** — Version B increases errors after a schema change; version A may not understand current state.

**R/P · Evidence and commands** — Record old/new artifact, schema revision, compatibility evidence, business invariants, approved recovery

**Interpret** — Local checklist—not migration instructions. Recovery safety depends on real application state.

**Mitigate · C** — Confirm scope and exact artifact/config/schema versions. Stop further promotion if authorized and involve release and data owners. Check whether the previous version is genuinely compatible with current schema and writes. If not, prefer an approved forward fix, compatible configuration or isolation of the affected route rather than blindly rolling back.

**Rollback** — Do not run reverse migration without validated recovery plan, authority and data preservation. Restore only independently compatible components where safe.

**Verify** — Representative reads/writes succeed, data consistency is verified, previous failure conditions are absent and rollout state is recorded.

**Prevent** — Backward-compatible migrations, tested rollback and business invariants in release checks.

[canarying releases](https://sre.google/workbook/canarying-releases/) · [effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/) · [managing incidents](https://sre.google/sre-book/managing-incidents/)

## Case IR405

[IR405 · Your shift is ending while a severe outage is still active. What do you do?](../interview-questions/sre-incidents-scenarios-and-tricky.md#ir405)

**Scope** — The current primary responder has reached the scheduled handoff.

**R/P · Evidence and commands** — Handoff: impact; incident commander; current hypothesis; active mitigation; abort rule; next update; incoming acceptance

**Interpret** — Local template; actual handoff requires approved response channel and live acknowledgement.

**Mitigate · C** — Prepare concise current impact and severity, timeline, hypotheses, tests, in-flight changes, change owner, rollback and next update. Introduce the incoming responder in the shared channel and have them confirm explicit acceptance and access. Ensure no open action loses ownership. Stay involved until agreed transfer or escalate staffing gap.

**Rollback** — If incoming owner cannot accept, coordinate backup coverage rather than silently leaving.

**Verify** — Incident record shows new responsible owner and next decisions, with all actions assigned and stakeholders informed.

**Prevent** — Handoff template, documented backups and regular rotation rehearsal.

[being on call](https://sre.google/sre-book/being-on-call/) · [incident response](https://sre.google/workbook/incident-response/) · [managing incidents](https://sre.google/sre-book/managing-incidents/)

## Case IR406

[IR406 · Two alerts appear in different services at the same time. How do you decide if they are connected?](../interview-questions/sre-incidents-scenarios-and-tricky.md#ir406)

**Scope** — API latency and payment dependency errors rise during the same interval.

**R/P · Evidence and commands** — Compare UTC start, affected routes, shared dependency signals, changes and representative failure path

**Interpret** — Align clock sources and sampling intervals; timing alone may be misleading.

**Mitigate · C** — Compare affected user journeys, shared dependencies, timestamps and change history. Identify whether one failure explains both, or separate incidents happened concurrently. Establish owners for both technical investigations and coordinate common changes; do not merge solely because metrics rise together. If evidence supports shared cause, use coordinated command and mitigate the shared boundary.

**Rollback** — Undo any approved shared mitigation if it worsens an independently healthy service.

**Verify** — Both journeys recover, and the evidence supports shared or independent incident classification.

**Prevent** — Dependency maps, consistent timelines and cross-service alert grouping with clear rules.

[managing incidents](https://sre.google/sre-book/managing-incidents/) · [effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)

## Case IR407

[IR407 · A dependency team says its dashboard is green but your users still fail. What do you do?](../interview-questions/sre-incidents-scenarios-and-tricky.md#ir407)

**Scope** — Your API experiences dependency timeouts, while the owning team's global metrics appear normal.

**R/P · Evidence and commands** — Share authorized timestamp, route, status/timeout, affected cohort and trace/request correlation references

**Interpret** — Do not place real customer identifiers or sensitive logs into a public channel.

**Mitigate · C** — Gather specific affected request examples, times, endpoint or tenant scope and client-side errors. Verify network path, timeouts, sampling and dependency metric definition. Ask the dependency team to compare the exact cohort and trace evidence instead of arguing over different dashboards. Mitigate the user journey safely while owners investigate together.

**Rollback** — Reverse an approved fallback if it violates business correctness or increases pressure.

**Verify** — Affected request paths succeed and dependency and client measures agree about recovery.

**Prevent** — Cross-team service contracts, request correlation and cohort-aware monitoring.

[effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [incident response](https://sre.google/workbook/incident-response/)

## Case IR408

[IR408 · A recurring incident recovers after restarting a service every week. How do you stop recurrence?](../interview-questions/sre-incidents-scenarios-and-tricky.md#ir408)

**Scope** — A service often becomes unresponsive and an approved restart restores it temporarily.

**R/P · Evidence and commands** — Compare recurrence intervals, memory, open connections, queues, recent changes and restart outcomes

**Interpret** — Safe read-only investigation plan; no restart, heap dump or production data collection performed.

**Mitigate · C** — Treat restart as a workaround, not the established cause. Compare prior incident timelines, memory/connection growth, resource limits, release history and relevant stack or logs while preserving sufficient evidence before restart when safe. Open a tracked problem investigation. Implement and test a durable fix or detection safeguard addressing the demonstrated mechanism.

**Rollback** — Retain approved recovery procedure if a proposed fix causes new impact; use compatible rollback only.

**Verify** — Recurrence mechanism is reproduced in isolation and corrected; observe representative load and sustained service behavior over an agreed period.

**Prevent** — Track patterns, remove repetitive work, add regression tests and explicit action owners.

[postmortem culture](https://sre.google/sre-book/postmortem-culture/) · [postmortem culture](https://sre.google/workbook/postmortem-culture/) · [ops07 bp01](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops07-bp01.html)

## Case IR409

[IR409 · A manager asks for an exact restoration ETA before the cause is known. What do you say?](../interview-questions/sre-incidents-scenarios-and-tricky.md#ir409)

**Scope** — During an outage, stakeholders request a restoration promise that engineers cannot substantiate.

**R/P · Evidence and commands** — Confirmed impact: ... | Action: ... | Unknown: ... | Next update: ... UTC

**Interpret** — Synthetic message template; no external communication authorized by this example.

**Mitigate · C** — State current verified impact, mitigation being evaluated, known constraints and uncertainty. Give the next update time rather than an invented ETA. If an approved recovery action has a reliable expected completion, communicate a qualified estimate and dependencies. Keep internal investigation and approved external updates coordinated.

**Rollback** — If a proposed recovery approach fails, communicate changed plan and conditions instead of promising a new arbitrary time.

**Verify** — Updates remain accurate; stakeholder expectations reflect actual status and recovery confirmation is timely.

**Prevent** — Communication templates, agreed update cadence and rehearsed escalation.

[incident response](https://sre.google/workbook/incident-response/) · [managing incidents](https://sre.google/sre-book/managing-incidents/)

## Case IR410

[IR410 · A dashboard seems recovered but backlog and failed transactions remain. Can you close the incident?](../interview-questions/sre-incidents-scenarios-and-tricky.md#ir410)

**Scope** — Live request error rate improves after mitigation, while earlier transaction backlog remains.

**R/P · Evidence and commands** — Verify new transaction success, backlog age/count, reconciliation, duplicate protection and dependency headroom

**Interpret** — No real replay or data read; processing depends on transaction and authorization semantics.

**Mitigate · C** — Check full business recovery criteria, not only fresh traffic. Coordinate with the data and service owners to verify whether pending work can be safely processed, whether duplicate or partial effects exist, and whether queues are draining within limits. Keep incident active or communicate a residual recovery phase according to policy. Do not replay blindly.

**Rollback** — Pause approved backlog replay if duplicate, integrity or dependency saturation checks fail.

**Verify** — Live and delayed transactions meet agreed correctness, latency and backlog criteria; unresolved cases have owners.

**Prevent** — End-to-end reconciliation, idempotent processing, backlog metrics and closure checklist.

[service level objectives](https://sre.google/sre-book/service-level-objectives/) · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [managing incidents](https://sre.google/sre-book/managing-incidents/)

## Case IR411

[IR411 · The RCA says human error caused the incident. What would you improve?](../interview-questions/sre-incidents-scenarios-and-tricky.md#ir411)

**Scope** — An operator entered an incorrect production setting; the draft review blames the individual.

**R/P · Evidence and commands** — Trigger: invalid setting | Candidate contributing condition: missing validation | Evidence needed: rejected fixture test

**Interpret** — Fictional example; the causal condition needs actual validation before it is presented as fact.

**Mitigate · C** — Ask what made the action possible and reasonable: unclear procedure, missing validation, misleading UI, excessive permissions, weak review or monitoring. Verify which conditions actually contributed using evidence. Document the action factually, then prioritize a guardrail such as tested configuration validation and safer rollout with measurable follow-up.

**Rollback** — If an approved safeguard introduces unwanted failures, use a safe alternative and retain appropriate protection while fixing it.

**Verify** — A synthetic invalid configuration is rejected; legitimate change still works; corrective actions have owners and evidence.

**Prevent** — Blameless reviews, validated defaults, scoped permissions and rehearsal.

[postmortem culture](https://sre.google/sre-book/postmortem-culture/) · [postmortem culture](https://sre.google/workbook/postmortem-culture/) · [five whys](https://asq.org/quality-resources/five-whys) · [ops07 bp01](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops07-bp01.html)

## Case IR412

[IR412 · You suspect customer data was modified incorrectly during an outage. What now?](../interview-questions/sre-incidents-scenarios-and-tricky.md#ir412)

**Scope** — A rollback restored API availability but a potential integrity issue remains.

**R/P · Evidence and commands** — Escalate integrity concern; preserve evidence; establish authoritative data source; define verification with data owner

**Interpret** — Local checklist only; no access, export, deletion, migration or repair performed.

**Mitigate · C** — Declare the appropriate separate risk and escalate immediately to authorized data/security owners. Preserve relevant evidence within approved systems, limit risky writes or conflicting recovery according to approved procedures, and establish authoritative data state and business invariants. Coordinate restoration and communication through authorized channels; do not run broad repair scripts blindly.

**Rollback** — Stop any approved repair or cutover on failed integrity checks; preserve authoritative data and evidence.

**Verify** — Data owners verify consistency and business transactions; incident communications reflect any remaining impact; evidence handling follows policy.

**Prevent** — Data-integrity checks, reversible migrations, tested recovery plans and clear access controls.

[final](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · [managing incidents](https://sre.google/sre-book/managing-incidents/) · [responding to events](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/responding-to-events.html)
