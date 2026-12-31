# DevSecOps · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/devsecops.md) · [Scenarios](../interview-questions/devsecops-scenarios-and-tricky.md) · [Safety guide](README.md)

Review only authorized artifacts/configuration and approved test systems; security scans can produce network traffic, load and sensitive findings. Protect scanner output, credentials and audit records. Do not bypass required policy or run active scans on systems without explicit authorization.

## Find the symptom

- [A dependency gate blocks an urgent fix. What next?](#case-ds401)
- [An image scan flags a critical vulnerability in the base OS. What next?](#case-ds402)
- [A pull request changes a workflow to request broader permissions. What do you do?](#case-ds403)
- [Deployment rejects an artifact because signature verification failed. What next?](#case-ds404)
- [A scanner finds an exposed storage resource in an IaC change. What next?](#case-ds405)
- [A CI runner is suspected of compromise. What is your response?](#case-ds406)
- [A scanner fails to download its vulnerability database. Should deployment proceed?](#case-ds407)
- [A vulnerability is announced for a library already in production. What next?](#case-ds408)
- [A DAST report lists many findings on a test environment. How do you triage?](#case-ds409)

## Case DS401

[DS401 · A dependency gate blocks an urgent fix. What next?](../interview-questions/devsecops-scenarios-and-tricky.md#ds401)

**Scope** — Verify release urgency, affected package, artifact and risk.

**R/P · Evidence and commands** — Review scan report identity/version, digest, advisory and policy decision.

**Interpret** — Confirm whether issue is in actual release before evaluating exception.

**Mitigate · C** — I’d verify the affected component in the shipped artifact and check for a compatible patched release. I’d use an approved, time-limited exception only if the risk owner accepts it.

**Rollback** — Withdraw the candidate if controls fail; retain last verified release or approved containment.

**Verify** — Rescan the built artifact, verify deployed digest and close tracked exception.

**Prevent** — Automated expiry, ownership and dependency update tests.

[final](https://csrc.nist.gov/pubs/sp/800/218/final) · [vulnerability](https://trivy.dev/docs/latest/scanner/vulnerability/) · [specification document](https://www.first.org/cvss/v4.0/specification-document)

## Case DS402

[DS402 · An image scan flags a critical vulnerability in the base OS. What next?](../interview-questions/devsecops-scenarios-and-tricky.md#ds402)

**Scope** — Confirm package, version, image digest, deployed scope and exploit evidence.

**R/P · Evidence and commands** — Review scanner package details, vendor advisory, actual deployed digest.

**Interpret** — A distro backport may affect matching; vendor evidence matters.

**Mitigate · C** — Review vendor fix, rebuild from patched compatible base, regression test and rescan. If not fixable, notify risk owner and consider approved containment.

**Rollback** — Return to a compatible authorized digest only if security risk acceptable.

**Verify** — Fixed package or verified approved mitigation; running digest matches evidence.

**Prevent** — Track base image updates and continuous scanning.

[vulnerability](https://trivy.dev/docs/latest/scanner/vulnerability/) · [specification document](https://www.first.org/cvss/v4.0/specification-document) · [CISA_CPG_CHECKLIST_12052022.pdf](https://www.cisa.gov/sites/default/files/publications/CISA_CPG_CHECKLIST_12052022.pdf)

## Case DS403

[DS403 · A pull request changes a workflow to request broader permissions. What do you do?](../interview-questions/devsecops-scenarios-and-tricky.md#ds403)

**Scope** — Check change author, privileges, event trigger and reason.

**R/P · Evidence and commands** — Review Git diff and effective permissions without executing untrusted workflow.

**Interpret** — Broadening token scope raises blast radius.

**Mitigate · C** — Restrict permissions to required operation, isolate untrusted execution and require authorized review. Do not expose secrets to PR jobs.

**Rollback** — Reject unauthorized change; restore protected workflow from reviewed revision.

**Verify** — Test with low-privilege identity and confirm production deployment still requires approval.

**Prevent** — Protect workflow paths and audit token scopes.

[secure use](https://docs.github.com/en/actions/reference/security/secure-use)

## Case DS404

[DS404 · Deployment rejects an artifact because signature verification failed. What next?](../interview-questions/devsecops-scenarios-and-tricky.md#ds404)

**Scope** — Confirm exact digest, expected signer, issuer/key and verification policy.

**R/P · Evidence and commands** — Inspect digest and verifier output under configured trusted policy.

**Interpret** — Digest mismatch, identity mismatch and missing signature have different causes.

**Mitigate · C** — Check whether evidence refers to a different build, trust configuration changed, or artifact is missing signature. Obtain a new verified build if necessary.

**Rollback** — Retain previous permitted digest; never disable verification globally.

**Verify** — Trusted signature and provenance validate for exact candidate digest.

**Prevent** — Automate verification before promotion and audit signer changes.

[verify](https://docs.sigstore.dev/cosign/verifying/verify/) · [v1.2](https://slsa.dev/spec/v1.2/)

## Case DS405

[DS405 · A scanner finds an exposed storage resource in an IaC change. What next?](../interview-questions/devsecops-scenarios-and-tricky.md#ds405)

**Scope** — Determine intended exposure, data classification and actual plan.

**R/P · Evidence and commands** — Compare IaC definition, planned changes and policy result.

**Interpret** — Public exposure findings need intended access and data sensitivity evidence.

**Mitigate · C** — Review access policy and architecture. Restrict unintended public access, test intended service access and rerun configuration scan.

**Rollback** — Reject unapproved risky plan; use last known secure config.

**Verify** — Policy passes and authorized service works without unintended access.

**Prevent** — Default private configuration and peer review.

[misconfiguration](https://trivy.dev/docs/latest/scanner/misconfiguration/) · [final](https://csrc.nist.gov/pubs/sp/800/218/final)

## Case DS406

[DS406 · A CI runner is suspected of compromise. What is your response?](../interview-questions/devsecops-scenarios-and-tricky.md#ds406)

**Scope** — Escalate to incident owner; identify affected runner, jobs, credentials and artifacts.

**R/P · Evidence and commands** — Review authorized job/audit metadata without copying token values.

**Interpret** — Jobs and identities used during exposure define investigation scope.

**Mitigate · C** — Isolate runner through approved incident procedure, preserve relevant evidence, revoke scoped credentials, investigate and rebuild affected artifacts on trusted infrastructure.

**Rollback** — Suspend suspect deployments; restore verified safe release where compatible.

**Verify** — Fresh trusted runner, credentials revoked/rotated, artifact verification and incident review complete.

**Prevent** — Ephemeral isolated runners, least privilege and provenance.

[final](https://csrc.nist.gov/pubs/sp/800/218/final) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use) · [v1.2](https://slsa.dev/spec/v1.2/)

## Case DS407

[DS407 · A scanner fails to download its vulnerability database. Should deployment proceed?](../interview-questions/devsecops-scenarios-and-tricky.md#ds407)

**Scope** — Check tool exit, database timestamp, network and release gate policy.

**R/P · Evidence and commands** — Read exit status and sanitized scanner logs.

**Interpret** — Tool error means no trustworthy assessment was completed.

**Mitigate · C** — Distinguish infrastructure error from no findings; restore scanner access or approved alternative and rerun.

**Rollback** — Keep previously verified release or request narrow authorized decision if emergency.

**Verify** — Fresh scan completes for same digest and policy result recorded.

**Prevent** — Monitor scanner health and database freshness.

[vulnerability](https://trivy.dev/docs/latest/scanner/vulnerability/) · [final](https://csrc.nist.gov/pubs/sp/800/218/final)

## Case DS408

[DS408 · A vulnerability is announced for a library already in production. What next?](../interview-questions/devsecops-scenarios-and-tricky.md#ds408)

**Scope** — Identify advisory, affected versions and production scope.

**R/P · Evidence and commands** — Compare SBOM, vendor advisory and runtime artifact inventory.

**Interpret** — Exact package/version and deployment status drive scope.

**Mitigate · C** — Match inventory to deployed digest; validate exposure and vendor guidance, prioritize remediation, apply approved containment if patch delayed.

**Rollback** — Rollback only to verified nonaffected compatible artifact.

**Verify** — Rebuild, rescan, verify deployment and review residual exposure.

**Prevent** — Maintain digest-linked inventory and advisory monitoring.

[sbom](https://cyclonedx.org/capabilities/sbom/) · [When to Issue a VEX 508c.pdf](https://www.cisa.gov/sites/default/files/2023-11/When-to-Issue-a-VEX-508c.pdf) · [CISA_CPG_CHECKLIST_12052022.pdf](https://www.cisa.gov/sites/default/files/publications/CISA_CPG_CHECKLIST_12052022.pdf) · [final](https://csrc.nist.gov/pubs/sp/800/218/final)

## Case DS409

[DS409 · A DAST report lists many findings on a test environment. How do you triage?](../interview-questions/devsecops-scenarios-and-tricky.md#ds409)

**Scope** — Confirm authorized target, test scope, evidence and environment parity.

**R/P · Evidence and commands** — Review sanitized report, app version and test coverage.

**Interpret** — A finding requires validation; absence is not proof of safety.

**Mitigate · C** — Group duplicates, validate findings safely with owner-approved checks, prioritize by risk and assign fixes.

**Rollback** — Revert test-only config changes if they distort results.

**Verify** — Remediation passes authorized regression test, no real user data exposed.

**Prevent** — Use representative isolated test environments and tracked findings.

[devsecops guideline](https://owasp.org/projects/devsecops-guideline) · [specification document](https://www.first.org/cvss/v4.0/specification-document)
