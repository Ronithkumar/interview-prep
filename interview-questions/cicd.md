# CI/CD · 29 interview questions

<!-- expanded-subject: cicd -->

[Home](../README.md) · [Scenarios and tricky](cicd-scenarios-and-tricky.md) · [Debug](../cheatsheets/cicd.md) · [Speaking guide](../SPEAKING.md)

Learn the delivery pipeline end to end, then focus on release decisions, secure execution and recovery. Tool-specific implementation follows in Jenkins and GitHub Actions.

## Follow the artifact

```mermaid
flowchart TD
  A["Commit and review"] --> B["Build once"]
  B --> C["Automated tests and scanning"]
  C --> D["Record immutable artifact"]
  D --> E["Deploy to approved target"]
  E --> F["Verify and monitor"]
```

The pipeline moves a verified immutable artifact through approved environments. Failed checks stop promotion; a rollback must respect data and configuration compatibility.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](cicd-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/cicd.md).
- [1. Pipeline structure, triggers and quality checks](#topic-1) · 12 questions · [Basic](#cd101) / [Intermediate](#cd201) / [Advanced](#cd307)
- [2. Artifact flow, runner and security boundaries](#topic-2) · 10 questions · [Basic](#cd106) / [Intermediate](#cd203) / [Advanced](#cd304)
- [3. Deployment safety, rollout and compatibility](#topic-3) · 7 questions · [Intermediate](#cd206) / [Advanced](#cd301)

<a name="topic-1"></a>
## 1. Pipeline structure, triggers and quality checks

**Basic**

<a name="basic"></a>
<a name="cd101"></a>
### 1. How would you design your CI/CD flow?

**Interview answer**

I would start with fast checks on every proposed change, then build a versioned artifact and run integration and security checks. A trusted pipeline promotes that exact artifact through controlled environments, with environment-specific configuration handled separately. Production release uses a risk-appropriate gate and a health or user-facing verification. I record the running digest and keep a known compatible recovery path.

**Follow-up — Where do you fail fast?**

Before expensive build and integration steps where the quick checks reliably catch relevant errors.

*References:* P0 · Original on a reported topic · [continuous integration](https://dora.dev/capabilities/continuous-integration/) · [continuous delivery](https://dora.dev/capabilities/continuous-delivery/) · [pipeline](https://www.jenkins.io/doc/book/pipeline/) · [E1](../research/INTERVIEW-EXPERIENCES.md#e1)

<a name="cd102"></a>
### 2. What is continuous integration?

**Interview answer**

Continuous integration makes frequent integration of small changes into a shared branch safe through automated feedback. I run fast builds and tests on changes, ensure a merge doesn't bypass required checks and keep the integration branch healthy. This reduces late conflicts and isolates failures to smaller change sets. Merely having a CI tool is not sufficient if developers integrate infrequently or broken builds remain unresolved.

**Follow-up — Does running a pipeline nightly count as sufficient CI?**

Not by itself; fast feedback on frequent integration is the core.

*References:* P0 · Documentation-based · [continuous integration](https://dora.dev/capabilities/continuous-integration/)

<a name="cd103"></a>
### 3. Explain pipeline stages, jobs and steps.

**Interview answer**

A pipeline organizes related automation. A stage expresses a major phase, a job or task is a scheduled unit of work and steps represent individual operations; terminology differs by platform. For example build, test and deploy may be stages, with tests running in several parallel jobs. I make dependencies explicit so a deploy cannot start just because an unrelated test passed.

**Follow-up — Do all platforms use identical terminology?**

No; describe orchestration semantics and then use the chosen platform terms.

*References:* P0 · Documentation-based · [pipeline](https://www.jenkins.io/doc/book/pipeline/)

<a name="cd104"></a>
### 4. How is a pipeline trigger different from an approval gate?

**Interview answer**

A trigger initiates automation when an event such as a commit, pull request or schedule occurs. An approval gate decides whether a particular transition is allowed after evidence is available. For example a pull request can trigger tests automatically while production promotion requires a reviewed artifact. I separate trigger identity from deployment authorization and scope credentials to the approved stage.

**Follow-up — Can a manual trigger be the only approval mechanism?**

It can be in a simple system, but authorization, change identity and auditability still need enforcement.

*References:* P0 · Documentation-based · [pipeline](https://www.jenkins.io/doc/book/pipeline/) · [deployment environments](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments)

<a name="cd105"></a>
### 5. What is pipeline as code?

**Interview answer**

It means storing workflow definitions in version control so changes to build, test and deployment logic can be reviewed, reproduced and audited. A runner interprets the workflow rather than relying on manually configured jobs. I apply review rules to pipeline files and restrict which workflow versions may access deployment credentials, because modifying automation can be as consequential as modifying application code.

**Follow-up — Do all configuration and secrets belong in Git?**

No; store secret references and approved non-secret config, not credentials.

*References:* P0 · Documentation-based · [pipeline](https://www.jenkins.io/doc/book/pipeline/) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use)

<a name="cd108"></a>
### 6. What are unit, integration, contract, smoke and end-to-end tests?

**Interview answer**

Unit tests check small pieces in isolation, integration tests check components working together, contracts verify interface expectations and end-to-end tests exercise complete user flows. Smoke tests are a small check for basic operation after a build or deployment. I use fast checks early and more representative tests before and after promotion. The correct mix depends on which failures matter most.

**Follow-up — Should all tests run on every commit?**

Run the necessary fast gates; use additional scoped suites without leaving critical risk untested.

*References:* P0 · Documentation-based · [test automation](https://dora.dev/capabilities/test-automation/)

<a name="cd110"></a>
### 7. What is a quality gate?

**Interview answer**

A quality gate is an enforceable decision rule between workflow phases, such as requiring unit tests, a security scan or an approved change before release. I make criteria clear and fail closed when required evidence is missing. Gates should reduce meaningful risk instead of creating arbitrary waiting. A pipeline should show which rule failed and what evidence is required to proceed.

**Follow-up — Is a report uploaded after a job enough to enforce a gate?**

No; the workflow must actually evaluate evidence and block when requirements fail.

*References:* P0 · Documentation-based · [test automation](https://dora.dev/capabilities/test-automation/) · [continuous delivery](https://dora.dev/capabilities/continuous-delivery/)

**Intermediate**

<a name="intermediate"></a>
<a name="cd201"></a>
### 8. How do delivery and deployment differ?

**Interview answer**

Continuous delivery keeps a tested change ready for a production release at any time; the final release decision may be manual. Continuous deployment automatically releases qualifying changes to production. I select the release gate based on risk, regulations and ability to detect and recover from failures. Both require reliable CI, repeatable deployment and validated recovery, not just an automated copy command.

**Follow-up — Can continuous delivery include automated staging deployments?**

Yes. The distinction is whether production release is automatically triggered for qualifying changes.

*References:* P0 · Documentation-based · [continuous delivery](https://dora.dev/capabilities/continuous-delivery/) · [dl.cd.5 ensure on demand deployment capabilities](https://docs.aws.amazon.com/wellarchitected/latest/devops-guidance/dl.cd.5-ensure-on-demand-deployment-capabilities.html)

<a name="cd202"></a>
### 9. How would you design a pipeline DAG and choose what to parallelize?

**Interview answer**

I identify true dependencies: build must produce an artifact before tasks that consume it, while independent checks can run in parallel. I join required jobs at a promotion gate, preserve their individual statuses and avoid running deployment on partial completion. I use resource limits and consistent test fixtures so parallel jobs do not step on shared state. The goal is faster reliable feedback, not simply maximum concurrency.

**Follow-up — What if a test needs a shared database?**

Use isolated fixtures or serialize the conflicting operations.

*References:* P1 · Documentation-based · [continuous integration](https://dora.dev/capabilities/continuous-integration/) · [pipeline](https://www.jenkins.io/doc/book/pipeline/)

<a name="cd208"></a>
### 10. How do you handle flaky tests in a pipeline?

**Interview answer**

I first distinguish a deterministic regression from an intermittent test, infrastructure failure or shared-state problem. I preserve the first failure and reproduction evidence rather than rerunning until green. I quarantine only when the risk is understood, an owner and deadline are assigned and critical coverage is retained. I track failure rate and fix isolation, timing or dependencies.

**Follow-up — When is a bounded retry acceptable?**

For verified transient failures with a clear retry policy and visible initial failure.

*References:* P1 · Documentation-based · [test automation](https://dora.dev/capabilities/test-automation/)

<a name="cd209"></a>
### 11. How can you shorten a slow CI pipeline without weakening checks?

**Interview answer**

I measure queue time, dependency resolution, build duration and individual suite times first. I parallelize independent tasks, cache safe inputs and separate fast feedback from representative later checks. I avoid skipping security or tests just to turn the pipeline fast. Every optimization should retain the required gate semantics and predictable cold-run behavior.

**Follow-up — How do you verify improvement?**

Compare comparable builds, failure detection and reproducibility, not elapsed time alone.

*References:* P1 · Documentation-based · [continuous integration](https://dora.dev/capabilities/continuous-integration/) · [test automation](https://dora.dev/capabilities/test-automation/) · [dependency caching](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching)

**Advanced**

<a name="cd307"></a>
### 12. How do you design failure handling for a pipeline itself?

**Interview answer**

I separate expected transient failures from permanent validation errors, use bounded timeouts, explicit error handling and scoped retries. Jobs must propagate required failures and still clean up temporary resources where appropriate. Deployment retries must be safe against partial state, and final notifications should identify what failed without exposing secrets. I retain enough evidence for the owner to diagnose rather than silently rerun everything.

**Follow-up — Should a cleanup failure overwrite the original error?**

Preserve both; the first failure and cleanup state are relevant.

*References:* P1 · Documentation-based · [pipeline](https://www.jenkins.io/doc/book/pipeline/) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use)

<a name="topic-2"></a>
## 2. Artifact flow, runner and security boundaries

**Basic**

<a name="cd106"></a>
### 13. What is an artifact versus a deployment?

**Interview answer**

The artifact is the immutable build output, such as a package or image, and deployment installs or activates a selected artifact in a target environment. One artifact can move through multiple environments and one deployment can include configuration and migration state. I capture both artifact digest and deployment ID, because a successful build does not establish where or whether its output is running.

**Follow-up — Why avoid rebuilding at each stage?**

It prevents different bytes from being tested and deployed under the same version.

*References:* P0 · Documentation-based · [provenance](https://slsa.dev/spec/v1.1/provenance) · [store and share data](https://docs.github.com/en/actions/tutorials/store-and-share-data)

<a name="cd107"></a>
### 14. What is a CI runner or agent?

**Interview answer**

A runner is the execution environment where a job's commands run. It may be hosted, self-managed or ephemeral, with an assigned toolchain, filesystem, network and identity. I treat runners as trust boundaries, separating untrusted build tasks from privileged deployment jobs. Reusable configuration improves consistency, but an agent's health, permissions and available resources can still cause failures before application code executes.

**Follow-up — Why prefer ephemeral execution for untrusted changes?**

It reduces persistence and cross-job contamination when properly isolated.

*References:* P0 · Documentation-based · [pipeline](https://www.jenkins.io/doc/book/pipeline/) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use)

<a name="cd109"></a>
### 15. What is an environment in a delivery pipeline?

**Interview answer**

An environment represents a deployment target and often includes policies and scoped configuration, such as staging or production. The same artifact can be deployed with different environment-specific values. I define access, owners, protection rules and expected validation for each environment. Separate credentials and target identifiers prevent a testing pipeline from accidentally deploying to production.

**Follow-up — Can staging perfectly mirror production?**

Not always; document known differences and verify important contracts.

*References:* P0 · Documentation-based · [deployment environments](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments)

**Intermediate**

<a name="cd203"></a>
### 16. How do you handle artifacts, caches and workspaces between jobs?

**Interview answer**

I pass the exact artifact and required reports explicitly between jobs using artifact storage or a registry. A cache accelerates dependency or build reuse but is not the authoritative release output and should be safe to miss. Workspaces may be ephemeral or persist on self-hosted agents. I avoid hidden coupling through leftover files and scope cache writes by trust level.

**Follow-up — Can a cache key be the release identifier?**

No; release identity needs a verified artifact and digest.

*References:* P1 · Documentation-based · [store and share data](https://docs.github.com/en/actions/tutorials/store-and-share-data) · [dependency caching](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching)

<a name="cd204"></a>
### 17. How would you design secure credentials for CI/CD?

**Interview answer**

I separate read-only build identity from deployment identity and use short-lived scoped credentials, preferably identity federation where supported. The workflow receives access only when its branch, repository, environment and job meet the trust policy. I avoid storing secrets in source or logging them, and restrict untrusted code from running with deployment permissions. I also audit any privileged action.

**Follow-up — Does OIDC grant access by default?**

No; the cloud trust and permissions policy must explicitly allow the requested identity.

*References:* P0 · Original on a reported topic · [openid connect](https://docs.github.com/en/actions/concepts/security/openid-connect) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use) · [E1](../research/INTERVIEW-EXPERIENCES.md#e1)

<a name="cd205"></a>
### 18. How do you prevent unsafe code from a pull request running with secrets?

**Interview answer**

I assume proposed code can be untrusted, even when it only changes a script or workflow file. I test it in an isolated runner with minimal token privileges and no production secrets. Privileged publishing should run from an approved trusted revision and verify provenance rather than blindly executing artifacts supplied by an untrusted job. I review third-party actions and pin trusted versions where appropriate.

**Follow-up — Can a fork PR be safe simply because no source file changed?**

No; dependencies and pipeline scripts can change execution behavior.

*References:* P0 · Documentation-based · [secure use](https://docs.github.com/en/actions/reference/security/secure-use)

<a name="cd210"></a>
### 19. What records should be retained for a release?

**Interview answer**

I retain source revision, workflow version, build ID, artifact digest, test and security evidence, deployment configuration reference, approver and timestamps. I link them to the runtime deployment ID and health verification. Access and retention should meet organizational policy without storing unnecessary secrets or sensitive data. This lets me identify the exact release during incidents and reproduce or restore the appropriate artifact.

**Follow-up — What about logs with credentials?**

Protect them immediately and rotate exposed credentials; do not preserve unnecessary secret contents.

*References:* P1 · Documentation-based · [provenance](https://slsa.dev/spec/v1.1/provenance) · [store and share data](https://docs.github.com/en/actions/tutorials/store-and-share-data) · [deployment environments](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments)

<a name="cd211"></a>
### 20. How do you choose between automated and manual production approvals?

**Interview answer**

I evaluate impact, recovery confidence, compliance and quality of automated evidence. Reversible low-risk changes may be promoted automatically after strong tests and monitored canary checks; irreversible or sensitive changes may require an authorized human decision. I remove redundant approvals only when their purpose is met by another control. A manual gate must still be bound to the exact approved digest.

**Follow-up — Can everyone approve their own deployment?**

It depends on policy; separation of duties may require independent review.

*References:* P1 · Documentation-based · [dl.cd.5 ensure on demand deployment capabilities](https://docs.aws.amazon.com/wellarchitected/latest/devops-guidance/dl.cd.5-ensure-on-demand-deployment-capabilities.html) · [deployment environments](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments) · [ops04](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops04.html)

**Advanced**

<a name="cd304"></a>
### 21. How do approvals relate to attestations and provenance?

**Interview answer**

Approval records a decision to release a particular change or artifact. Provenance supplies evidence about the artifact's origin, inputs and build process, often as a verifiable attestation. I bind the release decision to the approved digest and verify provenance against a trusted identity or policy. A successful test from another artifact or a screenshot of a green build does not establish the same chain of trust.

**Follow-up — Does provenance prove the application is secure?**

No; it supports origin verification, not all security or functionality claims.

*References:* P1 · Documentation-based · [provenance](https://slsa.dev/spec/v1.1/provenance) · [deployment environments](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments)

<a name="cd308"></a>
### 22. How would you validate pipeline changes before granting privileged access?

**Interview answer**

I review workflow definitions like application code, test syntax and semantics in a non-production context, exercise success and deliberate failure paths and verify that protected gates cannot be bypassed from an untrusted revision. I ensure scoped identity and artifact integrity checks remain effective. Only then do I enable the approved production path, with visibility into what version of workflow actually ran.

**Follow-up — Is a successful dry run sufficient?**

No; test negative cases and authorization boundaries as well.

*References:* P1 · Documentation-based · [secure use](https://docs.github.com/en/actions/reference/security/secure-use) · [pipeline](https://www.jenkins.io/doc/book/pipeline/)

<a name="topic-3"></a>
## 3. Deployment safety, rollout and compatibility

**Intermediate**

<a name="cd206"></a>
### 23. Differentiate rolling, blue-green and canary deployments.

**Interview answer**

Rolling updates replace instances gradually inside the serving fleet. Blue-green runs old and new environments and switches traffic after validation. Canary deploys to a limited audience or subset first and expands when signals meet criteria. I choose based on state compatibility, infrastructure cost, traffic-routing capability and rollback speed. All can still fail if data migrations or dependencies are incompatible.

**Follow-up — Is a canary always a small percentage?**

It may be a traffic fraction, users, cohort or instances; selection must be representative.

*References:* P0 · Original on a reported topic · [deployment strategies](https://docs.aws.amazon.com/whitepapers/latest/introduction-devops-aws/deployment-strategies.html) · [canarying releases](https://sre.google/workbook/canarying-releases/) · [E48](../research/INTERVIEW-EXPERIENCES.md#e48)

<a name="cd207"></a>
### 24. How do feature flags separate deployment from release?

**Interview answer**

A feature flag allows code to be deployed while controlling whether a behavior is active for particular conditions or users. I use it to limit exposure and disable the feature quickly if metrics regress. Flags need owners, defaults, monitoring and cleanup, and may not undo underlying state changes. I coordinate application and configuration versions so the flag's behavior is tested in both states.

**Follow-up — Can flags replace all rollback mechanisms?**

No. Existing code can still fail and irreversible data changes may require other recovery.

*References:* P1 · Documentation-based · [intro](https://openfeature.dev/docs/reference/intro) · [dl.cd.5 ensure on demand deployment capabilities](https://docs.aws.amazon.com/wellarchitected/latest/devops-guidance/dl.cd.5-ensure-on-demand-deployment-capabilities.html)

**Advanced**

<a name="advanced"></a>
<a name="cd301"></a>
### 25. How do you keep concurrent releases safe?

**Interview answer**

I serialize or otherwise coordinate promotions per deployment target and ensure a stale approved run cannot overwrite a newer release. Before activation I revalidate the approved digest and expected current version, using an atomic transition or deployment-controller guarantees where available. If a run loses the race it should stop rather than undo another deployment. Database compatibility must hold for versions that coexist.

**Follow-up — Does a queue alone prevent all stale deployments?**

No; check promotion order, current target identity and tool-specific cancellation behavior.

*References:* P0 · Documentation-based · [control workflow concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency) · [ops04](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops04.html)

<a name="cd302"></a>
### 26. How do you design a rollback gate for a canary?

**Interview answer**

I specify the customer-impact metrics, minimum traffic and observation duration, compare with a representative baseline and define stop or rollback conditions in advance. The controller should halt promotion if measurements are missing or violate thresholds, not treat silence as success. If the old version is still compatible, I shift traffic back and verify recovery. I separately investigate the issue after containment.

**Follow-up — Can a good aggregate error rate hide a canary failure?**

Yes; isolate candidate and control cohorts and compare relevant endpoints.

*References:* P0 · Documentation-based · [canarying releases](https://sre.google/workbook/canarying-releases/) · [ops04](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops04.html)

<a name="cd303"></a>
### 27. How do you release changes with a backward-incompatible database migration?

**Interview answer**

I avoid combining a destructive schema change with a rollout where old and new code must coexist. If possible I use expand-and-contract: add compatible structure, migrate or dual-handle data, deploy compatible readers/writers, verify and only then remove old structure. I test compatibility and backup/recovery prerequisites. Application rollback is unsafe after certain schema or data transformations, so I define forward recovery before release.

**Follow-up — Does restoring an artifact restore the database?**

No; data recovery is a separate decision with its own loss and downtime risks.

*References:* P0 · Documentation-based · [ops04](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops04.html) · [dl.cd.5 ensure on demand deployment capabilities](https://docs.aws.amazon.com/wellarchitected/latest/devops-guidance/dl.cd.5-ensure-on-demand-deployment-capabilities.html)

<a name="cd305"></a>
### 28. How do you make deployment automation idempotent?

**Interview answer**

Idempotent deployment operations converge toward the intended state when repeated, rather than repeatedly applying unintended effects. I identify each target and desired version, inspect actual state and design retry-safe operations or deduplication keys. Stateful actions such as migrations need their own completion ledger and compatibility checks. I verify outcomes after partial failures and do not assume rerunning a script is always safe.

**Follow-up — Is an API POST inherently idempotent?**

No; implementation and an idempotency contract matter.

*References:* P1 · Documentation-based · [ops04](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops04.html) · [dl.cd.5 ensure on demand deployment capabilities](https://docs.aws.amazon.com/wellarchitected/latest/devops-guidance/dl.cd.5-ensure-on-demand-deployment-capabilities.html)

<a name="cd306"></a>
### 29. How do you release a system spanning many microservices?

**Interview answer**

I map dependency and contract compatibility, then choose independent deployment units rather than forcing every service to release together. Contract tests and version-tolerant APIs permit gradual changes; orchestrated ordering is needed only where dependencies demand it. I observe end-to-end user paths and track exact service versions. For failure recovery I choose the smallest safe rollback or forward fix, respecting persisted data.

**Follow-up — What if clients cannot upgrade in lockstep?**

Keep backward compatibility or use explicitly versioned interfaces.

*References:* P1 · Documentation-based · [canarying releases](https://sre.google/workbook/canarying-releases/) · [ops04](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops04.html)

## Quick revision

- [Pipeline design](#cd101), [CI](#cd102), [quality gates](#cd110), [delivery versus deployment](#cd201)
- [Runner trust](#cd107), [OIDC](#cd204), [untrusted PRs](#cd205), [artifact provenance](#cd304)
- [Rollout strategies](#cd206), [concurrent releases](#cd301), [canary gates](#cd302), [migration compatibility](#cd303)

## References

Official references reviewed 2026-12-31. Candidate themes: [E1](../research/INTERVIEW-EXPERIENCES.md#e1), [E48](../research/INTERVIEW-EXPERIENCES.md#e48).

- [continuous integration](https://dora.dev/capabilities/continuous-integration/)
- [continuous delivery](https://dora.dev/capabilities/continuous-delivery/)
- [test automation](https://dora.dev/capabilities/test-automation/)
- [pipeline](https://www.jenkins.io/doc/book/pipeline/)
- [deployment environments](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments)
- [control workflow concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)
- [ops04](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops04.html)
- [deployment strategies](https://docs.aws.amazon.com/whitepapers/latest/introduction-devops-aws/deployment-strategies.html)
- [canarying releases](https://sre.google/workbook/canarying-releases/)
- [provenance](https://slsa.dev/spec/v1.1/provenance)
- [final](https://csrc.nist.gov/pubs/sp/800/218/final)
- [openid connect](https://docs.github.com/en/actions/concepts/security/openid-connect)
- [store and share data](https://docs.github.com/en/actions/tutorials/store-and-share-data)
- [dependency caching](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching)
- [secure use](https://docs.github.com/en/actions/reference/security/secure-use)
- [intro](https://openfeature.dev/docs/reference/intro)
- [dl.cd.5 ensure on demand deployment capabilities](https://docs.aws.amazon.com/wellarchitected/latest/devops-guidance/dl.cd.5-ensure-on-demand-deployment-capabilities.html)

Previous: [YAML and JSON](build-tools-configuration.md). Next: [Jenkins](jenkins.md).

[Home](../README.md) · [Concepts](cicd.md) · [Scenarios and tricky](cicd-scenarios-and-tricky.md) · [Debug](../cheatsheets/cicd.md)
