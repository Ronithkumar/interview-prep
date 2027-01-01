# Kubernetes · 44 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/kubernetes.md) · [Concepts](kubernetes.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Scheduling, lifecycle and capacity](#topic-1) · 20 questions · [Scenarios](#kb402) / [Tricky questions](#kb502)
- [2. Service routing and network failures](#topic-2) · 11 questions · [Scenarios](#kb401) / [Tricky questions](#kb503)
- [3. Configuration, storage and state safety](#topic-3) · 9 questions · [Scenarios](#kb411) / [Tricky questions](#kb501)
- [4. Access, scheduled work and release validation](#topic-4) · 4 questions · [Scenarios](#kb418) / [Tricky questions](#kb519)

<a name="topic-1"></a>
## 1. Scheduling, lifecycle and capacity

**Scenarios**

<a name="kb402"></a>
### 1. A deployment is stuck with Pods Pending. How do you diagnose it?

**Situation and task**

New version cannot become available. Determine whether the Pod has a node assignment and preserve the old healthy replicas.

**Action**

Inspect Pod describe events and scheduling conditions. Unschedulable indicates requests, taints, affinity, volume binding or capacity; if already assigned, investigate mounts, sandbox setup and image pulls. Correct only the confirmed constraint or add authorized capacity.

**Result to verify**

Check node assignment, Ready condition and an actual request after the change.

**Rollback boundary**

Restore the previous compatible manifest or scheduling constraints if recovery threatens healthy capacity.

**Follow-up — Would deleting the Pending Pods fix the problem?**

No if the controller recreates the same constraints.

**Prevent recurrence**

Model realistic requests and validate placement constraints before rollout.

[Commands and interpretation](../cheatsheets/kubernetes.md#case-kb402)

*References:* P0 · Original scenario · [scheduling eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/) · [manage resources containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/) · [taint and toleration](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/) · [assign pod node](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/) · [persistent volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/) · [debug pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/) · [E58](../research/INTERVIEW-EXPERIENCES.md#e58)

<a name="kb403"></a>
### 2. A Pod repeatedly enters CrashLoopBackOff after a release. What is your approach?

**Situation and task**

A new replica keeps restarting while older replicas may be healthy. Pause further exposure and compare with the prior known-good version.

**Action**

Inspect events, last termination state and previous container logs, then compare command, config, mounts, image and liveness/startup settings. If the new release causes a deterministic startup error, test the correction on one replica or restore the known-good compatible revision.

**Result to verify**

Confirm Ready status across several probe cycles, no new abnormal restarts and a real transaction.

**Rollback boundary**

Revert the approved release if errors increase or restart counts continue. Preserve logs and release details first.

**Follow-up — Does readiness failure cause CrashLoopBackOff?**

No; readiness alone does not restart containers.

**Prevent recurrence**

Test startup configuration and dependencies and retain previous logs centrally.

[Commands and interpretation](../cheatsheets/kubernetes.md#case-kb403)

*References:* P0 · Original scenario · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) · [kubectl_logs](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_logs/) · [debug pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [liveness readiness startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/) · [E58](../research/INTERVIEW-EXPERIENCES.md#e58)

<a name="kb404"></a>
### 3. New replicas cannot pull the image and show ImagePullBackOff. What next?

**Situation and task**

A rollout stalls; older Pods may be running a cached or older image. Find the exact image digest and error before retry.

**Action**

Read events for not found, permission denied, rate limiting or timeout. Verify registry path, digest, namespace pull Secret reference and node connectivity without exposing credentials. Restore a known-good immutable digest or correct narrowly scoped registry access.

**Result to verify**

Validate a cold pull on approved capacity, readiness and current image identity.

**Rollback boundary**

Undo an unintended access expansion or restore prior image reference if the fix fails.

**Follow-up — Why might an older Pod still run?**

It may already have the image and not require a new pull.

**Prevent recurrence**

Use immutable release digests, preflight pull tests and scoped registry credentials.

[Commands and interpretation](../cheatsheets/kubernetes.md#case-kb404)

*References:* P0 · Original scenario · [images](https://kubernetes.io/docs/concepts/containers/images/) · [debug pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/) · [secret](https://kubernetes.io/docs/concepts/configuration/secret/) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)

<a name="kb405"></a>
### 4. A container is killed during peak load. How would you investigate memory?

**Situation and task**

A service loses replicas during traffic peaks. Verify container termination reason and whether the failure is isolated or node-wide.

**Action**

Inspect last termination, resource requests and limits, node conditions and historical workload memory metrics. Compare against traffic, concurrency and deployment changes. Fix an application regression or reduce concurrency; increase a limit only after checking node headroom and expected behavior.

**Result to verify**

Verify memory trend, absence of new kills and end-to-end latency under representative load.

**Rollback boundary**

Restore prior safe worker settings or compatible image if latency, queues or new OOMs worsen.

**Follow-up — Is current kubectl top enough?**

No; it is a point-in-time measurement and requires metrics availability.

**Prevent recurrence**

Set measured budgets, load tests and alerts before reaching failure thresholds.

[Commands and interpretation](../cheatsheets/kubernetes.md#case-kb405)

*References:* P0 · Original scenario · [manage resources containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/) · [pod qos](https://kubernetes.io/docs/concepts/workloads/pods/pod-qos/) · [node pressure eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/) · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/)

<a name="kb406"></a>
### 5. A rollout never finishes even though the manifest was accepted. How do you proceed?

**Situation and task**

Deployment rollout status times out. Identify the running revision, desired replicas and last healthy version.

**Action**

Inspect Deployment conditions and ReplicaSets, then compare pending or unready Pods with old ones. Check surge capacity, image, admission and probes. Pause or restore a confirmed compatible version before touching probe semantics; fix one identified failure first.

**Result to verify**

Verify desired/available replicas, rollout status and user metrics beyond observer timeout.

**Rollback boundary**

Restore previous Pod template if new revision harms availability and data compatibility permits it.

**Follow-up — Does rollout status timeout cancel the update?**

No; the observer exits, not the controller operation.

**Prevent recurrence**

Set readiness gates, capacity calculations and post-release checks.

[Commands and interpretation](../cheatsheets/kubernetes.md#case-kb406)

*References:* P0 · Original scenario · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [kubectl_rollout_status](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_rollout/kubectl_rollout_status/) · [liveness readiness startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/) · [manage resources containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)

<a name="kb415"></a>
### 6. A node is NotReady and applications are failing. What is the safe incident approach?

**Situation and task**

Impact spans Pods on one node. Determine failure duration, node conditions and healthy capacity.

**Action**

Compare provider health and kubelet/runtime evidence with Ready condition, heartbeats and pressure. Identify impacted workloads and capacity, protect stateful storage and coordinate with infrastructure owners. Repair node or safely replace capacity using the agreed procedure; avoid force deletion while ownership uncertain.

**Result to verify**

Verify stable Ready state or replacement capacity, workload readiness and service metrics.

**Rollback boundary**

Stop if healthy capacity falls or stateful safety cannot be confirmed.

**Follow-up — Does NotReady specify the exact failure cause?**

No; inspect condition reason, kubelet/runtime and provider health.

**Prevent recurrence**

Maintain node alerts, tested maintenance and failure-domain distribution.

[Commands and interpretation](../cheatsheets/kubernetes.md#case-kb415)

*References:* P0 · Original scenario · [nodes](https://kubernetes.io/docs/concepts/architecture/nodes/) · [debug cluster](https://kubernetes.io/docs/tasks/debug/debug-cluster/) · [node pressure eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/) · [safely drain node](https://kubernetes.io/docs/tasks/administer-cluster/safely-drain-node/) · [configure pdb](https://kubernetes.io/docs/tasks/run-application/configure-pdb/)

<a name="kb416"></a>
### 7. HPA doesn't increase Pods even though CPU is high. How do you investigate?

**Situation and task**

Traffic and latency rise while replica count stays fixed. Check target and whether metrics are valid.

**Action**

Inspect HPA conditions and metric values, target reference, CPU requests for utilization metrics, min/max settings and current desired replicas. If it already wants more but Pods Pending, investigate capacity. Fix the confirmed metric/request or scaling bound through a reviewed change.

**Result to verify**

Verify HPA desired replicas track demand, scheduled ready replicas, recovery latency and downstream health.

**Rollback boundary**

Restore previous autoscaling bounds if instability or downstream overload occurs.

**Follow-up — Can missing requests affect CPU scaling?**

Yes, utilization-based metrics depend on requests.

**Prevent recurrence**

Alert on missing metrics and capacity; load-test autoscaling with dependency limits.

[Commands and interpretation](../cheatsheets/kubernetes.md#case-kb416)

*References:* P0 · Original scenario · [horizontal pod autoscale](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/) · [manage resources containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/) · [scheduling eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/)

<a name="kb417"></a>
### 8. A service remains slow after scaling replicas. Where do you look?

**Situation and task**

More replicas exist but latency has not improved. Verify traffic distribution and which bottleneck remains.

**Action**

Check application latency, ready endpoints, request distribution, placement, CPU/memory and saturation of shared dependencies. If Pods wait for the same database or storage, scaling may create more contention. Test the smallest targeted mitigation and monitor service metrics.

**Result to verify**

Confirm representative requests, throughput, error rate and downstream utilization.

**Rollback boundary**

Restore previous concurrency or replica configuration if error rate, queue or dependency load worsens.

**Follow-up — Does every replica receive exactly equal traffic?**

No; load distribution can depend on connections and dataplane behavior.

**Prevent recurrence**

Set end-to-end scaling criteria and dependency capacity limits.

[Commands and interpretation](../cheatsheets/kubernetes.md#case-kb417)

*References:* P0 · Original scenario · [horizontal pod autoscale](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/) · [manage resources containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [endpoint slices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/) · [topology spread constraints](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/)

<a name="kb419"></a>
### 9. A node drain is blocked by eviction errors. How do you proceed?

**Situation and task**

Node maintenance is stalled because some Pods cannot be evicted. Determine required availability and maintenance window.

**Action**

Inspect PDB allowed disruptions, workload replicas, capacity, local storage and stateful topology. Add healthy capacity or wait for recovery under policy. Coordinate with the owner for a reviewed change if the budget truly needs revision; don't bypass the eviction protection casually.

**Result to verify**

Confirm workloads rescheduled and healthy, node maintenance status and original budget restored.

**Rollback boundary**

Abort maintenance if minimum service capacity or data safety would be violated.

**Follow-up — Does cordon itself evict existing Pods?**

No; it marks the node unschedulable for ordinary scheduling.

**Prevent recurrence**

Rehearse drains and ensure realistic budgets and capacity.

[Commands and interpretation](../cheatsheets/kubernetes.md#case-kb419)

*References:* P0 · Original scenario · [configure pdb](https://kubernetes.io/docs/tasks/run-application/configure-pdb/) · [safely drain node](https://kubernetes.io/docs/tasks/administer-cluster/safely-drain-node/) · [statefulset](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/) · [nodes](https://kubernetes.io/docs/concepts/architecture/nodes/)

**Tricky questions**

<a name="kb502"></a>
### 10. If a Deployment is created successfully, can I assume Pods exist?

**Interview answer**

No. The API accepted the resource, which causes controllers to reconcile asynchronously. Admission may reject the generated Pods, desired replicas could be zero, or scheduling may fail. I inspect Deployment and ReplicaSet status and events before checking individual Pods. This avoids searching for a Pod that has never been created.

**Follow-up — What if there are no Pods at all?**

Inspect controller conditions, replica count and failed creation/admission events.

*References:* P1 · Documentation-based · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [kubernetes objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/kubernetes-objects/) · [scheduling eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/)

<a name="kb504"></a>
### 11. Can deleting a managed Pod permanently scale the application down?

**Interview answer**

No. The owning controller compares actual and desired replicas and normally creates a replacement. The underlying reason may persist if the same broken template is used. To scale a Deployment intentionally, change its declared replica count via the correct source of truth, accounting for HPA or GitOps ownership.

**Follow-up — What about a standalone Pod?**

Without a higher-level controller it may not be recreated automatically.

*References:* P1 · Documentation-based · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [replicaset](https://kubernetes.io/docs/concepts/workloads/controllers/replicaset/) · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/)

<a name="kb506"></a>
### 12. If a container crashes, does Kubernetes always create a new Pod?

**Interview answer**

Not always. The kubelet may restart a container inside the same Pod depending on restartPolicy and workload behavior. The Pod UID can stay the same while restart count rises. A controller can create another Pod when the original is removed or terminal and desired state requires replacement. I distinguish these two processes when debugging.

**Follow-up — What resource identifies a particular Pod instance?**

The Pod UID, not only its name.

*References:* P1 · Documentation-based · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [job](https://kubernetes.io/docs/concepts/workloads/controllers/job/)

<a name="kb508"></a>
### 13. Does increasing CPU requests immediately give an app more CPU throughput?

**Interview answer**

Not necessarily. Requests affect scheduling and CPU share under contention, but raising them alone does not fix a serial bottleneck, dependency slowdown or a configured CPU limit. It may make Pods harder to place. I measure throttling, utilization, latency and capacity before changing resource settings.

**Follow-up — Can CPU use exceed its request?**

Yes, subject to available resources and any configured limit.

*References:* P1 · Documentation-based · [manage resources containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/) · [scheduling eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/)

<a name="kb509"></a>
### 14. Is an OOMKilled container always evidence that the whole node ran out of memory?

**Interview answer**

No. A container can meet its cgroup memory limit while the node still has capacity. Conversely, node-wide memory pressure may cause eviction or kernel OOM behavior. I compare container limit, actual usage, node conditions and termination evidence before deciding whether this is workload-specific or infrastructure-wide.

**Follow-up — Should I simply remove the memory limit?**

No; evaluate application memory, node safety and reliability requirements first.

*References:* P1 · Documentation-based · [manage resources containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/) · [node pressure eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/) · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/)

<a name="kb510"></a>
### 15. Does having three replicas guarantee they run on three nodes?

**Interview answer**

No. A Deployment declares replica count, not mandatory distribution. The scheduler considers resource fit, policies and placement rules; several Pods may share a node. To reduce correlated failure I design topology spread or anti-affinity and verify node and zone distribution. Strict constraints may leave replicas Pending when capacity is limited.

**Follow-up — Do replicas on different nodes guarantee different zones?**

No; zone constraints require explicit design and suitable labels/capacity.

*References:* P1 · Documentation-based · [topology spread constraints](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/) · [assign pod node](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [nodes](https://kubernetes.io/docs/concepts/architecture/nodes/)

<a name="kb511"></a>
### 16. Can HPA and a GitOps controller disagree over replica count?

**Interview answer**

Yes. HPA adjusts target scale while a declarative system that continually enforces a conflicting replica value may interfere. I establish the desired field ownership and GitOps behavior, rather than setting replicas repeatedly by hand. Exact reconciliation semantics depend on the implementation and policies. I verify actual scaling under load.

**Follow-up — What should be the source of truth for replica count if HPA owns it?**

Coordinate declarative configuration so the autoscaler's runtime changes aren't repeatedly overwritten.

*References:* P1 · Documentation-based · [horizontal pod autoscale](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/) · [server side apply](https://kubernetes.io/docs/reference/using-api/server-side-apply/) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)

<a name="kb514"></a>
### 17. If the control plane is unavailable, do all running Pods immediately stop?

**Interview answer**

Not necessarily. Existing containers may continue on nodes, depending on runtime, connectivity and workload dependencies. However, scheduling new Pods, updating desired state and many controllers or API-dependent features are impaired. I distinguish control-plane availability from application service availability and avoid assuming the system can safely recover new failure conditions during the outage.

**Follow-up — Can kubectl reliably perform changes without an available API server?**

No; it needs a reachable API server and authorization.

*References:* P1 · Original on a reported topic · [architecture](https://kubernetes.io/docs/concepts/architecture/) · [components](https://kubernetes.io/docs/concepts/overview/components/) · [nodes](https://kubernetes.io/docs/concepts/architecture/nodes/) · [E59](../research/INTERVIEW-EXPERIENCES.md#e59)

<a name="kb516"></a>
### 18. Does a PDB guarantee no downtime during a node failure?

**Interview answer**

No. PDB controls certain voluntary evictions and limits disruptions under its policy. An unplanned node failure can still take workloads offline; budgets are not automatic multi-zone placement or replica recovery. I use replica distribution, spare capacity, application failover and service-level checks alongside a PDB.

**Follow-up — What protects against a single-node failure?**

Appropriate independent replicas with enough capacity and healthy dependencies, subject to workload design.

*References:* P1 · Documentation-based · [configure pdb](https://kubernetes.io/docs/tasks/run-application/configure-pdb/) · [nodes](https://kubernetes.io/docs/concepts/architecture/nodes/) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)

<a name="kb518"></a>
### 19. Can a PodDisruptionBudget fix an unhealthy Deployment rollout?

**Interview answer**

No. It addresses certain voluntary disruptions, not the rollout controller’s update process or health checks. A bad image, readiness failure or insufficient capacity must be diagnosed in the Deployment and its Pods. I separately review update strategy and disruption budget so they do not create conflicting operational expectations.

**Follow-up — What settings control Deployment rolling update behavior?**

maxSurge and maxUnavailable in the rolling update strategy.

*References:* P1 · Documentation-based · [configure pdb](https://kubernetes.io/docs/tasks/run-application/configure-pdb/) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [liveness readiness startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)

<a name="kb520"></a>
### 20. Would adding tolerations solve every taint-related Pending Pod?

**Interview answer**

No. Toleration removes one scheduling barrier, but resources, other taints, affinity, storage topology and policy may still prevent placement. It can also accidentally allow workloads onto nodes reserved for critical or special tasks. I use targeted tolerations only after identifying the intended node class, and combine them with placement constraints where necessary.

**Follow-up — Does a toleration force a Pod to the tainted node?**

No.

*References:* P1 · Documentation-based · [taint and toleration](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/) · [assign pod node](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/) · [manage resources containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/) · [scheduling eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/)

<a name="topic-2"></a>
## 2. Service routing and network failures

**Scenarios**

<a name="kb401"></a>
### 21. Pods are Running but a Service has no usable endpoints. What do you do?

**Situation and task**

Users report a cluster-internal API failing even though Pods show Running. Confirm namespace, service and whether any backends are usable.

**Action**

Compare the Service selector and Pod labels, inspect EndpointSlice conditions and check readiness and target ports. Canary only the confirmed selector or probe correction; do not route unrelated workloads to the service.

**Result to verify**

Verify ready endpoints and a real in-cluster request through the Service.

**Rollback boundary**

Restore the previous manifest if it routes traffic to unintended Pods or increases failures.

**Follow-up — What if valid endpoints exist but traffic still fails?**

Check app listener, targetPort, DNS, Service dataplane and policy between the actual caller and destination.

**Prevent recurrence**

Keep a selector and port contract test, readiness check and deployment preflight.

[Commands and interpretation](../cheatsheets/kubernetes.md#case-kb401)

*References:* P0 · Original scenario · [service](https://kubernetes.io/docs/concepts/services-networking/service/) · [labels](https://kubernetes.io/docs/concepts/overview/working-with-objects/labels/) · [endpoint slices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/) · [liveness readiness startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/) · [debug service](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/)

<a name="kb407"></a>
### 22. An app responds on localhost in its container but Service requests time out. What would you check?

**Situation and task**

The application has local health but remote Pod callers fail. Determine if port mapping or network path is the difference.

**Action**

Inspect the actual listener or runtime configuration. Check whether the app binds only loopback, Service targetPort and endpoints, then test from an authorized caller. Configure the appropriate bind address and preserve intended external exposure; do not simply expose extra ports.

**Result to verify**

Verify both representative Service request and access restrictions.

**Rollback boundary**

Restore previous listener configuration if unintended networks gain access or critical requests fail.

**Follow-up — Does declaring containerPort change the app bind address?**

No; it is descriptive/API metadata, not a listener.

**Prevent recurrence**

Include a network-path integration test independent of localhost health.

[Commands and interpretation](../cheatsheets/kubernetes.md#case-kb407)

*References:* P0 · Original scenario · [service](https://kubernetes.io/docs/concepts/services-networking/service/) · [debug service](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/) · [services networking](https://kubernetes.io/docs/concepts/services-networking/) · [endpoint slices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/)

<a name="kb408"></a>
### 23. DNS resolution fails only from one namespace. How do you isolate it?

**Situation and task**

The same Service is reachable from another namespace. Confirm requested name and actual client identity.

**Action**

Compare fully qualified Service name, Pod DNS settings, CoreDNS Service and DNS policy. Check whether egress NetworkPolicy blocks DNS, with UDP and TCP needs considered. Use an approved known client with same policy context rather than editing DNS cluster-wide.

**Result to verify**

Resolve the same name and execute the original allowed application request.

**Rollback boundary**

Revert narrow policy or DNS configuration change if unrelated service resolution breaks.

**Follow-up — What if an IP works but the name fails?**

This strongly suggests resolution or naming, not proof that every network path works.

**Prevent recurrence**

Add namespace DNS smoke tests and explicit dependency egress rules.

[Commands and interpretation](../cheatsheets/kubernetes.md#case-kb408)

*References:* P0 · Original scenario · [dns pod service](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/) · [network policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/) · [services networking](https://kubernetes.io/docs/concepts/services-networking/) · [debug service](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/)

<a name="kb409"></a>
### 24. An Ingress returns 502 or 503. How do you trace the problem?

**Situation and task**

External request reaches the Ingress address but returns an upstream error. Establish affected host/path and controller implementation.

**Action**

Check IngressClass, routing rule, TLS and controller events/logs, then Service endpoints and target ports. Test the backend from an approved client. Compare application logs and readiness. Correct the confirmed host/path, port or unhealthy backend; avoid globally disabling TLS or health checking.

**Result to verify**

Verify requested host, path, certificate when relevant, and representative application request.

**Rollback boundary**

Restore previous rule or release if unrelated paths or hosts break.

**Follow-up — Does 503 always mean no endpoints?**

No; exact status semantics depend on the controller and upstream behavior.

**Prevent recurrence**

Use controller-specific routing tests and canary health gates.

[Commands and interpretation](../cheatsheets/kubernetes.md#case-kb409)

*References:* P0 · Original scenario · [ingress](https://kubernetes.io/docs/concepts/services-networking/ingress/) · [service](https://kubernetes.io/docs/concepts/services-networking/service/) · [endpoint slices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/) · [liveness readiness startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/) · [debug service](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/)

<a name="kb410"></a>
### 25. A NetworkPolicy change broke only calls to an external dependency. How do you recover?

**Situation and task**

After a policy rollout, app remains Ready but a specific outbound call fails. Identify the Pod selector and exact dependency.

**Action**

Inspect policies selecting the source, egress allow rules, DNS and dependency destination. Confirm CNI enforcement and whether destination ingress matters. Restore the narrow approved dependency rule on a canary; avoid allow-all egress as a permanent workaround.

**Result to verify**

Run the legitimate dependency request and verify a disallowed path remains blocked.

**Rollback boundary**

Restore previous policy or stop rollout if other prohibited traffic becomes reachable.

**Follow-up — Do NetworkPolicy rules include hostname matching generally?**

Not in core NetworkPolicy; implementation-specific extensions may exist.

**Prevent recurrence**

Maintain an explicit dependency and DNS policy contract with tests.

[Commands and interpretation](../cheatsheets/kubernetes.md#case-kb410)

*References:* P0 · Original scenario · [network policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/) · [services networking](https://kubernetes.io/docs/concepts/services-networking/) · [dns pod service](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/)

<a name="kb423"></a>
### 26. A service has intermittent errors during rolling updates. How do you investigate?

**Situation and task**

Error rate spikes only while Pods are replaced. Determine whether errors precede readiness or follow termination.

**Action**

Compare rollout timeline with readiness, terminating EndpointSlice records, application startup and shutdown logs and connection draining. Check capacity under surge/unavailable constraints. Canary a corrected readiness/startup or graceful termination change; tune only against observed times.

**Result to verify**

Verify a representative rollout with continuous allowed traffic, error and latency metrics.

**Rollback boundary**

Restore previous rollout settings or compatible revision if availability worsens.

**Follow-up — Is a passing readiness probe proof an app will process every request?**

No; probe quality and dependency behavior matter.

**Prevent recurrence**

Exercise graceful shutdown and rolling updates in staging under load.

[Commands and interpretation](../cheatsheets/kubernetes.md#case-kb423)

*References:* P0 · Original scenario · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [liveness readiness startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/) · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) · [endpoint slices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/)

**Tricky questions**

<a name="kb503"></a>
### 27. Does a Running Pod prove that the Service works?

**Interview answer**

No. Running describes the Pod phase, while traffic requires a compatible Service selector, usable endpoint, target listener and network policy path. A Pod may be Running but unready, or ready with incorrect routing. I check conditions and endpoints and verify the actual request from an authorized caller.

**Follow-up — Can an application be Running while failing readiness?**

Yes.

*References:* P1 · Original on a reported topic · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) · [service](https://kubernetes.io/docs/concepts/services-networking/service/) · [liveness readiness startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/) · [endpoint slices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/) · [E59](../research/INTERVIEW-EXPERIENCES.md#e59)

<a name="kb505"></a>
### 28. Does a Service use a Pod's containerPort field to choose its backends?

**Interview answer**

No. The selector chooses Pods through labels. targetPort determines backend port and can reference a named container port. The application must actually listen on that port; declaring it does not launch a listener. A Service may have endpoints that still fail to accept connections, so I verify the expected listener.

**Follow-up — Can a numeric targetPort work without containerPort declared?**

Yes, if the process listens on the intended port.

*References:* P1 · Original on a reported topic · [service](https://kubernetes.io/docs/concepts/services-networking/service/) · [labels](https://kubernetes.io/docs/concepts/overview/working-with-objects/labels/) · [pods](https://kubernetes.io/docs/concepts/workloads/pods/) · [E57](../research/INTERVIEW-EXPERIENCES.md#e57)

<a name="kb507"></a>
### 29. Do labels that match a Service always imply all selected backends receive traffic?

**Interview answer**

Not necessarily. EndpointSlice conditions, readiness and implementation-specific options affect eligibility. A matching Pod can be unready, terminating or have no usable network path. The service may also deliberately publish not-ready addresses. I inspect the endpoint conditions and the configured routing behavior.

**Follow-up — Which property can publish not-ready addresses?**

Service publishNotReadyAddresses, used only when justified.

*References:* P1 · Documentation-based · [service](https://kubernetes.io/docs/concepts/services-networking/service/) · [endpoint slices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/) · [liveness readiness startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)

<a name="kb512"></a>
### 30. If two policies select a Pod can the second policy deny traffic allowed by the first?

**Interview answer**

Core NetworkPolicy is additive, so allowed traffic for a direction is the union of applicable policies. A restrictive rule in another policy does not subtract an existing allow. Both isolated source egress and destination ingress must permit a relevant connection. I inspect all selecting policies before assuming a denial applies.

**Follow-up — What if the CNI doesn't implement NetworkPolicy?**

The core object alone cannot guarantee traffic restriction.

*References:* P1 · Documentation-based · [network policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/)

<a name="kb515"></a>
### 31. Is the Kubernetes API server the same as CoreDNS?

**Interview answer**

No. API server provides the cluster management interface. CoreDNS commonly serves DNS records needed by workloads and uses cluster information to resolve Service and Pod names as configured. A failure of either can have overlapping symptoms but different impact. I check API calls and DNS requests independently.

**Follow-up — Can DNS failure break an app even when kubectl works?**

Yes.

*References:* P1 · Documentation-based · [architecture](https://kubernetes.io/docs/concepts/architecture/) · [dns pod service](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/) · [components](https://kubernetes.io/docs/concepts/overview/components/)

<a name="topic-3"></a>
## 3. Configuration, storage and state safety

**Scenarios**

<a name="kb411"></a>
### 32. A Pod won't start because a Secret or ConfigMap reference is wrong. What now?

**Situation and task**

A replica reports configuration error or mount failure. Preserve service capacity and identify the resource and required key without revealing values.

**Action**

Review Pod events and manifest references, confirm exact names, namespace, optional flag and key names through approved non-value metadata inspection. Restore the correct reference or approved configuration version and deploy to a canary. Do not print Secret contents into tickets.

**Result to verify**

Verify new Pod starts and expected application behavior without exposing credentials.

**Rollback boundary**

Return to prior known-compatible manifest or config if startup still fails.

**Follow-up — Will creating a missing object always fix a running Pod's env?**

New container starts can consume the reference, but an existing running process does not update env automatically.

**Prevent recurrence**

Validate configuration schemas and required key names during CI.

[Commands and interpretation](../cheatsheets/kubernetes.md#case-kb411)

*References:* P0 · Original scenario · [secret](https://kubernetes.io/docs/concepts/configuration/secret/) · [configmap](https://kubernetes.io/docs/concepts/configuration/configmap/) · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) · [debug pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/)

<a name="kb412"></a>
### 33. A config update was accepted but the application still uses the old value. Why?

**Situation and task**

A safe intended configuration change appears unchanged in running service. Determine whether the Pod consumes env, projected volume or subPath.

**Action**

Trace reference method and application reload mechanism. Environment values generally require restarting the workload through an approved rollout, mounted files update asynchronously except subPath, and apps may cache values. Confirm correct version metadata and canary the appropriate reload or rollout.

**Result to verify**

Check expected user-facing behavior and stable service health, not raw secret values.

**Rollback boundary**

Restore prior approved config and workload version if the new behavior or rollback criteria fail.

**Follow-up — Does a projected file update mean app reloaded?**

No; application must reread it or reload through its supported mechanism.

**Prevent recurrence**

Specify configuration rollout/reload contract and versioned manifests.

[Commands and interpretation](../cheatsheets/kubernetes.md#case-kb412)

*References:* P0 · Original scenario · [configmap](https://kubernetes.io/docs/concepts/configuration/configmap/) · [secret](https://kubernetes.io/docs/concepts/configuration/secret/) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [volumes](https://kubernetes.io/docs/concepts/storage/volumes/)

<a name="kb413"></a>
### 34. A PVC is stuck Pending. How do you troubleshoot storage?

**Situation and task**

A stateful workload cannot start; a claim is unbound. Confirm namespace, expected class and topology.

**Action**

Inspect claim events, StorageClass parameters, volumeBindingMode, provisioner health and node placement. WaitForFirstConsumer can legitimately postpone binding until a schedulable Pod exists. Correct the proven topology or class issue using an approved storage plan; do not delete claims with potential data.

**Result to verify**

Verify PVC bound to intended volume, Pod mounted it and a safe application-level check succeeds.

**Rollback boundary**

Stop changes if binding risks a wrong volume or data loss; use an approved recovery plan rather than automatic deletion.

**Follow-up — Does a Pending PVC always indicate failed provisioning?**

No; delayed binding may be expected.

**Prevent recurrence**

Preflight storage class, quotas, zones and backup strategy.

[Commands and interpretation](../cheatsheets/kubernetes.md#case-kb413)

*References:* P0 · Original scenario · [persistent volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/) · [storage classes](https://kubernetes.io/docs/concepts/storage/storage-classes/) · [statefulset](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/) · [debug pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/)

<a name="kb414"></a>
### 35. A StatefulSet Pod is stuck terminating after a node outage. What would you do?

**Situation and task**

A stateful writer is associated with an unreachable node. The priority is avoiding simultaneous writers while restoring availability.

**Action**

Check node/provider health, Pod deletion timestamp, storage attachment and controller events. Escalate uncertain ownership to infrastructure and data owners; verify the old process is stopped or fenced before any approved force recovery. Follow provider-specific volume attach/detach and application failover procedure.

**Result to verify**

Verify single active writer, volume attachment, data consistency and real read/write test under authorized controls.

**Rollback boundary**

Do not proceed with new writer if fencing or storage state is uncertain.

**Follow-up — Why not force delete immediately?**

The old process may still write even after API object removal.

**Prevent recurrence**

Document fencing, failover and recovery drills.

[Commands and interpretation](../cheatsheets/kubernetes.md#case-kb414)

*References:* P0 · Original scenario · [statefulset](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/) · [persistent volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/) · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) · [nodes](https://kubernetes.io/docs/concepts/architecture/nodes/) · [safely drain node](https://kubernetes.io/docs/tasks/administer-cluster/safely-drain-node/)

<a name="kb420"></a>
### 36. A kubectl rollout undo succeeds but users still see errors. Why?

**Situation and task**

A prior Pod template has been restored yet service remains impaired. Determine what changed outside that template.

**Action**

Verify image digest and ready endpoints of rollback replicas, compare external config, Secret versions, database migrations and routing. A rollback cannot automatically reverse schema or side effects. Coordinate with data and release owners; consider an approved forward fix if old binary and current data are incompatible.

**Result to verify**

Run user transaction, data consistency checks and service telemetry after compatible restoration.

**Rollback boundary**

Stop rollback if schema compatibility or data integrity is uncertain.

**Follow-up — Does rollout undo restore every object from the old release?**

No; it restores a retained workload revision, not arbitrary related resources.

**Prevent recurrence**

Design backward-compatible changes and record release dependency versions.

[Commands and interpretation](../cheatsheets/kubernetes.md#case-kb420)

*References:* P0 · Original scenario · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [kubectl_rollout_status](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_rollout/kubectl_rollout_status/) · [configmap](https://kubernetes.io/docs/concepts/configuration/configmap/) · [persistent volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)

**Tricky questions**

<a name="kb501"></a>
### 37. Does a Secret update always reach a running app?

**Interview answer**

No. Environment values need new processes, projected volumes update asynchronously and subPath mounts do not receive automatic Secret updates. In addition, a program may cache a file even after the mount reflects the new data. I inspect how the Pod consumes the Secret and use a safe application reload or reviewed rollout, then verify behavior without logging credentials.

**Follow-up — Does a normal mounted Secret volume always require a Pod restart?**

Not necessarily; the application needs to reread the updated data.

*References:* P1 · Documentation-based · [secret](https://kubernetes.io/docs/concepts/configuration/secret/) · [configmap](https://kubernetes.io/docs/concepts/configuration/configmap/) · [volumes](https://kubernetes.io/docs/concepts/storage/volumes/)

<a name="kb513"></a>
### 38. Is a Kubernetes Secret encrypted simply because it is base64 encoded?

**Interview answer**

No. Base64 converts bytes into a textual representation and is easily reversible. Kubernetes Secrets require appropriate access restrictions, encryption at rest where configured and controlled distribution. I avoid committing plaintext or base64 secrets to repositories and avoid logging their contents. The application's runtime access also needs protection.

**Follow-up — Can everyone with a namespace read every Secret automatically?**

No; authorization depends on permissions, but workload creation rights may indirectly provide access.

*References:* P1 · Documentation-based · [secret](https://kubernetes.io/docs/concepts/configuration/secret/) · [encrypt data](https://kubernetes.io/docs/tasks/administer-cluster/encrypt-data/) · [rbac](https://kubernetes.io/docs/reference/access-authn-authz/rbac/)

<a name="kb517"></a>
### 39. Is a PVC bound proof that storage is available to the application?

**Interview answer**

No. Binding links a claim to a volume, but kubelet and storage driver still need to attach and mount it successfully. Permissions, topology, driver failure or conflicting attachment can prevent the application from accessing the data. I inspect mount events and validate the expected path using a safe application-level check.

**Follow-up — Can a PVC remain Bound while a Pod is Pending?**

Yes, scheduling or mounting may still fail.

*References:* P1 · Documentation-based · [persistent volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/) · [storage classes](https://kubernetes.io/docs/concepts/storage/storage-classes/) · [volumes](https://kubernetes.io/docs/concepts/storage/volumes/) · [debug pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/)

<a name="kb521"></a>
### 40. Does rolling back a Deployment recover data written by a broken version?

**Interview answer**

No. The workload revision concerns its Pod template, not undoing writes or restoring database state. A rollback may worsen the incident if schemas are incompatible. I validate the prior artifact's data compatibility and coordinate database recovery separately, using backups or approved corrective migration if needed.

**Follow-up — What is a safer release design?**

Backward-compatible migration and explicit data recovery procedures.

*References:* P1 · Documentation-based · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [persistent volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/) · [statefulset](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/)

<a name="topic-4"></a>
## 4. Access, scheduled work and release validation

**Scenarios**

<a name="kb418"></a>
### 41. A deployment creation is rejected with Forbidden. What would you check?

**Situation and task**

An automated deploy fails before Pods appear. Determine if authorization or admission rejected the object.

**Action**

Inspect exact API error and requesting identity; check permission for the precise verb/resource/namespace and see whether quota, Pod Security or another admission policy denied the request. Correct the manifest or request narrow approved access. Never grant cluster-admin merely to make a pipeline pass.

**Result to verify**

Rerun approved deploy and verify intended resource and access boundaries.

**Rollback boundary**

Revert accidental permissions or policy exceptions and confirm least privilege.

**Follow-up — Does Forbidden always mean RBAC failure?**

No; admission policy can also reject a request.

**Prevent recurrence**

Test manifests and service-account permissions in preflight.

[Commands and interpretation](../cheatsheets/kubernetes.md#case-kb418)

*References:* P0 · Original scenario · [rbac](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) · [resource quotas](https://kubernetes.io/docs/concepts/policy/resource-quotas/) · [pod security admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/) · [kubectl_auth_can i](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_auth/kubectl_auth_can-i/) · [kubernetes objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/kubernetes-objects/)

<a name="kb421"></a>
### 42. A CronJob produces duplicate or overlapping work. How would you handle it?

**Situation and task**

Scheduled data processing may run concurrently or more than once. Establish timestamps, job identities and business impact before rerunning anything.

**Action**

Review CronJob concurrencyPolicy, missed starts, Job retries and external side effects. Ensure jobs are idempotent or use an appropriate external uniqueness mechanism. Suspend or adjust schedule only with approved impact plan, then test behavior on synthetic data.

**Result to verify**

Confirm expected schedule runs, no duplicate side effects and correct processing results.

**Rollback boundary**

Restore schedule or policy if required work is skipped; avoid deleting evidence or undoing data without owner approval.

**Follow-up — Does Forbid guarantee exactly-once processing?**

No; it prevents overlapping Jobs from the same CronJob according to controller behavior, not all duplicate effects.

**Prevent recurrence**

Record job IDs, idempotency and alert on backlog or missed runs.

[Commands and interpretation](../cheatsheets/kubernetes.md#case-kb421)

*References:* P0 · Original scenario · [cron jobs](https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/) · [job](https://kubernetes.io/docs/concepts/workloads/controllers/job/)

<a name="kb422"></a>
### 43. kubectl logs shows nothing for a Pod that never became Ready. What next?

**Situation and task**

A release fails during initialization and logs from the main container are empty. Establish whether the container ever started.

**Action**

Review describe events and status for scheduling, image pull, mounts, init containers and sandbox creation. Select correct container and previous logs if retained. Check configured log sink and timestamps. Fix the confirmed failure rather than restarting to create logs.

**Result to verify**

Verify main process starts, expected logs appear safely and readiness plus client checks pass.

**Rollback boundary**

Restore previous manifest if correction causes additional startup failures.

**Follow-up — Can a not-started container have useful app logs?**

No; events or init container logs may be the only local clue.

**Prevent recurrence**

Centralize logs and monitor startup events and initialization errors.

[Commands and interpretation](../cheatsheets/kubernetes.md#case-kb422)

*References:* P0 · Original scenario · [debug pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/) · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) · [kubectl_logs](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_logs/) · [init containers](https://kubernetes.io/docs/concepts/workloads/pods/init-containers/) · [E58](../research/INTERVIEW-EXPERIENCES.md#e58)

**Tricky questions**

<a name="kb519"></a>
### 44. If a helm or kubectl command succeeds, does that prove production traffic is healthy?

**Interview answer**

No. Accepted desired state or completed command is not a guarantee that an actual customer request succeeds. Even a successful rollout status reports the controller's observed criteria, which can differ from application semantics. I check intended revision or digest and repeat a representative transaction with telemetry before declaring the release successful.

**Follow-up — What if rollout status succeeds but readiness probe is weak?**

Improve the health contract and keep independent functional verification.

*References:* P1 · Documentation-based · [kubernetes objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/kubernetes-objects/) · [kubectl_rollout_status](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_rollout/kubectl_rollout_status/) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [service](https://kubernetes.io/docs/concepts/services-networking/service/)

## Labs

These are intentionally synthetic and spoiler-aware. The runnable Python fixture is `scripts/kubernetes-fixtures.py` and requires Python 3 and PyYAML (install into an isolated Python virtual environment before running if not already available). Run it from the repository root:

```bash
python3 scripts/kubernetes-fixtures.py
```

The final line is `pass: 11 assertions across 3 offline fixtures`. It never contacts a cluster. Use a disposable authorized local Kubernetes cluster separately for practical verification; do not apply example resources to production.

### Lab 1 · Follow the Service path

Predict which Pods match a Service selector, which are ready, and what the named targetPort resolves to. Run the fixture only after stating the answer. It models simple label matching and readiness, not full EndpointSlice implementation behavior. For example, publishNotReadyAddresses can override readiness publication and a terminating endpoint may still be serving; see [EndpointSlices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/).

**Expected result**

Two match, one is Ready, and port name `http` resolves to 8080 on the healthy example. Changing the selector to a missing value yields none. Independently verify in a sandbox cluster with matching labels, `kubectl get endpointslices` and a real permitted client request.


### Lab 2 · Predict resource fit

A hypothetical node has 1000m CPU and 1024 MiB memory remaining after accounted requests. Predict whether a 500m CPU / 512 MiB request fits this limited model. Then change the remaining CPU to 400m or memory to 256 MiB. Explain why this does not prove schedulability when taints, topology, quotas and volume constraints exist.

**Expected result**

First case fits; next two fail respectively on CPU and memory. Real scheduling additionally evaluates constraints.


### Lab 3 · Triage before changing anything

Given Pending, CrashLoopBackOff, Running but unready, and Running and Ready observations, decide the next safe evidence to collect. Explain why the fourth case still needs an actual request path test.

**Expected result**

Inspect scheduling/setup events; inspect previous logs and last termination; inspect readiness and serving endpoints; verify real request path. The synthetic fixture asserts these classifications only, not diagnosis correctness under real cluster conditions.


### Lab 4 · Service reachability in a disposable local cluster (not executed)

Use a dedicated minikube profile and namespace, a trusted small sample HTTP image, a Deployment and ClusterIP Service. Observe Pods, EndpointSlices and a permitted local client response; deliberately change only your Service selector, predict the failure and restore it. Acceptance: matching ready endpoints and a successful client request return after restoration. Clean up only your own lab namespace/profile. No external load balancer or real cloud resource is needed. Follow [official Service learning material](https://kubernetes.io/docs/tutorials/kubernetes-basics/expose/expose-intro/) and the [lab safety guide](../learning/LAB-SAFETY.md).

[Home](../README.md) · [Concepts](kubernetes.md) · [Scenarios and tricky](kubernetes-scenarios-and-tricky.md) · [Debug](../cheatsheets/kubernetes.md)
