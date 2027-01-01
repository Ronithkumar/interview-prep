# Kubernetes · 57 interview questions

<!-- expanded-subject: kubernetes -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/kubernetes.md) · [Scenarios and tricky](kubernetes-scenarios-and-tricky.md)

Use a named authorized namespace and check cluster context before every action. Interview answers describe practical reasoning, not a claim of prior production Kubernetes ownership. Read by topic and practice a sandbox before using an unfamiliar operation.

## Follow a Service request

```mermaid
flowchart TD
  A["Client"] --> B["Service name or address"]
  B --> C["Service dataplane"]
  C --> D["Eligible workload endpoint"]
  D --> E["Container listener"]
```

This diagram shows the logical path, not a mandatory proxy implementation. The cluster dataplane uses Service backend information, often EndpointSlices, to route traffic. Verify the real endpoint and port.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](kubernetes-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/kubernetes.md).
- [1. Cluster architecture and API foundations](#topic-1) · 14 questions · [Basic](#kb102) / [Intermediate](#kb227) / [Advanced](#kb307)
- [2. Workloads, health and release lifecycle](#topic-2) · 14 questions · [Basic](#kb101) / [Intermediate](#kb201) / [Advanced](#kb302)
- [3. Resource management, placement and scaling](#topic-3) · 9 questions · [Intermediate](#kb209) / [Advanced](#kb301)
- [4. Service discovery, routing and network boundaries](#topic-4) · 11 questions · [Intermediate](#kb215) / [Advanced](#kb303)
- [5. Configuration, secrets and persistent storage](#topic-5) · 4 questions · [Intermediate](#kb222) / [Advanced](#kb312)
- [6. Authorization, policy and isolation](#topic-6) · 5 questions · [Intermediate](#kb225) / [Advanced](#kb304)

<a name="topic-1"></a>
## 1. Cluster architecture and API foundations

**Basic**

<a name="kb102"></a>
### 1. What does Kubernetes do that Docker alone does not?

**Interview answer**

Docker packages and runs containers; Kubernetes coordinates workloads across nodes. It continually compares declared intent against observed state and schedules or replaces workloads, provides service discovery, and manages updates. I would still build and publish an image first; Kubernetes consumes the image through a container runtime. It does not magically make a single-stateful application highly available.

**Follow-up — Does Kubernetes require Docker Engine?**

No, it needs a CRI-compatible container runtime; Docker-built OCI images are generally usable.

*References:* P0 · Documentation-based · [architecture](https://kubernetes.io/docs/concepts/architecture/) · [components](https://kubernetes.io/docs/concepts/overview/components/) · [pods](https://kubernetes.io/docs/concepts/workloads/pods/)

<a name="kb103"></a>
### 2. What are the main control plane components?

**Interview answer**

The API server exposes the Kubernetes API; etcd stores cluster state; the scheduler selects a node for unscheduled Pods; controllers reconcile objects toward desired state. The kubelet runs on nodes and ensures containers are started via the runtime. A typical failure investigation starts at whichever part of that chain failed, rather than assuming the scheduler runs containers.

**Follow-up — Which component persists desired state?**

etcd via the API server.

*References:* P0 · Original on a reported topic · [architecture](https://kubernetes.io/docs/concepts/architecture/) · [components](https://kubernetes.io/docs/concepts/overview/components/) · [E58](../research/INTERVIEW-EXPERIENCES.md#e58)

<a name="kb104"></a>
### 3. What is the difference between a worker node and a Pod?

**Interview answer**

A node is a machine providing compute and network capacity; a Pod is a workload scheduling unit placed on one node. A Pod may contain multiple tightly related containers, sharing an IP address and selected storage. If a node becomes unreachable, controllers may replace managed Pods elsewhere after appropriate detection and eviction, but a replacement does not inherit ephemeral data automatically.

**Follow-up — Can one Pod run across multiple nodes?**

No; all its containers are co-located.

*References:* P0 · Documentation-based · [nodes](https://kubernetes.io/docs/concepts/architecture/nodes/) · [pods](https://kubernetes.io/docs/concepts/workloads/pods/)

<a name="kb105"></a>
### 4. How does Kubernetes reconcile desired state?

**Interview answer**

I submit a resource specification through the API server and controllers observe both that desired state and current status. For a Deployment, the controller drives a ReplicaSet to maintain the requested replicas. The scheduler and kubelet handle placement and execution. This is a continuous loop; a successful API request means the specification was accepted, not that the application is already healthy.

**Follow-up — Where would you verify actual progress?**

Object status, events, rollout status, and a real health check.

*References:* P0 · Original on a reported topic · [kubernetes objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/kubernetes-objects/) · [architecture](https://kubernetes.io/docs/concepts/architecture/) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [E59](../research/INTERVIEW-EXPERIENCES.md#e59)

<a name="kb106"></a>
### 5. What are metadata, spec and status in a manifest?

**Interview answer**

Metadata identifies and organizes a resource, including name, namespace and labels. Spec expresses the desired configuration, while status reports the current observed state for resources that have one. For a Deployment, I set replicas and the Pod template in spec and check readyReplicas and conditions in status. I avoid copying server-managed fields into a reusable manifest.

**Follow-up — Should I edit status to make a failing app look Ready?**

No; fix the underlying state and let the responsible controller report it.

*References:* P0 · Documentation-based · [kubernetes objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/kubernetes-objects/) · [server side apply](https://kubernetes.io/docs/reference/using-api/server-side-apply/)

<a name="kb107"></a>
### 6. How are labels and annotations different?

**Interview answer**

Labels are key-value metadata designed for selection and grouping. Services and controllers use selectors to identify related Pods. Annotations carry extra metadata, such as an external tool’s configuration, and are not used for general label selection. I keep ownership and selector labels stable and avoid putting bulky operational notes into labels.

**Follow-up — Can a Service select Pods using an annotation?**

Not through its ordinary label selector.

*References:* P0 · Documentation-based · [labels](https://kubernetes.io/docs/concepts/overview/working-with-objects/labels/) · [kubernetes objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/kubernetes-objects/)

<a name="kb108"></a>
### 7. Why use namespaces?

**Interview answer**

Namespaces scope many names and API objects, making team isolation and management easier. They allow separate quotas, RoleBindings and policies. They are not a complete security boundary alone, because cluster-scoped resources and network behavior cross namespaces unless appropriate controls exist. I still design RBAC, NetworkPolicy and resource budgets for each tenant.

**Follow-up — Are nodes namespace-scoped?**

No; nodes and several other objects are cluster-scoped.

*References:* P0 · Documentation-based · [namespaces](https://kubernetes.io/docs/concepts/overview/working-with-objects/namespaces/) · [resource quotas](https://kubernetes.io/docs/concepts/policy/resource-quotas/) · [rbac](https://kubernetes.io/docs/reference/access-authn-authz/rbac/)

<a name="kb109"></a>
### 8. What is a kubeconfig context and why check it first?

**Interview answer**

A context ties a cluster, user identity and default namespace together. I check kubectl config current-context and the intended namespace before diagnosing or making a change, because the same resource name may exist in development and production. Explicit namespace flags reduce mistakes; a context change is not proof of correct authorization, so I also check permissions where necessary.

**Follow-up — What command checks my permissions?**

kubectl auth can-i, with the intended resource and namespace.

*References:* P0 · Documentation-based · [configure access multiple clusters](https://kubernetes.io/docs/tasks/access-application-cluster/configure-access-multiple-clusters/) · [kubectl](https://kubernetes.io/docs/reference/kubectl/)

<a name="kb112"></a>
### 9. What happens after a Pod manifest is applied?

**Interview answer**

The API server authenticates, authorizes and admits the object, persisting accepted state through etcd. The scheduler assigns an eligible node if it is unscheduled. The node's kubelet observes the assignment and works with the runtime, network and storage plugins to prepare and start containers. Status and conditions are reported back; I verify scheduling and readiness independently.

**Follow-up — Which component starts the containers on the node?**

The kubelet requests the configured container runtime to run them.

*References:* P0 · Original on a reported topic · [architecture](https://kubernetes.io/docs/concepts/architecture/) · [pods](https://kubernetes.io/docs/concepts/workloads/pods/) · [scheduling eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/) · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) · [kubernetes objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/kubernetes-objects/) · [E59](../research/INTERVIEW-EXPERIENCES.md#e59)

**Intermediate**

<a name="kb227"></a>
### 10. What makes kubectl apply different from kubectl create or replace?

**Interview answer**

Create requests a new object and fails if that name already exists. Apply is commonly used for declarative create and update workflows, with field ownership semantics depending on client- or server-side apply. Replace supplies a replacement object. I prefer reviewed declarative manifests, inspect the diff and avoid forcing server-side conflicts without understanding the current field owner.

**Follow-up — Does apply guarantee runtime health?**

No; the desired object can be accepted while controllers or applications fail.

*References:* P1 · Documentation-based · [kubectl](https://kubernetes.io/docs/reference/kubectl/) · [server side apply](https://kubernetes.io/docs/reference/using-api/server-side-apply/) · [kubernetes objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/kubernetes-objects/)

**Advanced**

<a name="kb307"></a>
### 11. Why is etcd backup and restore an operational concern?

**Interview answer**

etcd carries cluster API state, so a loss can prevent the control plane from recovering resource definitions and metadata. A backup strategy includes protected snapshots, encryption, tested restoration and knowing the cluster topology and supported procedure. It does not back up data in every persistent volume or external system. I coordinate restoration with infrastructure owners rather than improvising against a live cluster.

**Follow-up — Does an etcd snapshot back up database volume contents?**

No; application and storage backups are separate.

*References:* P1 · Original on a reported topic · [configure upgrade etcd](https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/) · [architecture](https://kubernetes.io/docs/concepts/architecture/) · [E59](../research/INTERVIEW-EXPERIENCES.md#e59)

<a name="kb309"></a>
### 12. How do you manage API and component upgrades safely?

**Interview answer**

I check supported version skew, deprecation and removed APIs, existing manifests, add-on compatibility and backups. I stage changes with a supported upgrade order and maintenance capacity, monitor control-plane and workload health, then validate important API clients. The exact procedure differs for managed and self-managed clusters, so I follow the provider or upstream guidance.

**Follow-up — Can every component be upgraded in arbitrary order?**

No; follow the supported skew and component-specific procedure.

*References:* P1 · Documentation-based · [version skew policy](https://kubernetes.io/docs/releases/version-skew-policy/) · [kubernetes objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/kubernetes-objects/) · [architecture](https://kubernetes.io/docs/concepts/architecture/) · [safely drain node](https://kubernetes.io/docs/tasks/administer-cluster/safely-drain-node/)

<a name="kb313"></a>
### 13. What is server-side apply field ownership and when does conflict matter?

**Interview answer**

The API server records managed fields and identifies conflicts when different field managers attempt to own a field using server-side apply. This helps prevent conflicting automation from silently overwriting intended values. I inspect ownership, decide which controller or configuration management system should own the field, and reconcile the source of truth; forcing conflict takeover is a deliberate change.

**Follow-up — Should every run force conflicts?**

No; that may overwrite another manager's intentional state.

*References:* P1 · Documentation-based · [server side apply](https://kubernetes.io/docs/reference/using-api/server-side-apply/) · [kubernetes objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/kubernetes-objects/)

<a name="kb314"></a>
### 14. How would you explain CRDs and operators?

**Interview answer**

A CustomResourceDefinition extends the API with custom resource kinds and schemas. An operator is a controller that watches resources and performs domain-specific reconciliation, for example managing application lifecycle. A CRD alone does not perform that work; the corresponding controller must be installed and healthy. I evaluate ownership, permissions, upgrade and recovery behavior before relying on an operator.

**Follow-up — Can a custom resource remain accepted while the operator is down?**

Yes; desired state can be stored without successful reconciliation.

*References:* P1 · Documentation-based · [kubernetes objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/kubernetes-objects/) · [architecture](https://kubernetes.io/docs/concepts/architecture/)

<a name="topic-2"></a>
## 2. Workloads, health and release lifecycle

**Basic**

<a name="basic"></a>
<a name="kb101"></a>
### 15. How do Deployment, Pod and Service fit together?

**Interview answer**

I’d put a stateless application in a Deployment that manages ReplicaSets and replacement Pods. A Service gives clients a stable destination while Pod addresses change. I’d verify which endpoints the selector actually produces. For a web API this means replacing a failed Pod normally requires no client configuration change, provided the remaining ready Pods can handle traffic.

**Follow-up — What if a Pod is deleted?**

Its controller creates a replacement to restore desired replica count; the Service tracks eligible endpoints.

*References:* P0 · Documentation-based · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [replicaset](https://kubernetes.io/docs/concepts/workloads/controllers/replicaset/) · [pods](https://kubernetes.io/docs/concepts/workloads/pods/) · [service](https://kubernetes.io/docs/concepts/services-networking/service/)

<a name="kb110"></a>
### 16. What are Pods, containers and init containers?

**Interview answer**

A Pod is the execution unit and contains one or more containers sharing certain resources, including a network namespace. Regular init containers normally run to completion before app containers start. A common example is generating configuration before an API starts. Kubernetes also supports restartable init containers as sidecars on supported versions, so I check the manifest and feature support.

**Follow-up — Where is a failed regular init container visible?**

Pod status and its own container logs or events.

*References:* P0 · Documentation-based · [pods](https://kubernetes.io/docs/concepts/workloads/pods/) · [init containers](https://kubernetes.io/docs/concepts/workloads/pods/init-containers/) · [sidecar containers](https://kubernetes.io/docs/concepts/workloads/pods/sidecar-containers/)

<a name="kb111"></a>
### 17. How do you deploy and safely restart a stateless workload with kubectl?

**Interview answer**

I apply reviewed Deployment and Service manifests in the named authorized namespace, then inspect rollout status, ready Pods and endpoint availability. For an approved restart of managed replicas I use kubectl rollout restart deployment/api -n demo; it triggers replacement using the current Pod template rather than reverting a release. I first preserve evidence and check capacity instead of treating restart as diagnosis.

**Follow-up — Does restarting a Deployment restore an earlier image?**

No; rollback is a separate action based on retained compatible revision.

*References:* P0 · Original on a reported topic · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [kubectl](https://kubernetes.io/docs/reference/kubectl/) · [kubectl_rollout_status](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_rollout/kubectl_rollout_status/) · [E56](../research/INTERVIEW-EXPERIENCES.md#e56)

**Intermediate**

<a name="intermediate"></a>
<a name="kb201"></a>
### 18. How do you separate readiness and liveness?

**Interview answer**

Readiness controls normal traffic eligibility. Liveness can restart a stuck container. A startup probe protects slow initialization. I’d avoid restarting healthy workers because a shared database briefly failed. I would set the thresholds against observed startup time and expected request latency, then test recovery to confirm that a genuine failure is detected without causing a restart storm.

**Follow-up — Does a failed readiness probe restart the container?**

No; it affects readiness, not liveness restart behavior.

*References:* P1 · Documentation-based · [liveness readiness startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/) · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/)

<a name="kb202"></a>
### 19. What makes StatefulSet different from Deployment?

**Interview answer**

A StatefulSet offers stable Pod ordinals and network identity, and can associate each Pod with persistent storage through claim templates. A headless Service is commonly used for predictable DNS. This helps distributed systems that need named peers, but Kubernetes does not implement database replication or backups; the application still must support membership and recovery.

**Follow-up — Does deleting a StatefulSet always delete its PVCs?**

No. Retention behavior depends on configured policy; inspect it before changing stateful workloads.

*References:* P1 · Original on a reported topic · [statefulset](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/) · [persistent volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/) · [service](https://kubernetes.io/docs/concepts/services-networking/service/) · [E56](../research/INTERVIEW-EXPERIENCES.md#e56)

<a name="kb203"></a>
### 20. How do rolling updates and rollbacks work in a Deployment?

**Interview answer**

A Deployment replaces old ReplicaSet replicas with new ones as its Pod template changes. RollingUpdate settings constrain unavailability and surge, while readiness affects availability. I monitor rollout status and user traffic. If the change is incompatible and a previous revision remains, I can restore its Pod template through an approved rollback; that does not undo external database or configuration changes.

**Follow-up — Does rollback restore an old ConfigMap automatically?**

No; Deployment revisions concern Pod template history, not every external dependency.

*References:* P1 · Documentation-based · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [kubectl_rollout_status](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_rollout/kubectl_rollout_status/)

<a name="kb204"></a>
### 21. What is maxSurge and maxUnavailable?

**Interview answer**

During a rolling update, maxSurge permits temporary additional replicas above desired count and maxUnavailable allows a certain number below availability goals. Percentages are interpreted with the documented rounding behavior. For a small critical service, I check both capacity for surge and the availability requirements; a zero-unavailable rollout can still stall when the cluster lacks spare resources.

**Follow-up — Can both values be zero?**

Not for a RollingUpdate strategy; progress requires one of them to permit movement.

*References:* P1 · Documentation-based · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [manage resources containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)

<a name="kb205"></a>
### 22. How do you distinguish a Pod phase, container state and kubectl STATUS?

**Interview answer**

Pod phase is a coarse API summary such as Pending, Running, Succeeded, Failed or Unknown. Containers have their own Waiting, Running or Terminated states and reasons. The human-readable kubectl STATUS may report a useful reason such as CrashLoopBackOff rather than a Pod phase. I inspect conditions and last termination state rather than treating that column as the whole diagnosis.

**Follow-up — Does Running imply all containers are Ready?**

No; phase and Ready condition measure different things.

*References:* P1 · Documentation-based · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) · [debug pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/)

<a name="kb206"></a>
### 23. How would you choose Deployment, StatefulSet, DaemonSet, Job or CronJob?

**Interview answer**

I choose based on workload lifecycle. Deployment suits replaceable replicas; StatefulSet gives stable identity and ordered lifecycle options for members needing persistent storage; DaemonSet targets eligible nodes for per-node agents; Job tracks finite completion; CronJob starts Jobs on a schedule. I confirm the workload’s identity, data recovery and retry behavior before selecting the controller.

**Follow-up — Should I use Deployment for a singleton database automatically?**

No; first assess identity, storage, failover and backup requirements.

*References:* P1 · Documentation-based · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [statefulset](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/) · [daemonset](https://kubernetes.io/docs/concepts/workloads/controllers/daemonset/) · [job](https://kubernetes.io/docs/concepts/workloads/controllers/job/) · [cron jobs](https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/)

<a name="kb207"></a>
### 24. What happens when Kubernetes terminates a Pod?

**Interview answer**

During normal deletion Kubernetes starts graceful shutdown with a configured grace period. The kubelet can run preStop hooks and signal containers, while terminating endpoints are reflected in EndpointSlices. Applications should stop accepting work when appropriate and allow in-flight requests to drain. I account for asynchronous endpoint updates and measure requests during termination; force deletion is not my default.

**Follow-up — What happens if the app ignores termination?**

The runtime can forcibly kill it when grace expires; in-flight work may be lost.

*References:* P1 · Documentation-based · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) · [endpoint slices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/)

<a name="kb208"></a>
### 25. How do you choose image tags and pull policies?

**Interview answer**

I prefer immutable release digests so a rollback identifies the exact artifact. A mutable tag can point at different bytes later. Image pull policy controls how the kubelet checks or uses cached images; Always still can reuse cached layers when the digest matches. I check registry credentials and cold-pull behavior before releasing to nodes without the image.

**Follow-up — Does changing a tag in the registry automatically roll every Pod?**

No; a Deployment rollout normally requires a Pod template change or authorized restart.

*References:* P1 · Documentation-based · [images](https://kubernetes.io/docs/concepts/containers/images/)

**Advanced**

<a name="kb302"></a>
### 26. How would you design an application rollout that is safe for active connections?

**Interview answer**

I need more than a replica count: a working readiness check, suitable availability and surge settings, graceful termination behavior and enough capacity. I would verify that termination removes endpoints from normal traffic, let the app finish in-flight work and test real connections during a canary rollout. Long-lived connections and external load balancer behavior may need separate draining settings.

**Follow-up — Can maxUnavailable zero alone guarantee zero downtime?**

No; application, routing, capacity and dependency behavior all matter.

*References:* P1 · Documentation-based · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) · [endpoint slices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/) · [liveness readiness startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)

<a name="kb308"></a>
### 27. What are the risks of force-deleting a stateful Pod?

**Interview answer**

Force deletion can remove the API object before the kubelet confirms the process actually stopped. A StatefulSet might recreate that identity while the old process still exists on a disconnected node, potentially causing duplicate writers. I first verify fencing, storage ownership and provider state with the responsible team. Recovering fast is not worth risking uncoordinated writes.

**Follow-up — What if the node is simply partitioned?**

Treat ownership as uncertain until fencing or another safe recovery condition is established.

*References:* P1 · Documentation-based · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) · [statefulset](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/) · [persistent volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/) · [safely drain node](https://kubernetes.io/docs/tasks/administer-cluster/safely-drain-node/)

<a name="kb311"></a>
### 28. How do you distinguish node eviction from a container restart?

**Interview answer**

A container restart happens within a Pod according to policy and retains the Pod identity. Eviction removes a Pod from a node because of factors such as resource pressure, or voluntary disruption through the eviction API. Controllers may create a new Pod. Compare the Pod UID, last termination reason, events and node status rather than relying on one restart counter.

**Follow-up — Does deleting a Pod preserve its restart count?**

No; a replacement Pod has a different identity and container history.

*References:* P1 · Documentation-based · [node pressure eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/) · [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) · [nodes](https://kubernetes.io/docs/concepts/architecture/nodes/)

<a name="topic-3"></a>
## 3. Resource management, placement and scaling

**Intermediate**

<a name="kb209"></a>
### 29. How do CPU and memory requests differ from limits?

**Interview answer**

Requests express the resources used for placement and resource accounting. Limits constrain runtime usage. CPU exceeding a limit can be throttled; memory enforcement can result in an OOM kill under pressure. I set requests from measured demand and limits from reliability constraints, and compare the workload’s behavior with headroom rather than copying arbitrary values.

**Follow-up — What does 500m CPU mean?**

Half of one CPU core-equivalent.

*References:* P1 · Documentation-based · [manage resources containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/) · [scheduling eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/) · [pod qos](https://kubernetes.io/docs/concepts/workloads/pods/pod-qos/)

<a name="kb210"></a>
### 30. How do Kubernetes QoS classes influence eviction?

**Interview answer**

QoS is derived from Pod resource configuration and classifies Pods as Guaranteed, Burstable or BestEffort. Under node resource pressure Kubernetes considers resource usage relative to requests, Pod priority and other factors; QoS helps explain relative risk but does not guarantee immunity. I inspect eviction reasons and node conditions before tuning requests or limits.

**Follow-up — Is Guaranteed the same as never evicted?**

No; a Guaranteed Pod can still be evicted under some conditions.

*References:* P1 · Documentation-based · [pod qos](https://kubernetes.io/docs/concepts/workloads/pods/pod-qos/) · [node pressure eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/) · [manage resources containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)

<a name="kb211"></a>
### 31. How do nodeSelector and affinity guide placement?

**Interview answer**

nodeSelector matches required node labels. Node affinity provides more expressive required and preferred constraints, while Pod affinity or anti-affinity influences placement relative to other Pods. I use strict requirements only for real hardware or isolation needs; preferences are better when capacity is limited. Labels must reflect the actual node properties and trust boundary.

**Follow-up — Does preferred affinity prevent scheduling elsewhere?**

No; it is a scoring preference.

*References:* P1 · Documentation-based · [assign pod node](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/) · [scheduling eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/) · [taint and toleration](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/)

<a name="kb212"></a>
### 32. How do taints and tolerations work?

**Interview answer**

Taints repel Pods from nodes depending on effect, while matching tolerations allow a Pod to be considered for that node. A toleration does not attract a Pod or guarantee it is schedulable. For dedicated nodes I combine a taint with affinity when appropriate and confirm resource capacity. NoExecute can also affect existing Pods.

**Follow-up — Can a tolerating Pod still be Pending?**

Yes; requests, affinity, storage or other constraints may still fail.

*References:* P1 · Documentation-based · [taint and toleration](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/) · [assign pod node](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/)

<a name="kb213"></a>
### 33. What is the difference between HPA and node autoscaling?

**Interview answer**

The HorizontalPodAutoscaler adjusts workload replicas based on configured metrics, requests and its target policy. A node autoscaler adds or removes underlying compute capacity where supported by the provider. They solve different problems and may interact: more Pods can remain unscheduled if no node has capacity. I check both metric availability and scheduling events.

**Follow-up — Can an HPA generally scale CPU utilization without CPU requests?**

Not reliably for utilization-based CPU targets; requests are needed to calculate utilization.

*References:* P1 · Documentation-based · [horizontal pod autoscale](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/) · [scheduling eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/) · [nodes](https://kubernetes.io/docs/concepts/architecture/nodes/)

<a name="kb214"></a>
### 34. How do you control voluntary disruption with a PDB?

**Interview answer**

A PodDisruptionBudget specifies minimum available or maximum unavailable Pods for certain voluntary disruptions through the eviction API. I use it to protect capacity during node maintenance, not as a substitute for replication or rollout strategy. I check allowed disruptions and spare nodes before draining. A budget that is too restrictive can block maintenance.

**Follow-up — Does a PDB stop all Pod failures or Deployment rollouts?**

No; involuntary disruption and direct deletion are not prevented, and workload rollout behavior is separately configured.

*References:* P1 · Documentation-based · [configure pdb](https://kubernetes.io/docs/tasks/run-application/configure-pdb/) · [safely drain node](https://kubernetes.io/docs/tasks/administer-cluster/safely-drain-node/) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)

**Advanced**

<a name="advanced"></a>
<a name="kb301"></a>
### 35. Why might additional replicas fail to improve availability?

**Interview answer**

They can share one node or zone, compete for capacity or overload a dependency. I’d review placement, requests, disruption constraints and downstream capacity before scaling. Horizontal replicas only help if they can serve independently and share the load; they do not fix a bad release or shared database failure. I would compare failure-domain distribution and service-level metrics.

**Follow-up — What is one mitigation for co-located replicas?**

Use appropriate topology spread or anti-affinity and verify available capacity.

*References:* P1 · Documentation-based · [topology spread constraints](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/) · [configure pdb](https://kubernetes.io/docs/tasks/run-application/configure-pdb/) · [manage resources containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/) · [horizontal pod autoscale](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/)

<a name="kb305"></a>
### 36. How do you decide whether to increase memory limits after an OOM?

**Interview answer**

I compare the last termination reason, container memory limit and working-set history with node pressure, recent changes and traffic. A confirmed workload OOM may warrant adjusting concurrency, fixing a regression or cautiously tuning limits. Raising limits without headroom can transfer the failure to another workload. I would test under representative load and monitor both memory and latency.

**Follow-up — Is exit code 137 alone definitive proof of OOM?**

No; it is consistent with SIGKILL, but confirm termination reason and supporting evidence.

*References:* P1 · Documentation-based · [manage resources containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/) · [node pressure eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/) · [pod qos](https://kubernetes.io/docs/concepts/workloads/pods/pod-qos/)

<a name="kb310"></a>
### 37. How can priority and preemption affect scheduling outcomes?

**Interview answer**

PriorityClasses can influence scheduling and, where configured, allow higher-priority Pods to preempt lower-priority workloads. This does not guarantee placement if hardware, affinity or storage cannot satisfy the Pod. I avoid inflating every workload's priority and reserve high values for real reliability needs. I inspect preemption and scheduling events before changing policy.

**Follow-up — Does a high-priority Pod ignore node capacity requirements?**

No; applicable constraints still need to be satisfied.

*References:* P1 · Documentation-based · [pod priority preemption](https://kubernetes.io/docs/concepts/scheduling-eviction/pod-priority-preemption/) · [scheduling eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/) · [configure pdb](https://kubernetes.io/docs/tasks/run-application/configure-pdb/)

<a name="topic-4"></a>
## 4. Service discovery, routing and network boundaries

**Intermediate**

<a name="kb215"></a>
### 38. How does ClusterIP, NodePort and LoadBalancer differ?

**Interview answer**

ClusterIP provides a cluster-internal stable address. NodePort makes a service reachable through a chosen port on eligible nodes, subject to network access. LoadBalancer asks the infrastructure to provision a load balancer when supported, often with provider-specific implementation. I choose internal-only access by default and confirm health checks, firewall rules and cost before exposing publicly.

**Follow-up — Does LoadBalancer guarantee a public IP?**

No; provider, configuration and controller determine the outcome.

*References:* P1 · Documentation-based · [service](https://kubernetes.io/docs/concepts/services-networking/service/) · [services networking](https://kubernetes.io/docs/concepts/services-networking/)

<a name="kb216"></a>
### 39. How does a Service choose its Pods?

**Interview answer**

A selector-based Service uses Pod labels and the control plane maintains EndpointSlices describing its backends. Clients normally use the Service name or virtual IP; the dataplane forwards to eligible endpoints. I compare selectors, Pod labels, readiness and targetPort whenever service traffic fails. Selectorless Services require another mechanism to provide endpoints.

**Follow-up — Does the Service select Pods by Deployment name?**

No; selectors match Pod labels.

*References:* P1 · Original on a reported topic · [service](https://kubernetes.io/docs/concepts/services-networking/service/) · [labels](https://kubernetes.io/docs/concepts/overview/working-with-objects/labels/) · [endpoint slices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/) · [E57](../research/INTERVIEW-EXPERIENCES.md#e57)

<a name="kb217"></a>
### 40. What is the purpose of EndpointSlice?

**Interview answer**

EndpointSlice records groups of backend addresses, ports and conditions for scalable service discovery. For selector-based Services the controller maintains these objects as backends change. I inspect slices using the service-name label and compare readiness, serving and terminating conditions. This helps distinguish a selector mismatch from a networking or application failure.

**Follow-up — Is an endpoint address always eligible to receive normal traffic?**

No; inspect conditions and the behavior of the consuming implementation.

*References:* P1 · Documentation-based · [endpoint slices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/) · [service](https://kubernetes.io/docs/concepts/services-networking/service/)

<a name="kb218"></a>
### 41. What is the difference between port, targetPort and nodePort?

**Interview answer**

The Service port is what clients address on the Service. targetPort is the backend port, which can be numeric or refer to a named container port. nodePort exposes a port on nodes for relevant Service types. I verify the actual application listener matches targetPort; declaring a containerPort does not make the application listen there.

**Follow-up — What if targetPort is omitted?**

It defaults to the same value as port.

*References:* P1 · Original on a reported topic · [service](https://kubernetes.io/docs/concepts/services-networking/service/) · [services networking](https://kubernetes.io/docs/concepts/services-networking/) · [E57](../research/INTERVIEW-EXPERIENCES.md#e57)

<a name="kb219"></a>
### 42. How do DNS names for Services work across namespaces?

**Interview answer**

Cluster DNS normally creates Service names resolvable in Pods. A short name usually resolves in the caller’s namespace; service.namespace is useful across namespaces, and the full name includes the configured cluster domain. I test DNS from the failing workload or an approved similarly governed client, not from my laptop alone.

**Follow-up — Is cluster.local always the configured domain?**

No; it is common but configurable.

*References:* P1 · Documentation-based · [dns pod service](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/) · [service](https://kubernetes.io/docs/concepts/services-networking/service/) · [namespaces](https://kubernetes.io/docs/concepts/overview/working-with-objects/namespaces/)

<a name="kb220"></a>
### 43. What is an Ingress and how is it different from a Service?

**Interview answer**

A Service abstracts backend network destinations. An Ingress resource describes HTTP and HTTPS routing to Services based on hosts and paths; an Ingress controller must implement it. I verify the IngressClass, controller address, TLS and backend Service. Gateway API offers more expressive routing with a separate implementation and installation, so I check which model the cluster uses.

**Follow-up — Will creating an Ingress object alone start a proxy?**

No; it needs a suitable controller. The Ingress API is frozen but not removed. The separate community ingress-nginx controller retired in March 2026; choose a maintained controller or Gateway API implementation for new labs.

*References:* P1 · Original on a reported topic · [Ingress NGINX retirement](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/) · [ingress](https://kubernetes.io/docs/concepts/services-networking/ingress/) · [service](https://kubernetes.io/docs/concepts/services-networking/service/) · [gateway](https://kubernetes.io/docs/concepts/services-networking/gateway/) · [E59](../research/INTERVIEW-EXPERIENCES.md#e59)

<a name="kb221"></a>
### 44. How does NetworkPolicy restrict traffic?

**Interview answer**

NetworkPolicy describes allowed connections for selected Pods, if the network plugin supports enforcement. Policies are additive, and isolation depends on selecting a Pod for its relevant ingress or egress direction. A connection may require both source egress and destination ingress to permit it. For default-deny environments I explicitly test DNS and required dependency traffic.

**Follow-up — Does a policy automatically protect every namespace?**

No; scope and selectors matter.

*References:* P1 · Documentation-based · [network policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/) · [services networking](https://kubernetes.io/docs/concepts/services-networking/)

<a name="kb229"></a>
### 45. When would you use a headless Service?

**Interview answer**

A headless Service sets clusterIP to None, so it does not allocate an ordinary Service virtual IP. DNS can return backend addresses according to the Service and endpoint setup. This is useful when an application needs to discover particular peers, such as StatefulSet members, instead of using one load-balanced destination. I verify client discovery and readiness assumptions.

**Follow-up — Does a headless Service automatically provide application-level failover?**

No; client or distributed application behavior must handle the peer lifecycle.

*References:* P1 · Documentation-based · [service](https://kubernetes.io/docs/concepts/services-networking/service/) · [dns pod service](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/) · [statefulset](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/)

<a name="kb230"></a>
### 46. What roles do the CNI plugin and Service dataplane play?

**Interview answer**

The Pod network implementation typically establishes Pod connectivity and addresses, while the Service dataplane implements forwarding for virtual Services. Kubernetes commonly uses kube-proxy for Service forwarding, but compatible network implementations may replace it. I identify which components are installed before tracing a network failure and do not assume one specific implementation or rule format.

**Follow-up — Does installing any CNI implementation guarantee NetworkPolicy enforcement?**

No; verify that the selected implementation supports and enforces those policies.

*References:* P1 · Documentation-based · [services networking](https://kubernetes.io/docs/concepts/services-networking/) · [architecture](https://kubernetes.io/docs/concepts/architecture/) · [service](https://kubernetes.io/docs/concepts/services-networking/service/) · [components](https://kubernetes.io/docs/concepts/overview/components/)

<a name="kb231"></a>
### 47. How do logs, describe, exec and port-forward differ during diagnosis?

**Interview answer**

I start with describe for events and state, then logs for relevant container output. An authorized exec can run bounded checks inside a running container, but its privileges and tools require care. Port-forward creates a temporary local connection through the API path; it can prove some backend behavior but bypass normal Service or Ingress routing. I verify the original request path separately.

**Follow-up — Can I exec into an image-pull failure before the container starts?**

No; use Pod events and status instead.

*References:* P1 · Documentation-based · [kubectl_logs](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_logs/) · [debug pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/) · [debug running pod](https://kubernetes.io/docs/tasks/debug/debug-application/debug-running-pod/) · [kubectl](https://kubernetes.io/docs/reference/kubectl/)

**Advanced**

<a name="kb303"></a>
### 48. How do you diagnose a failure across the Kubernetes request path?

**Interview answer**

I establish the exact caller and destination, then test from a permitted environment in the same network path. I separate DNS resolution, Service and EndpointSlice mapping, backend application listener and policies. Comparing a Service request with an authorized direct endpoint request can isolate service proxy behavior. I avoid changing multiple layers at once and verify recovery with the original client.

**Follow-up — Why not test only from a random debug Pod?**

It may have different namespace, labels, identity or network policies.

*References:* P1 · Documentation-based · [service](https://kubernetes.io/docs/concepts/services-networking/service/) · [endpoint slices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/) · [dns pod service](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/) · [services networking](https://kubernetes.io/docs/concepts/services-networking/) · [debug service](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/)

<a name="topic-5"></a>
## 5. Configuration, secrets and persistent storage

**Intermediate**

<a name="kb222"></a>
### 49. What are ConfigMaps and Secrets used for?

**Interview answer**

ConfigMaps store non-secret configuration. Secrets represent sensitive data such as tokens and credentials, although base64 encoding alone is not encryption. Both can be consumed through volumes or environment references. I use restricted access and appropriate encryption and secret rotation, and avoid storing plaintext Secret manifests or printing values in CI logs.

**Follow-up — Can a Secret be used as an environment variable?**

Yes, but new processes are required to see updated environment settings.

*References:* P1 · Documentation-based · [configmap](https://kubernetes.io/docs/concepts/configuration/configmap/) · [secret](https://kubernetes.io/docs/concepts/configuration/secret/) · [encrypt data](https://kubernetes.io/docs/tasks/administer-cluster/encrypt-data/)

<a name="kb223"></a>
### 50. What are PV, PVC and StorageClass?

**Interview answer**

A PersistentVolume represents storage capacity, while a PersistentVolumeClaim requests capacity and access constraints. StorageClass identifies how dynamic storage may be provisioned, depending on driver and cluster policy. I inspect binding, node topology and volume mount events when a stateful Pod waits. I check reclaim policy and backups before deleting any claim.

**Follow-up — Does a PVC always immediately bind?**

No; volume binding mode, available capacity and topology can delay it.

*References:* P1 · Original on a reported topic · [persistent volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/) · [storage classes](https://kubernetes.io/docs/concepts/storage/storage-classes/) · [volumes](https://kubernetes.io/docs/concepts/storage/volumes/) · [E59](../research/INTERVIEW-EXPERIENCES.md#e59)

<a name="kb224"></a>
### 51. What is the difference between emptyDir, hostPath and persistent volumes?

**Interview answer**

emptyDir is Pod-scoped temporary storage and survives a container restart within that Pod, but is removed with the Pod. hostPath exposes a path on the node, tightly coupling a workload to that machine and increasing security risk. Persistent storage is appropriate for data that must survive Pod replacement, with behavior depending on the storage provider.

**Follow-up — Is emptyDir a backup?**

No; it is temporary storage.

*References:* P1 · Documentation-based · [volumes](https://kubernetes.io/docs/concepts/storage/volumes/) · [persistent volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)

**Advanced**

<a name="kb312"></a>
### 52. How would you protect Secret data in production?

**Interview answer**

I use access controls that limit Secret reads and workload identities, encryption at rest for API data, a secure external secret lifecycle if appropriate and controlled rotation. I avoid dumping sensitive values to logs or manifests in source control. Anyone who can create or modify certain workloads in a namespace can potentially gain access to Secrets they mount, so permissions require careful boundary design.

**Follow-up — Does base64 encoding hide a Secret from an authorized reader?**

No; it is reversible encoding, not confidentiality protection.

*References:* P1 · Documentation-based · [secret](https://kubernetes.io/docs/concepts/configuration/secret/) · [encrypt data](https://kubernetes.io/docs/tasks/administer-cluster/encrypt-data/) · [rbac](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) · [service accounts](https://kubernetes.io/docs/concepts/security/service-accounts/)

<a name="topic-6"></a>
## 6. Authorization, policy and isolation

**Intermediate**

<a name="kb225"></a>
### 53. What is a service account and how does RBAC use it?

**Interview answer**

A ServiceAccount identifies processes running in a namespace when they access Kubernetes APIs. RBAC grants verbs on resources through Roles or ClusterRoles and bindings. I use a distinct account with least privilege, disable token mounting where unnecessary and validate the exact permission. It does not automatically grant access to an external cloud service.

**Follow-up — How do you check whether the current identity can list Pods?**

kubectl auth can-i list pods -n demo.

*References:* P1 · Original on a reported topic · [service accounts](https://kubernetes.io/docs/concepts/security/service-accounts/) · [rbac](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) · [kubectl_auth_can i](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_auth/kubectl_auth_can-i/) · [E58](../research/INTERVIEW-EXPERIENCES.md#e58)

<a name="kb226"></a>
### 54. What is the difference between Role, ClusterRole and their bindings?

**Interview answer**

A Role is namespaced. ClusterRole can define cluster-scoped permissions or reusable rules. A RoleBinding grants permissions within its namespace even when it references a ClusterRole; a ClusterRoleBinding grants at cluster scope. I start with narrow namespace permissions and avoid broad wildcard verbs or resources unless explicitly justified.

**Follow-up — Can a RoleBinding grant node management cluster-wide?**

No; it is limited to namespace scope.

*References:* P1 · Documentation-based · [rbac](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) · [namespaces](https://kubernetes.io/docs/concepts/overview/working-with-objects/namespaces/)

<a name="kb228"></a>
### 55. How do ResourceQuota and LimitRange differ?

**Interview answer**

ResourceQuota restricts aggregate consumption or object counts in a namespace. LimitRange can default or constrain per-container or Pod settings depending on configuration. A workload may be rejected at admission because of quota even when worker nodes appear idle. I inspect the rejection event and current quota before adjusting a specific resource request.

**Follow-up — What happens when a Pod is rejected before creation?**

There may be no Pod to inspect; controller events or the client error can show admission failure.

*References:* P1 · Documentation-based · [resource quotas](https://kubernetes.io/docs/concepts/policy/resource-quotas/) · [limit range](https://kubernetes.io/docs/concepts/policy/limit-range/) · [manage resources containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)

**Advanced**

<a name="kb304"></a>
### 56. How would you design a namespace for a less-trusted development team?

**Interview answer**

I combine namespace-scoped RBAC, resource quota, appropriate LimitRange, NetworkPolicies and Pod Security controls. I use narrowly scoped workload identities and keep secrets and cluster-level access separate. A namespace is a convenient organizational boundary, not complete tenant isolation. For stronger isolation requirements I evaluate dedicated clusters or nodes and the actual threat model.

**Follow-up — Do namespace boundaries alone restrict Pod-to-Pod traffic?**

No; network isolation requires suitable policy and implementation.

*References:* P1 · Original on a reported topic · [namespaces](https://kubernetes.io/docs/concepts/overview/working-with-objects/namespaces/) · [rbac](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) · [network policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/) · [resource quotas](https://kubernetes.io/docs/concepts/policy/resource-quotas/) · [pod security admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/) · [security context](https://kubernetes.io/docs/tasks/configure-pod-container/security-context/) · [E58](../research/INTERVIEW-EXPERIENCES.md#e58)

<a name="kb306"></a>
### 57. What does Pod Security Admission enforce and what doesn't it do?

**Interview answer**

Pod Security Admission can enforce, audit or warn against Pod Security Standard violations in a namespace, with version-aware settings. It deals with workload privilege and related configuration; it does not replace RBAC, image trust, runtime detection or network isolation. I validate existing workloads before enforcing a more restrictive policy and use staged rollout with an approved exception process.

**Follow-up — Will warn mode block an offending Pod?**

No; enforce mode rejects violations, while warn informs the caller.

*References:* P1 · Original on a reported topic · [pod security admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/) · [security context](https://kubernetes.io/docs/tasks/configure-pod-container/security-context/) · [rbac](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) · [E58](../research/INTERVIEW-EXPERIENCES.md#e58)

## Quick revision

- [What does Kubernetes do that Docker alone does not?](#kb102) · [What makes kubectl apply different from kubectl create or replace?](#kb227) · [Why is etcd backup and restore an operational concern?](#kb307)
- [How do Deployment, Pod and Service fit together?](#kb101) · [How do you separate readiness and liveness?](#kb201) · [How would you design an application rollout that is safe for active connections?](#kb302)
- [How do CPU and memory requests differ from limits?](#kb209) · [Why might additional replicas fail to improve availability?](#kb301)
- [How does ClusterIP, NodePort and LoadBalancer differ?](#kb215) · [How do you diagnose a failure across the Kubernetes request path?](#kb303)
- [What are ConfigMaps and Secrets used for?](#kb222) · [How would you protect Secret data in production?](#kb312)
- [What is a service account and how does RBAC use it?](#kb225) · [How would you design a namespace for a less-trusted development team?](#kb304)

## References

Official technical references reviewed in this chapter.

- [architecture](https://kubernetes.io/docs/concepts/architecture/)
- [components](https://kubernetes.io/docs/concepts/overview/components/)
- [kubernetes objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/kubernetes-objects/)
- [labels](https://kubernetes.io/docs/concepts/overview/working-with-objects/labels/)
- [namespaces](https://kubernetes.io/docs/concepts/overview/working-with-objects/namespaces/)
- [pods](https://kubernetes.io/docs/concepts/workloads/pods/)
- [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/)
- [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [replicaset](https://kubernetes.io/docs/concepts/workloads/controllers/replicaset/)
- [statefulset](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/)
- [daemonset](https://kubernetes.io/docs/concepts/workloads/controllers/daemonset/)
- [job](https://kubernetes.io/docs/concepts/workloads/controllers/job/)
- [cron jobs](https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/)
- [liveness readiness startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)
- [manage resources containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)
- [pod qos](https://kubernetes.io/docs/concepts/workloads/pods/pod-qos/)
- [scheduling eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/)
- [taint and toleration](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/)
- [assign pod node](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/)
- [configure pdb](https://kubernetes.io/docs/tasks/run-application/configure-pdb/)
- [horizontal pod autoscale](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/)
- [nodes](https://kubernetes.io/docs/concepts/architecture/nodes/)
- [service](https://kubernetes.io/docs/concepts/services-networking/service/)
- [endpoint slices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/)
- [dns pod service](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/)
- [services networking](https://kubernetes.io/docs/concepts/services-networking/)
- [network policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/)
- [ingress](https://kubernetes.io/docs/concepts/services-networking/ingress/)
- [gateway](https://kubernetes.io/docs/concepts/services-networking/gateway/)
- [configmap](https://kubernetes.io/docs/concepts/configuration/configmap/)
- [secret](https://kubernetes.io/docs/concepts/configuration/secret/)
- [persistent volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)
- [storage classes](https://kubernetes.io/docs/concepts/storage/storage-classes/)
- [volumes](https://kubernetes.io/docs/concepts/storage/volumes/)
- [rbac](https://kubernetes.io/docs/reference/access-authn-authz/rbac/)
- [service accounts](https://kubernetes.io/docs/concepts/security/service-accounts/)
- [pod security admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/)
- [configure access multiple clusters](https://kubernetes.io/docs/tasks/access-application-cluster/configure-access-multiple-clusters/)
- [debug pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/)
- [debug service](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/)
- [kubectl_logs](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_logs/)
- [kubectl_rollout_status](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_rollout/kubectl_rollout_status/)
- [images](https://kubernetes.io/docs/concepts/containers/images/)
- [node pressure eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/)
- [security context](https://kubernetes.io/docs/tasks/configure-pod-container/security-context/)
- [resource quotas](https://kubernetes.io/docs/concepts/policy/resource-quotas/)
- [limit range](https://kubernetes.io/docs/concepts/policy/limit-range/)
- [server side apply](https://kubernetes.io/docs/reference/using-api/server-side-apply/)
- [configure upgrade etcd](https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/)
- [init containers](https://kubernetes.io/docs/concepts/workloads/pods/init-containers/)
- [sidecar containers](https://kubernetes.io/docs/concepts/workloads/pods/sidecar-containers/)
- [safely drain node](https://kubernetes.io/docs/tasks/administer-cluster/safely-drain-node/)
- [kubectl_auth_can i](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_auth/kubectl_auth_can-i/)
- [version skew policy](https://kubernetes.io/docs/releases/version-skew-policy/)
- [debug cluster](https://kubernetes.io/docs/tasks/debug/debug-cluster/)
- [debug running pod](https://kubernetes.io/docs/tasks/debug/debug-application/debug-running-pod/)
- [pod priority preemption](https://kubernetes.io/docs/concepts/scheduling-eviction/pod-priority-preemption/)
- [topology spread constraints](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/)
- [kubectl](https://kubernetes.io/docs/reference/kubectl/)
- [encrypt data](https://kubernetes.io/docs/tasks/administer-cluster/encrypt-data/)

[Home](../README.md) · [Concepts](kubernetes.md) · [Scenarios and tricky](kubernetes-scenarios-and-tricky.md) · [Debug](../cheatsheets/kubernetes.md)
