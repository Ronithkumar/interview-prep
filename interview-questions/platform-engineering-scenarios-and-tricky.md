# Platform engineering · 16 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/platform-engineering.md) · [Concepts](platform-engineering.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Template lifecycle and reliable workflows](#topic-1) · 8 questions · [Scenarios](#pe401) / [Tricky questions](#pe502)
- [2. Access, resource governance and exceptions](#topic-2) · 6 questions · [Scenarios](#pe403) / [Tricky questions](#pe503)
- [3. Business value and developer experience](#topic-3) · 2 questions · [Scenarios](#pe405) / [Tricky questions](#pe501)

<a name="topic-1"></a>
## 1. Template lifecycle and reliable workflows

**Scenarios**

<a name="pe401"></a>
### 1. A template update breaks new services. What next?

**Situation and task**

A new version of the Node.js starter creates repositories, but new services fail their first test deployment. Existing services appear healthy.

**Action**

Stop broad rollout. Compare known-good and failing template revisions, generated output, artifact versions, build logs and runtime compatibility, then reproduce the first failed stage in an isolated disposable test project. Pin new requests to the last validated version if safe; document affected requests and partial resources. Work with owners on targeted corrections rather than overwrite generated customized repositories.

**Result to verify**

A fresh test service progresses from creation through working deployment; affected consumer projects pass targeted verification, with no unrelated custom changes lost. Compare completion time and failure rate.

**Rollback boundary**

Revert the template distribution pointer through approved version control. Pause automated migrations; review and preserve any consumer changes before repairing existing repositories or generated resources.

**Follow-up — Does rolling back the template automatically fix already generated repositories?**

No. Administer each affected consumer's repair with a compatible approach.

**Prevent recurrence**

Contract tests, representative template generation and deployment checks, pinned dependency versions, pilot rollout, ownership and version tracking.

[Commands and interpretation](../cheatsheets/platform-engineering.md#case-pe401)

*References:* P0 · Original scenario · [writing templates](https://backstage.io/docs/features/software-templates/writing-templates/) · [configuration](https://backstage.io/docs/features/software-templates/configuration/) · [final](https://csrc.nist.gov/pubs/sp/800/218/final) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

<a name="pe402"></a>
### 2. A self-service request timed out after creating a repository. How do you avoid duplicate resources?

**Situation and task**

A developer received a timeout, retried twice and now sees inconsistent workflow records. It is unclear which repositories and environments were created.

**Action**

Trace the stable request identity across workflow and target-system records; inspect actual resources and ownership before retrying. Distinguish backend latency, a lost response, continued execution and a failed later step. If creation already happened, resume from the recorded result or reconcile desired state safely. Use approved compensating cleanup only after verifying resource identity and ownership. Tell the requester the accurate current status.

**Result to verify**

Same authorized logical request returns the same resource identity; expected repository and environment exist once, status is accurate, and the workflow reaches a safe final state.

**Rollback boundary**

Stop automatic retries if the request identity is ambiguous or multiple resources are found. Preserve anything that might contain developer changes and avoid automatic deletion.

**Follow-up — Can an HTTP timeout prove the server did not complete the action?**

No. The operation may have completed but its response was lost.

**Prevent recurrence**

Idempotency keys, durable task state, ownership tags, idempotent downstream operations, safe resume and failure tests.

[Commands and interpretation](../cheatsheets/platform-engineering.md#case-pe402)

*References:* P0 · Original scenario · [writing templates](https://backstage.io/docs/features/software-templates/writing-templates/) · [platforms](https://tag-app-delivery.cncf.io/whitepapers/platforms/) · [composite resources](https://docs.crossplane.io/latest/composition/composite-resources/)

<a name="pe407"></a>
### 3. A deployment dashboard reports green but an internal customer cannot reach its service. What do you check?

**Situation and task**

The catalog and reconciler indicate a newly created service exists, but the developer's expected endpoint doesn't respond correctly.

**Action**

Clarify expected endpoint, environment and user scope; separate catalog ingestion, desired-state sync, workload readiness, networking, identity and application responses. Compare status against live evidence and run an authorized representative health or transaction check in the test environment. Fix the first proven failing boundary rather than restarting the entire platform. Add status that expresses real usability.

**Result to verify**

Expected test route works with authorized identity and correct application response; deployment and catalog status reflect the measured outcome.

**Rollback boundary**

If a new shared template or network configuration caused the failure, revert only the approved implicated change; don't roll back the application data or unrelated tenant configurations.

**Follow-up — Could an Argo CD Synced status coexist with unhealthy application Pods?**

Yes. Desired state synchronization and workload health are distinct.

**Prevent recurrence**

Separate stages and status, synthetic end-to-end tests, clear dependency ownership and documented support routes.

[Commands and interpretation](../cheatsheets/platform-engineering.md#case-pe407)

*References:* P0 · Original scenario · [platforms](https://tag-app-delivery.cncf.io/whitepapers/platforms/) · [software catalog](https://backstage.io/docs/features/software-catalog/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [opengitops.dev](https://opengitops.dev/)

**Tricky questions**

<a name="pe502"></a>
### 4. If we install Backstage, have we built an internal developer platform?

**Interview answer**

Not automatically. Backstage can provide a catalog, templates and a portal experience, but the workflows must actually deliver useful authorized capabilities. A portal with links to manually operated tickets may help discovery yet provide no meaningful self-service provisioning. I verify the actual supported user outcomes and ownership behind the interface.

**Follow-up — Can we have a platform without a web portal?**

Yes. API, CLI or Git-based interfaces can deliver self-service capabilities.

*References:* P1 · Documentation-based · [software catalog](https://backstage.io/docs/features/software-catalog/) · [platforms](https://tag-app-delivery.cncf.io/whitepapers/platforms/) · [what is platform engineering](https://platformengineering.org/blog/what-is-platform-engineering)

<a name="pe504"></a>
### 5. Does a green provisioning workflow prove an application is production-ready?

**Interview answer**

No. It can mean the automation completed, while the generated application remains untested, insecure, disconnected from dependencies or unowned. I distinguish resource creation, rollout readiness, app checks and required production approvals. A reliable platform shows evidence of each stage and communicates what the remaining owner needs to do.

**Follow-up — Can health HTTP 200 alone prove data correctness?**

No. Use representative business or end-to-end checks as applicable.

*References:* P1 · Documentation-based · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [writing templates](https://backstage.io/docs/features/software-templates/writing-templates/) · [final](https://csrc.nist.gov/pubs/sp/800/218/final)

<a name="pe505"></a>
### 6. Does putting Terraform in Git automatically make the system GitOps?

**Interview answer**

No. Versioned infrastructure definitions are a good start, but GitOps also requires declarative desired state, an automatically pulling agent and continuous reconciliation. A manually triggered push pipeline may be valuable infrastructure automation without satisfying all of those principles. I identify the actual deployment and reconciliation design rather than label the tooling.

**Follow-up — What happens if two reconcilers manage the same object?**

They may repeatedly override each other; declare one ownership boundary or a compatible integration.

*References:* P1 · Documentation-based · [opengitops.dev](https://opengitops.dev/) · [platforms](https://tag-app-delivery.cncf.io/whitepapers/platforms/)

<a name="pe506"></a>
### 7. Should a new platform template rewrite every project that used an older version?

**Interview answer**

No. The existing project may contain custom code, configuration or a compatible pinned workflow. Replacing it wholesale can destroy valuable work. I version changes and design migrations or opt-in upgrades that preserve consumer ownership. A generated project and the reusable template are distinct artifacts.

**Follow-up — What if the template has a severe security issue?**

Escalate, contain and prioritize a targeted reviewed upgrade; do not blindly overwrite consumer repositories.

*References:* P1 · Documentation-based · [writing templates](https://backstage.io/docs/features/software-templates/writing-templates/) · [final](https://csrc.nist.gov/pubs/sp/800/218/final)

<a name="pe508"></a>
### 8. Does Crossplane Synced=True guarantee all composed resources are ready?

**Interview answer**

No. Synced is a reconciliation status, and Ready represents the relevant readiness of composed resources. Depending on the provider and composition, a resource might reconcile successfully while still waiting for a cloud operation to finish. Inspect both conditions and their reasons; then validate the application outcome outside the provisioning controller where appropriate.

**Follow-up — What version caveat matters?**

Check the installed Crossplane/provider versions and condition semantics; older API and scope behavior can differ.

*References:* P1 · Documentation-based · [composite resources](https://docs.crossplane.io/latest/composition/composite-resources/) · [compositions](https://docs.crossplane.io/latest/composition/compositions/)

<a name="topic-2"></a>
## 2. Access, resource governance and exceptions

**Scenarios**

<a name="pe403"></a>
### 9. Developers can see a provisioning form but requests fail with Forbidden. What next?

**Situation and task**

A new team sees the portal template and can submit a request, but the workflow returns a Forbidden response when creating a Kubernetes object.

**Action**

Identify the authenticated initiating identity, automation identity, actual API action, target namespace and error source. Determine whether the failure is template permission, target-system RBAC or an admission policy after authorization. Compare the request against the approved allowed scope. Fix only the verified missing entitlement or invalid request through review; do not grant broad admin privileges or disable a policy.

**Result to verify**

The intended scoped action works for the approved team and remains denied for identities or namespaces outside that scope under authorized negative tests.

**Rollback boundary**

Undo any unneeded test-only permission changes. Keep the request blocked if the requested operation is outside authorized scope; escalate to the owner.

**Follow-up — Why does a visible portal button not imply permission to create an object?**

The portal is only one interface; the backend and target system enforce their own permissions.

**Prevent recurrence**

Separate portal/backend authorization, scoped automation roles, contract tests for allowed/denied actions, precise error propagation.

[Commands and interpretation](../cheatsheets/platform-engineering.md#case-pe403)

*References:* P0 · Original scenario · [authorizing scaffolder template details](https://backstage.io/docs/features/software-templates/authorizing-scaffolder-template-details/) · [rbac](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) · [validating admission policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/) · [multi tenancy](https://kubernetes.io/docs/concepts/security/multi-tenancy/)

<a name="pe404"></a>
### 10. A new service can't schedule its pods even though the template pipeline passed. What do you check?

**Situation and task**

A new service's repository and Deployment were created, but expected pods never become usable. Teams share the cluster.

**Action**

Read the Deployment status, ReplicaSet events, Pod status and namespace quota. Separate creation denial (RBAC, quota or admission) from an already-created Pending pod with insufficient capacity, affinity or other scheduling constraints. Compare requests and limits against the template and policy; inspect scheduling evidence. Fix an incorrect request or capacity path through approved controls, not by deleting quotas or granting broad access.

**Result to verify**

Expected replica count reaches Ready in scope, resource usage stays within approved limits, and a representative application health check passes.

**Rollback boundary**

Keep current services unchanged and stop rollout if a proposed template change affects other tenants or causes unbounded resource consumption. Revert only the verified bad template revision or configuration.

**Follow-up — Does a created Deployment prove its pods exist?**

No. Admission can reject pod creation, or scheduler/readiness can prevent pods from becoming usable.

**Prevent recurrence**

Default resources aligned with quotas, admission and scheduling tests, documented sizing classes, useful error messages.

[Commands and interpretation](../cheatsheets/platform-engineering.md#case-pe404)

*References:* P0 · Original scenario · [multi tenancy](https://kubernetes.io/docs/concepts/security/multi-tenancy/) · [resource quotas](https://kubernetes.io/docs/concepts/policy/resource-quotas/) · [validating admission policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/) · [E117](../research/INTERVIEW-EXPERIENCES.md#e117)

<a name="pe406"></a>
### 11. A new standard admission rule unexpectedly blocks deployments for several teams. What next?

**Situation and task**

Multiple teams receive validation denials after a shared policy release. Existing running applications are currently working.

**Action**

Check incident scope, policy revision, binding and exact denial reason; compare impacted object schemas against documented requirements. Verify whether a genuine invalid request or a policy regression caused the block. Stop broader rollout. Restore a known-good scoped policy through authorized change control when evidence supports regression, or update affected compliant workloads through a planned migration. Do not disable all admission enforcement or grant cluster-admin access.

**Result to verify**

Representative allowed requests now pass; intentionally noncompliant fixtures remain blocked; affected teams can deploy safely and the shared controls are still intact.

**Rollback boundary**

Revert only the identified policy/binding revision if authorized and safe. If the rule protects a real security requirement, use the approved exception process rather than weakening policy by default.

**Follow-up — Does passing kubectl auth can-i mean the manifest passes admission?**

No. RBAC authorization is evaluated separately from validation and mutation admission.

**Prevent recurrence**

Stage policy changes with representative tests and audit/warn modes where supported, explicit owners, targeted rollout, clear messages.

[Commands and interpretation](../cheatsheets/platform-engineering.md#case-pe406)

*References:* P0 · Original scenario · [validating admission policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/) · [rbac](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) · [final](https://csrc.nist.gov/pubs/sp/800/218/final) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

<a name="pe408"></a>
### 12. A team needs a configuration that the golden path doesn't allow. How do you handle it?

**Situation and task**

A legitimate workload has a special resource requirement that violates the default template schema; the team has a release deadline.

**Action**

Ask which requirement is unmet, whether a supported alternative exists, what resource/security impact it introduces, and which policy owner can decide. Determine if the limitation is a user-interface default or intentional enforcement. Propose a narrow documented exception with owner, rationale, scope, expiry, compensating controls and rollback, or a supported new path if the need is recurring. Don't bypass controls merely to meet the deadline.

**Result to verify**

Approved workload runs with its specific configuration and existing guardrails still apply to others; exception is visible and reviewed; support and operational ownership are documented.

**Rollback boundary**

If the exception creates unapproved exposure or capacity pressure, reject or revoke it through the agreed process and restore the supported configuration.

**Follow-up — Does a self-service platform mean all requests must be automatically approved?**

No. Appropriate authorization and a documented decision path are part of the product.

**Prevent recurrence**

Collect recurring exception themes, revise templates when justified, validate policies and maintain an exception inventory.

[Commands and interpretation](../cheatsheets/platform-engineering.md#case-pe408)

*References:* P0 · Original scenario · [platforms](https://tag-app-delivery.cncf.io/whitepapers/platforms/) · [platform eng maturity model](https://tag-app-delivery.cncf.io/whitepapers/platform-eng-maturity-model/) · [authorizing scaffolder template details](https://backstage.io/docs/features/software-templates/authorizing-scaffolder-template-details/) · [validating admission policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/)

**Tricky questions**

<a name="pe503"></a>
### 13. Is hiding privileged operations in the UI enough to prevent unauthorized access?

**Interview answer**

No. Hiding a button improves interface design but does not enforce server-side authorization. A backend operation must check the actor, requested action, tenant and scope; target systems should also restrict access. I test expected denial cases in an authorized isolated environment, not by attempting to bypass a real service's controls.

**Follow-up — What if an automation identity has more permissions than any developer?**

Its access must be limited to justified actions, with a proven request authorization boundary and audit controls.

*References:* P1 · Documentation-based · [authorizing scaffolder template details](https://backstage.io/docs/features/software-templates/authorizing-scaffolder-template-details/) · [rbac](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) · [validating admission policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/)

<a name="pe507"></a>
### 14. Does a Kubernetes namespace completely isolate tenants?

**Interview answer**

No. Namespaces group many API resources, but cluster-wide resources, shared nodes and network traffic require separate controls. I apply appropriate RBAC, supported network policy, resource and workload security constraints. For untrusted tenants or strict isolation needs I consider stronger separation such as dedicated clusters or accounts.

**Follow-up — Can ResourceQuota alone prevent network access between teams?**

No. It constrains resource consumption, not network connectivity.

*References:* P1 · Documentation-based · [multi tenancy](https://kubernetes.io/docs/concepts/security/multi-tenancy/) · [rbac](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) · [resource quotas](https://kubernetes.io/docs/concepts/policy/resource-quotas/)

<a name="topic-3"></a>
## 3. Business value and developer experience

**Scenarios**

<a name="pe405"></a>
### 15. Developer adoption rises but production delivery gets slower. How do you investigate?

**Situation and task**

More teams use the platform and report convenient onboarding, but median time to production and failed deployment recovery are worsening.

**Action**

Check team/workload mix, metric definitions, baseline and failure cohort, then break lead time into coding, waiting, build/test, approval, deployment and recovery. Survey where users encounter workarounds and inspect task failures. Identify whether platform workflow introduced delays or external bottlenecks changed. Test one measured improvement with comparable cohorts before drawing conclusions.

**Result to verify**

Comparable teams achieve improved end-to-end delivery times and stable change outcomes alongside user feedback; report differences and uncertainty honestly.

**Rollback boundary**

If the new default causes significant throughput or stability degradation, pause broader adoption and restore a safe compatible path for affected teams; preserve normal governance.

**Follow-up — Can we claim the platform caused a slowdown because the two metrics changed at the same time?**

No. Correlation isn't causation; inspect timeline and workloads, and test plausible changes.

**Prevent recurrence**

Measure outcomes rather than adoption alone, include delivery stability and support demand, continuously test platform interactions.

[Commands and interpretation](../cheatsheets/platform-engineering.md#case-pe405)

*References:* P0 · Original scenario · [platform engineering](https://dora.dev/capabilities/platform-engineering/) · [dora metrics](https://dora.dev/guides/dora-metrics/) · [platform eng maturity model](https://tag-app-delivery.cncf.io/whitepapers/platform-eng-maturity-model/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

**Tricky questions**

<a name="pe501"></a>
### 16. Does adoption alone prove developer productivity improved?

**Interview answer**

No. Adoption says how many teams or services use the platform. It does not tell us how quickly or reliably teams deliver work. A required portal might have high adoption while adding slow approvals and support tickets. I compare actual end-to-end task time, success rate, delivery stability and developer feedback against comparable previous workflows.

**Follow-up — What if users say they like the portal but change failures increased?**

Investigate the failure cohort and actual delivery controls; satisfaction alone doesn't replace reliability evidence.

*References:* P1 · Documentation-based · [platform engineering](https://dora.dev/capabilities/platform-engineering/) · [dora metrics](https://dora.dev/guides/dora-metrics/) · [platform eng maturity model](https://tag-app-delivery.cncf.io/whitepapers/platform-eng-maturity-model/)

## Labs

Run `python3 tools/check_platform_fixtures.py` locally; Python standard library only. Nothing connects to external services.

### Lab 1 — Stable request identity
Simulate submitting an identical request twice, then a new request and a conflicting replay using the original identity.
**Acceptance criteria:** Identical retries retain a single fixture resource ID. A new request gets another ID. Changing original parameters is rejected as a conflict. Four checks.

### Lab 2 — Tenant scope and capacity
In a synthetic model, evaluate a request for team A in its own namespace that fits its quota, a request to team B, a request exceeding its limit, and zero requested capacity.
**Acceptance criteria:** Only the correctly scoped positive-capacity request within allocated quota is allowed. Four checks. This is not a real authentication/authorization implementation.

### Lab 3 — Interpret platform outcomes
Compare two synthetic workflows with four attempts each. Old timings 10/20/30/40 minutes all succeed; new timings 12/22/5/40 with the five-minute attempt failed.
**Acceptance criteria:** Old completion 100% and median successful duration 25 minutes; new 75% and median successful duration 22 minutes. Faster median success does not imply better overall reliability. Zero attempts and no successful durations are undefined. Six checks.

### Lab 4 — Preserve consumer changes
A template updates base version v1 to v2 and default port 3000 to 3100. The consumer still uses base v1 but customized its port to 8080 and added a team note.
**Acceptance criteria:** Only the non-conflicting owned base changes to v2. The consumer's port, note and original input remain unchanged. Two checks; real template migrations may require reviewed changes and more complex merge behavior.

### Mixed mock — design an internal developer platform
Four teams repeatedly request repos, test namespaces, pipelines and monitoring. Explain a minimum viable path, safe input contract, retry behavior, tenant restrictions, support and ownership, rollout and measurement. Score 0–2 each for user outcomes, architecture, access/isolation, reliability/rollback, and evidence (10 total). Changed assumption: legacy applications cannot run on Kubernetes; provide a safe supported path without a forced migration.


[Home](../README.md) · [Concepts](platform-engineering.md) · [Scenarios and tricky](platform-engineering-scenarios-and-tricky.md) · [Debug](../cheatsheets/platform-engineering.md)
