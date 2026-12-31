# Terraform · 42 interview questions

<!-- expanded-subject: terraform -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/terraform.md) · [Scenarios and tricky](terraform-scenarios-and-tricky.md)

Start with infrastructure as code, the Terraform workflow and state. Then learn provider/module boundaries, safe plan review, remote state and locks, secrets, testing and recovery. Use the scenarios to practice diagnosing changes without rushing to apply.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](terraform-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/terraform.md).
- [1. Terraform foundations and core configuration](#topic-1) · 10 questions · [Basic](#tf102)
- [2. Module design and dependencies](#topic-2) · 8 questions · [Basic](#tf107) / [Intermediate](#tf205) / [Advanced](#tf301)
- [3. Lifecycle, state and recovery](#topic-3) · 12 questions · [Basic](#tf109) / [Intermediate](#tf202) / [Advanced](#tf307)
- [4. Environments, CI/CD, security and testing](#topic-4) · 12 questions · [Basic](#tf114) / [Intermediate](#tf214) / [Advanced](#tf306)

<a name="topic-1"></a>
## 1. Terraform foundations and core configuration

**Basic**

<a name="tf102"></a>
### 1. What is Terraform?

**Interview answer**

Terraform is an infrastructure-as-code tool. I describe resources declaratively in configuration files and Terraform compares that desired configuration with managed infrastructure, then prepares a proposed set of changes. Providers implement the service-specific operations. This allows teams to review and repeat cloud infrastructure changes instead of clicking through the console, but the plan must still be reviewed and apply results verified.

**Follow-up — Does Terraform manage only AWS?**

No; providers support many services and platforms.

*References:* P0 · Documentation-based · [intro](https://developer.hashicorp.com/terraform/intro) · [language](https://developer.hashicorp.com/terraform/language)

<a name="tf103"></a>
### 2. What is declarative infrastructure as code?

**Interview answer**

Declarative IaC describes what infrastructure should exist rather than giving every API command in execution order. Terraform works out dependencies and proposed actions from configuration and state. For example I describe a VPC and subnet that references its ID rather than scripting each creation call manually. The configuration can be reviewed like application code.

**Follow-up — Can declarative tools still have side effects?**

Yes; apply changes real systems and sometimes replaces or destroys them.

*References:* P0 · Documentation-based · [language](https://developer.hashicorp.com/terraform/language) · [resource](https://developer.hashicorp.com/terraform/language/block/resource)

<a name="tf104"></a>
### 3. What is a Terraform provider?

**Interview answer**

A provider is a plugin implementing resource types and data sources for a particular API, such as AWS or Kubernetes. The root module declares provider requirements and configures the providers it needs. I pin compatible versions and supply credentials through approved mechanisms. Terraform core handles planning and dependency relationships; providers implement service-specific reads, creates, updates and deletes.

**Follow-up — What happens if a provider is missing?**

Initialize the trusted configuration to install the required plugin.

*References:* P0 · Documentation-based · [requirements](https://developer.hashicorp.com/terraform/language/providers/requirements) · [configuration](https://developer.hashicorp.com/terraform/language/providers/configuration)

<a name="tf105"></a>
### 4. What is a Terraform resource versus a data source?

**Interview answer**

A resource declares an object Terraform manages through its lifecycle, such as an S3 bucket. A data source reads information about an existing object or external system without managing its lifecycle, such as looking up an approved image. I choose between them based on whether this configuration owns the object. Both can supply attributes referenced by other blocks.

**Follow-up — Can a data source create a resource?**

Normally it represents a read, not resource ownership; check provider behavior.

*References:* P0 · Documentation-based · [resource](https://developer.hashicorp.com/terraform/language/block/resource) · [data sources](https://developer.hashicorp.com/terraform/language/data-sources)

<a name="tf106"></a>
### 5. Explain variables, locals and outputs.

**Interview answer**

Input variables are parameters supplied to a module, such as an environment name. Locals calculate reusable expressions inside that module, and outputs expose selected results to a parent module or operator. For example I pass a CIDR variable, derive a consistent name locally, and return a VPC ID. I avoid making secrets ordinary outputs because state may retain them.

**Follow-up — Can a child module directly read the parent's locals?**

No; pass values explicitly through inputs.

*References:* P0 · Documentation-based · [variables](https://developer.hashicorp.com/terraform/language/values/variables) · [locals](https://developer.hashicorp.com/terraform/language/values/locals) · [outputs](https://developer.hashicorp.com/terraform/language/values/outputs)

<a name="tf108"></a>
### 6. What do init, fmt, validate, plan and apply do?

**Interview answer**

Init prepares the working directory, backend and dependencies. Fmt gives configuration files consistent formatting. Validate checks structural correctness. Plan compares configuration and tracked infrastructure to propose actions, and apply performs approved changes. I normally run formatting, validation and a reviewed plan before applying in the intended account, backend and workspace.

**Follow-up — Which one actually changes infrastructure?**

Apply ordinarily performs the proposed resource changes; some other state-management commands can also mutate state.

*References:* P0 · Documentation-based · [init](https://developer.hashicorp.com/terraform/cli/commands/init) · [fmt](https://developer.hashicorp.com/terraform/cli/commands/fmt) · [validate](https://developer.hashicorp.com/terraform/cli/commands/validate) · [plan](https://developer.hashicorp.com/terraform/cli/commands/plan) · [apply](https://developer.hashicorp.com/terraform/cli/commands/apply)

<a name="tf112"></a>
### 7. What does a Terraform plan tell you?

**Interview answer**

A plan shows proposed resource actions such as create, update, delete or replace, as well as changes to output values. It includes values that may only be known at apply time. I read replacements and removals particularly carefully, then verify target environment and review assumptions. A plan gives a preview, not a guarantee that all API operations will succeed.

**Follow-up — Can a saved plan contain secrets?**

Yes; protect it like sensitive state.

*References:* P0 · Documentation-based · [plan](https://developer.hashicorp.com/terraform/cli/commands/plan) · [show](https://developer.hashicorp.com/terraform/cli/commands/show)

<a name="tf113"></a>
### 8. What are local and remote state?

**Interview answer**

Local state is written to files managed on the execution machine. Remote state is held in a shared backend or managed service so authorized team members can access the latest mapping. Remote state can improve collaboration and recovery controls if locking, permissions and versioning are set up. I avoid emailing state files or storing them in Git.

**Follow-up — Does remote state guarantee version history?**

No; retention and versioning depend on backend configuration.

*References:* P0 · Documentation-based · [state](https://developer.hashicorp.com/terraform/language/state) · [backend](https://developer.hashicorp.com/terraform/language/backend)

<a name="basic"></a>
<a name="tf101"></a>
### 9. What does Terraform state do?

**Interview answer**

It maps resource addresses in configuration to real infrastructure objects and tracks metadata Terraform uses when planning changes. I’d protect it as sensitive data, use a suitable shared backend for team work and review the plan before applying. For example when I rename a configuration address, I account for the existing resource binding to avoid unnecessary replacement.

**Follow-up — Is state the desired configuration?**

No. Configuration expresses desired state, while state tracks the managed objects.

*References:* P0 · Original on a reported topic · [state](https://developer.hashicorp.com/terraform/language/state) · [sensitive data](https://developer.hashicorp.com/terraform/language/state/sensitive-data) · [backend](https://developer.hashicorp.com/terraform/language/backend) · [E2](../research/INTERVIEW-EXPERIENCES.md#e2)

<a name="tf111"></a>
### 10. What is a provider version constraint and dependency lock file?

**Interview answer**

A version constraint defines acceptable provider versions while the dependency lock file records selected versions and package checksums. Committing the lock file makes local and CI provider selection reproducible. I change provider versions deliberately, review lockfile changes and test upgrades against the configuration. The lock file does not freeze remote module versions or replace Terraform CLI version pinning.

**Follow-up — Should terraform.lock.hcl be committed?**

Usually yes, for root configurations; do not confuse it with state lock metadata.

*References:* P0 · Documentation-based · [requirements](https://developer.hashicorp.com/terraform/language/providers/requirements) · [dependency lock](https://developer.hashicorp.com/terraform/language/files/dependency-lock)

<a name="topic-2"></a>
## 2. Module design and dependencies

**Basic**

<a name="tf107"></a>
### 11. What is a Terraform module?

**Interview answer**

A module is a collection of Terraform configuration files in a directory. The root module calls child modules to reuse a specific capability, such as networking, with inputs and outputs. I design small modules with clear ownership and configurable values, pin reviewed module sources and test changes. A module creates multiple resource addresses under its own path in state.

**Follow-up — What is the root module?**

The configuration directory used as the starting point for the run.

*References:* P0 · Documentation-based · [modules](https://developer.hashicorp.com/terraform/language/modules) · [sources](https://developer.hashicorp.com/terraform/language/modules/sources)

<a name="tf110"></a>
### 12. What is a resource address?

**Interview answer**

A resource address identifies a managed object instance within a particular configuration and state. For example an object can appear under a module path and include a count index or for_each key. Terraform uses the address to connect configuration with state. I treat address changes as refactoring operations and use supported moves when the underlying resource should remain unchanged.

**Follow-up — Why do addresses matter when importing?**

Import must bind the existing object to the intended address without duplicate management.

*References:* P0 · Documentation-based · [references](https://developer.hashicorp.com/terraform/language/expressions/references) · [resource](https://developer.hashicorp.com/terraform/language/block/resource) · [modules](https://developer.hashicorp.com/terraform/language/modules)

<a name="tf116"></a>
### 13. What are count and for_each?

**Interview answer**

Count creates instances using numerical indexes, while for_each creates instances keyed by entries in a map or set of strings. I use count when instances are interchangeable and for_each when objects have meaningful stable identities. For example named subnets can use keys to avoid positional changes when one subnet is added or removed. Both require instance keys or counts to be determined appropriately before apply.

**Follow-up — Why can removing an element in a count list be risky?**

Indexes shift and existing resources may be updated or replaced.

*References:* P0 · Documentation-based · [count](https://developer.hashicorp.com/terraform/language/meta-arguments/count) · [for_each](https://developer.hashicorp.com/terraform/language/meta-arguments/for_each)

**Intermediate**

<a name="tf205"></a>
### 14. How does Terraform build dependencies?

**Interview answer**

Terraform finds dependencies when one resource references another's attributes. It builds an execution graph and can run independent operations concurrently while respecting required ordering. For example a subnet referencing the VPC ID waits appropriately. Explicit depends_on is for dependencies not captured by references. I try to keep the graph precise and avoid artificial ordering.

**Follow-up — Are resources created in file order?**

No; their dependency graph determines ordering.

*References:* P1 · Documentation-based · [references](https://developer.hashicorp.com/terraform/language/expressions/references) · [depends_on](https://developer.hashicorp.com/terraform/language/meta-arguments/depends_on) · [graph](https://developer.hashicorp.com/terraform/cli/commands/graph)

**Advanced**

<a name="advanced"></a>
<a name="tf301"></a>
### 15. When is depends_on useful?

**Interview answer**

A reference normally expresses the dependency. I reserve explicit dependencies for hidden ordering requirements. Broad dependencies can delay reads and make more values unknown at plan time. For example an application may need a role policy attachment even though it only references the role itself. I add the narrow explicit dependency after verifying that the hidden requirement exists.

**Follow-up — Should every module depend on the networking module?**

Prefer specific output references; broad dependencies can produce conservative planning.

*References:* P1 · Documentation-based · [depends_on](https://developer.hashicorp.com/terraform/language/meta-arguments/depends_on) · [references](https://developer.hashicorp.com/terraform/language/expressions/references)

<a name="tf302"></a>
### 16. Why does Terraform sometimes say a value is known after apply?

**Interview answer**

Providers can only determine some values when resources are created or updated, such as a newly allocated ID. Terraform carries unknown values through expressions and resolves them later. This is normal for many attributes but for_each instance keys must be known at plan time. I design stable keys from configuration and use generated IDs as values rather than keys.

**Follow-up — Can a data source be deferred until apply?**

Yes, if its inputs or dependencies are not known until then.

*References:* P1 · Documentation-based · [references](https://developer.hashicorp.com/terraform/language/expressions/references) · [plan](https://developer.hashicorp.com/terraform/cli/commands/plan) · [for_each](https://developer.hashicorp.com/terraform/language/meta-arguments/for_each)

<a name="tf303"></a>
### 17. How do you avoid unintended replacement when transitioning count to for_each?

**Interview answer**

Count addresses use numerical indexes while for_each addresses use stable keys. Changing the expression changes resource addresses unless I map each original instance to the correct new address. I inspect state and actual identity, add reviewed moved blocks or use coordinated supported state moves, then ensure the plan shows intended address changes rather than accidental recreation.

**Follow-up — Should you guess the index-to-key mapping?**

No; compare actual resource IDs and configuration before moving.

*References:* P1 · Documentation-based · [refactoring](https://developer.hashicorp.com/terraform/language/modules/develop/refactoring) · [count](https://developer.hashicorp.com/terraform/language/meta-arguments/count) · [for_each](https://developer.hashicorp.com/terraform/language/meta-arguments/for_each)

<a name="tf305"></a>
### 18. Why avoid provisioners in Terraform where possible?

**Interview answer**

Provisioners run commands or scripts as extra steps around resource lifecycle, but Terraform cannot model all their side effects reliably. I favor provider-native resources, image building or configuration management tools for machine setup. If a provisioner is unavoidable, I control its credentials and execution environment, make the process repeatable and understand what happens when it fails.

**Follow-up — Can a provisioning failure cause replacement on later runs?**

Yes, depending on failure handling and lifecycle; inspect the plan.

*References:* P1 · Documentation-based · [syntax](https://developer.hashicorp.com/terraform/language/resources/provisioners/syntax) · [resource](https://developer.hashicorp.com/terraform/language/block/resource)

<a name="topic-3"></a>
## 3. Lifecycle, state and recovery

**Basic**

<a name="tf109"></a>
### 19. What is a Terraform backend?

**Interview answer**

The backend determines where state is stored and supports related operations, including locking where available. Local development may use a local state file, but team environments generally need a controlled shared backend. For AWS I can use S3 with encryption, restricted access, versioning and a supported locking setup. Backend settings are distinct from AWS provider configuration.

**Follow-up — Does using S3 mean Terraform runs inside S3?**

No; S3 stores state and lock objects; execution runs elsewhere.

*References:* P0 · Documentation-based · [backend](https://developer.hashicorp.com/terraform/language/backend) · [s3](https://developer.hashicorp.com/terraform/language/backend/s3)

**Intermediate**

<a name="tf202"></a>
### 20. What is remote state locking and why is it necessary?

**Interview answer**

Locking prevents supported Terraform operations from writing to the same state concurrently. If two jobs both use stale mappings, one could overwrite state changes made by the other. I configure supported locking, serialize deployments by state and inspect any reported lock owner instead of bypassing it. Locks do not prevent someone changing resources manually in the cloud.

**Follow-up — Do all backends implement locking?**

No. Check the backend's supported features.

*References:* P1 · Documentation-based · [locking](https://developer.hashicorp.com/terraform/language/state/locking) · [backend](https://developer.hashicorp.com/terraform/language/backend)

<a name="tf203"></a>
### 21. How do you configure an S3 backend safely today?

**Interview answer**

I use a dedicated private bucket and state key, encryption, versioning, scoped permissions and supported locking. Terraform 1.10 introduced native S3 lockfiles; use_lockfile enables them on supported versions. Legacy DynamoDB-based locking is deprecated in current documentation. During migration I check CLI compatibility and use documented transition options rather than disabling locks. CI jobs must still target the correct state.

**Follow-up — Do I need a DynamoDB table for every new S3 backend?**

No; native S3 locking is available on compatible Terraform versions.

*References:* P1 · Documentation-based · [s3](https://developer.hashicorp.com/terraform/language/backend/s3) · [v1.10.0](https://github.com/hashicorp/terraform/releases/tag/v1.10.0) · [locking](https://developer.hashicorp.com/terraform/language/state/locking)

<a name="tf204"></a>
### 22. What permissions does S3 native state locking need?

**Interview answer**

I scope backend access to the intended state and lock paths. The S3 backend requires appropriate bucket listing and state object read/write access; native locking also needs GetObject, PutObject and DeleteObject for the corresponding .tflock object. KMS permissions depend on encryption setup and workspace paths may differ. I use the current backend guide rather than giving broad S3 admin rights.

**Follow-up — Does Terraform require deleting the default state object for normal operation?**

No; lock-object deletion is distinct from state-object deletion and workspace management has separate needs.

*References:* P1 · Documentation-based · [s3](https://developer.hashicorp.com/terraform/language/backend/s3) · [locking](https://developer.hashicorp.com/terraform/language/state/locking)

<a name="intermediate"></a>
<a name="tf201"></a>
### 23. How do you handle drift?

**Interview answer**

I’d compare configuration, state and observed infrastructure. I’d decide whether the live change should be adopted or reversed. A refresh-only plan helps inspect drift without proposing ordinary resource changes. If a teammate made an approved manual change, I can update configuration to match; otherwise I plan a reviewed correction. I always check affected identity and resource impact.

**Follow-up — Does refresh-only automatically edit configuration?**

No; the configuration remains unchanged.

*References:* P1 · Documentation-based · [resource drift](https://developer.hashicorp.com/terraform/tutorials/state/resource-drift) · [plan](https://developer.hashicorp.com/terraform/cli/commands/plan) · [refresh](https://developer.hashicorp.com/terraform/cli/commands/refresh)

<a name="tf206"></a>
### 24. How does Terraform import work?

**Interview answer**

Import brings an existing supported remote object under Terraform management by associating it with a resource address. Modern versions from 1.5 support declarative import blocks for reviewed planning and applying, while terraform import performs a CLI state-binding operation. I write or generate and carefully review matching configuration, confirm exact remote identity, then review a normal plan for unintended changes.

**Follow-up — Does CLI import automatically write resource configuration?**

No; define configuration separately; modern import-block workflows can optionally generate a draft.

*References:* P1 · Documentation-based · [import](https://developer.hashicorp.com/terraform/language/import) · [import](https://developer.hashicorp.com/terraform/cli/commands/import) · [state](https://developer.hashicorp.com/terraform/language/state)

<a name="tf207"></a>
### 25. What is the moved block used for?

**Interview answer**

A moved block tells Terraform that an existing state address has changed as part of a configuration refactor, such as renaming a resource or moving it into a module. Terraform can then plan the new address without destroying the original object just because the address changed. Terraform 1.1 introduced moved blocks; older workflows use state mv with careful coordination.

**Follow-up — Does moved guarantee no replacement?**

No; configuration attribute changes can still require replacement.

*References:* P1 · Documentation-based · [refactoring](https://developer.hashicorp.com/terraform/language/modules/develop/refactoring) · [mv](https://developer.hashicorp.com/terraform/cli/commands/state/mv)

<a name="tf208"></a>
### 26. How do lifecycle settings affect changes?

**Interview answer**

Lifecycle settings influence resource actions. Create_before_destroy can create a replacement before removing the old object when the service allows it. Prevent_destroy guards against planned destruction while the lifecycle rule is present. Ignore_changes can let another controller manage specified attributes. I use these only for documented trade-offs and review the resulting plan.

**Follow-up — Does prevent_destroy protect a resource if its whole configuration is removed?**

No; the rule is no longer present, so don't treat it as an independent deletion control.

*References:* P1 · Documentation-based · [lifecycle](https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle)

<a name="tf209"></a>
### 27. When would you use -replace instead of taint?

**Interview answer**

If a resource is damaged or needs replacement despite no configuration diff, modern Terraform prefers the -replace option with a plan or automatic-plan apply. I specify the exact resource address, review the proposed replacement and its dependencies, and choose a safe migration or downtime plan. The older taint command marks state immediately and is deprecated.

**Follow-up — Does replace simply restart a resource?**

No; it proposes destroying and creating a resource, with ordering influenced by lifecycle and dependencies.

*References:* P1 · Documentation-based · [taint](https://developer.hashicorp.com/terraform/cli/commands/taint) · [plan](https://developer.hashicorp.com/terraform/cli/commands/plan)

<a name="tf212"></a>
### 28. What is terraform refresh and why prefer refresh-only planning?

**Interview answer**

The old standalone refresh command updates state from provider observations and is deprecated; it can be risky if credentials or context are wrong. Modern refresh-only planning lets me inspect proposed state and output updates before deciding whether to apply them. It does not rewrite configuration or repair infrastructure. I then run a normal plan to determine desired resource changes.

**Follow-up — Does refresh-only planning update state permanently?**

No; review and explicitly apply the refresh-only plan if appropriate.

*References:* P1 · Documentation-based · [refresh](https://developer.hashicorp.com/terraform/cli/commands/refresh) · [plan](https://developer.hashicorp.com/terraform/cli/commands/plan) · [resource drift](https://developer.hashicorp.com/terraform/tutorials/state/resource-drift)

**Advanced**

<a name="tf307"></a>
### 29. What is the difference between state rm and a removed block?

**Interview answer**

State rm stops tracking an object at the selected address without deleting the real object. In supported Terraform versions, removed blocks can declare removal in configuration and review it through a plan; a lifecycle destroy=false setting keeps the remote resource. I only use these when transferring ownership or intentionally stopping management, and verify no second state is managing the same object.

**Follow-up — Will state rm prevent a resource from being recreated?**

If the resource configuration remains, a later plan can propose creating it again.

*References:* P1 · Documentation-based · [rm](https://developer.hashicorp.com/terraform/cli/commands/state/rm) · [removed](https://developer.hashicorp.com/terraform/language/block/removed) · [state](https://developer.hashicorp.com/terraform/language/state)

<a name="tf309"></a>
### 30. What does Terraform state lineage and serial protect against?

**Interview answer**

A state snapshot records identifying metadata including lineage and serial. Terraform uses these to help prevent pushing unrelated or older snapshots in supported operations. These safeguards are not a substitute for reconciling actual resources. I preserve protected snapshots and use the backend recovery process rather than forcing pushes to bypass checks.

**Follow-up — Should you use force when the lineage differs?**

No; unexpected lineage is a stop signal requiring investigation.

*References:* P1 · Documentation-based · [push](https://developer.hashicorp.com/terraform/cli/commands/state/push) · [state](https://developer.hashicorp.com/terraform/language/state)

<a name="topic-4"></a>
## 4. Environments, CI/CD, security and testing

**Basic**

<a name="tf114"></a>
### 31. What is a Terraform workspace?

**Interview answer**

A CLI workspace provides separate state instances for the same working configuration in a compatible backend. It can be useful for similar temporary environments. I do not use workspaces alone as a production security boundary, because configuration and credentials may still be shared. HCP Terraform workspaces are different managed run and configuration contexts with their own settings.

**Follow-up — How do you see your active CLI workspace?**

Use terraform workspace show.

*References:* P0 · Documentation-based · [workspaces](https://developer.hashicorp.com/terraform/language/state/workspaces) · [workspaces](https://developer.hashicorp.com/terraform/cli/workspaces) · [workspaces](https://developer.hashicorp.com/terraform/cloud-docs/workspaces)

<a name="tf115"></a>
### 32. How do you use variables for development and production?

**Interview answer**

I define common module inputs and use reviewed environment-specific values for size, CIDR, naming and other settings. For production I normally use separate root configurations or rigorously isolated environment setup with distinct backends and permissions. I verify the effective input values and target identity before apply. I avoid committing credential material to tfvars or hardcoding it.

**Follow-up — Does a production tfvars file automatically select the production backend?**

No; backend and identity must be independently verified.

*References:* P0 · Documentation-based · [variables](https://developer.hashicorp.com/terraform/language/values/variables) · [workspaces](https://developer.hashicorp.com/terraform/language/state/workspaces) · [backend](https://developer.hashicorp.com/terraform/language/backend)

**Intermediate**

<a name="tf214"></a>
### 33. How do provider aliases work?

**Interview answer**

Aliases let me configure multiple instances of a provider, such as one AWS provider for Mumbai and another for Hyderabad. Resources or child modules can explicitly use the intended provider configuration. I define required alias expectations in modules and pass mapped configurations from the root. This makes multi-Region or multi-account infrastructure explicit, but I still verify caller and Region for each.

**Follow-up — Do aliases automatically assume another AWS role?**

No; provider configuration and authorized credentials determine identity.

*References:* P1 · Documentation-based · [configuration](https://developer.hashicorp.com/terraform/language/providers/configuration) · [requirements](https://developer.hashicorp.com/terraform/language/providers/requirements) · [modules](https://developer.hashicorp.com/terraform/language/modules)

<a name="tf215"></a>
### 34. How can you reference outputs from a different Terraform state?

**Interview answer**

One configuration can expose selected outputs for another to consume through a supported remote-state data source or another publication mechanism. I avoid tightly coupling many states and remember that direct state access may expose more data than the outputs shown. I prefer intentionally published non-secret values where practical, with scoped access and explicit dependency ownership.

**Follow-up — Does terraform_remote_state hide all other state contents from backend readers?**

No; access to the underlying state snapshot may reveal all stored values.

*References:* P1 · Documentation-based · [state](https://developer.hashicorp.com/terraform/language/state) · [outputs](https://developer.hashicorp.com/terraform/language/values/outputs) · [backend](https://developer.hashicorp.com/terraform/language/backend) · [sensitive data](https://developer.hashicorp.com/terraform/language/state/sensitive-data)

<a name="tf210"></a>
### 35. How do you protect Terraform state and plans?

**Interview answer**

Terraform state and saved plans can hold sensitive data in readable form for those with access. Sensitive marks redact normal CLI display but do not generally remove stored values. I restrict backend and artifact access, enable appropriate encryption, avoid committing state and logs, and avoid embedding long-lived secrets. I rotate exposed credentials and investigate unauthorized access when needed.

**Follow-up — Can terraform output -json reveal sensitive outputs?**

Yes; handle machine-readable outputs privately.

*References:* P1 · Documentation-based · [sensitive data](https://developer.hashicorp.com/terraform/language/state/sensitive-data) · [manage sensitive data](https://developer.hashicorp.com/terraform/language/manage-sensitive-data) · [s3](https://developer.hashicorp.com/terraform/language/backend/s3) · [show](https://developer.hashicorp.com/terraform/cli/commands/show)

<a name="tf211"></a>
### 36. What are Terraform ephemeral values and write-only arguments?

**Interview answer**

Terraform 1.10 introduced ephemeral values that are not persisted to state or plan, subject to supported contexts. Terraform 1.11 added provider-supported write-only resource arguments. I can use them for a compatible secret input instead of storing its value in state, but verify Terraform and provider versions and the exact argument. They do not remove secrets already stored historically.

**Follow-up — Can I mark any ordinary attribute write-only myself?**

No; the provider must support the resource argument.

*References:* P1 · Documentation-based · [manage sensitive data](https://developer.hashicorp.com/terraform/language/manage-sensitive-data) · [write only](https://developer.hashicorp.com/terraform/language/manage-sensitive-data/write-only) · [v1.10.0](https://github.com/hashicorp/terraform/releases/tag/v1.10.0)

<a name="tf213"></a>
### 37. How do you use Terraform in a CI/CD pipeline?

**Interview answer**

I run formatting and validation using a pinned CLI and provider lock file, then generate a protected plan using the intended environment identity. An authorized reviewer or policy gate examines resource changes, including deletions. The apply job uses the approved saved plan in a trusted context with serialized state access. Finally I verify outputs and workload health.

**Follow-up — Should untrusted PR code receive production credentials?**

No; isolate review-only checks from privileged planning and deployment.

*References:* P1 · Original on a reported topic · [fmt](https://developer.hashicorp.com/terraform/cli/commands/fmt) · [validate](https://developer.hashicorp.com/terraform/cli/commands/validate) · [init](https://developer.hashicorp.com/terraform/cli/commands/init) · [plan](https://developer.hashicorp.com/terraform/cli/commands/plan) · [apply](https://developer.hashicorp.com/terraform/cli/commands/apply) · [dependency lock](https://developer.hashicorp.com/terraform/language/files/dependency-lock) · [E1](../research/INTERVIEW-EXPERIENCES.md#e1)

<a name="tf216"></a>
### 38. How do you test Terraform modules?

**Interview answer**

I start with formatting and validation, then use tests to assert module behavior across representative input cases. Terraform test may create real infrastructure in apply runs, so I choose isolated accounts only with approval or use plan-only runs and supported provider mocks. Mock provider support arrived in 1.7. I also review full plans and verify real behavior separately.

**Follow-up — Do mock tests prove AWS permissions or quota?**

No; they exercise configuration logic rather than real API behavior.

*References:* P1 · Documentation-based · [tests](https://developer.hashicorp.com/terraform/language/tests) · [mocking](https://developer.hashicorp.com/terraform/language/tests/mocking) · [validate](https://developer.hashicorp.com/terraform/cli/commands/validate)

**Advanced**

<a name="tf306"></a>
### 39. How would you separate multiple state files?

**Interview answer**

I separate states based on lifecycle, ownership, permissions and impact. For example networking and an application may change at different rates and have different owners. Smaller state boundaries can reduce lock contention and failure impact, but too many states complicate dependencies and ordering. I expose only required values between them and define a clear coordinated change process.

**Follow-up — Should every individual resource have its own state?**

Usually not; excessive fragmentation increases operational complexity.

*References:* P1 · Documentation-based · [backend](https://developer.hashicorp.com/terraform/language/backend) · [workspaces](https://developer.hashicorp.com/terraform/language/state/workspaces) · [modules](https://developer.hashicorp.com/terraform/language/modules)

<a name="tf308"></a>
### 40. How do you deal with sensitive Terraform backend initialization?

**Interview answer**

I configure the backend using approved identity mechanisms and avoid inline long-lived credentials or passing secrets through unsafe command history. Backend settings may be cached in the local Terraform directory or saved in a plan; credentials need appropriate handling. I verify the state location and encryption, restrict workspace access and ensure CI artifacts cannot leak these values.

**Follow-up — Are provider and backend credentials always the same?**

No; backend and provider operations can use different approved roles.

*References:* P1 · Documentation-based · [backend](https://developer.hashicorp.com/terraform/language/backend) · [s3](https://developer.hashicorp.com/terraform/language/backend/s3) · [sensitive data](https://developer.hashicorp.com/terraform/language/state/sensitive-data)

<a name="tf304"></a>
### 41. How do you safely upgrade providers and Terraform CLI versions?

**Interview answer**

I read release notes and compatibility constraints, update Terraform CLI or provider versions deliberately in a branch and initialize with appropriate upgrade options. I review lock-file differences and run validation, tests and plans for each representative environment. State format and provider schema changes can affect rollback, so I retain protected versions and test recovery before broad rollout.

**Follow-up — Does init -upgrade always move to the latest version?**

Only to versions allowed by constraints; it can also update eligible modules.

*References:* P1 · Documentation-based · [requirements](https://developer.hashicorp.com/terraform/language/providers/requirements) · [dependency lock](https://developer.hashicorp.com/terraform/language/files/dependency-lock) · [versions](https://developer.hashicorp.com/terraform/tutorials/configuration-language/versions) · [init](https://developer.hashicorp.com/terraform/cli/commands/init)

<a name="tf310"></a>
### 42. How do you review a plan for security and cost risk?

**Interview answer**

I inspect whether resources expose networks or storage, introduce broad permissions, change encryption, create costly capacity or delete stateful infrastructure. I confirm target identity and the specific immutable plan, then use policy checks and independent review appropriate to impact. I protect machine-readable plan data and test required controls. Review is not just counting additions and removals.

**Follow-up — Can policy checks replace all human judgment?**

No; novel or high-risk trade-offs may require informed approval.

*References:* P1 · Original on a reported topic · [plan](https://developer.hashicorp.com/terraform/cli/commands/plan) · [show](https://developer.hashicorp.com/terraform/cli/commands/show) · [policy enforcement](https://developer.hashicorp.com/terraform/cloud-docs/policy-enforcement) · [sensitive data](https://developer.hashicorp.com/terraform/language/state/sensitive-data) · [E1](../research/INTERVIEW-EXPERIENCES.md#e1)

## Quick revision

- [What is Terraform?](#tf102)
- [What is a Terraform module?](#tf107) · [How does Terraform build dependencies?](#tf205) · [When is depends_on useful?](#tf301)
- [What is a Terraform backend?](#tf109) · [What is remote state locking and why is it necessary?](#tf202) · [What is the difference between state rm and a removed block?](#tf307)
- [What is a Terraform workspace?](#tf114) · [How do provider aliases work?](#tf214) · [How would you separate multiple state files?](#tf306)

## References

Official technical references reviewed in this chapter.

- [locking](https://developer.hashicorp.com/terraform/language/state/locking)
- [sensitive data](https://developer.hashicorp.com/terraform/language/state/sensitive-data)
- [plan](https://developer.hashicorp.com/terraform/cli/commands/plan)
- [validate](https://developer.hashicorp.com/terraform/cli/commands/validate)
- [depends_on](https://developer.hashicorp.com/terraform/language/meta-arguments/depends_on)
- [state](https://developer.hashicorp.com/terraform/language/state)
- [force unlock](https://developer.hashicorp.com/terraform/cli/commands/force-unlock)
- [intro](https://developer.hashicorp.com/terraform/intro)
- [language](https://developer.hashicorp.com/terraform/language)
- [requirements](https://developer.hashicorp.com/terraform/language/providers/requirements)
- [configuration](https://developer.hashicorp.com/terraform/language/providers/configuration)
- [resource](https://developer.hashicorp.com/terraform/language/block/resource)
- [data sources](https://developer.hashicorp.com/terraform/language/data-sources)
- [variables](https://developer.hashicorp.com/terraform/language/values/variables)
- [locals](https://developer.hashicorp.com/terraform/language/values/locals)
- [outputs](https://developer.hashicorp.com/terraform/language/values/outputs)
- [references](https://developer.hashicorp.com/terraform/language/expressions/references)
- [modules](https://developer.hashicorp.com/terraform/language/modules)
- [sources](https://developer.hashicorp.com/terraform/language/modules/sources)
- [count](https://developer.hashicorp.com/terraform/language/meta-arguments/count)
- [for_each](https://developer.hashicorp.com/terraform/language/meta-arguments/for_each)
- [lifecycle](https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle)
- [backend](https://developer.hashicorp.com/terraform/language/backend)
- [s3](https://developer.hashicorp.com/terraform/language/backend/s3)
- [v1.10.0](https://github.com/hashicorp/terraform/releases/tag/v1.10.0)
- [workspaces](https://developer.hashicorp.com/terraform/language/state/workspaces)
- [workspaces](https://developer.hashicorp.com/terraform/cloud-docs/workspaces)
- [init](https://developer.hashicorp.com/terraform/cli/commands/init)
- [fmt](https://developer.hashicorp.com/terraform/cli/commands/fmt)
- [apply](https://developer.hashicorp.com/terraform/cli/commands/apply)
- [dependency lock](https://developer.hashicorp.com/terraform/language/files/dependency-lock)
- [resource drift](https://developer.hashicorp.com/terraform/tutorials/state/resource-drift)
- [refresh](https://developer.hashicorp.com/terraform/cli/commands/refresh)
- [import](https://developer.hashicorp.com/terraform/language/import)
- [import](https://developer.hashicorp.com/terraform/cli/commands/import)
- [refactoring](https://developer.hashicorp.com/terraform/language/modules/develop/refactoring)
- [mv](https://developer.hashicorp.com/terraform/cli/commands/state/mv)
- [rm](https://developer.hashicorp.com/terraform/cli/commands/state/rm)
- [pull](https://developer.hashicorp.com/terraform/cli/commands/state/pull)
- [push](https://developer.hashicorp.com/terraform/cli/commands/state/push)
- [taint](https://developer.hashicorp.com/terraform/cli/commands/taint)
- [graph](https://developer.hashicorp.com/terraform/cli/commands/graph)
- [manage sensitive data](https://developer.hashicorp.com/terraform/language/manage-sensitive-data)
- [tests](https://developer.hashicorp.com/terraform/language/tests)
- [mocking](https://developer.hashicorp.com/terraform/language/tests/mocking)
- [terraform data](https://developer.hashicorp.com/terraform/language/resources/terraform-data)
- [syntax](https://developer.hashicorp.com/terraform/language/resources/provisioners/syntax)
- [versions](https://developer.hashicorp.com/terraform/tutorials/configuration-language/versions)
- [show](https://developer.hashicorp.com/terraform/cli/commands/show)
- [list](https://developer.hashicorp.com/terraform/cli/commands/state/list)
- [apply](https://developer.hashicorp.com/terraform/tutorials/cli/apply)
- [removed](https://developer.hashicorp.com/terraform/language/block/removed)
- [write only](https://developer.hashicorp.com/terraform/language/manage-sensitive-data/write-only)
- [s3](https://developer.hashicorp.com/terraform/language/backend/s3)
- [workspaces](https://developer.hashicorp.com/terraform/cli/workspaces)
- [checks](https://developer.hashicorp.com/terraform/language/checks)
- [type constraints](https://developer.hashicorp.com/terraform/language/expressions/type-constraints)
- [policy enforcement](https://developer.hashicorp.com/terraform/cloud-docs/policy-enforcement)
- [state](https://developer.hashicorp.com/terraform/cli/state)

[Home](../README.md) · [Concepts](terraform.md) · [Scenarios and tricky](terraform-scenarios-and-tricky.md) · [Debug](../cheatsheets/terraform.md)
