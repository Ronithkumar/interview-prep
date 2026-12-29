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
