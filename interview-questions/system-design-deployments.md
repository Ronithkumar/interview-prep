# Deployment strategies · 26 interview questions

<!-- expanded-subject: system-design-deployments -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/system-design-deployments.md) · [Scenarios and tricky](system-design-deployments-scenarios-and-tricky.md)

Compare strategies first, then work through controlled rollout, traffic routing and capacity, and finish with shared-state compatibility and safe recovery. Scenarios are fictional practice rather than claims of production deployment ownership.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](system-design-deployments-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/system-design-deployments.md).
- [1. Strategy selection and progressive release](#topic-1) · 14 questions · [Basic](#dp101) / [Intermediate](#dp201) / [Advanced](#dp304)
- [2. Capacity, readiness and graceful transition](#topic-2) · 7 questions · [Intermediate](#dp202) / [Advanced](#dp302)
- [3. Compatibility, rollback and delivery performance](#topic-3) · 5 questions · [Intermediate](#dp212) / [Advanced](#dp301)

<a name="topic-1"></a>
## 1. Strategy selection and progressive release

**Basic**

<a name="basic"></a>
<a name="dp101"></a>
### 1. How do you choose rolling, blue-green or canary delivery?

**Interview answer**

I choose based on blast radius, available capacity, recovery speed and compatibility between versions. Rolling updates gradually replace instances and usually need less extra capacity. Blue-green keeps a separate candidate environment and switches traffic when ready. Canary exposes a small representative portion of traffic, compares outcomes and expands only when healthy. For a high-risk customer API I prefer a measured canary if routing and telemetry support it.

**Follow-up — Which is cheapest?**

Rolling often needs less temporary infrastructure, but actual cost depends on capacity and implementation.

*References:* P0 · Original on a reported topic · [deployment strategies](https://docs.aws.amazon.com/whitepapers/latest/introduction-devops-aws/deployment-strategies.html) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [canarying releases](https://sre.google/workbook/canarying-releases/) · [E113](../research/INTERVIEW-EXPERIENCES.md#e113)

<a name="dp102"></a>
### 2. What is the difference between deployment and release?

**Interview answer**

Deployment installs or starts a new version in an environment. Release makes functionality available to users. With feature flags, I may deploy compatible code without exposing the new behavior, then enable it for selected users after validation. This separates infrastructure delivery from product exposure, although the deployed code itself still needs safe operation.

**Follow-up — Does turning off a flag undo every deployed side effect?**

No. Data writes, migrations and startup behavior may already have changed.

*References:* P0 · Documentation-based · [canarying releases](https://sre.google/workbook/canarying-releases/) · [intro](https://openfeature.dev/docs/reference/intro/)

<a name="dp103"></a>
### 3. What is a recreate or all-at-once deployment?

**Interview answer**

A recreate strategy stops the old version before bringing up the new version. It avoids old and new application versions running together, but usually creates a period without available service. I would consider it only when downtime is acceptable or concurrent versions cannot safely cooperate, and plan capacity, communication and recovery in advance.

**Follow-up — Does it guarantee only one version exists anywhere?**

No. Independent environments, external workers and overlapping operations need explicit coordination.

*References:* P0 · Documentation-based · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [deployment strategies](https://docs.aws.amazon.com/whitepapers/latest/introduction-devops-aws/deployment-strategies.html)

<a name="dp104"></a>
### 4. How does a rolling deployment work?

**Interview answer**

A rolling deployment gradually creates new replicas and removes old replicas. The controller uses readiness and rollout settings to decide how many may be unavailable or created above the desired count. I check resource headroom and version compatibility because both versions may serve requests during the rollout. A failed candidate can stall progress and needs a recovery decision.

**Follow-up — Does rolling deployment guarantee zero downtime?**

No. Misconfigured readiness, insufficient capacity or incompatible versions can still interrupt service.

*References:* P0 · Original on a reported topic · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [application](https://docs.aws.amazon.com/eks/latest/best-practices/application.html) · [E114](../research/INTERVIEW-EXPERIENCES.md#e114)

<a name="dp105"></a>
### 5. How does blue-green deployment work?

**Interview answer**

Blue is the currently serving version and green is a separately prepared candidate. I deploy green, validate it using suitable test traffic, then switch the active routing path when the release gate passes. I keep blue available until the agreed rollback window ends. This can speed traffic rollback, but it requires extra resources and compatible shared state.

**Follow-up — Is traffic rollback always instant?**

No. Routing propagation, in-flight requests, sessions and database changes can affect recovery.

*References:* P0 · Documentation-based · [deployment strategies](https://docs.aws.amazon.com/whitepapers/latest/introduction-devops-aws/deployment-strategies.html) · [bluegreen](https://argo-rollouts.readthedocs.io/en/stable/features/bluegreen/) · [application](https://docs.aws.amazon.com/eks/latest/best-practices/application.html)

<a name="dp106"></a>
### 6. How does a canary deployment work?

**Interview answer**

I deploy the candidate beside the stable version, expose an intentionally limited cohort, and compare errors, latency and business outcomes. If the results are healthy and samples are sufficient, I expand step by step. If a guardrail fails, I stop promotion and recover according to the approved plan. This limits initial exposure and provides real traffic evidence.

**Follow-up — Is a canary simply installing one new replica?**

No; it needs controlled exposure, observation and promotion criteria.

*References:* P0 · Original on a reported topic · [canarying releases](https://sre.google/workbook/canarying-releases/) · [canary](https://argo-rollouts.readthedocs.io/en/stable/features/canary/) · [E115](../research/INTERVIEW-EXPERIENCES.md#e115)

<a name="dp107"></a>
### 7. What is a feature flag and how does it help release safely?

**Interview answer**

A feature flag controls whether a particular behavior is enabled without necessarily deploying another application version. I can turn on an optional feature for an approved cohort, observe outcomes and disable it if required. I still test the disabled and enabled paths and manage flag ownership, permissions and retirement. A flag isn't a replacement for code and schema compatibility.

**Follow-up — Can a flag enable functionality without any prior deployment?**

Only if the necessary code and configuration already exist.

*References:* P0 · Documentation-based · [intro](https://openfeature.dev/docs/reference/intro/) · [canarying releases](https://sre.google/workbook/canarying-releases/)

<a name="dp108"></a>
### 8. What is the difference between canary and A/B testing?

**Interview answer**

A canary primarily reduces release risk by observing a candidate before broader exposure. A/B testing compares variants to answer a product or behavioral question. Both can use cohorts or traffic weights, but the decision criteria differ. A canary should prioritize reliability and safe recovery, rather than exposing users to a failing version to collect more data.

**Follow-up — Can an A/B experiment use canary infrastructure?**

Yes, when routing supports it, but experiment and reliability goals should remain clear.

*References:* P0 · Documentation-based · [canarying releases](https://sre.google/workbook/canarying-releases/) · [intro](https://openfeature.dev/docs/reference/intro/)

**Intermediate**

<a name="intermediate"></a>
<a name="dp201"></a>
### 9. What makes a useful canary?

**Interview answer**

I choose representative comparable cohorts, a healthy stable baseline and enough observations to detect meaningful regressions. I monitor error rate, latency, correctness and resource constraints, including critical routes and dependency behavior. I agree on promotion, pause and abort thresholds before exposure begins. If traffic is too low or monitoring is missing, I do not treat silence as proof of success.

**Follow-up — Is a fixed five-minute window always enough?**

No. Sample volume, traffic patterns and risk determine the observation period.

*References:* P1 · Documentation-based · [canarying releases](https://sre.google/workbook/canarying-releases/) · [analysis](https://argo-rollouts.readthedocs.io/en/stable/features/analysis/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

<a name="dp205"></a>
### 10. How do you control precise canary traffic weights?

**Interview answer**

Replica ratios approximate capacity allocation, not exact request distribution. For weighted routing I use a supported traffic management layer, such as Gateway API, a service mesh or load balancer target groups, with separate stable and candidate destinations. I confirm actual per-version request counts, because stickiness and small samples can make observed percentages differ from configured weights.

**Follow-up — Does a configured 10% mean exactly one in ten requests?**

No. Distribution can be probabilistic or affected by sessions and implementation.

*References:* P1 · Documentation-based · [traffic management](https://argo-rollouts.readthedocs.io/en/stable/features/traffic-management/) · [traffic splitting](https://gateway-api.sigs.k8s.io/guides/traffic-splitting/) · [traffic shifting](https://istio.io/latest/docs/tasks/traffic-management/traffic-shifting/) · [rule action types](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/rule-action-types.html)

<a name="dp206"></a>
### 11. What are deployment health gates?

**Interview answer**

Health gates are predefined checks that must pass before promotion continues. I include technical readiness, error and latency indicators, representative business transactions and security or compliance checks where relevant. I define how missing data and low samples are handled, and who can approve or stop the rollout. A gate should prevent expansion when evidence is insufficient.

**Follow-up — Does a green CI test suite replace production validation?**

No. It cannot fully represent live dependencies and traffic behavior.

*References:* P1 · Documentation-based · [canarying releases](https://sre.google/workbook/canarying-releases/) · [analysis](https://argo-rollouts.readthedocs.io/en/stable/features/analysis/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

<a name="dp207"></a>
### 12. How does Argo Rollouts differ from a standard Deployment?

**Interview answer**

A Kubernetes Deployment provides basic rolling or recreate strategies and replica management. Argo Rollouts adds dedicated progressive delivery resources for canary and blue-green patterns, analysis, manual or automated promotion, and supported traffic routing integrations. I check that the necessary controllers, routing and metric providers are actually installed and configured.

**Follow-up — Does creating a Rollout resource alone configure precise weighted routing?**

No; appropriate traffic management integration is needed for explicit weight controls.

*References:* P1 · Documentation-based · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [canary](https://argo-rollouts.readthedocs.io/en/stable/features/canary/) · [bluegreen](https://argo-rollouts.readthedocs.io/en/stable/features/bluegreen/) · [analysis](https://argo-rollouts.readthedocs.io/en/stable/features/analysis/)

<a name="dp208"></a>
### 13. What is shadow traffic and when is it useful?

**Interview answer**

Shadow traffic copies selected production-like requests to a candidate without returning the candidate response to the user. It can help examine performance, compatibility and parsing under realistic input. I ensure mirrored operations cannot cause unintended writes, duplicate actions or privacy exposure; use approved filtered inputs or isolated data. Compare candidate responses carefully rather than assuming identical behavior.

**Follow-up — Can shadowing remove user-facing risk entirely?**

No. It can consume resources, access sensitive data or trigger side effects.

*References:* P1 · Documentation-based · [mirroring](https://istio.io/latest/docs/tasks/traffic-management/mirroring/) · [canarying releases](https://sre.google/workbook/canarying-releases/)

**Advanced**

<a name="dp304"></a>
### 14. How do error budgets influence progressive delivery?

**Interview answer**

I agree on release guardrails and budget policy beforehand. During a canary I compare representative candidate and stable outcomes and monitor overall service budget burn. If the canary fails its criteria or consumes significant budget, I stop expansion and recover. A healthy monthly budget does not excuse an active severe regression, and missing telemetry does not automatically prove success.

**Follow-up — Can budget exhaustion block a risky release despite green tests?**

Yes, according to agreed policy; necessary mitigation and security changes may have defined exceptions.

*References:* P1 · Documentation-based · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [error budget policy](https://sre.google/workbook/error-budget-policy/) · [canarying releases](https://sre.google/workbook/canarying-releases/) · [analysis](https://argo-rollouts.readthedocs.io/en/stable/features/analysis/)

<a name="topic-2"></a>
## 2. Capacity, readiness and graceful transition

**Intermediate**

<a name="dp202"></a>
### 15. How do maxSurge and maxUnavailable affect rolling updates?

**Interview answer**

maxSurge controls how many extra replicas may be created above desired count during a rolling update. maxUnavailable controls how many desired replicas can be unavailable. For a desired count of ten with maxSurge two and maxUnavailable one, the intended rollout limits allow up to twelve non-terminating replicas and at least nine available, subject to controller behavior and failure conditions. Terminating pods may temporarily add resource pressure.

**Follow-up — How are percentages rounded?**

Kubernetes rounds maxSurge up and maxUnavailable down.

*References:* P1 · Documentation-based · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)

<a name="dp203"></a>
### 16. How do readiness and startup probes protect deployments?

**Interview answer**

Readiness controls whether a pod is considered ready to receive ordinary Service traffic, while startup probes can allow slow-starting applications time before other probes take effect. I configure sensible startup and readiness checks, validate real functionality and wait for the agreed stabilization period before scaling down stable replicas. Liveness should independently detect when restarting may help.

**Follow-up — Does readiness guarantee business correctness?**

No. It only reports the configured readiness condition.

*References:* P1 · Documentation-based · [liveness readiness startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [application](https://docs.aws.amazon.com/eks/latest/best-practices/application.html)

<a name="dp204"></a>
### 17. How does graceful termination prevent deployment interruptions?

**Interview answer**

When an old instance is removed, it needs time to stop receiving new requests and complete in-flight work. I coordinate application shutdown, readiness, endpoint or load balancer deregistration, and termination grace period. I verify actual connection and request behavior, especially for long requests and workers. Forcing termination can cut active requests or work short.

**Follow-up — Does the grace period begin after preStop completes?**

No. Kubernetes termination grace timing includes the preStop hook.

*References:* P1 · Documentation-based · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) · [edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html) · [application](https://docs.aws.amazon.com/eks/latest/best-practices/application.html)

<a name="dp209"></a>
### 18. How do you account for session state during a traffic switch?

**Interview answer**

I identify whether sessions are stored in application memory or in a shared compatible store, whether routing is sticky, and how long active connections live. I ensure old and new versions can read necessary session state and coordinate draining. If sessions cannot transfer, I plan user impact and recovery instead of assuming a green environment is seamless.

**Follow-up — Does load balancer stickiness guarantee sessions survive version switch?**

No. The previously selected target or in-memory state may disappear.

*References:* P1 · Documentation-based · [rule action types](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/rule-action-types.html) · [bluegreen](https://argo-rollouts.readthedocs.io/en/stable/features/bluegreen/) · [application](https://docs.aws.amazon.com/eks/latest/best-practices/application.html)

<a name="dp210"></a>
### 19. How do you plan deployment capacity?

**Interview answer**

I estimate desired replicas, request capacity, surge resources and the extra environment cost for blue-green. I check CPU/memory requests, quotas, scheduling, dependency connection pools and placement. With ten replicas and a two-replica surge, I plan room for at least those extra replicas plus termination overlap and realistic dependency load. If headroom is inadequate I use an approved safer strategy.

**Follow-up — Does current average CPU prove capacity for a surge?**

No. Scheduling requests, peak behavior and shared resources matter.

*References:* P1 · Documentation-based · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [application](https://docs.aws.amazon.com/eks/latest/best-practices/application.html) · [deployment strategies](https://docs.aws.amazon.com/whitepapers/latest/introduction-devops-aws/deployment-strategies.html)

<a name="dp211"></a>
### 20. How do you use a PodDisruptionBudget with deployments?

**Interview answer**

A PodDisruptionBudget constrains certain voluntary disruptions through the eviction API, such as planned node drain, to help retain application availability. It does not directly control the Deployment controller's rolling upgrade; that uses rollout strategy settings. I coordinate PDB, maxUnavailable, replicas, scheduling and maintenance plans rather than treating one object as a complete availability guarantee.

**Follow-up — Can a PDB prevent a node from failing suddenly?**

No. It cannot prevent involuntary disruption.

*References:* P1 · Documentation-based · [configure pdb](https://kubernetes.io/docs/tasks/run-application/configure-pdb/) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)

**Advanced**

<a name="dp302"></a>
### 21. How would you design a zero-downtime deployment for an API?

**Interview answer**

I clarify user latency and availability goals, state compatibility, load patterns and recovery requirements. I keep enough ready capacity, validate candidate readiness and graceful shutdown, use rolling or progressive traffic routing as appropriate, and observe route-level errors and latency. I validate database, session and asynchronous worker compatibility and practice recovery. Zero downtime is a design goal to measure, not a guaranteed property of a strategy.

**Follow-up — What would make you pause a rollout?**

Failed readiness, missing data, user-impact guardrail breach or insufficient capacity.

*References:* P1 · Original on a reported topic · [application](https://docs.aws.amazon.com/eks/latest/best-practices/application.html) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [liveness readiness startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/) · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) · [canarying releases](https://sre.google/workbook/canarying-releases/) · [E114](../research/INTERVIEW-EXPERIENCES.md#e114)

<a name="topic-3"></a>
## 3. Compatibility, rollback and delivery performance

**Intermediate**

<a name="dp212"></a>
### 22. How do you choose between rolling back and rolling forward?

**Interview answer**

I compare evidence, expected recovery time and compatibility of the old and current application state. If the old artifact and configuration remain safe, rollback can quickly reduce impact. If database or external data changes make rollback unsafe, I work with owners on a compatible forward fix or safe isolation. I verify real user outcomes after either approach.

**Follow-up — Does kubectl rollout undo restore the entire environment?**

No. It restores an earlier Deployment pod template revision, not all configuration, routing or external state.

*References:* P1 · Documentation-based · [canarying releases](https://sre.google/workbook/canarying-releases/) · [managing incidents](https://sre.google/sre-book/managing-incidents/) · [avoiding_downtime_in_migrations](https://docs.gitlab.com/development/database/avoiding_downtime_in_migrations/)

**Advanced**

<a name="advanced"></a>
<a name="dp301"></a>
### 23. What if both versions share a database?

**Interview answer**

I use a backward-compatible expand-and-contract migration. First add schema elements without breaking the old version, then deploy versions that tolerate both representations, migrate data with validation, and only remove old fields once no running version or rollback path needs them. I verify both reads and writes, and treat data migration and application rollback as separate recovery decisions.

**Follow-up — Can I delete an old column immediately after switching traffic?**

No; old workers, rollback needs and background jobs may still rely on it.

*References:* P1 · Documentation-based · [avoiding_downtime_in_migrations](https://docs.gitlab.com/development/database/avoiding_downtime_in_migrations/) · [canarying releases](https://sre.google/workbook/canarying-releases/) · [deployment strategies](https://docs.aws.amazon.com/whitepapers/latest/introduction-devops-aws/deployment-strategies.html)

<a name="dp303"></a>
### 24. How do you roll out related microservices safely?

**Interview answer**

I identify service contracts and dependency direction first. I introduce compatible API or event changes before releasing consumers that need them, allow old and new versions to coexist, and retire the old contract only after remaining consumers are migrated and rollback no longer needs it. Feature flags and contract tests can reduce coordination risk, but independently deployed services still need compatibility planning.

**Follow-up — Does service deployment order always solve breaking changes?**

No. Retries, delayed messages and old consumers can cross release boundaries.

*References:* P1 · Documentation-based · [avoiding_downtime_in_migrations](https://docs.gitlab.com/development/database/avoiding_downtime_in_migrations/) · [canarying releases](https://sre.google/workbook/canarying-releases/) · [intro](https://openfeature.dev/docs/reference/intro/)

<a name="dp305"></a>
### 25. How do you validate a rollback plan before the release?

**Interview answer**

I record the last known-good artifact, configuration, traffic weights and relevant component versions. I define who can stop promotion, how the previous destination will absorb demand, which state changes cannot be reversed and what tests confirm restoration. I rehearse in an approved nonproduction environment and keep compatible old capacity during the agreed window.

**Follow-up — Is a rollback command a sufficient rollback plan?**

No; compatibility, routing, capacity, authorization and verification matter.

*References:* P1 · Documentation-based · [canarying releases](https://sre.google/workbook/canarying-releases/) · [avoiding_downtime_in_migrations](https://docs.gitlab.com/development/database/avoiding_downtime_in_migrations/) · [bluegreen](https://argo-rollouts.readthedocs.io/en/stable/features/bluegreen/) · [managing incidents](https://sre.google/sre-book/managing-incidents/)

<a name="dp306"></a>
### 26. How do you evaluate deployment performance across teams?

**Interview answer**

I track delivery performance using defined DORA measures alongside user reliability outcomes. Deployment frequency and change lead time tell me about delivery flow, while change fail rate, failed deployment recovery time and deployment rework rate help understand instability. I compare comparable contexts, investigate repeated failure causes and improve guardrails without gaming the measures.

**Follow-up — Does a low change failure rate prove customers experienced no issues?**

No. Measure user outcomes and incident scope independently.

*References:* P1 · Documentation-based · [dora metrics](https://dora.dev/guides/dora-metrics/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [canarying releases](https://sre.google/workbook/canarying-releases/)

## Quick revision

- [How do you choose rolling, blue-green or canary delivery?](#dp101) · [What makes a useful canary?](#dp201) · [How do error budgets influence progressive delivery?](#dp304)
- [How do maxSurge and maxUnavailable affect rolling updates?](#dp202) · [How would you design a zero-downtime deployment for an API?](#dp302)
- [How do you choose between rolling back and rolling forward?](#dp212) · [What if both versions share a database?](#dp301)

## References

Official technical references reviewed in this chapter.

- [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)
- [service level objectives](https://sre.google/sre-book/service-level-objectives/)
- [canarying releases](https://sre.google/workbook/canarying-releases/)
- [deployment strategies](https://docs.aws.amazon.com/whitepapers/latest/introduction-devops-aws/deployment-strategies.html)
- [application](https://docs.aws.amazon.com/eks/latest/best-practices/application.html)
- [liveness readiness startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)
- [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/)
- [configure pdb](https://kubernetes.io/docs/tasks/run-application/configure-pdb/)
- [service](https://kubernetes.io/docs/concepts/services-networking/service/)
- [canary](https://argo-rollouts.readthedocs.io/en/stable/features/canary/)
- [bluegreen](https://argo-rollouts.readthedocs.io/en/stable/features/bluegreen/)
- [analysis](https://argo-rollouts.readthedocs.io/en/stable/features/analysis/)
- [traffic management](https://argo-rollouts.readthedocs.io/en/stable/features/traffic-management/)
- [traffic splitting](https://gateway-api.sigs.k8s.io/guides/traffic-splitting/)
- [rule action types](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/rule-action-types.html)
- [edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html)
- [ecs_service options](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs_service-options.html)
- [traffic shifting](https://istio.io/latest/docs/tasks/traffic-management/traffic-shifting/)
- [mirroring](https://istio.io/latest/docs/tasks/traffic-management/mirroring/)
- [avoiding_downtime_in_migrations](https://docs.gitlab.com/development/database/avoiding_downtime_in_migrations/)
- [intro](https://openfeature.dev/docs/reference/intro/)
- [dora metrics](https://dora.dev/guides/dora-metrics/)
- [managing incidents](https://sre.google/sre-book/managing-incidents/)
- [error budget policy](https://sre.google/workbook/error-budget-policy/)
- [kubectl_rollout_status](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_rollout/kubectl_rollout_status/)
- [monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/)

[Home](../README.md) · [Concepts](system-design-deployments.md) · [Scenarios and tricky](system-design-deployments-scenarios-and-tricky.md) · [Debug](../cheatsheets/system-design-deployments.md)
