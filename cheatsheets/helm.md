# Helm · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/helm.md) · [Scenarios](../interview-questions/helm-scenarios-and-tricky.md) · [Safety guide](README.md)

Run only authorized release reads using an explicitly selected cluster context and namespace. Rendered values, release records and manifests may contain Secrets. Inspect privately and avoid posting sensitive output. Upgrades, rollbacks, uninstall and data operations require verified compatibility and authorization.

## Find the symptom

- [An upgrade times out. Where do you start?](#case-hm401)
- [A release is stuck in pending-upgrade. How do you recover?](#case-hm402)
- [A rendered chart fails installation with an ownership metadata error. What do you do?](#case-hm403)
- [A previously working chart now deploys Pods with ImagePullBackOff. How do you investigate?](#case-hm404)
- [A chart upgrade causes CrashLoopBackOff. What do you do?](#case-hm405)
- [An upgrade's database migration hook failed. What next?](#case-hm406)
- [A release suddenly uses unexpected old configuration after upgrade. What do you check?](#case-hm407)
- [A Helm template works locally but Kubernetes rejects the deployment. How do you troubleshoot?](#case-hm408)
- [A chart upgrade includes a new CRD schema but old CRD remains installed. What do you do?](#case-hm409)
- [An OCI chart download or dependency build fails in CI. What do you inspect?](#case-hm410)
- [A GitOps controller repeatedly reverses your manual Helm change. What next?](#case-hm411)
- [A Helm 4 upgrade reports a server-side apply field conflict. What next?](#case-hm412)
- [A failed install leaves resources behind. How do you clean up?](#case-hm413)

## Case HM401

[HM401 · An upgrade times out. Where do you start?](../interview-questions/helm-scenarios-and-tricky.md#hm401)

**Scope** — Confirm context, namespace, release, revision, timeline, user impact and whether the original operation is still active.

**P · Read approved release state**

```bash
helm status api -n demo
helm history api -n demo
```

Inspect authorized kubectl events, Pod descriptions and hook logs after verifying cluster context and namespace.

**Interpret** — A readiness failure, pending scheduler issue and failed hook imply different corrective actions.

**Mitigate · C** — I’d inspect release status, failed hooks, workload events and readiness. If a new probe path is wrong, I’d correct the chart values and test the rendered change.

**Rollback** — I’d return to a compatible prior revision after validating hook and schema effects. I’d avoid repeated upgrades over an active operation.

**Verify** — I’d confirm the intended revision, ready workloads and a successful application transaction. I’d add a chart smoke test.

**Prevent** — Use explicit version-appropriate wait and timeout settings, tested values and probe checks.

[helm_upgrade](https://helm.sh/docs/helm/helm_upgrade/) · [helm_status](https://helm.sh/docs/helm/helm_status/) · [helm_history](https://helm.sh/docs/helm/helm_history/) · [charts_hooks](https://helm.sh/docs/topics/charts_hooks/) · [configure liveness readiness startup probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)

## Case HM402

[HM402 · A release is stuck in pending-upgrade. How do you recover?](../interview-questions/helm-scenarios-and-tricky.md#hm402)

**Scope** — Pause parallel deployments; check exact release and whether CI or a controller is still running.

**R/P · Evidence and commands** — helm status; helm history; CI/controller job status; sanitized hook and workload condition logs.

**Interpret** — A pending revision plus active writer requires waiting or escalation, not concurrent upgrade.

**Mitigate · C** — Inspect status/history, pipeline job and workload/hook progress. If the writer is still active, wait or follow its authorized stop procedure. If proven safely interrupted, assess recorded revision and live resource state; use documented compatible recovery rather than editing release storage.

**Rollback** — Select a known compatible revision or controlled forward fix; avoid deletion of Helm release Secrets to bypass pending status.

**Verify** — A single authorized operation completes, history shows intended deployed revision and service checks pass.

**Prevent** — Serialize per cluster/namespace/release and handle interrupted operations explicitly.

[helm_status](https://helm.sh/docs/helm/helm_status/) · [helm_history](https://helm.sh/docs/helm/helm_history/) · [helm_upgrade](https://helm.sh/docs/helm/helm_upgrade/) · [helm_rollback](https://helm.sh/docs/helm/helm_rollback/)

## Case HM403

[HM403 · A rendered chart fails installation with an ownership metadata error. What do you do?](../interview-questions/helm-scenarios-and-tricky.md#hm403)

**Scope** — Stop install changes and identify the existing object and intended release.

**R/P · Evidence and commands** — Helm error, kubectl object metadata and owning release history privately.

**Interpret** — Namespace isolation does not resolve conflicts with cluster-scoped resources.

**Mitigate · C** — Inspect owner labels/annotations, namespace, resource scope and the controller or release that currently manages it. Decide with owners whether to reuse the object, use a distinct name or perform a documented ownership migration.

**Rollback** — Keep current owner and object unchanged if ownership is uncertain; revert an unapproved ownership transfer.

**Verify** — New release uses the intended object without breaking other releases; owners and deletion policy are explicit.

**Prevent** — Set stable chart naming and review existing shared cluster resources before installation.

[helm_install](https://helm.sh/docs/helm/helm_install/) · [helm_upgrade](https://helm.sh/docs/helm/helm_upgrade/) · [namespaces](https://kubernetes.io/docs/concepts/overview/working-with-objects/namespaces/) · [labels](https://helm.sh/docs/chart_best_practices/labels/)

## Case HM404

[HM404 · A previously working chart now deploys Pods with ImagePullBackOff. How do you investigate?](../interview-questions/helm-scenarios-and-tricky.md#hm404)

**Scope** — Identify affected Deployment, image reference and actual Pod events.

**R/P · Evidence and commands** — helm get manifest/values, Pod events and approved registry checks.

**Interpret** — ImagePullBackOff indicates image retrieval failure; use exact event details.

**Mitigate · C** — Compare rendered image registry, repository, tag or digest with previous revision; check permitted registry authentication, network and image existence. Distinguish unauthorized registry access from missing image or incompatible platform.

**Rollback** — Roll back to a verified existing image or correct chart values through approved release procedure.

**Verify** — Pods pull intended image digest, become ready and pass a representative transaction.

**Prevent** — Pin image identity and validate registry access in controlled deployment checks.

[helm_get_manifest](https://helm.sh/docs/helm/helm_get_manifest/) · [helm_get_values](https://helm.sh/docs/helm/helm_get_values/) · [debug application](https://kubernetes.io/docs/tasks/debug/debug-application/)

## Case HM405

[HM405 · A chart upgrade causes CrashLoopBackOff. What do you do?](../interview-questions/helm-scenarios-and-tricky.md#hm405)

**Scope** — Pause additional rollout and identify whether old or new Pods serve traffic.

**R/P · Evidence and commands** — helm history/get manifest; kubectl describe and logs --previous on designated Pod.

**Interpret** — CrashLoopBackOff is restart backoff, not an independent root cause.

**Mitigate · C** — Inspect current and previous container logs, events, startup configuration, mounted dependencies and resource/health settings. Compare against previous chart manifest. Repair the evidenced application or values issue rather than repeatedly restarting Pods.

**Rollback** — Use a compatible prior chart and image only if data and hooks permit.

**Verify** — New or recovered Pods remain ready, restart rates stabilize and user requests succeed.

**Prevent** — Test environment values, required dependencies and startup behavior before promotion.

[deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [debug application](https://kubernetes.io/docs/tasks/debug/debug-application/) · [helm_get_manifest](https://helm.sh/docs/helm/helm_get_manifest/) · [configure liveness readiness startup probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)

## Case HM406

[HM406 · An upgrade's database migration hook failed. What next?](../interview-questions/helm-scenarios-and-tricky.md#hm406)

**Scope** — Treat as potential partial data mutation; stop retries and involve the database owner.

**R/P · Evidence and commands** — helm get hooks; approved Job logs and migration ledger.

**Interpret** — A failed Job may still have committed database changes.

**Mitigate · C** — Inspect hook job status, logs and migration ledger. Determine whether writes committed and whether old or new application versions remain compatible. Choose a safe retry only if idempotence and actual state are understood.

**Rollback** — Do not assume Helm rollback undoes migration; use compatible forward fix or authorized data recovery.

**Verify** — Migration ledger, data integrity, application version and critical transactions are consistent.

**Prevent** — Use tested expand-and-contract migration, hook idempotence and explicit recovery runbook.

[charts_hooks](https://helm.sh/docs/topics/charts_hooks/) · [helm_rollback](https://helm.sh/docs/helm/helm_rollback/) · [helm_upgrade](https://helm.sh/docs/helm/helm_upgrade/)

## Case HM407

[HM407 · A release suddenly uses unexpected old configuration after upgrade. What do you check?](../interview-questions/helm-scenarios-and-tricky.md#hm407)

**Scope** — Record intended chart version and values files, observed release revision and affected settings.

**R/P · Evidence and commands** — helm get values --all, helm get manifest, reviewed values files and upgrade arguments.

**Interpret** — Old rendered settings can result from prior overrides rather than a Helm defect.

**Mitigate · C** — Inspect last release values and command flags such as reuse-values or reset-values. Compare new chart defaults, override ordering and rendered manifest; check if a controller changed live fields afterwards.

**Rollback** — Restore approved compatible values and revision, avoiding blind reset of important production settings.

**Verify** — Effective values, rendered manifest, live workload and service behavior match the approved change.

**Prevent** — Use explicit inputs, reviewed values merge strategy and reproducible rendering in CI.

[helm_upgrade](https://helm.sh/docs/helm/helm_upgrade/) · [helm_get_values](https://helm.sh/docs/helm/helm_get_values/) · [values_files](https://helm.sh/docs/chart_template_guide/values_files/) · [helm_get_manifest](https://helm.sh/docs/helm/helm_get_manifest/)

## Case HM408

[HM408 · A Helm template works locally but Kubernetes rejects the deployment. How do you troubleshoot?](../interview-questions/helm-scenarios-and-tricky.md#hm408)

**Scope** — Identify exact API rejection and target cluster context, version and resource kind.

**R/P · Evidence and commands** — Sanitized Kubernetes rejection, chart render, API versions and authorized server-side validation.

**Interpret** — Invalid API version, denial and SSA conflict each need a specific fix.

**Mitigate · C** — Compare API version support, CRD availability, namespace/object ownership, admission policy, RBAC and field conflicts. Reproduce with authorized server-side dry-run or API validation, taking care of secret output. Fix the chart or coordinate policy requirements.

**Rollback** — Avoid disabling admission or widening access to bypass checks; revert unapproved manifest changes.

**Verify** — Authorized preflight and controlled deployment pass; actual resource behavior is then verified.

**Prevent** — Validate representative cluster versions and policies before promotion.

[helm_template](https://helm.sh/docs/helm/helm_template/) · [helm_lint](https://helm.sh/docs/helm/helm_lint/) · [server side apply](https://kubernetes.io/docs/reference/using-api/server-side-apply/) · [rbac](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) · [custom_resource_definitions](https://helm.sh/docs/chart_best_practices/custom_resource_definitions/)

## Case HM409

[HM409 · A chart upgrade includes a new CRD schema but old CRD remains installed. What do you do?](../interview-questions/helm-scenarios-and-tricky.md#hm409)

**Scope** — Identify CRD owner, current schema versions and affected custom resources/controller versions.

**R/P · Evidence and commands** — kubectl get crd using approved read identity, chart's CRD files and controller readiness.

**Interpret** — Helm crds directory installation does not automatically upgrade existing CRDs.

**Mitigate · C** — Read chart and operator upgrade procedure. Compare supported stored and served versions, back up relevant data and plan the separate CRD migration. Ensure conversion/controller readiness before moving workloads.

**Rollback** — Do not delete the CRD or assume rollback will downgrade it; follow the compatible CRD recovery plan.

**Verify** — CRD serves intended versions, existing custom resources remain valid and controllers reconcile.

**Prevent** — Manage shared CRDs with explicit ownership and version migration ordering.

[custom_resource_definitions](https://helm.sh/docs/chart_best_practices/custom_resource_definitions/) · [custom resource definitions](https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/)

## Case HM410

[HM410 · An OCI chart download or dependency build fails in CI. What do you inspect?](../interview-questions/helm-scenarios-and-tricky.md#hm410)

**Scope** — Record chart URI/version or digest, Helm version, runner identity and exact error.

**R/P · Evidence and commands** — helm version, sanitized registry error, Chart.lock, approved artifact metadata.

**Interpret** — Authentication error differs from unavailable digest or dependency version.

**Mitigate · C** — Check registry authentication, access, naming, version/digest existence, certificates and network. Verify dependency lock and OCI configuration; Helm 4 registry login uses a registry domain only. Avoid replacing a missing artifact with an unreviewed version.

**Rollback** — Use previous verified chart artifact if compatible and approved; do not disable TLS security checks.

**Verify** — CI fetches exactly the expected chart and dependencies and produces a verified package.

**Prevent** — Pin trusted chart artifacts, monitor registry access and protect short-lived credentials.

[registries](https://helm.sh/docs/topics/registries/) · [helm_dependency_build](https://helm.sh/docs/helm/helm_dependency_build/) · [helm_dependency_update](https://helm.sh/docs/helm/helm_dependency_update/) · [overview](https://helm.sh/docs/overview/)

## Case HM411

[HM411 · A GitOps controller repeatedly reverses your manual Helm change. What next?](../interview-questions/helm-scenarios-and-tricky.md#hm411)

**Scope** — Pause manual mutations and identify the authoritative controller and desired source.

**R/P · Evidence and commands** — GitOps controller status, approved Git revision and live object ownership.

**Interpret** — Repeated reversion suggests competing desired-state owners rather than release inactivity.

**Mitigate · C** — Inspect reconciliation status, approved repository revision and actual resource ownership. Determine the intended change and update the declarative source through its normal review workflow instead of fighting reconciliation.

**Rollback** — Revert unapproved manual changes, restore desired source if needed and only suspend reconciliation through authorized incident procedure.

**Verify** — Controller converges to approved revision; workload health and drift checks pass.

**Prevent** — Document source of truth and ban competing release writers unless coordinated.

[helm](https://argo-cd.readthedocs.io/en/stable/user-guide/helm/) · [helmreleases](https://fluxcd.io/flux/components/helm/helmreleases/) · [helm_upgrade](https://helm.sh/docs/helm/helm_upgrade/)

## Case HM412

[HM412 · A Helm 4 upgrade reports a server-side apply field conflict. What next?](../interview-questions/helm-scenarios-and-tricky.md#hm412)

**Scope** — Identify release apply method, conflicting object and exact field manager.

**R/P · Evidence and commands** — Kubernetes conflict diagnostic, managedFields and Helm release metadata privately.

**Interpret** — A field conflict is evidence of ownership disagreement, not a general API outage.

**Mitigate · C** — Inspect managedFields and chart manifest, identify the controller that legitimately owns the field and decide whether chart should omit it or ownership should be deliberately transferred. Preserve external automation behavior.

**Rollback** — Don't force conflicts blindly; revert the change or keep prior compatible apply strategy after authorized review.

**Verify** — Correct field ownership and deployment health are verified without breaking the other controller.

**Prevent** — Define chart ownership boundaries and test Helm 4 migration in non-production.

[overview](https://helm.sh/docs/overview/) · [server side apply](https://kubernetes.io/docs/reference/using-api/server-side-apply/) · [helm_upgrade](https://helm.sh/docs/helm/helm_upgrade/)

## Case HM413

[HM413 · A failed install leaves resources behind. How do you clean up?](../interview-questions/helm-scenarios-and-tricky.md#hm413)

**Scope** — Assess release status, exactly which resources exist and who owns them.

**R/P · Evidence and commands** — helm status/history/get manifest/get hooks and approved namespace/cluster inventory.

**Interpret** — A resource being present after failure does not prove it belongs solely to that release.

**Mitigate · C** — Inspect release history, manifests, hooks and external changes. Identify retained or separately managed objects, including CRDs, persistent data and hook resources. Follow approved cleanup or rollback for only resources confirmed to belong to that failed attempt.

**Rollback** — Preserve shared resources and data; do not bulk delete by namespace or labels alone.

**Verify** — Intended installation or cleanup complete, retained data protected and other releases remain healthy.

**Prevent** — Document hook deletion policies, persistent-resource handling and controlled failed-install cleanup.

[helm_install](https://helm.sh/docs/helm/helm_install/) · [helm_uninstall](https://helm.sh/docs/helm/helm_uninstall/) · [charts_hooks](https://helm.sh/docs/topics/charts_hooks/) · [custom_resource_definitions](https://helm.sh/docs/chart_best_practices/custom_resource_definitions/)
