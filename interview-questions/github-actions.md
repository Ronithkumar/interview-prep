# GitHub Actions · 25 interview questions

<!-- expanded-subject: github-actions -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/github-actions.md) · [Scenarios and tricky](github-actions-scenarios-and-tricky.md)

Start with events, runners and jobs. Then learn reusable automation and outputs, and finish with permissions, privileged events, federation and provenance.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](github-actions-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/github-actions.md).
- [1. Workflow structure and execution](#topic-1) · 11 questions · [Basic](#ga101) / [Intermediate](#ga203)
- [2. Reusable automation and data flow](#topic-2) · 7 questions · [Intermediate](#ga201) / [Advanced](#ga307)
- [3. Security, privileged events and publishing](#topic-3) · 7 questions · [Intermediate](#ga210) / [Advanced](#ga301)

<a name="topic-1"></a>
## 1. Workflow structure and execution

**Basic**

<a name="basic"></a>
<a name="ga101"></a>
### 1. How would you explain a GitHub Actions workflow?

**Interview answer**

An event triggers a workflow defined under .github/workflows. A workflow contains jobs and jobs execute steps on runners. Jobs can run in parallel or wait for dependencies using needs. Steps may run shell commands or actions. I define job permissions explicitly and use protected environments for deployment so tests and release access are separate. I check run identity and actual job results when troubleshooting.

**Follow-up — Can different jobs use different runner types?**

Yes; each job specifies its runner or calls a reusable workflow.

*References:* P0 · Original on a reported topic · [workflows](https://docs.github.com/en/actions/concepts/workflows-and-actions/workflows) · [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) · [E48](../research/INTERVIEW-EXPERIENCES.md#e48)

<a name="ga102"></a>
### 2. What are actions, workflows, jobs and steps?

**Interview answer**

A workflow describes automation and its triggers; its jobs are execution units, and steps are operations within jobs. An action is reusable functionality called by a step. For example a workflow contains a build job with checkout, setup and test steps. I distinguish actions from reusable workflows because actions generally run inside the caller job while reusable workflows can define multiple jobs and runners.

**Follow-up — Where do workflow files live?**

In .github/workflows, as YAML files.

*References:* P0 · Documentation-based · [workflows](https://docs.github.com/en/actions/concepts/workflows-and-actions/workflows) · [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)

<a name="ga103"></a>
### 3. What is the difference between push, pull_request and workflow_dispatch?

**Interview answer**

Push reacts to matching repository updates, pull_request reacts to qualifying pull request events, and workflow_dispatch supports explicit manual invocation, optionally with configured inputs. I select the event based on the purpose, using pull requests for untrusted validation and trusted branches for publishing. The event also controls ref, permissions and context, so I inspect those values before relying on a branch assumption.

**Follow-up — Does workflow_dispatch run any file automatically?**

The workflow must be eligible for manual dispatch; the default branch contains its workflow definition.

*References:* P0 · Documentation-based · [events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) · [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)

<a name="ga104"></a>
### 4. What are GitHub-hosted and self-hosted runners?

**Interview answer**

GitHub-hosted runners are managed execution environments, often freshly provisioned per job. Self-hosted runners are machines or infrastructure that the organization manages and must patch, isolate and maintain. I choose based on required networking, tooling and trust. I prefer ephemeral isolation for untrusted workloads, since persistent self-hosted runners can retain files or execution side effects.

**Follow-up — Does a self-hosted runner automatically receive every job?**

No; runner groups, labels, availability and repository access govern routing.

*References:* P0 · Documentation-based · [github hosted runners](https://docs.github.com/en/actions/concepts/runners/github-hosted-runners) · [self hosted runners](https://docs.github.com/en/actions/concepts/runners/self-hosted-runners) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use)

<a name="ga105"></a>
### 5. What are needs and if in a workflow?

**Interview answer**

Needs declares job dependencies, so a job can refer to dependency outputs and normally waits for successful required predecessors. If adds conditional execution at job or step level. I keep deployment dependencies explicit and consider skipped or failed jobs when writing conditions. I avoid broad always conditions on privileged jobs because they may allow unexpected execution after a failure.

**Follow-up — What if a dependency is skipped?**

Dependent jobs normally skip unless a condition changes that behavior.

*References:* P0 · Documentation-based · [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) · [expressions](https://docs.github.com/en/actions/reference/workflows-and-actions/expressions)

<a name="ga106"></a>
### 6. How do run and uses differ in workflow steps?

**Interview answer**

Run executes shell commands on the assigned runner. Uses invokes an action, such as a reviewed checkout or setup action, which may itself execute code. I treat both as code execution with job privileges and review their inputs, version references and trust. For third-party actions I prefer immutable full commit SHAs with a documented update process.

**Follow-up — Can uses call a reusable workflow in a step?**

No; reusable workflows are called at job level, whereas actions are used in steps.

*References:* P0 · Documentation-based · [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) · [workflows](https://docs.github.com/en/actions/concepts/workflows-and-actions/workflows)

<a name="ga107"></a>
### 7. What is a GitHub Actions environment?

**Interview answer**

An environment represents a deployment target such as production and can apply protection rules, reviewer gates, deployment branch rules and environment secrets. Availability depends on plan and repository configuration. I bind the deployment job to the intended environment, verify exact names and inspect its protection policy. Defining an environment in YAML is not the same as implementing every required control.

**Follow-up — When are environment secrets available?**

Jobs that reference the environment must satisfy its required gates before accessing them.

*References:* P0 · Documentation-based · [deployment environments](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments)

<a name="ga108"></a>
### 8. What is the GITHUB_TOKEN?

**Interview answer**

GitHub creates a job-scoped token for workflow operations against the repository. Its effective permissions depend on repository, organization, event and workflow/job configuration. I explicitly grant the minimum required scopes, usually only contents read for an ordinary build, and request write scopes only for authorized publication actions. A successful step does not imply token authorization for another job.

**Follow-up — Can the token have unrestricted cloud access?**

No; separate credentials or federation and cloud policy are required.

*References:* P0 · Documentation-based · [authenticate with github_token](https://docs.github.com/en/actions/tutorials/authenticate-with-github_token) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use)

**Intermediate**

<a name="ga203"></a>
### 9. How do GitHub Actions expression contexts work?

**Interview answer**

Expressions evaluate values from contexts like github, inputs, matrix, needs and steps. Availability depends on expression location and event. For example job outputs come from needs, while step results are available in later steps. I check the event-specific ref and payload rather than hardcoding assumptions; I never substitute untrusted text into shell source without safe handling.

**Follow-up — Are all output values booleans?**

No; step outputs are strings. Use explicit comparison or documented conversion when needed.

*References:* P1 · Documentation-based · [contexts](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts) · [expressions](https://docs.github.com/en/actions/reference/workflows-and-actions/expressions) · [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)

<a name="ga204"></a>
### 10. How do you implement a matrix build?

**Interview answer**

A matrix produces job variants across chosen values such as runtime versions or operating systems. I use include or exclude to represent supported combinations and max-parallel to control resources. Required checks should capture the outcome of relevant variants, while experimental variants can be explicitly isolated. I don't assume fail-fast cancellations indicate every variant was tested.

**Follow-up — How do you avoid output collisions?**

Give matrix outputs and artifacts unique names reflecting the dimensions.

*References:* P1 · Documentation-based · [run job variations](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations) · [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)

<a name="ga209"></a>
### 11. How do you diagnose skipped versus queued versus waiting jobs?

**Interview answer**

I inspect the run dependency graph and job state first. Skipped usually means a dependency or condition prevented execution. Queued suggests scheduling or runner-label constraints; waiting often indicates deployment or approval rules. I examine the specific recorded reason, relevant workflow event, runner labels and protection settings, then fix only the failing control without granting unnecessary access.

**Follow-up — Can removing a needs dependency fix the actual failure?**

It may bypass a required gate instead of fixing the dependency; preserve intended controls.

*References:* P1 · Documentation-based · [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) · [use workflow run logs](https://docs.github.com/en/actions/how-tos/monitor-workflows/use-workflow-run-logs) · [deployment environments](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments) · [self hosted runners](https://docs.github.com/en/actions/concepts/runners/self-hosted-runners)

<a name="topic-2"></a>
## 2. Reusable automation and data flow

**Intermediate**

<a name="intermediate"></a>
<a name="ga201"></a>
### 12. How do you share output between jobs?

**Interview answer**

I use step outputs and job outputs for small nonsecret metadata, such as a build identifier, and artifacts or an approved registry for files. Steps can set outputs through GITHUB_OUTPUT; job mappings expose them to dependent jobs via needs. Jobs do not necessarily share a filesystem. I verify artifact identity at download and avoid using outputs to transport secrets.

**Follow-up — What about GITHUB_ENV?**

It sets environment variables for subsequent steps in the same job, not a universal cross-job store.

*References:* P1 · Documentation-based · [pass job outputs](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/pass-job-outputs) · [workflow commands](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands) · [store and share data](https://docs.github.com/en/actions/tutorials/store-and-share-data)

<a name="ga202"></a>
### 13. How do environment variables, vars and secrets differ?

**Interview answer**

Env defines workflow, job or step variables for execution. The vars context accesses configuration variables set at repository, organization or environment scope. Secrets are managed sensitive values exposed only under the applicable access policy. I use configuration variables for nonsecret settings and secret references for credentials, avoid printing them and limit which jobs receive them.

**Follow-up — Does masking guarantee no secret leakage?**

No; transformations and unrecognized values can escape redaction, so do not log sensitive content.

*References:* P1 · Documentation-based · [contexts](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts) · [use secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets)

<a name="ga205"></a>
### 14. How do cache and workflow artifacts differ?

**Interview answer**

A cache restores reusable files such as package downloads to reduce build time, keyed by inputs and restore policy. Workflow artifacts are retained files or results from a particular run, such as a build package or test report, and can be passed between jobs. Cache misses should not break correctness. I treat promoted releases as verified artifacts, not whatever happened to be restored from a cache.

**Follow-up — Should secrets be stored in a cache?**

No; caches are not secret storage and access boundaries may differ.

*References:* P1 · Documentation-based · [dependency caching](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching) · [store and share data](https://docs.github.com/en/actions/tutorials/store-and-share-data)

<a name="ga206"></a>
### 15. How do reusable workflows differ from composite actions?

**Interview answer**

A reusable workflow defines a callable workflow using workflow_call and is invoked at job level. It can declare multiple jobs, runners, inputs, outputs and allowed secrets. A composite action bundles steps into reusable functionality invoked within an existing job. I choose a reusable workflow when I need centralized orchestration or policy, and composite action for repeated step logic.

**Follow-up — Can called workflows increase token permissions granted by caller?**

Permissions can only be maintained or reduced across nested reusable workflow calls, not elevated.

*References:* P1 · Documentation-based · [reuse workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows) · [create a composite action](https://docs.github.com/en/actions/tutorials/create-actions/create-a-composite-action)

<a name="ga207"></a>
### 16. How do you pass configuration and secrets to reusable workflows?

**Interview answer**

I define typed workflow_call inputs and explicit named secret contracts, then pass only the values each caller needs. Inheritance is broader and depends on access boundaries; I prefer minimal explicit secrets for sensitive workflows. Environment secrets require attention because a called job declaring an environment can receive that environment's secret rather than the caller's passed value for the same name.

**Follow-up — Can every nested workflow automatically access inherited secrets?**

No; secret forwarding is explicit at each call boundary unless an applicable inheritance option is used.

*References:* P1 · Documentation-based · [reuse workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows) · [use secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets)

<a name="ga208"></a>
### 17. How do concurrency groups affect workflow execution?

**Interview answer**

A concurrency group allows at most one running job or workflow in that repository group. The default queue replaces an earlier pending run; current documentation also supports queue: max for up to 100 pending runs, which cannot be combined with cancel-in-progress: true. I isolate PR and production groups and check target version before promotion. Order of dispatch is not guaranteed, and cancelling a job does not undo a submitted external operation.

**Follow-up — Does cancel-in-progress undo a remote deployment?**

No; target-side operation may continue independently.

*References:* P1 · Documentation-based · [control workflow concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)

**Advanced**

<a name="ga307"></a>
### 18. How do you test reusable workflow changes safely?

**Interview answer**

I use a reviewed test caller or private disposable repository with minimal permissions and synthetic inputs, covering passing and deliberately failing paths. I check declared input types, forwarded secret names without values, output mappings and permission inheritance. I reference an immutable reviewed revision for production callers and update it through controlled review. I do not grant production secrets just to debug a workflow.

**Follow-up — Can syntax validation alone catch a runtime permission issue?**

No; test the actual authorization path with a scoped non-production identity.

*References:* P1 · Documentation-based · [reuse workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use)

<a name="topic-3"></a>
## 3. Security, privileged events and publishing

**Intermediate**

<a name="ga210"></a>
### 19. How do you use OIDC for cloud deployments from GitHub Actions?

**Interview answer**

I grant id-token write only to the trusted job that needs federation, then request a short-lived token and exchange it for scoped cloud credentials. The cloud trust policy validates claims such as issuer, audience and subject appropriate to the repo and environment. I avoid long-lived access keys, and test that untrusted branches cannot assume the role. The resulting cloud role still requires least-privilege permissions.

**Follow-up — Does id-token write let a job modify a cloud account directly?**

No; token issuance and cloud role policy are separate controls.

*References:* P1 · Documentation-based · [openid connect](https://docs.github.com/en/actions/concepts/security/openid-connect) · [authenticate with github_token](https://docs.github.com/en/actions/tutorials/authenticate-with-github_token)

**Advanced**

<a name="advanced"></a>
<a name="ga301"></a>
### 20. How do you handle untrusted pull requests?

**Interview answer**

I execute untrusted PR validation with minimal permissions, no deploy secrets and isolated runners. The publishing workflow runs only for trusted approved input and consumes verified artifacts without executing attacker-controlled code. I check event-specific security behavior, avoid fetching a PR's head revision in privileged pull_request_target workflows and do not trust a downloaded artifact merely because another workflow produced it.

**Follow-up — When is pull_request_target useful?**

For carefully scoped base-repo metadata tasks that do not execute untrusted PR code.

*References:* P1 · Documentation-based · [secure use](https://docs.github.com/en/actions/reference/security/secure-use) · [events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)

<a name="ga302"></a>
### 21. What is the difference between pull_request and pull_request_target security context?

**Interview answer**

A pull_request workflow is designed for testing proposed changes, with restrictions on token and secret access for forked PRs subject to settings. Pull_request_target runs in the base repository's trusted context and may have elevated permissions. It is useful for metadata tasks but I do not check out or execute untrusted PR code with that privilege. I verify event, repository settings and actual permission scope.

**Follow-up — Can code fetched by a shell command be unsafe too?**

Yes; the risk is executing untrusted code, regardless of how it was fetched.

*References:* P1 · Documentation-based · [events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use)

<a name="ga303"></a>
### 22. How do you prevent shell injection through Actions expression interpolation?

**Interview answer**

I treat PR titles, branch names and other contributor-controlled fields as data. Placing such expressions directly into run script source can allow shell syntax to change the command. I pass them through a dedicated environment variable or action input and use safe quoted handling for the expected format. I also minimize privileges and validate allowed values rather than passing them into eval or scripts that interpret code.

**Follow-up — Does double-quoting expression substitution guarantee safety?**

No; the expression may be expanded before shell parsing and inject syntax.

*References:* P1 · Documentation-based · [secure use](https://docs.github.com/en/actions/reference/security/secure-use) · [workflow commands](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands)

<a name="ga304"></a>
### 23. Why pin third-party actions to a full commit SHA?

**Interview answer**

A mutable action tag can be moved, causing the workflow to execute different code without a change in its YAML. Pinning to a reviewed full commit SHA makes the referenced source immutable under normal Git semantics. I verify publisher trust, inspect requested permissions and manage updates through review. Pinning reduces one class of risk but does not guarantee that the pinned code itself is benign.

**Follow-up — Does pinning a version tag always provide equivalent protection?**

No; tag references may move unless separately enforced.

*References:* P1 · Documentation-based · [secure use](https://docs.github.com/en/actions/reference/security/secure-use)

<a name="ga305"></a>
### 24. How would you use workflow_run without trusting artifacts blindly?

**Interview answer**

A downstream workflow triggered by workflow_run may have different privileges than the preceding workflow. I verify the originating repository, source revision, event and expected workflow conclusion. I treat artifacts from untrusted jobs as untrusted data and do not execute them with elevated credentials. Any promotion requires independently trusted build provenance and approval bound to exact bytes.

**Follow-up — Can workflow_run be privileged even if the preceding workflow was unprivileged?**

Yes; that is why its trust boundary needs deliberate control.

*References:* P1 · Documentation-based · [events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use)

<a name="ga306"></a>
### 25. How do you establish provenance for Actions build artifacts?

**Interview answer**

I generate and verify artifact attestations in a trusted build workflow where supported, associate them with the artifact digest, and verify the expected build identity before promotion. Attestations can show how an artifact was produced, but they do not prove every test or security property. I retain matching workflow run, source revision and approval evidence and check policy availability for the repository.

**Follow-up — Can an attestation replace an artifact digest?**

No; the verified provenance must identify the precise artifact bytes.

*References:* P1 · Documentation-based · [use artifact attestations](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use)

## Quick revision

- [How would you explain a GitHub Actions workflow?](#ga101) · [How do GitHub Actions expression contexts work?](#ga203)
- [How do you share output between jobs?](#ga201) · [How do you test reusable workflow changes safely?](#ga307)
- [How do you use OIDC for cloud deployments from GitHub Actions?](#ga210) · [How do you handle untrusted pull requests?](#ga301)

## References

Official technical references reviewed in this chapter.

- [workflows](https://docs.github.com/en/actions/concepts/workflows-and-actions/workflows)
- [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
- [events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)
- [contexts](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts)
- [expressions](https://docs.github.com/en/actions/reference/workflows-and-actions/expressions)
- [workflow commands](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands)
- [pass job outputs](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/pass-job-outputs)
- [run job variations](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations)
- [store and share data](https://docs.github.com/en/actions/tutorials/store-and-share-data)
- [dependency caching](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching)
- [github hosted runners](https://docs.github.com/en/actions/concepts/runners/github-hosted-runners)
- [self hosted runners](https://docs.github.com/en/actions/concepts/runners/self-hosted-runners)
- [authenticate with github_token](https://docs.github.com/en/actions/tutorials/authenticate-with-github_token)
- [secure use](https://docs.github.com/en/actions/reference/security/secure-use)
- [openid connect](https://docs.github.com/en/actions/concepts/security/openid-connect)
- [deployment environments](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments)
- [control workflow concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)
- [reuse workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows)
- [create a composite action](https://docs.github.com/en/actions/tutorials/create-actions/create-a-composite-action)
- [use workflow run logs](https://docs.github.com/en/actions/how-tos/monitor-workflows/use-workflow-run-logs)
- [use artifact attestations](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations)
- [use secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets)

[Home](../README.md) · [Concepts](github-actions.md) · [Scenarios and tricky](github-actions-scenarios-and-tricky.md) · [Debug](../cheatsheets/github-actions.md)
