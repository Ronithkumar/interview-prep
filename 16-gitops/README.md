# GitOps and Argo CD

[Home](../README.md) · [Answer strategy](../SPEAKING.md) · [Safety](../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**How does GitOps work with Argo CD?**

I’d store reviewed desired state in Git. Argo CD compares rendered desired resources with live state and can reconcile differences according to policy. I’d track the revision, sync status and application health separately.

## Intermediate

P1 · Decision follow-up

**How do prune and self-heal differ?**

Prune can remove objects that disappeared from desired state. Self-heal can correct live drift. I’d enable each only after checking ownership and exclusions.

## Advanced

P2 · Trade-off follow-up

**What happens during an emergency manual change?**

Reconciliation might reverse it. I’d coordinate the exception, scope any temporary pause and record the intended durable fix in Git so the same incident does not recur.

## Scenario

P0 · Original practice incident

**A hotfix keeps disappearing. What next?**

I’d inspect application history and controller events, compare the rendered revision with live values and correct the actual source of truth.

**Rollback** — I’d revert the faulty Git change and restore any temporarily changed sync policy once recovery is safe.

**Result I’d verify** — I’d confirm the intended revision stays healthy through another reconciliation and test the affected user path.

## Tricky

P1 · Challenge the assumption

**Does Synced mean healthy?**

No. Resources may match the desired manifest while the workload is unable to serve traffic.

## Debugging

**R** — Review application revision, diff, sync history and resource health. X Review deletion candidates separately before approving any prune.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X28](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/)

- [Automated Sync Policy - Argo CD - Declarative GitOps CD for Kubernetes](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/)


---

[Ansible](../15-ansible/README.md) · [Prometheus](../17-monitoring/prometheus/README.md)
