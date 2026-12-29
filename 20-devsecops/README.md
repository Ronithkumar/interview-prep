# DevSecOps

[Home](../README.md) · [Answer strategy](../SPEAKING.md) · [Safety](../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**How do you integrate security into delivery?**

I’d start with access boundaries and a threat model, review dependencies and changes, protect build identities and verify the artifact that reaches production. I’d assign owners for findings and include remediation in the release process.

## Intermediate

P1 · Decision follow-up

**How do you prioritize findings?**

I’d combine severity with exposure, affected versions, reachability and available mitigation. A critical issue in a deployed internet-facing path gets faster escalation than an unused development dependency.

## Advanced

P2 · Trade-off follow-up

**How should an exception work?**

I’d document the exact scope, evidence, owner, expiry and compensating controls. I’d make the exception narrow enough that a different finding still blocks the release.

## Scenario

P0 · Original practice incident

**A dependency gate blocks an urgent fix. What next?**

I’d verify the affected component in the shipped artifact and check for a compatible patched release. I’d use an approved, time-limited exception only if the risk owner accepts it.

**Rollback** — I’d withdraw the candidate if controls fail and retain the last verified release or an approved containment plan.

**Result I’d verify** — I’d rescan the built artifact, verify the deployed digest and track closure of any exception.

## Tricky

P1 · Challenge the assumption

**Does a clean scan prove the artifact is safe?**

No. Coverage depends on the tool, inputs, rules and available information.

## Debugging

**R** — Review component identity, version, scope, deployed digest and policy result. Never copy credentials into findings.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X33](https://csrc.nist.gov/pubs/sp/800/218/final) · [Y25](https://docs.github.com/en/actions/reference/security/secure-use) · [X34](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

- [SP 800-218, Secure Software Development Framework (SSDF) Version 1.1: Recommendations for Mitigating the Risk of Software Vulnerabilities | CSRC](https://csrc.nist.gov/pubs/sp/800/218/final)
- [Secure use reference - GitHub Docs](https://docs.github.com/en/actions/reference/security/secure-use)
- [Secrets Management - OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

- [Related round · Secrets and certificates](../20-devsecops/secrets/README.md)

---

[OpenTelemetry](../19-observability/README.md) · [Secrets and certificates](../20-devsecops/secrets/README.md)
