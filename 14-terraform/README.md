# Terraform

[Open the production cheatsheet](06-debugging-cheatsheet.md)

[Home](../README.md) · [Answer strategy](../SPEAKING.md) · [Safety](../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**What does Terraform state do?**

It maps resource addresses in configuration to real infrastructure objects and tracks metadata Terraform uses when planning changes. I’d protect it as sensitive data, use a suitable shared backend for team work and review the plan before applying.

## Intermediate

P1 · Decision follow-up

**How do you handle drift?**

I’d compare configuration, state and observed infrastructure. I’d decide whether the live change should be adopted or reversed. A refresh-only plan helps inspect drift without proposing ordinary resource changes.

## Advanced

P2 · Trade-off follow-up

**When is depends_on useful?**

A reference normally expresses the dependency. I reserve explicit dependencies for hidden ordering requirements. Broad dependencies can delay reads and make more values unknown at plan time.

## Scenario

P0 · Original practice incident

**A deployment stops on a state lock. What next?**

I’d identify the backend, workspace, lock owner and active runs. I’d wait for a live writer. For a proven orphan I’d capture a protected state version and follow the backend’s recovery procedure.

**Rollback** — I’d stop further writes if the owner is uncertain or the next plan proposes unexpected replacements. I’d reconcile state with live objects before any restore.

**Result I’d verify** — I’d confirm a single writer can acquire and release the lock and a reviewed plan shows only expected changes. I’d serialize jobs per state.

## Tricky

P1 · Challenge the assumption

**Does validate prove apply will work?**

No. Validation checks configuration consistency. Provider permissions, remote data and current infrastructure still affect execution.

## Debugging

**R** — Review lock metadata privately. P `terraform plan -refresh-only` can contact providers, acquire a lock and reveal sensitive values. X Never bypass a live lock or blindly restore an old state.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X26](https://developer.hashicorp.com/terraform/language/state/locking) · [Z23](https://developer.hashicorp.com/terraform/language/state/sensitive-data) · [X48](https://developer.hashicorp.com/terraform/cli/commands/plan) · [X60](https://developer.hashicorp.com/terraform/cli/commands/validate) · [Y10](https://developer.hashicorp.com/terraform/language/meta-arguments/depends_on) · [Y11](https://developer.hashicorp.com/terraform/language/state) · [Y12](https://developer.hashicorp.com/terraform/cli/commands/force-unlock) · [E2](../research/INTERVIEW-EXPERIENCES.md#e2)

- [State: Locking | Terraform | HashiCorp Developer](https://developer.hashicorp.com/terraform/language/state/locking)
- [Manage sensitive data in your configuration | Terraform | HashiCorp Developer](https://developer.hashicorp.com/terraform/language/state/sensitive-data)
- [terraform plan command reference | Terraform | HashiCorp Developer](https://developer.hashicorp.com/terraform/cli/commands/plan)
- [terraform validate command reference | Terraform | HashiCorp Developer](https://developer.hashicorp.com/terraform/cli/commands/validate)
- [depends_on meta-argument reference | Terraform | HashiCorp Developer](https://developer.hashicorp.com/terraform/language/meta-arguments/depends_on)
- [State | Terraform | HashiCorp Developer](https://developer.hashicorp.com/terraform/language/state)
- [terraform force-unlock command reference | Terraform | HashiCorp Developer](https://developer.hashicorp.com/terraform/cli/commands/force-unlock)


---

[AWS delivery services](../13-aws/delivery/README.md) · [Ansible](../15-ansible/README.md)
