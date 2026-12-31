# DevOps and SDLC · 33 interview questions

<!-- expanded-subject: devops-fundamentals -->

[Home](../README.md) · [Scenarios and tricky](devops-fundamentals-scenarios-and-tricky.md) · [Debug](../cheatsheets/devops-fundamentals.md) · [Speaking guide](../SPEAKING.md)

Study the flow of one service through development, delivery and operation. Each section moves from foundational concepts into decisions and trade-offs. The 2026 DORA five-metric definitions are distinguished from earlier terminology.

## Topic guide

**Read by topic.** [Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are kept in the separate [scenario and tricky page](devops-fundamentals-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/devops-fundamentals.md).
- [1. DevOps foundations, ownership and ways of working](#topic-1) · 8 questions · [Basic](#dv101) / [Intermediate](#dv202) / [Advanced](#dv308)
- [2. Safe software delivery and release controls](#topic-2) · 9 questions · [Basic](#dv106) / [Intermediate](#dv203) / [Advanced](#dv304)
- [3. DORA metrics and continuous improvement](#topic-3) · 9 questions · [Basic](#dv110) / [Intermediate](#dv201) / [Advanced](#dv301)
- [4. Reliability, feedback, security and operational automation](#topic-4) · 7 questions · [Basic](#dv111) / [Intermediate](#dv209) / [Advanced](#dv306)

<a name="topic-1"></a>
## 1. DevOps foundations, ownership and ways of working

**Basic**

<a name="basic"></a>
<a name="dv101"></a>
### 1. What does DevOps change in a team?

**Interview answer**

I’d give people building a service a share in how it runs. A release needs automated feedback, an owner and a way to recover. For a small API, I’d start by making the build repeatable and its user errors visible to the team. The goal is to improve the ability to deliver value safely, not just to assemble tools or move tasks between departments.

**Follow-up — What outcome would demonstrate improvement?**

Shorter delivery feedback and fewer disruptions or faster recovery, measured for the same service.

*References:* P0 · Original on a reported topic · [ops design principles](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops-design-principles.html) · [E43](../research/INTERVIEW-EXPERIENCES.md#e43)

<a name="dv102"></a>
### 2. What does a DevOps engineer actually do in a typical team?

**Interview answer**

The role usually helps teams make software delivery and operations repeatable. I would automate build and deployment workflows, improve infrastructure provisioning, establish monitoring and assist with troubleshooting and release recovery. I would also collaborate with developers and security teams so checks happen early. For example, a failed pipeline is not simply restarted; I inspect the failure, identify the owner of the fix and prove recovery before promotion.

**Follow-up — Is DevOps only a separate job title?**

No. Job boundaries vary; the principles rely on collaboration and shared outcomes.

*References:* P0 · Original on a reported topic · [ops design principles](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops-design-principles.html) · [E43](../research/INTERVIEW-EXPERIENCES.md#e43)

<a name="dv103"></a>
### 3. Walk me through the DevOps lifecycle from an idea to a production improvement.

**Interview answer**

I start with a small requirement and clear acceptance criteria. The team writes and reviews code, integrates it with automated checks, builds an identifiable artifact, tests and promotes it through controlled environments. After release, telemetry and user feedback show whether it works. An incident or unmet goal becomes input for the next change. The important part is the feedback loop, not memorizing a fixed set of pipeline tools.

**Follow-up — Where does security fit?**

Throughout the lifecycle, from design and dependency review to deployment controls and runtime feedback.

*References:* P0 · Original on a reported topic · [continuous delivery](https://dora.dev/capabilities/continuous-delivery/) · [E45](../research/INTERVIEW-EXPERIENCES.md#e45)

<a name="dv104"></a>
### 4. How are Agile and DevOps related but different?

**Interview answer**

Agile emphasizes iterative product development, feedback and adaptation to customer needs. DevOps extends that feedback loop across delivery and operation so a completed increment can reach users safely and be supported. A team may practice Scrum and still have slow manual releases, while an automated pipeline cannot replace product prioritization. I would use both: small valuable increments, automated checks, controlled releases and actual production feedback.

**Follow-up — Is DevOps an alternative to Agile?**

No. They can complement each other without requiring a particular team ceremony.

*References:* P0 · Original on a reported topic · [principles](https://agilemanifesto.org/principles.html) · [continuous delivery](https://dora.dev/capabilities/continuous-delivery/) · [E44](../research/INTERVIEW-EXPERIENCES.md#e44)

<a name="dv105"></a>
### 5. How do DevOps, SRE and platform engineering differ?

**Interview answer**

DevOps is a broad approach for collaborative delivery and operations. SRE applies engineering methods to reliability, often using service objectives and reducing repetitive operational work. Platform engineering provides reusable capabilities and self-service workflows to application teams. They overlap and may be implemented by the same people. For example, a platform team can provide deployment templates while application teams own their release behavior and SRE helps define safe reliability controls.

**Follow-up — Who owns the customer outcome?**

The service team and organization should agree on clear accountability; responsibility is not transferred by buying a platform.

*References:* P1 · Documentation-based · [platform engineering](https://dora.dev/capabilities/platform-engineering/) · [eliminating toil](https://sre.google/sre-book/eliminating-toil/)

<a name="dv112"></a>
### 6. What is a service owner and why does ownership matter before a deployment?

**Interview answer**

A service owner is the team or accountable role responsible for the service’s health, changes and recovery decisions. It makes escalation clear, especially when infrastructure and application teams share dependencies. Before deploying I would verify who can approve and rollback the change, how to reach them during an incident, and which user-facing signals matter. Ownership does not mean one person must do every operation; it means the decisions are not orphaned.

**Follow-up — How do you handle a shared database dependency?**

Agree on the integration contract, escalation path and decision boundaries with the database owner.

*References:* P0 · Documentation-based · [managing incidents](https://sre.google/sre-book/managing-incidents/) · [ops design principles](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops-design-principles.html)

**Intermediate**

<a name="dv202"></a>
### 7. How would you introduce DevOps practices to a team with completely manual releases?

**Interview answer**

I would first map one real change from commit to production, including approval delays, manual configuration and recovery steps. Then I would automate a small repeatable part, such as building and testing a versioned artifact, while keeping a reviewed manual gate for risky production actions. Once we prove the process in a lower environment, I would automate promotion and verification incrementally. This gives the team measurable confidence instead of a large platform rewrite.

**Follow-up — What would you measure first?**

Time spent waiting, repeatability of the build, deployment failures and recovery effort for that service.

*References:* P1 · Documentation-based · [continuous delivery](https://dora.dev/capabilities/continuous-delivery/) · [value stream management](https://dora.dev/guides/value-stream-management/)

**Advanced**

<a name="dv308"></a>
### 8. How would you balance standard platform workflows against team-specific requirements?

**Interview answer**

A platform should remove common complexity without forcing incompatible services into identical operational choices. I would provide supported paths for building, testing and releasing typical workloads, document security and reliability boundaries, and create a review process for exceptions. Measure whether teams can deliver independently and whether the platform reduces waiting and failures. For example, a service with stricter audit requirements can use the same build artifact path while adding an appropriate approval gate.

**Follow-up — What if all teams bypass the paved path?**

Investigate unmet needs and friction with users; improve the platform rather than only adding restrictions.

*References:* P2 · Documentation-based · [platform engineering](https://dora.dev/capabilities/platform-engineering/) · [continuous delivery](https://dora.dev/capabilities/continuous-delivery/)

<a name="topic-2"></a>
## 2. Safe software delivery and release controls

**Basic**

<a name="dv106"></a>
### 9. What is the difference between continuous integration, delivery and deployment?

**Interview answer**

Continuous integration means integrating changes frequently with fast automated feedback around a shared codebase. Continuous delivery keeps a verified change ready for safe release, while continuous deployment automatically promotes qualifying changes to production. I do not equate the three with installing Jenkins. I would check whether the team can reliably build and test every change and whether the release process includes controlled promotion and runtime verification.

**Follow-up — Can continuous delivery include manual approval?**

Yes. Production release remains a decision even when preparation is automated.

*References:* P0 · Original on a reported topic · [continuous integration](https://dora.dev/capabilities/continuous-integration/) · [continuous delivery](https://dora.dev/capabilities/continuous-delivery/) · [E43](../research/INTERVIEW-EXPERIENCES.md#e43)

<a name="dv107"></a>
### 10. What do development, test, staging and production environments protect?

**Interview answer**

Each environment supplies a different confidence level and risk boundary. Development supports rapid iteration; test environments exercise automated behavior; staging validates representative integration; production serves real users. The artifact should remain traceable as it moves through them, while environment-specific credentials and configuration are supplied separately. I avoid treating staging as perfect proof because production may have different scale, data, permissions or dependency behavior.

**Follow-up — Should you copy real customer records to test by default?**

No. Use approved synthetic or appropriately protected data with suitable permissions.

*References:* P0 · Documentation-based · [continuous delivery](https://dora.dev/capabilities/continuous-delivery/) · [ops design principles](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops-design-principles.html)

<a name="dv108"></a>
### 11. What is the difference between a build artifact, deployment and release?

**Interview answer**

A build artifact is a versioned output such as a JAR or container image. Deployment installs or starts a specific artifact in an environment. Release makes a capability available to the intended users, which may happen separately through a feature flag or routing change. I record the source revision and artifact digest so we can verify exactly what was tested and what was deployed.

**Follow-up — Can an artifact be deployed but not released?**

Yes. A code path may remain off for users until an approved release decision.

*References:* P1 · Documentation-based · [release engineering](https://sre.google/sre-book/release-engineering/) · [deployment automation](https://dora.dev/capabilities/deployment-automation/)

<a name="dv109"></a>
### 12. What is infrastructure as code and why is it part of DevOps?

**Interview answer**

Infrastructure as code defines infrastructure in version-controlled declarations or programs rather than relying on undocumented manual changes. It makes plans reviewable, environments more repeatable and changes easier to trace. For instance, provisioning an application network through Terraform lets the team discuss CIDR, routing and security before creation. It does not eliminate the need to inspect actual state or approve risky changes; I still verify the plan and deployed result.

**Follow-up — Does infrastructure as code automatically prevent drift?**

No. Out-of-band changes, external systems and provider behavior can still create divergence.

*References:* P0 · Original on a reported topic · [ops operations as code](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops-operations-as-code.html) · [version control](https://dora.dev/capabilities/version-control/) · [E46](../research/INTERVIEW-EXPERIENCES.md#e46)

**Intermediate**

<a name="dv203"></a>
### 13. How do you structure a safe release approval without creating a permanent bottleneck?

**Interview answer**

I would classify the risk of a change and define what evidence is needed before it can proceed. Low-risk, reversible changes may be automatically gated by agreed tests and policy checks; a destructive migration or privilege change may require an explicit owner review. I would keep the source revision, artifact, test results and decision record together. This provides an auditable path without making every harmless change wait for the same meeting.

**Follow-up — Can automation remove every production approval?**

No. Required human decisions, regulatory requirements and uncertain rollback paths must still be respected.

*References:* P0 · Documentation-based · [continuous delivery](https://dora.dev/capabilities/continuous-delivery/) · [ops_dev_integ_freq_sm_rev_chg](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/ops_dev_integ_freq_sm_rev_chg.html)

<a name="dv204"></a>
### 14. What is the difference between rolling back and fixing forward?

**Interview answer**

A rollback restores a previously verified compatible version or configuration, reducing the scope of an active regression. A fix forward introduces a correction while retaining some or all of the new state. I would inspect the impact, available known-good artifacts and whether external data or schemas changed before choosing. Rolling back code after an incompatible database migration can worsen an outage, so my recovery decision is based on real compatibility evidence.

**Follow-up — Is a Git revert automatically a production rollback?**

No. It creates a source change; deployment and external state recovery are separate actions.

*References:* P0 · Documentation-based · [ops_dev_integ_freq_sm_rev_chg](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/ops_dev_integ_freq_sm_rev_chg.html) · [release engineering](https://sre.google/sre-book/release-engineering/)

<a name="dv205"></a>
### 15. Why do small batches and trunk-based development matter?

**Interview answer**

Smaller changes are easier to review, test and isolate if they fail. Trunk-based development keeps integration frequent rather than allowing long-lived branches to drift independently. I would still protect the shared branch with rapid feedback and review, and hide unfinished user-facing functionality through controlled mechanisms. For example, pre-integrating a narrow change can reduce the late merge and release risk compared with waiting for an entire feature to finish.

**Follow-up — Does trunk-based development prohibit feature branches?**

No. Brief branches with frequent integration and fast checks can support it.

*References:* P1 · Documentation-based · [working in small batches](https://dora.dev/capabilities/working-in-small-batches/) · [trunk based development](https://dora.dev/capabilities/trunk-based-development/)

<a name="dv206"></a>
### 16. What checks would you require before a production artifact is promoted?

**Interview answer**

I would verify source identity, build reproducibility inputs, the artifact digest and the required automated checks for the exact artifact. Then I would inspect environment authorization, dependency or schema compatibility, and the rollback plan. After promotion I would check a meaningful customer transaction and health signals. Passing a test on a different build or an unrelated environment is not proof that the production rollout should proceed.

**Follow-up — Why not rebuild an approved artifact in each environment?**

Rebuilding can introduce different dependencies or inputs; promote the verified artifact when the platform and policy allow.

*References:* P0 · Documentation-based · [deployment automation](https://dora.dev/capabilities/deployment-automation/) · [test automation](https://dora.dev/capabilities/test-automation/)

**Advanced**

<a name="dv304"></a>
### 17. How would you release a change requiring a database schema update without breaking rollback?

**Interview answer**

I would examine compatibility between old and new application versions before deployment. A common approach is to first introduce additive schema changes, then release code that can tolerate both versions, migrate data safely and only later remove the old schema after dependent versions are gone. I would test rollback against current data and define a stop condition before destructive operations. If old code cannot interpret the new data, rollback is not safe without a specific recovery plan.

**Follow-up — Is reverting the migration file enough to restore previous data?**

No. Source history does not reverse database writes or destructive transformations.

*References:* P1 · Documentation-based · [ops_dev_integ_freq_sm_rev_chg](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/ops_dev_integ_freq_sm_rev_chg.html) · [release engineering](https://sre.google/sre-book/release-engineering/)

<a name="topic-3"></a>
## 3. DORA metrics and continuous improvement

**Basic**

<a name="dv110"></a>
### 18. What are the five DORA software-delivery performance metrics today?

**Interview answer**

I distinguish the older four-key terminology from the current five-metric model. DORA tracks how long committed changes take to reach production, deployment frequency, recovery time after failed deployments, the proportion of deployments needing immediate remediation, and the proportion of unplanned incident-driven deployments. The first three describe throughput, while the last two describe instability. I would use them together for one service rather than targeting individual developers.

**Follow-up — Does current DORA failed deployment recovery time include every outage?**

No. It is specifically recovery from failures caused by deployments; unrelated outages belong in operational reliability measures.

*References:* P0 · Documentation-based · [dora metrics](https://dora.dev/guides/dora-metrics/) · [dora metrics history](https://dora.dev/insights/dora-metrics-history/)

**Intermediate**

<a name="intermediate"></a>
<a name="dv201"></a>
### 19. Which metric would you start with?

**Interview answer**

I’d pair lead time with failure and recovery measures. Faster delivery has limited value if every change creates manual repair work. First I would define what counts as a successful production deployment and an intervention for one service. Then I would collect a small baseline from actual release and incident records, review which constraint matters most to the team, and track the same definition after improving it.

**Follow-up — Would you require a complete metrics platform before starting?**

No. A defensible initial sample can identify a bottleneck; automate measurement when the cost and accuracy justify it.

*References:* P0 · Documentation-based · [dora metrics](https://dora.dev/guides/dora-metrics/)

<a name="dv207"></a>
### 20. How would you measure change lead time and where it is spent?

**Interview answer**

I would define a commit-to-production boundary for the service, associate changes with successful deployment records and calculate elapsed time consistently. Then I would break the path into review, CI, approval and deployment to distinguish processing time from waiting. For example, if a build takes ten minutes but approvals wait two days, making the build faster may have little effect on overall lead time.

**Follow-up — How does lead time differ from coding time?**

Lead time includes the elapsed delivery path from the defined starting boundary, not just time spent editing code.

*References:* P1 · Documentation-based · [dora metrics](https://dora.dev/guides/dora-metrics/) · [value stream management](https://dora.dev/guides/value-stream-management/)

<a name="dv208"></a>
### 21. How do change fail rate and deployment rework rate differ in practice?

**Interview answer**

Both describe instability but use different observations. Change fail rate asks what proportion of deployments require immediate intervention because the change failed. Deployment rework rate asks what proportion of deployments are unplanned and happen to address production incidents. One failed change can lead to several remediation deployments, so the rates need not match. I would label each deployment and its linked incident using consistent definitions before calculating either metric.

**Follow-up — Example: 20 deployments, three needing immediate intervention; five unplanned incident fixes. What are the rates?**

Using those explicit categories, change fail rate is 3/20 = 15%; rework rate is 5/20 = 25%.

*References:* P1 · Documentation-based · [dora metrics](https://dora.dev/guides/dora-metrics/)

**Advanced**

<a name="advanced"></a>
<a name="dv301"></a>
### 22. How would you improve delivery safely?

**Interview answer**

I’d shrink change size, shorten feedback loops and compare outcomes for the same service over time. Comparing unrelated teams can reward the wrong behavior. I would start with a concrete constraint such as code-review waiting time or flaky validation, set a verifiable improvement goal, then pilot one reversible workflow change. Measure both delivery speed and disruption before deciding whether to keep or revert the experiment.

**Follow-up — What if delivery frequency increases and change fail rate gets worse?**

Inspect the kinds of changes, failed safeguards and incident evidence; do not declare success from only the throughput change.

*References:* P1 · Documentation-based · [value stream management](https://dora.dev/guides/value-stream-management/) · [dora metrics](https://dora.dev/guides/dora-metrics/)

<a name="dv302"></a>
### 23. How would you use value-stream mapping to find a delivery bottleneck?

**Interview answer**

I would ask representatives from planning, development, testing, security and operations to map how changes really move today. For each step, distinguish active work from queues, rework and handoffs. Then identify the constraint that creates the largest end-to-end delay or instability, test a small improvement, and monitor its effect. Optimizing an already fast stage while another queue grows may improve a dashboard without improving delivery to users.

**Follow-up — Does each stage need expensive telemetry before mapping?**

No. Start with observed examples, agreed boundaries and representative timing evidence.

*References:* P2 · Documentation-based · [value stream management](https://dora.dev/guides/value-stream-management/) · [wip limits](https://dora.dev/capabilities/wip-limits/)

<a name="dv303"></a>
### 24. Why can increasing the number of simultaneous changes reduce overall delivery speed?

**Interview answer**

Too much work in progress can create long queues, context switching, review delays and integration conflicts. I would measure how many changes are waiting and which dependency or review stage limits flow. Rather than assigning even more work, I would reduce batch size and help complete or unblock existing items. The aim is faster completed valuable changes, not filling every engineer's calendar with work.

**Follow-up — How do you know whether lowering WIP helped?**

Compare completion time, throughput, queue length and defect or rework behavior under similar workload.

*References:* P2 · Documentation-based · [wip limits](https://dora.dev/capabilities/wip-limits/) · [working in small batches](https://dora.dev/capabilities/working-in-small-batches/)

<a name="dv305"></a>
### 25. How do you design an experiment to improve deployment frequency without gaming DORA metrics?

**Interview answer**

I would choose one service and establish current frequency, lead time, intervention rate and recovery behavior. Then change a meaningful process constraint such as large batch sizes or slow feedback, rather than creating no-op releases to raise the count. Compare comparable periods, include instability measures and talk to service owners about actual outcomes. If more deployments do not improve customer value or make operation harder, the experiment needs adjustment.

**Follow-up — Is comparing deployment counts across unrelated services useful?**

Not by itself. Different architectures, constraints and demand make the counts misleading.

*References:* P1 · Documentation-based · [dora metrics](https://dora.dev/guides/dora-metrics/) · [working in small batches](https://dora.dev/capabilities/working-in-small-batches/)

<a name="dv309"></a>
### 26. How do you prove that a process improvement actually reduced production incident impact?

**Interview answer**

I would define the outcome before changing the process, for example fewer failed changes or lower customer-impact duration. Then record baseline data, establish the service and observation window, and identify other changes that could explain the result. Pilot the intervention where we can recover quickly, and compare both delivery and reliability outcomes. If the sample is small or the workload changes substantially, I would describe the uncertainty rather than claiming a causal improvement.

**Follow-up — Can a postmortem action be closed just because a ticket was completed?**

Not necessarily. Verify that the control works and measure the relevant signal after implementation.

*References:* P2 · Documentation-based · [dora metrics](https://dora.dev/guides/dora-metrics/) · [managing incidents](https://sre.google/sre-book/managing-incidents/)

<a name="topic-4"></a>
## 4. Reliability, feedback, security and operational automation

**Basic**

<a name="dv111"></a>
### 27. What is the difference between monitoring and observability in a DevOps lifecycle?

**Interview answer**

Monitoring checks known service conditions, such as error rate or disk capacity, against expected thresholds. Observability helps us ask questions about behavior we did not anticipate by examining useful telemetry and its context. I would instrument request success, latency and dependencies so a failed deployment can be traced from a user symptom to an affected component. Dashboards and alerts are valuable only if the underlying signals lead to a decision.

**Follow-up — Do logs by themselves make a service observable?**

No. They need relevant content, context and access, and other signals may be necessary.

*References:* P0 · Documentation-based · [ops design principles](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops-design-principles.html) · [implementing slos](https://sre.google/workbook/implementing-slos/)

**Intermediate**

<a name="dv209"></a>
### 28. How do you choose between automated operational work and a manual runbook?

**Interview answer**

I automate repeatable, well-understood work when the outcome and inputs can be verified safely. For unpredictable incidents or high-impact data changes I would start with an explicit runbook and a human decision, then automate safe diagnostic or bounded mitigation steps separately. For example, collecting sanitized health evidence is usually easier to automate than deciding whether to terminate a database workload. I consider failure modes, retry behavior and ownership before automating.

**Follow-up — When should automation stop and ask for help?**

At undefined state, uncertain target, exceeded impact limits or an action without a proven safe fallback.

*References:* P1 · Documentation-based · [ops operations as code](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops-operations-as-code.html) · [eliminating toil](https://sre.google/sre-book/eliminating-toil/)

<a name="dv210"></a>
### 29. How does a blameless postmortem improve delivery and operations?

**Interview answer**

A postmortem reconstructs what happened, what signals were available, why existing controls allowed the impact, and how recovery occurred. A blameless approach avoids making individual fault the end of the analysis. I would examine system conditions and decisions, then assign corrective actions with owners and measurable completion. For example, if a release skipped a health gate, restore that control and test that a similar failure is actually caught.

**Follow-up — Does blameless mean no one is accountable?**

No. Accountability for corrective work and appropriate decisions remains; blame is not a substitute for systemic improvement.

*References:* P1 · Documentation-based · [postmortem culture](https://sre.google/sre-book/postmortem-culture/)

<a name="dv211"></a>
### 30. How do you distinguish operational toil from valuable engineering work?

**Interview answer**

Toil is recurring operational effort that is manual, repetitive, automatable and often grows with service usage without lasting improvement. Not every manual activity is toil: investigating a novel incident can produce significant learning. I would track repeated tasks, time and risk, then select work whose automation or redesign improves future operations. For example, regularly correcting the same configuration drift is a candidate for removing the underlying source of recurrence.

**Follow-up — Does automating a poorly understood procedure always reduce toil?**

Not necessarily. It can create more failures and maintenance if the process or target is unreliable.

*References:* P1 · Documentation-based · [eliminating toil](https://sre.google/sre-book/eliminating-toil/)

<a name="dv212"></a>
### 31. How would you bring security into the development lifecycle without blocking all releases?

**Interview answer**

I would involve security requirements early, use dependency and secret checks during development, and apply risk-based gates before promotion. High-impact findings must have a clear decision owner; low-risk issues can follow an agreed remediation policy. Security controls should produce actionable evidence for the team, not just delay the final release. I would also secure runtime access and monitor unexpected behavior because code checks cannot detect every operational risk.

**Follow-up — Can a security scan with no findings prove the system is secure?**

No. It only covers the rules, inputs and scope actually scanned.

*References:* P0 · Documentation-based · [pervasive security](https://dora.dev/capabilities/pervasive-security/) · [final](https://csrc.nist.gov/pubs/sp/800/218/final)

**Advanced**

<a name="dv306"></a>
### 32. How do you use service-level objectives and error budgets in release decisions?

**Interview answer**

An SLO sets a target for a user-relevant indicator over a window; the error budget represents acceptable unreliability under that target. I would compare the budget consumption and the risk of a proposed release. If the service is spending its budget too quickly, the agreed policy may pause risky features and prioritize reliability improvements. If the budget is healthy, controlled changes can continue. The decision should be explicit rather than based on a single alert.

**Follow-up — Does an error budget guarantee no downtime?**

No. It provides a measurable tolerance and an agreed decision mechanism.

*References:* P1 · Documentation-based · [implementing slos](https://sre.google/workbook/implementing-slos/) · [error budget policy](https://sre.google/workbook/error-budget-policy/)

<a name="dv307"></a>
### 33. How do you design safe automated recovery rather than a restart loop?

**Interview answer**

I would begin with reliable evidence that identifies both the failure and the correct scope. The automated action should be limited, idempotent where practical, time bounded and observable. If a single stateless replica is unhealthy, replacing that replica can be safer than restarting an entire cluster. I would include cooldowns, escalation and a failure limit so automation cannot repeatedly amplify an incident. Validate the recovery with representative health, not merely process state.

**Follow-up — What if the recovery action is not idempotent?**

Add a durable execution token or explicit reconciliation; otherwise require manual verification before retrying.

*References:* P1 · Documentation-based · [ops operations as code](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops-operations-as-code.html) · [ops design principles](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops-design-principles.html)

## Quick revision

- [What does DevOps change in a team?](#dv101)
- [Walk me through the DevOps lifecycle from an idea to a production improvement.](#dv103)
- [What is the difference between continuous integration, delivery and deployment?](#dv106)
- [What is the difference between a build artifact, deployment and release?](#dv108)
- [What are the five DORA software-delivery performance metrics today?](#dv110)
- [How do you structure a safe release approval without creating a permanent bottleneck?](#dv203)
- [What is the difference between rolling back and fixing forward?](#dv204)
- [What checks would you require before a production artifact is promoted?](#dv206)
- [How would you measure change lead time and where it is spent?](#dv207)
- [How do change fail rate and deployment rework rate differ in practice?](#dv208)
- [How does a blameless postmortem improve delivery and operations?](#dv210)
- [How do you use service-level objectives and error budgets in release decisions?](#dv306)

## References

Technical sources retrieved 2026-12-31. Candidate reports supply themes, not guaranteed employer wording. Detailed practical tools are covered in separate chapters.

- [principles](https://agilemanifesto.org/principles.html)
- [canarying releases](https://sre.google/workbook/canarying-releases/)
- [continuous delivery](https://dora.dev/capabilities/continuous-delivery/)
- [continuous integration](https://dora.dev/capabilities/continuous-integration/)
- [deployment automation](https://dora.dev/capabilities/deployment-automation/)
- [dora metrics](https://dora.dev/guides/dora-metrics/)
- [error budget policy](https://sre.google/workbook/error-budget-policy/)
- [dora metrics history](https://dora.dev/insights/dora-metrics-history/)
- [managing incidents](https://sre.google/sre-book/managing-incidents/)
- [final](https://csrc.nist.gov/pubs/sp/800/218/final)
- [ops design principles](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops-design-principles.html)
- [ops operations as code](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops-operations-as-code.html)
- [platform engineering](https://dora.dev/capabilities/platform-engineering/)
- [postmortem culture](https://sre.google/sre-book/postmortem-culture/)
- [release engineering](https://sre.google/sre-book/release-engineering/)
- [pervasive security](https://dora.dev/capabilities/pervasive-security/)
- [implementing slos](https://sre.google/workbook/implementing-slos/)
- [working in small batches](https://dora.dev/capabilities/working-in-small-batches/)
- [ops_dev_integ_freq_sm_rev_chg](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/ops_dev_integ_freq_sm_rev_chg.html)
- [test automation](https://dora.dev/capabilities/test-automation/)
- [eliminating toil](https://sre.google/sre-book/eliminating-toil/)
- [trunk based development](https://dora.dev/capabilities/trunk-based-development/)
- [version control](https://dora.dev/capabilities/version-control/)
- [value stream management](https://dora.dev/guides/value-stream-management/)
- [wip limits](https://dora.dev/capabilities/wip-limits/)

- [Interview evidence E43–E46](../research/INTERVIEW-EXPERIENCES.md#e43)
- [DORA current metrics](https://dora.dev/guides/dora-metrics/) · [Previous source X1](../research/SOURCES.md)
- [Google SRE incident management](https://sre.google/sre-book/managing-incidents/) · [Previous source X36](../research/SOURCES.md)

[Home](../README.md) · [Concepts](devops-fundamentals.md) · [Scenarios and tricky](devops-fundamentals-scenarios-and-tricky.md) · [Debug](../cheatsheets/devops-fundamentals.md)
