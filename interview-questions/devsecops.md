# DevSecOps · 28 interview questions

<!-- expanded-subject: devsecops -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/devsecops.md) · [Scenarios and tricky](devsecops-scenarios-and-tricky.md)

Learn to add security to ordinary delivery work: access boundaries, review, dependency and configuration checks, artifact integrity, prioritization and bounded recovery. The focus is defensive DevOps, not exploiting systems.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](devsecops-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/devsecops.md).
- [1. Secure delivery and testing fundamentals](#topic-1) · 12 questions · [Basic](#ds101)
- [2. Vulnerability management and policy](#topic-2) · 8 questions · [Intermediate](#ds201) / [Advanced](#ds301)
- [3. Artifact integrity and CI runtime security](#topic-3) · 8 questions · [Intermediate](#ds205) / [Advanced](#ds302)

<a name="topic-1"></a>
## 1. Secure delivery and testing fundamentals

**Basic**

<a name="basic"></a>
<a name="ds101"></a>
### 1. How do you integrate security into delivery?

**Interview answer**

I’d start with access boundaries and a threat model, review dependencies and changes, protect build identities and verify the artifact that reaches production. I’d assign owners for findings and include remediation in the release process. For example, a pull request runs code and dependency checks, the exact release image is scanned, and deployment requires approved provenance and policy results.

**Follow-up — What happens after release?**

Monitor deployed components and respond to newly disclosed risks.

*References:* P0 · Documentation-based · [final](https://csrc.nist.gov/pubs/sp/800/218/final) · [devsecops guideline](https://owasp.org/projects/devsecops-guideline) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use)

<a name="ds102"></a>
### 2. What is DevSecOps?

**Interview answer**

DevSecOps means building security into the normal delivery process rather than making it a separate final-stage activity. Developers, operations and security teams share responsibility and use automated checks alongside review. For example, an infrastructure change gets policy checks before apply, while a vulnerability discovered in a running image creates a remediation task. The goal is safer delivery with practical feedback.

**Follow-up — Does it make security teams unnecessary?**

No; they define controls and support risk decisions.

*References:* P0 · Documentation-based · [devsecops guideline](https://owasp.org/projects/devsecops-guideline) · [final](https://csrc.nist.gov/pubs/sp/800/218/final)

<a name="ds103"></a>
### 3. What is shift-left security?

**Interview answer**

Shift-left means checking for risks earlier, when remediation is generally easier. For example, scan dependency changes and infrastructure definitions during pull requests rather than after deployment. I’d still keep runtime monitoring and incident response because vulnerabilities can be discovered later and the real environment may differ from the source. Early detection complements, not replaces, production controls.

**Follow-up — Is every scan best run in a PR?**

No; runtime checks need a running, authorized test target.

*References:* P0 · Documentation-based · [devsecops guideline](https://owasp.org/projects/devsecops-guideline) · [final](https://csrc.nist.gov/pubs/sp/800/218/final)

<a name="ds104"></a>
### 4. What is threat modeling?

**Interview answer**

I’d identify the important data, entry points, components and trust boundaries, then consider how those could fail or be misused. For example, a payment service needs checks around identity, authorization, secrets, network flow and audit records. The outcome is prioritized security requirements and owners, not a speculative list of every possible threat.

**Follow-up — When should threat models change?**

With material changes to architecture, data or trust boundaries.

*References:* P0 · Documentation-based · [final](https://csrc.nist.gov/pubs/sp/800/218/final) · [devsecops guideline](https://owasp.org/projects/devsecops-guideline)

<a name="ds105"></a>
### 5. What is SAST?

**Interview answer**

Static application security testing analyzes source code or compiled representations without running the application. It can flag risky patterns early, such as unsafe handling of input. Results need developer review because static tools do not always know runtime behavior. I’d run suitable rules in CI and track confirmed findings with owners rather than treating every warning as proof of a vulnerability.

**Follow-up — Does SAST detect every runtime configuration issue?**

No; it does not exercise a live application.

*References:* P0 · Documentation-based · [devsecops guideline](https://owasp.org/projects/devsecops-guideline)

<a name="ds106"></a>
### 6. What is DAST?

**Interview answer**

Dynamic application security testing examines an application while it is running, generally through its external interfaces. I’d run approved checks against an isolated test environment with synthetic data and proper authorization. It can identify behavior that source analysis misses, but depends on reachable paths and test coverage. I would not run intrusive scans against an unapproved production service.

**Follow-up — Does DAST need access to source?**

Not necessarily; it probes a running application.

*References:* P0 · Documentation-based · [devsecops guideline](https://owasp.org/projects/devsecops-guideline)

<a name="ds107"></a>
### 7. What is SCA?

**Interview answer**

Software composition analysis inventories third-party dependencies and matches versions against known issues and sometimes license policies. It is useful for direct and transitive packages, because a vulnerable library may not be explicitly imported by the team. I’d verify the actual version in the shipped artifact, review vendor advisories and evaluate the proposed upgrade through regression tests.

**Follow-up — Is SCA the same as SAST?**

No. It mainly examines component composition instead of first-party code patterns.

*References:* P0 · Documentation-based · [devsecops guideline](https://owasp.org/projects/devsecops-guideline) · [vulnerability](https://trivy.dev/docs/latest/scanner/vulnerability/)

<a name="ds108"></a>
### 8. What is a container image vulnerability scan?

**Interview answer**

A container scan identifies supported operating system and application packages in an image and checks their versions against vulnerability data. I’d scan the built image by immutable digest, not just its Dockerfile. If a fix is needed, I rebuild from an updated dependency or base image, retest and redeploy the new digest. Scan coverage depends on supported packages and current data.

**Follow-up — Can a clean image scan guarantee safe runtime?**

No; runtime privileges, configuration and other risks need separate controls.

*References:* P0 · Documentation-based · [vulnerability](https://trivy.dev/docs/latest/scanner/vulnerability/)

<a name="ds109"></a>
### 9. What is IaC security scanning?

**Interview answer**

IaC scanning checks infrastructure definitions or supported plans for misconfigurations before resources are created. For example, it may flag a public storage policy or an overly permissive network rule. I’d review the intended architecture and policy results rather than blindly accepting every finding. Runtime drift and external changes still require independent checks.

**Follow-up — Does passing a Terraform scan prove AWS is configured safely?**

No; actual resources, permissions and drift can differ.

*References:* P0 · Documentation-based · [misconfiguration](https://trivy.dev/docs/latest/scanner/misconfiguration/) · [devsecops guideline](https://owasp.org/projects/devsecops-guideline)

<a name="ds110"></a>
### 10. What is a software bill of materials (SBOM)?

**Interview answer**

An SBOM is a structured inventory of components inside a software product, including versions and relationships where known. I’d generate it from the actual artifact, associate it with its digest and retain it with release evidence. If a new package vulnerability appears, the inventory helps locate affected releases. It is not itself a vulnerability assessment.

**Follow-up — Name common SBOM formats.**

CycloneDX and SPDX.

*References:* P0 · Documentation-based · [sbom](https://cyclonedx.org/capabilities/sbom/)

<a name="ds111"></a>
### 11. What is least privilege in a CI/CD pipeline?

**Interview answer**

Every build or deployment identity should have only the permissions needed for its task. For example, a test job can read code but not deploy to production, while a release job has narrowly scoped deployment access. I’d use short-lived credentials where supported, protect approvals and review permissions over time. This limits damage if a runner or job is compromised.

**Follow-up — Should all jobs share an admin identity?**

No; separate responsibilities and minimize privileges.

*References:* P0 · Original on a reported topic · [secure use](https://docs.github.com/en/actions/reference/security/secure-use) · [final](https://csrc.nist.gov/pubs/sp/800/218/final) · [E60](../research/INTERVIEW-EXPERIENCES.md#e60)

<a name="ds112"></a>
### 12. What is software supply-chain security?

**Interview answer**

It is protecting the path from source and third-party dependencies through build, artifact storage and deployment. For example, trusted source review, pinned dependencies, protected builds and artifact verification make unauthorized changes harder to introduce. I’d keep provenance and enforce checks at deployment, because verifying only the repository does not prove what was actually shipped.

**Follow-up — Is supply chain limited to dependencies?**

No; source, build platform, distribution and deployment are part of it.

*References:* P0 · Documentation-based · [v1.2](https://slsa.dev/spec/v1.2/) · [final](https://csrc.nist.gov/pubs/sp/800/218/final)

<a name="topic-2"></a>
## 2. Vulnerability management and policy

**Intermediate**

<a name="intermediate"></a>
<a name="ds201"></a>
### 13. How do you prioritize findings?

**Interview answer**

I’d combine severity with exposure, affected versions, reachability and available mitigation. A critical issue in a deployed internet-facing path gets faster escalation than an unused development dependency. I’d consider known exploitation and business impact, assign an owner and document the evidence. A numerical score alone is not a complete assessment of risk in our environment.

**Follow-up — What if reachability is uncertain?**

Do not assume safety; investigate and use conservative policy.

*References:* P1 · Documentation-based · [specification document](https://www.first.org/cvss/v4.0/specification-document) · [CISA_CPG_CHECKLIST_12052022.pdf](https://www.cisa.gov/sites/default/files/publications/CISA_CPG_CHECKLIST_12052022.pdf) · [When to Issue a VEX 508c.pdf](https://www.cisa.gov/sites/default/files/2023-11/When-to-Issue-a-VEX-508c.pdf)

<a name="ds202"></a>
### 14. What are CVE, CVSS and KEV?

**Interview answer**

A CVE identifies a publicly catalogued vulnerability, CVSS describes its technical severity, and CISA KEV lists vulnerabilities known to be exploited. I’d use all three as inputs, then confirm the affected package and exposure in my own system. A CVSS score is not a direct probability of exploitation and KEV absence is not proof of safety.

**Follow-up — Can the same CVE have different severity assessments?**

Yes; context and scoring assumptions can differ.

*References:* P1 · Documentation-based · [specification document](https://www.first.org/cvss/v4.0/specification-document) · [CISA_CPG_CHECKLIST_12052022.pdf](https://www.cisa.gov/sites/default/files/publications/CISA_CPG_CHECKLIST_12052022.pdf)

<a name="ds203"></a>
### 15. How do you scan direct and transitive dependencies?

**Interview answer**

I’d inspect the resolved dependency graph or lockfile and scan the built artifact. Transitive packages come through other libraries, so updating a top-level package may be necessary to obtain a fixed version. I’d use the ecosystem’s dependency resolution tooling, review compatibility and test the application before releasing. Rebuild and rescan to establish what is actually shipped.

**Follow-up — Why not only edit a lockfile manually?**

Use supported resolution and preserve integrity and reproducibility.

*References:* P1 · Documentation-based · [vulnerability](https://trivy.dev/docs/latest/scanner/vulnerability/) · [sbom](https://cyclonedx.org/capabilities/sbom/)

<a name="ds204"></a>
### 16. What is a security quality gate?

**Interview answer**

A security gate evaluates defined conditions before a change advances, such as verified provenance or disallowed vulnerability findings. I’d make its policy explicit, separate tool failures from a clean result and attach the evidence to the release. For an urgent change, a narrow approved exception may allow progress, but the gate should never silently become optional.

**Follow-up — Should a scanner outage count as a clean result?**

No. Follow the agreed fail-safe policy for critical gates.

*References:* P1 · Documentation-based · [devsecops guideline](https://owasp.org/projects/devsecops-guideline) · [final](https://csrc.nist.gov/pubs/sp/800/218/final)

<a name="ds211"></a>
### 17. What is VEX and how can it help vulnerability triage?

**Interview answer**

Vulnerability Exploitability eXchange documents a product’s status for a specific vulnerability, such as affected or not affected with supporting justification. It can prevent teams from chasing irrelevant component findings without losing accountability. I’d verify the product and version, trust the source and track uncertainty. A VEX statement does not justify ignoring every vulnerability from a supplier.

**Follow-up — When would you revisit a not-affected assessment?**

When component, configuration, knowledge or exposure changes.

*References:* P1 · Documentation-based · [When to Issue a VEX 508c.pdf](https://www.cisa.gov/sites/default/files/2023-11/When-to-Issue-a-VEX-508c.pdf) · [sbom](https://cyclonedx.org/capabilities/sbom/)

<a name="ds212"></a>
### 18. How do you make a pipeline security check reproducible?

**Interview answer**

I’d capture the exact artifact digest, policy version, scanner version, vulnerability data timestamp and result. For a failed or disputed finding this allows a reviewer to understand whether the input or rules changed. I’d also validate the scanner’s successful completion and avoid relying on a stale cached report as if it reflected current data.

**Follow-up — Does reproducibility mean vulnerabilities never change?**

No; a newly updated advisory database can correctly produce a different result.

*References:* P1 · Documentation-based · [final](https://csrc.nist.gov/pubs/sp/800/218/final) · [vulnerability](https://trivy.dev/docs/latest/scanner/vulnerability/) · [v1.2](https://slsa.dev/spec/v1.2/)

**Advanced**

<a name="advanced"></a>
<a name="ds301"></a>
### 19. How should an exception work?

**Interview answer**

I’d document the exact scope, evidence, owner, expiry and compensating controls. I’d make the exception narrow enough that a different finding still blocks the release. For example, a specific package issue may receive a time-limited approval while a compatible fix is tested. I’d track closure and automatically flag expired exceptions instead of silently suppressing findings forever.

**Follow-up — Who approves it?**

An authorized risk owner, following policy, not an engineer alone.

*References:* P1 · Documentation-based · [final](https://csrc.nist.gov/pubs/sp/800/218/final) · [devsecops guideline](https://owasp.org/projects/devsecops-guideline) · [specification document](https://www.first.org/cvss/v4.0/specification-document)

<a name="ds304"></a>
### 20. How do you handle security findings after deployment?

**Interview answer**

I’d monitor new advisories against the inventory of deployed artifacts. After confirming impact, prioritize mitigation and a tested patch, then deploy a rebuilt verified artifact and close the finding based on evidence. If exposure cannot be removed immediately, involve the risk owner and use approved containment. Old signed releases can become vulnerable as knowledge changes.

**Follow-up — Is a release-time scan sufficient for its lifetime?**

No; reassess as vulnerabilities are disclosed.

*References:* P1 · Documentation-based · [final](https://csrc.nist.gov/pubs/sp/800/218/final) · [vulnerability](https://trivy.dev/docs/latest/scanner/vulnerability/) · [sbom](https://cyclonedx.org/capabilities/sbom/)

<a name="topic-3"></a>
## 3. Artifact integrity and CI runtime security

**Intermediate**

<a name="ds205"></a>
### 21. What is artifact signing versus checksum verification?

**Interview answer**

A checksum checks whether bytes match a known digest. A signature can additionally establish that an authorized signing identity signed particular content, assuming trust is configured correctly. I’d check the exact artifact digest, trusted identity and expected issuer or key before deploying. A signature alone does not establish that the artifact has no vulnerabilities.

**Follow-up — Can a checksum from the same untrusted download prove authenticity?**

No; the expected digest needs a trusted source.

*References:* P1 · Documentation-based · [verify](https://docs.sigstore.dev/cosign/verifying/verify/) · [v1.2](https://slsa.dev/spec/v1.2/)

<a name="ds206"></a>
### 22. What is build provenance?

**Interview answer**

Provenance describes how an artifact was produced, including its source and build context. I’d associate verified provenance with the release digest and check it against the expected trusted builder and source policy. This helps detect an unexpected build path or artifact substitution. It is different from a package inventory and needs trustworthy production and verification mechanisms.

**Follow-up — Does any unsigned JSON file prove provenance?**

No. Validate the attestation and its trusted issuer.

*References:* P1 · Documentation-based · [v1.2](https://slsa.dev/spec/v1.2/)

<a name="ds207"></a>
### 23. How do you protect a CI runner from untrusted pull requests?

**Interview answer**

Treat external contributions and their build scripts as untrusted. I’d run their tests in isolated, ephemeral jobs without production secrets, use restricted tokens and separate them from privileged release jobs. I’d avoid executing changed PR code in a privileged workflow context. After review and merge, an authorized pipeline can create and verify the release artifact.

**Follow-up — What about shared self-hosted runners?**

Isolate them carefully; untrusted execution may affect later jobs.

*References:* P1 · Documentation-based · [secure use](https://docs.github.com/en/actions/reference/security/secure-use)

<a name="ds208"></a>
### 24. How do you safely use third-party GitHub Actions?

**Interview answer**

I’d review the publisher, source and permissions, pin approved actions to full commit SHAs, and keep an update/review process. Tags can be moved, so a version tag alone provides weaker immutability. I’d also use a minimal workflow token and avoid granting secrets unnecessarily. Pinning reduces substitution risk but does not make previously malicious or vulnerable code trustworthy.

**Follow-up — Does pinning remove the need for updates?**

No; review and update the trusted pinned revision.

*References:* P1 · Documentation-based · [secure use](https://docs.github.com/en/actions/reference/security/secure-use)

<a name="ds209"></a>
### 25. How do you secure the container runtime?

**Interview answer**

I’d start with an appropriate minimal image, run as a non-root user where feasible, avoid unnecessary privileged mode and capabilities, and use read-only filesystems where compatible. I’d restrict network access and workload identities according to the application’s needs. Before enforcing policy, test that health, temporary storage and required service access still work.

**Follow-up — Does a non-root user eliminate all container risks?**

No; it is one layer of defense.

*References:* P1 · Documentation-based · [misconfiguration](https://trivy.dev/docs/latest/scanner/misconfiguration/) · [devsecops guideline](https://owasp.org/projects/devsecops-guideline)

<a name="ds210"></a>
### 26. How do you handle security logging and audit evidence?

**Interview answer**

I’d capture significant authentication events, authorization failures, configuration changes, deployment approvals and artifact identities with timestamps and accountable subjects. Access to those logs should be controlled and retention follows policy. I avoid secrets and private payloads. During an incident, logs help establish scope and timeline, but a missing event is not proof that no action happened.

**Follow-up — Should access tokens appear in audit logs?**

No; log relevant metadata without credential values.

*References:* P1 · Documentation-based · [final](https://csrc.nist.gov/pubs/sp/800/218/final) · [Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

**Advanced**

<a name="ds302"></a>
### 27. What is SLSA and why use it?

**Interview answer**

SLSA provides a graduated framework for improving software supply-chain security through defined tracks and levels. I’d use it to identify which guarantees our build and source processes actually provide, then implement and verify controls accordingly. For example, provenance from a trusted protected builder provides stronger evidence than files manually assembled by a developer. I wouldn’t claim a level without checking all requirements.

**Follow-up — Is SLSA a vulnerability scanner?**

No; it addresses supply-chain integrity assurances.

*References:* P1 · Documentation-based · [v1.2](https://slsa.dev/spec/v1.2/)

<a name="ds303"></a>
### 28. How do you build a release policy around immutable artifacts?

**Interview answer**

Build the release once, scan and test that exact artifact, generate associated evidence and promote its digest through environments. I’d verify the allowed identity, provenance and gate results before production. If a new build is needed, it receives a new digest and its own checks. This avoids relying on a mutable tag or rebuilding something untested during deployment.

**Follow-up — How would you roll back?**

Use a prior authorized digest after verifying compatibility and current security policy.

*References:* P1 · Documentation-based · [verify](https://docs.sigstore.dev/cosign/verifying/verify/) · [v1.2](https://slsa.dev/spec/v1.2/) · [vulnerability](https://trivy.dev/docs/latest/scanner/vulnerability/)

## Quick revision

- [How do you integrate security into delivery?](#ds101)
- [How do you prioritize findings?](#ds201) · [How should an exception work?](#ds301)
- [What is artifact signing versus checksum verification?](#ds205) · [What is SLSA and why use it?](#ds302)

## References

Official technical references reviewed in this chapter.

- [final](https://csrc.nist.gov/pubs/sp/800/218/final)
- [secure use](https://docs.github.com/en/actions/reference/security/secure-use)
- [Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
- [devsecops guideline](https://owasp.org/projects/devsecops-guideline)
- [v1.2](https://slsa.dev/spec/v1.2/)
- [verify](https://docs.sigstore.dev/cosign/verifying/verify/)
- [vulnerability](https://trivy.dev/docs/latest/scanner/vulnerability/)
- [misconfiguration](https://trivy.dev/docs/latest/scanner/misconfiguration/)
- [sbom](https://cyclonedx.org/capabilities/sbom/)
- [specification document](https://www.first.org/cvss/v4.0/specification-document)
- [CISA_CPG_CHECKLIST_12052022.pdf](https://www.cisa.gov/sites/default/files/publications/CISA_CPG_CHECKLIST_12052022.pdf)
- [When to Issue a VEX 508c.pdf](https://www.cisa.gov/sites/default/files/2023-11/When-to-Issue-a-VEX-508c.pdf)

[Home](../README.md) · [Concepts](devsecops.md) · [Scenarios and tricky](devsecops-scenarios-and-tricky.md) · [Debug](../cheatsheets/devsecops.md)
