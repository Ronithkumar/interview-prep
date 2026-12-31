# DevOps and SDLC · 19 scenario and tricky questions

[Home](../README.md) · [Concepts](devops-fundamentals.md) · [Debug](../cheatsheets/devops-fundamentals.md) · [Speaking guide](../SPEAKING.md)

Use these original practice incidents as hypothetical situations. Name the impact, your goal, the evidence that changes your decision, the bounded action and how you would verify recovery. Do not claim these scenarios as personal employment history.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
Start with Scenarios, then challenge your assumptions with Tricky questions. [Practice labs](#labs).
- [1. Delivery flow, feedback and test quality](#topic-1) · 6 questions · [Scenarios](#dv401) / [Tricky](#dv505)
- [2. Release risk, rollback and production validation](#topic-2) · 6 questions · [Scenarios](#dv403) / [Tricky](#dv504)
- [3. Operational ownership and sustainable work](#topic-3) · 4 questions · [Scenarios](#dv405) / [Tricky](#dv503)
- [4. Measurement and interpreting delivery outcomes](#topic-4) · 3 questions · [Scenarios](#dv409) / [Tricky](#dv501)

<a name="topic-1"></a>
## 1. Delivery flow, feedback and test quality

**Scenarios**

<a name="dv401"></a>
### 1. Releases are faster but more incidents occur. What would you do?

**Situation and task**

I’d establish the service, observation window and incident impact. The immediate task is to find which delivery control weakened rather than assuming speed is the cause.

**Action**

I’d match incidents to deployments and inspect the first failed control. If skipped tests explain the rise, I’d reinstate that gate for risky changes. I would compare change sizes, pipeline checks, deployment frequency and the proportion of changes requiring intervention, then pilot the corrective gate on a narrow set of changes.

**Result to verify**

I’d compare failed deployments and recovery time over comparable release windows, then keep a regression check for the missed failure.

**Rollback boundary**

Restore the previous release process if the pilot increases disruption.

**Follow-up — What if failures are unrelated to releases?**

Separate the unrelated operational incidents and focus the delivery metric on confirmed deployment-induced failures.

**Prevent recurrence**

Maintain risk-based quality gates and review throughput alongside stability metrics.

[Commands and interpretation](../cheatsheets/devops-fundamentals.md#case-dv401)

*References:* P0 · Original scenario · [dora metrics](https://dora.dev/guides/dora-metrics/) · [ops_dev_integ_freq_sm_rev_chg](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/ops_dev_integ_freq_sm_rev_chg.html)

<a name="dv402"></a>
### 2. A manual release takes three days, but its build takes ten minutes. Where would you improve it?

**Situation and task**

I’d map the actual flow from approved change through production release, including queue time and handoffs. I would preserve current approval rules until their purpose is clear.

**Action**

I would trace timestamps for approval requests, build completion, test sign-off and deployment. If test completion waits two days for an unrelated scheduling meeting, I would propose a risk-based approval backed by the exact evidence needed for that change. I would pilot it on low-risk releases and keep stronger review for irreversible operations.

**Result to verify**

I’d compare elapsed lead time, waiting time, intervention rate and approval audit completeness for comparable changes.

**Rollback boundary**

I’d restore the previous approval path for changes outside the approved pilot or if intervention rates rise.

**Follow-up — Would adding more build agents solve this?**

Not if waiting for an approval is the actual constraint.

**Prevent recurrence**

Make control evidence visible and periodically review queue bottlenecks.

[Commands and interpretation](../cheatsheets/devops-fundamentals.md#case-dv402)

*References:* P1 · Original scenario · [value stream management](https://dora.dev/guides/value-stream-management/) · [wip limits](https://dora.dev/capabilities/wip-limits/)

<a name="dv407"></a>
### 3. A pipeline's tests fail randomly and developers rerun until green. What would you change?

**Situation and task**

I’d identify which checks are flaky and how often they provide inconsistent results for the same source and inputs. The aim is trustworthy feedback.

**Action**

I’d compare repeated runs of identical revisions and capture failure logs, runner/environment differences and external dependency state. If the test is genuinely nondeterministic, I would fix isolation or timing and temporarily quarantine only through an approved process that retains alternative coverage. I would avoid declaring all intermittent failures harmless, because some can expose real concurrency bugs.

**Result to verify**

I’d verify repeated identical runs, genuine failures still fail, and the team no longer relies on blind rerun.

**Rollback boundary**

I’d restore or replace the quarantine if it conceals a required behavior or if a production regression escapes.

**Follow-up — Can a retry change the meaning of a release gate?**

Yes. A policy that passes on any successful rerun can hide failures; define retry semantics and evidence explicitly.

**Prevent recurrence**

Track flaky checks with owners, expiration and reproducibility criteria.

[Commands and interpretation](../cheatsheets/devops-fundamentals.md#case-dv407)

*References:* P0 · Original scenario · [test automation](https://dora.dev/capabilities/test-automation/) · [continuous integration](https://dora.dev/capabilities/continuous-integration/)

<a name="dv410"></a>
### 4. Deployment rework rises while the change fail rate stays flat. What would you investigate?

**Situation and task**

I’d confirm that both ratios use consistent deployment populations and definitions. I would look for a change in remediation volume or classification.

**Action**

I’d inspect failed deployment records, the number of unplanned incident-driven deployments and recurring fixes. One original failure may cause several remedial deployments; unrelated production incidents can also trigger unplanned patches. I would group rework by incident, identify recurring underlying causes, and test prevention where the volume is concentrated instead of manipulating how changes are counted.

**Result to verify**

I’d verify the same-scope rework and fail rates, number of affected incidents and recovery behavior over comparable periods.

**Rollback boundary**

If an improvement creates more remediation or delays safe recovery, I’d revert the pilot and keep the baseline definition.

**Follow-up — Could a single deployment be both an unplanned fix and a failed deployment?**

Yes, if the fix itself requires immediate intervention; classify according to each metric definition.

**Prevent recurrence**

Tag planned and incident-driven deployments consistently and track repeated remediation per incident.

[Commands and interpretation](../cheatsheets/devops-fundamentals.md#case-dv410)

*References:* P1 · Original scenario · [dora metrics](https://dora.dev/guides/dora-metrics/) · [value stream management](https://dora.dev/guides/value-stream-management/)

**Tricky questions**

<a name="dv505"></a>
### 5. Why might two teams have identical deployment frequency but different lead times?

**Interview answer**

Deployment frequency counts how often deployments happen. Lead time measures the elapsed path from a committed change to its production delivery. Two services could both deploy once a day, but one ships that day's changes while the other batches changes held for a week. I would examine age and size of changes, waiting stages and service context rather than treating equal frequency as equal delivery efficiency.

**Follow-up — Which metric reveals a long review queue?**

Change lead time can reveal the symptom; value-stream timing pinpoints the queue.

*References:* P1 · Documentation-based · [dora metrics](https://dora.dev/guides/dora-metrics/) · [value stream management](https://dora.dev/guides/value-stream-management/)

<a name="dv507"></a>
### 6. Can successful test counts rise while production stability falls?

**Interview answer**

Yes. The number of tests is not their meaningful coverage. Additional weak tests may pass while a critical interaction remains untested, or skipped environments may hide production differences. I would look at the specific missed failures, required paths and whether test evidence covers the exact artifact and relevant behavior. Improve the tests and deployment safeguards according to the observed gap.

**Follow-up — Should test count alone be a quality goal?**

No. Prefer meaningful behavior coverage, representative validation and actionable failure feedback.

*References:* P1 · Documentation-based · [test automation](https://dora.dev/capabilities/test-automation/) · [dora metrics](https://dora.dev/guides/dora-metrics/)

<a name="topic-2"></a>
## 2. Release risk, rollback and production validation

**Scenarios**

<a name="dv403"></a>
### 7. Production users cannot complete a purchase just after a green release. What evidence comes first?

**Situation and task**

I’d declare severity based on failed user transactions and identify affected cohorts. My first goal is recovery without disrupting unaffected users.

**Action**

I’d compare the actual deployed artifact and configuration with the approved build, then correlate request failures with rollout timing and dependency health. If failures concentrate on the new version and rollback compatibility is known, I would stop promotion and return the affected cohort to the verified old artifact. Otherwise I would isolate the failing path and escalate to its owner.

**Result to verify**

I’d repeat a representative purchase with approved synthetic data, check the affected cohort error rate and confirm the expected artifact identity.

**Rollback boundary**

If rollback would conflict with data or external state, I’d leave it paused and coordinate a compatible forward fix.

**Follow-up — Does the green pipeline prove the change cannot be the cause?**

No. It shows that the checks actually executed against their tested inputs passed.

**Prevent recurrence**

Require user-path verification as a promotion gate; preserve the deployment and incident timeline.

[Commands and interpretation](../cheatsheets/devops-fundamentals.md#case-dv403)

*References:* P0 · Original scenario · [canarying releases](https://sre.google/workbook/canarying-releases/) · [managing incidents](https://sre.google/sre-book/managing-incidents/)

<a name="dv404"></a>
### 8. A critical production fix is blocked by a required security control. How do you respond?

**Situation and task**

I’d assess user impact, the exact blocking finding, and the approved emergency change process with the incident and security owners.

**Action**

I would not silently remove the gate. I’d inspect whether the finding is real, whether an alternative patch avoids it, and whether the predefined emergency policy allows a narrowly scoped exception with compensating controls and time limit. The approved decision, artifact and residual risk must be recorded. If no safe exception exists I would use an alternative mitigation while preparing the fix.

**Result to verify**

I’d verify both the original incident recovery and the compensating security controls; confirm normal gates return for later changes.

**Rollback boundary**

If the approved emergency release causes new impact, stop promotion and use the agreed compatible recovery option; close the exception when it expires.

**Follow-up — Can an urgent incident authorize you to waive any security requirement alone?**

No. Follow the delegated decision boundaries and escalation process.

**Prevent recurrence**

Rehearse emergency change paths and remove root causes of recurring blocked fixes.

[Commands and interpretation](../cheatsheets/devops-fundamentals.md#case-dv404)

*References:* P0 · Original scenario · [pervasive security](https://dora.dev/capabilities/pervasive-security/) · [final](https://csrc.nist.gov/pubs/sp/800/218/final)

<a name="dv408"></a>
### 9. A staging deployment passes but production rejects requests because of a configuration difference. What would you inspect?

**Situation and task**

I’d establish the failing customer path and compare production with the validated environment without exposing confidential configuration.

**Action**

I’d compare the deployed artifact digest, effective configuration version, identity permissions, feature flags and dependency endpoints. A matching JAR or image does not guarantee matching behavior. If a known production-only override is invalid, I would fix that setting through the approved change path on limited capacity or restore the previous compatible value. I would add a preflight validation for the missed requirement.

**Result to verify**

I’d repeat the affected request and verify the effective configuration revision, success rate and dependency behavior.

**Rollback boundary**

If the configuration change expands impact, restore the previous verified value and hold rollout.

**Follow-up — Should you copy staging credentials into production to make them match?**

No. Validate expected differences and preserve each environment's access boundary.

**Prevent recurrence**

Validate environment-specific contracts, not just artifact hashes.

[Commands and interpretation](../cheatsheets/devops-fundamentals.md#case-dv408)

*References:* P0 · Original scenario · [deployment automation](https://dora.dev/capabilities/deployment-automation/) · [ops design principles](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops-design-principles.html)

<a name="dv411"></a>
### 10. A release appears to require rolling back a destructive database migration. What must happen before acting?

**Situation and task**

I’d establish current data state, user impact and compatibility of old and new code. Unverified rollback can create more data loss.

**Action**

I would inspect migration evidence, writes since the change and the tested recovery points with the database and application owners. If the old artifact cannot safely interpret present schema or data, immediately reverting code is unsafe. I would isolate risky writes, select a compatible forward fix or authorized restore procedure, and validate it in a representative environment before affecting production.

**Result to verify**

I’d verify critical reads and writes, data consistency, user behavior and recovery-point impact against the agreed objectives.

**Rollback boundary**

Stop if the recovery action threatens additional data loss or exceeds agreed recovery objectives; preserve evidence and escalate.

**Follow-up — Can Git history restore deleted database records?**

No. Use an authorized database recovery mechanism and validated backups.

**Prevent recurrence**

Use backward-compatible migration stages, rehearsal and separately protected restores.

[Commands and interpretation](../cheatsheets/devops-fundamentals.md#case-dv411)

*References:* P0 · Original scenario · [ops_dev_integ_freq_sm_rev_chg](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/ops_dev_integ_freq_sm_rev_chg.html) · [release engineering](https://sre.google/sre-book/release-engineering/)

**Tricky questions**

<a name="dv504"></a>
### 11. Can a feature flag be disabled while a deployment still affects users?

**Interview answer**

Yes. The flag may hide a user-facing feature, but the new binary, dependencies, background workers or migrations can still change behavior. A flag is an additional control, not proof of zero deployment impact. I would verify baseline service behavior and resource usage even while the feature is off.

**Follow-up — Can a flag replace rollback planning?**

No. Some failure modes are outside the flag's scope.

*References:* P0 · Documentation-based · [canarying releases](https://sre.google/workbook/canarying-releases/) · [release engineering](https://sre.google/sre-book/release-engineering/)

<a name="dv506"></a>
### 12. Do two deployments occurring shortly before an outage prove that both caused it?

**Interview answer**

No. Temporal correlation gives candidate hypotheses, not proof of causality. I would check the affected cohorts, component-level signals, exact revisions, dependency state and which change is capable of producing the observed failure. Testing a safe narrow mitigation or reproducing the issue can strengthen the evidence. Avoid reverting unrelated releases simply because they are recent.

**Follow-up — What if both changes interact?**

Treat the interaction as a distinct hypothesis and reproduce or validate their combination safely.

*References:* P1 · Documentation-based · [managing incidents](https://sre.google/sre-book/managing-incidents/)

<a name="topic-3"></a>
## 3. Operational ownership and sustainable work

**Scenarios**

<a name="dv405"></a>
### 13. A team spends hours every week manually correcting configuration drift. How do you reduce that toil?

**Situation and task**

I’d identify what configuration differs, what actor changes it, and whether the desired state is correctly documented. The goal is durable reduction in repeated effort.

**Action**

I’d collect examples of the drift, compare declared and actual state, and determine whether unmanaged changes or a faulty reconciler cause the divergence. Then I’d put the desired configuration and validation into version control, dry-run a bounded reconciliation and address the reason manual intervention was needed. I would avoid blindly applying a plan that replaces valuable live state.

**Result to verify**

I’d track recurring incidents, manual correction time and post-reconciliation validation for the same environment.

**Rollback boundary**

I’d restore the last verified compatible configuration or pause the reconciler if it affects unexpected resources.

**Follow-up — Why not immediately force the desired state everywhere?**

Because out-of-band changes may represent necessary emergency actions or data-bearing resources; confirm intent and impact first.

**Prevent recurrence**

Record approved exceptions, monitor drift and route infrastructure changes through a reviewed path.

[Commands and interpretation](../cheatsheets/devops-fundamentals.md#case-dv405)

*References:* P0 · Original scenario · [ops operations as code](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops-operations-as-code.html) · [eliminating toil](https://sre.google/sre-book/eliminating-toil/)

<a name="dv406"></a>
### 14. An incident spans three services and nobody agrees who leads the recovery. What would you do?

**Situation and task**

I’d establish the impact, escalation mechanism and incident coordination channel. Immediate priority is to prevent multiple conflicting mitigations.

**Action**

I’d establish an incident lead and assign owners for operational changes, evidence collection and communication according to the team’s incident procedure. Each team would report its observations and competing hypothesis with a common timeline. Only the designated decision owner would coordinate state-changing mitigations. I would prioritize a reversible change to the affected area rather than three simultaneous fixes.

**Result to verify**

I’d verify customer recovery and that all temporary changes are captured before handing back ownership.

**Rollback boundary**

If the selected mitigation fails or enlarges impact, coordinate reversal through the same decision owner.

**Follow-up — Should every engineer stop investigating?**

No. Parallel read-only investigations can continue if coordinated; changes to the same state need deliberate ownership.

**Prevent recurrence**

Maintain service ownership, escalation contacts and practiced incident roles.

[Commands and interpretation](../cheatsheets/devops-fundamentals.md#case-dv406)

*References:* P0 · Original scenario · [managing incidents](https://sre.google/sre-book/managing-incidents/)

**Tricky questions**

<a name="dv503"></a>
### 15. Does automating every manual operation automatically make a team mature in DevOps?

**Interview answer**

No. Automation can repeat an incorrect or unsafe action faster. I care about repeatability, verified inputs, measurable outcomes and clear recovery boundaries. Automating safe diagnostics and bounded changes can reduce toil; automating an uncertain destructive process can increase it. Maturity also includes ownership, feedback and continuous improvement, not just a count of scripts.

**Follow-up — What should precede automation of a risky recurring task?**

Understand the procedure and failure modes, establish permission and safe fallback, then validate a bounded implementation.

*References:* P1 · Documentation-based · [ops operations as code](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops-operations-as-code.html) · [eliminating toil](https://sre.google/sre-book/eliminating-toil/)

<a name="dv508"></a>
### 16. If a postmortem has no individual blame, does it mean there is no corrective owner?

**Interview answer**

No. A blameless postmortem examines the technical and organizational conditions surrounding the failure rather than ending the analysis at a person. Corrective actions still need accountable owners, deadlines and verifiable outcomes. For example, the team should identify why a dangerous config passed review and assign the missing validation control to an owner, then test it against the failure mode.

**Follow-up — What should be reviewed before closing the action?**

Evidence that the agreed control works or that the risk was deliberately accepted by its accountable owner.

*References:* P1 · Documentation-based · [postmortem culture](https://sre.google/sre-book/postmortem-culture/)

<a name="topic-4"></a>
## 4. Measurement and interpreting delivery outcomes

**Scenarios**

<a name="dv409"></a>
### 17. A provider outage appears in the team's failed-deployment recovery time. Is that correct?

**Situation and task**

I’d establish whether the outage was caused by a deployment or was an independent operational failure. The objective is consistent measurement without hiding actual customer impact.

**Action**

I’d compare deployment and incident timelines, affected resources and the documented remediation. If a cloud provider outage began without a causative deployment, I would track its recovery in operational reliability metrics rather than DORA failed-deployment recovery time. If a change amplified the outage, I would document the causal link carefully and apply the team's agreed classification instead of treating every temporal coincidence as a failed deployment.

**Result to verify**

I’d reconcile classifications against incident records and verify that customer-impact duration is still reported elsewhere.

**Rollback boundary**

If evidence is inconclusive, I’d mark the classification uncertain and avoid altering the metric definition mid-comparison.

**Follow-up — Does excluding independent outages mean ignoring them?**

No. They remain important operational reliability events.

**Prevent recurrence**

Define metric boundaries and retain deployment-to-incident correlation evidence.

[Commands and interpretation](../cheatsheets/devops-fundamentals.md#case-dv409)

*References:* P1 · Original scenario · [dora metrics](https://dora.dev/guides/dora-metrics/) · [dora metrics history](https://dora.dev/insights/dora-metrics-history/)

**Tricky questions**

<a name="dv501"></a>
### 18. Is deployment frequency a target for individuals?

**Interview answer**

No. It describes a delivery system. A higher count alone says little about customer outcomes. If managers reward individual deployment counts, people could split changes or ship meaningless releases without improving delivery. I would measure a service across a comparable window, combine its throughput and instability measures, and review the team’s actual customer outcomes rather than treating one count as a productivity score.

**Follow-up — What should the team optimize?**

Delivery of valuable, safe changes, with improvements guided by multiple contextual measures.

*References:* P0 · Documentation-based · [dora metrics](https://dora.dev/guides/dora-metrics/)

<a name="dv502"></a>
### 19. If there were zero failed deployments and no deployments at all, is change fail rate zero percent?

**Interview answer**

No. With no deployments as a denominator, the rate is undefined for that window. Recording zero percent implies observed deployments happened without failures, which is a different claim. I would report no eligible deployments and inspect a suitable comparable period instead of inventing a value.

**Follow-up — What if there are ten deployments and zero interventions?**

Under that explicit definition, the observed rate is 0/10 = 0%; that does not guarantee future changes are safe.

*References:* P0 · Documentation-based · [dora metrics](https://dora.dev/guides/dora-metrics/)

## Labs

## A · DORA metrics with a synthetic sample

Use a five-day observation window with 20 deployments. Lead minutes are 10, 20, …, 200. Deployments 4, 10 and 19 require immediate intervention and recover in 30, 60 and 90 minutes respectively. Deployments 5, 7, 11, 12 and 20 are unplanned incident-driven rework. An unrelated provider outage is not a deployment.

Calculate deployment frequency, median lead time, change fail rate, deployment rework rate and median failed deployment recovery time. Then describe the values for a window with no deployments.

**Pass** if you distinguish the per-deployment denominators and the recovery-time subset, and explain why no eligible denominator is not an observed zero percent failure.

<details><summary>Check the synthetic output</summary>

20 deployments / 5 days = 4 per day. Median change lead time = 105 minutes. Change fail rate = 3/20 = 15%. Deployment rework rate = 5/20 = 25%. Median failed deployment recovery = 60 minutes. An empty denominator yields undefined rates. The fixture can be checked offline from the repository root:

```bash
python3 tools/check_delivery_metrics.py
```

</details>

## B · Find the process constraint

For a fictional change, review work lasts 20 minutes, review waiting 240, build 10, test 60, approval waiting 360 and deployment/verification 15. Draw the path and classify active time versus waiting. Design one low-risk improvement that preserves the purpose of the approval.

**Pass** if totals are 105 minutes active plus 600 waiting = 705 elapsed, the largest individual wait is approval at 360 minutes, and your proposed improvement has a rollback condition and stability check. The fixture script verifies the arithmetic.

## C · Tabletop: production release failure

Without accessing a live system, assign the following hypothetical roles: incident lead, application owner, database owner and communications. A new release fails one user transaction; the previous artifact is available, but schema compatibility has not been verified.

**Pass** if the group pauses promotion, scopes the customer impact, obtains a compatibility decision from the database owner, selects a bounded reversible action where possible and defines a representative recovery check. A green CI result or Git revert alone is insufficient.


[Home](../README.md) · [Concepts](devops-fundamentals.md) · [Scenarios and tricky](devops-fundamentals-scenarios-and-tricky.md) · [Debug](../cheatsheets/devops-fundamentals.md)
