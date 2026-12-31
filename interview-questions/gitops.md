# GitOps and Argo CD · 25 interview questions

<!-- expanded-subject: gitops -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/gitops.md) · [Scenarios and tricky](gitops-scenarios-and-tricky.md)

Read the GitOps model, Argo CD components and Application definitions. Then trace the reviewed artifact to desired state, compare it with the cluster, and practice diagnosing sync, health and resource ownership.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](gitops-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/gitops.md).
- [1. GitOps foundations and controllers](#topic-1) · 10 questions · [Basic](#go101) / [Advanced](#go306)
- [2. Rendering, synchronization and resource ownership](#topic-2) · 8 questions · [Intermediate](#go201)
- [3. Security, release policy and recovery](#topic-3) · 7 questions · [Intermediate](#go208) / [Advanced](#go301)

<a name="topic-1"></a>
## 1. GitOps foundations and controllers

**Basic**

<a name="basic"></a>
<a name="go101"></a>
### 1. How does GitOps work with Argo CD?

**Interview answer**

I store reviewed desired application state in Git. Argo CD reads the source, renders manifests, compares them with the actual cluster state and reconciles differences according to configured policy. For example merging a new approved image digest into the deployment repo can drive a rollout without giving the build pipeline cluster-admin access. I track the Git revision, sync status and application health separately.

**Follow-up — Does a Git commit immediately prove deployment succeeded?**

No; check the controller's observed revision, sync result and workload health.

*References:* P0 · Documentation-based · [opengitops.dev](https://opengitops.dev/) · [auto_sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/) · [architecture](https://argo-cd.readthedocs.io/en/stable/operator-manual/architecture/)

<a name="go102"></a>
### 2. What are the core principles of GitOps?

**Interview answer**

GitOps uses declarative desired state, versioned and immutable history, automatic pulling of desired state and continuous reconciliation between desired and observed state. This means I describe what should run rather than relying on a manual sequence of cluster mutations. A controller detects divergence and acts or alerts according to policy. Git becomes the reviewed record of configuration change.

**Follow-up — Does GitOps mean store all data in Git?**

No; persistent application data and secrets need appropriate dedicated storage and protection.

*References:* P0 · Documentation-based · [opengitops.dev](https://opengitops.dev/)

<a name="go103"></a>
### 3. What is the difference between CI and GitOps CD?

**Interview answer**

CI produces and verifies an artifact, such as an image. A GitOps delivery flow updates reviewed desired state to reference that approved artifact, and the deployment controller applies it to the target. This separates build credentials from cluster deployment access. I still verify artifact provenance, policies and actual workload outcome; updating Git is not the last step of a successful release.

**Follow-up — Can CI update a config repository?**

Yes, through reviewed mechanisms that preserve source-of-truth ownership.

*References:* P0 · Documentation-based · [opengitops.dev](https://opengitops.dev/) · [auto_sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/)

<a name="go104"></a>
### 4. What are the main components of Argo CD?

**Interview answer**

The API server exposes Argo CD interactions and authentication, the repository server retrieves and renders desired manifests, and the application controller compares desired and live state and performs reconciliation. Other components support authentication, caching and generated applications. I use component responsibilities to separate source fetch errors, manifest generation failures and cluster apply or health failures.

**Follow-up — Where does a rendering error often originate?**

Check repository-server/application source generation evidence first.

*References:* P0 · Documentation-based · [architecture](https://argo-cd.readthedocs.io/en/stable/operator-manual/architecture/)

<a name="go105"></a>
### 5. What is an Argo CD Application?

**Interview answer**

An Application defines the desired source, destination cluster and namespace, project, and sync policy. The source can be a Git path or supported chart configuration. It gives the controller an object to compare and manage related resources. I check the exact Application, target revision and destination before initiating a sync, because the same repo can be used by multiple environments.

**Follow-up — Does an Application automatically have permission everywhere?**

No; project and cluster access boundaries matter.

*References:* P0 · Documentation-based · [application specification](https://argo-cd.readthedocs.io/en/stable/user-guide/application-specification/) · [projects](https://argo-cd.readthedocs.io/en/stable/user-guide/projects/)

<a name="go106"></a>
### 6. What is an AppProject?

**Interview answer**

An AppProject groups applications and restricts allowed source repositories, destinations and resource kinds. It creates a policy boundary for teams or environments. For example I can permit a team to deploy from one approved repo into its namespace and restrict cluster-wide objects. This complements Kubernetes permissions and Argo CD RBAC rather than replacing them.

**Follow-up — Should all applications use an unrestricted default project?**

No; scope source, destination and resource access to their needs.

*References:* P0 · Documentation-based · [projects](https://argo-cd.readthedocs.io/en/stable/user-guide/projects/) · [rbac](https://argo-cd.readthedocs.io/en/stable/operator-manual/rbac/)

<a name="go107"></a>
### 7. How do sync status and health status differ?

**Interview answer**

Sync status compares live resource definitions to rendered desired state. Health status is an assessment of resource operation, such as Deployment readiness, based on built-in or custom checks. They answer different questions: a resource may match Git but be restarting or unschedulable. I check both, then test representative user traffic for important releases.

**Follow-up — Can OutOfSync be Healthy?**

Yes; the live workload can operate while its config diverges from desired state.

*References:* P0 · Documentation-based · [health](https://argo-cd.readthedocs.io/en/stable/operator-manual/health/) · [diffing](https://argo-cd.readthedocs.io/en/stable/user-guide/diffing/)

<a name="go108"></a>
### 8. What is automated sync versus manual sync?

**Interview answer**

Automated sync allows Argo CD to reconcile an out-of-sync application automatically when the configured conditions allow. Manual sync requires an authorized operator or system to request the operation. I choose based on risk and release policies and check prune/self-heal separately. Even an automated sync can be blocked or fail due to permissions, windows or manifests.

**Follow-up — Does auto sync always retry any failed revision forever?**

No; retry settings and auto-sync semantics determine behavior.

*References:* P0 · Documentation-based · [auto_sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/)

<a name="go109"></a>
### 9. How do Argo CD and Helm work together?

**Interview answer**

Argo CD can use Helm to render charts into Kubernetes manifests and then manage those resources through Argo CD reconciliation. It is not simply equivalent to Helm managing the release lifecycle directly. I review the chart version, values and generated resources in the application source, then troubleshoot Argo CD sync and resource health. I avoid running independent Helm upgrades against the same managed resources.

**Follow-up — Where should chart values change?**

In the approved GitOps source or configured values mechanism.

*References:* P0 · Documentation-based · [helm](https://argo-cd.readthedocs.io/en/stable/user-guide/helm/) · [application specification](https://argo-cd.readthedocs.io/en/stable/user-guide/application-specification/)

**Advanced**

<a name="go306"></a>
### 10. How do Argo CD and Flux differ at a high level?

**Interview answer**

Both are Kubernetes-oriented GitOps tools that reconcile declared desired state from versioned sources. Argo CD provides an application-centric view and its own UI/API, while Flux organizes reconciliation across controllers and custom resources. I choose based on team workflow, tenancy, operational skill and supported integration rather than saying one is always superior. Both require careful source trust and ownership.

**Follow-up — Does either tool replace CI image builds?**

No; they generally consume declared deployable state and artifacts.

*References:* P1 · Documentation-based · [architecture](https://argo-cd.readthedocs.io/en/stable/operator-manual/architecture/) · [concepts](https://fluxcd.io/flux/concepts/) · [opengitops.dev](https://opengitops.dev/)

<a name="topic-2"></a>
## 2. Rendering, synchronization and resource ownership

**Intermediate**

<a name="intermediate"></a>
<a name="go201"></a>
### 11. How do prune and self-heal differ?

**Interview answer**

Prune permits deletion of resources that Argo CD tracks but no longer appear in desired state, according to policy. Self-heal allows reconciliation of live drift even without a new desired revision. I enable each only after verifying ownership, exclusions and deletion protections. Accidental removal from Git can become deletion if prune is enabled, while a manual hotfix can disappear if self-heal is active.

**Follow-up — Does auto sync automatically enable prune?**

No; automated pruning is a separate setting.

*References:* P1 · Documentation-based · [auto_sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/) · [sync options](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-options/)

<a name="go202"></a>
### 12. How should you promote an image using GitOps?

**Interview answer**

I build and verify an immutable artifact, then update a reviewed desired-state reference such as an image digest. The controller observes the approved revision, reconciles the target and reports status. I verify the live workload actually uses the expected image. If an automated image-update tool is used, I give it scoped write access and preserve review requirements.

**Follow-up — Does Argo CD automatically deploy any new tag pushed into a registry?**

Not merely because an image is pushed; desired state or a configured image-update automation must change.

*References:* P1 · Documentation-based · [opengitops.dev](https://opengitops.dev/) · [application specification](https://argo-cd.readthedocs.io/en/stable/user-guide/application-specification/)

<a name="go203"></a>
### 13. How do Argo CD sync waves and hooks work?

**Interview answer**

Sync waves order resources by integer annotation during synchronization, alongside the phase and other controller ordering rules. Hooks are resources that run at specific lifecycle phases such as pre-sync. I use them for bounded prerequisite and verification operations, and test failure paths. Waves alone do not make a database migration or external dependency safe.

**Follow-up — Can a later wave proceed if an earlier resource remains unhealthy?**

It can be blocked by previous required health/sync state; inspect the exact operation.

*References:* P1 · Documentation-based · [sync waves](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-waves/) · [resource_hooks](https://argo-cd.readthedocs.io/en/stable/user-guide/resource_hooks/)

<a name="go204"></a>
### 14. What is an ApplicationSet?

**Interview answer**

ApplicationSet generates Argo CD Application resources from templates and generators, such as a set of environment directories or cluster inventory. It reduces repetitive Application definitions, but the generated resources still follow their own policies. I review the generator input and destination list to avoid suddenly creating or deleting applications across environments.

**Follow-up — Where do you edit a generated Application's durable settings?**

In the ApplicationSet template or generator source, rather than overriding a field the controller manages.

*References:* P1 · Documentation-based · [applicationset](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/)

<a name="go205"></a>
### 15. How do you manage prerequisites such as CRDs and operators?

**Interview answer**

I separate required CRDs and controllers from the custom resources that depend on them, order sync appropriately and verify the controller is ready. Argo CD sync options can address specific dry-run behavior for CRDs, but they do not guarantee an operator is functioning. I also review ownership, versions and whether deleting a CRD could remove important custom resources.

**Follow-up — Should I disable all dry-run validation for a missing CRD?**

No; establish exact prerequisite and scope any applicable setting.

*References:* P1 · Documentation-based · [sync options](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-options/) · [sync waves](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-waves/) · [resource_hooks](https://argo-cd.readthedocs.io/en/stable/user-guide/resource_hooks/)

<a name="go206"></a>
### 16. How do you handle persistent OutOfSync caused by an expected controller mutation?

**Interview answer**

I inspect the desired and live fields and their owners, then determine whether another expected controller legitimately mutates a field, such as a HorizontalPodAutoscaler's replica count. I use a narrow documented ignore-difference rule only after confirming ownership. I do not ignore broad resource sections to hide unexplained drift. I also check whether the rule applies during sync or only comparison.

**Follow-up — Does ignoreDifferences change apply behavior by default?**

Not automatically for all configurations; RespectIgnoreDifferences is a relevant sync option.

*References:* P1 · Documentation-based · [diffing](https://argo-cd.readthedocs.io/en/stable/user-guide/diffing/) · [sync options](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-options/)

<a name="go207"></a>
### 17. What is resource tracking and why does it matter for prune?

**Interview answer**

Resource tracking associates live objects with the managing Application, using configured labels or annotations. Accurate tracking helps Argo CD compare and manage the correct objects. Before pruning I inspect the exact deletion candidates and ensure the application owns them; shared objects or tracking conflicts can cause unexpected changes. I treat storage and cluster-scoped resources with particular care.

**Follow-up — Can two applications safely own the same resource without coordination?**

No; competing ownership can cause reconciliation conflict.

*References:* P1 · Documentation-based · [resource_tracking](https://argo-cd.readthedocs.io/en/stable/user-guide/resource_tracking/) · [sync options](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-options/) · [app_deletion](https://argo-cd.readthedocs.io/en/stable/user-guide/app_deletion/)

<a name="go210"></a>
### 18. How do you manage multiple sources and environment overlays?

**Interview answer**

An Application may use supported multi-source definitions or render environment-specific Kustomize overlays or Helm values. I keep ownership clear and inspect the final combined desired manifests, because source ordering and duplicate resource names can cause conflicts or override behavior. I prefer straightforward reviewed source structure and pin revisions or versions where practical.

**Follow-up — Does a Helm values file guarantee how a custom template renders?**

No; inspect the actual rendered desired manifests.

*References:* P1 · Documentation-based · [multiple_sources](https://argo-cd.readthedocs.io/en/stable/user-guide/multiple_sources/) · [kustomize](https://argo-cd.readthedocs.io/en/stable/user-guide/kustomize/) · [helm](https://argo-cd.readthedocs.io/en/stable/user-guide/helm/)

<a name="topic-3"></a>
## 3. Security, release policy and recovery

**Intermediate**

<a name="go208"></a>
### 19. How do you secure GitOps repository and cluster credentials?

**Interview answer**

I grant the controller only repository access and destination cluster permissions necessary for its applications. Repository authentication is stored through approved secret mechanisms, separate from plaintext manifests. Project restrictions constrain sources and destinations while RBAC limits user operations. I rotate credentials and verify a test application still reconciles without trusting unreviewed repository content.

**Follow-up — Should the CI job use Argo CD's cluster credential?**

No; keep build and deployment identities separate unless explicitly justified and scoped.

*References:* P1 · Documentation-based · [private repositories](https://argo-cd.readthedocs.io/en/stable/user-guide/private-repositories/) · [rbac](https://argo-cd.readthedocs.io/en/stable/operator-manual/rbac/) · [projects](https://argo-cd.readthedocs.io/en/stable/user-guide/projects/)

<a name="go209"></a>
### 20. What are sync windows and why use them?

**Interview answer**

Sync windows restrict or permit synchronization in defined time periods for matching applications, clusters or namespaces. Teams may use them for maintenance or risk-controlled release periods. I verify whether a current operation is blocked by an intended window, whether manual sync is permitted, and define an authorized emergency path rather than changing the window ad hoc.

**Follow-up — Does a sync window make a bad release safe?**

No; approval, test evidence and recovery still matter.

*References:* P1 · Documentation-based · [sync_windows](https://argo-cd.readthedocs.io/en/stable/user-guide/sync_windows/) · [auto_sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/)

**Advanced**

<a name="advanced"></a>
<a name="go301"></a>
### 21. What happens during an emergency manual change?

**Interview answer**

Reconciliation can reverse a change that is not represented in desired state. I coordinate the authorized exception and, if necessary, temporarily pause self-healing or synchronization only at the correct owning object and scope. I record the durable corrective change in Git, re-enable policy promptly and observe another reconciliation. ApplicationSet or a parent Application may also control the setting I am trying to change.

**Follow-up — Can I manually patch generated Application policy and assume it persists?**

No; correct the controlling configuration and verify it stays changed.

*References:* P1 · Documentation-based · [auto_sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/) · [applicationset](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/)

<a name="go302"></a>
### 22. How do you roll back a GitOps deployment safely?

**Interview answer**

I establish the last compatible artifact and configuration, then revert or update reviewed desired state to restore that version. I verify the target revision and actual workload outcome. An Argo CD historical rollback is not available with automated sync enabled, and a direct rollback can be reversed by Git reconciliation if Git remains wrong. Database migrations and persisted state require separate compatibility decisions.

**Follow-up — Can reverting Git undo a destructive database migration?**

No; application rollback and data recovery are separate.

*References:* P1 · Documentation-based · [auto_sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/) · [opengitops.dev](https://opengitops.dev/)

<a name="go303"></a>
### 23. How do you distinguish reconciliation retries from permanently invalid desired state?

**Interview answer**

I inspect the application operation phase, revision, retry settings and first actionable error. A transient repository or cluster outage might recover on a bounded retry, but an invalid manifest or denied policy requires a reviewed source or permission correction. I avoid repeatedly forcing sync because it can amplify failures. I verify the corrected revision deploys and health stays stable.

**Follow-up — Can automated sync always retry the same failed revision?**

No; specific retry policy and automatic sync deduplication apply.

*References:* P1 · Documentation-based · [auto_sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/) · [faq](https://argo-cd.readthedocs.io/en/stable/faq/)

<a name="go304"></a>
### 24. How would you design GitOps for multiple teams or clusters?

**Interview answer**

I define environment and team boundaries using approved repositories, destination restrictions, resource kinds and scoped operator permissions. ApplicationSet can generate consistent Applications across intended targets, but I preview the generator output and control deletion policies. I separate shared cluster resources from application ownership and monitor reconciliation status for each target. One cluster failure should not cause uncontrolled cross-cluster changes.

**Follow-up — Should a team be able to create arbitrary cluster-wide roles?**

No; establish platform-owned resources and enforce least privilege.

*References:* P1 · Documentation-based · [projects](https://argo-cd.readthedocs.io/en/stable/user-guide/projects/) · [rbac](https://argo-cd.readthedocs.io/en/stable/operator-manual/rbac/) · [applicationset](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/)

<a name="go305"></a>
### 25. How are Argo CD and Argo Rollouts related?

**Interview answer**

Argo CD reconciles desired resources from versioned sources. Argo Rollouts is a separate Kubernetes controller for progressive delivery strategies such as canary or blue-green deployments. Argo CD can manage Rollout resources, while the rollout controller manages step progression and analysis under its configuration. I use both where justified and verify which controller owns each decision.

**Follow-up — Does Argo CD itself supply all canary analysis behavior automatically?**

No; configure the appropriate rollout controller and analysis checks.

*References:* P1 · Documentation-based · [rollouts](https://argoproj.github.io/rollouts/) · [architecture](https://argo-cd.readthedocs.io/en/stable/operator-manual/architecture/)

## Quick revision

- [How does GitOps work with Argo CD?](#go101) · [How do Argo CD and Flux differ at a high level?](#go306)
- [How do prune and self-heal differ?](#go201)
- [How do you secure GitOps repository and cluster credentials?](#go208) · [What happens during an emergency manual change?](#go301)

## References

Official technical references reviewed in this chapter.

- [opengitops.dev](https://opengitops.dev/)
- [auto_sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/)
- [architecture](https://argo-cd.readthedocs.io/en/stable/operator-manual/architecture/)
- [application specification](https://argo-cd.readthedocs.io/en/stable/user-guide/application-specification/)
- [health](https://argo-cd.readthedocs.io/en/stable/operator-manual/health/)
- [diffing](https://argo-cd.readthedocs.io/en/stable/user-guide/diffing/)
- [sync options](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-options/)
- [sync waves](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-waves/)
- [resource_hooks](https://argo-cd.readthedocs.io/en/stable/user-guide/resource_hooks/)
- [projects](https://argo-cd.readthedocs.io/en/stable/user-guide/projects/)
- [rbac](https://argo-cd.readthedocs.io/en/stable/operator-manual/rbac/)
- [applicationset](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/)
- [resource_tracking](https://argo-cd.readthedocs.io/en/stable/user-guide/resource_tracking/)
- [helm](https://argo-cd.readthedocs.io/en/stable/user-guide/helm/)
- [kustomize](https://argo-cd.readthedocs.io/en/stable/user-guide/kustomize/)
- [private repositories](https://argo-cd.readthedocs.io/en/stable/user-guide/private-repositories/)
- [faq](https://argo-cd.readthedocs.io/en/stable/faq/)
- [multiple_sources](https://argo-cd.readthedocs.io/en/stable/user-guide/multiple_sources/)
- [sync_windows](https://argo-cd.readthedocs.io/en/stable/user-guide/sync_windows/)
- [concepts](https://fluxcd.io/flux/concepts/)
- [rollouts](https://argoproj.github.io/rollouts/)
- [argocd_app_get](https://argo-cd.readthedocs.io/en/stable/user-guide/commands/argocd_app_get/)
- [app_deletion](https://argo-cd.readthedocs.io/en/stable/user-guide/app_deletion/)

[Home](../README.md) · [Concepts](gitops.md) · [Scenarios and tricky](gitops-scenarios-and-tricky.md) · [Debug](../cheatsheets/gitops.md)
