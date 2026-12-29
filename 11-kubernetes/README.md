# Kubernetes

[Open the production cheatsheet](06-debugging-cheatsheet.md)

[Home](../README.md) · [Answer strategy](../SPEAKING.md) · [Safety](../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**How do Deployment, Pod and Service fit together?**

I’d put a stateless application in a Deployment that manages ReplicaSets and replacement Pods. A Service gives clients a stable destination while Pod addresses change. I’d verify which endpoints the selector actually produces.

## Intermediate

P1 · Decision follow-up

**How do you separate readiness and liveness?**

Readiness controls normal traffic eligibility. Liveness can restart a stuck container. A startup probe protects slow initialization. I’d avoid restarting healthy workers because a shared database briefly failed.

## Advanced

P2 · Trade-off follow-up

**Why might additional replicas fail to improve availability?**

They can share one node or zone, compete for capacity or overload a dependency. I’d review placement, requests, disruption constraints and downstream capacity before scaling.

## Scenario

P0 · Original practice incident

**Pods are Running but a Service has no usable endpoints. What do you do?**

I’d compare the Service selector and Pod labels, inspect EndpointSlice conditions and check readiness and target ports. I’d canary the confirmed selector or probe correction.

**Rollback** — I’d restore the previous manifest if it routes traffic to unintended Pods or increases failures.

**Result I’d verify** — I’d verify ready endpoints and an in-cluster request through the Service, then keep a selector and port contract test.

## Tricky

P1 · Challenge the assumption

**Does a Secret update always reach a running app?**

No. Environment values need new processes, projected volumes update asynchronously and subPath mounts do not receive automatic Secret updates.

## Debugging

**R** — `kubectl -n demo get endpointslices -l kubernetes.io/service-name=api` shows selected endpoints. Check context first. Compare with Pod conditions and the Service targetPort.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X13](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/) · [X47](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/) · [X62](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_logs/) · [X63](https://kubernetes.io/docs/concepts/services-networking/service/) · [Y3](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) · [Y4](https://kubernetes.io/docs/concepts/containers/images/) · [Y5](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/) · [Y6](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/) · [Y7](https://kubernetes.io/docs/concepts/architecture/nodes/) · [Y8](https://kubernetes.io/docs/concepts/configuration/secret/) · [E2](../research/INTERVIEW-EXPERIENCES.md#e2)

- [Debug Pods | Kubernetes](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/)
- [Debug Services | Kubernetes](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/)
- [kubectl logs | Kubernetes](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_logs/)
- [Service | Kubernetes](https://kubernetes.io/docs/concepts/services-networking/service/)
- [Pod Lifecycle | Kubernetes](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/)
- [Images | Kubernetes](https://kubernetes.io/docs/concepts/containers/images/)
- [Liveness, Readiness, and Startup Probes | Kubernetes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)
- [Resource Management for Pods and Containers | Kubernetes](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)
- [Nodes | Kubernetes](https://kubernetes.io/docs/concepts/architecture/nodes/)
- [Secrets | Kubernetes](https://kubernetes.io/docs/concepts/configuration/secret/)


---

[Container internals](../10-docker/internals/README.md) · [Helm](../12-helm/README.md)
