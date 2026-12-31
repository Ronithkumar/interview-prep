# Deployment strategies · 20 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/system-design-deployments.md) · [Concepts](system-design-deployments.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Progressive rollout validation and capacity](#topic-1) · 11 questions · [Scenarios](#dp401) / [Tricky questions](#dp501)
- [2. State compatibility, switch and recovery](#topic-2) · 9 questions · [Scenarios](#dp404) / [Tricky questions](#dp502)

<a name="topic-1"></a>
## 1. Progressive rollout validation and capacity

**Scenarios**

<a name="dp401"></a>
### 1. A canary doubles failures only for one route. What next?

**Situation and task**

Candidate error rate rises on quote submission, while global dashboard appears green.

**Action**

Stop promotion if authorized, compare same route and comparable cohort between stable and candidate, and examine a representative failed trace and deployment change. Confirm whether request count, latency, dependency or data differences account for regression. If candidate is responsible, remove exposure using approved routing rollback and verify stable capacity.

**Result to verify**

Affected route error and correctness recover, candidate exposure stops and the stable version handles load.

**Rollback boundary**

Restore prior safe traffic weights after confirming old version and shared data compatibility. If incompatible, coordinate forward recovery.

**Follow-up — Should you wait until global service SLO breaches?**

No; local candidate regression can be actionable before aggregate impact.

**Prevent recurrence**

Route-level canary gate, representative traffic and compatibility tests.

[Commands and interpretation](../cheatsheets/system-design-deployments.md#case-dp401)

*References:* P0 · Original scenario · [canarying releases](https://sre.google/workbook/canarying-releases/) · [analysis](https://argo-rollouts.readthedocs.io/en/stable/features/analysis/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

<a name="dp402"></a>
### 2. A rolling update stays pending because there is no room for new pods. What next?

**Situation and task**

New replica cannot schedule; stable workload remains ready so progress stalls.

**Action**

Inspect rollout conditions and pending pod events in approved context, then check requests, quota, node placement and surge headroom. Verify stable availability before considering any adjustment. Choose an authorized capacity increase or revised rollout plan if justified; do not lower resource requests merely to force placement.

**Result to verify**

New replicas become ready without reducing availability below allowed minimum; no ongoing pending events or saturation.

**Rollback boundary**

Restore previous pod template or approved strategy if candidate is not viable; keep stable capacity.

**Follow-up — Will setting maxUnavailable higher always be safe?**

No. It may remove stable capacity required to serve existing demand.

**Prevent recurrence**

Capacity calculation, realistic requests and preflight validation of rollout constraints.

[Commands and interpretation](../cheatsheets/system-design-deployments.md#case-dp402)

*References:* P0 · Original scenario · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [application](https://docs.aws.amazon.com/eks/latest/best-practices/application.html) · [liveness readiness startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)

<a name="dp403"></a>
### 3. New pods become Ready but customer requests fail. What next?

**Situation and task**

A candidate readiness endpoint passes, but application-level requests fail.

**Action**

Check route and version-specific errors, representative business transactions, dependency/config compatibility and probe definition. A shallow readiness check may not prove real functionality. Pause promotion and use an approved recovery path if user guardrails fail. Improve readiness where appropriate without making all replicas fail on a shared nonessential dependency.

**Result to verify**

Real customer-like synthetic journey recovers; readiness and error/latency metrics align with expected behavior.

**Rollback boundary**

Undo compatible candidate change or traffic exposure if authorized; ensure stable service remains available.

**Follow-up — Can making readiness require every downstream system worsen the outage?**

Yes; shared dependency failure could make all replicas unready even if degradation would be acceptable.

**Prevent recurrence**

Appropriate probe and separate business smoke checks with route-specific analysis.

[Commands and interpretation](../cheatsheets/system-design-deployments.md#case-dp403)

*References:* P0 · Original scenario · [liveness readiness startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/) · [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)

<a name="dp405"></a>
### 4. A canary receives far less traffic than the configured weight. What next?

**Situation and task**

Configured candidate share is 10%, but observed requests are only 2% over a short period.

**Action**

Confirm measurement scope, total volume and route-level weights; inspect controller integration, active target groups and stickiness. Compare request versus connection counts and health of candidate backends. Do not promote based on insufficient observation. Fix approved routing only after identifying the cause and verify representative traffic.

**Result to verify**

Actual candidate request share is plausible for configuration, volume and routing behavior; guardrails have sufficient evidence.

**Rollback boundary**

Restore last validated traffic configuration if correction sends unexpected user load to candidate.

**Follow-up — Does 10% of replicas guarantee 10% of requests?**

No. Replica count, capacity, health, sessions and load-balancing algorithm influence distribution.

**Prevent recurrence**

Weight verification, sample thresholds, traffic cohort and routing tests.

[Commands and interpretation](../cheatsheets/system-design-deployments.md#case-dp405)

*References:* P0 · Original scenario · [traffic management](https://argo-rollouts.readthedocs.io/en/stable/features/traffic-management/) · [traffic splitting](https://gateway-api.sigs.k8s.io/guides/traffic-splitting/) · [rule action types](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/rule-action-types.html)

<a name="dp406"></a>
### 5. A canary's metrics dashboard stops updating during promotion. What next?

**Situation and task**

The candidate is serving limited traffic, but the analysis provider has missing data.

**Action**

Treat missing evidence as unknown, not success. Inspect candidate traffic, metric provider health, query filters, evaluation window and analysis conditions. Pause progression according to the approved rollout policy; if user risk is high, use compatible approved recovery. Validate analysis on synthetic metrics before resuming.

**Result to verify**

Independent business checks and metric collection are working; the analysis reports valid comparable samples before promotion.

**Rollback boundary**

Restore stable traffic if agreed abort conditions are met; preserve previous analysis configuration if applicable.

**Follow-up — Can zero error count be a valid promotion signal without total requests?**

No; denominator and data collection need verification.

**Prevent recurrence**

Explicit missing-data outcome, provider monitoring and independent synthetic health checks.

[Commands and interpretation](../cheatsheets/system-design-deployments.md#case-dp406)

*References:* P0 · Original scenario · [analysis](https://argo-rollouts.readthedocs.io/en/stable/features/analysis/) · [canarying releases](https://sre.google/workbook/canarying-releases/) · [error budget policy](https://sre.google/workbook/error-budget-policy/)

<a name="dp409"></a>
### 6. Rollback is triggered but the stable version cannot handle the restored traffic. What next?

**Situation and task**

Stable replicas were scaled down; candidate fails and traffic needs to return.

**Action**

Assess stable ready capacity, application and dependency headroom, and current user errors. Coordinate restoration of sufficient stable capacity before or alongside safe traffic return, using authorized demand relief if needed. Avoid routing all traffic to underprovisioned backends or assuming an old image alone ensures recovery.

**Result to verify**

Stable capacity supports actual demand, error/latency recover and candidate exposure is at approved safe state.

**Rollback boundary**

Adjust approved weights back to last safer balance if stable saturates; choose alternative mitigation if candidate is unsafe.

**Follow-up — Can rapid rollback increase outage if capacity is insufficient?**

Yes. Traffic restoration must match usable capacity.

**Prevent recurrence**

Retain rollback capacity, explicitly plan scale-up latency and test recovery under load.

[Commands and interpretation](../cheatsheets/system-design-deployments.md#case-dp409)

*References:* P0 · Original scenario · [bluegreen](https://argo-rollouts.readthedocs.io/en/stable/features/bluegreen/) · [canary](https://argo-rollouts.readthedocs.io/en/stable/features/canary/) · [canarying releases](https://sre.google/workbook/canarying-releases/) · [application](https://docs.aws.amazon.com/eks/latest/best-practices/application.html)

**Tricky questions**

<a name="dp501"></a>
### 7. Does a Kubernetes rolling update automatically provide precise traffic percentages?

**Interview answer**

No. The number of stable and candidate replicas is not an explicit request weight. Traffic depends on ready endpoints, routing, connections, sessions and implementation. If precise rollout exposure is necessary, configure a supported weighted routing mechanism and verify real request share.

**Follow-up — Does a configured weight guarantee exact realized traffic share?**

No. It depends on routing semantics, traffic volume and session behavior.

*References:* P1 · Documentation-based · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [service](https://kubernetes.io/docs/concepts/services-networking/service/) · [traffic management](https://argo-rollouts.readthedocs.io/en/stable/features/traffic-management/)

<a name="dp503"></a>
### 8. Does a good readiness check guarantee the canary is safe?

**Interview answer**

No. Readiness only evaluates the configured condition. Candidate can return incorrect business results, create duplicate effects or be slow for specific users while ready. I need route-level errors, latency, correctness and sufficient representative traffic before promotion.

**Follow-up — Should readiness depend on every external service?**

Not automatically. Evaluate whether dependency failure really means no useful service can be provided.

*References:* P1 · Documentation-based · [liveness readiness startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/) · [canarying releases](https://sre.google/workbook/canarying-releases/) · [analysis](https://argo-rollouts.readthedocs.io/en/stable/features/analysis/)

<a name="dp504"></a>
### 9. Does maxUnavailable zero guarantee zero downtime?

**Interview answer**

No. It instructs a Deployment how to manage available replicas during a normal rolling update, but cannot stop existing pods or dependencies failing independently. Incorrect readiness can count a broken candidate as available. I validate actual user behavior, spare capacity and graceful termination.

**Follow-up — Does zero maxUnavailable allow maxSurge zero too?**

They cannot both be zero for a rolling update.

*References:* P1 · Documentation-based · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [liveness readiness startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/) · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/)

<a name="dp505"></a>
### 10. Does a PDB control Deployment rolling-update availability?

**Interview answer**

Not directly. A PDB limits supported voluntary evictions through the eviction API. The Deployment's maxUnavailable and maxSurge guide its own rollout process. I use the PDB with other scheduling and maintenance safeguards and do not expect it to stop all disruptions.

**Follow-up — Can a PDB prevent a forced delete or node crash?**

No; it cannot guarantee protection from those disruption types.

*References:* P1 · Documentation-based · [configure pdb](https://kubernetes.io/docs/tasks/run-application/configure-pdb/) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)

<a name="dp506"></a>
### 11. Can a canary be promoted when it has zero errors and almost no traffic?

**Interview answer**

No. If only a few or no representative requests reached it, zero observed failure gives weak evidence. I check eligible counts, key routes and duration and obtain sufficient safe samples before promotion. Missing telemetry must be handled explicitly.

**Follow-up — Can one successful synthetic request replace adequate real traffic evidence?**

No; it checks a particular path and can help diagnose, but coverage is limited.

*References:* P1 · Documentation-based · [canarying releases](https://sre.google/workbook/canarying-releases/) · [analysis](https://argo-rollouts.readthedocs.io/en/stable/features/analysis/)

<a name="topic-2"></a>
## 2. State compatibility, switch and recovery

**Scenarios**

<a name="dp404"></a>
### 12. Blue-green switch causes active sessions to disconnect. What next?

**Situation and task**

New connections work after cutover, but in-flight operations and logged-in users are interrupted.

**Action**

Inspect session store and version compatibility, target deregistration timing, active connection behavior and application shutdown logs. Determine whether session state is local or shared and whether the previous environment is still available. Use approved recovery routing if it can preserve user state; otherwise coordinate the safest forward mitigation and communicate impact.

**Result to verify**

New and existing representative sessions work according to contract; in-flight failures decline and state is consistent.

**Rollback boundary**

Restore compatible prior routing if stable capacity and session state can support it; avoid conflicting state changes.

**Follow-up — Can DNS or load balancer switching instantly move existing connections?**

No. Existing connections and caches may remain on old destinations or fail.

**Prevent recurrence**

Session compatibility tests, graceful termination and planned draining interval.

[Commands and interpretation](../cheatsheets/system-design-deployments.md#case-dp404)

*References:* P0 · Original scenario · [bluegreen](https://argo-rollouts.readthedocs.io/en/stable/features/bluegreen/) · [edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html) · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/)

<a name="dp407"></a>
### 13. A schema migration succeeds but the application release fails. What now?

**Situation and task**

New schema is deployed; candidate code crashes and stable release may not understand it.

**Action**

Confirm exact deployed schema, application revisions, background jobs and writes. Involve database and application owners, check compatibility and pause further rollout. Avoid automatic schema rollback or destructive cleanup. If old version remains compatible, restore it; otherwise choose approved compatible forward fix or route isolation.

**Result to verify**

Representatives of required reads/writes and background tasks reconcile, service behavior recovers and migration state is documented.

**Rollback boundary**

Only restore a prior version when its reads/writes are proven compatible; any data recovery requires approved independent plan.

**Follow-up — Can an image rollback undo a migration?**

No; application revision and data state are different.

**Prevent recurrence**

Expand-contract sequence, compatibility matrices, migration dry-run and recovery rehearsal.

[Commands and interpretation](../cheatsheets/system-design-deployments.md#case-dp407)

*References:* P0 · Original scenario · [avoiding_downtime_in_migrations](https://docs.gitlab.com/development/database/avoiding_downtime_in_migrations/) · [canarying releases](https://sre.google/workbook/canarying-releases/) · [managing incidents](https://sre.google/sre-book/managing-incidents/)

<a name="dp408"></a>
### 14. Shadow traffic unexpectedly creates duplicate transactions. What next?

**Situation and task**

Mirrored requests reach candidate code that writes to a shared real datastore.

**Action**

Treat duplicate side effects as integrity risk. Coordinate authorized stop of mirroring or isolation of candidate writes, involving service and data owners. Preserve necessary evidence and identify affected operation IDs and authoritative state. Do not automatically delete duplicate records. Validate any approved repair and inspect whether other side effects occurred.

**Result to verify**

No new duplicate effects; affected records reconciled against expected business invariants; candidate test is isolated.

**Rollback boundary**

Keep mirrored requests disabled or isolated until write behavior is proven safe; reconciliation only with owner authorization.

**Follow-up — Does a shadow service's response being ignored prevent writes?**

No. The request may still execute application logic.

**Prevent recurrence**

Read-only/synthetic shadow workloads, isolated dependencies or explicit side-effect prevention and tests.

[Commands and interpretation](../cheatsheets/system-design-deployments.md#case-dp408)

*References:* P0 · Original scenario · [mirroring](https://istio.io/latest/docs/tasks/traffic-management/mirroring/) · [managing incidents](https://sre.google/sre-book/managing-incidents/) · [canarying releases](https://sre.google/workbook/canarying-releases/)

<a name="dp410"></a>
### 15. A microservice rollout breaks older consumers. What next?

**Situation and task**

Producer version introduces an incompatible field or response and old consumers fail.

**Action**

Identify which consumers and message/API versions are affected, including asynchronous and delayed work. Compare actual contracts and compatibility requirements. Pause expansion; use an approved compatible producer rollback if data allows, or add an adapter/forward fix. Verify old and new consumers rather than only the updated service.

**Result to verify**

Old/new consumer tests pass, failed work safely reconciles, and error rates recover across affected cohorts.

**Rollback boundary**

Restore compatible contract or route while preserving data; avoid deletion of messages or retry storms.

**Follow-up — Does deploying the newest consumer first remove compatibility risk?**

No. Other consumers or delayed messages can still use the old contract.

**Prevent recurrence**

Consumer-driven contract tests, additive schema changes, deprecation window and version compatibility matrix.

[Commands and interpretation](../cheatsheets/system-design-deployments.md#case-dp410)

*References:* P0 · Original scenario · [avoiding_downtime_in_migrations](https://docs.gitlab.com/development/database/avoiding_downtime_in_migrations/) · [canarying releases](https://sre.google/workbook/canarying-releases/) · [managing incidents](https://sre.google/sre-book/managing-incidents/)

**Tricky questions**

<a name="dp502"></a>
### 16. Does blue-green always guarantee zero downtime and instant rollback?

**Interview answer**

No. A traffic switch can be fast, but connections, route propagation, capacity, incompatible data and shared dependencies can still cause disruption. I prepare both environments, validate state compatibility, account for draining and preserve safe rollback capacity until recovery is proven.

**Follow-up — What if blue is already terminated?**

A switch back may require rebuilding or scaling, so recovery time increases.

*References:* P1 · Documentation-based · [deployment strategies](https://docs.aws.amazon.com/whitepapers/latest/introduction-devops-aws/deployment-strategies.html) · [bluegreen](https://argo-rollouts.readthedocs.io/en/stable/features/bluegreen/) · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) · [avoiding_downtime_in_migrations](https://docs.gitlab.com/development/database/avoiding_downtime_in_migrations/)

<a name="dp507"></a>
### 17. Does a feature flag rollback reverse database changes?

**Interview answer**

No. Disabling new behavior may stop future use, but already-written data, migrations and background jobs may still matter. I design compatibility and data recovery separately and verify the entire user journey after disabling the flag.

**Follow-up — Can a flag be safe despite a database migration?**

Yes when schema and data compatibility are deliberately designed and tested.

*References:* P1 · Documentation-based · [intro](https://openfeature.dev/docs/reference/intro/) · [avoiding_downtime_in_migrations](https://docs.gitlab.com/development/database/avoiding_downtime_in_migrations/)

<a name="dp508"></a>
### 18. Can both deployment versions safely process all shared queue messages?

**Interview answer**

Not automatically. They need compatible event schemas, deduplication, acknowledgements and side-effect semantics. Delayed messages from the previous version can arrive after deployment. I test cross-version producer/consumer combinations and retain compatibility until old work is reconciled.

**Follow-up — Does routing HTTP traffic away from a version stop its queue workers?**

No. Worker consumption may be controlled separately.

*References:* P1 · Documentation-based · [avoiding_downtime_in_migrations](https://docs.gitlab.com/development/database/avoiding_downtime_in_migrations/) · [canarying releases](https://sre.google/workbook/canarying-releases/)

<a name="dp509"></a>
### 19. Is traffic mirroring always read-only?

**Interview answer**

No. Mirroring duplicates requests to a candidate, and that candidate may execute writes or external calls. The mirrored response not reaching the user does not prevent side effects. Use approved isolated data or explicit protections, and account for privacy and resource impact.

**Follow-up — Can mirroring increase backend load?**

Yes; it can duplicate work and pressure shared dependencies.

*References:* P1 · Documentation-based · [mirroring](https://istio.io/latest/docs/tasks/traffic-management/mirroring/)

<a name="dp510"></a>
### 20. Does rollback success prove a root cause?

**Interview answer**

No. Recovery after reverting a change strengthens the hypothesis, but multiple effects may have changed at once, including traffic, resource state and config. I capture comparative evidence and establish contributing conditions before a confident RCA.

**Follow-up — Should you wait for full RCA before safely mitigating user impact?**

No; restore safely and continue evidence-based investigation afterwards.

*References:* P1 · Documentation-based · [managing incidents](https://sre.google/sre-book/managing-incidents/) · [canarying releases](https://sre.google/workbook/canarying-releases/)

## Labs

Run `python3 tools/check_deployment_strategy_fixtures.py`. Standard library, offline synthetic data; not a real controller, router or database.

### Lab 1 — Rolling update limits
Predict desired 10 pods with 20% surge and 10% unavailable, and desired 3 or 7 with 25% each. Apply upward surge and downward unavailable rounding.
**Acceptance criteria** 12/9, 4/3, 9/6 respectively for simplified maximum nonterminating/desired available counts. Three assertions. Actual scheduling, terminating replicas and failures can differ.

### Lab 2 — Gate a candidate route
Use stable 998 good out of 1000, candidate 996 good out of 1000, minimum 100 samples and max 0.1 percentage-point regression. Repeat with same performance or too few samples.
**Acceptance criteria** Regression aborts, equal performance passes, low/absent or invalid samples pause. Five assertions. Real statistical and business checks are more involved.

### Lab 3 — Decide whether rollback is ready
Check compatibility, stable capacity versus demand and data/state verification in four synthetic cases.
**Acceptance criteria** Only the case where all modeled conditions hold passes. Four assertions. This is not authorization to execute rollback.

### Lab 4 — Maintain old and new consumer schemas
Check whether producer fields cover both existing consumer-required fields and new required fields.
**Acceptance criteria** Additive field representation supports both; removal of required old field fails until old consumer is gone. Three assertions. Real schema semantics, defaults and message ordering are not modeled.

[Home](../README.md) · [Concepts](system-design-deployments.md) · [Scenarios and tricky](system-design-deployments-scenarios-and-tricky.md) · [Debug](../cheatsheets/system-design-deployments.md)
