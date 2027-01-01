# Terraform · 32 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/terraform.md) · [Concepts](terraform.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. State, locking and backend recovery](#topic-1) · 11 questions · [Scenarios](#tf401) / [Tricky questions](#tf503)
- [2. Change review, imports and refactoring](#topic-2) · 16 questions · [Scenarios](#tf403) / [Tricky questions](#tf501)
- [3. CI, secrets and testing](#topic-3) · 5 questions · [Scenarios](#tf410) / [Tricky questions](#tf515)

<a name="topic-1"></a>
## 1. State, locking and backend recovery

**Scenarios**

<a name="tf401"></a>
### 1. A deployment stops on a state lock. What next?

**Situation and task**

Record backend, workspace, lock ID and reported owner; stop concurrent job starts.

**Action**

I’d identify the backend, workspace, lock owner and active runs. I’d wait for a live writer. For a proven orphan I’d capture a protected state version and follow the backend’s recovery procedure.

**Result to verify**

I’d confirm a single writer can acquire and release the lock and a reviewed plan shows only expected changes. I’d serialize jobs per state.

**Rollback boundary**

I’d stop further writes if the owner is uncertain or the next plan proposes unexpected replacements. I’d reconcile state with live objects before any restore.

**Follow-up — Can you force-unlock a lock just because it is old?**

No; verify the original writer is stopped, exact lock identity and authorization. Use backend-supported recovery only.

**Prevent recurrence**

Use state-specific CI concurrency and enforce locking; restrict permission for recovery.

[Commands and interpretation](../cheatsheets/terraform.md#case-tf401)

*References:* P0 · Original scenario · [locking](https://developer.hashicorp.com/terraform/language/state/locking) · [force unlock](https://developer.hashicorp.com/terraform/cli/commands/force-unlock) · [s3](https://developer.hashicorp.com/terraform/language/backend/s3)

<a name="tf402"></a>
### 2. Terraform state is missing or appears empty. What do you do?

**Situation and task**

Stop all applies and preserve configuration, existing backend metadata and live inventory.

**Action**

Verify account, backend key, workspace and access; check whether state actually disappeared or wrong state was selected. Locate protected known-good state versions. Compare resource IDs and recent remote changes before authorized recovery.

**Result to verify**

Restored or rebuilt state binds each resource correctly and a normal full plan shows only intended changes.

**Rollback boundary**

Do not push unrelated or stale state blindly; reconcile actual objects and use import for missing mappings if justified.

**Follow-up — Does restoring state roll infrastructure back?**

No; state recovery reconstructs mappings, not remote object changes.

**Prevent recurrence**

Enable backend versioning, backup access controls and tested recovery. Keep state out of Git.

[Commands and interpretation](../cheatsheets/terraform.md#case-tf402)

*References:* P0 · Original scenario · [state](https://developer.hashicorp.com/terraform/language/state) · [s3](https://developer.hashicorp.com/terraform/language/backend/s3) · [pull](https://developer.hashicorp.com/terraform/cli/commands/state/pull) · [push](https://developer.hashicorp.com/terraform/cli/commands/state/push)

<a name="tf408"></a>
### 3. S3 backend returns AccessDenied for a state or lock operation. How do you investigate?

**Situation and task**

Confirm backend credentials, bucket, exact key, workspace and which API was denied.

**Action**

Compare scoped permissions for state and .tflock operations, bucket policy, KMS key and endpoint constraints. Check that all runners use compatible locking configuration. Resolve the narrow denied permission through authorized review.

**Result to verify**

One authorized runner can read/write required state and acquire/release lock; unauthorized role remains denied.

**Rollback boundary**

Restore prior known-good scoped backend access if a permission change caused the issue; don't disable locking or publicize bucket.

**Follow-up — Would you grant s3:* on every bucket to unblock it?**

No; grant only required actions and paths.

**Prevent recurrence**

Document separately scoped backend role permissions and test migration locking.

[Commands and interpretation](../cheatsheets/terraform.md#case-tf408)

*References:* P0 · Original scenario · [s3](https://developer.hashicorp.com/terraform/language/backend/s3) · [configuration](https://developer.hashicorp.com/terraform/language/providers/configuration) · [locking](https://developer.hashicorp.com/terraform/language/state/locking)

<a name="tf411"></a>
### 4. A saved plan becomes stale before apply. What next?

**Situation and task**

Stop the apply attempt and retain the plan privately for audit.

**Action**

Determine whether state changed since planning, compare current operation history and prepare a fresh plan from the intended code and target. Route materially changed actions through approval; never edit saved plan contents.

**Result to verify**

New plan reflects current state, exact target and authorized changes.

**Rollback boundary**

Keep previous change paused; no automatic bypass of stale-plan checks.

**Follow-up — Can a saved plan protect against all unrecorded remote changes?**

No; remote changes outside state may still need fresh observation.

**Prevent recurrence**

Serialize deployments and keep approval and execution intervals reasonable.

[Commands and interpretation](../cheatsheets/terraform.md#case-tf411)

*References:* P0 · Original scenario · [plan](https://developer.hashicorp.com/terraform/cli/commands/plan) · [apply](https://developer.hashicorp.com/terraform/cli/commands/apply) · [state](https://developer.hashicorp.com/terraform/language/state)

<a name="tf414"></a>
### 5. A team wants to migrate from DynamoDB locks to S3 native lockfiles. What is your approach?

**Situation and task**

Identify all Terraform versions, runners, backend keys and currently active writers.

**Action**

Freeze or coordinate deployments. Check compatible Terraform versions and native lockfile permissions. Follow the documented transition using both configurations where necessary so compatible clients obtain shared locks. Retire legacy locking only when all writers use the selected new mechanism.

**Result to verify**

Test that one runner holds the lock and another waits or fails safely in an authorized non-production environment.

**Rollback boundary**

Restore the approved common locking setup if migration checks fail; never leave competing writers with disjoint lock protections.

**Follow-up — Can some jobs use native and others only DynamoDB indefinitely?**

Not safely if the lock mechanisms no longer overlap; standardize configuration.

**Prevent recurrence**

Pin CLI and backend config, document migration and inventory old lock users.

[Commands and interpretation](../cheatsheets/terraform.md#case-tf414)

*References:* P0 · Original scenario · [s3](https://developer.hashicorp.com/terraform/language/backend/s3) · [v1.10.0](https://github.com/hashicorp/terraform/releases/tag/v1.10.0) · [locking](https://developer.hashicorp.com/terraform/language/state/locking)

**Tricky questions**

<a name="tf503"></a>
### 6. Does sensitive=true encrypt Terraform state?

**Interview answer**

No. It generally redacts values in normal output, but sensitive values can still persist in state and plans. Backend encryption, scoped access and protected artifacts remain essential. Where supported I can use ephemeral or write-only arguments to avoid retaining certain input values. I check historical state versions and rotate a secret if it was exposed.

**Follow-up — Can terraform output display sensitive values?**

Yes, certain explicit output modes can reveal them; handle privately.

*References:* P1 · Documentation-based · [sensitive data](https://developer.hashicorp.com/terraform/language/state/sensitive-data) · [manage sensitive data](https://developer.hashicorp.com/terraform/language/manage-sensitive-data)

<a name="tf504"></a>
### 7. Is Terraform state itself a backup of cloud infrastructure?

**Interview answer**

No. State records the mapping and attributes Terraform uses to manage infrastructure, but it is not a backup of application data or server disks. S3 state versioning helps recover state snapshots, not restore databases or undo actual API changes. I protect both state and workload backups and test their recovery independently.

**Follow-up — Could restoring an old state cause destructive plans?**

Yes; it may no longer match the real resources and requires reconciliation.

*References:* P1 · Documentation-based · [state](https://developer.hashicorp.com/terraform/language/state) · [s3](https://developer.hashicorp.com/terraform/language/backend/s3)

<a name="tf506"></a>
### 8. Does terraform plan always hold a state lock until apply finishes later?

**Interview answer**

No. A normal plan can acquire a lock while it reads or coordinates state, but relinquishes it when the operation ends. A subsequent apply acquires the applicable lock separately. Saved plans can become stale between review and apply. I serialize deployment jobs and replan if the expected state changed.

**Follow-up — Can I rely only on a plan-time lock during review?**

No; it does not prevent another writer after the plan operation finishes.

*References:* P1 · Documentation-based · [plan](https://developer.hashicorp.com/terraform/cli/commands/plan) · [locking](https://developer.hashicorp.com/terraform/language/state/locking) · [apply](https://developer.hashicorp.com/terraform/cli/commands/apply)

<a name="tf507"></a>
### 9. Can a remote backend prevent console edits or configuration drift?

**Interview answer**

No. Backend locking coordinates Terraform state access among cooperating operations. Someone with cloud permissions can still modify resources directly, or another tool can modify the same object. I enforce ownership and scoped IAM access, monitor drift and review changes independently. State locking is important but doesn't lock the underlying cloud platform against other actors.

**Follow-up — Can two separate states manage one resource safely by default?**

No; duplicate ownership can cause conflicting actions.

*References:* P1 · Documentation-based · [locking](https://developer.hashicorp.com/terraform/language/state/locking) · [state](https://developer.hashicorp.com/terraform/language/state) · [resource drift](https://developer.hashicorp.com/terraform/tutorials/state/resource-drift)

<a name="tf509"></a>
### 10. Does terraform init -reconfigure migrate your old state automatically?

**Interview answer**

No. Reconfigure tells Terraform to disregard the existing backend configuration and initialize against the selected settings without migrating existing state. A backend migration uses the appropriate migration workflow, including -migrate-state when applicable and a protected backup. I verify both source and destination before changing backend configuration.

**Follow-up — Why can reconfigure be dangerous with a wrong key?**

It may select an empty or unintended state and cause misleading planned creations.

*References:* P1 · Documentation-based · [init](https://developer.hashicorp.com/terraform/cli/commands/init) · [backend](https://developer.hashicorp.com/terraform/language/backend)

<a name="tf513"></a>
### 11. Can terraform force-unlock safely be used on any lock ID?

**Interview answer**

No. Force-unlock removes the state lock and doesn't itself cancel the original writer. If another operation is still active it may allow concurrent writes. I verify the exact backend, workspace and lock ID, confirm the writer has terminated, preserve protected state history and obtain recovery authorization before using the documented procedure. If uncertain, wait or escalate.

**Follow-up — What should you never do to get past a live lock?**

Disable locking or remove its lock object while the writer may still run.

*References:* P1 · Documentation-based · [force unlock](https://developer.hashicorp.com/terraform/cli/commands/force-unlock) · [locking](https://developer.hashicorp.com/terraform/language/state/locking)

<a name="topic-2"></a>
## 2. Change review, imports and refactoring

**Scenarios**

<a name="tf403"></a>
### 12. A plan wants to destroy and recreate a production database. How do you react?

**Situation and task**

Do not apply; identify exactly which address and attribute triggered replacement.

**Action**

Compare configuration diff, provider version, lifecycle and state identity. Determine whether refactoring, an immutable property or drift caused replacement. Involve the data owner and evaluate compatible change, backup/restore and tested migration before approval.

**Result to verify**

Reviewed plan preserves data where intended, or an approved migration verifies data, application functionality and recovery.

**Rollback boundary**

Revert the proposed configuration or provider change if appropriate; don't bypass necessary replacement without understanding the consequences.

**Follow-up — Can prevent_destroy solve every database change?**

No; it can block some destruction but does not provide a migration or backup strategy.

**Prevent recurrence**

Require destructive-action review, tested backups and stable resource addresses.

[Commands and interpretation](../cheatsheets/terraform.md#case-tf403)

*References:* P0 · Original scenario · [plan](https://developer.hashicorp.com/terraform/cli/commands/plan) · [lifecycle](https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle) · [show](https://developer.hashicorp.com/terraform/cli/commands/show)

<a name="tf404"></a>
### 13. Someone changed a security group manually. How do you resolve drift?

**Situation and task**

Record intended security baseline and actual change; assess immediate exposure with the owner.

**Action**

Compare configuration, state and observed rules using a safe plan, inspect audit history and whether the change was authorized. Decide to adopt an approved update into configuration or revert the unintended live change through reviewed Terraform.

**Result to verify**

Normal plan shows approved configuration and allowed/denied connectivity tests behave as expected.

**Rollback boundary**

Reverse unauthorized exposure using approved incident response; preserve legitimate connectivity.

**Follow-up — Does refresh-only correct the live security group?**

No; it only proposes state and output synchronization.

**Prevent recurrence**

Manage rules through reviewed IaC and monitor out-of-band changes.

[Commands and interpretation](../cheatsheets/terraform.md#case-tf404)

*References:* P0 · Original scenario · [resource drift](https://developer.hashicorp.com/terraform/tutorials/state/resource-drift) · [plan](https://developer.hashicorp.com/terraform/cli/commands/plan) · [refresh](https://developer.hashicorp.com/terraform/cli/commands/refresh)

<a name="tf405"></a>
### 14. An apply fails halfway through. Can you rerun directly?

**Situation and task**

Stop competing changes and collect the precise error, resource address and operation details.

**Action**

Check the saved state and actual remote resources because some operations may have succeeded. Identify permissions, dependencies, quota or network issues. Replan from the observed state and decide whether to finish or recover under review.

**Result to verify**

Full reviewed plan and actual workload checks show the intended state.

**Rollback boundary**

Avoid restoring old state as infrastructure rollback; choose compatible corrective actions and import missing bindings if justified.

**Follow-up — Can Terraform roll back a partially completed apply automatically?**

No general guarantee; inspect actual infrastructure and state.

**Prevent recurrence**

Use smaller controlled changes, serialized deployments and explicit partial-failure runbooks.

[Commands and interpretation](../cheatsheets/terraform.md#case-tf405)

*References:* P0 · Original scenario · [apply](https://developer.hashicorp.com/terraform/cli/commands/apply) · [state](https://developer.hashicorp.com/terraform/language/state) · [plan](https://developer.hashicorp.com/terraform/cli/commands/plan)

<a name="tf406"></a>
### 15. A Terraform plan says the configuration has a dependency cycle. What next?

**Situation and task**

Read the full cycle diagnostic and identify each address in it.

**Action**

Trace real references and explicit depends_on edges. Remove unjustified broad dependencies or restructure resources so a linking resource can depend on both endpoints rather than circularly requiring each other.

**Result to verify**

Validation succeeds, graph is acyclic and a full plan preserves intended resource IDs.

**Rollback boundary**

Revert the refactor if it changes resource identity unexpectedly.

**Follow-up — Should -target permanently solve the cycle?**

No; model the dependencies correctly.

**Prevent recurrence**

Document module interfaces and prefer narrow attribute references.

[Commands and interpretation](../cheatsheets/terraform.md#case-tf406)

*References:* P0 · Original scenario · [graph](https://developer.hashicorp.com/terraform/cli/commands/graph) · [depends_on](https://developer.hashicorp.com/terraform/language/meta-arguments/depends_on) · [references](https://developer.hashicorp.com/terraform/language/expressions/references)

<a name="tf407"></a>
### 16. A provider upgrade introduces unexpected resource changes. What do you do?

**Situation and task**

Pause apply and compare the old and new provider version and lock file.

**Action**

Read provider changelog and schema or migration notes, compare old and new plans in a trusted environment, and identify defaults, normalization or breaking changes. Pin a reviewed version while preparing required configuration changes.

**Result to verify**

Expected resource behavior and plan differences are documented; test module and deployment path.

**Rollback boundary**

Use a supported rollback only if state schema compatibility is understood. Do not overwrite state blindly.

**Follow-up — Can downgrading the provider always open state written by a newer version?**

No; schema compatibility may prevent it.

**Prevent recurrence**

Separate provider upgrades from infrastructure changes and pin approved versions.

[Commands and interpretation](../cheatsheets/terraform.md#case-tf407)

*References:* P0 · Original scenario · [requirements](https://developer.hashicorp.com/terraform/language/providers/requirements) · [dependency lock](https://developer.hashicorp.com/terraform/language/files/dependency-lock) · [versions](https://developer.hashicorp.com/terraform/tutorials/configuration-language/versions) · [init](https://developer.hashicorp.com/terraform/cli/commands/init)

<a name="tf409"></a>
### 17. Terraform import succeeds but the next plan proposes replacements. What next?

**Situation and task**

Hold apply and confirm imported remote identity and address.

**Action**

Compare generated or manually authored configuration with observed attributes and provider defaults. Ensure the imported object is not managed in another state, then choose configuration correction or an explicitly approved replacement.

**Result to verify**

Normal plan shows the intended ownership with no unintended destructive actions.

**Rollback boundary**

If wrong object was bound, coordinate supported state correction without deleting the object.

**Follow-up — Is a successful import proof of matching configuration?**

No; it establishes state binding.

**Prevent recurrence**

Review imports and plans against trustworthy resource IDs, and capture ownership transfer.

[Commands and interpretation](../cheatsheets/terraform.md#case-tf409)

*References:* P0 · Original scenario · [import](https://developer.hashicorp.com/terraform/language/import) · [import](https://developer.hashicorp.com/terraform/cli/commands/import) · [lifecycle](https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle) · [plan](https://developer.hashicorp.com/terraform/cli/commands/plan)

<a name="tf413"></a>
### 18. A refactor from root resources into a module plans deletion and creation. What do you do?

**Situation and task**

Pause apply and verify the old and new resource addresses and physical IDs.

**Action**

Add reviewed moved blocks to map old to new addresses where supported and ensure compatible provider/resource types. Review the complete plan including dependents and any attribute changes.

**Result to verify**

Plan shows intended address moves and no unauthorized destruction; live resources retain identity.

**Rollback boundary**

Revert the module refactor if unexpected replacements remain. Don't manually edit raw state.

**Follow-up — What if a resource attribute also changed?**

A moved block doesn't suppress legitimate replacement requirements.

**Prevent recurrence**

Keep migration blocks for supported upgrade paths and test refactors on representative state.

[Commands and interpretation](../cheatsheets/terraform.md#case-tf413)

*References:* P0 · Original scenario · [refactoring](https://developer.hashicorp.com/terraform/language/modules/develop/refactoring) · [mv](https://developer.hashicorp.com/terraform/cli/commands/state/mv) · [modules](https://developer.hashicorp.com/terraform/language/modules)

**Tricky questions**

<a name="tf501"></a>
### 19. Does validate prove apply will work?

**Interview answer**

No. Validation checks configuration consistency. Provider permissions, remote data and current infrastructure still affect execution. I use validate as a quick early check, then run a plan in the correct target context and verify actual apply outcomes. A syntactically valid subnet could still overlap an existing address range or exceed a service limit.

**Follow-up — Does validate make cloud calls?**

It is designed to validate configuration independently of remote services, but requires installed modules and plugins.

*References:* P1 · Documentation-based · [validate](https://developer.hashicorp.com/terraform/cli/commands/validate) · [plan](https://developer.hashicorp.com/terraform/cli/commands/plan) · [apply](https://developer.hashicorp.com/terraform/cli/commands/apply)

<a name="tf502"></a>
### 20. Does Terraform always restore any resource deleted outside Terraform?

**Interview answer**

No. A normal refresh-enabled plan may propose recreating a managed resource that is missing if the configuration still declares it, but Terraform does not run continuously by itself. Configuration, lifecycle, permissions and the actual state binding affect the outcome. I inspect the reason for the deletion and verify data recovery before approving recreation.

**Follow-up — Does recreating a database recover deleted data?**

No; use independently tested backups or recovery mechanisms.

*References:* P1 · Documentation-based · [state](https://developer.hashicorp.com/terraform/language/state) · [resource drift](https://developer.hashicorp.com/terraform/tutorials/state/resource-drift) · [plan](https://developer.hashicorp.com/terraform/cli/commands/plan)

<a name="tf505"></a>
### 21. Does Terraform run resources in the order they appear in files?

**Interview answer**

No. Terraform constructs a dependency graph from references and explicit dependencies. Independent operations can execute concurrently and file order does not guarantee creation order. If an application truly requires another operation to finish, I model that dependency using an actual reference or a narrow depends_on when hidden. I avoid building sequencing through artificial file naming.

**Follow-up — Can increasing parallelism fix a dependency error?**

No; the dependency must be modeled correctly.

*References:* P1 · Documentation-based · [references](https://developer.hashicorp.com/terraform/language/expressions/references) · [depends_on](https://developer.hashicorp.com/terraform/language/meta-arguments/depends_on) · [graph](https://developer.hashicorp.com/terraform/cli/commands/graph)

<a name="tf508"></a>
### 22. Does a Terraform module pin its dependencies automatically?

**Interview answer**

No. A module source can reference a version or immutable revision, but the dependency lock file primarily records providers, not remote module selections. I specify reviewed module versions or immutable source references and make upgrades intentional. Provider constraints across modules must also be compatible with the root's selected provider version.

**Follow-up — Does a Git branch reference guarantee immutable module code?**

No; a branch tip can move.

*References:* P1 · Documentation-based · [sources](https://developer.hashicorp.com/terraform/language/modules/sources) · [modules](https://developer.hashicorp.com/terraform/language/modules) · [dependency lock](https://developer.hashicorp.com/terraform/language/files/dependency-lock) · [requirements](https://developer.hashicorp.com/terraform/language/providers/requirements)

<a name="tf510"></a>
### 23. Can you always recover from a bad apply with terraform destroy?

**Interview answer**

No. Destroy proposes deleting managed resources and may remove production systems or data. It is not rollback. I inspect actual changes, compare the intended previous configuration, account for migrations and resource compatibility, and choose a reviewed corrective plan. If data was lost, workload backup recovery may be required independently.

**Follow-up — Is reverting a Git commit enough to undo cloud changes?**

No; it updates desired configuration; a reviewed action and data recovery may still be needed.

*References:* P1 · Documentation-based · [apply](https://developer.hashicorp.com/terraform/cli/commands/apply) · [plan](https://developer.hashicorp.com/terraform/cli/commands/plan) · [state](https://developer.hashicorp.com/terraform/language/state)

<a name="tf511"></a>
### 24. Does ignore_changes fix the external drift it ignores?

**Interview answer**

No. It tells Terraform to disregard specified attribute changes when planning updates, often because another authorized system manages them. It does not restore those attributes or remove them from initial creation. I document who owns the ignored property and monitor security-sensitive values separately. Broad ignore settings can hide important divergence.

**Follow-up — When should you avoid it?**

When Terraform is supposed to enforce the attribute or ignoring it would hide risky drift.

*References:* P1 · Documentation-based · [lifecycle](https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle) · [resource drift](https://developer.hashicorp.com/terraform/tutorials/state/resource-drift)

<a name="tf512"></a>
### 25. Is terraform apply -target a normal deployment strategy?

**Interview answer**

No. Targeting is intended for exceptional repair or recovery cases, because it limits planning to a subset and relevant dependencies. Other needed changes may remain unplanned. I prefer a complete plan, use targeting only when justified and authorized, then run a full plan afterwards to check consistency.

**Follow-up — Can -target repair unclear state corruption automatically?**

No; first verify actual resource mappings and state integrity.

*References:* P1 · Documentation-based · [plan](https://developer.hashicorp.com/terraform/cli/commands/plan) · [apply](https://developer.hashicorp.com/terraform/cli/commands/apply)

<a name="tf514"></a>
### 26. Does an import block always mean apply won't change the imported object?

**Interview answer**

No. Import establishes the state association, but configuration can also differ from the observed object and a plan may include updates or replacement. I check both the import action and subsequent proposed resource changes. Importing an existing production bucket is not permission to change its encryption, lifecycle or access settings.

**Follow-up — Can the same object be imported into two independent states?**

It should not be; duplicate management creates conflicting ownership.

*References:* P1 · Documentation-based · [import](https://developer.hashicorp.com/terraform/language/import) · [plan](https://developer.hashicorp.com/terraform/cli/commands/plan)

<a name="tf517"></a>
### 27. Is create_before_destroy a guarantee of zero downtime?

**Interview answer**

No. It attempts to create a replacement before removing the existing object when permitted. Unique names, cloud quotas, routing, dependencies or data consistency may prevent safe overlap. I check resource-specific constraints and confirm the application serving path, especially for stateful services. Deployment ordering is just one part of a safe rollout.

**Follow-up — Can two resources use the same globally unique name?**

Usually no; the service's naming constraints can block overlap.

*References:* P1 · Documentation-based · [lifecycle](https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle) · [resource](https://developer.hashicorp.com/terraform/language/block/resource)

<a name="topic-3"></a>
## 3. CI, secrets and testing

**Scenarios**

<a name="tf410"></a>
### 28. CI gets a different plan than a developer laptop. What do you compare?

**Situation and task**

Capture both commands and exact code revision without revealing inputs or credentials.

**Action**

Compare CLI/provider/module versions, dependency checksums, variables, backend/workspace, caller and Region, remote changes and refresh timing. Reproduce in the authorized canonical CI context.

**Result to verify**

The approved CI plan is explainable and linked to exact code and environment.

**Rollback boundary**

Discard stale or untrusted plans; reset intentional version or variable differences through review.

**Follow-up — Should you apply the laptop plan to production to avoid the CI issue?**

No; follow the controlled production workflow.

**Prevent recurrence**

Pin tooling, lock dependencies, isolate inputs and record environment context.

[Commands and interpretation](../cheatsheets/terraform.md#case-tf410)

*References:* P0 · Original scenario · [workspaces](https://developer.hashicorp.com/terraform/cli/workspaces) · [requirements](https://developer.hashicorp.com/terraform/language/providers/requirements) · [dependency lock](https://developer.hashicorp.com/terraform/language/files/dependency-lock) · [init](https://developer.hashicorp.com/terraform/cli/commands/init) · [plan](https://developer.hashicorp.com/terraform/cli/commands/plan)

<a name="tf412"></a>
### 29. A secret is accidentally visible in Terraform state or plan artifacts. What do you do?

**Situation and task**

Restrict access to affected artifacts and alert the authorized incident owner.

**Action**

Identify exposure scope, rotate or revoke the affected credential using the service's approved process, review artifact access logs and state/object versions. Update configuration to avoid future persisted sensitive values where supported.

**Result to verify**

New credential works, old one fails and exposed artifacts are appropriately secured.

**Rollback boundary**

Do not delete required operational state or audit evidence blindly; follow sanctioned retention and secure recovery.

**Follow-up — Does sensitive=true solve historical exposure?**

No; it only changes normal display and doesn't retroactively remove stored history.

**Prevent recurrence**

Use short-lived credentials, encrypted scoped storage and supported ephemeral or write-only values.

[Commands and interpretation](../cheatsheets/terraform.md#case-tf412)

*References:* P0 · Original scenario · [sensitive data](https://developer.hashicorp.com/terraform/language/state/sensitive-data) · [manage sensitive data](https://developer.hashicorp.com/terraform/language/manage-sensitive-data) · [show](https://developer.hashicorp.com/terraform/cli/commands/show)

<a name="tf415"></a>
### 30. A Terraform test unexpectedly launches real resources. What do you do?

**Situation and task**

Stop further executions and identify actual created resource IDs and test environment.

**Action**

Read whether test runs used apply mode or real providers, inspect state and cleanup outcomes, and notify the environment owner. Use authorized cleanup with verification rather than blanket deletion. Update tests to use plan mode or supported mocks for safe offline checks.

**Result to verify**

Resource inventory and billing confirm cleanup; offline tests have no real credentials or cloud access.

**Rollback boundary**

Preserve required test records and remove only confirmed temporary resources through approved process.

**Follow-up — Are Terraform tests always dry runs?**

No; apply test runs can provision real infrastructure.

**Prevent recurrence**

Restrict test credentials and make cloud-backed tests explicit with budgets and cleanup plans.

[Commands and interpretation](../cheatsheets/terraform.md#case-tf415)

*References:* P0 · Original scenario · [tests](https://developer.hashicorp.com/terraform/language/tests) · [mocking](https://developer.hashicorp.com/terraform/language/tests/mocking) · [show](https://developer.hashicorp.com/terraform/cli/commands/show)

**Tricky questions**

<a name="tf515"></a>
### 31. Are Terraform configuration files the only sensitive inputs to protect?

**Interview answer**

No. Variable files, environment variables, backend configuration, cached data, state, saved plans, debug logs and outputs may contain secrets or infrastructure identifiers. I use scoped identities, secure storage and careful artifact retention. I avoid dumping all environment variables or enabling verbose logs into public pipelines. Sensitive flags do not remove this risk.

**Follow-up — Does terraform show -json redact sensitive values automatically?**

Do not rely on it; machine-readable output can expose sensitive contents.

*References:* P1 · Documentation-based · [manage sensitive data](https://developer.hashicorp.com/terraform/language/manage-sensitive-data) · [show](https://developer.hashicorp.com/terraform/cli/commands/show) · [backend](https://developer.hashicorp.com/terraform/language/backend)

<a name="tf516"></a>
### 32. Is a green terraform test always safe to run in CI?

**Interview answer**

No. Terraform test can execute apply-mode runs that create real resources, and provider plugins execute code. I choose trusted inputs and plan-only or mocked tests when no cloud provisioning is intended. Real integration tests use authorized isolated environments and monitored cleanup. Passing an offline mock test demonstrates logic, not cloud-side permissions or reliability.

**Follow-up — Will mock tests prove capacity is available?**

No; actual cloud conditions are outside their scope.

*References:* P1 · Documentation-based · [tests](https://developer.hashicorp.com/terraform/language/tests) · [mocking](https://developer.hashicorp.com/terraform/language/tests/mocking)

## Labs

### Terraform plan review and address migration (offline)
Run from the repository root:

```bash
python3 tools/check_terraform_plan_state.py
```

The fixture illustrates review decisions for destructive changes and stable state-address migration. All identifiers are fictional. It does not execute Terraform or parse its real plan JSON; actual Terraform CLI and provider behavior require separately authorized tests.
Acceptance: all 12 synthetic assertions pass; explain why both replacement orderings count as destructive and why a source or destination mismatch stops a state move.

### Local state and replacement (not executed)

Use a new temporary directory and Terraform 1.4 or newer with the built-in [terraform_data resource](https://developer.hashicorp.com/terraform/language/resources/terraform-data), no remote backend, no cloud provider and no provisioners. Create one synthetic resource and inspect/approve a plan that touches only its local state; record the next no-change plan. Alter triggers_replace and predict a replacement, but do not apply that replacement. Reset the change and rename the resource with a [moved block](https://developer.hashicorp.com/terraform/language/modules/develop/refactoring). Acceptance: no-change, replacement and moved-address outcomes match your predictions; the renamed address does not require replacement for the unchanged resource. Clean up the isolated local resource and temporary directory only. Do not reuse existing state or credentials.

[Home](../README.md) · [Concepts](terraform.md) · [Scenarios and tricky](terraform-scenarios-and-tricky.md) · [Debug](../cheatsheets/terraform.md)
