# GitHub Actions · 17 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/github-actions.md) · [Concepts](github-actions.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Triggers, scheduling and control flow](#topic-1) · 7 questions · [Scenarios](#ga401) / [Tricky questions](#ga501)
- [2. Artifacts and job evidence](#topic-2) · 3 questions · [Scenarios](#ga406) / [Tricky questions](#ga504)
- [3. Permission, secrecy and trust](#topic-3) · 7 questions · [Scenarios](#ga405) / [Tricky questions](#ga502)

<a name="topic-1"></a>
## 1. Triggers, scheduling and control flow

**Scenarios**

<a name="ga401"></a>
### 1. A deployment job is waiting indefinitely. What next?

**Situation and task**

Identify exact state: waiting for approval, queued runner, pending concurrency or skipped dependency.

**Action**

Inspect needs results, environment reviewers, protection and branch rules, runner assignment and concurrency group. If environment reference is stale, correct via reviewed workflow without weakening gates.

**Result to verify**

A trusted run deploys after intended approvals and an untrusted run cannot publish.

**Rollback boundary**

Restore previous approved workflow if the correction removes required authorization or targets wrong environment.

**Follow-up — Does waiting always mean no runner?**

No; deployment gates and concurrency can also prevent start.

**Prevent recurrence**

Track approval aging and validate environment names and runner policies.

[Commands and interpretation](../cheatsheets/github-actions.md#case-ga401)

*References:* P0 · Original scenario · [deployment environments](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments) · [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) · [self hosted runners](https://docs.github.com/en/actions/concepts/runners/self-hosted-runners)

<a name="ga402"></a>
### 2. A pull request workflow does not trigger for a changed file. How do you investigate?

**Situation and task**

Capture workflow path, PR number, changed paths, event type and branch filter.

**Action**

Check whether workflow is available for that event, paths/branches filters, activity types and fork approval policy. Review GitHub checks and event context. Correct filter logic on a reviewed branch; don't bypass protected checks because a workflow was skipped.

**Result to verify**

A matching fixture triggers once and intentionally excluded change behaves as expected; required checks remain manageable.

**Rollback boundary**

Restore previous known valid triggers if duplicate or unintended runs occur.

**Follow-up — Do branch filters for pull_request match head branch?**

Branch filters match the target/base branch for pull_request; head_ref is separate.

**Prevent recurrence**

Test filter combinations and use clear required-check naming.

[Commands and interpretation](../cheatsheets/github-actions.md#case-ga402)

*References:* P0 · Original scenario · [events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) · [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)

<a name="ga403"></a>
### 3. A GitHub Actions job cannot find a self-hosted runner. What do you do?

**Situation and task**

Identify job labels, runner group, repository access and whether the runner is online or busy.

**Action**

Compare runs-on labels and group access against allowed runners; inspect runner service health and capacity using authorized read-only controls. Repair or provision approved matching runners, not arbitrary privileged machines.

**Result to verify**

A trusted test job runs on the intended class of runner, not another trust boundary.

**Rollback boundary**

Restore last compatible runner label or runner group configuration if it caused the issue.

**Follow-up — Does changing runs-on to ubuntu-latest always work?**

No; tools, network and security constraints may require the original runner class.

**Prevent recurrence**

Monitor queue time, runner heartbeats and label/group governance.

[Commands and interpretation](../cheatsheets/github-actions.md#case-ga403)

*References:* P0 · Original scenario · [self hosted runners](https://docs.github.com/en/actions/concepts/runners/self-hosted-runners) · [github hosted runners](https://docs.github.com/en/actions/concepts/runners/github-hosted-runners) · [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)

<a name="ga404"></a>
### 4. A dependent job gets an empty output even though the build passed. What next?

**Situation and task**

Trace output from producer step through job mapping to consumer needs context.

**Action**

Verify step id, write to GITHUB_OUTPUT, job outputs mapping, needs relation and conditional execution. Inspect safe metadata values without printing secrets; correct output path and test empty and expected values.

**Result to verify**

Producer emits expected nonsecret metadata and consumer receives it; missing output fails the required gate.

**Rollback boundary**

Restore prior output names/mapping while downstream consumers are updated.

**Follow-up — Can GITHUB_ENV replace job outputs?**

No; it applies to subsequent steps in the same job.

**Prevent recurrence**

Use explicit output contracts and typed or validated inputs.

[Commands and interpretation](../cheatsheets/github-actions.md#case-ga404)

*References:* P0 · Original scenario · [pass job outputs](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/pass-job-outputs) · [workflow commands](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands) · [contexts](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts)

<a name="ga407"></a>
### 5. A release workflow is unexpectedly cancelled by another workflow. What next?

**Situation and task**

Inspect run cancellation reason, concurrency keys and whether an external deployment already started.

**Action**

Check if distinct workflows share the same case-insensitive group; review cancel-in-progress and pending queue configuration. Separate unrelated workloads or use an intentional environment group. Inspect external target operations before retrying.

**Result to verify**

Independent workflows no longer cancel each other; deployment group behavior matches documented policy.

**Rollback boundary**

Preserve existing target state and stop competing releases if necessary; revert unsafe concurrency change.

**Follow-up — Does queue max work with cancel-in-progress true?**

No; current GitHub documentation disallows that combination.

**Prevent recurrence**

Test queue behavior and use target-side stale version safety.

[Commands and interpretation](../cheatsheets/github-actions.md#case-ga407)

*References:* P0 · Original scenario · [control workflow concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency) · [use workflow run logs](https://docs.github.com/en/actions/how-tos/monitor-workflows/use-workflow-run-logs)

**Tricky questions**

<a name="ga501"></a>
### 6. Does a successful build give a deploy job permission?

**Interview answer**

No. Build success says the configured build checks passed. Deployment access still depends on the job token, environment protection and cloud credentials. I bind the deployment to the authorized environment and exact verified artifact, check its required evidence and request only the minimum identity scopes. If access is denied I diagnose authorization rather than bypassing the environment gate.

**Follow-up — Can job permissions override organization restrictions?**

No; effective permissions are constrained by higher-level policy.

*References:* P1 · Documentation-based · [authenticate with github_token](https://docs.github.com/en/actions/tutorials/authenticate-with-github_token) · [deployment environments](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments)

<a name="ga506"></a>
### 7. Does cancel-in-progress mean deployment rollback?

**Interview answer**

No. It requests cancellation of a running job or workflow in a concurrency group. External operations already submitted may continue, even if the runner stops. I inspect the actual target operation, preserve desired version and use controller guarantees or safe reconciliation. Cancellation for superseded test runs is different from interrupting a stateful deployment.

**Follow-up — Can queue order be assumed from dispatch time?**

No; waiting time and scheduling affect order.

*References:* P1 · Documentation-based · [control workflow concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)

<a name="topic-2"></a>
## 2. Artifacts and job evidence

**Scenarios**

<a name="ga406"></a>
### 8. Two PR matrix jobs upload artifacts with the same name and one fails. How do you fix it?

**Situation and task**

Prevent downstream promotion of incomplete or ambiguous output; inspect names and individual job results.

**Action**

Assign unique artifact names using matrix identifiers and run context where needed. Make consumers explicitly select the correct artifacts, verify expected files and digest, and confirm archive retention. Do not use overwrite as an automatic fix.

**Result to verify**

All required variants upload distinct artifacts and downstream job retrieves the expected one.

**Rollback boundary**

Restore prior deterministic artifact naming if consumers cannot resolve the new contract; keep promotion blocked.

**Follow-up — Does a matching artifact name establish identity?**

No; use run ID and digest as part of the verification.

**Prevent recurrence**

Use naming contracts and check matrix coverage and provenance.

[Commands and interpretation](../cheatsheets/github-actions.md#case-ga406)

*References:* P0 · Original scenario · [store and share data](https://docs.github.com/en/actions/tutorials/store-and-share-data) · [run job variations](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations)

**Tricky questions**

<a name="ga504"></a>
### 9. Does a job cache guarantee that the same artifact will be deployed?

**Interview answer**

No. A cache speeds reusable dependency or build data restoration. It can be absent, stale or matched by a broader restore key. I use a retained, versioned artifact or immutable registry digest as the release input, verify its origin and preserve cache boundaries. A cache hit never replaces the build and release correctness contract.

**Follow-up — Is cache poisoning possible?**

Yes; avoid letting untrusted jobs influence privileged cache inputs.

*References:* P1 · Documentation-based · [dependency caching](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching) · [store and share data](https://docs.github.com/en/actions/tutorials/store-and-share-data)

<a name="ga505"></a>
### 10. Does continue-on-error guarantee a failing step is obvious to later release gates?

**Interview answer**

Not necessarily. continue-on-error can allow a workflow to continue even when a step failed; its outcome and conclusion may differ. A release job must explicitly check required evidence and ensure critical failures block promotion. I use tolerated failures only for clearly identified optional checks, not to hide a failing deployment or mandatory test.

**Follow-up — What is the difference between outcome and conclusion?**

Outcome is before continue-on-error is applied, conclusion reflects its effect.

*References:* P1 · Documentation-based · [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) · [contexts](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts)

<a name="topic-3"></a>
## 3. Permission, secrecy and trust

**Scenarios**

<a name="ga405"></a>
### 11. A workflow fails with Resource not accessible by integration. What do you check?

**Situation and task**

Identify exact API call, event, token type and repository target. Do not expose credentials.

**Action**

Review repository and organization token policy, job permissions and fork restrictions. Confirm the requested operation is authorized; grant only the required permission to an appropriate trusted job. Use separately approved credential type if a cross-repo action genuinely requires it.

**Result to verify**

Expected API action succeeds in trusted context, while untrusted validation remains unable to write.

**Rollback boundary**

Restore previous permissions if broad scopes were introduced.

**Follow-up — Should I just set permissions: write-all?**

No; determine the specific required scope and trust boundary.

**Prevent recurrence**

Declare least privilege explicitly and test negative paths.

[Commands and interpretation](../cheatsheets/github-actions.md#case-ga405)

*References:* P0 · Original scenario · [authenticate with github_token](https://docs.github.com/en/actions/tutorials/authenticate-with-github_token) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use) · [events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)

<a name="ga408"></a>
### 12. OIDC login to AWS fails after moving to a production environment. What do you do?

**Situation and task**

Distinguish token issuance from the cloud role trust evaluation and subsequent authorization.

**Action**

Check id-token permission, workflow environment, issuer/audience and applicable subject format in the cloud trust policy. Do not print raw tokens. Verify the actual trusted repository/environment condition and amend only the intended role through authorized review.

**Result to verify**

The authorized production job assumes only its role and fork/other environment contexts remain denied.

**Rollback boundary**

Restore vetted environment and role settings if the change granted excessive access.

**Follow-up — Does changing environment name affect identity claims?**

It can; inspect the documented applicable claim format.

**Prevent recurrence**

Keep federation claims and environment policies versioned/reviewed.

[Commands and interpretation](../cheatsheets/github-actions.md#case-ga408)

*References:* P0 · Original scenario · [openid connect](https://docs.github.com/en/actions/concepts/security/openid-connect) · [deployment environments](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments)

<a name="ga409"></a>
### 13. A workflow logs a credential even though masking was expected. What next?

**Situation and task**

Limit access to the affected logs and identify scope without repeating the secret.

**Action**

Stop the affected workflow where appropriate, notify the authorized incident owner, rotate/revoke exposed credential and review its access. Remove or restrict affected logs according to retention/incident policy. Correct logging and masking using synthetic secret fixtures; never rely solely on masks.

**Result to verify**

Old credential is invalid, replacement access works and synthetic logging test reveals no sensitive value.

**Rollback boundary**

Restore authorized replacement access, not the exposed credential.

**Follow-up — Does deleting logs undo disclosure?**

No; treat potential readers as already having access until assessed.

**Prevent recurrence**

Avoid logging secrets and configure scoped access/short-lived identities.

[Commands and interpretation](../cheatsheets/github-actions.md#case-ga409)

*References:* P0 · Original scenario · [use secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use) · [use workflow run logs](https://docs.github.com/en/actions/how-tos/monitor-workflows/use-workflow-run-logs)

<a name="ga410"></a>
### 14. A workflow_run job downloads artifacts from an untrusted PR. What should happen?

**Situation and task**

Block privileged execution/promotion and identify source run event, repository and artifact origin.

**Action**

Treat artifact contents as untrusted. Verify origin and digest evidence from an approved trusted build; never execute fork-controlled files in a privileged downstream job. Redesign to separate read-only validation artifacts from release inputs and limit token permissions.

**Result to verify**

Untrusted run cannot trigger privileged artifact execution; approved artifact passes provenance and deployment gates.

**Rollback boundary**

Re-enable only the reviewed trusted promotion path; revoke credentials if untrusted code executed.

**Follow-up — Does a passing upstream workflow make the artifact trusted?**

No; success is not authorization or provenance.

**Prevent recurrence**

Validate upstream origin and restrict downstream privileges and artifact handling.

[Commands and interpretation](../cheatsheets/github-actions.md#case-ga410)

*References:* P0 · Original scenario · [events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use) · [use artifact attestations](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations)

**Tricky questions**

<a name="ga502"></a>
### 15. Does using pull_request_target automatically make fork PR testing safe?

**Interview answer**

No. Pull request target runs with base repository trust and may have privileges unavailable to ordinary untrusted PR tests. It is useful for limited metadata workflows, not for checking out and executing proposed code or untrusted build artifacts. I keep PR tests isolated with minimal permissions and publishing separately bound to trusted input.

**Follow-up — Can an untrusted build script be dangerous even if workflow YAML is trusted?**

Yes. Trusted orchestration can execute untrusted scripts and dependencies.

*References:* P1 · Documentation-based · [events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use)

<a name="ga503"></a>
### 16. Can environment secrets be passed to every job through env?

**Interview answer**

No. Environment secret availability depends on the job declaring the environment and meeting its protection rules. The workflow can reference an allowed secret but should expose it only to the specific authorized operation. Environment variables do not grant new privileges, and passing secrets to unrelated jobs widens the risk. I prefer highly scoped identity and avoid printing secret values.

**Follow-up — What about reusable workflow environments?**

Environment declarations in called jobs can determine the actual environment secret used.

*References:* P1 · Documentation-based · [use secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets) · [deployment environments](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments)

<a name="ga507"></a>
### 17. Does a workflow that references an action tag run immutable code?

**Interview answer**

Not necessarily. A tag is a named reference and may be moved, unless trust policy enforces immutability. I pin reviewed third-party actions to a full commit SHA and review updates. This makes the reference precise but still requires inspection of the pinned code and its permissions. I don't treat a familiar publisher as an unlimited trust grant.

**Follow-up — Can a pinned action fetch additional mutable code?**

Yes; review its behavior and dependencies as well.

*References:* P1 · Documentation-based · [secure use](https://docs.github.com/en/actions/reference/security/secure-use)

## Labs

All labs use a synthetic workflow and local data. Install PyYAML in an authorized disposable environment; never run the fixture as an actual GitHub workflow.

### Lab 1. Workflow structure and dependency graph

```bash
python3 tools/check_actions_structure.py
```

Inspect the event, job graph, minimum token permissions and a protected deployment example. The fixture uses BaseLoader to preserve scalar text, not a complete GitHub schema or expression evaluator. It rejects unknown dependencies and cycles in its own structural check.

### Lab 2. Treat untrusted input as data

The same fixture passes a synthetic contributor-controlled string as an environment value, uses a fixed quoted shell command, and checks exact literal output. It does not simulate privileges, attack a real repo or execute contributor-provided commands.

### Lab 3. Test protected deployment behavior (not executed)

In an authorized private disposable repository, implement a non-deploying workflow that tests a pull request and a trusted branch with explicit permissions and a protected environment. Confirm an untrusted job cannot obtain a deployment secret or invoke privileged publication; verify required evidence, approval handling and matrix failures. This needs an actual GitHub Actions environment and is not validated by the local fixture.

[Home](../README.md) · [Concepts](github-actions.md) · [Scenarios and tricky](github-actions-scenarios-and-tricky.md) · [Debug](../cheatsheets/github-actions.md)
