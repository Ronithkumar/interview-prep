# GitHub Actions

[Home](../README.md) · [Answer strategy](../SPEAKING.md) · [Safety](../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**How would you explain a GitHub Actions workflow?**

An event triggers a workflow containing jobs. Each job runs steps on a runner. I’d use job dependencies for order, explicit permissions for each job and protected environments for deployment.

## Intermediate

P1 · Decision follow-up

**How do you share output between jobs?**

I’d use small nonsecret job outputs for metadata and versioned artifacts for build files. I’d never assume two jobs share the same local workspace.

## Advanced

P2 · Trade-off follow-up

**How do you handle untrusted pull requests?**

I’d separate untrusted tests from privileged publishing, restrict token permissions and avoid executing proposed code in a job holding deployment credentials.

## Scenario

P0 · Original practice incident

**A deployment job is waiting indefinitely. What next?**

I’d check its dependency results, environment reviewers, protection rules and runner queue. I’d correct a stale environment reference through review.

**Rollback** — I’d restore the reviewed workflow if the change weakens approvals or targets the wrong environment.

**Result I’d verify** — I’d verify a trusted run deploys only after the intended gate and an untrusted run cannot publish.

## Tricky

P1 · Challenge the assumption

**Does a successful build give a deploy job permission?**

No. Tokens, job permissions and environment policy still apply.

## Debugging

**R** — Inspect the event, ref, job dependency graph, environment gate and runner label. A skipped job differs from a queued one.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X10](https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions) · [X58](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments) · [Y25](https://docs.github.com/en/actions/reference/security/secure-use) · [Z17](https://docs.github.com/en/actions/concepts/workflows-and-actions/workflows)

- [Workflow syntax for GitHub Actions - GitHub Docs](https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions)
- [Deployment environments - GitHub Docs](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments)
- [Secure use reference - GitHub Docs](https://docs.github.com/en/actions/reference/security/secure-use)
- [Workflows - GitHub Docs](https://docs.github.com/en/actions/concepts/workflows-and-actions/workflows)


---

[Jenkins](../08-jenkins/README.md) · [Docker](../10-docker/README.md)
