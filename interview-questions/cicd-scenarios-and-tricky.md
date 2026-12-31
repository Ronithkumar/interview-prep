# CI/CD · 20 scenario and tricky questions

[Home](../README.md) · [Concepts](cicd.md) · [Debug](../cheatsheets/cicd.md) · [Speaking guide](../SPEAKING.md)

Practice these hypothetical incidents as first-person reasoning. Do not claim the incidents as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Pipeline execution and required evidence](#topic-1) · 5 questions · [Scenarios](#cd402) / [Tricky questions](#cd501)
- [2. Promotion, concurrency and recovery](#topic-2) · 8 questions · [Scenarios](#cd401) / [Tricky questions](#cd502)
- [3. Identity, trust and approvals](#topic-3) · 7 questions · [Scenarios](#cd406) / [Tricky questions](#cd504)

<a name="topic-1"></a>
## 1. Pipeline execution and required evidence

**Scenarios**

<a name="cd402"></a>
### 1. A pipeline starts failing after a dependency update. How do you triage it?

**Situation and task**

Stop promotion and identify the first failing step and last known passing build.

**Action**

Compare source changes, toolchain, dependency lock and logs. Reproduce the failed stage in an isolated runner, separate deterministic code/test errors from resolution or agent errors, and correct or revert the specific input.

**Result to verify**

A clean build passes and the original failure is covered by an appropriate regression check.

**Rollback boundary**

Revert the proven bad dependency update or lockfile change; keep required checks enabled.

**Follow-up — Would you rerun the whole pipeline immediately?**

Only after capturing evidence; targeted reproduction usually saves time.

**Prevent recurrence**

Use reviewed dependency updates, pinned runners and isolated testing.

[Commands and interpretation](../cheatsheets/cicd.md#case-cd402)

*References:* P0 · Original scenario · [continuous integration](https://dora.dev/capabilities/continuous-integration/) · [test automation](https://dora.dev/capabilities/test-automation/)

<a name="cd405"></a>
### 2. A required security scan fails or never returns results. What do you do?

**Situation and task**

Block promotion and establish whether the issue is a confirmed policy violation or unavailable evidence.

**Action**

Review tool version, scan inputs and exact error without exposing sensitive findings beyond authorized readers. Fix a verified vulnerability or obtain a documented authorized exception with scope and expiry; for scanner outage, restore the gate or follow the pre-approved emergency path.

**Result to verify**

Required scan evidence is valid for the intended digest and risk decision is auditable.

**Rollback boundary**

Keep the prior approved artifact running while the issue is unresolved.

**Follow-up — Can absence of findings mean the scan succeeded?**

No; require a positive completed result and evaluated policy.

**Prevent recurrence**

Monitor scan infrastructure and make missing evidence a distinct failure.

[Commands and interpretation](../cheatsheets/cicd.md#case-cd405)

*References:* P0 · Original scenario · [final](https://csrc.nist.gov/pubs/sp/800/218/final) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use)

<a name="cd409"></a>
### 3. A flaky test has been retried until green for weeks. What should change?

**Situation and task**

Keep critical promotion controls in place and identify which behavior rarely fails and how much coverage it owns.

**Action**

Collect first-failure logs and durations. Reproduce with isolation, controlled timing and stable dependencies; assign an owner and deadline. If temporary quarantine is justified, preserve equivalent coverage and visible gating for critical paths rather than masking the failure.

**Result to verify**

Failure rate decreases in comparable runs and intentional failing fixture is blocked.

**Rollback boundary**

Restore the gate if mitigation lowers critical coverage; keep questionable releases paused.

**Follow-up — Would you increase retries?**

Only for a bounded verified transient condition, not an unexplained test failure.

**Prevent recurrence**

Track flaky tests as reliability debt and budget fixing them.

[Commands and interpretation](../cheatsheets/cicd.md#case-cd409)

*References:* P0 · Original scenario · [test automation](https://dora.dev/capabilities/test-automation/) · [continuous integration](https://dora.dev/capabilities/continuous-integration/)

**Tricky questions**

<a name="cd501"></a>
### 4. Does a green pipeline prove the deployment works?

**Interview answer**

No. Green certifies only the checks that actually ran and the workflow's configured conditions. A production dependency, configuration or traffic pattern can differ from the test environment. I verify the running digest and repeat a representative critical user transaction, then inspect the relevant telemetry over an agreed window. This helps distinguish automation success from actual service recovery.

**Follow-up — Can an application be live before readiness?**

Yes, depending on the deployment path; validate the actual serving behavior.

*References:* P1 · Documentation-based · [test automation](https://dora.dev/capabilities/test-automation/) · [ops04](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops04.html)

<a name="cd506"></a>
### 5. Does a required job that was skipped automatically mean the pipeline is safe?

**Interview answer**

No. A pipeline platform may treat skipped jobs differently depending on conditions and protection rules. A required gate must explicitly ensure the necessary check ran on the approved input and passed or had an authorized non-applicable decision. I test missing evidence and conditional paths so a deployment cannot advance because an irrelevant empty or skipped step appears successful.

**Follow-up — Can a check be legitimately not applicable?**

Yes, if policy explicitly defines and records that decision.

*References:* P1 · Documentation-based · [pipeline](https://www.jenkins.io/doc/book/pipeline/) · [deployment environments](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments)

<a name="topic-2"></a>
## 2. Promotion, concurrency and recovery

**Scenarios**

<a name="cd401"></a>
### 6. Staging passed but production failed. Where do you start?

**Situation and task**

Pause rollout and establish impacted users, exact running artifact digests and deployment time.

**Action**

Compare staging and production digest, configuration, identities, dependencies and rollout timing. Reproduce the affected critical transaction on an authorized canary; if a production override is wrong, correct it only there before expanding.

**Result to verify**

Verify running digest, repeat critical transaction and confirm user metrics normalize; add a preflight check for the missed difference.

**Rollback boundary**

Restore last compatible artifact and configuration if errors increase or recovery criteria fail.

**Follow-up — Does staging pass prove production parity?**

No; compare effective configuration, scale and external dependencies.

**Prevent recurrence**

Record environment contracts and representative post-deploy checks.

[Commands and interpretation](../cheatsheets/cicd.md#case-cd401)

*References:* P0 · Original scenario · [continuous delivery](https://dora.dev/capabilities/continuous-delivery/) · [ops04](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops04.html)

<a name="cd403"></a>
### 7. A production deployment starts from an older commit while a newer one is already running. What do you do?

**Situation and task**

Halt the stale promotion before it replaces current production, unless an intentional authorized rollback was requested.

**Action**

Check request time, approved digest, environment lock and deployed version. Cancel or reject stale requests using documented policy. Ensure the target's transition uses concurrency and expected-state constraints to avoid a race between check and activation.

**Result to verify**

The intended current digest remains live and a synthetic stale request is blocked.

**Rollback boundary**

Preserve the newer approved state unless an authorized compatibility-checked rollback is necessary.

**Follow-up — Can a cancelled job leave side effects?**

Yes; inspect actual target state after interruption.

**Prevent recurrence**

Use environment-scoped serialization and version/approval identity checks.

[Commands and interpretation](../cheatsheets/cicd.md#case-cd403)

*References:* P0 · Original scenario · [control workflow concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency) · [ops04](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops04.html)

<a name="cd404"></a>
### 8. A canary has higher error rates but aggregate service metrics look fine. What next?

**Situation and task**

Stop promotion and inspect the affected canary requests and current control cohort.

**Action**

Compare endpoint mix, request counts, errors and latency per version. Ensure the signal is attributable and has enough data; missing data is not success. Roll back traffic if pre-agreed thresholds and compatibility permit, then investigate the specific error.

**Result to verify**

Canary impact ceases and representative critical operations stabilize across the affected cohort.

**Rollback boundary**

Return affected traffic to the prior compatible deployment or use another approved mitigation.

**Follow-up — Would a fixed 1% traffic split always provide enough data?**

No; request volume, diversity and latency determine useful sample size.

**Prevent recurrence**

Define per-version guardrails and sufficient observation before rollout.

[Commands and interpretation](../cheatsheets/cicd.md#case-cd404)

*References:* P0 · Original scenario · [canarying releases](https://sre.google/workbook/canarying-releases/) · [ops04](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops04.html)

<a name="cd408"></a>
### 9. A deployment script times out after partially applying changes. What would you do?

**Situation and task**

Prevent competing runs and inspect actual target state before retrying.

**Action**

Determine what steps committed, what remains in progress, whether locks are held and whether any state migrations are irreversible. Choose a status-aware retry, idempotent reconciliation or compatibility-safe recovery with the service owner. Do not blindly re-run an unknown mutation.

**Result to verify**

The controller reports stable state, intended digest and critical transactions succeed.

**Rollback boundary**

Return to known compatible artifact/configuration only if actual state supports it; otherwise forward-recover.

**Follow-up — Does timeout prove the remote action stopped?**

No; the request may still be processing server-side.

**Prevent recurrence**

Use explicit step checkpoints, bounded timeouts and retry-safe deployment contracts.

[Commands and interpretation](../cheatsheets/cicd.md#case-cd408)

*References:* P0 · Original scenario · [ops04](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops04.html) · [pipeline](https://www.jenkins.io/doc/book/pipeline/)

<a name="cd411"></a>
### 10. A migration completes but the new application fails. Is rollback safe?

**Situation and task**

Pause rollout and verify schema and data changes actually committed.

**Action**

Determine compatibility of previous binaries with migrated schema, check whether migration deleted or transformed data, inspect recovery procedures and business impact. Roll back application traffic only if compatible; otherwise coordinate safe forward fix or authorized recovery with database owner.

**Result to verify**

Critical transactions, data integrity and target version are verified; any reconciliation is documented.

**Rollback boundary**

Avoid destructive restore without explicit decision on data loss; choose proven compatible recovery.

**Follow-up — Is application rollback identical to undoing the migration?**

No; application and persisted state are different.

**Prevent recurrence**

Use rehearsed expand-and-contract migrations and compatibility tests.

[Commands and interpretation](../cheatsheets/cicd.md#case-cd411)

*References:* P0 · Original scenario · [ops04](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops04.html) · [dl.cd.5 ensure on demand deployment capabilities](https://docs.aws.amazon.com/wellarchitected/latest/devops-guidance/dl.cd.5-ensure-on-demand-deployment-capabilities.html)

**Tricky questions**

<a name="cd502"></a>
### 11. Is restarting a failed deployment always safe?

**Interview answer**

No. A timed-out or interrupted job may already have applied part of the change. A second run can duplicate a side effect or overwrite newer state. I look up the operation ID, target status and committed migration or deployment steps before choosing a retry. The workflow should be idempotent or explicitly handle partial completion.

**Follow-up — What if target is healthy with the expected version?**

Record that outcome and avoid repeating unnecessary mutations.

*References:* P1 · Documentation-based · [ops04](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops04.html)

<a name="cd503"></a>
### 12. Can a blue-green traffic switch guarantee zero downtime?

**Interview answer**

No. Keeping a second environment helps reduce disruption, but switching still depends on connection draining, routing, capacity, initialization and state compatibility. Both versions may share a database or external dependency, and DNS or long-lived connections may delay traffic change. I test the cutover and recovery behavior under representative flows rather than promising zero downtime based on the strategy name.

**Follow-up — How can you validate?**

Measure errors, latency and critical operations during and after cutover.

*References:* P1 · Documentation-based · [deployment strategies](https://docs.aws.amazon.com/whitepapers/latest/introduction-devops-aws/deployment-strategies.html) · [canarying releases](https://sre.google/workbook/canarying-releases/)

<a name="cd508"></a>
### 13. Does cancelling an older CI workflow guarantee it cannot affect production?

**Interview answer**

No. Cancellation can stop a runner while a previously submitted deployment or migration keeps executing remotely. I separate CI job status from target operation status, use appropriate environment locks and explicit expected-version checks, and verify side effects after interruption. I avoid automatically cancelling in-flight mutations unless the deployment controller provides understood cancellation and recovery guarantees.

**Follow-up — What if a newer deployment starts while old one is stopping?**

Wait or enforce target-safe ordering and confirm actual state before activation.

*References:* P1 · Documentation-based · [control workflow concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency) · [ops04](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops04.html)

<a name="topic-3"></a>
## 3. Identity, trust and approvals

**Scenarios**

<a name="cd406"></a>
### 14. Pipeline deploy job cannot authenticate to cloud but build succeeds. How do you respond?

**Situation and task**

Identify the failing identity, target environment and authentication versus authorization error without exposing tokens.

**Action**

Check token issuer, audience, subject claims, trust policy and role permissions under the approved configuration. Confirm environment gate and branch match. Repair the smallest policy or identity issue without granting broad admin access or adding permanent secrets.

**Result to verify**

The same approved deployment job obtains the expected scoped identity; unrelated jobs remain denied.

**Rollback boundary**

Restore previous vetted identity configuration if change caused failure.

**Follow-up — What does a permission denied error prove?**

Not the exact cause; credential acquisition, trust and action permissions are distinct.

**Prevent recurrence**

Test identity policy and remove static credentials where federation meets the requirements.

[Commands and interpretation](../cheatsheets/cicd.md#case-cd406)

*References:* P0 · Original scenario · [openid connect](https://docs.github.com/en/actions/concepts/security/openid-connect) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use)

<a name="cd407"></a>
### 15. A runner is compromised after executing untrusted code. What action follows?

**Situation and task**

Pause affected workflows, isolate the runner under the incident owner's authority and identify affected credentials and outputs.

**Action**

Stop scheduling new jobs; preserve authorized evidence without executing more untrusted code. Revoke scoped credentials and assess persistence, cache poisoning, artifact integrity and deployments. Rebuild from a trusted runner image rather than assuming deletion of a file cures compromise.

**Result to verify**

Credentials are invalidated, trusted runners are healthy, and release provenance is re-established.

**Rollback boundary**

Use known-good isolated runners and trusted artifacts; keep suspect outputs blocked.

**Follow-up — Can we rerun a trusted job on the suspect runner now?**

No; establish a clean trusted environment first.

**Prevent recurrence**

Separate untrusted and privileged runners, use ephemeral execution and restrict tokens.

[Commands and interpretation](../cheatsheets/cicd.md#case-cd407)

*References:* P0 · Original scenario · [secure use](https://docs.github.com/en/actions/reference/security/secure-use) · [final](https://csrc.nist.gov/pubs/sp/800/218/final)

<a name="cd410"></a>
### 16. The pipeline promoted a digest different from the signed approval. What next?

**Situation and task**

Immediately halt promotion and identify the signed or otherwise trusted expected artifact digest.

**Action**

Trace artifact collection, upload, approval linkage and deployment resolution. Treat unexplained mismatch as an integrity incident; verify trusted origin before approving any substitute. If the wrong artifact reached users, choose a safe mitigation with the release owner.

**Result to verify**

The running digest matches trusted approved metadata and user signals recover.

**Rollback boundary**

Keep or restore the previously approved compatible artifact and revoke untrusted promotion permissions if appropriate.

**Follow-up — Can you just test the new artifact quickly?**

Not until the origin discrepancy is understood and approval is valid.

**Prevent recurrence**

Bind artifact identity to gate and target activation; verify provenance at promotion.

[Commands and interpretation](../cheatsheets/cicd.md#case-cd410)

*References:* P0 · Original scenario · [provenance](https://slsa.dev/spec/v1.1/provenance) · [deployment environments](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments)

<a name="cd412"></a>
### 17. There is an urgent production fix but the normal approval service is down. What do you do?

**Situation and task**

Establish severity, impact and the required decision owner. Keep normal controls intact while checking the authorized emergency path.

**Action**

Follow documented break-glass procedure only if applicable, use scoped access and independent review where required, attach evidence to the exact artifact and limit the rollout. If no authorized exception exists, escalate instead of bypassing controls yourself.

**Result to verify**

Critical user flow recovers, release evidence is captured and temporary privileges are removed.

**Rollback boundary**

Keep the previous verified artifact or apply the approved reversible mitigation.

**Follow-up — Can a high-severity incident authorize bypass by itself?**

No; use defined emergency authority and scope.

**Prevent recurrence**

Test approval reliability and emergency workflows with an audit trail.

[Commands and interpretation](../cheatsheets/cicd.md#case-cd412)

*References:* P0 · Original scenario · [deployment environments](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments) · [ops04](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops04.html)

**Tricky questions**

<a name="cd504"></a>
### 18. Does storing pipeline files in Git make deployments automatically secure?

**Interview answer**

No. Version control makes automation reviewable, but a malicious change can still request credentials, alter verification or execute untrusted code. I protect workflow changes, constrain runner trust and tokens, pin reviewed dependencies and test negative paths. I also ensure deployment approvals attach to exact artifacts and cannot be bypassed by an untrusted workflow version.

**Follow-up — Are secrets safe in Git if base64 encoded?**

No; encoding does not provide confidentiality.

*References:* P1 · Documentation-based · [secure use](https://docs.github.com/en/actions/reference/security/secure-use) · [pipeline](https://www.jenkins.io/doc/book/pipeline/)

<a name="cd505"></a>
### 19. Can the same version tag be trusted across multiple environments?

**Interview answer**

A readable version or tag is useful metadata but may be mutable. I use a verified immutable digest and provenance to establish what actually ran, then associate that with environment-specific deployment and configuration. If two environments have different bytes under one tag, the tag cannot prove parity. I block unexpected artifact substitution rather than re-labeling the output.

**Follow-up — What else can differ with identical bytes?**

Configuration, secrets, data, external dependencies, traffic and runtime environment.

*References:* P1 · Documentation-based · [provenance](https://slsa.dev/spec/v1.1/provenance)

<a name="cd507"></a>
### 20. Are manual approvals always safer than automatic gates?

**Interview answer**

No. A person may approve without understanding the evidence, while a tested automation gate can reliably enforce standard risk criteria. I match controls to impact and uncertainty. For sensitive or irreversible changes, independent judgment may matter; for small reversible changes, automated policy and observation may be enough. Both require traceable decisions and known recovery paths.

**Follow-up — What if automated signals are missing?**

Fail closed or follow an authorized documented exception.

*References:* P1 · Documentation-based · [dl.cd.5 ensure on demand deployment capabilities](https://docs.aws.amazon.com/wellarchitected/latest/devops-guidance/dl.cd.5-ensure-on-demand-deployment-capabilities.html) · [deployment environments](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments)

## Labs

Use synthetic inputs and disposable systems. Never run a deployment test against an unauthorized environment.

### Lab 1. Fail-closed release evidence

Run the synthetic decision fixture below. Compare the eligible case with a missing or skipped required check, artifact digest mismatch and missing approval. These are examples of policy logic rather than a production deployment implementation.

```bash
python3 tools/check_release_gates.py
```

### Lab 2. Stale promotion

The same fixture compares an expected running digest to the actual target digest and rejects stale promotion. Real implementation requires an atomic conditional transition or a controller guarantee; a preliminary read alone cannot prevent a race.

### Lab 3. Monitor a canary

The fixture compares synthetic candidate/control error rates and handles insufficient evidence and invalid input. The chosen minimum sample and difference threshold only demonstrate policy behavior, not statistical significance. Actual canary thresholds require service-specific traffic, metrics, uncertainty, observation windows and recovery procedures.

### Lab 4. Deployment failure tabletop (not independently exercised)

Create a fictional event sequence in which a migration succeeds, the candidate application fails, and the prior application cannot read the migrated schema. Identify impact, migration state, authorized decision owner, safest forward or recovery action and evidence of user recovery. Explain why automatic application rollback can be unsafe.

[Home](../README.md) · [Concepts](cicd.md) · [Scenarios and tricky](cicd-scenarios-and-tricky.md) · [Debug](../cheatsheets/cicd.md)
