# CI/CD · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/cicd.md) · [Scenarios](../interview-questions/cicd-scenarios-and-tricky.md) · [Safety guide](README.md)

Collect evidence in the actual authorized pipeline, deployment controller and monitoring system. Field names describe records to inspect, not universal commands. Keep credentials and customer data out of shared logs. Changes require approved release authority; do not force failed gates.

## Find the symptom

- [Staging passed but production failed. Where do you start?](#case-cd401)
- [A pipeline starts failing after a dependency update. How do you triage it?](#case-cd402)
- [A production deployment starts from an older commit while a newer one is already running. What do you do?](#case-cd403)
- [A canary has higher error rates but aggregate service metrics look fine. What next?](#case-cd404)
- [A required security scan fails or never returns results. What do you do?](#case-cd405)
- [Pipeline deploy job cannot authenticate to cloud but build succeeds. How do you respond?](#case-cd406)
- [A runner is compromised after executing untrusted code. What action follows?](#case-cd407)
- [A deployment script times out after partially applying changes. What would you do?](#case-cd408)
- [A flaky test has been retried until green for weeks. What should change?](#case-cd409)
- [The pipeline promoted a digest different from the signed approval. What next?](#case-cd410)
- [A migration completes but the new application fails. Is rollback safe?](#case-cd411)
- [There is an urgent production fix but the normal approval service is down. What do you do?](#case-cd412)

## Case CD401

[CD401 · Staging passed but production failed. Where do you start?](../interview-questions/cicd-scenarios-and-tricky.md#cd401)

**Scope** — Pause rollout and establish impacted users, exact running artifact digests and deployment time.

**R/C · Evidence and commands** — Compare CI evidence, running digest, configuration version and first failed request with a healthy baseline.

**Interpret** — If digest differs, investigate promotion; if it matches, compare environment contracts and dependency behavior.

**Mitigate · C** — Compare staging and production digest, configuration, identities, dependencies and rollout timing. Reproduce the affected critical transaction on an authorized canary; if a production override is wrong, correct it only there before expanding.

**Rollback** — Restore last compatible artifact and configuration if errors increase or recovery criteria fail.

**Verify** — Verify running digest, repeat critical transaction and confirm user metrics normalize; add a preflight check for the missed difference.

**Prevent** — Record environment contracts and representative post-deploy checks.

[continuous delivery](https://dora.dev/capabilities/continuous-delivery/) · [ops04](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops04.html)

## Case CD402

[CD402 · A pipeline starts failing after a dependency update. How do you triage it?](../interview-questions/cicd-scenarios-and-tricky.md#cd402)

**Scope** — Stop promotion and identify the first failing step and last known passing build.

**R/C · Evidence and commands** — Read first failed job, input SHA, lockfile diff and runner metadata.

**Interpret** — Avoid blaming later skipped stages; find earliest failed required dependency.

**Mitigate · C** — Compare source changes, toolchain, dependency lock and logs. Reproduce the failed stage in an isolated runner, separate deterministic code/test errors from resolution or agent errors, and correct or revert the specific input.

**Rollback** — Revert the proven bad dependency update or lockfile change; keep required checks enabled.

**Verify** — A clean build passes and the original failure is covered by an appropriate regression check.

**Prevent** — Use reviewed dependency updates, pinned runners and isolated testing.

[continuous integration](https://dora.dev/capabilities/continuous-integration/) · [test automation](https://dora.dev/capabilities/test-automation/)

## Case CD403

[CD403 · A production deployment starts from an older commit while a newer one is already running. What do you do?](../interview-questions/cicd-scenarios-and-tricky.md#cd403)

**Scope** — Halt the stale promotion before it replaces current production, unless an intentional authorized rollback was requested.

**R/C · Evidence and commands** — Read deployment history, environment locks, candidate digest and controller state.

**Interpret** — A newer source commit alone does not imply approved deployment order; refer to the promotion record.

**Mitigate · C** — Check request time, approved digest, environment lock and deployed version. Cancel or reject stale requests using documented policy. Ensure the target's transition uses concurrency and expected-state constraints to avoid a race between check and activation.

**Rollback** — Preserve the newer approved state unless an authorized compatibility-checked rollback is necessary.

**Verify** — The intended current digest remains live and a synthetic stale request is blocked.

**Prevent** — Use environment-scoped serialization and version/approval identity checks.

[control workflow concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency) · [ops04](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops04.html)

## Case CD404

[CD404 · A canary has higher error rates but aggregate service metrics look fine. What next?](../interview-questions/cicd-scenarios-and-tricky.md#cd404)

**Scope** — Stop promotion and inspect the affected canary requests and current control cohort.

**R/C · Evidence and commands** — Query version-scoped indicators and deployment events; compare canary versus control.

**Interpret** — Aggregate health can dilute the candidate-specific problem.

**Mitigate · C** — Compare endpoint mix, request counts, errors and latency per version. Ensure the signal is attributable and has enough data; missing data is not success. Roll back traffic if pre-agreed thresholds and compatibility permit, then investigate the specific error.

**Rollback** — Return affected traffic to the prior compatible deployment or use another approved mitigation.

**Verify** — Canary impact ceases and representative critical operations stabilize across the affected cohort.

**Prevent** — Define per-version guardrails and sufficient observation before rollout.

[canarying releases](https://sre.google/workbook/canarying-releases/) · [ops04](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops04.html)

## Case CD405

[CD405 · A required security scan fails or never returns results. What do you do?](../interview-questions/cicd-scenarios-and-tricky.md#cd405)

**Scope** — Block promotion and establish whether the issue is a confirmed policy violation or unavailable evidence.

**R/C · Evidence and commands** — Read scanner completion status, target artifact identity, rules and sanitized output.

**Interpret** — Differentiate failed infrastructure, skipped scan and genuine finding.

**Mitigate · C** — Review tool version, scan inputs and exact error without exposing sensitive findings beyond authorized readers. Fix a verified vulnerability or obtain a documented authorized exception with scope and expiry; for scanner outage, restore the gate or follow the pre-approved emergency path.

**Rollback** — Keep the prior approved artifact running while the issue is unresolved.

**Verify** — Required scan evidence is valid for the intended digest and risk decision is auditable.

**Prevent** — Monitor scan infrastructure and make missing evidence a distinct failure.

[final](https://csrc.nist.gov/pubs/sp/800/218/final) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use)

## Case CD406

[CD406 · Pipeline deploy job cannot authenticate to cloud but build succeeds. How do you respond?](../interview-questions/cicd-scenarios-and-tricky.md#cd406)

**Scope** — Identify the failing identity, target environment and authentication versus authorization error without exposing tokens.

**R/C · Evidence and commands** — Review sanitized job errors, identity configuration and approved IAM audit events.

**Interpret** — Separate OIDC token exchange from service-level authorization; never paste tokens into tickets.

**Mitigate · C** — Check token issuer, audience, subject claims, trust policy and role permissions under the approved configuration. Confirm environment gate and branch match. Repair the smallest policy or identity issue without granting broad admin access or adding permanent secrets.

**Rollback** — Restore previous vetted identity configuration if change caused failure.

**Verify** — The same approved deployment job obtains the expected scoped identity; unrelated jobs remain denied.

**Prevent** — Test identity policy and remove static credentials where federation meets the requirements.

[openid connect](https://docs.github.com/en/actions/concepts/security/openid-connect) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use)

## Case CD407

[CD407 · A runner is compromised after executing untrusted code. What action follows?](../interview-questions/cicd-scenarios-and-tricky.md#cd407)

**Scope** — Pause affected workflows, isolate the runner under the incident owner's authority and identify affected credentials and outputs.

**R/C · Evidence and commands** — Review runner assignment, job inputs, identity issuance and artifact provenance in authorized records.

**Interpret** — Potential compromise spans untrusted execution, persisted files, credentials and downstream artifact use.

**Mitigate · C** — Stop scheduling new jobs; preserve authorized evidence without executing more untrusted code. Revoke scoped credentials and assess persistence, cache poisoning, artifact integrity and deployments. Rebuild from a trusted runner image rather than assuming deletion of a file cures compromise.

**Rollback** — Use known-good isolated runners and trusted artifacts; keep suspect outputs blocked.

**Verify** — Credentials are invalidated, trusted runners are healthy, and release provenance is re-established.

**Prevent** — Separate untrusted and privileged runners, use ephemeral execution and restrict tokens.

[secure use](https://docs.github.com/en/actions/reference/security/secure-use) · [final](https://csrc.nist.gov/pubs/sp/800/218/final)

## Case CD408

[CD408 · A deployment script times out after partially applying changes. What would you do?](../interview-questions/cicd-scenarios-and-tricky.md#cd408)

**Scope** — Prevent competing runs and inspect actual target state before retrying.

**R/C · Evidence and commands** — Read deployment controller state, operation IDs, migration ledger and audit events.

**Interpret** — Distinguish client waiting timeout from server-side completion or cancellation.

**Mitigate · C** — Determine what steps committed, what remains in progress, whether locks are held and whether any state migrations are irreversible. Choose a status-aware retry, idempotent reconciliation or compatibility-safe recovery with the service owner. Do not blindly re-run an unknown mutation.

**Rollback** — Return to known compatible artifact/configuration only if actual state supports it; otherwise forward-recover.

**Verify** — The controller reports stable state, intended digest and critical transactions succeed.

**Prevent** — Use explicit step checkpoints, bounded timeouts and retry-safe deployment contracts.

[ops04](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops04.html) · [pipeline](https://www.jenkins.io/doc/book/pipeline/)

## Case CD409

[CD409 · A flaky test has been retried until green for weeks. What should change?](../interview-questions/cicd-scenarios-and-tricky.md#cd409)

**Scope** — Keep critical promotion controls in place and identify which behavior rarely fails and how much coverage it owns.

**R/C · Evidence and commands** — Compare initial vs retried reports, test order, fixture ownership and infrastructure logs.

**Interpret** — Failures correlated with parallel jobs suggest shared-state coupling worth testing.

**Mitigate · C** — Collect first-failure logs and durations. Reproduce with isolation, controlled timing and stable dependencies; assign an owner and deadline. If temporary quarantine is justified, preserve equivalent coverage and visible gating for critical paths rather than masking the failure.

**Rollback** — Restore the gate if mitigation lowers critical coverage; keep questionable releases paused.

**Verify** — Failure rate decreases in comparable runs and intentional failing fixture is blocked.

**Prevent** — Track flaky tests as reliability debt and budget fixing them.

[test automation](https://dora.dev/capabilities/test-automation/) · [continuous integration](https://dora.dev/capabilities/continuous-integration/)

## Case CD410

[CD410 · The pipeline promoted a digest different from the signed approval. What next?](../interview-questions/cicd-scenarios-and-tricky.md#cd410)

**Scope** — Immediately halt promotion and identify the signed or otherwise trusted expected artifact digest.

**R/C · Evidence and commands** — Compare authenticated expected digest, build attestation and live deployment digest.

**Interpret** — Identical tags or build numbers cannot establish equal bytes.

**Mitigate · C** — Trace artifact collection, upload, approval linkage and deployment resolution. Treat unexplained mismatch as an integrity incident; verify trusted origin before approving any substitute. If the wrong artifact reached users, choose a safe mitigation with the release owner.

**Rollback** — Keep or restore the previously approved compatible artifact and revoke untrusted promotion permissions if appropriate.

**Verify** — The running digest matches trusted approved metadata and user signals recover.

**Prevent** — Bind artifact identity to gate and target activation; verify provenance at promotion.

[provenance](https://slsa.dev/spec/v1.1/provenance) · [deployment environments](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments)

## Case CD411

[CD411 · A migration completes but the new application fails. Is rollback safe?](../interview-questions/cicd-scenarios-and-tricky.md#cd411)

**Scope** — Pause rollout and verify schema and data changes actually committed.

**R/C · Evidence and commands** — Inspect migration ledger, schema compatibility tests, error details and backups/restore readiness.

**Interpret** — A successful migration can make old application code incompatible.

**Mitigate · C** — Determine compatibility of previous binaries with migrated schema, check whether migration deleted or transformed data, inspect recovery procedures and business impact. Roll back application traffic only if compatible; otherwise coordinate safe forward fix or authorized recovery with database owner.

**Rollback** — Avoid destructive restore without explicit decision on data loss; choose proven compatible recovery.

**Verify** — Critical transactions, data integrity and target version are verified; any reconciliation is documented.

**Prevent** — Use rehearsed expand-and-contract migrations and compatibility tests.

[ops04](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops04.html) · [dl.cd.5 ensure on demand deployment capabilities](https://docs.aws.amazon.com/wellarchitected/latest/devops-guidance/dl.cd.5-ensure-on-demand-deployment-capabilities.html)

## Case CD412

[CD412 · There is an urgent production fix but the normal approval service is down. What do you do?](../interview-questions/cicd-scenarios-and-tricky.md#cd412)

**Scope** — Establish severity, impact and the required decision owner. Keep normal controls intact while checking the authorized emergency path.

**R/C · Evidence and commands** — Review incident severity, gate outage, approved exception path and target digest.

**Interpret** — A broken approval tool is distinct from approval being legitimately denied.

**Mitigate · C** — Follow documented break-glass procedure only if applicable, use scoped access and independent review where required, attach evidence to the exact artifact and limit the rollout. If no authorized exception exists, escalate instead of bypassing controls yourself.

**Rollback** — Keep the previous verified artifact or apply the approved reversible mitigation.

**Verify** — Critical user flow recovers, release evidence is captured and temporary privileges are removed.

**Prevent** — Test approval reliability and emergency workflows with an audit trail.

[deployment environments](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments) · [ops04](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops04.html)
