# Platform engineering · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/platform-engineering.md) · [Scenarios](../interview-questions/platform-engineering-scenarios-and-tricky.md) · [Safety guide](README.md)

R commands are read-only examples for an authorized local checkout or isolated Kubernetes namespace. Confirm identity, context, namespace, version and permissions. Never probe other tenants, paste sensitive output, grant cluster-wide rights, remove shared controls, run real production provisioning or delete generated resources during practice. Platform mutations, permissions, exceptions and integrations need approved change scope and tested rollback. Backstage and Crossplane examples depend on configured providers and installed version. Offline fixtures are intentionally simplified; they are not an access-control or provisioning implementation.

## Find the symptom

- [A template update breaks new services. What next?](#case-pe401)
- [A self-service request timed out after creating a repository. How do you avoid duplicate resources?](#case-pe402)
- [Developers can see a provisioning form but requests fail with Forbidden. What next?](#case-pe403)
- [A new service can't schedule its pods even though the template pipeline passed. What do you check?](#case-pe404)
- [Developer adoption rises but production delivery gets slower. How do you investigate?](#case-pe405)
- [A new standard admission rule unexpectedly blocks deployments for several teams. What next?](#case-pe406)
- [A deployment dashboard reports green but an internal customer cannot reach its service. What do you check?](#case-pe407)
- [A team needs a configuration that the golden path doesn't allow. How do you handle it?](#case-pe408)

## Case PE401

[PE401 · A template update breaks new services. What next?](../interview-questions/platform-engineering-scenarios-and-tricky.md#pe401)

**Scope** — A new version of the Node.js starter creates repositories, but new services fail their first test deployment. Existing services appear healthy.

**R/P · Evidence and commands** — # R: compare known local approved template revisions.\ngit diff GOOD_COMMIT BAD_COMMIT -- templates/node-service

**Interpret** — Shows changed files and configuration in the local checkout. Replace placeholders with existing approved commit refs; inspect runtime compatibility separately.

**Mitigate · C** — Stop broad rollout. Compare known-good and failing template revisions, generated output, artifact versions, build logs and runtime compatibility, then reproduce the first failed stage in an isolated disposable test project. Pin new requests to the last validated version if safe; document affected requests and partial resources. Work with owners on targeted corrections rather than overwrite generated customized repositories.

**Rollback** — Revert the template distribution pointer through approved version control. Pause automated migrations; review and preserve any consumer changes before repairing existing repositories or generated resources.

**Verify** — A fresh test service progresses from creation through working deployment; affected consumer projects pass targeted verification, with no unrelated custom changes lost. Compare completion time and failure rate.

**Prevent** — Contract tests, representative template generation and deployment checks, pinned dependency versions, pilot rollout, ownership and version tracking.

[writing templates](https://backstage.io/docs/features/software-templates/writing-templates/) · [configuration](https://backstage.io/docs/features/software-templates/configuration/) · [final](https://csrc.nist.gov/pubs/sp/800/218/final) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

## Case PE402

[PE402 · A self-service request timed out after creating a repository. How do you avoid duplicate resources?](../interview-questions/platform-engineering-scenarios-and-tricky.md#pe402)

**Scope** — A developer received a timeout, retried twice and now sees inconsistent workflow records. It is unclear which repositories and environments were created.

**R/P · Evidence and commands** — # Offline deterministic retry fixture.\npython3 tools/check_platform_fixtures.py

**Interpret** — The test demonstrates a simulated request registry. It does not prove that a real provider API implements exactly-once behavior.

**Mitigate · C** — Trace the stable request identity across workflow and target-system records; inspect actual resources and ownership before retrying. Distinguish backend latency, a lost response, continued execution and a failed later step. If creation already happened, resume from the recorded result or reconcile desired state safely. Use approved compensating cleanup only after verifying resource identity and ownership. Tell the requester the accurate current status.

**Rollback** — Stop automatic retries if the request identity is ambiguous or multiple resources are found. Preserve anything that might contain developer changes and avoid automatic deletion.

**Verify** — Same authorized logical request returns the same resource identity; expected repository and environment exist once, status is accurate, and the workflow reaches a safe final state.

**Prevent** — Idempotency keys, durable task state, ownership tags, idempotent downstream operations, safe resume and failure tests.

[writing templates](https://backstage.io/docs/features/software-templates/writing-templates/) · [platforms](https://tag-app-delivery.cncf.io/whitepapers/platforms/) · [composite resources](https://docs.crossplane.io/latest/composition/composite-resources/)

## Case PE403

[PE403 · Developers can see a provisioning form but requests fail with Forbidden. What next?](../interview-questions/platform-engineering-scenarios-and-tricky.md#pe403)

**Scope** — A new team sees the portal template and can submit a request, but the workflow returns a Forbidden response when creating a Kubernetes object.

**R/P · Evidence and commands** — # R: only in an authorized lab cluster, for your current identity.\nkubectl auth can-i create deployments -n platform-lab

**Interpret** — Returns yes/no for the current identity and target action. It does not test a different automation identity unless authorized and explicitly selected; it also does not guarantee admission policy allows this object.

**Mitigate · C** — Identify the authenticated initiating identity, automation identity, actual API action, target namespace and error source. Determine whether the failure is template permission, target-system RBAC or an admission policy after authorization. Compare the request against the approved allowed scope. Fix only the verified missing entitlement or invalid request through review; do not grant broad admin privileges or disable a policy.

**Rollback** — Undo any unneeded test-only permission changes. Keep the request blocked if the requested operation is outside authorized scope; escalate to the owner.

**Verify** — The intended scoped action works for the approved team and remains denied for identities or namespaces outside that scope under authorized negative tests.

**Prevent** — Separate portal/backend authorization, scoped automation roles, contract tests for allowed/denied actions, precise error propagation.

[authorizing scaffolder template details](https://backstage.io/docs/features/software-templates/authorizing-scaffolder-template-details/) · [rbac](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) · [validating admission policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/) · [multi tenancy](https://kubernetes.io/docs/concepts/security/multi-tenancy/)

## Case PE404

[PE404 · A new service can't schedule its pods even though the template pipeline passed. What do you check?](../interview-questions/platform-engineering-scenarios-and-tricky.md#pe404)

**Scope** — A new service's repository and Deployment were created, but expected pods never become usable. Teams share the cluster.

**R/P · Evidence and commands** — # R: authorized test namespace only.\nkubectl -n platform-lab get deployment,replicaset,pod\nkubectl -n platform-lab get resourcequota\nkubectl -n platform-lab get events --sort-by=.metadata.creationTimestamp

**Interpret** — Look for quota errors, FailedScheduling or deployment readiness differences. Results depend on cluster policy and access. A successful deployment object does not prove pod readiness.

**Mitigate · C** — Read the Deployment status, ReplicaSet events, Pod status and namespace quota. Separate creation denial (RBAC, quota or admission) from an already-created Pending pod with insufficient capacity, affinity or other scheduling constraints. Compare requests and limits against the template and policy; inspect scheduling evidence. Fix an incorrect request or capacity path through approved controls, not by deleting quotas or granting broad access.

**Rollback** — Keep current services unchanged and stop rollout if a proposed template change affects other tenants or causes unbounded resource consumption. Revert only the verified bad template revision or configuration.

**Verify** — Expected replica count reaches Ready in scope, resource usage stays within approved limits, and a representative application health check passes.

**Prevent** — Default resources aligned with quotas, admission and scheduling tests, documented sizing classes, useful error messages.

[multi tenancy](https://kubernetes.io/docs/concepts/security/multi-tenancy/) · [resource quotas](https://kubernetes.io/docs/concepts/policy/resource-quotas/) · [validating admission policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/)

## Case PE405

[PE405 · Developer adoption rises but production delivery gets slower. How do you investigate?](../interview-questions/platform-engineering-scenarios-and-tricky.md#pe405)

**Scope** — More teams use the platform and report convenient onboarding, but median time to production and failed deployment recovery are worsening.

**R/P · Evidence and commands** — # Offline sample analytics; no real developer telemetry.\npython3 tools/check_platform_fixtures.py

**Interpret** — Calculates synthetic workflow success and delivery medians to demonstrate why adoption is not a sufficient outcome measure.

**Mitigate · C** — Check team/workload mix, metric definitions, baseline and failure cohort, then break lead time into coding, waiting, build/test, approval, deployment and recovery. Survey where users encounter workarounds and inspect task failures. Identify whether platform workflow introduced delays or external bottlenecks changed. Test one measured improvement with comparable cohorts before drawing conclusions.

**Rollback** — If the new default causes significant throughput or stability degradation, pause broader adoption and restore a safe compatible path for affected teams; preserve normal governance.

**Verify** — Comparable teams achieve improved end-to-end delivery times and stable change outcomes alongside user feedback; report differences and uncertainty honestly.

**Prevent** — Measure outcomes rather than adoption alone, include delivery stability and support demand, continuously test platform interactions.

[platform engineering](https://dora.dev/capabilities/platform-engineering/) · [dora metrics](https://dora.dev/guides/dora-metrics/) · [platform eng maturity model](https://tag-app-delivery.cncf.io/whitepapers/platform-eng-maturity-model/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

## Case PE406

[PE406 · A new standard admission rule unexpectedly blocks deployments for several teams. What next?](../interview-questions/platform-engineering-scenarios-and-tricky.md#pe406)

**Scope** — Multiple teams receive validation denials after a shared policy release. Existing running applications are currently working.

**R/P · Evidence and commands** — # R: inspect current policy configuration in approved lab, where the resource exists.\nkubectl get validatingadmissionpolicies,validatingadmissionpolicybindings

**Interpret** — Shows configured policy and binding names. On older versions this resource may not exist; inspect scoped policy evidence and authorization separately.

**Mitigate · C** — Check incident scope, policy revision, binding and exact denial reason; compare impacted object schemas against documented requirements. Verify whether a genuine invalid request or a policy regression caused the block. Stop broader rollout. Restore a known-good scoped policy through authorized change control when evidence supports regression, or update affected compliant workloads through a planned migration. Do not disable all admission enforcement or grant cluster-admin access.

**Rollback** — Revert only the identified policy/binding revision if authorized and safe. If the rule protects a real security requirement, use the approved exception process rather than weakening policy by default.

**Verify** — Representative allowed requests now pass; intentionally noncompliant fixtures remain blocked; affected teams can deploy safely and the shared controls are still intact.

**Prevent** — Stage policy changes with representative tests and audit/warn modes where supported, explicit owners, targeted rollout, clear messages.

[validating admission policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/) · [rbac](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) · [final](https://csrc.nist.gov/pubs/sp/800/218/final) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

## Case PE407

[PE407 · A deployment dashboard reports green but an internal customer cannot reach its service. What do you check?](../interview-questions/platform-engineering-scenarios-and-tricky.md#pe407)

**Scope** — The catalog and reconciler indicate a newly created service exists, but the developer's expected endpoint doesn't respond correctly.

**R/P · Evidence and commands** — # R: use only your approved isolated namespace and synthetic service.\nkubectl -n platform-lab get deployment,service,endpointslices\nkubectl -n platform-lab rollout status deployment/sample-service --timeout=30s

**Interpret** — Deployment rollout and service endpoint information narrow the failure. They do not prove DNS, client access or application correctness; rollout status can return nonzero on timeout.

**Mitigate · C** — Clarify expected endpoint, environment and user scope; separate catalog ingestion, desired-state sync, workload readiness, networking, identity and application responses. Compare status against live evidence and run an authorized representative health or transaction check in the test environment. Fix the first proven failing boundary rather than restarting the entire platform. Add status that expresses real usability.

**Rollback** — If a new shared template or network configuration caused the failure, revert only the approved implicated change; don't roll back the application data or unrelated tenant configurations.

**Verify** — Expected test route works with authorized identity and correct application response; deployment and catalog status reflect the measured outcome.

**Prevent** — Separate stages and status, synthetic end-to-end tests, clear dependency ownership and documented support routes.

[platforms](https://tag-app-delivery.cncf.io/whitepapers/platforms/) · [software catalog](https://backstage.io/docs/features/software-catalog/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [opengitops.dev](https://opengitops.dev/)

## Case PE408

[PE408 · A team needs a configuration that the golden path doesn't allow. How do you handle it?](../interview-questions/platform-engineering-scenarios-and-tricky.md#pe408)

**Scope** — A legitimate workload has a special resource requirement that violates the default template schema; the team has a release deadline.

**R/P · Evidence and commands** — # Offline toy policy decision example; no deployment or permission change.\npython3 tools/check_platform_fixtures.py

**Interpret** — Tests limited fixture policy decisions, including known tenant and quota. It is not a real authorization engine or a substitute for policy review.

**Mitigate · C** — Ask which requirement is unmet, whether a supported alternative exists, what resource/security impact it introduces, and which policy owner can decide. Determine if the limitation is a user-interface default or intentional enforcement. Propose a narrow documented exception with owner, rationale, scope, expiry, compensating controls and rollback, or a supported new path if the need is recurring. Don't bypass controls merely to meet the deadline.

**Rollback** — If the exception creates unapproved exposure or capacity pressure, reject or revoke it through the agreed process and restore the supported configuration.

**Verify** — Approved workload runs with its specific configuration and existing guardrails still apply to others; exception is visible and reviewed; support and operational ownership are documented.

**Prevent** — Collect recurring exception themes, revise templates when justified, validate policies and maintain an exception inventory.

[platforms](https://tag-app-delivery.cncf.io/whitepapers/platforms/) · [platform eng maturity model](https://tag-app-delivery.cncf.io/whitepapers/platform-eng-maturity-model/) · [authorizing scaffolder template details](https://backstage.io/docs/features/software-templates/authorizing-scaffolder-template-details/) · [validating admission policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/)
