# GitOps and Argo CD · 14 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/gitops.md) · [Concepts](gitops.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Drift, health and recovery](#topic-1) · 7 questions · [Scenarios](#go401) / [Tricky questions](#go501)
- [2. Rendering, dependencies and deletion](#topic-2) · 4 questions · [Scenarios](#go404) / [Tricky questions](#go502)
- [3. Targets, policies and privileged access](#topic-3) · 3 questions · [Scenarios](#go407) / [Tricky questions](#go503)

<a name="topic-1"></a>
## 1. Drift, health and recovery

**Scenarios**

<a name="go401"></a>
### 1. A hotfix keeps disappearing. What next?

**Situation and task**

Confirm affected user behavior, actual live change and the application owning the resource.

**Action**

Inspect application history and reconciliation events, compare rendered source with live settings and identify whether a parent Application or ApplicationSet controls it. Coordinate an authorized temporary exception if required and correct source of truth in Git.

**Result to verify**

Confirm intended revision stays healthy through another reconciliation and test affected user path.

**Rollback boundary**

Revert faulty Git change and restore any temporarily changed sync policy once recovery is safe.

**Follow-up — Will repeated kubectl edit solve it?**

No; reconciliation may continue to overwrite it.

**Prevent recurrence**

Document emergency changes and ensure durable fix reaches Git.

[Commands and interpretation](../cheatsheets/gitops.md#case-go401)

*References:* P0 · Original scenario · [auto_sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/) · [application specification](https://argo-cd.readthedocs.io/en/stable/user-guide/application-specification/) · [applicationset](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/)

<a name="go402"></a>
### 2. Argo CD shows Synced but the service is unavailable. What do you do?

**Situation and task**

Check affected request path and exact application revision without assuming sync status proves service health.

**Action**

Inspect resource health, Deployment readiness, Pod events, Service endpoints, relevant logs and actual traffic path. Identify configuration or dependency failure while desired and live specs agree. Correct the reviewed source and verify real behavior.

**Result to verify**

Application is healthy, target workload is ready, critical user request succeeds and telemetry recovers.

**Rollback boundary**

Revert to compatible previous desired configuration/artifact if needed and ensure data compatibility.

**Follow-up — Can a healthy resource still be unreachable through routing?**

Yes; test user-facing path and dependencies.

**Prevent recurrence**

Gate releases on runtime signals, not status color alone.

[Commands and interpretation](../cheatsheets/gitops.md#case-go402)

*References:* P0 · Original scenario · [health](https://argo-cd.readthedocs.io/en/stable/operator-manual/health/) · [application specification](https://argo-cd.readthedocs.io/en/stable/user-guide/application-specification/)

<a name="go403"></a>
### 3. An application stays OutOfSync because replicas keep changing. What next?

**Situation and task**

Compare differing field, owning controller, target revision and actual workload health.

**Action**

Check whether an HPA or operator legitimately adjusts replicas. If GitOps and scaling controller are competing, agree on field ownership and configure a narrowly scoped ignore rule or remove inappropriate declaration. Verify desired reconciliation still detects unrelated drift.

**Result to verify**

Expected replica updates no longer cause unwanted correction while unrelated drift is detected and service healthy.

**Rollback boundary**

Restore previous diff/sync rules if genuine changes become invisible or autoscaling fails.

**Follow-up — Should you ignore all Deployment spec?**

No; that can suppress important configuration changes.

**Prevent recurrence**

Document field ownership and include negative drift test.

[Commands and interpretation](../cheatsheets/gitops.md#case-go403)

*References:* P0 · Original scenario · [diffing](https://argo-cd.readthedocs.io/en/stable/user-guide/diffing/) · [sync options](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-options/)

**Tricky questions**

<a name="go501"></a>
### 4. Does Synced mean healthy?

**Interview answer**

No. Synced means the tracked live resource specs match the rendered desired state according to comparison rules. A Pod may still crash, a Deployment may have unavailable replicas, or a service may fail due to network or dependency problems. I verify application health and representative user requests separately before calling a release successful.

**Follow-up — Does Healthy mean a specific user transaction passed?**

Not necessarily; health checks cover defined resource state and may not cover every customer path.

*References:* P1 · Documentation-based · [health](https://argo-cd.readthedocs.io/en/stable/operator-manual/health/) · [diffing](https://argo-cd.readthedocs.io/en/stable/user-guide/diffing/)

<a name="go504"></a>
### 5. Can a mutable latest image tag support reliable rollback?

**Interview answer**

A mutable tag can point to different image bytes even when the Git manifest is unchanged. Rolling back a commit with that tag might not restore the previously tested image. I use an immutable digest or another enforced immutable reference and verify runtime image identity. Git history is useful only if the deployed inputs can also be reproduced or retained.

**Follow-up — Does matching Git revision prove matching image bytes?**

Not if a mutable artifact reference changed outside Git.

*References:* P1 · Documentation-based · [opengitops.dev](https://opengitops.dev/) · [application specification](https://argo-cd.readthedocs.io/en/stable/user-guide/application-specification/)

<a name="go505"></a>
### 6. Will ignoring differences make a competing controller safe?

**Interview answer**

No. It can silence selected comparison differences, but ownership and apply behavior remain separate issues. If two systems continually write the same field, the result may be unstable even if status appears clean. I define a single owner for each important resource or field, verify actual state and use narrowly scoped ignore rules only for legitimate expected mutations.

**Follow-up — Does broad ignore make underlying drift disappear?**

No; it simply stops reporting that difference.

*References:* P1 · Documentation-based · [diffing](https://argo-cd.readthedocs.io/en/stable/user-guide/diffing/) · [sync options](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-options/)

<a name="go506"></a>
### 7. Does using Helm with Argo CD mean helm rollback is the normal GitOps rollback?

**Interview answer**

No. Argo CD commonly uses Helm to render charts, not to manage a traditional Helm release lifecycle. Managing the same resources separately with Helm can conflict with GitOps reconciliation. I restore desired chart version, approved values and artifact reference in Git and verify the application operation and runtime state. Stateful rollback compatibility still matters.

**Follow-up — Can Argo CD use Helm chart hooks?**

It maps supported Helm hooks to Argo CD behavior; not all lifecycle semantics are identical.

*References:* P1 · Documentation-based · [helm](https://argo-cd.readthedocs.io/en/stable/user-guide/helm/) · [auto_sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/)

<a name="topic-2"></a>
## 2. Rendering, dependencies and deletion

**Scenarios**

<a name="go404"></a>
### 8. A new sync is blocked because a custom resource type is unknown. What do you check?

**Situation and task**

Identify failing API kind/version, target cluster and intended CRD owner.

**Action**

Check rendered resource, API discovery, CRD installation and controller readiness. Separate shared CRD lifecycle from app resource sync; order prerequisites appropriately. Use only scoped documented dry-run options where exact missing CRD behavior justifies them.

**Result to verify**

API discovers intended kind, controller is ready, custom resource reconciles and app serves expected traffic.

**Rollback boundary**

Keep existing working CRDs/controllers; avoid deleting them as a routine retry.

**Follow-up — Can bypassing dry-run create a resource for an absent CRD?**

No; API discovery/registration still matters.

**Prevent recurrence**

Validate CRD versions and bootstrap ordering in disposable clusters.

[Commands and interpretation](../cheatsheets/gitops.md#case-go404)

*References:* P0 · Original scenario · [sync options](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-options/) · [sync waves](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-waves/) · [application specification](https://argo-cd.readthedocs.io/en/stable/user-guide/application-specification/)

<a name="go405"></a>
### 9. Prune preview includes a shared namespace or persistent resource. What action follows?

**Situation and task**

Stop approval of deletion and identify exact objects, owners and recovery implications.

**Action**

Inspect tracking metadata, desired removal, project/cluster ownership and storage retention. Confirm whether another application uses the object and whether deletion is intended. Split shared resource ownership or apply approved prune safeguards. Do not delete data-bearing resources on the assumption Git can restore their content.

**Result to verify**

Preview has only authorized deletion candidates, retained resources remain available and app health checks pass.

**Rollback boundary**

Restore desired references and previous policy if unexpected prune proposals appear; coordinate recovery if deletion occurred.

**Follow-up — Does Git history restore a deleted PersistentVolume's contents?**

No; data recovery depends on storage lifecycle and backups.

**Prevent recurrence**

Separate shared resources, and require review of destructive changes.

[Commands and interpretation](../cheatsheets/gitops.md#case-go405)

*References:* P0 · Original scenario · [auto_sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/) · [resource_tracking](https://argo-cd.readthedocs.io/en/stable/user-guide/resource_tracking/) · [app_deletion](https://argo-cd.readthedocs.io/en/stable/user-guide/app_deletion/)

<a name="go406"></a>
### 10. Argo CD cannot generate manifests after a Helm chart dependency update. What next?

**Situation and task**

Capture repository-server generation error, exact chart/source revision and affected Applications.

**Action**

Compare chart lock/dependencies, current repo authentication, values, and renderer version. Render reviewed inputs privately in a disposable environment where possible and resolve the specific template or fetch error. Do not grant broad repo or cluster access to fix an unexamined rendering error.

**Result to verify**

Controller renders the intended revision, diff is expected and sync/health/user checks succeed.

**Rollback boundary**

Return to validated chart/version/values while dependencies are repaired.

**Follow-up — Does a private repository error prove Kubernetes RBAC failed?**

No; manifest generation and cluster apply are separate phases.

**Prevent recurrence**

Pin dependency versions, validate rendering in CI and protect credentials.

[Commands and interpretation](../cheatsheets/gitops.md#case-go406)

*References:* P0 · Original scenario · [helm](https://argo-cd.readthedocs.io/en/stable/user-guide/helm/) · [private repositories](https://argo-cd.readthedocs.io/en/stable/user-guide/private-repositories/) · [faq](https://argo-cd.readthedocs.io/en/stable/faq/)

**Tricky questions**

<a name="go502"></a>
### 11. Does automated sync automatically delete every absent object?

**Interview answer**

No. Prune behavior depends on configured sync policy, resource tracking and safeguards. By default automated pruning is separately enabled, and empty desired-state protections may apply. I inspect exact deletion candidates rather than treating absent resources as safe to erase. Shared infrastructure, data and resources with finalizers need ownership and recovery review.

**Follow-up — Can allowEmpty affect deletion protection?**

Yes; it relaxes a documented automated-prune protection when no desired resources remain.

*References:* P1 · Documentation-based · [auto_sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/) · [resource_tracking](https://argo-cd.readthedocs.io/en/stable/user-guide/resource_tracking/) · [sync options](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-options/)

<a name="topic-3"></a>
## 3. Targets, policies and privileged access

**Scenarios**

<a name="go407"></a>
### 12. An ApplicationSet unexpectedly generates applications in extra clusters. What next?

**Situation and task**

Freeze further unintended deployment and identify affected generated Application objects, targets and policy values.

**Action**

Inspect generator inputs, selectors, template destination and project restrictions. Establish whether Applications were just created or resources already synced. Correct the generator in Git and determine safe cleanup with owners, paying attention to cascading deletion policy.

**Result to verify**

Generated application list exactly matches approved clusters/namespaces and no unauthorized workloads remain.

**Rollback boundary**

Restore last reviewed generator configuration and suspend unauthorized target access if necessary; do not blindly delete active Apps.

**Follow-up — Can deleting an Application delete its managed resources?**

It can depending on finalizers/cascading deletion policy; inspect before action.

**Prevent recurrence**

Preview generator changes and enforce project destination limits.

[Commands and interpretation](../cheatsheets/gitops.md#case-go407)

*References:* P0 · Original scenario · [applicationset](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/) · [projects](https://argo-cd.readthedocs.io/en/stable/user-guide/projects/) · [rbac](https://argo-cd.readthedocs.io/en/stable/operator-manual/rbac/)

<a name="go408"></a>
### 13. An approved sync cannot start during an incident. What do you check?

**Situation and task**

Determine whether the request is blocked by sync window, project/role permissions, an ongoing operation or a controller failure.

**Action**

Inspect blocking status and policy, actual desired target revision and authorized emergency procedure. Resolve controller availability or apply approved time-limited exception only when needed. Do not bypass an intentionally denied authorization just because there is an operational incident.

**Result to verify**

Trusted approved revision deploys, health and critical transaction are verified, and temporary exception is removed.

**Rollback boundary**

Restore prior sync protections after emergency action or revert unsafe policy change.

**Follow-up — Does a sync window automatically reject every manual sync?**

It depends on the window configuration; inspect applicable policy.

**Prevent recurrence**

Document tested emergency access paths and monitor controller and repo health.

[Commands and interpretation](../cheatsheets/gitops.md#case-go408)

*References:* P0 · Original scenario · [sync_windows](https://argo-cd.readthedocs.io/en/stable/user-guide/sync_windows/) · [auto_sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/) · [projects](https://argo-cd.readthedocs.io/en/stable/user-guide/projects/)

**Tricky questions**

<a name="go503"></a>
### 14. Does a GitOps controller need CI's cloud or cluster credentials?

**Interview answer**

Not necessarily. A CI pipeline can produce an approved artifact and update desired Git state without direct cluster deployment access. The GitOps controller has its own scoped repository and destination permissions. I separate trust boundaries and verify source revision and artifact provenance. A privileged CI job is not required just to notify a controller that Git changed.

**Follow-up — Can the controller's credentials be shared freely with application jobs?**

No; grant each identity only the access it needs.

*References:* P1 · Documentation-based · [auto_sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/) · [projects](https://argo-cd.readthedocs.io/en/stable/user-guide/projects/) · [private repositories](https://argo-cd.readthedocs.io/en/stable/user-guide/private-repositories/)

## Labs

The synthetic fixture does not call an Argo CD server or Kubernetes cluster.

### Lab 1. Desired/live comparison and deletion candidates

```bash
python3 tools/check_gitops_reconciliation.py
```

Predict changes when desired and live image identifiers differ and when a resource is absent. Identify the tracked deletion candidate while preserving a shared untracked object. This is a simple model and not Argo CD's real diff, ownership or prune implementation.

### Lab 2. Sync versus real release evidence

Compare fictional sync success with health degradation, a missing smoke check or missing authorization. The fixture blocks the release on each missing condition. In a disposable authorized cluster, independently test actual sync, self-heal and safe deletion behavior with reviewed manifests; no live controller was used here.

[Home](../README.md) · [Concepts](gitops.md) · [Scenarios and tricky](gitops-scenarios-and-tricky.md) · [Debug](../cheatsheets/gitops.md)
