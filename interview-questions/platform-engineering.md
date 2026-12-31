# Platform engineering · 24 interview questions

<!-- expanded-subject: platform-engineering -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/platform-engineering.md) · [Scenarios and tricky](platform-engineering-scenarios-and-tricky.md)

Learn the internal developer platform as a product: first identify repeated developer needs, then design an appropriate supported workflow and operating boundary. Study the delivery contract, access, reliability and measurements without memorizing one vendor. All examples are hypothetical, not claims of a real platform-engineering project.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](platform-engineering-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/platform-engineering.md).
- [1. Platform purpose, operating model and developer experience](#topic-1) · 12 questions · [Basic](#pe101) / [Intermediate](#pe201) / [Advanced](#pe302)
- [2. Self-service architecture, templates and delivery contracts](#topic-2) · 9 questions · [Intermediate](#pe202) / [Advanced](#pe303)
- [3. Tenant isolation, guardrails and cost](#topic-3) · 3 questions · [Intermediate](#pe207) / [Advanced](#pe301)

<a name="topic-1"></a>
## 1. Platform purpose, operating model and developer experience

**Basic**

<a name="basic"></a>
<a name="pe101"></a>
### 1. What is platform engineering solving?

**Interview answer**

Platform engineering helps development teams ship and run software without rebuilding the same infrastructure and operational workflow each time. A platform team operates shared capabilities as an internal product. Instead of a developer raising tickets for a repository, pipeline, namespace and dashboard, a small self-service workflow can provision them using approved defaults. The goal is less repetitive work and safer delivery, not just buying another tool.

**Follow-up — Is creating a Kubernetes cluster enough?**

No. The platform needs usable workflows, service ownership, guardrails, and a way to improve based on developer feedback.

*References:* P0 · Documentation-based · [what is platform engineering](https://platformengineering.org/blog/what-is-platform-engineering) · [platforms](https://tag-app-delivery.cncf.io/whitepapers/platforms/) · [platform engineering](https://dora.dev/capabilities/platform-engineering/)

<a name="pe102"></a>
### 2. What is an internal developer platform (IDP)?

**Interview answer**

An internal developer platform is the collection of shared capabilities and interfaces that helps internal developers build, deploy and operate software consistently. Common examples include templates, build pipelines, environment creation, secrets access and observability. It may use a web portal, a CLI, an API or Git-based workflows. The platform is valuable when those capabilities work together and produce an outcome the developer needs.

**Follow-up — Does every IDP need Backstage?**

No. Backstage is one option for surfacing capabilities; a small CLI or API can provide a valuable platform.

*References:* P0 · Documentation-based · [platforms](https://tag-app-delivery.cncf.io/whitepapers/platforms/) · [what is platform engineering](https://platformengineering.org/blog/what-is-platform-engineering)

<a name="pe103"></a>
### 3. How does platform engineering relate to DevOps and SRE?

**Interview answer**

DevOps is a way for development and operations to collaborate toward reliable delivery. Platform engineering builds reusable self-service systems that make those practices easier for many teams. SRE applies software engineering to reliability, including measurement, incident response and operational improvements. A company may combine these responsibilities, but the key difference is the outcome: better collaboration, reusable delivery capability, and measured reliability respectively.

**Follow-up — Does the platform team own every application's incident?**

No. Shared-platform problems belong with the platform owner; application owners remain accountable for application behavior, with escalation paths.

*References:* P0 · Documentation-based · [platforms](https://tag-app-delivery.cncf.io/whitepapers/platforms/) · [platform engineering](https://dora.dev/capabilities/platform-engineering/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

<a name="pe104"></a>
### 4. What is a golden path or paved road?

**Interview answer**

A golden path is a supported, recommended way to complete an engineering task with sensible defaults. A Node.js service starter might offer a repository, tested build configuration, a deployment manifest, identity permissions, monitoring and service ownership details. It should make normal tasks straightforward while still providing documented choices or exceptions. Teams ought to understand how to diagnose failures rather than rely on magic.

**Follow-up — Is a golden path a mandatory one-size-fits-all technology stack?**

Not necessarily. Some controls can be mandatory; the supported implementation can have multiple paths and an exception process.

*References:* P0 · Documentation-based · [platforms](https://tag-app-delivery.cncf.io/whitepapers/platforms/) · [what is platform engineering](https://platformengineering.org/blog/what-is-platform-engineering) · [writing templates](https://backstage.io/docs/features/software-templates/writing-templates/)

<a name="pe105"></a>
### 5. What is developer self-service?

**Interview answer**

Self-service is when an authorized developer can request an approved capability directly using a familiar interface, without needing a person to manually carry out the normal request. For example, requesting a test namespace can trigger validated inputs, a resource quota, scoped access, and a status response. Sensitive or expensive requests might still need authorization or review. Self-service does not mean unrestricted cloud or cluster permissions.

**Follow-up — Why include status and error handling?**

So the developer knows when the resource is usable and what to do when a step fails.

*References:* P0 · Documentation-based · [platforms](https://tag-app-delivery.cncf.io/whitepapers/platforms/) · [platform eng maturity model](https://tag-app-delivery.cncf.io/whitepapers/platform-eng-maturity-model/) · [authorizing scaffolder template details](https://backstage.io/docs/features/software-templates/authorizing-scaffolder-template-details/)

<a name="pe106"></a>
### 6. What is a software catalog and what is it used for?

**Interview answer**

A software catalog records software services, libraries, APIs and their relationships so people can find the right system and its owner. Entries might show a service name, lifecycle, documentation, repo and dependency information. Backstage often reads metadata from source-controlled files. During an incident, I use the catalog to identify the owner and links to evidence, but validate live runtime status separately.

**Follow-up — Can a catalog owner field grant production access?**

No. Display metadata is not a runtime authorization policy; enforce access separately.

*References:* P0 · Documentation-based · [software catalog](https://backstage.io/docs/features/software-catalog/) · [descriptor format](https://backstage.io/docs/features/software-catalog/descriptor-format/)

<a name="pe107"></a>
### 7. How is a developer portal different from the platform behind it?

**Interview answer**

A developer portal is a discovery and interaction layer. It might show services, documentation, deployment status and forms to start workflows. The platform behind it contains APIs, controllers, pipelines, infrastructure and policies that actually fulfill requests. A great-looking portal without reliable provisioning is not a successful platform. I design the workflow and status contract first, then make it accessible through the portal or CLI.

**Follow-up — What if the portal is down?**

If designed appropriately, existing applications and independently usable delivery paths can continue; platform status and fallback need planning.

*References:* P0 · Documentation-based · [platforms](https://tag-app-delivery.cncf.io/whitepapers/platforms/) · [software catalog](https://backstage.io/docs/features/software-catalog/) · [writing templates](https://backstage.io/docs/features/software-templates/writing-templates/)

<a name="pe108"></a>
### 8. What does platform as a product mean?

**Interview answer**

It means treating developers as the platform's internal customers. I identify their repeated problems, design a small solution, observe real usage, collect feedback and prioritize improvements based on outcomes. The team has ownership, a roadmap, support and service objectives. If a team still uses manual workarounds after onboarding, I investigate why instead of assuming the product succeeded.

**Follow-up — Does feedback mean every request becomes a feature?**

No. We prioritize common valuable needs and avoid burdening all users with niche complexity.

*References:* P0 · Documentation-based · [platform eng maturity model](https://tag-app-delivery.cncf.io/whitepapers/platform-eng-maturity-model/) · [platform engineering](https://dora.dev/capabilities/platform-engineering/)

**Intermediate**

<a name="intermediate"></a>
<a name="pe201"></a>
### 9. How would you choose the first feature?

**Interview answer**

I start by talking to a few application teams and mapping their work from request to a usable service. I identify a common delay, its causes, who owns it and a baseline measure. Then I build one narrow end-to-end pilot such as creating a repository that reaches a working test deployment, with simple docs and failure feedback. I compare time, reliability and user perception before expanding to the next workflow.

**Follow-up — Why not build a big service catalog first?**

A large catalog without usable workflows may look impressive but solve little; measure an actual outcome first.

*References:* P1 · Documentation-based · [platform eng maturity model](https://tag-app-delivery.cncf.io/whitepapers/platform-eng-maturity-model/) · [platform engineering](https://dora.dev/capabilities/platform-engineering/)

<a name="pe208"></a>
### 10. How do you measure developer experience and platform value?

**Interview answer**

I combine observed workflow outcomes and feedback. Useful signals include elapsed time from request to working environment, task success rate, support demand, satisfaction and software delivery metrics at the application level. I compare before and after for similar workloads and check for hidden manual work. For example, 20-minute provisioning is not progress if deployment still takes a day due to a new review queue.

**Follow-up — Would you use deployment frequency to rank individual developers?**

No. It is a service or team delivery signal, not a safe individual productivity score.

*References:* P1 · Documentation-based · [platform engineering](https://dora.dev/capabilities/platform-engineering/) · [dora metrics](https://dora.dev/guides/dora-metrics/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

<a name="pe209"></a>
### 11. How would you define reliability for a platform service?

**Interview answer**

I define the internal user's success condition rather than only monitoring the portal server. For an environment provisioning API, I can measure the fraction of eligible requests that produce usable approved environments within a defined time window. A separate availability and latency indicator can reveal API failures. I set targets with users and account for dependency failures; a green portal is not proof its workflows are reliable.

**Follow-up — What if there are zero requests in the measurement window?**

The request-based ratio is undefined; report no eligible traffic and monitor availability separately.

*References:* P1 · Documentation-based · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [platforms](https://tag-app-delivery.cncf.io/whitepapers/platforms/) · [platform engineering](https://dora.dev/capabilities/platform-engineering/)

**Advanced**

<a name="pe302"></a>
### 12. When should you build a platform capability instead of buying or reusing one?

**Interview answer**

I first understand what outcome users need and inventory working internal or managed tools. I reuse a suitable capability when integration, support, security and cost fit. I build only when a material gap remains, such as a unique provisioning contract that ties together existing services. The calculation includes operations, upgrades, dependency risk and migration, not just initial development effort.

**Follow-up — Is open source always cheaper?**

Not necessarily. Hosting, upgrades, security patches, integration and ownership still have ongoing costs.

*References:* P1 · Documentation-based · [platforms](https://tag-app-delivery.cncf.io/whitepapers/platforms/) · [platform engineering](https://dora.dev/capabilities/platform-engineering/) · [platform eng maturity model](https://tag-app-delivery.cncf.io/whitepapers/platform-eng-maturity-model/)

<a name="topic-2"></a>
## 2. Self-service architecture, templates and delivery contracts

**Intermediate**

<a name="pe202"></a>
### 13. What should be included in a production-ready service template?

**Interview answer**

I would start with a minimal service skeleton, versioned dependencies, tests, build and artifact publication, a compatible delivery configuration, scoped identity, secret references, resource defaults, observability and owner metadata. I include health and rollback guidance plus a clear way to customize. The exact template depends on the target runtime; a static site and a database-backed API need different assumptions.

**Follow-up — Where should database credentials live?**

In an authorized secret system, not as plaintext inside the generated repository or template.

*References:* P1 · Documentation-based · [platforms](https://tag-app-delivery.cncf.io/whitepapers/platforms/) · [writing templates](https://backstage.io/docs/features/software-templates/writing-templates/) · [final](https://csrc.nist.gov/pubs/sp/800/218/final) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

<a name="pe203"></a>
### 14. How do you provision infrastructure safely through self-service?

**Interview answer**

I expose a small request contract with allowed parameters, check authorization and policy at the execution boundary, record an audit identifier, and use a scoped automation identity to apply a versioned infrastructure definition. The workflow records progress and returns a usable result, not an assumed success. More privileged, costly or sensitive changes require approval. If a step fails, it reports what was created and uses a planned compensating or reconciliation path.

**Follow-up — Why not give the portal admin credentials for every downstream action?**

That expands the blast radius and can enable unauthorized operations; scope permissions by identity, action and tenant.

*References:* P1 · Documentation-based · [authorizing scaffolder template details](https://backstage.io/docs/features/software-templates/authorizing-scaffolder-template-details/) · [configuration](https://backstage.io/docs/features/software-templates/configuration/) · [rbac](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) · [validating admission policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/)

<a name="pe204"></a>
### 15. What makes a self-service API idempotent?

**Interview answer**

A request is idempotent when repeating the same logical operation has the same intended effect, instead of creating another copy each time. I use a stable request identifier or desired resource identity, record state and detect retries. If the system times out after resource creation, it checks the actual result before starting another creation. Idempotency also has limits: a genuinely changed request needs a defined update or conflict behavior.

**Follow-up — Does returning HTTP 200 make an action idempotent?**

No. The meaning comes from stable effects and retry semantics, not the status code alone.

*References:* P1 · Documentation-based · [platforms](https://tag-app-delivery.cncf.io/whitepapers/platforms/) · [composite resources](https://docs.crossplane.io/latest/composition/composite-resources/) · [compositions](https://docs.crossplane.io/latest/composition/compositions/)

<a name="pe205"></a>
### 16. How do platform teams use infrastructure as code and GitOps?

**Interview answer**

Infrastructure as code makes infrastructure definitions reviewable and reproducible. GitOps adds a versioned declarative desired state that agents pull and continuously reconcile. A platform may expose a simplified service request that generates or updates approved desired state; downstream tooling then realizes it. I define clear ownership between automation systems so two controllers do not fight over the same resource.

**Follow-up — Is a CI pipeline that pushes kubectl apply necessarily GitOps?**

No. That alone does not establish the OpenGitOps pull and continuous reconciliation principles.

*References:* P1 · Original on a reported topic · [platforms](https://tag-app-delivery.cncf.io/whitepapers/platforms/) · [opengitops.dev](https://opengitops.dev/) · [final](https://csrc.nist.gov/pubs/sp/800/218/final) · [E116](../research/INTERVIEW-EXPERIENCES.md#e116)

<a name="pe206"></a>
### 17. What is Crossplane's role in an internal platform?

**Interview answer**

Crossplane can expose a platform-specific composite resource API. Its composition maps the input into managed or other Kubernetes resources reconciled by controllers and providers. A development team might request a standard database class without learning every provider parameter. I define the contract, authorization, lifecycle behavior, status and supported version before using it. Crossplane v2 and older API scopes differ, so use the installed version's docs.

**Follow-up — Does setting a composite resource Ready mean the application is healthy?**

It means its composed resources meet the reported readiness checks. End-to-end service checks may be separate.

*References:* P1 · Documentation-based · [composite resources](https://docs.crossplane.io/latest/composition/composite-resources/) · [compositions](https://docs.crossplane.io/latest/composition/compositions/)

<a name="pe210"></a>
### 18. How would you evolve a template without breaking existing users?

**Interview answer**

I version shared templates and dependencies, test generated output and supported runtime combinations, and roll out changes to a pilot. New projects can use a newer stable template while existing projects stay pinned until an explicit compatible upgrade. I publish input changes, compatibility, migration and deprecation guidance. Generated repositories are not disposable copies; preserve customer customization and upgrade only owned changes.

**Follow-up — Can I undo every template update by changing the latest version pointer?**

That protects future requests but does not update repositories and resources already created.

*References:* P1 · Documentation-based · [writing templates](https://backstage.io/docs/features/software-templates/writing-templates/) · [configuration](https://backstage.io/docs/features/software-templates/configuration/) · [final](https://csrc.nist.gov/pubs/sp/800/218/final)

<a name="pe211"></a>
### 19. How would you onboard a legacy application onto a platform?

**Interview answer**

I first map how it builds, is configured, receives secrets, is deployed and recovered. I add a small repeatable workflow around its current safe operating model, with diagnostics and a rollback path. Then I adopt supported artifacts, checks and observability incrementally, avoiding a forced rewrite or simultaneous infrastructure migration. I validate the existing application's behavior and customer delivery as each step changes.

**Follow-up — What if it cannot be containerized immediately?**

Offer a supported appropriate alternative path if justified; modernization can be staged.

*References:* P1 · Documentation-based · [platforms](https://tag-app-delivery.cncf.io/whitepapers/platforms/) · [platform eng maturity model](https://tag-app-delivery.cncf.io/whitepapers/platform-eng-maturity-model/) · [final](https://csrc.nist.gov/pubs/sp/800/218/final)

**Advanced**

<a name="pe303"></a>
### 20. How do you reduce the blast radius of platform changes?

**Interview answer**

I identify consumers and shared dependencies, version the interface, test representative services, stage rollout by tenant or cohort and monitor user outcomes. A versioned default plus a known-good compatibility path allows us to limit impact. Platform-wide changes such as admission policies need especially careful review, since one faulty rule can block many teams. The design should allow recovery without granting unrelated privileges.

**Follow-up — What about irreversible data/schema changes?**

Plan forward/backward compatibility and a reviewed migration/repair approach; application rollbacks alone may be insufficient.

*References:* P1 · Original on a reported topic · [final](https://csrc.nist.gov/pubs/sp/800/218/final) · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [writing templates](https://backstage.io/docs/features/software-templates/writing-templates/) · [multi tenancy](https://kubernetes.io/docs/concepts/security/multi-tenancy/) · [E118](../research/INTERVIEW-EXPERIENCES.md#e118)

<a name="pe305"></a>
### 21. What principles make a platform API safe for different teams?

**Interview answer**

I make allowed inputs explicit, enforce tenant and action permissions server-side, and minimize what automation identities can change. The interface returns status, ownership and actionable errors, and has an auditable request identity. I select defaults that avoid accidental exposure or uncontrolled costs. I also define versioning and deletion behavior so clients can rely on stable contracts.

**Follow-up — Can a hidden frontend button secure an API?**

No. Direct callers might still reach the backend; authorization must be checked at the server action.

*References:* P1 · Documentation-based · [authorizing scaffolder template details](https://backstage.io/docs/features/software-templates/authorizing-scaffolder-template-details/) · [validating admission policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/) · [rbac](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) · [composite resources](https://docs.crossplane.io/latest/composition/composite-resources/)

<a name="topic-3"></a>
## 3. Tenant isolation, guardrails and cost

**Intermediate**

<a name="pe207"></a>
### 22. How do you isolate teams on a shared Kubernetes platform?

**Interview answer**

I group workloads into namespaces appropriate to their trust boundary and apply least-privilege RBAC, resource quotas, workload security and network isolation supported by the cluster's network plugin. I also account for shared nodes, identity and cluster-wide control plane access. If teams or workloads need stronger isolation than the shared cluster offers, I separate clusters or accounts. A namespace alone is not a complete tenant boundary.

**Follow-up — Does ResourceQuota reserve a node for one team?**

No. It constrains aggregate API resource usage for a namespace; scheduling and node isolation are separate.

*References:* P1 · Original on a reported topic · [multi tenancy](https://kubernetes.io/docs/concepts/security/multi-tenancy/) · [rbac](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) · [resource quotas](https://kubernetes.io/docs/concepts/policy/resource-quotas/) · [validating admission policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/) · [E117](../research/INTERVIEW-EXPERIENCES.md#e117)

**Advanced**

<a name="advanced"></a>
<a name="pe301"></a>
### 23. How do you balance consistency with exceptions?

**Interview answer**

I use versioned golden paths to provide common security, delivery and observability defaults. I enforce necessary controls at the real execution boundary, not only in a user interface. For legitimate exceptions I define scope, owner, rationale, risk review and an expiry or review date, with compensating controls if needed. I use recurring exceptions as evidence that a new supported path may be worthwhile.

**Follow-up — Should an urgent deadline automatically bypass policy?**

No. Use a documented time-bounded exception or emergency process with an authorized decision and audit trail.

*References:* P1 · Documentation-based · [platforms](https://tag-app-delivery.cncf.io/whitepapers/platforms/) · [platform eng maturity model](https://tag-app-delivery.cncf.io/whitepapers/platform-eng-maturity-model/) · [authorizing scaffolder template details](https://backstage.io/docs/features/software-templates/authorizing-scaffolder-template-details/) · [validating admission policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/)

<a name="pe304"></a>
### 24. How would you allocate and govern cost in a shared platform?

**Interview answer**

I collect consistent ownership and environment tags and measure shared and dedicated resource use. I report allocation with known assumptions and distinguish showback from actual billing chargeback. Budget and quota guardrails help avoid waste while keeping approved exceptions possible. A cost change is successful only if important workloads and developer workflows remain usable.

**Follow-up — Does one equal cost split across every team reflect reality?**

Not necessarily; use agreed workload or consumption drivers and record genuinely shared overhead.

*References:* P1 · Documentation-based · [platforms](https://tag-app-delivery.cncf.io/whitepapers/platforms/) · [platform eng maturity model](https://tag-app-delivery.cncf.io/whitepapers/platform-eng-maturity-model/) · [resource quotas](https://kubernetes.io/docs/concepts/policy/resource-quotas/)

## Quick revision

- [What is platform engineering solving?](#pe101) · [How would you choose the first feature?](#pe201) · [When should you build a platform capability instead of buying or reusing one?](#pe302)
- [What should be included in a production-ready service template?](#pe202) · [How do you reduce the blast radius of platform changes?](#pe303)
- [How do you isolate teams on a shared Kubernetes platform?](#pe207) · [How do you balance consistency with exceptions?](#pe301)

## References

Official technical references reviewed in this chapter.

- [platforms](https://tag-app-delivery.cncf.io/whitepapers/platforms/)
- [platform eng maturity model](https://tag-app-delivery.cncf.io/whitepapers/platform-eng-maturity-model/)
- [what is platform engineering](https://platformengineering.org/blog/what-is-platform-engineering)
- [final](https://csrc.nist.gov/pubs/sp/800/218/final)
- [service level objectives](https://sre.google/sre-book/service-level-objectives/)
- [platform engineering](https://dora.dev/capabilities/platform-engineering/)
- [dora metrics](https://dora.dev/guides/dora-metrics/)
- [software catalog](https://backstage.io/docs/features/software-catalog/)
- [descriptor format](https://backstage.io/docs/features/software-catalog/descriptor-format/)
- [writing templates](https://backstage.io/docs/features/software-templates/writing-templates/)
- [authorizing scaffolder template details](https://backstage.io/docs/features/software-templates/authorizing-scaffolder-template-details/)
- [configuration](https://backstage.io/docs/features/software-templates/configuration/)
- [multi tenancy](https://kubernetes.io/docs/concepts/security/multi-tenancy/)
- [resource quotas](https://kubernetes.io/docs/concepts/policy/resource-quotas/)
- [rbac](https://kubernetes.io/docs/reference/access-authn-authz/rbac/)
- [validating admission policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/)
- [opengitops.dev](https://opengitops.dev/)
- [composite resources](https://docs.crossplane.io/latest/composition/composite-resources/)
- [compositions](https://docs.crossplane.io/latest/composition/compositions/)

[Home](../README.md) · [Concepts](platform-engineering.md) · [Scenarios and tricky](platform-engineering-scenarios-and-tricky.md) · [Debug](../cheatsheets/platform-engineering.md)
