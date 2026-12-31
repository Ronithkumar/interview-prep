# DevSecOps · 17 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/devsecops.md) · [Concepts](devsecops.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Vulnerability and policy incidents](#topic-1) · 11 questions · [Scenarios](#ds401) / [Tricky questions](#ds501)
- [2. Supply-chain incident and controls](#topic-2) · 6 questions · [Scenarios](#ds403) / [Tricky questions](#ds502)

<a name="topic-1"></a>
## 1. Vulnerability and policy incidents

**Scenarios**

<a name="ds401"></a>
### 1. A dependency gate blocks an urgent fix. What next?

**Situation and task**

Verify release urgency, affected package, artifact and risk.

**Action**

I’d verify the affected component in the shipped artifact and check for a compatible patched release. I’d use an approved, time-limited exception only if the risk owner accepts it.

**Result to verify**

Rescan the built artifact, verify deployed digest and close tracked exception.

**Rollback boundary**

Withdraw the candidate if controls fail; retain last verified release or approved containment.

**Follow-up — Can you bypass the gate yourself?**

No; approved risk acceptance only.

**Prevent recurrence**

Automated expiry, ownership and dependency update tests.

[Commands and interpretation](../cheatsheets/devsecops.md#case-ds401)

*References:* P0 · Original scenario · [final](https://csrc.nist.gov/pubs/sp/800/218/final) · [vulnerability](https://trivy.dev/docs/latest/scanner/vulnerability/) · [specification document](https://www.first.org/cvss/v4.0/specification-document)

<a name="ds402"></a>
### 2. An image scan flags a critical vulnerability in the base OS. What next?

**Situation and task**

Confirm package, version, image digest, deployed scope and exploit evidence.

**Action**

Review vendor fix, rebuild from patched compatible base, regression test and rescan. If not fixable, notify risk owner and consider approved containment.

**Result to verify**

Fixed package or verified approved mitigation; running digest matches evidence.

**Rollback boundary**

Return to a compatible authorized digest only if security risk acceptable.

**Follow-up — Would you merely remove the CVE from the report?**

No. Fix or document scoped verified exception.

**Prevent recurrence**

Track base image updates and continuous scanning.

[Commands and interpretation](../cheatsheets/devsecops.md#case-ds402)

*References:* P0 · Original scenario · [vulnerability](https://trivy.dev/docs/latest/scanner/vulnerability/) · [specification document](https://www.first.org/cvss/v4.0/specification-document) · [CISA_CPG_CHECKLIST_12052022.pdf](https://www.cisa.gov/sites/default/files/publications/CISA_CPG_CHECKLIST_12052022.pdf)

<a name="ds405"></a>
### 3. A scanner finds an exposed storage resource in an IaC change. What next?

**Situation and task**

Determine intended exposure, data classification and actual plan.

**Action**

Review access policy and architecture. Restrict unintended public access, test intended service access and rerun configuration scan.

**Result to verify**

Policy passes and authorized service works without unintended access.

**Rollback boundary**

Reject unapproved risky plan; use last known secure config.

**Follow-up — Should every public resource be private?**

Some are intentionally public; document and approve the boundary.

**Prevent recurrence**

Default private configuration and peer review.

[Commands and interpretation](../cheatsheets/devsecops.md#case-ds405)

*References:* P0 · Original scenario · [misconfiguration](https://trivy.dev/docs/latest/scanner/misconfiguration/) · [final](https://csrc.nist.gov/pubs/sp/800/218/final)

<a name="ds407"></a>
### 4. A scanner fails to download its vulnerability database. Should deployment proceed?

**Situation and task**

Check tool exit, database timestamp, network and release gate policy.

**Action**

Distinguish infrastructure error from no findings; restore scanner access or approved alternative and rerun.

**Result to verify**

Fresh scan completes for same digest and policy result recorded.

**Rollback boundary**

Keep previously verified release or request narrow authorized decision if emergency.

**Follow-up — Can an empty report be a pass?**

No; confirm valid successful scan and policy evaluation.

**Prevent recurrence**

Monitor scanner health and database freshness.

[Commands and interpretation](../cheatsheets/devsecops.md#case-ds407)

*References:* P0 · Original scenario · [vulnerability](https://trivy.dev/docs/latest/scanner/vulnerability/) · [final](https://csrc.nist.gov/pubs/sp/800/218/final)

<a name="ds408"></a>
### 5. A vulnerability is announced for a library already in production. What next?

**Situation and task**

Identify advisory, affected versions and production scope.

**Action**

Match inventory to deployed digest; validate exposure and vendor guidance, prioritize remediation, apply approved containment if patch delayed.

**Result to verify**

Rebuild, rescan, verify deployment and review residual exposure.

**Rollback boundary**

Rollback only to verified nonaffected compatible artifact.

**Follow-up — Should every image be rebuilt immediately?**

Prioritize confirmed exposure; follow emergency policy where warranted.

**Prevent recurrence**

Maintain digest-linked inventory and advisory monitoring.

[Commands and interpretation](../cheatsheets/devsecops.md#case-ds408)

*References:* P0 · Original scenario · [sbom](https://cyclonedx.org/capabilities/sbom/) · [When to Issue a VEX 508c.pdf](https://www.cisa.gov/sites/default/files/2023-11/When-to-Issue-a-VEX-508c.pdf) · [CISA_CPG_CHECKLIST_12052022.pdf](https://www.cisa.gov/sites/default/files/publications/CISA_CPG_CHECKLIST_12052022.pdf) · [final](https://csrc.nist.gov/pubs/sp/800/218/final)

<a name="ds409"></a>
### 6. A DAST report lists many findings on a test environment. How do you triage?

**Situation and task**

Confirm authorized target, test scope, evidence and environment parity.

**Action**

Group duplicates, validate findings safely with owner-approved checks, prioritize by risk and assign fixes.

**Result to verify**

Remediation passes authorized regression test, no real user data exposed.

**Rollback boundary**

Revert test-only config changes if they distort results.

**Follow-up — Would you run the same intrusive checks against production?**

Only with explicit authorization and controlled safety scope.

**Prevent recurrence**

Use representative isolated test environments and tracked findings.

[Commands and interpretation](../cheatsheets/devsecops.md#case-ds409)

*References:* P0 · Original scenario · [devsecops guideline](https://owasp.org/projects/devsecops-guideline) · [specification document](https://www.first.org/cvss/v4.0/specification-document)

**Tricky questions**

<a name="ds501"></a>
### 7. Does a clean scan prove the artifact is safe?

**Interview answer**

No. Coverage depends on the tool, inputs, rules and available information. A scan might miss unsupported packages, logic errors or newly disclosed issues. I’d treat clean results as one piece of release evidence alongside review, test, provenance and runtime monitoring. Security is an ongoing process rather than a one-time green check.

**Follow-up — What would you show as evidence?**

Exact digest, scanner and policy metadata, and relevant test results.

*References:* P1 · Documentation-based · [final](https://csrc.nist.gov/pubs/sp/800/218/final) · [devsecops guideline](https://owasp.org/projects/devsecops-guideline) · [vulnerability](https://trivy.dev/docs/latest/scanner/vulnerability/)

<a name="ds503"></a>
### 8. Can you ignore a critical CVE if the dependency is transitive?

**Interview answer**

No. Whether a dependency is direct or transitive does not establish risk. I’d verify that the component is present in the release, determine whether the affected behavior is reachable and check vendor guidance. If remediation requires upgrading a parent package, test that upgrade and regenerate the resolved dependencies.

**Follow-up — Can absence from package.json prove absence?**

No; inspect lockfile, resolved tree and actual artifact.

*References:* P1 · Documentation-based · [vulnerability](https://trivy.dev/docs/latest/scanner/vulnerability/) · [specification document](https://www.first.org/cvss/v4.0/specification-document)

<a name="ds505"></a>
### 9. Should all high severity scanner findings automatically block every build?

**Interview answer**

I’d use policy based on the type of build and risk, with an explicit workflow for new and existing findings. Critical gates should prevent unsafe releases, but developers also need actionable feedback in early builds. I’d avoid hiding failures and use documented narrow exceptions only through authorized owners.

**Follow-up — What about an expired exception?**

It must be reassessed; it should not silently remain valid.

*References:* P1 · Documentation-based · [specification document](https://www.first.org/cvss/v4.0/specification-document) · [final](https://csrc.nist.gov/pubs/sp/800/218/final)

<a name="ds507"></a>
### 10. Does a successful IaC scan prove no configuration drift exists?

**Interview answer**

No. Scanning evaluates a specific definition or provided plan, while drift concerns actual infrastructure. I’d compare authorized live configuration with the intended state using approved read-only tools, review exceptions and keep runtime monitoring. A change made outside the pipeline may not appear in the previous scan.

**Follow-up — Should you automatically apply the old plan to remove drift?**

No; understand scope and review a fresh plan first.

*References:* P1 · Documentation-based · [misconfiguration](https://trivy.dev/docs/latest/scanner/misconfiguration/) · [final](https://csrc.nist.gov/pubs/sp/800/218/final)

<a name="ds508"></a>
### 11. Does an SBOM prove that a CVE is exploitable?

**Interview answer**

No. An inventory identifies components and versions, but exploitability depends on affected behavior, configuration and exposure. I’d compare vendor advisories and applicable VEX evidence, confirm the actual deployed artifact and document uncertainty. Do not use the inventory alone as a final risk decision.

**Follow-up — Is a missing package in an incomplete SBOM proof?**

No. Validate inventory completeness and scope.

*References:* P1 · Documentation-based · [sbom](https://cyclonedx.org/capabilities/sbom/) · [When to Issue a VEX 508c.pdf](https://www.cisa.gov/sites/default/files/2023-11/When-to-Issue-a-VEX-508c.pdf) · [specification document](https://www.first.org/cvss/v4.0/specification-document)

<a name="topic-2"></a>
## 2. Supply-chain incident and controls

**Scenarios**

<a name="ds403"></a>
### 12. A pull request changes a workflow to request broader permissions. What do you do?

**Situation and task**

Check change author, privileges, event trigger and reason.

**Action**

Restrict permissions to required operation, isolate untrusted execution and require authorized review. Do not expose secrets to PR jobs.

**Result to verify**

Test with low-privilege identity and confirm production deployment still requires approval.

**Rollback boundary**

Reject unauthorized change; restore protected workflow from reviewed revision.

**Follow-up — Is a passing CI job enough approval?**

No. Workflow authority must be reviewed separately.

**Prevent recurrence**

Protect workflow paths and audit token scopes.

[Commands and interpretation](../cheatsheets/devsecops.md#case-ds403)

*References:* P0 · Original scenario · [secure use](https://docs.github.com/en/actions/reference/security/secure-use)

<a name="ds404"></a>
### 13. Deployment rejects an artifact because signature verification failed. What next?

**Situation and task**

Confirm exact digest, expected signer, issuer/key and verification policy.

**Action**

Check whether evidence refers to a different build, trust configuration changed, or artifact is missing signature. Obtain a new verified build if necessary.

**Result to verify**

Trusted signature and provenance validate for exact candidate digest.

**Rollback boundary**

Retain previous permitted digest; never disable verification globally.

**Follow-up — Does a matching tag prove artifact identity?**

No; tags may be mutable.

**Prevent recurrence**

Automate verification before promotion and audit signer changes.

[Commands and interpretation](../cheatsheets/devsecops.md#case-ds404)

*References:* P0 · Original scenario · [verify](https://docs.sigstore.dev/cosign/verifying/verify/) · [v1.2](https://slsa.dev/spec/v1.2/)

<a name="ds406"></a>
### 14. A CI runner is suspected of compromise. What is your response?

**Situation and task**

Escalate to incident owner; identify affected runner, jobs, credentials and artifacts.

**Action**

Isolate runner through approved incident procedure, preserve relevant evidence, revoke scoped credentials, investigate and rebuild affected artifacts on trusted infrastructure.

**Result to verify**

Fresh trusted runner, credentials revoked/rotated, artifact verification and incident review complete.

**Rollback boundary**

Suspend suspect deployments; restore verified safe release where compatible.

**Follow-up — Would you immediately wipe the runner?**

No; preserve evidence and follow incident process.

**Prevent recurrence**

Ephemeral isolated runners, least privilege and provenance.

[Commands and interpretation](../cheatsheets/devsecops.md#case-ds406)

*References:* P0 · Original scenario · [final](https://csrc.nist.gov/pubs/sp/800/218/final) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use) · [v1.2](https://slsa.dev/spec/v1.2/)

**Tricky questions**

<a name="ds502"></a>
### 15. Does a signed image mean it is free of vulnerabilities?

**Interview answer**

No. Signing verifies integrity and authorized identity under a trust policy, not the safety of software behavior. A trusted builder could still package a vulnerable dependency. I’d require digest-specific scanning and provenance checks as separate controls, plus ongoing advisory monitoring after deployment.

**Follow-up — Can a valid signature still be rejected?**

Yes, if signer identity or policy requirements are not acceptable.

*References:* P1 · Documentation-based · [verify](https://docs.sigstore.dev/cosign/verifying/verify/) · [v1.2](https://slsa.dev/spec/v1.2/) · [vulnerability](https://trivy.dev/docs/latest/scanner/vulnerability/)

<a name="ds504"></a>
### 16. Does a private repository make CI secrets safe?

**Interview answer**

No. Private repositories restrict visibility but compromised users, workflows, actions and runners can still expose credentials. I’d use least privilege, restricted jobs and short-lived identities, and avoid exposing secrets in output. Access review and audit evidence matter even for a private project.

**Follow-up — Is automatic masking a guarantee?**

No; transformed values and other outputs can evade masking.

*References:* P1 · Documentation-based · [secure use](https://docs.github.com/en/actions/reference/security/secure-use) · [Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

<a name="ds506"></a>
### 17. Can a development dependency never affect production?

**Interview answer**

No. Development packages may execute during builds, compromise generated artifacts or be bundled unexpectedly. I’d examine the build environment and actual shipped content rather than assume a development label proves safety. Their runtime exposure may differ, but build-chain risk still needs assessment.

**Follow-up — How would you confirm it is not shipped?**

Inspect the actual artifact inventory and build process.

*References:* P1 · Documentation-based · [vulnerability](https://trivy.dev/docs/latest/scanner/vulnerability/) · [v1.2](https://slsa.dev/spec/v1.2/)

## Labs

### Offline release-policy and evidence checks
Run from the repository root:

```bash
python3 tools/check_devsecops_policy.py
```

 Synthetic example only, not a real security scanner or cryptographic signature verifier; no network or infrastructure access.

```text
PASS exact artifact digest mismatch detected
PASS exception scope and expiry
PASS failed scan, wrong digest, blocked finding cannot pass
PASS synthetic inventory match
```

Try adding an unrelated finding, expired exception and mismatched digest. Acceptance: each blocks release.

[Home](../README.md) · [Concepts](devsecops.md) · [Scenarios and tricky](devsecops-scenarios-and-tricky.md) · [Debug](../cheatsheets/devsecops.md)
