# DevOps and SDLC · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/devops-fundamentals.md) · [Scenarios](../interview-questions/devops-fundamentals-scenarios-and-tricky.md) · [Safety guide](README.md)

Use these operational cases when the failure is in delivery flow, release governance, ownership, process quality or measurement. For a tool-specific outage, follow the corresponding tool guide. Evidence queries below are read-only checks using your own authorized pipeline, incident and monitoring records; field names describe evidence to collect, not a universal vendor API. Never include confidential logs or credentials in incident tickets.

## Find the symptom

- [Releases are faster but more incidents occur. What would you do?](#case-dv401)
- [A manual release takes three days, but its build takes ten minutes. Where would you improve it?](#case-dv402)
- [Production users cannot complete a purchase just after a green release. What evidence comes first?](#case-dv403)
- [A critical production fix is blocked by a required security control. How do you respond?](#case-dv404)
- [A team spends hours every week manually correcting configuration drift. How do you reduce that toil?](#case-dv405)
- [An incident spans three services and nobody agrees who leads the recovery. What would you do?](#case-dv406)
- [A pipeline's tests fail randomly and developers rerun until green. What would you change?](#case-dv407)
- [A staging deployment passes but production rejects requests because of a configuration difference. What would you inspect?](#case-dv408)
- [A provider outage appears in the team's failed-deployment recovery time. Is that correct?](#case-dv409)
- [Deployment rework rises while the change fail rate stays flat. What would you investigate?](#case-dv410)
- [A release appears to require rolling back a destructive database migration. What must happen before acting?](#case-dv411)

## Basic evidence record

    Service and environment / affected user operation
    Source revision / build ID / artifact digest
    Deployment or change ID and UTC start/end
    Incident ID / user impact / competing explanations
    Authorized decision owner and planned mitigation
    Before/after user checks / rollback condition

**R** Compare change, deployment and incident IDs in the same service and period. Distinguish rollbacks from unrelated alerts.

**C** Use the incident decision for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## Case DV401

[DV401 · Releases are faster but more incidents occur. What would you do?](../interview-questions/devops-fundamentals-scenarios-and-tricky.md#dv401)

**Scope** — I’d establish the service, observation window and incident impact. The immediate task is to find which delivery control weakened rather than assuming speed is the cause.

**R · Evidence to collect** — Compare source SHA, deployment ID, artifact digest, first customer-impact time, incident ID, test evidence and remediation. Distinguish rollbacks from unrelated alerts.

**Interpret** — A rise in deployment-correlated incidents warrants investigation; a temporal association alone does not prove causation.

**Mitigate · C** — I’d match incidents to deployments and inspect the first failed control. If skipped tests explain the rise, I’d reinstate that gate for risky changes. I would compare change sizes, pipeline checks, deployment frequency and the proportion of changes requiring intervention, then pilot the corrective gate on a narrow set of changes.

**Rollback** — Restore the previous release process if the pilot increases disruption.

**Verify** — I’d compare failed deployments and recovery time over comparable release windows, then keep a regression check for the missed failure.

**Prevent** — Maintain risk-based quality gates and review throughput alongside stability metrics.

[dora metrics](https://dora.dev/guides/dora-metrics/) · [ops_dev_integ_freq_sm_rev_chg](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/ops_dev_integ_freq_sm_rev_chg.html)

## Case DV402

[DV402 · A manual release takes three days, but its build takes ten minutes. Where would you improve it?](../interview-questions/devops-fundamentals-scenarios-and-tricky.md#dv402)

**Scope** — I’d map the actual flow from approved change through production release, including queue time and handoffs. I would preserve current approval rules until their purpose is clear.

**R · Evidence to collect** — Capture a representative change ID with commit, build start/end, test sign-off, approval-request and approval timestamps, deployment time and incident outcome.

**Interpret** — Most elapsed time can be waiting even when individual work stages are fast.

**Mitigate · C** — I would trace timestamps for approval requests, build completion, test sign-off and deployment. If test completion waits two days for an unrelated scheduling meeting, I would propose a risk-based approval backed by the exact evidence needed for that change. I would pilot it on low-risk releases and keep stronger review for irreversible operations.

**Rollback** — I’d restore the previous approval path for changes outside the approved pilot or if intervention rates rise.

**Verify** — I’d compare elapsed lead time, waiting time, intervention rate and approval audit completeness for comparable changes.

**Prevent** — Make control evidence visible and periodically review queue bottlenecks.

[value stream management](https://dora.dev/guides/value-stream-management/) · [wip limits](https://dora.dev/capabilities/wip-limits/)

## Case DV403

[DV403 · Production users cannot complete a purchase just after a green release. What evidence comes first?](../interview-questions/devops-fundamentals-scenarios-and-tricky.md#dv403)

**Scope** — I’d declare severity based on failed user transactions and identify affected cohorts. My first goal is recovery without disrupting unaffected users.

**R · Evidence to collect** — Inspect the deployment event, source and artifact IDs, current revision, user-journey synthetic results, affected cohort, and redacted error/request IDs.

**Interpret** — A good process-level health signal can coexist with user-path failure.

**Mitigate · C** — I’d compare the actual deployed artifact and configuration with the approved build, then correlate request failures with rollout timing and dependency health. If failures concentrate on the new version and rollback compatibility is known, I would stop promotion and return the affected cohort to the verified old artifact. Otherwise I would isolate the failing path and escalate to its owner.

**Rollback** — If rollback would conflict with data or external state, I’d leave it paused and coordinate a compatible forward fix.

**Verify** — I’d repeat a representative purchase with approved synthetic data, check the affected cohort error rate and confirm the expected artifact identity.

**Prevent** — Require user-path verification as a promotion gate; preserve the deployment and incident timeline.

[canarying releases](https://sre.google/workbook/canarying-releases/) · [managing incidents](https://sre.google/sre-book/managing-incidents/)

## Case DV404

[DV404 · A critical production fix is blocked by a required security control. How do you respond?](../interview-questions/devops-fundamentals-scenarios-and-tricky.md#dv404)

**Scope** — I’d assess user impact, the exact blocking finding, and the approved emergency change process with the incident and security owners.

**R · Evidence to collect** — Record scanner finding ID, severity, exact artifact SHA/digest, reachable risk, incident severity, approval owner, policy/expiry and recovery evidence.

**Interpret** — A required control can be a real protective signal or a false positive; neither warrants an undocumented bypass.

**Mitigate · C** — I would not silently remove the gate. I’d inspect whether the finding is real, whether an alternative patch avoids it, and whether the predefined emergency policy allows a narrowly scoped exception with compensating controls and time limit. The approved decision, artifact and residual risk must be recorded. If no safe exception exists I would use an alternative mitigation while preparing the fix.

**Rollback** — If the approved emergency release causes new impact, stop promotion and use the agreed compatible recovery option; close the exception when it expires.

**Verify** — I’d verify both the original incident recovery and the compensating security controls; confirm normal gates return for later changes.

**Prevent** — Rehearse emergency change paths and remove root causes of recurring blocked fixes.

[pervasive security](https://dora.dev/capabilities/pervasive-security/) · [final](https://csrc.nist.gov/pubs/sp/800/218/final)

## Case DV405

[DV405 · A team spends hours every week manually correcting configuration drift. How do you reduce that toil?](../interview-questions/devops-fundamentals-scenarios-and-tricky.md#dv405)

**Scope** — I’d identify what configuration differs, what actor changes it, and whether the desired state is correctly documented. The goal is durable reduction in repeated effort.

**R · Evidence to collect** — Collect approved desired revision, actual configuration snapshot, change audit event, scoped plan, owner and correction duration.

**Interpret** — Repeated manual repair may be caused by missing source control, an incorrect declaration, or external writes.

**Mitigate · C** — I’d collect examples of the drift, compare declared and actual state, and determine whether unmanaged changes or a faulty reconciler cause the divergence. Then I’d put the desired configuration and validation into version control, dry-run a bounded reconciliation and address the reason manual intervention was needed. I would avoid blindly applying a plan that replaces valuable live state.

**Rollback** — I’d restore the last verified compatible configuration or pause the reconciler if it affects unexpected resources.

**Verify** — I’d track recurring incidents, manual correction time and post-reconciliation validation for the same environment.

**Prevent** — Record approved exceptions, monitor drift and route infrastructure changes through a reviewed path.

[ops operations as code](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops-operations-as-code.html) · [eliminating toil](https://sre.google/sre-book/eliminating-toil/)

## Case DV406

[DV406 · An incident spans three services and nobody agrees who leads the recovery. What would you do?](../interview-questions/devops-fundamentals-scenarios-and-tricky.md#dv406)

**Scope** — I’d establish the impact, escalation mechanism and incident coordination channel. Immediate priority is to prevent multiple conflicting mitigations.

**R · Evidence to collect** — Record impacted user paths, incident lead, component owners, change IDs, action times, owners and resulting signals.

**Interpret** — Coordination does not require one person to perform all tasks; it prevents conflicting decisions.

**Mitigate · C** — I’d establish an incident lead and assign owners for operational changes, evidence collection and communication according to the team’s incident procedure. Each team would report its observations and competing hypothesis with a common timeline. Only the designated decision owner would coordinate state-changing mitigations. I would prioritize a reversible change to the affected area rather than three simultaneous fixes.

**Rollback** — If the selected mitigation fails or enlarges impact, coordinate reversal through the same decision owner.

**Verify** — I’d verify customer recovery and that all temporary changes are captured before handing back ownership.

**Prevent** — Maintain service ownership, escalation contacts and practiced incident roles.

[managing incidents](https://sre.google/sre-book/managing-incidents/)

## Case DV407

[DV407 · A pipeline's tests fail randomly and developers rerun until green. What would you change?](../interview-questions/devops-fundamentals-scenarios-and-tricky.md#dv407)

**Scope** — I’d identify which checks are flaky and how often they provide inconsistent results for the same source and inputs. The aim is trustworthy feedback.

**R · Evidence to collect** — Compare same source SHA, dependency lock digest, runner image, random seed, test ID, output and duration for successful and failed runs.

**Interpret** — A different result is evidence of nondeterminism or input drift, not proof the original failure was irrelevant.

**Mitigate · C** — I’d compare repeated runs of identical revisions and capture failure logs, runner/environment differences and external dependency state. If the test is genuinely nondeterministic, I would fix isolation or timing and temporarily quarantine only through an approved process that retains alternative coverage. I would avoid declaring all intermittent failures harmless, because some can expose real concurrency bugs.

**Rollback** — I’d restore or replace the quarantine if it conceals a required behavior or if a production regression escapes.

**Verify** — I’d verify repeated identical runs, genuine failures still fail, and the team no longer relies on blind rerun.

**Prevent** — Track flaky checks with owners, expiration and reproducibility criteria.

[test automation](https://dora.dev/capabilities/test-automation/) · [continuous integration](https://dora.dev/capabilities/continuous-integration/)

## Case DV408

[DV408 · A staging deployment passes but production rejects requests because of a configuration difference. What would you inspect?](../interview-questions/devops-fundamentals-scenarios-and-tricky.md#dv408)

**Scope** — I’d establish the failing customer path and compare production with the validated environment without exposing confidential configuration.

**R · Evidence to collect** — Compare artifact digest, sanitized configuration checksums/keys, dependency reachability, effective role, flag state and affected request results.

**Interpret** — Parity means relevant behavior and declared differences, not every environment value must be identical.

**Mitigate · C** — I’d compare the deployed artifact digest, effective configuration version, identity permissions, feature flags and dependency endpoints. A matching JAR or image does not guarantee matching behavior. If a known production-only override is invalid, I would fix that setting through the approved change path on limited capacity or restore the previous compatible value. I would add a preflight validation for the missed requirement.

**Rollback** — If the configuration change expands impact, restore the previous verified value and hold rollout.

**Verify** — I’d repeat the affected request and verify the effective configuration revision, success rate and dependency behavior.

**Prevent** — Validate environment-specific contracts, not just artifact hashes.

[deployment automation](https://dora.dev/capabilities/deployment-automation/) · [ops design principles](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops-design-principles.html)

## Case DV409

[DV409 · A provider outage appears in the team's failed-deployment recovery time. Is that correct?](../interview-questions/devops-fundamentals-scenarios-and-tricky.md#dv409)

**Scope** — I’d establish whether the outage was caused by a deployment or was an independent operational failure. The objective is consistent measurement without hiding actual customer impact.

**R · Evidence to collect** — Compare incident onset, provider status evidence, deployment IDs, affected revisions, causal analysis and restoration time.

**Interpret** — DORA failed deployment recovery time has a change-induced boundary; service restoration metrics can have broader scope.

**Mitigate · C** — I’d compare deployment and incident timelines, affected resources and the documented remediation. If a cloud provider outage began without a causative deployment, I would track its recovery in operational reliability metrics rather than DORA failed-deployment recovery time. If a change amplified the outage, I would document the causal link carefully and apply the team's agreed classification instead of treating every temporal coincidence as a failed deployment.

**Rollback** — If evidence is inconclusive, I’d mark the classification uncertain and avoid altering the metric definition mid-comparison.

**Verify** — I’d reconcile classifications against incident records and verify that customer-impact duration is still reported elsewhere.

**Prevent** — Define metric boundaries and retain deployment-to-incident correlation evidence.

[dora metrics](https://dora.dev/guides/dora-metrics/) · [dora metrics history](https://dora.dev/insights/dora-metrics-history/)

## Case DV410

[DV410 · Deployment rework rises while the change fail rate stays flat. What would you investigate?](../interview-questions/devops-fundamentals-scenarios-and-tricky.md#dv410)

**Scope** — I’d confirm that both ratios use consistent deployment populations and definitions. I would look for a change in remediation volume or classification.

**R · Evidence to collect** — Count eligible deployments, interventions, unplanned incident-driven deployments, and distinct incident IDs using the same period.

**Interpret** — The ratios describe different characteristics; do not require them to move together in every sample.

**Mitigate · C** — I’d inspect failed deployment records, the number of unplanned incident-driven deployments and recurring fixes. One original failure may cause several remedial deployments; unrelated production incidents can also trigger unplanned patches. I would group rework by incident, identify recurring underlying causes, and test prevention where the volume is concentrated instead of manipulating how changes are counted.

**Rollback** — If an improvement creates more remediation or delays safe recovery, I’d revert the pilot and keep the baseline definition.

**Verify** — I’d verify the same-scope rework and fail rates, number of affected incidents and recovery behavior over comparable periods.

**Prevent** — Tag planned and incident-driven deployments consistently and track repeated remediation per incident.

[dora metrics](https://dora.dev/guides/dora-metrics/) · [value stream management](https://dora.dev/guides/value-stream-management/)

## Case DV411

[DV411 · A release appears to require rolling back a destructive database migration. What must happen before acting?](../interview-questions/devops-fundamentals-scenarios-and-tricky.md#dv411)

**Scope** — I’d establish current data state, user impact and compatibility of old and new code. Unverified rollback can create more data loss.

**R · Evidence to collect** — Inspect migration IDs, schema state, write activity, deployment digest, recovery-point availability, restore validation and owner approvals.

**Interpret** — Source rollback, application artifact rollback and database recovery are distinct operations.

**Mitigate · C** — I would inspect migration evidence, writes since the change and the tested recovery points with the database and application owners. If the old artifact cannot safely interpret present schema or data, immediately reverting code is unsafe. I would isolate risky writes, select a compatible forward fix or authorized restore procedure, and validate it in a representative environment before affecting production.

**Rollback** — Stop if the recovery action threatens additional data loss or exceeds agreed recovery objectives; preserve evidence and escalate.

**Verify** — I’d verify critical reads and writes, data consistency, user behavior and recovery-point impact against the agreed objectives.

**Prevent** — Use backward-compatible migration stages, rehearsal and separately protected restores.

[ops_dev_integ_freq_sm_rev_chg](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/ops_dev_integ_freq_sm_rev_chg.html) · [release engineering](https://sre.google/sre-book/release-engineering/)

## Practice safely

Run the synthetic metrics and value-stream exercise from the repository root. It uses only local fixture data.

```bash
python3 tools/check_delivery_metrics.py
```
