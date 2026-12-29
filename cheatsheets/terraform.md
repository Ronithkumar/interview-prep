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
