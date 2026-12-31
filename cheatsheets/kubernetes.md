# Kubernetes · production checks

[Interview round](../interview-questions/kubernetes.md) · [Home](../README.md) · [Safety and rollback](README.md)

[First checks](#first-checks) · [Pod states](#pod-states) · [Service path](#service-path) · [Node](#node)

## First checks

**R** Confirm context, cluster, namespace and permissions. Replace demo, api-abc, api and node-a with confirmed resource names. Events expire. Describe output, logs and manifests may contain sensitive values.

```bash
kubectl config current-context
kubectl -n demo get pods -o wide
kubectl -n demo describe pod api-abc
kubectl -n demo logs api-abc -c api --previous --tail=60
kubectl -n demo logs api-abc -c api --since=10m --tail=60
kubectl -n demo rollout status deployment/api --timeout=15s
```

`-o wide` includes placement. `-c` selects one container. `--previous` looks for its previous terminated instance in the same Pod, if retained. It cannot recover a deleted Pod’s logs. Rollout status timing out stops the observer and does not reverse a deployment.

## Pod states

### Pending

First look at assigned node and scheduling conditions. With no node, read FailedScheduling events for unsatisfied requests, taints, affinity or PVC constraints. With a node, check mounts, sandbox creation, init containers and pulls. **C** Revert a confirmed incompatible scheduling change or restore capacity. Stop if healthy capacity declines. Verify assignment, readiness and actual requests. Include requests and placement in preflight checks.

### ImagePullBackOff

The kubelet is delaying retries. Distinguish manifest missing, permission denied and registry timeout in events. Compare digest, registry host, namespace pull identity and node egress. **C** Restore a known-good digest or narrowly scoped access. Back out any unintended permission expansion. Verify a cold pull and readiness. Preserve immutable release references.

### CrashLoopBackOff

Repeated starts fail and the next attempt is delayed. Inspect last termination, prior logs, command, mounted configuration and startup or liveness events. A readiness failure alone does not restart the container. **C** Test a corrected manifest on one replica. Return to the previous compatible revision if restart counts continue rising. Verify stable readiness through several probe cycles and a real request.

### OOMKilled

Compare memory limits with working-set history, node pressure and recent changes. Requests inform scheduling and are distinct from limits. **C** Cap concurrency or correct a measured memory regression. Restore the previous worker settings if queues rise, and avoid raising limits without checking node headroom. Verify no new kills at peak load and monitor queue length.

## Service path

**R**

```bash
kubectl -n demo get service api -o yaml
kubectl -n demo get pods --show-labels
kubectl -n demo get endpointslices -l kubernetes.io/service-name=api -o yaml
```

For selector-based Services, compare labels, endpoint addresses, readiness conditions, service port and targetPort. With valid endpoints, check the app listener, DNS from the client namespace and policy in both directions. A selectorless Service requires separate endpoint management. **P** Use a bounded, approved read from an existing test client. **C** Restore the verified selector or port mapping and undo it if unrelated Pods receive traffic. Compare Service and direct endpoint behavior after the change.

## Node

**R** `kubectl get nodes` and `kubectl describe node node-a` show Ready, pressure and events. Compare heartbeat age with provider health and kubelet or runtime telemetry. Distinguish an unreachable node from a node explicitly reporting an unhealthy condition.

**C** Before disruption, check spare capacity, disruption budgets, local storage and fencing for stateful workloads. Coordinate recovery with the infrastructure owner. Bring a node back into rotation only after stable Ready status and workload checks. **X** Force deletion can leave a second writer running. Escalate uncertain ownership.

## Technical reading

- [kubectl describe | Kubernetes](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_describe/)
- [kubectl get | Kubernetes](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_get/)
- [kubectl rollout status | Kubernetes](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_rollout/kubectl_rollout_status/)
- [kubectl logs | Kubernetes](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_logs/)
- [Debug Pods | Kubernetes](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/)
- [Debug Services | Kubernetes](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/)
- [Pod Lifecycle | Kubernetes](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/)
- [Images | Kubernetes](https://kubernetes.io/docs/concepts/containers/images/)
- [Liveness, Readiness, and Startup Probes | Kubernetes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)
- [Resource Management for Pods and Containers | Kubernetes](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)
- [Nodes | Kubernetes](https://kubernetes.io/docs/concepts/architecture/nodes/)
- [Service | Kubernetes](https://kubernetes.io/docs/concepts/services-networking/service/)

## Expanded interview incident cards

[Concepts](../interview-questions/kubernetes.md) · [Scenario practice](../interview-questions/kubernetes-scenarios-and-tricky.md)

The earlier production checks above are retained unchanged. The cards below add incident-specific diagnosis and bounded recovery.

R: confirm context, namespace, identity and permissions; sample commands must target an authorized environment and confirmed resource names. Describe/events, logs and manifests can expose sensitive values; avoid retrieving Secret data. P: use only bounded approved request probes. C: reviewed least-disruptive changes with rollback; never delete live storage or force-delete uncertain writers. X: uncertain stateful ownership requires escalation and fencing, not speculative force recovery.

## Find the symptom

- [Pods are Running but a Service has no usable endpoints. What do you do?](#case-kb401)
- [A deployment is stuck with Pods Pending. How do you diagnose it?](#case-kb402)
- [A Pod repeatedly enters CrashLoopBackOff after a release. What is your approach?](#case-kb403)
- [New replicas cannot pull the image and show ImagePullBackOff. What next?](#case-kb404)
- [A container is killed during peak load. How would you investigate memory?](#case-kb405)
- [A rollout never finishes even though the manifest was accepted. How do you proceed?](#case-kb406)
- [An app responds on localhost in its container but Service requests time out. What would you check?](#case-kb407)
- [DNS resolution fails only from one namespace. How do you isolate it?](#case-kb408)
- [An Ingress returns 502 or 503. How do you trace the problem?](#case-kb409)
- [A NetworkPolicy change broke only calls to an external dependency. How do you recover?](#case-kb410)
- [A Pod won't start because a Secret or ConfigMap reference is wrong. What now?](#case-kb411)
- [A config update was accepted but the application still uses the old value. Why?](#case-kb412)
- [A PVC is stuck Pending. How do you troubleshoot storage?](#case-kb413)
- [A StatefulSet Pod is stuck terminating after a node outage. What would you do?](#case-kb414)
- [A node is NotReady and applications are failing. What is the safe incident approach?](#case-kb415)
- [HPA doesn't increase Pods even though CPU is high. How do you investigate?](#case-kb416)
- [A service remains slow after scaling replicas. Where do you look?](#case-kb417)
- [A deployment creation is rejected with Forbidden. What would you check?](#case-kb418)
- [A node drain is blocked by eviction errors. How do you proceed?](#case-kb419)
- [A kubectl rollout undo succeeds but users still see errors. Why?](#case-kb420)
- [A CronJob produces duplicate or overlapping work. How would you handle it?](#case-kb421)
- [kubectl logs shows nothing for a Pod that never became Ready. What next?](#case-kb422)
- [A service has intermittent errors during rolling updates. How do you investigate?](#case-kb423)

## Case KB401

[KB401 · Pods are Running but a Service has no usable endpoints. What do you do?](../interview-questions/kubernetes-scenarios-and-tricky.md#kb401)

**Scope** — Users report a cluster-internal API failing even though Pods show Running. Confirm namespace, service and whether any backends are usable.

**R/P · Evidence and commands** — `kubectl -n demo get svc api -o yaml; kubectl -n demo get pods --show-labels; kubectl -n demo get endpointslices -l kubernetes.io/service-name=api -o wide`

**Interpret** — No selected ready endpoints suggests selector/readiness issues; existing ready endpoints shift focus to ports or network.

**Mitigate · C** — Compare the Service selector and Pod labels, inspect EndpointSlice conditions and check readiness and target ports. Canary only the confirmed selector or probe correction; do not route unrelated workloads to the service.

**Rollback** — Restore the previous manifest if it routes traffic to unintended Pods or increases failures.

**Verify** — Verify ready endpoints and a real in-cluster request through the Service.

**Prevent** — Keep a selector and port contract test, readiness check and deployment preflight.

[service](https://kubernetes.io/docs/concepts/services-networking/service/) · [labels](https://kubernetes.io/docs/concepts/overview/working-with-objects/labels/) · [endpoint slices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/) · [liveness readiness startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/) · [debug service](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/)

## Case KB402

[KB402 · A deployment is stuck with Pods Pending. How do you diagnose it?](../interview-questions/kubernetes-scenarios-and-tricky.md#kb402)

**Scope** — New version cannot become available. Determine whether the Pod has a node assignment and preserve the old healthy replicas.

**R/P · Evidence and commands** — `kubectl -n demo get pod api-abc -o wide; kubectl -n demo describe pod api-abc; kubectl get nodes`

**Interpret** — FailedScheduling with insufficient CPU is evidence of scheduler resource fit, not necessarily real-time CPU exhaustion.

**Mitigate · C** — Inspect Pod describe events and scheduling conditions. Unschedulable indicates requests, taints, affinity, volume binding or capacity; if already assigned, investigate mounts, sandbox setup and image pulls. Correct only the confirmed constraint or add authorized capacity.

**Rollback** — Restore the previous compatible manifest or scheduling constraints if recovery threatens healthy capacity.

**Verify** — Check node assignment, Ready condition and an actual request after the change.

**Prevent** — Model realistic requests and validate placement constraints before rollout.

[scheduling eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/) · [manage resources containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/) · [taint and toleration](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/) · [assign pod node](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/) · [persistent volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/) · [debug pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/)

## Case KB403

[KB403 · A Pod repeatedly enters CrashLoopBackOff after a release. What is your approach?](../interview-questions/kubernetes-scenarios-and-tricky.md#kb403)

**Scope** — A new replica keeps restarting while older replicas may be healthy. Pause further exposure and compare with the prior known-good version.

**R/P · Evidence and commands** — `kubectl -n demo describe pod api-abc; kubectl -n demo logs api-abc -c api --previous --tail=60; kubectl -n demo get deployment api`

**Interpret** — Previous logs are from the previous container in the same Pod when retained; absent logs do not rule out startup errors.

**Mitigate · C** — Inspect events, last termination state and previous container logs, then compare command, config, mounts, image and liveness/startup settings. If the new release causes a deterministic startup error, test the correction on one replica or restore the known-good compatible revision.

**Rollback** — Revert the approved release if errors increase or restart counts continue. Preserve logs and release details first.

**Verify** — Confirm Ready status across several probe cycles, no new abnormal restarts and a real transaction.

**Prevent** — Test startup configuration and dependencies and retain previous logs centrally.

[pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) · [kubectl_logs](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_logs/) · [debug pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [liveness readiness startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)

## Case KB404

[KB404 · New replicas cannot pull the image and show ImagePullBackOff. What next?](../interview-questions/kubernetes-scenarios-and-tricky.md#kb404)

**Scope** — A rollout stalls; older Pods may be running a cached or older image. Find the exact image digest and error before retry.

**R/P · Evidence and commands** — `kubectl -n demo describe pod api-abc; kubectl -n demo get pod api-abc -o jsonpath='{.spec.containers[*].image}'`

**Interpret** — Events distinguish registry permission problems from image absence or network failures.

**Mitigate · C** — Read events for not found, permission denied, rate limiting or timeout. Verify registry path, digest, namespace pull Secret reference and node connectivity without exposing credentials. Restore a known-good immutable digest or correct narrowly scoped registry access.

**Rollback** — Undo an unintended access expansion or restore prior image reference if the fix fails.

**Verify** — Validate a cold pull on approved capacity, readiness and current image identity.

**Prevent** — Use immutable release digests, preflight pull tests and scoped registry credentials.

[images](https://kubernetes.io/docs/concepts/containers/images/) · [debug pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/) · [secret](https://kubernetes.io/docs/concepts/configuration/secret/) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)

## Case KB405

[KB405 · A container is killed during peak load. How would you investigate memory?](../interview-questions/kubernetes-scenarios-and-tricky.md#kb405)

**Scope** — A service loses replicas during traffic peaks. Verify container termination reason and whether the failure is isolated or node-wide.

**R/P · Evidence and commands** — `kubectl -n demo describe pod api-abc; kubectl -n demo top pod api-abc --containers; kubectl describe node node-a`

**Interpret** — Termination reason OOMKilled supports memory diagnosis; elevated node pressure can indicate broader contention.

**Mitigate · C** — Inspect last termination, resource requests and limits, node conditions and historical workload memory metrics. Compare against traffic, concurrency and deployment changes. Fix an application regression or reduce concurrency; increase a limit only after checking node headroom and expected behavior.

**Rollback** — Restore prior safe worker settings or compatible image if latency, queues or new OOMs worsen.

**Verify** — Verify memory trend, absence of new kills and end-to-end latency under representative load.

**Prevent** — Set measured budgets, load tests and alerts before reaching failure thresholds.

[manage resources containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/) · [pod qos](https://kubernetes.io/docs/concepts/workloads/pods/pod-qos/) · [node pressure eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/) · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/)

## Case KB406

[KB406 · A rollout never finishes even though the manifest was accepted. How do you proceed?](../interview-questions/kubernetes-scenarios-and-tricky.md#kb406)

**Scope** — Deployment rollout status times out. Identify the running revision, desired replicas and last healthy version.

**R/P · Evidence and commands** — `kubectl -n demo describe deploy api; kubectl -n demo get rs,pods -l app=api; kubectl -n demo rollout status deploy/api --timeout=15s`

**Interpret** — ProgressDeadlineExceeded reports lack of progress; inspect underlying Pod and controller events.

**Mitigate · C** — Inspect Deployment conditions and ReplicaSets, then compare pending or unready Pods with old ones. Check surge capacity, image, admission and probes. Pause or restore a confirmed compatible version before touching probe semantics; fix one identified failure first.

**Rollback** — Restore previous Pod template if new revision harms availability and data compatibility permits it.

**Verify** — Verify desired/available replicas, rollout status and user metrics beyond observer timeout.

**Prevent** — Set readiness gates, capacity calculations and post-release checks.

[deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [kubectl_rollout_status](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_rollout/kubectl_rollout_status/) · [liveness readiness startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/) · [manage resources containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)

## Case KB407

[KB407 · An app responds on localhost in its container but Service requests time out. What would you check?](../interview-questions/kubernetes-scenarios-and-tricky.md#kb407)

**Scope** — The application has local health but remote Pod callers fail. Determine if port mapping or network path is the difference.

**R/P · Evidence and commands** — `kubectl -n demo get svc api -o yaml; kubectl -n demo get endpointslices -l kubernetes.io/service-name=api -o wide; kubectl -n demo logs api-abc -c api --tail=40`

**Interpret** — A successful local request with failed Pod-IP request can indicate loopback binding; check evidence before changing.

**Mitigate · C** — Inspect the actual listener or runtime configuration. Check whether the app binds only loopback, Service targetPort and endpoints, then test from an authorized caller. Configure the appropriate bind address and preserve intended external exposure; do not simply expose extra ports.

**Rollback** — Restore previous listener configuration if unintended networks gain access or critical requests fail.

**Verify** — Verify both representative Service request and access restrictions.

**Prevent** — Include a network-path integration test independent of localhost health.

[service](https://kubernetes.io/docs/concepts/services-networking/service/) · [debug service](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/) · [services networking](https://kubernetes.io/docs/concepts/services-networking/) · [endpoint slices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/)

## Case KB408

[KB408 · DNS resolution fails only from one namespace. How do you isolate it?](../interview-questions/kubernetes-scenarios-and-tricky.md#kb408)

**Scope** — The same Service is reachable from another namespace. Confirm requested name and actual client identity.

**R/P · Evidence and commands** — `kubectl -n demo get pod api-abc -o jsonpath='{.spec.dnsPolicy}'; kubectl -n demo get networkpolicy; kubectl -n kube-system get svc`

**Interpret** — A successful IP path and failed name from same caller narrows investigation toward DNS; check source identity.

**Mitigate · C** — Compare fully qualified Service name, Pod DNS settings, CoreDNS Service and DNS policy. Check whether egress NetworkPolicy blocks DNS, with UDP and TCP needs considered. Use an approved known client with same policy context rather than editing DNS cluster-wide.

**Rollback** — Revert narrow policy or DNS configuration change if unrelated service resolution breaks.

**Verify** — Resolve the same name and execute the original allowed application request.

**Prevent** — Add namespace DNS smoke tests and explicit dependency egress rules.

[dns pod service](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/) · [network policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/) · [services networking](https://kubernetes.io/docs/concepts/services-networking/) · [debug service](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/)

## Case KB409

[KB409 · An Ingress returns 502 or 503. How do you trace the problem?](../interview-questions/kubernetes-scenarios-and-tricky.md#kb409)

**Scope** — External request reaches the Ingress address but returns an upstream error. Establish affected host/path and controller implementation.

**R/P · Evidence and commands** — `kubectl -n demo describe ingress api; kubectl -n demo get svc api -o yaml; kubectl -n demo get endpointslices -l kubernetes.io/service-name=api -o wide`

**Interpret** — A healthy Service path with ingress errors focuses investigation on routing/controller; absent backends points inward.

**Mitigate · C** — Check IngressClass, routing rule, TLS and controller events/logs, then Service endpoints and target ports. Test the backend from an approved client. Compare application logs and readiness. Correct the confirmed host/path, port or unhealthy backend; avoid globally disabling TLS or health checking.

**Rollback** — Restore previous rule or release if unrelated paths or hosts break.

**Verify** — Verify requested host, path, certificate when relevant, and representative application request.

**Prevent** — Use controller-specific routing tests and canary health gates.

[ingress](https://kubernetes.io/docs/concepts/services-networking/ingress/) · [service](https://kubernetes.io/docs/concepts/services-networking/service/) · [endpoint slices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/) · [liveness readiness startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/) · [debug service](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/)

## Case KB410

[KB410 · A NetworkPolicy change broke only calls to an external dependency. How do you recover?](../interview-questions/kubernetes-scenarios-and-tricky.md#kb410)

**Scope** — After a policy rollout, app remains Ready but a specific outbound call fails. Identify the Pod selector and exact dependency.

**R/P · Evidence and commands** — `kubectl -n demo get networkpolicy -o yaml; kubectl -n demo get pods --show-labels`

**Interpret** — Identify all selecting policies and direction isolation; Service readiness does not prove dependency reachability.

**Mitigate · C** — Inspect policies selecting the source, egress allow rules, DNS and dependency destination. Confirm CNI enforcement and whether destination ingress matters. Restore the narrow approved dependency rule on a canary; avoid allow-all egress as a permanent workaround.

**Rollback** — Restore previous policy or stop rollout if other prohibited traffic becomes reachable.

**Verify** — Run the legitimate dependency request and verify a disallowed path remains blocked.

**Prevent** — Maintain an explicit dependency and DNS policy contract with tests.

[network policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/) · [services networking](https://kubernetes.io/docs/concepts/services-networking/) · [dns pod service](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/)

## Case KB411

[KB411 · A Pod won't start because a Secret or ConfigMap reference is wrong. What now?](../interview-questions/kubernetes-scenarios-and-tricky.md#kb411)

**Scope** — A replica reports configuration error or mount failure. Preserve service capacity and identify the resource and required key without revealing values.

**R/P · Evidence and commands** — `kubectl -n demo describe pod api-abc; kubectl -n demo get configmap app-config -o name; kubectl -n demo get secret app-credentials -o name`

**Interpret** — NotFound and key mismatch events indicate reference/configuration errors; do not request or display sensitive values.

**Mitigate · C** — Review Pod events and manifest references, confirm exact names, namespace, optional flag and key names through approved non-value metadata inspection. Restore the correct reference or approved configuration version and deploy to a canary. Do not print Secret contents into tickets.

**Rollback** — Return to prior known-compatible manifest or config if startup still fails.

**Verify** — Verify new Pod starts and expected application behavior without exposing credentials.

**Prevent** — Validate configuration schemas and required key names during CI.

[secret](https://kubernetes.io/docs/concepts/configuration/secret/) · [configmap](https://kubernetes.io/docs/concepts/configuration/configmap/) · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) · [debug pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/)

## Case KB412

[KB412 · A config update was accepted but the application still uses the old value. Why?](../interview-questions/kubernetes-scenarios-and-tricky.md#kb412)

**Scope** — A safe intended configuration change appears unchanged in running service. Determine whether the Pod consumes env, projected volume or subPath.

**R/P · Evidence and commands** — `kubectl -n demo get deploy api -o yaml; kubectl -n demo get configmap app-config -o name; kubectl -n demo get pods -l app=api`

**Interpret** — Pod template reference pattern distinguishes env snapshot vs volume projection; avoid printing secret payloads.

**Mitigate · C** — Trace reference method and application reload mechanism. Environment values generally require restarting the workload through an approved rollout, mounted files update asynchronously except subPath, and apps may cache values. Confirm correct version metadata and canary the appropriate reload or rollout.

**Rollback** — Restore prior approved config and workload version if the new behavior or rollback criteria fail.

**Verify** — Check expected user-facing behavior and stable service health, not raw secret values.

**Prevent** — Specify configuration rollout/reload contract and versioned manifests.

[configmap](https://kubernetes.io/docs/concepts/configuration/configmap/) · [secret](https://kubernetes.io/docs/concepts/configuration/secret/) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [volumes](https://kubernetes.io/docs/concepts/storage/volumes/)

## Case KB413

[KB413 · A PVC is stuck Pending. How do you troubleshoot storage?](../interview-questions/kubernetes-scenarios-and-tricky.md#kb413)

**Scope** — A stateful workload cannot start; a claim is unbound. Confirm namespace, expected class and topology.

**R/P · Evidence and commands** — `kubectl -n demo describe pvc data-api-0; kubectl get storageclass; kubectl -n demo describe pod api-0`

**Interpret** — Watch for WaitForFirstConsumer versus provisioner errors or unschedulable Pod issues.

**Mitigate · C** — Inspect claim events, StorageClass parameters, volumeBindingMode, provisioner health and node placement. WaitForFirstConsumer can legitimately postpone binding until a schedulable Pod exists. Correct the proven topology or class issue using an approved storage plan; do not delete claims with potential data.

**Rollback** — Stop changes if binding risks a wrong volume or data loss; use an approved recovery plan rather than automatic deletion.

**Verify** — Verify PVC bound to intended volume, Pod mounted it and a safe application-level check succeeds.

**Prevent** — Preflight storage class, quotas, zones and backup strategy.

[persistent volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/) · [storage classes](https://kubernetes.io/docs/concepts/storage/storage-classes/) · [statefulset](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/) · [debug pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/)

## Case KB414

[KB414 · A StatefulSet Pod is stuck terminating after a node outage. What would you do?](../interview-questions/kubernetes-scenarios-and-tricky.md#kb414)

**Scope** — A stateful writer is associated with an unreachable node. The priority is avoiding simultaneous writers while restoring availability.

**R/P · Evidence and commands** — `kubectl -n demo get pod api-0 -o wide; kubectl describe node node-a; kubectl -n demo get pvc`

**Interpret** — Node NotReady is not proof old workload is dead; confirm provider state and storage ownership.

**Mitigate · C** — Check node/provider health, Pod deletion timestamp, storage attachment and controller events. Escalate uncertain ownership to infrastructure and data owners; verify the old process is stopped or fenced before any approved force recovery. Follow provider-specific volume attach/detach and application failover procedure.

**Rollback** — Do not proceed with new writer if fencing or storage state is uncertain.

**Verify** — Verify single active writer, volume attachment, data consistency and real read/write test under authorized controls.

**Prevent** — Document fencing, failover and recovery drills.

[statefulset](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/) · [persistent volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/) · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) · [nodes](https://kubernetes.io/docs/concepts/architecture/nodes/) · [safely drain node](https://kubernetes.io/docs/tasks/administer-cluster/safely-drain-node/)

## Case KB415

[KB415 · A node is NotReady and applications are failing. What is the safe incident approach?](../interview-questions/kubernetes-scenarios-and-tricky.md#kb415)

**Scope** — Impact spans Pods on one node. Determine failure duration, node conditions and healthy capacity.

**R/P · Evidence and commands** — `kubectl get nodes -o wide; kubectl describe node node-a; kubectl get pods -A --field-selector spec.nodeName=node-a`

**Interpret** — Unreachable heartbeat differs from explicitly reported pressure; workload impact and safety constraints guide response.

**Mitigate · C** — Compare provider health and kubelet/runtime evidence with Ready condition, heartbeats and pressure. Identify impacted workloads and capacity, protect stateful storage and coordinate with infrastructure owners. Repair node or safely replace capacity using the agreed procedure; avoid force deletion while ownership uncertain.

**Rollback** — Stop if healthy capacity falls or stateful safety cannot be confirmed.

**Verify** — Verify stable Ready state or replacement capacity, workload readiness and service metrics.

**Prevent** — Maintain node alerts, tested maintenance and failure-domain distribution.

[nodes](https://kubernetes.io/docs/concepts/architecture/nodes/) · [debug cluster](https://kubernetes.io/docs/tasks/debug/debug-cluster/) · [node pressure eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/) · [safely drain node](https://kubernetes.io/docs/tasks/administer-cluster/safely-drain-node/) · [configure pdb](https://kubernetes.io/docs/tasks/run-application/configure-pdb/)

## Case KB416

[KB416 · HPA doesn't increase Pods even though CPU is high. How do you investigate?](../interview-questions/kubernetes-scenarios-and-tricky.md#kb416)

**Scope** — Traffic and latency rise while replica count stays fixed. Check target and whether metrics are valid.

**R/P · Evidence and commands** — `kubectl -n demo describe hpa api; kubectl -n demo top pods; kubectl -n demo get deploy,pods`

**Interpret** — Unknown targets/conditions suggest metrics issues; desired count above available indicates scheduling or rollout constraints.

**Mitigate · C** — Inspect HPA conditions and metric values, target reference, CPU requests for utilization metrics, min/max settings and current desired replicas. If it already wants more but Pods Pending, investigate capacity. Fix the confirmed metric/request or scaling bound through a reviewed change.

**Rollback** — Restore previous autoscaling bounds if instability or downstream overload occurs.

**Verify** — Verify HPA desired replicas track demand, scheduled ready replicas, recovery latency and downstream health.

**Prevent** — Alert on missing metrics and capacity; load-test autoscaling with dependency limits.

[horizontal pod autoscale](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/) · [manage resources containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/) · [scheduling eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/)

## Case KB417

[KB417 · A service remains slow after scaling replicas. Where do you look?](../interview-questions/kubernetes-scenarios-and-tricky.md#kb417)

**Scope** — More replicas exist but latency has not improved. Verify traffic distribution and which bottleneck remains.

**R/P · Evidence and commands** — `kubectl -n demo get deploy api; kubectl -n demo get endpointslices -l kubernetes.io/service-name=api -o wide; kubectl -n demo top pods`

**Interpret** — Ready replica count alone doesn't identify load distribution or dependency bottlenecks.

**Mitigate · C** — Check application latency, ready endpoints, request distribution, placement, CPU/memory and saturation of shared dependencies. If Pods wait for the same database or storage, scaling may create more contention. Test the smallest targeted mitigation and monitor service metrics.

**Rollback** — Restore previous concurrency or replica configuration if error rate, queue or dependency load worsens.

**Verify** — Confirm representative requests, throughput, error rate and downstream utilization.

**Prevent** — Set end-to-end scaling criteria and dependency capacity limits.

[horizontal pod autoscale](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/) · [manage resources containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [endpoint slices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/) · [topology spread constraints](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/)

## Case KB418

[KB418 · A deployment creation is rejected with Forbidden. What would you check?](../interview-questions/kubernetes-scenarios-and-tricky.md#kb418)

**Scope** — An automated deploy fails before Pods appear. Determine if authorization or admission rejected the object.

**R/P · Evidence and commands** — `kubectl auth can-i create deployments.apps -n demo; kubectl -n demo describe resourcequota; kubectl -n demo get events --sort-by=.metadata.creationTimestamp`

**Interpret** — Authorization check narrows RBAC; explicit admission error may identify quota or restricted policy.

**Mitigate · C** — Inspect exact API error and requesting identity; check permission for the precise verb/resource/namespace and see whether quota, Pod Security or another admission policy denied the request. Correct the manifest or request narrow approved access. Never grant cluster-admin merely to make a pipeline pass.

**Rollback** — Revert accidental permissions or policy exceptions and confirm least privilege.

**Verify** — Rerun approved deploy and verify intended resource and access boundaries.

**Prevent** — Test manifests and service-account permissions in preflight.

[rbac](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) · [resource quotas](https://kubernetes.io/docs/concepts/policy/resource-quotas/) · [pod security admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/) · [kubectl_auth_can i](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_auth/kubectl_auth_can-i/) · [kubernetes objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/kubernetes-objects/)

## Case KB419

[KB419 · A node drain is blocked by eviction errors. How do you proceed?](../interview-questions/kubernetes-scenarios-and-tricky.md#kb419)

**Scope** — Node maintenance is stalled because some Pods cannot be evicted. Determine required availability and maintenance window.

**R/P · Evidence and commands** — `kubectl -n demo get pdb; kubectl get node node-a; kubectl get pods -A --field-selector spec.nodeName=node-a`

**Interpret** — ALLOWED DISRUPTIONS zero explains many voluntary eviction failures; inspect other blockers too.

**Mitigate · C** — Inspect PDB allowed disruptions, workload replicas, capacity, local storage and stateful topology. Add healthy capacity or wait for recovery under policy. Coordinate with the owner for a reviewed change if the budget truly needs revision; don't bypass the eviction protection casually.

**Rollback** — Abort maintenance if minimum service capacity or data safety would be violated.

**Verify** — Confirm workloads rescheduled and healthy, node maintenance status and original budget restored.

**Prevent** — Rehearse drains and ensure realistic budgets and capacity.

[configure pdb](https://kubernetes.io/docs/tasks/run-application/configure-pdb/) · [safely drain node](https://kubernetes.io/docs/tasks/administer-cluster/safely-drain-node/) · [statefulset](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/) · [nodes](https://kubernetes.io/docs/concepts/architecture/nodes/)

## Case KB420

[KB420 · A kubectl rollout undo succeeds but users still see errors. Why?](../interview-questions/kubernetes-scenarios-and-tricky.md#kb420)

**Scope** — A prior Pod template has been restored yet service remains impaired. Determine what changed outside that template.

**R/P · Evidence and commands** — `kubectl -n demo rollout history deployment/api; kubectl -n demo get deploy api -o yaml; kubectl -n demo get pods -l app=api -o wide`

**Interpret** — Old revision running plus persistent errors shifts focus to external dependencies or compatibility.

**Mitigate · C** — Verify image digest and ready endpoints of rollback replicas, compare external config, Secret versions, database migrations and routing. A rollback cannot automatically reverse schema or side effects. Coordinate with data and release owners; consider an approved forward fix if old binary and current data are incompatible.

**Rollback** — Stop rollback if schema compatibility or data integrity is uncertain.

**Verify** — Run user transaction, data consistency checks and service telemetry after compatible restoration.

**Prevent** — Design backward-compatible changes and record release dependency versions.

[deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [kubectl_rollout_status](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_rollout/kubectl_rollout_status/) · [configmap](https://kubernetes.io/docs/concepts/configuration/configmap/) · [persistent volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)

## Case KB421

[KB421 · A CronJob produces duplicate or overlapping work. How would you handle it?](../interview-questions/kubernetes-scenarios-and-tricky.md#kb421)

**Scope** — Scheduled data processing may run concurrently or more than once. Establish timestamps, job identities and business impact before rerunning anything.

**R/P · Evidence and commands** — `kubectl -n demo describe cronjob batch; kubectl -n demo get jobs --sort-by=.metadata.creationTimestamp`

**Interpret** — Overlapping jobs or retries are clues; correlate operation IDs with actual side effects.

**Mitigate · C** — Review CronJob concurrencyPolicy, missed starts, Job retries and external side effects. Ensure jobs are idempotent or use an appropriate external uniqueness mechanism. Suspend or adjust schedule only with approved impact plan, then test behavior on synthetic data.

**Rollback** — Restore schedule or policy if required work is skipped; avoid deleting evidence or undoing data without owner approval.

**Verify** — Confirm expected schedule runs, no duplicate side effects and correct processing results.

**Prevent** — Record job IDs, idempotency and alert on backlog or missed runs.

[cron jobs](https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/) · [job](https://kubernetes.io/docs/concepts/workloads/controllers/job/)

## Case KB422

[KB422 · kubectl logs shows nothing for a Pod that never became Ready. What next?](../interview-questions/kubernetes-scenarios-and-tricky.md#kb422)

**Scope** — A release fails during initialization and logs from the main container are empty. Establish whether the container ever started.

**R/P · Evidence and commands** — `kubectl -n demo describe pod api-abc; kubectl -n demo logs api-abc -c init-config --tail=50; kubectl -n demo logs api-abc -c api --previous --tail=50`

**Interpret** — A FailedMount or FailedScheduling event before startup explains missing main-container logs.

**Mitigate · C** — Review describe events and status for scheduling, image pull, mounts, init containers and sandbox creation. Select correct container and previous logs if retained. Check configured log sink and timestamps. Fix the confirmed failure rather than restarting to create logs.

**Rollback** — Restore previous manifest if correction causes additional startup failures.

**Verify** — Verify main process starts, expected logs appear safely and readiness plus client checks pass.

**Prevent** — Centralize logs and monitor startup events and initialization errors.

[debug pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/) · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) · [kubectl_logs](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_logs/) · [init containers](https://kubernetes.io/docs/concepts/workloads/pods/init-containers/)

## Case KB423

[KB423 · A service has intermittent errors during rolling updates. How do you investigate?](../interview-questions/kubernetes-scenarios-and-tricky.md#kb423)

**Scope** — Error rate spikes only while Pods are replaced. Determine whether errors precede readiness or follow termination.

**R/P · Evidence and commands** — `kubectl -n demo get deploy,rs,pods -l app=api -o wide; kubectl -n demo get endpointslices -l kubernetes.io/service-name=api -o yaml`

**Interpret** — Correlate failures with backend transition and actual request path; do not infer cause from Pod age alone.

**Mitigate · C** — Compare rollout timeline with readiness, terminating EndpointSlice records, application startup and shutdown logs and connection draining. Check capacity under surge/unavailable constraints. Canary a corrected readiness/startup or graceful termination change; tune only against observed times.

**Rollback** — Restore previous rollout settings or compatible revision if availability worsens.

**Verify** — Verify a representative rollout with continuous allowed traffic, error and latency metrics.

**Prevent** — Exercise graceful shutdown and rolling updates in staging under load.

[deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [liveness readiness startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/) · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) · [endpoint slices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/)
