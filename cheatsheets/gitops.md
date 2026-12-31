# GitOps and Argo CD · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/gitops.md) · [Scenarios](../interview-questions/gitops-scenarios-and-tricky.md) · [Safety guide](README.md)

Inspect only authorized Argo CD Applications and Kubernetes target context. Sync, prune, Application deletion and emergency policy changes mutate state and require approved scope. Do not dump manifests containing Secrets. Distinguish tracked deletion candidates and data-bearing/shared resources before any pruning.

## First evidence (approved lab Application)

Confirm the current Argo CD server, project, destination cluster and namespace. For a designated non-production Application named `demo`, inspect state without initiating sync. Inspect diffs privately because rendered fields can contain sensitive data.

```bash
argocd app get demo
argocd app history demo
argocd app diff demo
```

Then inspect affected workload objects in the approved cluster context. Only an authorized reviewed change should modify desired configuration or sync policy.

## Find the symptom

- [A hotfix keeps disappearing. What next?](#case-go401)
- [Argo CD shows Synced but the service is unavailable. What do you do?](#case-go402)
- [An application stays OutOfSync because replicas keep changing. What next?](#case-go403)
- [A new sync is blocked because a custom resource type is unknown. What do you check?](#case-go404)
- [Prune preview includes a shared namespace or persistent resource. What action follows?](#case-go405)
- [Argo CD cannot generate manifests after a Helm chart dependency update. What next?](#case-go406)
- [An ApplicationSet unexpectedly generates applications in extra clusters. What next?](#case-go407)
- [An approved sync cannot start during an incident. What do you check?](#case-go408)

## Case GO401

[GO401 · A hotfix keeps disappearing. What next?](../interview-questions/gitops-scenarios-and-tricky.md#go401)

**Scope** — Confirm affected user behavior, actual live change and the application owning the resource.

**R/P · Evidence and commands** — Inspect Argo CD Application source/revision, sync operation, rendered diff and owning resource metadata.

**Interpret** — If changes disappear at reconciliation times and desired source is unchanged, drift correction likely explains it.

**Mitigate · C** — Inspect application history and reconciliation events, compare rendered source with live settings and identify whether a parent Application or ApplicationSet controls it. Coordinate an authorized temporary exception if required and correct source of truth in Git.

**Rollback** — Revert faulty Git change and restore any temporarily changed sync policy once recovery is safe.

**Verify** — Confirm intended revision stays healthy through another reconciliation and test affected user path.

**Prevent** — Document emergency changes and ensure durable fix reaches Git.

[auto_sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/) · [application specification](https://argo-cd.readthedocs.io/en/stable/user-guide/application-specification/) · [applicationset](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/)

## Case GO402

[GO402 · Argo CD shows Synced but the service is unavailable. What do you do?](../interview-questions/gitops-scenarios-and-tricky.md#go402)

**Scope** — Check affected request path and exact application revision without assuming sync status proves service health.

**R/P · Evidence and commands** — Read application health tree, Kubernetes conditions, endpoints and approved user-facing health probe.

**Interpret** — Synced constrains desired-spec comparison; it does not establish workload functionality.

**Mitigate · C** — Inspect resource health, Deployment readiness, Pod events, Service endpoints, relevant logs and actual traffic path. Identify configuration or dependency failure while desired and live specs agree. Correct the reviewed source and verify real behavior.

**Rollback** — Revert to compatible previous desired configuration/artifact if needed and ensure data compatibility.

**Verify** — Application is healthy, target workload is ready, critical user request succeeds and telemetry recovers.

**Prevent** — Gate releases on runtime signals, not status color alone.

[health](https://argo-cd.readthedocs.io/en/stable/operator-manual/health/) · [application specification](https://argo-cd.readthedocs.io/en/stable/user-guide/application-specification/)

## Case GO403

[GO403 · An application stays OutOfSync because replicas keep changing. What next?](../interview-questions/gitops-scenarios-and-tricky.md#go403)

**Scope** — Compare differing field, owning controller, target revision and actual workload health.

**R/P · Evidence and commands** — Inspect rendered vs live field, managedFields and scaling controller events.

**Interpret** — Expected controller mutation differs from unauthorized drift; verify owner before ignoring.

**Mitigate · C** — Check whether an HPA or operator legitimately adjusts replicas. If GitOps and scaling controller are competing, agree on field ownership and configure a narrowly scoped ignore rule or remove inappropriate declaration. Verify desired reconciliation still detects unrelated drift.

**Rollback** — Restore previous diff/sync rules if genuine changes become invisible or autoscaling fails.

**Verify** — Expected replica updates no longer cause unwanted correction while unrelated drift is detected and service healthy.

**Prevent** — Document field ownership and include negative drift test.

[diffing](https://argo-cd.readthedocs.io/en/stable/user-guide/diffing/) · [sync options](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-options/)

## Case GO404

[GO404 · A new sync is blocked because a custom resource type is unknown. What do you check?](../interview-questions/gitops-scenarios-and-tricky.md#go404)

**Scope** — Identify failing API kind/version, target cluster and intended CRD owner.

**R/P · Evidence and commands** — Review sync error, API kind/version, approved CRD and controller status.

**Interpret** — Missing type is distinct from validation schema failure or operator readiness.

**Mitigate · C** — Check rendered resource, API discovery, CRD installation and controller readiness. Separate shared CRD lifecycle from app resource sync; order prerequisites appropriately. Use only scoped documented dry-run options where exact missing CRD behavior justifies them.

**Rollback** — Keep existing working CRDs/controllers; avoid deleting them as a routine retry.

**Verify** — API discovers intended kind, controller is ready, custom resource reconciles and app serves expected traffic.

**Prevent** — Validate CRD versions and bootstrap ordering in disposable clusters.

[sync options](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-options/) · [sync waves](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-waves/) · [application specification](https://argo-cd.readthedocs.io/en/stable/user-guide/application-specification/)

## Case GO405

[GO405 · Prune preview includes a shared namespace or persistent resource. What action follows?](../interview-questions/gitops-scenarios-and-tricky.md#go405)

**Scope** — Stop approval of deletion and identify exact objects, owners and recovery implications.

**R/P · Evidence and commands** — Review exact sync diff/deletion candidate, resource tracking and persistent storage ownership.

**Interpret** — A resource's disappearance from Git does not itself establish permission to delete shared data.

**Mitigate · C** — Inspect tracking metadata, desired removal, project/cluster ownership and storage retention. Confirm whether another application uses the object and whether deletion is intended. Split shared resource ownership or apply approved prune safeguards. Do not delete data-bearing resources on the assumption Git can restore their content.

**Rollback** — Restore desired references and previous policy if unexpected prune proposals appear; coordinate recovery if deletion occurred.

**Verify** — Preview has only authorized deletion candidates, retained resources remain available and app health checks pass.

**Prevent** — Separate shared resources, and require review of destructive changes.

[auto_sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/) · [resource_tracking](https://argo-cd.readthedocs.io/en/stable/user-guide/resource_tracking/) · [app_deletion](https://argo-cd.readthedocs.io/en/stable/user-guide/app_deletion/)

## Case GO406

[GO406 · Argo CD cannot generate manifests after a Helm chart dependency update. What next?](../interview-questions/gitops-scenarios-and-tricky.md#go406)

**Scope** — Capture repository-server generation error, exact chart/source revision and affected Applications.

**R/P · Evidence and commands** — Inspect sanitized source error, chart metadata, repo connection and values provenance.

**Interpret** — Distinguish repository fetch from templating syntax and API apply failure.

**Mitigate · C** — Compare chart lock/dependencies, current repo authentication, values, and renderer version. Render reviewed inputs privately in a disposable environment where possible and resolve the specific template or fetch error. Do not grant broad repo or cluster access to fix an unexamined rendering error.

**Rollback** — Return to validated chart/version/values while dependencies are repaired.

**Verify** — Controller renders the intended revision, diff is expected and sync/health/user checks succeed.

**Prevent** — Pin dependency versions, validate rendering in CI and protect credentials.

[helm](https://argo-cd.readthedocs.io/en/stable/user-guide/helm/) · [private repositories](https://argo-cd.readthedocs.io/en/stable/user-guide/private-repositories/) · [faq](https://argo-cd.readthedocs.io/en/stable/faq/)

## Case GO407

[GO407 · An ApplicationSet unexpectedly generates applications in extra clusters. What next?](../interview-questions/gitops-scenarios-and-tricky.md#go407)

**Scope** — Freeze further unintended deployment and identify affected generated Application objects, targets and policy values.

**R/P · Evidence and commands** — Review generated Application list, generator selector, destination, finalizers and sync history.

**Interpret** — Generation scope and sync target permissions are distinct safeguards.

**Mitigate · C** — Inspect generator inputs, selectors, template destination and project restrictions. Establish whether Applications were just created or resources already synced. Correct the generator in Git and determine safe cleanup with owners, paying attention to cascading deletion policy.

**Rollback** — Restore last reviewed generator configuration and suspend unauthorized target access if necessary; do not blindly delete active Apps.

**Verify** — Generated application list exactly matches approved clusters/namespaces and no unauthorized workloads remain.

**Prevent** — Preview generator changes and enforce project destination limits.

[applicationset](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/) · [projects](https://argo-cd.readthedocs.io/en/stable/user-guide/projects/) · [rbac](https://argo-cd.readthedocs.io/en/stable/operator-manual/rbac/)

## Case GO408

[GO408 · An approved sync cannot start during an incident. What do you check?](../interview-questions/gitops-scenarios-and-tricky.md#go408)

**Scope** — Determine whether the request is blocked by sync window, project/role permissions, an ongoing operation or a controller failure.

**R/P · Evidence and commands** — Read app status, operation history, project sync windows and scoped RBAC outcome.

**Interpret** — Distinguish policy denial, scheduling restriction and controller availability.

**Mitigate · C** — Inspect blocking status and policy, actual desired target revision and authorized emergency procedure. Resolve controller availability or apply approved time-limited exception only when needed. Do not bypass an intentionally denied authorization just because there is an operational incident.

**Rollback** — Restore prior sync protections after emergency action or revert unsafe policy change.

**Verify** — Trusted approved revision deploys, health and critical transaction are verified, and temporary exception is removed.

**Prevent** — Document tested emergency access paths and monitor controller and repo health.

[sync_windows](https://argo-cd.readthedocs.io/en/stable/user-guide/sync_windows/) · [auto_sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/) · [projects](https://argo-cd.readthedocs.io/en/stable/user-guide/projects/)
