# Secrets and certificates

[Home](../../README.md) · [Answer strategy](../../SPEAKING.md) · [Safety](../../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**How would you manage secrets and TLS certificates?**

I’d use controlled storage, restricted workload identities and an auditable rotation process. For TLS I’d also track the served identity, trust chain and expiry from the client’s viewpoint. Renewal in storage alone does not prove deployment.

## Intermediate

P1 · Decision follow-up

**When is overlapping rotation appropriate?**

For planned changes I’d allow a short transition if supported, move consumers, verify them and retire the old value. Suspected exposure requires prompt revocation and a security response.

## Advanced

P2 · Trade-off follow-up

**How would you rotate a trust anchor safely?**

I’d inventory consumers, distribute the approved new trust chain through managed channels and verify compatibility before retiring old trust, subject to the incident policy.

## Scenario

P0 · Original practice incident

**A renewal succeeds but clients report expiry. What next?**

I’d inspect the served chain per termination point and compare it with the new certificate. I’d correct a stale binding or reload the affected listener safely.

**Rollback** — I’d restore only an unexpired trusted certificate or deploy a fresh replacement. I’d keep verification enabled.

**Result I’d verify** — I’d check independent client trust paths, hostname verification and expiry, then alert on the certificate actually served.

## Tricky

P1 · Challenge the assumption

**Can I prove rotation with a secret manager timestamp?**

No. Each consumer has its own refresh behavior and may need a controlled rollout.

## Debugging

**P** — Use the TLS checks in the networking chapter. Record validity and identity, never private key material.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X34](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · [N25](https://datatracker.ietf.org/doc/html/rfc9525) · [N23](https://docs.openssl.org/3.0/man1/openssl-s_client/)

- [Secrets Management - OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
- [RFC 9525 - Service Identity in TLS](https://datatracker.ietf.org/doc/html/rfc9525)
- [openssl-s_client - OpenSSL Documentation](https://docs.openssl.org/3.0/man1/openssl-s_client/)


---

[DevSecOps](../../20-devsecops/README.md) · [SRE](../../21-sre/README.md)
