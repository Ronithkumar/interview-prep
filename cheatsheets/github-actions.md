# GitHub Actions · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/github-actions.md) · [Scenarios](../interview-questions/github-actions-scenarios-and-tricky.md) · [Safety guide](README.md)

Use read-only workflow and target state first. Authorized runner or repository diagnostics can reveal logs, environment data and token metadata; never print secret values. Do not attach untrusted jobs to privileged runners or bypass environment protection while diagnosing.

## Find the symptom

- [A deployment job is waiting indefinitely. What next?](#case-ga401)
- [A pull request workflow does not trigger for a changed file. How do you investigate?](#case-ga402)
- [A GitHub Actions job cannot find a self-hosted runner. What do you do?](#case-ga403)
- [A dependent job gets an empty output even though the build passed. What next?](#case-ga404)
- [A workflow fails with Resource not accessible by integration. What do you check?](#case-ga405)
- [Two PR matrix jobs upload artifacts with the same name and one fails. How do you fix it?](#case-ga406)
- [A release workflow is unexpectedly cancelled by another workflow. What next?](#case-ga407)
- [OIDC login to AWS fails after moving to a production environment. What do you do?](#case-ga408)
- [A workflow logs a credential even though masking was expected. What next?](#case-ga409)
- [A workflow_run job downloads artifacts from an untrusted PR. What should happen?](#case-ga410)

## Case GA401

[GA401 · A deployment job is waiting indefinitely. What next?](../interview-questions/github-actions-scenarios-and-tricky.md#ga401)

**Scope** — Identify exact state: waiting for approval, queued runner, pending concurrency or skipped dependency.

**R/P · Evidence and commands** — Read run dependency graph, runner group/labels, environment approval status and concurrency record.

**Interpret** — Match recorded state and reason; fix the actual blocking control.

**Mitigate · C** — Inspect needs results, environment reviewers, protection and branch rules, runner assignment and concurrency group. If environment reference is stale, correct via reviewed workflow without weakening gates.

**Rollback** — Restore previous approved workflow if the correction removes required authorization or targets wrong environment.

**Verify** — A trusted run deploys after intended approvals and an untrusted run cannot publish.

**Prevent** — Track approval aging and validate environment names and runner policies.

[deployment environments](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments) · [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) · [self hosted runners](https://docs.github.com/en/actions/concepts/runners/self-hosted-runners)

## Case GA402

[GA402 · A pull request workflow does not trigger for a changed file. How do you investigate?](../interview-questions/github-actions-scenarios-and-tricky.md#ga402)

**Scope** — Capture workflow path, PR number, changed paths, event type and branch filter.

**R/P · Evidence and commands** — Review workflow on section, PR base/head, changed files and run history.

**Interpret** — Filter mismatch can leave required status checks pending even when there is no run.

**Mitigate · C** — Check whether workflow is available for that event, paths/branches filters, activity types and fork approval policy. Review GitHub checks and event context. Correct filter logic on a reviewed branch; don't bypass protected checks because a workflow was skipped.

**Rollback** — Restore previous known valid triggers if duplicate or unintended runs occur.

**Verify** — A matching fixture triggers once and intentionally excluded change behaves as expected; required checks remain manageable.

**Prevent** — Test filter combinations and use clear required-check naming.

[events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) · [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)

## Case GA403

[GA403 · A GitHub Actions job cannot find a self-hosted runner. What do you do?](../interview-questions/github-actions-scenarios-and-tricky.md#ga403)

**Scope** — Identify job labels, runner group, repository access and whether the runner is online or busy.

**R/P · Evidence and commands** — Review queued run reason, runner status, group access and labels.

**Interpret** — An online runner with wrong labels or access is not eligible.

**Mitigate · C** — Compare runs-on labels and group access against allowed runners; inspect runner service health and capacity using authorized read-only controls. Repair or provision approved matching runners, not arbitrary privileged machines.

**Rollback** — Restore last compatible runner label or runner group configuration if it caused the issue.

**Verify** — A trusted test job runs on the intended class of runner, not another trust boundary.

**Prevent** — Monitor queue time, runner heartbeats and label/group governance.

[self hosted runners](https://docs.github.com/en/actions/concepts/runners/self-hosted-runners) · [github hosted runners](https://docs.github.com/en/actions/concepts/runners/github-hosted-runners) · [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)

## Case GA404

[GA404 · A dependent job gets an empty output even though the build passed. What next?](../interview-questions/github-actions-scenarios-and-tricky.md#ga404)

**Scope** — Trace output from producer step through job mapping to consumer needs context.

**R/P · Evidence and commands** — Inspect step ids, job outputs and needs expression; compare in a disposable run.

**Interpret** — A successful producer does not prove it ever wrote the expected output.

**Mitigate · C** — Verify step id, write to GITHUB_OUTPUT, job outputs mapping, needs relation and conditional execution. Inspect safe metadata values without printing secrets; correct output path and test empty and expected values.

**Rollback** — Restore prior output names/mapping while downstream consumers are updated.

**Verify** — Producer emits expected nonsecret metadata and consumer receives it; missing output fails the required gate.

**Prevent** — Use explicit output contracts and typed or validated inputs.

[pass job outputs](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/pass-job-outputs) · [workflow commands](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands) · [contexts](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts)

## Case GA405

[GA405 · A workflow fails with Resource not accessible by integration. What do you check?](../interview-questions/github-actions-scenarios-and-tricky.md#ga405)

**Scope** — Identify exact API call, event, token type and repository target. Do not expose credentials.

**R/P · Evidence and commands** — Review the failed endpoint/status, permissions block and event context.

**Interpret** — A permission error can reflect policy, fork restriction, wrong repository or wrong token type.

**Mitigate · C** — Review repository and organization token policy, job permissions and fork restrictions. Confirm the requested operation is authorized; grant only the required permission to an appropriate trusted job. Use separately approved credential type if a cross-repo action genuinely requires it.

**Rollback** — Restore previous permissions if broad scopes were introduced.

**Verify** — Expected API action succeeds in trusted context, while untrusted validation remains unable to write.

**Prevent** — Declare least privilege explicitly and test negative paths.

[authenticate with github_token](https://docs.github.com/en/actions/tutorials/authenticate-with-github_token) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use) · [events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)

## Case GA406

[GA406 · Two PR matrix jobs upload artifacts with the same name and one fails. How do you fix it?](../interview-questions/github-actions-scenarios-and-tricky.md#ga406)

**Scope** — Prevent downstream promotion of incomplete or ambiguous output; inspect names and individual job results.

**R/P · Evidence and commands** — Inspect failed upload, matrix values, artifact metadata and consumer download parameters.

**Interpret** — Collision may be name reuse across matrix variants; confirm action version-specific behavior.

**Mitigate · C** — Assign unique artifact names using matrix identifiers and run context where needed. Make consumers explicitly select the correct artifacts, verify expected files and digest, and confirm archive retention. Do not use overwrite as an automatic fix.

**Rollback** — Restore prior deterministic artifact naming if consumers cannot resolve the new contract; keep promotion blocked.

**Verify** — All required variants upload distinct artifacts and downstream job retrieves the expected one.

**Prevent** — Use naming contracts and check matrix coverage and provenance.

[store and share data](https://docs.github.com/en/actions/tutorials/store-and-share-data) · [run job variations](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations)

## Case GA407

[GA407 · A release workflow is unexpectedly cancelled by another workflow. What next?](../interview-questions/github-actions-scenarios-and-tricky.md#ga407)

**Scope** — Inspect run cancellation reason, concurrency keys and whether an external deployment already started.

**R/P · Evidence and commands** — Review resolved group names and run timestamps, current target digest and operation status.

**Interpret** — A shared group can affect several workflows, not just one file.

**Mitigate · C** — Check if distinct workflows share the same case-insensitive group; review cancel-in-progress and pending queue configuration. Separate unrelated workloads or use an intentional environment group. Inspect external target operations before retrying.

**Rollback** — Preserve existing target state and stop competing releases if necessary; revert unsafe concurrency change.

**Verify** — Independent workflows no longer cancel each other; deployment group behavior matches documented policy.

**Prevent** — Test queue behavior and use target-side stale version safety.

[control workflow concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency) · [use workflow run logs](https://docs.github.com/en/actions/how-tos/monitor-workflows/use-workflow-run-logs)

## Case GA408

[GA408 · OIDC login to AWS fails after moving to a production environment. What do you do?](../interview-questions/github-actions-scenarios-and-tricky.md#ga408)

**Scope** — Distinguish token issuance from the cloud role trust evaluation and subsequent authorization.

**R/P · Evidence and commands** — Use sanitized role exchange errors, job permissions, environment and trust policy; compare expected claims.

**Interpret** — Token issuance may succeed while role trust conditions deny exchange.

**Mitigate · C** — Check id-token permission, workflow environment, issuer/audience and applicable subject format in the cloud trust policy. Do not print raw tokens. Verify the actual trusted repository/environment condition and amend only the intended role through authorized review.

**Rollback** — Restore vetted environment and role settings if the change granted excessive access.

**Verify** — The authorized production job assumes only its role and fork/other environment contexts remain denied.

**Prevent** — Keep federation claims and environment policies versioned/reviewed.

[openid connect](https://docs.github.com/en/actions/concepts/security/openid-connect) · [deployment environments](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments)

## Case GA409

[GA409 · A workflow logs a credential even though masking was expected. What next?](../interview-questions/github-actions-scenarios-and-tricky.md#ga409)

**Scope** — Limit access to the affected logs and identify scope without repeating the secret.

**R/P · Evidence and commands** — Inspect log access, affected credential scope and approved audit evidence; avoid copying value.

**Interpret** — Masking may miss transformed secrets; confidentiality needs prevention and rotation.

**Mitigate · C** — Stop the affected workflow where appropriate, notify the authorized incident owner, rotate/revoke exposed credential and review its access. Remove or restrict affected logs according to retention/incident policy. Correct logging and masking using synthetic secret fixtures; never rely solely on masks.

**Rollback** — Restore authorized replacement access, not the exposed credential.

**Verify** — Old credential is invalid, replacement access works and synthetic logging test reveals no sensitive value.

**Prevent** — Avoid logging secrets and configure scoped access/short-lived identities.

[use secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use) · [use workflow run logs](https://docs.github.com/en/actions/how-tos/monitor-workflows/use-workflow-run-logs)

## Case GA410

[GA410 · A workflow_run job downloads artifacts from an untrusted PR. What should happen?](../interview-questions/github-actions-scenarios-and-tricky.md#ga410)

**Scope** — Block privileged execution/promotion and identify source run event, repository and artifact origin.

**R/P · Evidence and commands** — Inspect source run event/repository/commit, artifact metadata and privilege settings without executing contents.

**Interpret** — workflow_run changes privilege context; trusted data flow requires explicit verification.

**Mitigate · C** — Treat artifact contents as untrusted. Verify origin and digest evidence from an approved trusted build; never execute fork-controlled files in a privileged downstream job. Redesign to separate read-only validation artifacts from release inputs and limit token permissions.

**Rollback** — Re-enable only the reviewed trusted promotion path; revoke credentials if untrusted code executed.

**Verify** — Untrusted run cannot trigger privileged artifact execution; approved artifact passes provenance and deployment gates.

**Prevent** — Validate upstream origin and restrict downstream privileges and artifact handling.

[events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use) · [use artifact attestations](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations)
