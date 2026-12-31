# Deployment strategies · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/system-design-deployments.md) · [Scenarios](../interview-questions/system-design-deployments-scenarios-and-tricky.md) · [Safety guide](README.md)

Commands are read-only with required approved Kubernetes context/namespace/deployment identifiers, or local synthetic arithmetic/checklists. Verify the intended live context and authorized resource identity before read-only use. These examples never change rollout, traffic weights, deployments, databases, feature flags or cloud resources. Any actual mitigation requires approved change control, compatibility checks and verified rollback. Shadow traffic can expose sensitive data and trigger writes; use only appropriate approved isolated and protected test paths.

## Find the symptom

- [A canary doubles failures only for one route. What next?](#case-dp401)
- [A rolling update stays pending because there is no room for new pods. What next?](#case-dp402)
- [New pods become Ready but customer requests fail. What next?](#case-dp403)
- [Blue-green switch causes active sessions to disconnect. What next?](#case-dp404)
- [A canary receives far less traffic than the configured weight. What next?](#case-dp405)
- [A canary's metrics dashboard stops updating during promotion. What next?](#case-dp406)
- [A schema migration succeeds but the application release fails. What now?](#case-dp407)
- [Shadow traffic unexpectedly creates duplicate transactions. What next?](#case-dp408)
- [Rollback is triggered but the stable version cannot handle the restored traffic. What next?](#case-dp409)
- [A microservice rollout breaks older consumers. What next?](#case-dp410)

## Case DP401

[DP401 · A canary doubles failures only for one route. What next?](../interview-questions/system-design-deployments-scenarios-and-tricky.md#dp401)

**Scope** — Candidate error rate rises on quote submission, while global dashboard appears green.

**R/P · Evidence and commands** —

```bash
python3 -c 'stable=2/1000; candidate=4/1000; print("relative change:",candidate/stable,"absolute points:",(candidate-stable)*100)'
```

**Interpret** — Synthetic data: 2x relative increase, +0.2 percentage points. Sample size and threshold matter.

**Mitigate · C** — Stop promotion if authorized, compare same route and comparable cohort between stable and candidate, and examine a representative failed trace and deployment change. Confirm whether request count, latency, dependency or data differences account for regression. If candidate is responsible, remove exposure using approved routing rollback and verify stable capacity.

**Rollback** — Restore prior safe traffic weights after confirming old version and shared data compatibility. If incompatible, coordinate forward recovery.

**Verify** — Affected route error and correctness recover, candidate exposure stops and the stable version handles load.

**Prevent** — Route-level canary gate, representative traffic and compatibility tests.

[canarying releases](https://sre.google/workbook/canarying-releases/) · [analysis](https://argo-rollouts.readthedocs.io/en/stable/features/analysis/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

## Case DP402

[DP402 · A rolling update stays pending because there is no room for new pods. What next?](../interview-questions/system-design-deployments-scenarios-and-tricky.md#dp402)

**Scope** — New replica cannot schedule; stable workload remains ready so progress stalls.

**R/P · Evidence and commands** —

```bash
kubectl --context "${KUBE_CONTEXT:?approved context}" -n "${NAMESPACE:?approved namespace}" get deployment "${DEPLOYMENT:?approved deployment}" -o wide
```

**Interpret** — Read-only; inspect associated ReplicaSet/pod events separately. Not run against a cluster.

**Mitigate · C** — Inspect rollout conditions and pending pod events in approved context, then check requests, quota, node placement and surge headroom. Verify stable availability before considering any adjustment. Choose an authorized capacity increase or revised rollout plan if justified; do not lower resource requests merely to force placement.

**Rollback** — Restore previous pod template or approved strategy if candidate is not viable; keep stable capacity.

**Verify** — New replicas become ready without reducing availability below allowed minimum; no ongoing pending events or saturation.

**Prevent** — Capacity calculation, realistic requests and preflight validation of rollout constraints.

[deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [application](https://docs.aws.amazon.com/eks/latest/best-practices/application.html) · [liveness readiness startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)

## Case DP403

[DP403 · New pods become Ready but customer requests fail. What next?](../interview-questions/system-design-deployments-scenarios-and-tricky.md#dp403)

**Scope** — A candidate readiness endpoint passes, but application-level requests fail.

**R/P · Evidence and commands** —

```bash
kubectl --context "${KUBE_CONTEXT:?approved context}" -n "${NAMESPACE:?approved namespace}" rollout status deployment/"${DEPLOYMENT:?approved deployment}" --timeout=20s
```

**Interpret** — Read-only/watch with bounded timeout. Rollout status does not prove business health.

**Mitigate · C** — Check route and version-specific errors, representative business transactions, dependency/config compatibility and probe definition. A shallow readiness check may not prove real functionality. Pause promotion and use an approved recovery path if user guardrails fail. Improve readiness where appropriate without making all replicas fail on a shared nonessential dependency.

**Rollback** — Undo compatible candidate change or traffic exposure if authorized; ensure stable service remains available.

**Verify** — Real customer-like synthetic journey recovers; readiness and error/latency metrics align with expected behavior.

**Prevent** — Appropriate probe and separate business smoke checks with route-specific analysis.

[liveness readiness startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/) · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)

## Case DP404

[DP404 · Blue-green switch causes active sessions to disconnect. What next?](../interview-questions/system-design-deployments-scenarios-and-tricky.md#dp404)

**Scope** — New connections work after cutover, but in-flight operations and logged-in users are interrupted.

**R/P · Evidence and commands** — Inspect per-version connection counts; session store compatibility; deregistration delay; shutdown timeline

**Interpret** — Print-only checklist, not a traffic operation.

**Mitigate · C** — Inspect session store and version compatibility, target deregistration timing, active connection behavior and application shutdown logs. Determine whether session state is local or shared and whether the previous environment is still available. Use approved recovery routing if it can preserve user state; otherwise coordinate the safest forward mitigation and communicate impact.

**Rollback** — Restore compatible prior routing if stable capacity and session state can support it; avoid conflicting state changes.

**Verify** — New and existing representative sessions work according to contract; in-flight failures decline and state is consistent.

**Prevent** — Session compatibility tests, graceful termination and planned draining interval.

[bluegreen](https://argo-rollouts.readthedocs.io/en/stable/features/bluegreen/) · [edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html) · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/)

## Case DP405

[DP405 · A canary receives far less traffic than the configured weight. What next?](../interview-questions/system-design-deployments-scenarios-and-tricky.md#dp405)

**Scope** — Configured candidate share is 10%, but observed requests are only 2% over a short period.

**R/P · Evidence and commands** —

```bash
python3 -c 'candidate=20; total=1000; print("observed weight:",100*candidate/total,"percent")'
```

**Interpret** — Synthetic result: 2% observed. Compare with documented routing semantics and sample count.

**Mitigate · C** — Confirm measurement scope, total volume and route-level weights; inspect controller integration, active target groups and stickiness. Compare request versus connection counts and health of candidate backends. Do not promote based on insufficient observation. Fix approved routing only after identifying the cause and verify representative traffic.

**Rollback** — Restore last validated traffic configuration if correction sends unexpected user load to candidate.

**Verify** — Actual candidate request share is plausible for configuration, volume and routing behavior; guardrails have sufficient evidence.

**Prevent** — Weight verification, sample thresholds, traffic cohort and routing tests.

[traffic management](https://argo-rollouts.readthedocs.io/en/stable/features/traffic-management/) · [traffic splitting](https://gateway-api.sigs.k8s.io/guides/traffic-splitting/) · [rule action types](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/rule-action-types.html)

## Case DP406

[DP406 · A canary's metrics dashboard stops updating during promotion. What next?](../interview-questions/system-design-deployments-scenarios-and-tricky.md#dp406)

**Scope** — The candidate is serving limited traffic, but the analysis provider has missing data.

**R/P · Evidence and commands** — Check candidate and stable eligible request totals; query result state; provider readiness; analysis thresholds

**Interpret** — Local checklist only; never convert absent data to a passing result automatically.

**Mitigate · C** — Treat missing evidence as unknown, not success. Inspect candidate traffic, metric provider health, query filters, evaluation window and analysis conditions. Pause progression according to the approved rollout policy; if user risk is high, use compatible approved recovery. Validate analysis on synthetic metrics before resuming.

**Rollback** — Restore stable traffic if agreed abort conditions are met; preserve previous analysis configuration if applicable.

**Verify** — Independent business checks and metric collection are working; the analysis reports valid comparable samples before promotion.

**Prevent** — Explicit missing-data outcome, provider monitoring and independent synthetic health checks.

[analysis](https://argo-rollouts.readthedocs.io/en/stable/features/analysis/) · [canarying releases](https://sre.google/workbook/canarying-releases/) · [error budget policy](https://sre.google/workbook/error-budget-policy/)

## Case DP407

[DP407 · A schema migration succeeds but the application release fails. What now?](../interview-questions/system-design-deployments-scenarios-and-tricky.md#dp407)

**Scope** — New schema is deployed; candidate code crashes and stable release may not understand it.

**R/P · Evidence and commands** — Check schema phase; stable/candidate compatibility; transaction invariants; migration progress; owner-approved recovery

**Interpret** — No database command or real schema change.

**Mitigate · C** — Confirm exact deployed schema, application revisions, background jobs and writes. Involve database and application owners, check compatibility and pause further rollout. Avoid automatic schema rollback or destructive cleanup. If old version remains compatible, restore it; otherwise choose approved compatible forward fix or route isolation.

**Rollback** — Only restore a prior version when its reads/writes are proven compatible; any data recovery requires approved independent plan.

**Verify** — Representatives of required reads/writes and background tasks reconcile, service behavior recovers and migration state is documented.

**Prevent** — Expand-contract sequence, compatibility matrices, migration dry-run and recovery rehearsal.

[avoiding_downtime_in_migrations](https://docs.gitlab.com/development/database/avoiding_downtime_in_migrations/) · [canarying releases](https://sre.google/workbook/canarying-releases/) · [managing incidents](https://sre.google/sre-book/managing-incidents/)

## Case DP408

[DP408 · Shadow traffic unexpectedly creates duplicate transactions. What next?](../interview-questions/system-design-deployments-scenarios-and-tricky.md#dp408)

**Scope** — Mirrored requests reach candidate code that writes to a shared real datastore.

**R/P · Evidence and commands** — Identify shadow write path and affected operation keys; stop authorized exposure; reconcile via data owner

**Interpret** — Local checklist only. No traffic or data actions.

**Mitigate · C** — Treat duplicate side effects as integrity risk. Coordinate authorized stop of mirroring or isolation of candidate writes, involving service and data owners. Preserve necessary evidence and identify affected operation IDs and authoritative state. Do not automatically delete duplicate records. Validate any approved repair and inspect whether other side effects occurred.

**Rollback** — Keep mirrored requests disabled or isolated until write behavior is proven safe; reconciliation only with owner authorization.

**Verify** — No new duplicate effects; affected records reconciled against expected business invariants; candidate test is isolated.

**Prevent** — Read-only/synthetic shadow workloads, isolated dependencies or explicit side-effect prevention and tests.

[mirroring](https://istio.io/latest/docs/tasks/traffic-management/mirroring/) · [managing incidents](https://sre.google/sre-book/managing-incidents/) · [canarying releases](https://sre.google/workbook/canarying-releases/)

## Case DP409

[DP409 · Rollback is triggered but the stable version cannot handle the restored traffic. What next?](../interview-questions/system-design-deployments-scenarios-and-tricky.md#dp409)

**Scope** — Stable replicas were scaled down; candidate fails and traffic needs to return.

**R/P · Evidence and commands** —

```bash
python3 -c 'demand=800; stable_ready=5; safe_per_replica=120; print("headroom:",stable_ready*safe_per_replica-demand)'
```

**Interpret** — Synthetic -200 requests/s headroom; illustrative linear capacity model, not a measured environment.

**Mitigate · C** — Assess stable ready capacity, application and dependency headroom, and current user errors. Coordinate restoration of sufficient stable capacity before or alongside safe traffic return, using authorized demand relief if needed. Avoid routing all traffic to underprovisioned backends or assuming an old image alone ensures recovery.

**Rollback** — Adjust approved weights back to last safer balance if stable saturates; choose alternative mitigation if candidate is unsafe.

**Verify** — Stable capacity supports actual demand, error/latency recover and candidate exposure is at approved safe state.

**Prevent** — Retain rollback capacity, explicitly plan scale-up latency and test recovery under load.

[bluegreen](https://argo-rollouts.readthedocs.io/en/stable/features/bluegreen/) · [canary](https://argo-rollouts.readthedocs.io/en/stable/features/canary/) · [canarying releases](https://sre.google/workbook/canarying-releases/) · [application](https://docs.aws.amazon.com/eks/latest/best-practices/application.html)

## Case DP410

[DP410 · A microservice rollout breaks older consumers. What next?](../interview-questions/system-design-deployments-scenarios-and-tricky.md#dp410)

**Scope** — Producer version introduces an incompatible field or response and old consumers fail.

**R/P · Evidence and commands** — Check producer revision; old/new consumer contracts; delayed messages; compatibility and business recovery

**Interpret** — Read-only plan; actual rollback/adapter changes need approval.

**Mitigate · C** — Identify which consumers and message/API versions are affected, including asynchronous and delayed work. Compare actual contracts and compatibility requirements. Pause expansion; use an approved compatible producer rollback if data allows, or add an adapter/forward fix. Verify old and new consumers rather than only the updated service.

**Rollback** — Restore compatible contract or route while preserving data; avoid deletion of messages or retry storms.

**Verify** — Old/new consumer tests pass, failed work safely reconciles, and error rates recover across affected cohorts.

**Prevent** — Consumer-driven contract tests, additive schema changes, deprecation window and version compatibility matrix.

[avoiding_downtime_in_migrations](https://docs.gitlab.com/development/database/avoiding_downtime_in_migrations/) · [canarying releases](https://sre.google/workbook/canarying-releases/) · [managing incidents](https://sre.google/sre-book/managing-incidents/)
