# SRE · 32 interview questions

<!-- expanded-subject: sre -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/sre.md) · [Scenarios and tricky](sre-scenarios-and-tricky.md)

Learn the SRE mindset and measurement first, then use the indicators to make reliability, alerting and release decisions. Examples use a fictional quote API, not a claim of professional SRE incident ownership. Detailed incident coordination, RCA, backups and architecture resilience are covered in their own rounds.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](sre-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/sre.md).
- [1. SRE purpose, service reliability and operating model](#topic-1) · 8 questions · [Basic](#sr102) / [Intermediate](#sr214) / [Advanced](#sr307)
- [2. SLIs, SLOs and error-budget calculation](#topic-2) · 13 questions · [Basic](#sr101) / [Intermediate](#sr201) / [Advanced](#sr304)
- [3. Golden signals, monitoring and alerts](#topic-3) · 6 questions · [Basic](#sr106) / [Intermediate](#sr210) / [Advanced](#sr302)
- [4. Capacity, dependency health and release decisions](#topic-4) · 5 questions · [Intermediate](#sr215) / [Advanced](#sr301)

<a name="topic-1"></a>
## 1. SRE purpose, service reliability and operating model

**Basic**

<a name="sr102"></a>
### 1. What does a site reliability engineer do?

**Interview answer**

An SRE uses engineering to make services dependable and reduce manual operations. The work includes defining reliability targets, monitoring user impact, making releases safer, responding to incidents, forecasting demand and automating repetitive work. For example, instead of restarting a service every morning, I would investigate why it fails and build a durable fix with validation. The goal is reliable service without needing a person to operate every step.

**Follow-up — Is automation all of SRE?**

No. Reliability measurement, decisions, operating practices and software design matter too.

*References:* P0 · Original on a reported topic · [introduction](https://sre.google/sre-book/introduction/) · [eliminating toil](https://sre.google/sre-book/eliminating-toil/) · [E88](../research/INTERVIEW-EXPERIENCES.md#e88)

<a name="sr103"></a>
### 2. How is SRE different from DevOps and traditional operations?

**Interview answer**

DevOps is a way of improving collaboration and delivery between development and operations. SRE is a practical engineering approach to reliable operations, using measurable objectives, budgets, automation and shared responsibility. Traditional operations can also automate; the difference isn't the job title but the emphasis on sustainable engineering instead of repeated manual fixes. Both approaches can coexist in the same team.

**Follow-up — Does a company need separate SRE and DevOps groups?**

Not necessarily. Responsibilities and ownership should be clear regardless of team names.

*References:* P0 · Documentation-based · [introduction](https://sre.google/sre-book/introduction/) · [eliminating toil](https://sre.google/sre-book/eliminating-toil/) · [embracing risk](https://sre.google/sre-book/embracing-risk/)

<a name="sr105"></a>
### 3. How do availability, reliability and durability differ?

**Interview answer**

Availability measures whether a service can be used when needed. Reliability is broader: the service should consistently behave as expected, including correctness and performance. Durability is specifically about retaining data over time. An API can respond to every request while returning incorrect results; its uptime is excellent but reliability is poor. I would define each measure according to the user outcome.

**Follow-up — Does high durability prove high availability?**

No. Data can remain intact when access is temporarily unavailable.

*References:* P0 · Documentation-based · [embracing risk](https://sre.google/sre-book/embracing-risk/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [implementing slos](https://sre.google/workbook/implementing-slos/)

<a name="sr107"></a>
### 4. What is operational toil?

**Interview answer**

Toil is work that is manual, repetitive, reactive, automatable and tends to grow with service usage without producing lasting improvement. Not every operations task is toil: designing a new alert or diagnosing a novel failure can improve the system. If a team manually pulls the same report each day, I would automate it with error handling, ownership and checks instead of accepting permanent manual load.

**Follow-up — Is clicking a script always non-toil?**

No; repeatedly triggering and babysitting it may still be toil.

*References:* P0 · Documentation-based · [eliminating toil](https://sre.google/sre-book/eliminating-toil/) · [eliminating toil](https://sre.google/workbook/eliminating-toil/)

<a name="sr108"></a>
### 5. What is an on-call rotation?

**Interview answer**

On-call means a designated engineer is available to respond to urgent problems for a service. A useful rotation defines ownership, handover, escalation, access, response expectations and runbooks. The engineer should be able to distinguish urgent user impact from a low-priority warning. I would also check whether pages are sustainable and share what was learned after incidents.

**Follow-up — Does every SRE need to handle all dependencies alone?**

No; escalation paths and responsible dependency owners matter.

*References:* P0 · Documentation-based · [being on call](https://sre.google/sre-book/being-on-call/) · [managing incidents](https://sre.google/sre-book/managing-incidents/)

**Intermediate**

<a name="sr214"></a>
### 6. How do you estimate the value of automating toil?

**Interview answer**

I measure how many people perform the task, how often it happens, time per task, failure risk and after-hours interruption. If a ten-minute task happens 30 times a week, that is five engineer-hours weekly before error costs. I compare that with implementation and maintenance effort, prioritize high-value work, and measure the actual time saved after rollout.

**Follow-up — Is automation valuable if it needs constant maintenance?**

It may not be; compare total engineering effort and reliability impact.

*References:* P1 · Documentation-based · [eliminating toil](https://sre.google/workbook/eliminating-toil/) · [eliminating toil](https://sre.google/sre-book/eliminating-toil/)

<a name="sr216"></a>
### 7. What is a blameless postmortem?

**Interview answer**

A blameless postmortem is a structured review of an incident to learn why the system allowed failure and how to reduce the risk of recurrence. It records impact, timeline, decisions, evidence and follow-up actions with owners. I would ask how a reasonable person could make the same decision with the information available, rather than stopping at human error.

**Follow-up — Does blameless mean no accountability?**

No; follow-up ownership, honest evidence and learning still matter.

*References:* P1 · Documentation-based · [postmortem culture](https://sre.google/sre-book/postmortem-culture/)

**Advanced**

<a name="sr307"></a>
### 8. How do you balance reliability work, toil and feature delivery?

**Interview answer**

I use budget trends, user impact and toil measurements to choose engineering priorities. A repetitive manual operation or frequently failing dependency may reduce delivery capacity, so eliminating it can improve both reliability and speed. When budget remains healthy, planned features can proceed; when it is depleted, the agreed reliability policy guides prioritization. The balance is a team decision grounded in evidence.

**Follow-up — Is Google’s target of at most 50% operational work a universal rule?**

No; it is a Google practice, not a requirement for every organization.

*References:* P1 · Documentation-based · [embracing risk](https://sre.google/sre-book/embracing-risk/) · [eliminating toil](https://sre.google/sre-book/eliminating-toil/) · [implementing slos](https://sre.google/workbook/implementing-slos/) · [error budget policy](https://sre.google/workbook/error-budget-policy/)

<a name="topic-2"></a>
## 2. SLIs, SLOs and error-budget calculation

**Basic**

<a name="basic"></a>
<a name="sr101"></a>
### 9. How would you explain an SLI, an SLO and an error budget?

**Interview answer**

An SLI is the actual measurement of how a service performs. An SLO is the target for that measurement over a defined window. An error budget is the amount of failure the target allows. For example, if a quote API has a 99.9% success objective over 30 days and one million eligible requests, there is a budget of 1,000 unsuccessful requests. I use that budget to decide whether there's room for risky releases.

**Follow-up — Where does SLA fit?**

It is an agreement that may specify consequences if a commitment is missed.

*References:* P0 · Original on a reported topic · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [implementing slos](https://sre.google/workbook/implementing-slos/) · [embracing risk](https://sre.google/sre-book/embracing-risk/) · [E88](../research/INTERVIEW-EXPERIENCES.md#e88)

<a name="sr104"></a>
### 10. What is the difference between an SLO and SLA?

**Interview answer**

An SLO is an internal or published goal for a measurable service outcome. An SLA is an agreement with another party that may define consequences or remedies for missing commitments. For example, an external SLA might promise 99.9% monthly availability while the internal SLO targets 99.95% to provide some margin. I would compare their exact eligible requests, monitoring locations and periods before assuming they are equivalent.

**Follow-up — Must an SLA always have a financial penalty?**

No; consequences and remedies depend on the actual agreement.

*References:* P0 · Original on a reported topic · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [implementing slos](https://sre.google/workbook/implementing-slos/) · [E89](../research/INTERVIEW-EXPERIENCES.md#e89)

**Intermediate**

<a name="intermediate"></a>
<a name="sr201"></a>
### 11. What does 99.9 percent mean over a million requests?

**Interview answer**

For a request-based availability objective, 99.9% means that 999,000 of one million eligible requests must be good. That leaves up to 1,000 bad requests in the window. If 600 have failed, 400 budgeted failures remain at that request count. This isn't a direct downtime allowance because traffic varies over time. I would check the actual denominator before reporting remaining budget.

**Follow-up — If 1,001 are bad?**

The resulting 99.8999% misses a 99.9% target.

*References:* P1 · Documentation-based · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [implementing slos](https://sre.google/workbook/implementing-slos/)

<a name="sr202"></a>
### 12. How do you define a useful availability SLI?

**Interview answer**

I start from a user action and define which events are eligible and what counts as good. For a quote request, I might count valid requests at the service boundary and mark a response good only when the requested quote is successfully produced. I document exclusions, measurement location and handling of missing events. Then I validate that the signal matches real user experiences.

**Follow-up — Do all HTTP 4xx responses count as bad?**

It depends; product-defined expected client errors may differ from service-caused rejection or rate limiting.

*References:* P1 · Documentation-based · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [implementing slos](https://sre.google/workbook/implementing-slos/) · [slo document](https://sre.google/workbook/slo-document/)

<a name="sr203"></a>
### 13. How do you define a latency SLO?

**Interview answer**

I would choose a threshold meaningful for users, then measure the fraction of eligible requests completing within it. For example, 99% of valid quote requests complete successfully within 500 milliseconds over 30 days. I would clarify whether failed requests are included, define the start and end measurement points, and separate routes with very different expectations.

**Follow-up — Is an average under 500 ms enough?**

No; a small number of very slow requests can be hidden by a low mean.

*References:* P1 · Documentation-based · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [implementing slos](https://sre.google/workbook/implementing-slos/) · [histograms](https://prometheus.io/docs/practices/histograms/)

<a name="sr204"></a>
### 14. What are p50, p95 and p99 latency?

**Interview answer**

A percentile describes a point in the latency distribution. If p95 is 400 milliseconds, approximately 95% of observations finish at or below that value. p99 tells me more about the slowest one percent. I inspect the distribution and traffic volume, not just a single percentile. An API may have a 100 ms median but a two-second p99, which explains why some users complain.

**Follow-up — Can I average p99 from several servers?**

Not generally; aggregate compatible histogram buckets or underlying observations before calculating a global percentile.

*References:* P1 · Documentation-based · [histograms](https://prometheus.io/docs/practices/histograms/) · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/)

<a name="sr205"></a>
### 15. How do you choose the SLO target and window?

**Interview answer**

I ask the product and operations teams what users depend on, what the service can realistically achieve, and the cost of tighter reliability. I would start with observed performance and an agreed time window, for example 99.9% over 30 rolling days, then track results and revise through an explicit review. I would not choose more nines just to look impressive.

**Follow-up — Who owns the objective?**

The relevant product, service and operations stakeholders should agree on it.

*References:* P1 · Documentation-based · [implementing slos](https://sre.google/workbook/implementing-slos/) · [embracing risk](https://sre.google/sre-book/embracing-risk/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

<a name="sr206"></a>
### 16. What is an error-budget burn rate?

**Interview answer**

Burn rate compares the observed bad-event fraction with the fraction allowed by the SLO. For a 99.9% objective, the allowed bad fraction is 0.1%. If errors reach 1%, the burn rate is ten. If that rate continues at a constant traffic profile, a 30-day budget would be exhausted in around three days. It tells me urgency better than a raw error rate.

**Follow-up — What is burn rate one?**

The budget is being consumed at a rate consistent with spending it over the window under comparable traffic.

*References:* P1 · Documentation-based · [alerting on slos](https://sre.google/workbook/alerting-on-slos/) · [implementing slos](https://sre.google/workbook/implementing-slos/)

<a name="sr207"></a>
### 17. How do rolling and calendar SLO windows differ?

**Interview answer**

A rolling window always looks back a fixed duration, while a calendar window resets according to an agreed calendar boundary. Rolling windows are helpful for continuous decision-making because an incident does not disappear at midnight on a new month. Calendar windows may align with contractual reporting. I would publish the exact convention and timezone and use it consistently.

**Follow-up — Does a rolling budget refill instantly on the first of the month?**

No; old observations leave a rolling window progressively.

*References:* P1 · Documentation-based · [implementing slos](https://sre.google/workbook/implementing-slos/) · [alerting on slos](https://sre.google/workbook/alerting-on-slos/)

<a name="sr208"></a>
### 18. How do you combine availability across different traffic groups?

**Interview answer**

I combine total good events and total eligible events rather than averaging group percentages. For example, a group with 990 good out of 1,000 and another with 9 good out of 10 produce 999 out of 1,010, about 98.91%. But an overall weight can hide a small critical cohort, so I also inspect region or route-specific objectives if they matter.

**Follow-up — Can two group SLOs use different thresholds?**

Yes; document each objective and do not merge unlike definitions as if they were identical.

*References:* P1 · Documentation-based · [implementing slos](https://sre.google/workbook/implementing-slos/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

<a name="sr209"></a>
### 19. What does no data mean in reliability monitoring?

**Interview answer**

No data can mean there was no traffic or that collection is broken. I first inspect traffic at an independent boundary, collection health, scrape status, metric timestamps and any synthetic checks. A missing denominator is unknown or undefined, not automatically 100% success. I would agree explicitly how low volume and telemetry gaps are treated before reporting compliance.

**Follow-up — Should I turn missing metrics into zero failures?**

Not without confirming eligible events and collection are genuinely present.

*References:* P1 · Documentation-based · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [implementing slos](https://sre.google/workbook/implementing-slos/) · [functions](https://prometheus.io/docs/prometheus/latest/querying/functions/)

**Advanced**

<a name="sr304"></a>
### 20. How do you set a reliability goal when business wants 100%?

**Interview answer**

I explain that a 100% target leaves no permitted failures and can create enormous costs or block useful releases. First identify what users truly need and any safety or contractual obligations. Then quantify reliability investment against user impact and risk. If a critical outcome requires stronger protection, design for that outcome and validate it rather than promising perfect uptime.

**Follow-up — Are all services suitable for a 99.9% target?**

No. Targets reflect different user needs, consequences, architecture and costs.

*References:* P1 · Documentation-based · [embracing risk](https://sre.google/sre-book/embracing-risk/) · [implementing slos](https://sre.google/workbook/implementing-slos/)

<a name="sr306"></a>
### 21. How do you avoid gaming the error budget?

**Interview answer**

I document the measurement and exclusions upfront and review changes with service and product owners. When monitoring gaps or incorrect classifications occur, I correct instrumentation and disclose the impact on historical comparability. I keep the original measure visible during validation and avoid retroactively excluding failures just to make a dashboard green.

**Follow-up — Can SLO definitions evolve?**

Yes, with explicit versioning, evidence, agreement and transparent reporting.

*References:* P1 · Documentation-based · [implementing slos](https://sre.google/workbook/implementing-slos/) · [error budget policy](https://sre.google/workbook/error-budget-policy/) · [slo document](https://sre.google/workbook/slo-document/)

<a name="topic-3"></a>
## 3. Golden signals, monitoring and alerts

**Basic**

<a name="sr106"></a>
### 22. What are the four golden signals?

**Interview answer**

The four signals are latency, traffic, errors and saturation. Latency tells how long requests take, traffic shows demand, errors show failed or incorrect requests, and saturation shows how close a constrained resource is to its limits. For a quote API, I would track request rate, success ratio, latency distribution and database connection or queue saturation. Together they show whether customers are affected and why the system may be struggling.

**Follow-up — Should I page on all four signals?**

No; page on actionable urgency, typically user impact or imminent severe risk.

*References:* P0 · Documentation-based · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/)

**Intermediate**

<a name="sr210"></a>
### 23. What is the difference between symptoms and causes in alerting?

**Interview answer**

A symptom tells me that users are affected, such as failed transactions or high latency. A cause signal might identify a saturated resource, a dependency timeout or a failed worker. I prefer urgent alerts on important symptoms or an immediate risk that requires intervention, and use cause signals for diagnosis or early warning. That creates fewer pages with clearer ownership.

**Follow-up — Can a resource alarm ever be urgent by itself?**

Yes, if it signals a concrete imminent failure requiring action, such as storage exhaustion.

*References:* P1 · Documentation-based · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [alerting on slos](https://sre.google/workbook/alerting-on-slos/)

<a name="sr211"></a>
### 24. How do you decide which alert should page versus create a ticket?

**Interview answer**

A page should require timely human action to prevent or mitigate substantial impact. A ticket is better for an important but slower-moving problem, such as a small sustained error-budget burn or capacity trend. I define severity, ownership, escalation, runbook and recovery criteria before enabling it. I would also review alerts that never lead to a useful action.

**Follow-up — Does a CPU value above 80% always justify a page?**

No. Workload behavior, duration, queueing and user impact determine urgency.

*References:* P1 · Original on a reported topic · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [alerting on slos](https://sre.google/workbook/alerting-on-slos/) · [being on call](https://sre.google/sre-book/being-on-call/) · [E90](../research/INTERVIEW-EXPERIENCES.md#e90)

<a name="sr212"></a>
### 25. What are black-box and white-box monitoring?

**Interview answer**

Black-box monitoring tests what a user can observe, for example a synthetic quote request from outside the service. White-box monitoring inspects internals such as error logs, queue depth, memory and database connections. I use both: an external check tells me if the journey works, while the internal metrics help explain why it fails. Each has blind spots.

**Follow-up — Can a successful synthetic check prove every customer journey works?**

No; its location, inputs and coverage may be limited.

*References:* P1 · Documentation-based · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/)

<a name="sr213"></a>
### 26. How do you reduce alert noise without hiding incidents?

**Interview answer**

I first look at pages that did not require action or duplicated an existing incident. I improve the threshold using SLO burn, group alerts by service and scope, inhibit genuine downstream duplicates, and use time-limited maintenance silences with ownership. I keep underlying metrics visible and validate changes with historical incidents and test alerts.

**Follow-up — Should I disable every alert from a noisy dependency?**

No. Keep actionable signals and fix routing or threshold logic rather than hiding impact.

*References:* P1 · Documentation-based · [alertmanager](https://prometheus.io/docs/alerting/latest/alertmanager/) · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [alerting on slos](https://sre.google/workbook/alerting-on-slos/)

**Advanced**

<a name="sr302"></a>
### 27. How would you design multi-window burn-rate alerts?

**Interview answer**

For a 30-day 99.9% SLO, I could alert when a 1-hour and 5-minute window both exceed 14.4 times the allowed failure rate, and use a slower 6-hour and 30-minute pair at 6 times. Longer windows measure significant budget spend and shorter windows confirm the problem is still active. These are example thresholds, not universal settings; test the signal against traffic and on-call needs.

**Follow-up — Why not page for just a single one-minute spike?**

Short noisy measurements can create false positives; sustained significant budget consumption is the goal.

*References:* P1 · Documentation-based · [alerting on slos](https://sre.google/workbook/alerting-on-slos/)

<a name="topic-4"></a>
## 4. Capacity, dependency health and release decisions

**Intermediate**

<a name="sr215"></a>
### 28. What is capacity planning from an SRE perspective?

**Interview answer**

Capacity planning is ensuring enough useful resources for expected demand, growth and the failures we need to tolerate. I measure sustainable throughput at acceptable latency, identify bottlenecks, then account for peak demand and reserve. A service with CPU headroom may still run out of database connections. I would rehearse realistic load in an isolated environment.

**Follow-up — Is 50% average CPU enough proof of capacity?**

No; investigate concurrency, peaks, dependencies and failure scenarios.

*References:* P1 · Documentation-based · [non abstract design](https://sre.google/workbook/non-abstract-design/) · [handling overload](https://sre.google/sre-book/handling-overload/) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)

<a name="sr217"></a>
### 29. How does a reliability target influence release validation?

**Interview answer**

I use user-impact measures to compare a candidate version with the current stable version. I start with a limited and representative traffic cohort, observe errors and latency, and increase exposure only when agreed criteria are met. If the canary consumes too much budget or has an obvious regression, I would stop promotion and recover using the approved plan.

**Follow-up — Does a five-minute green canary guarantee a safe release?**

No; traffic, observation length, dependencies and rare failures matter.

*References:* P1 · Original on a reported topic · [canarying releases](https://sre.google/workbook/canarying-releases/) · [implementing slos](https://sre.google/workbook/implementing-slos/) · [error budget policy](https://sre.google/workbook/error-budget-policy/) · [E92](../research/INTERVIEW-EXPERIENCES.md#e92)

**Advanced**

<a name="advanced"></a>
<a name="sr301"></a>
### 30. How do you make an SLO useful for releases?

**Interview answer**

I define the objective with product and engineering teams, agree an error-budget policy, and use budget consumption to control release risk. If the service is meeting its objective, ordinary releases may proceed under the normal safety gates. If the budget is depleted or burning rapidly, the policy can pause risky changes and prioritize reliability improvements while still allowing necessary security or recovery fixes. This avoids a debate during every incident.

**Follow-up — Should all changes automatically stop when the budget is exhausted?**

No; follow the agreed policy, including necessary risk-reducing exceptions.

*References:* P1 · Original on a reported topic · [error budget policy](https://sre.google/workbook/error-budget-policy/) · [implementing slos](https://sre.google/workbook/implementing-slos/) · [alerting on slos](https://sre.google/workbook/alerting-on-slos/) · [canarying releases](https://sre.google/workbook/canarying-releases/) · [E92](../research/INTERVIEW-EXPERIENCES.md#e92)

<a name="sr303"></a>
### 31. How do you model reliability when one service calls another?

**Interview answer**

I measure the user journey, not only each component's status. If every request requires two independent serial dependencies, their success probabilities multiply under those assumptions. But shared failures, retries, fallbacks, optional calls and caching change the result. I use actual end-to-end good events and component data to see where unreliability enters.

**Follow-up — Do two 99.9% services always produce a 99.8001% journey?**

Only under the independent serial success model where both must succeed; use measured behavior for the real objective.

*References:* P1 · Original on a reported topic · [implementing slos](https://sre.google/workbook/implementing-slos/) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [E91](../research/INTERVIEW-EXPERIENCES.md#e91)

<a name="sr305"></a>
### 32. How do you measure reliability alongside delivery performance?

**Interview answer**

I keep reliability measures such as SLO compliance and budget burn distinct from DORA software delivery performance. The latter evaluates delivery flow and instability using measures such as change lead time, deployment frequency, failed deployment recovery time, change fail rate and deployment rework rate. Together they show whether we deliver useful changes quickly and safely, while SLOs measure actual service outcomes.

**Follow-up — Does high deployment frequency mean high reliability?**

No; neither proves the other. Measure actual outcomes too.

*References:* P1 · Documentation-based · [dora metrics](https://dora.dev/guides/dora-metrics/) · [implementing slos](https://sre.google/workbook/implementing-slos/) · [canarying releases](https://sre.google/workbook/canarying-releases/)

## Quick revision

- [What does a site reliability engineer do?](#sr102) · [How do you estimate the value of automating toil?](#sr214) · [How do you balance reliability work, toil and feature delivery?](#sr307)
- [How would you explain an SLI, an SLO and an error budget?](#sr101) · [What does 99.9 percent mean over a million requests?](#sr201) · [How do you set a reliability goal when business wants 100%?](#sr304)
- [What are the four golden signals?](#sr106) · [What is the difference between symptoms and causes in alerting?](#sr210) · [How would you design multi-window burn-rate alerts?](#sr302)
- [What is capacity planning from an SRE perspective?](#sr215) · [How do you make an SLO useful for releases?](#sr301)

## References

Official technical references reviewed in this chapter.

- [introduction](https://sre.google/sre-book/introduction/)
- [service level objectives](https://sre.google/sre-book/service-level-objectives/)
- [embracing risk](https://sre.google/sre-book/embracing-risk/)
- [implementing slos](https://sre.google/workbook/implementing-slos/)
- [error budget policy](https://sre.google/workbook/error-budget-policy/)
- [alerting on slos](https://sre.google/workbook/alerting-on-slos/)
- [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/)
- [eliminating toil](https://sre.google/sre-book/eliminating-toil/)
- [eliminating toil](https://sre.google/workbook/eliminating-toil/)
- [being on call](https://sre.google/sre-book/being-on-call/)
- [managing incidents](https://sre.google/sre-book/managing-incidents/)
- [postmortem culture](https://sre.google/sre-book/postmortem-culture/)
- [software engineering in sre](https://sre.google/sre-book/software-engineering-in-sre/)
- [handling overload](https://sre.google/sre-book/handling-overload/)
- [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)
- [dora metrics](https://dora.dev/guides/dora-metrics/)
- [canarying releases](https://sre.google/workbook/canarying-releases/)
- [functions](https://prometheus.io/docs/prometheus/latest/querying/functions/)
- [alertmanager](https://prometheus.io/docs/alerting/latest/alertmanager/)
- [alerting_rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/)
- [histograms](https://prometheus.io/docs/practices/histograms/)
- [slo document](https://sre.google/workbook/slo-document/)
- [non abstract design](https://sre.google/workbook/non-abstract-design/)
- [simplicity](https://sre.google/sre-book/simplicity/)

[Home](../README.md) · [Concepts](sre.md) · [Scenarios and tricky](sre-scenarios-and-tricky.md) · [Debug](../cheatsheets/sre.md)
