# Ansible

[Home](../README.md) · [Answer strategy](../SPEAKING.md) · [Safety](../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**What makes an Ansible task idempotent?**

I want repeated runs against the same desired state to converge without unnecessary changes. I’d choose a module that understands the resource and verify the second run leaves it intact. A shell command may need explicit preconditions.

## Intermediate

P1 · Decision follow-up

**When would you use check and diff modes?**

I’d preview supported changes on a small inventory slice and suppress sensitive diffs. A preview helps review scope before I touch a production host.

## Advanced

P2 · Trade-off follow-up

**Why can a dry run be misleading?**

Some modules cannot simulate changes, and later tasks can depend on results that the simulation never created. I’d verify a disposable host using the same role and inputs.

## Scenario

P0 · Original practice incident

**A role restarts a service on every run. What next?**

I’d inspect the first task reporting changed and compare generated content between runs. I’d remove volatile template inputs and notify a handler only on a real change.

**Rollback** — I’d restore the last known-good role and configuration if a canary loses readiness.

**Result I’d verify** — I’d run twice on a test host and verify no unexpected second restart. I’d keep that convergence test in CI.

## Tricky

P1 · Challenge the assumption

**Can you fix noisy output with changed_when false everywhere?**

No. That can hide real changes and prevent required handlers from running.

## Debugging

**P** — Use check mode only after reviewing tasks that can still execute. Review the change recap and protect file diffs from leaking secrets.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X27](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_checkmode.html) · [Z20](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_handlers.html)

- [Validating tasks: check mode and diff mode — Ansible Community Documentation](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_checkmode.html)
- [Handlers: running operations on change — Ansible Community Documentation](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_handlers.html)


---

[Terraform](../14-terraform/README.md) · [GitOps and Argo CD](../16-gitops/README.md)
