# Terraform · production checks

[Interview round](../interview-questions/terraform.md) · [Home](../README.md) · [Safety and rollback](README.md)

[Plan](#plan) · [Lock](#lock) · [Drift](#drift) · [Dependency cycle](#dependency-cycle)

## Plan

Use a trusted initialized working directory. Confirm backend, account, Region and workspace independently. Provider plugins run code. State, saved plans and terminal output can contain secrets even when normal display hides values.

```bash
terraform workspace show
terraform validate
terraform state list
terraform plan -refresh-only
```

**R** Workspace and state listing identify context and addresses. Backend reads may be audited. **P** Validation can load plugins. Refresh-only planning reads remote objects and can acquire a lock. Review differences privately. A normal plan is still needed to understand proposed configuration changes.

## Lock

Record the lock ID, state path, owner and time privately. Check CI runs and humans working against that backend. A stale timestamp alone does not prove the writer has stopped. Wait for active writers. **X** Force-unlocking a live state risks concurrent writes. For a confirmed orphan, follow backend recovery with protected state versions and the exact lock identity. Do not disable locking to get past the error.

**Verify** a single writer can plan, release the lock and explain every difference. If a second writer appears, stop operations and reconcile before proceeding.

## Drift

Compare live identifiers, configuration, state addresses and the last reviewed change. Changed address after refactoring can resemble replacement. Confirm whether the live change was intentional. Refresh-only planning does not change configuration or automatically adopt unmanaged objects.

**C** Reconcile by reviewed configuration, a supported address move or import when justified. Revert a proposed change before applying if it would unexpectedly replace stateful resources. After a partial apply, inspect live objects and replan. Restoring a state file does not undo infrastructure changes.

## Dependency cycle

**P** In a trusted lab use `terraform graph -draw-cycles` where supported, keeping resource metadata private. Read the diagnostic chain and identify which values each side really needs. Broad depends_on declarations can add unnecessary edges. Separate a linking resource from the two endpoints where supported.

**C** Back out the refactor on unexpected replacements. Verify the graph is acyclic, validation passes and a full reviewed plan preserves resource identity. Avoid using targeted operations as a permanent workaround.

## Technical reading

- [State: Locking | Terraform | HashiCorp Developer](https://developer.hashicorp.com/terraform/language/state/locking)
- [terraform plan command reference | Terraform | HashiCorp Developer](https://developer.hashicorp.com/terraform/cli/commands/plan)
- [terraform validate command reference | Terraform | HashiCorp Developer](https://developer.hashicorp.com/terraform/cli/commands/validate)
- [depends_on meta-argument reference | Terraform | HashiCorp Developer](https://developer.hashicorp.com/terraform/language/meta-arguments/depends_on)
- [State | Terraform | HashiCorp Developer](https://developer.hashicorp.com/terraform/language/state)
- [terraform force-unlock command reference | Terraform | HashiCorp Developer](https://developer.hashicorp.com/terraform/cli/commands/force-unlock)
- [terraform state list command reference | Terraform | HashiCorp Developer](https://developer.hashicorp.com/terraform/cli/commands/state/list)
- [terraform graph command reference | Terraform | HashiCorp Developer](https://developer.hashicorp.com/terraform/cli/commands/graph)
- [Manage sensitive data in your configuration | Terraform | HashiCorp Developer](https://developer.hashicorp.com/terraform/language/state/sensitive-data)

## Expanded interview incident cards

[Concepts](../interview-questions/terraform.md) · [Scenario practice](../interview-questions/terraform-scenarios-and-tricky.md)

The earlier production checks above are retained unchanged. The cards below add incident-specific diagnosis and bounded recovery.

Terraform planning and initialization can contact providers or backends; use only trusted configuration, approved identity and a disposable or specifically authorized target. Never print plans or state containing secrets. Hold apply on destructive, stale or unexpected changes; force-unlock and state operations need explicit verification and authorization.

## Find the symptom

- [A deployment stops on a state lock. What next?](#case-tf401)
- [Terraform state is missing or appears empty. What do you do?](#case-tf402)
- [A plan wants to destroy and recreate a production database. How do you react?](#case-tf403)
- [Someone changed a security group manually. How do you resolve drift?](#case-tf404)
- [An apply fails halfway through. Can you rerun directly?](#case-tf405)
- [A Terraform plan says the configuration has a dependency cycle. What next?](#case-tf406)
- [A provider upgrade introduces unexpected resource changes. What do you do?](#case-tf407)
- [S3 backend returns AccessDenied for a state or lock operation. How do you investigate?](#case-tf408)
- [Terraform import succeeds but the next plan proposes replacements. What next?](#case-tf409)
- [CI gets a different plan than a developer laptop. What do you compare?](#case-tf410)
- [A saved plan becomes stale before apply. What next?](#case-tf411)
- [A secret is accidentally visible in Terraform state or plan artifacts. What do you do?](#case-tf412)
- [A refactor from root resources into a module plans deletion and creation. What do you do?](#case-tf413)
- [A team wants to migrate from DynamoDB locks to S3 native lockfiles. What is your approach?](#case-tf414)
- [A Terraform test unexpectedly launches real resources. What do you do?](#case-tf415)

## Case TF401

[TF401 · A deployment stops on a state lock. What next?](../interview-questions/terraform-scenarios-and-tricky.md#tf401)

**Scope** — Record backend, workspace, lock ID and reported owner; stop concurrent job starts.

**R/P · Evidence and commands** — Lock diagnostics, CI execution status and backend version history reviewed privately.

**Interpret** — A stale timestamp alone does not establish that the lock is orphaned.

**Mitigate · C** — I’d identify the backend, workspace, lock owner and active runs. I’d wait for a live writer. For a proven orphan I’d capture a protected state version and follow the backend’s recovery procedure.

**Rollback** — I’d stop further writes if the owner is uncertain or the next plan proposes unexpected replacements. I’d reconcile state with live objects before any restore.

**Verify** — I’d confirm a single writer can acquire and release the lock and a reviewed plan shows only expected changes. I’d serialize jobs per state.

**Prevent** — Use state-specific CI concurrency and enforce locking; restrict permission for recovery.

[locking](https://developer.hashicorp.com/terraform/language/state/locking) · [force unlock](https://developer.hashicorp.com/terraform/cli/commands/force-unlock) · [s3](https://developer.hashicorp.com/terraform/language/backend/s3)

## Case TF402

[TF402 · Terraform state is missing or appears empty. What do you do?](../interview-questions/terraform-scenarios-and-tricky.md#tf402)

**Scope** — Stop all applies and preserve configuration, existing backend metadata and live inventory.

**R/P · Evidence and commands** — Backend object version history, state lineage/serial, deployment records, live resource IDs.

**Interpret** — A plan showing all creates may indicate wrong or lost state, not that all resources are missing.

**Mitigate · C** — Verify account, backend key, workspace and access; check whether state actually disappeared or wrong state was selected. Locate protected known-good state versions. Compare resource IDs and recent remote changes before authorized recovery.

**Rollback** — Do not push unrelated or stale state blindly; reconcile actual objects and use import for missing mappings if justified.

**Verify** — Restored or rebuilt state binds each resource correctly and a normal full plan shows only intended changes.

**Prevent** — Enable backend versioning, backup access controls and tested recovery. Keep state out of Git.

[state](https://developer.hashicorp.com/terraform/language/state) · [s3](https://developer.hashicorp.com/terraform/language/backend/s3) · [pull](https://developer.hashicorp.com/terraform/cli/commands/state/pull) · [push](https://developer.hashicorp.com/terraform/cli/commands/state/push)

## Case TF403

[TF403 · A plan wants to destroy and recreate a production database. How do you react?](../interview-questions/terraform-scenarios-and-tricky.md#tf403)

**Scope** — Do not apply; identify exactly which address and attribute triggered replacement.

**R/P · Evidence and commands** — Private terraform show plan and plan replacement reasons, provider resource docs and live ID.

**Interpret** — A resource address move and an incompatible property update require different fixes.

**Mitigate · C** — Compare configuration diff, provider version, lifecycle and state identity. Determine whether refactoring, an immutable property or drift caused replacement. Involve the data owner and evaluate compatible change, backup/restore and tested migration before approval.

**Rollback** — Revert the proposed configuration or provider change if appropriate; don't bypass necessary replacement without understanding the consequences.

**Verify** — Reviewed plan preserves data where intended, or an approved migration verifies data, application functionality and recovery.

**Prevent** — Require destructive-action review, tested backups and stable resource addresses.

[plan](https://developer.hashicorp.com/terraform/cli/commands/plan) · [lifecycle](https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle) · [show](https://developer.hashicorp.com/terraform/cli/commands/show)

## Case TF404

[TF404 · Someone changed a security group manually. How do you resolve drift?](../interview-questions/terraform-scenarios-and-tricky.md#tf404)

**Scope** — Record intended security baseline and actual change; assess immediate exposure with the owner.

**R/P · Evidence and commands** — Refresh-only plan, CloudTrail change history and rule descriptions.

**Interpret** — Drift may be intentional; establish policy and business need before reverting.

**Mitigate · C** — Compare configuration, state and observed rules using a safe plan, inspect audit history and whether the change was authorized. Decide to adopt an approved update into configuration or revert the unintended live change through reviewed Terraform.

**Rollback** — Reverse unauthorized exposure using approved incident response; preserve legitimate connectivity.

**Verify** — Normal plan shows approved configuration and allowed/denied connectivity tests behave as expected.

**Prevent** — Manage rules through reviewed IaC and monitor out-of-band changes.

[resource drift](https://developer.hashicorp.com/terraform/tutorials/state/resource-drift) · [plan](https://developer.hashicorp.com/terraform/cli/commands/plan) · [refresh](https://developer.hashicorp.com/terraform/cli/commands/refresh)

## Case TF405

[TF405 · An apply fails halfway through. Can you rerun directly?](../interview-questions/terraform-scenarios-and-tricky.md#tf405)

**Scope** — Stop competing changes and collect the precise error, resource address and operation details.

**R/P · Evidence and commands** — State list, trusted plan, cloud API operation status and logs.

**Interpret** — A failed apply may have already changed infrastructure.

**Mitigate · C** — Check the saved state and actual remote resources because some operations may have succeeded. Identify permissions, dependencies, quota or network issues. Replan from the observed state and decide whether to finish or recover under review.

**Rollback** — Avoid restoring old state as infrastructure rollback; choose compatible corrective actions and import missing bindings if justified.

**Verify** — Full reviewed plan and actual workload checks show the intended state.

**Prevent** — Use smaller controlled changes, serialized deployments and explicit partial-failure runbooks.

[apply](https://developer.hashicorp.com/terraform/cli/commands/apply) · [state](https://developer.hashicorp.com/terraform/language/state) · [plan](https://developer.hashicorp.com/terraform/cli/commands/plan)

## Case TF406

[TF406 · A Terraform plan says the configuration has a dependency cycle. What next?](../interview-questions/terraform-scenarios-and-tricky.md#tf406)

**Scope** — Read the full cycle diagnostic and identify each address in it.

**P · In a trusted initialized lab**

```bash
terraform graph -draw-cycles
```

Inspect the diagnostic graph privately.

**Interpret** — A circular reference is distinct from a cloud API timing issue.

**Mitigate · C** — Trace real references and explicit depends_on edges. Remove unjustified broad dependencies or restructure resources so a linking resource can depend on both endpoints rather than circularly requiring each other.

**Rollback** — Revert the refactor if it changes resource identity unexpectedly.

**Verify** — Validation succeeds, graph is acyclic and a full plan preserves intended resource IDs.

**Prevent** — Document module interfaces and prefer narrow attribute references.

[graph](https://developer.hashicorp.com/terraform/cli/commands/graph) · [depends_on](https://developer.hashicorp.com/terraform/language/meta-arguments/depends_on) · [references](https://developer.hashicorp.com/terraform/language/expressions/references)

## Case TF407

[TF407 · A provider upgrade introduces unexpected resource changes. What do you do?](../interview-questions/terraform-scenarios-and-tricky.md#tf407)

**Scope** — Pause apply and compare the old and new provider version and lock file.

**R/P · Verify toolchain and provider selection**

```bash
terraform version
terraform providers
```

Compare the reviewed lockfile and private plan; do not print sensitive plan contents.

**Interpret** — Unexpected differences can be provider normalization, configuration change or real replacement risk.

**Mitigate · C** — Read provider changelog and schema or migration notes, compare old and new plans in a trusted environment, and identify defaults, normalization or breaking changes. Pin a reviewed version while preparing required configuration changes.

**Rollback** — Use a supported rollback only if state schema compatibility is understood. Do not overwrite state blindly.

**Verify** — Expected resource behavior and plan differences are documented; test module and deployment path.

**Prevent** — Separate provider upgrades from infrastructure changes and pin approved versions.

[requirements](https://developer.hashicorp.com/terraform/language/providers/requirements) · [dependency lock](https://developer.hashicorp.com/terraform/language/files/dependency-lock) · [versions](https://developer.hashicorp.com/terraform/tutorials/configuration-language/versions) · [init](https://developer.hashicorp.com/terraform/cli/commands/init)

## Case TF408

[TF408 · S3 backend returns AccessDenied for a state or lock operation. How do you investigate?](../interview-questions/terraform-scenarios-and-tricky.md#tf408)

**Scope** — Confirm backend credentials, bucket, exact key, workspace and which API was denied.

**R/P · Evidence and commands** — Sanitized S3 error, request ID, backend setting, IAM policy and KMS audit details.

**Interpret** — State read/write and lock-object delete require different permissions.

**Mitigate · C** — Compare scoped permissions for state and .tflock operations, bucket policy, KMS key and endpoint constraints. Check that all runners use compatible locking configuration. Resolve the narrow denied permission through authorized review.

**Rollback** — Restore prior known-good scoped backend access if a permission change caused the issue; don't disable locking or publicize bucket.

**Verify** — One authorized runner can read/write required state and acquire/release lock; unauthorized role remains denied.

**Prevent** — Document separately scoped backend role permissions and test migration locking.

[s3](https://developer.hashicorp.com/terraform/language/backend/s3) · [configuration](https://developer.hashicorp.com/terraform/language/providers/configuration) · [locking](https://developer.hashicorp.com/terraform/language/state/locking)

## Case TF409

[TF409 · Terraform import succeeds but the next plan proposes replacements. What next?](../interview-questions/terraform-scenarios-and-tricky.md#tf409)

**Scope** — Hold apply and confirm imported remote identity and address.

**R/P · Evidence and commands** — State show privately, resource ID, configuration and plan replacement explanation.

**Interpret** — A valid import can still be followed by a destructive plan.

**Mitigate · C** — Compare generated or manually authored configuration with observed attributes and provider defaults. Ensure the imported object is not managed in another state, then choose configuration correction or an explicitly approved replacement.

**Rollback** — If wrong object was bound, coordinate supported state correction without deleting the object.

**Verify** — Normal plan shows the intended ownership with no unintended destructive actions.

**Prevent** — Review imports and plans against trustworthy resource IDs, and capture ownership transfer.

[import](https://developer.hashicorp.com/terraform/language/import) · [import](https://developer.hashicorp.com/terraform/cli/commands/import) · [lifecycle](https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle) · [plan](https://developer.hashicorp.com/terraform/cli/commands/plan)

## Case TF410

[TF410 · CI gets a different plan than a developer laptop. What do you compare?](../interview-questions/terraform-scenarios-and-tricky.md#tf410)

**Scope** — Capture both commands and exact code revision without revealing inputs or credentials.

**R/P · Confirm workspace and provider context**

```bash
terraform version
terraform providers
terraform workspace show
```

Review sanitized input provenance before any plan or apply.

**Interpret** — Different variables and state often explain identical code yielding different plans.

**Mitigate · C** — Compare CLI/provider/module versions, dependency checksums, variables, backend/workspace, caller and Region, remote changes and refresh timing. Reproduce in the authorized canonical CI context.

**Rollback** — Discard stale or untrusted plans; reset intentional version or variable differences through review.

**Verify** — The approved CI plan is explainable and linked to exact code and environment.

**Prevent** — Pin tooling, lock dependencies, isolate inputs and record environment context.

[workspaces](https://developer.hashicorp.com/terraform/cli/workspaces) · [requirements](https://developer.hashicorp.com/terraform/language/providers/requirements) · [dependency lock](https://developer.hashicorp.com/terraform/language/files/dependency-lock) · [init](https://developer.hashicorp.com/terraform/cli/commands/init) · [plan](https://developer.hashicorp.com/terraform/cli/commands/plan)

## Case TF411

[TF411 · A saved plan becomes stale before apply. What next?](../interview-questions/terraform-scenarios-and-tricky.md#tf411)

**Scope** — Stop the apply attempt and retain the plan privately for audit.

**R/P · Evidence and commands** — State history, apply error and new normal plan.

**Interpret** — A stale-plan error protects against some competing state updates but is not a complete drift detector.

**Mitigate · C** — Determine whether state changed since planning, compare current operation history and prepare a fresh plan from the intended code and target. Route materially changed actions through approval; never edit saved plan contents.

**Rollback** — Keep previous change paused; no automatic bypass of stale-plan checks.

**Verify** — New plan reflects current state, exact target and authorized changes.

**Prevent** — Serialize deployments and keep approval and execution intervals reasonable.

[plan](https://developer.hashicorp.com/terraform/cli/commands/plan) · [apply](https://developer.hashicorp.com/terraform/cli/commands/apply) · [state](https://developer.hashicorp.com/terraform/language/state)

## Case TF412

[TF412 · A secret is accidentally visible in Terraform state or plan artifacts. What do you do?](../interview-questions/terraform-scenarios-and-tricky.md#tf412)

**Scope** — Restrict access to affected artifacts and alert the authorized incident owner.

**R/P · Evidence and commands** — Artifact permissions, access logs and secret rotation evidence; do not print values.

**Interpret** — A redacted terminal display does not imply absence from stored state.

**Mitigate · C** — Identify exposure scope, rotate or revoke the affected credential using the service's approved process, review artifact access logs and state/object versions. Update configuration to avoid future persisted sensitive values where supported.

**Rollback** — Do not delete required operational state or audit evidence blindly; follow sanctioned retention and secure recovery.

**Verify** — New credential works, old one fails and exposed artifacts are appropriately secured.

**Prevent** — Use short-lived credentials, encrypted scoped storage and supported ephemeral or write-only values.

[sensitive data](https://developer.hashicorp.com/terraform/language/state/sensitive-data) · [manage sensitive data](https://developer.hashicorp.com/terraform/language/manage-sensitive-data) · [show](https://developer.hashicorp.com/terraform/cli/commands/show)

## Case TF413

[TF413 · A refactor from root resources into a module plans deletion and creation. What do you do?](../interview-questions/terraform-scenarios-and-tricky.md#tf413)

**Scope** — Pause apply and verify the old and new resource addresses and physical IDs.

**R/P · Evidence and commands** — Private terraform state list and plan address-change output.

**Interpret** — Address refactoring is not the same as replacement caused by service property changes.

**Mitigate · C** — Add reviewed moved blocks to map old to new addresses where supported and ensure compatible provider/resource types. Review the complete plan including dependents and any attribute changes.

**Rollback** — Revert the module refactor if unexpected replacements remain. Don't manually edit raw state.

**Verify** — Plan shows intended address moves and no unauthorized destruction; live resources retain identity.

**Prevent** — Keep migration blocks for supported upgrade paths and test refactors on representative state.

[refactoring](https://developer.hashicorp.com/terraform/language/modules/develop/refactoring) · [mv](https://developer.hashicorp.com/terraform/cli/commands/state/mv) · [modules](https://developer.hashicorp.com/terraform/language/modules)

## Case TF414

[TF414 · A team wants to migrate from DynamoDB locks to S3 native lockfiles. What is your approach?](../interview-questions/terraform-scenarios-and-tricky.md#tf414)

**Scope** — Identify all Terraform versions, runners, backend keys and currently active writers.

**R/P · Evidence and commands** — Client version records, backend initialization output and non-production lock contention test.

**Interpret** — Both mechanisms during a compatible transition can coordinate older and newer clients; disjoint lock mechanisms cannot.

**Mitigate · C** — Freeze or coordinate deployments. Check compatible Terraform versions and native lockfile permissions. Follow the documented transition using both configurations where necessary so compatible clients obtain shared locks. Retire legacy locking only when all writers use the selected new mechanism.

**Rollback** — Restore the approved common locking setup if migration checks fail; never leave competing writers with disjoint lock protections.

**Verify** — Test that one runner holds the lock and another waits or fails safely in an authorized non-production environment.

**Prevent** — Pin CLI and backend config, document migration and inventory old lock users.

[s3](https://developer.hashicorp.com/terraform/language/backend/s3) · [v1.10.0](https://github.com/hashicorp/terraform/releases/tag/v1.10.0) · [locking](https://developer.hashicorp.com/terraform/language/state/locking)

## Case TF415

[TF415 · A Terraform test unexpectedly launches real resources. What do you do?](../interview-questions/terraform-scenarios-and-tricky.md#tf415)

**Scope** — Stop further executions and identify actual created resource IDs and test environment.

**R/P · Evidence and commands** — Test run diagnostics, isolated inventory and authorized cleanup verification.

**Interpret** — A test label is not a guarantee of no side effects.

**Mitigate · C** — Read whether test runs used apply mode or real providers, inspect state and cleanup outcomes, and notify the environment owner. Use authorized cleanup with verification rather than blanket deletion. Update tests to use plan mode or supported mocks for safe offline checks.

**Rollback** — Preserve required test records and remove only confirmed temporary resources through approved process.

**Verify** — Resource inventory and billing confirm cleanup; offline tests have no real credentials or cloud access.

**Prevent** — Restrict test credentials and make cloud-backed tests explicit with budgets and cleanup plans.

[tests](https://developer.hashicorp.com/terraform/language/tests) · [mocking](https://developer.hashicorp.com/terraform/language/tests/mocking) · [show](https://developer.hashicorp.com/terraform/cli/commands/show)
