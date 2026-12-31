# Incident management and RCA · 31 interview questions

<!-- expanded-subject: sre-incidents -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/sre-incidents.md) · [Scenarios and tricky](sre-incidents-scenarios-and-tricky.md)

Practice incident command, user-impact triage, evidence-driven diagnosis, mitigation and recovery verification, then learn how to write useful postmortems and prevent recurrence. All scenario examples are fictional practice, not claims of having owned SRE production incidents. Detailed SLO design and disaster recovery are separate rounds.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](sre-incidents-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/sre-incidents.md).
- [1. Incident roles, severity and coordination](#topic-1) · 10 questions · [Basic](#ir101) / [Intermediate](#ir201) / [Advanced](#ir302)
- [2. Evidence, diagnosis and safe service recovery](#topic-2) · 13 questions · [Basic](#ir107) / [Intermediate](#ir202) / [Advanced](#ir303)
- [3. Postmortems, causal analysis and follow-up](#topic-3) · 8 questions · [Basic](#ir106) / [Intermediate](#ir214) / [Advanced](#ir301)

<a name="topic-1"></a>
## 1. Incident roles, severity and coordination

**Basic**

<a name="basic"></a>
<a name="ir101"></a>
### 1. How would you lead the first minutes of an incident?

**Interview answer**

I first confirm real user impact, declare the incident if agreed criteria are met and establish a shared response channel. I assign an incident commander and technical and communication owners as needed, capture the timeline, and prioritize the safest way to restore service. I give a clear initial update with known facts and uncertainties while responders investigate. I avoid changing multiple things without coordination.

**Follow-up — Do you need to know the root cause to declare an incident?**

No. User impact and urgency determine the need for coordination.

*References:* P0 · Original on a reported topic · [managing incidents](https://sre.google/sre-book/managing-incidents/) · [incident response](https://sre.google/workbook/incident-response/) · [responding to events](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/responding-to-events.html) · [E98](../research/INTERVIEW-EXPERIENCES.md#e98)

<a name="ir102"></a>
### 2. What is the difference between an event, an incident and a problem?

**Interview answer**

An event is an observable occurrence such as a metric crossing a threshold. An incident is an unplanned disruption or degradation that requires response. A problem is an underlying condition that can cause one or more incidents. For example, recurring connection-pool exhaustion may trigger separate incidents; restoring service is incident management, while fixing the underlying design is problem management.

**Follow-up — Does every alert become an incident?**

No; triage determines impact and response based on the agreed process.

*References:* P0 · Original on a reported topic · [responding to events](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/responding-to-events.html) · [ops06](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops06.html) · [ops07 bp01](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops07-bp01.html) · [E99](../research/INTERVIEW-EXPERIENCES.md#e99)

<a name="ir103"></a>
### 3. What does an incident commander do?

**Interview answer**

The incident commander coordinates the response, keeps priorities clear, makes sure responsibilities and decisions are recorded, and brings in help when needed. They don't need to be the engineer writing every command. In a large outage I would assign an operations lead to drive investigation and changes, and a communications lead to provide updates. Roles can be combined on a smaller incident.

**Follow-up — Can the incident commander also be a responder?**

Yes in a small incident, but separate roles as workload and impact grow.

*References:* P0 · Documentation-based · [managing incidents](https://sre.google/sre-book/managing-incidents/) · [incident response](https://sre.google/workbook/incident-response/)

<a name="ir104"></a>
### 4. What is severity and how is it assigned?

**Interview answer**

Severity is an agreed classification of incident impact and urgency. I consider affected users and critical journeys, geographical or tenant scope, availability, data correctness, financial or safety consequences and time sensitivity. A low-volume outage on a high-value transaction may be urgent even when global metrics look normal. I follow the organization's severity matrix and revise it as evidence changes.

**Follow-up — Are SEV1 and P1 identical everywhere?**

No. Definitions vary by organization; check local policy.

*References:* P0 · Original on a reported topic · [ops06](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops06.html) · [responding to events](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/responding-to-events.html) · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [E99](../research/INTERVIEW-EXPERIENCES.md#e99)

<a name="ir105"></a>
### 5. What is the difference between a runbook and a playbook?

**Interview answer**

A runbook describes repeatable steps for a known operation or recovery path, including prerequisites, approvals, expected results and rollback. A playbook guides investigation when the cause is not yet known, helping a responder narrow hypotheses and choose the appropriate runbook. For example, a 5xx playbook may identify a bad release and then link to the release rollback runbook.

**Follow-up — Should a runbook be executed blindly?**

No. Confirm scope, conditions, permissions and verification, and stop when assumptions differ.

*References:* P0 · Documentation-based · [ops05 bp02](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops05-bp02.html) · [rel12 bp01](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel12-bp01.html)

**Intermediate**

<a name="intermediate"></a>
<a name="ir201"></a>
### 6. When do you escalate?

**Interview answer**

I escalate when user impact grows, the affected system needs another owner, a decision exceeds my authorization, data integrity or security is at risk, or investigation is blocked beyond our response expectations. I include what is affected, evidence, recent decisions, what has been ruled out and the exact help needed. Early targeted escalation is better than silently waiting.

**Follow-up — Can escalation happen before knowing the cause?**

Yes; urgency, risk and ownership can justify it.

*References:* P1 · Documentation-based · [being on call](https://sre.google/sre-book/being-on-call/) · [managing incidents](https://sre.google/sre-book/managing-incidents/) · [ops06](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops06.html)

<a name="ir207"></a>
### 7. How do you communicate with stakeholders during an ongoing incident?

**Interview answer**

I give concise updates that include confirmed impact, actions in progress, current owner, uncertainty and next update time. I avoid unsupported root-cause claims and restoration estimates. A customer-facing update can be simpler than the internal technical log. The communications lead coordinates approved channels so engineers can focus on restoration.

**Follow-up — What if there is no new finding at update time?**

Say the investigation continues, summarize known impact and provide the next update time.

*References:* P1 · Documentation-based · [incident response](https://sre.google/workbook/incident-response/) · [managing incidents](https://sre.google/sre-book/managing-incidents/) · [ops06](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops06.html)

<a name="ir208"></a>
### 8. How do you hand over an active incident to another engineer?

**Interview answer**

I give an explicit handoff with incident severity, current user impact, timeline, hypotheses and evidence, in-progress actions, mitigation status, rollback conditions, communication cadence and remaining decisions. The incoming owner confirms acceptance and has access to the incident record. I don't just leave the channel assuming someone else has taken responsibility.

**Follow-up — When is responsibility transferred?**

After the incoming owner explicitly acknowledges and ownership is recorded.

*References:* P1 · Documentation-based · [being on call](https://sre.google/sre-book/being-on-call/) · [incident response](https://sre.google/workbook/incident-response/) · [managing incidents](https://sre.google/sre-book/managing-incidents/)

**Advanced**

<a name="ir302"></a>
### 9. How would you handle several simultaneous severe incidents?

**Interview answer**

I assess whether they share a dependency or are genuinely separate. For linked incidents I establish a coordinated command structure with separate technical workstreams; for independent incidents I ensure each has an owner and communication path. I prioritize according to user impact, data risk and urgency, protect responders from conflicting changes, and call for extra help early.

**Follow-up — Does the first incident always have priority?**

No. Reassess severity and business impact as new information arrives.

*References:* P1 · Documentation-based · [incident response](https://sre.google/workbook/incident-response/) · [managing incidents](https://sre.google/sre-book/managing-incidents/) · [being on call](https://sre.google/sre-book/being-on-call/)

<a name="ir305"></a>
### 10. How would you improve an incident response process across teams?

**Interview answer**

I begin with incident reviews, actual handoff delays, repeated alert gaps and missing owner information. I standardize severity, communication, runbooks, access prerequisites and escalation; then rehearse representative synthetic incidents without impacting production. I measure whether responders detect and restore issues faster and whether action completion reduces recurrence. I adjust the process based on evidence, not paperwork alone.

**Follow-up — Can automation replace an incident commander?**

No. Automation helps repeatable work, but decisions and coordination need responsible ownership.

*References:* P1 · Documentation-based · [incident response](https://sre.google/workbook/incident-response/) · [ops05 bp02](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops05-bp02.html) · [ops07 bp01](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops07-bp01.html)

<a name="topic-2"></a>
## 2. Evidence, diagnosis and safe service recovery

**Basic**

<a name="ir107"></a>
### 11. What is the difference between mitigation and resolution?

**Interview answer**

Mitigation reduces the immediate user impact, for example safely rerouting traffic from a failing instance. Resolution means the incident is no longer active according to the agreed recovery criteria; it may not mean all underlying defects are fixed. I separate restoring service from investigating prevention, then create accountable follow-up work for remaining risks.

**Follow-up — Can a workaround resolve an incident?**

It can end active impact if verified and accepted; the underlying problem may remain.

*References:* P0 · Documentation-based · [managing incidents](https://sre.google/sre-book/managing-incidents/) · [incident response](https://sre.google/workbook/incident-response/) · [effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/)

<a name="ir108"></a>
### 12. What is an incident timeline?

**Interview answer**

An incident timeline is a chronological record of evidence, alerts, decisions, actions and observed results. I use a consistent timezone such as UTC and label actual event time separately from when it was observed. It helps coordinate handoffs, reconstruct cause and measure detection and recovery delays. I record factual entries without guessing causality.

**Follow-up — Should a timestamp from an unsynchronized host be treated as exact?**

No; note clock skew or uncertainty and corroborate with other sources.

*References:* P0 · Documentation-based · [managing incidents](https://sre.google/sre-book/managing-incidents/) · [postmortem culture](https://sre.google/sre-book/postmortem-culture/) · [ops_evolve_ops_perform_rca_process](https://docs.aws.amazon.com/wellarchitected/2025-02-25/framework/ops_evolve_ops_perform_rca_process.html)

**Intermediate**

<a name="ir202"></a>
### 13. How do you triage an incident from the outside in?

**Interview answer**

I first verify user impact at the service boundary and identify which routes, customers and regions are affected. Then I narrow down DNS, network and load-balancing path, application, runtime resources and dependencies using actual evidence. I compare affected and healthy cohorts rather than changing components randomly. I prioritize mitigation while deeper diagnosis continues if needed.

**Follow-up — Do you always inspect every layer in order?**

No; strong evidence can direct me to a likely boundary, but I avoid unsupported assumptions.

*References:* P1 · Original on a reported topic · [effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/) · [ops05 bp02](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops05-bp02.html) · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [E100](../research/INTERVIEW-EXPERIENCES.md#e100)

<a name="ir203"></a>
### 14. How do you use metrics, logs and traces during an incident?

**Interview answer**

Metrics establish when and where behavior changed and quantify impact. Traces follow affected journeys and help isolate slow or failing dependencies. Logs provide specific error details and decisions. I align timestamps and request IDs where permitted, compare healthy examples, and use the evidence to test a hypothesis instead of looking at a single chart in isolation.

**Follow-up — Can log messages alone prove the cause?**

Not generally. Corroborate with timing, behavior and targeted tests.

*References:* P1 · Documentation-based · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/)

<a name="ir204"></a>
### 15. How do you decide what evidence to collect before mitigation?

**Interview answer**

I collect enough to understand current scope, baseline, suspected change and rollback risk: timestamps, deployment IDs, relevant metrics, bounded logs and representative request identifiers. If impact is severe, I avoid unnecessary delay and safely preserve essential details while another responder prepares mitigation. Sensitive evidence remains in approved systems.

**Follow-up — Should I collect every available log before recovery?**

No. Capture relevant evidence and prioritize safe user recovery.

*References:* P1 · Documentation-based · [effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/) · [managing incidents](https://sre.google/sre-book/managing-incidents/) · [rel12 bp01](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel12-bp01.html)

<a name="ir205"></a>
### 16. How do you formulate and test a troubleshooting hypothesis?

**Interview answer**

I describe a specific expected cause and what evidence would support or disprove it. For example, if a new release caused errors, I compare error rate for old and new versions while controlling for traffic differences. I choose the smallest safe test, predict the expected result and update the hypothesis when evidence disagrees. This is more reliable than guessing and restarting.

**Follow-up — What if the first hypothesis is wrong?**

Record the result, rule it out or refine it, and test the next plausible explanation.

*References:* P1 · Documentation-based · [effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/) · [ops05 bp02](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops05-bp02.html)

<a name="ir206"></a>
### 17. Why should you compare healthy and unhealthy examples?

**Interview answer**

A healthy example provides a useful baseline. I compare the same request type, version, location, configuration and traffic conditions to identify which difference explains the symptom. If only one zone or route is affected, this comparison can narrow the failing boundary. I make sure the comparison is fair and not caused by a different workload.

**Follow-up — Is a healthy staging environment enough to prove production is healthy?**

No. Environment, traffic, dependencies and permissions can differ.

*References:* P1 · Documentation-based · [effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/) · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/)

<a name="ir209"></a>
### 18. How do you decide whether to roll back or roll forward?

**Interview answer**

I compare the safest way to restore users: whether the known-good version is compatible with data and configuration, how long each option takes, what evidence points to the change and what risk each creates. If rollback can be safely performed and is likely to recover service quickly, I prefer it. If irreversible migration makes it unsafe, I involve the data owner and evaluate a forward fix or safe isolation.

**Follow-up — Does deployment rollback automatically reverse a data migration?**

No. Treat stateful side effects separately.

*References:* P1 · Documentation-based · [canarying releases](https://sre.google/workbook/canarying-releases/) · [managing incidents](https://sre.google/sre-book/managing-incidents/) · [responding to events](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/responding-to-events.html)

<a name="ir210"></a>
### 19. How do you set an abort condition for mitigation?

**Interview answer**

Before an approved change, I state the expected improvement, what metric or business result I will observe, how long to watch, and when to stop or reverse. For example, if switching traffic increases errors in the healthy region or threatens capacity, I abort and return to the last safe routing arrangement. This limits experimentation during a stressful outage.

**Follow-up — What if rollback itself is risky?**

Choose a preapproved alternative, involve relevant owners and clarify consequences before acting.

*References:* P1 · Documentation-based · [managing incidents](https://sre.google/sre-book/managing-incidents/) · [incident response](https://sre.google/workbook/incident-response/) · [canarying releases](https://sre.google/workbook/canarying-releases/)

<a name="ir211"></a>
### 20. How do you verify that service is restored?

**Interview answer**

I verify representative transactions from affected users or regions, not just that a server is running. I check error rate, latency, correctness, demand, queues or saturation, and whether intended service versions and dependencies are healthy. I watch long enough to distinguish sustained restoration from a temporary dip, and communicate residual risk.

**Follow-up — Does a green health-check endpoint establish full recovery?**

No; it may test only a small part of the real user journey.

*References:* P1 · Documentation-based · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [managing incidents](https://sre.google/sre-book/managing-incidents/)

<a name="ir212"></a>
### 21. How do you measure detection and recovery time?

**Interview answer**

I record when impact began, detection occurred, response started, mitigation began, service recovered and the incident closed. I define each measure explicitly because teams use acronyms such as MTTD and MTTR differently. For DORA's failed deployment recovery time I follow its specific deployment metric definition rather than mixing all outages together. I also examine distributions and delays between stages.

**Follow-up — Can an average recovery time hide long outages?**

Yes. Segment by incident class, severity and percentiles where useful.

*References:* P1 · Documentation-based · [ops_evolve_ops_perform_rca_process](https://docs.aws.amazon.com/wellarchitected/2025-02-25/framework/ops_evolve_ops_perform_rca_process.html) · [ops07 bp01](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops07-bp01.html) · [dora metrics](https://dora.dev/guides/dora-metrics/)

<a name="ir213"></a>
### 22. How do you handle a suspected security or data-integrity incident?

**Interview answer**

I treat suspected security or data damage as a special risk. I follow the organization's security incident response procedure, involve authorized security or data owners early, preserve approved evidence and avoid actions that could destroy data or investigation records. User restoration and containment may need coordination, and public communication must follow the appropriate approval path.

**Follow-up — Should I inspect or copy all data to learn what happened?**

No. Limit access to necessary authorized evidence and follow retention and handling rules.

*References:* P1 · Documentation-based · [final](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · [managing incidents](https://sre.google/sre-book/managing-incidents/) · [responding to events](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/responding-to-events.html)

**Advanced**

<a name="ir303"></a>
### 23. How do you respond to a cascading failure rather than a single broken component?

**Interview answer**

I look at demand, retry amplification, queues, timeouts and shared dependency pressure to understand the feedback loop. I prioritize safe stabilization, such as approved limits on nonessential demand or retries, while ensuring required transactions remain correct. Adding more resources may worsen a saturated dependency, so I measure useful throughput and choose a mitigation that breaks the cascade.

**Follow-up — Does adding replicas always solve overload?**

No. They can create more downstream connections and retries.

*References:* P1 · Documentation-based · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/) · [handling overload](https://sre.google/sre-book/handling-overload/) · [effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/)

<a name="topic-3"></a>
## 3. Postmortems, causal analysis and follow-up

**Basic**

<a name="ir106"></a>
### 24. What is a postmortem and why do we need it?

**Interview answer**

A postmortem is a structured learning review after an incident, with impact, timeline, trigger, contributing conditions, detection gaps, recovery decisions and prevention actions. It is not a blame document. I record what worked, what was uncertain and what we need to improve, and make sure actions have owners and validation so the incident produces durable learning.

**Follow-up — Does every issue need the same length postmortem?**

No; review criteria and effort should reflect impact, risk and recurrence.

*References:* P0 · Documentation-based · [postmortem culture](https://sre.google/sre-book/postmortem-culture/) · [postmortem culture](https://sre.google/workbook/postmortem-culture/) · [ops07 bp01](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops07-bp01.html)

**Intermediate**

<a name="ir214"></a>
### 25. How do you distinguish a trigger from a contributing factor?

**Interview answer**

A trigger is the event that starts the incident, such as a release or demand spike. Contributing factors are conditions that allow it to become severe or long-lasting, such as missing validation, weak capacity limits or delayed detection. I identify and substantiate both, because removing only the trigger may leave the service vulnerable to a different trigger.

**Follow-up — Can one incident have several contributing factors?**

Yes. Complex systems rarely fail for only one simple reason.

*References:* P1 · Documentation-based · [postmortem culture](https://sre.google/sre-book/postmortem-culture/) · [postmortem culture](https://sre.google/workbook/postmortem-culture/) · [ops07 bp01](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops07-bp01.html)

<a name="ir215"></a>
### 26. How do you use the Five Whys technique?

**Interview answer**

I ask why an observed failure occurred and keep following evidence toward deeper contributing conditions. For example, an application failed because its pool was exhausted, because retries amplified load, because retry backoff was absent. I stop when I find actionable, evidence-backed conditions instead of forcing exactly five questions. I branch when several causal paths exist.

**Follow-up — Does Five Whys establish proof automatically?**

No. Each causal claim needs evidence and alternative explanations may remain.

*References:* P1 · Documentation-based · [five whys](https://asq.org/quality-resources/five-whys) · [postmortem culture](https://sre.google/workbook/postmortem-culture/)

<a name="ir216"></a>
### 27. How do you build a causal timeline without confusing correlation and cause?

**Interview answer**

I order confirmed observations with time and source, identify changes before the symptom and examine plausible competing explanations. I check what would have happened without the suspected condition using comparison, reproduction or a safe rollback result where appropriate. I label facts, supported inference and unresolved hypotheses separately.

**Follow-up — Does a rollback recovery prove the exact code defect?**

No; it supports a relationship with the rolled-back change, but mechanism may still need investigation.

*References:* P1 · Documentation-based · [effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/) · [postmortem culture](https://sre.google/sre-book/postmortem-culture/) · [example postmortem](https://sre.google/sre-book/example-postmortem/)

<a name="ir217"></a>
### 28. How do you write effective corrective actions after an incident?

**Interview answer**

I turn findings into specific changes with owners, deadlines, priorities and a test that proves the improvement. I prefer durable engineering safeguards over reminders to be more careful, and include detection or recovery improvements when prevention alone isn't enough. I review action completion and verify effectiveness, not just ticket closure.

**Follow-up — What is an example of a measurable action?**

Add a deployment test that rejects an invalid connection-pool config, with a fixture that reproduces the original failure.

*References:* P1 · Documentation-based · [ops07 bp01](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops07-bp01.html) · [postmortem culture](https://sre.google/workbook/postmortem-culture/)

**Advanced**

<a name="advanced"></a>
<a name="ir301"></a>
### 29. What makes an RCA useful?

**Interview answer**

A useful RCA explains what users experienced, what evidence shows, which event triggered the failure, what conditions contributed, and why detection or recovery was delayed. It documents uncertainties rather than forcing a single cause. I assign specific actions with owners, deadlines and validation, share lessons with relevant teams and track whether recurrence risk actually falls.

**Follow-up — What if you can't establish the root cause?**

State the limits honestly and track focused follow-up investigations and risk-reducing measures.

*References:* P1 · Original on a reported topic · [postmortem culture](https://sre.google/sre-book/postmortem-culture/) · [postmortem culture](https://sre.google/workbook/postmortem-culture/) · [ops07 bp01](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops07-bp01.html) · [effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/) · [E96](../research/INTERVIEW-EXPERIENCES.md#e96)

<a name="ir304"></a>
### 30. How do you prioritize incident follow-up actions?

**Interview answer**

I weigh recurrence likelihood, severity, blast radius, implementation effort and whether an action reduces detection or recovery delays. The next change should address the greatest justified risk rather than simply the easiest task. I define ownership and deadlines, and escalate residual significant risks if capacity is insufficient. I review repeated issues for common systemic weaknesses.

**Follow-up — Do all actions need to be completed before closing the incident?**

No. Active restoration and follow-up tracking can have separate closure criteria.

*References:* P1 · Documentation-based · [postmortem culture](https://sre.google/workbook/postmortem-culture/) · [ops07 bp01](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops07-bp01.html)

<a name="ir306"></a>
### 31. How do you discuss an incident in an interview without overstating your role?

**Interview answer**

I choose a real issue that I can accurately describe, explain the impact and my own responsibility, then describe the evidence I collected, the changes I personally made or coordinated, and the verified outcome. I credit the team's work and avoid claiming ownership of systems I only supported. If I haven't handled an SRE incident, I clearly present a hypothetical response or a lab exercise.

**Follow-up — Should I invent an impressive outage example?**

No. Use genuine development or support experience and distinguish proposed actions from actions taken.

*References:* P1 · Documentation-based · [managing incidents](https://sre.google/sre-book/managing-incidents/) · [effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/) · [postmortem culture](https://sre.google/sre-book/postmortem-culture/)

## Quick revision

- [How would you lead the first minutes of an incident?](#ir101) · [When do you escalate?](#ir201) · [How would you handle several simultaneous severe incidents?](#ir302)
- [What is the difference between mitigation and resolution?](#ir107) · [How do you triage an incident from the outside in?](#ir202) · [How do you respond to a cascading failure rather than a single broken component?](#ir303)
- [What is a postmortem and why do we need it?](#ir106) · [How do you distinguish a trigger from a contributing factor?](#ir214) · [What makes an RCA useful?](#ir301)

## References

Official technical references reviewed in this chapter.

- [managing incidents](https://sre.google/sre-book/managing-incidents/)
- [service level objectives](https://sre.google/sre-book/service-level-objectives/)
- [effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/)
- [incident response](https://sre.google/workbook/incident-response/)
- [postmortem culture](https://sre.google/sre-book/postmortem-culture/)
- [postmortem culture](https://sre.google/workbook/postmortem-culture/)
- [being on call](https://sre.google/sre-book/being-on-call/)
- [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/)
- [example postmortem](https://sre.google/sre-book/example-postmortem/)
- [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)
- [handling overload](https://sre.google/sre-book/handling-overload/)
- [canarying releases](https://sre.google/workbook/canarying-releases/)
- [responding to events](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/responding-to-events.html)
- [ops05 bp02](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops05-bp02.html)
- [ops06](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops06.html)
- [rel12 bp01](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel12-bp01.html)
- [ops07 bp01](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops07-bp01.html)
- [ops_evolve_ops_perform_rca_process](https://docs.aws.amazon.com/wellarchitected/2025-02-25/framework/ops_evolve_ops_perform_rca_process.html)
- [dora metrics](https://dora.dev/guides/dora-metrics/)
- [five whys](https://asq.org/quality-resources/five-whys)
- [final](https://csrc.nist.gov/pubs/sp/800/61/r3/final)

[Home](../README.md) · [Concepts](sre-incidents.md) · [Scenarios and tricky](sre-incidents-scenarios-and-tricky.md) · [Debug](../cheatsheets/sre-incidents.md)
