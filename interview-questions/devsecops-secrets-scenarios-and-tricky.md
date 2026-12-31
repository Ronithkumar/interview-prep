# Secrets and certificates · 16 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/devsecops-secrets.md) · [Concepts](devsecops-secrets.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Credential incidents and Kubernetes sync](#topic-1) · 7 questions · [Scenarios](#sc402) / [Tricky questions](#sc501)
- [2. TLS renewal, identity and trust incidents](#topic-2) · 9 questions · [Scenarios](#sc401) / [Tricky questions](#sc504)

<a name="topic-1"></a>
## 1. Credential incidents and Kubernetes sync

**Scenarios**

<a name="sc402"></a>
### 1. A deployment fails with database authentication errors after secret rotation. What next?

**Situation and task**

Confirm timeline, affected workloads and credential version metadata.

**Action**

Check secret store rotation completion, database acceptance, application refresh and connection pools. Coordinate fresh connections and controlled rollout.

**Result to verify**

Verify new connections and successful transactions; retire old credential when safe.

**Rollback boundary**

Use prior credential only if approved, still valid and not compromised; otherwise deploy a fresh replacement.

**Follow-up — Would you print both passwords to compare?**

No. Compare versions and safe authentication results.

**Prevent recurrence**

Document consumer refresh behavior and test rotation across all workloads.

[Commands and interpretation](../cheatsheets/devsecops-secrets.md#case-sc402)

*References:* P0 · Original scenario · [Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · [rotating secrets](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html) · [secret](https://kubernetes.io/docs/concepts/configuration/secret/)

<a name="sc403"></a>
### 2. A credential is committed to Git or exposed in CI logs. What do you do?

**Situation and task**

Treat as possible compromise; notify security/incident owner.

**Action**

Revoke or rotate promptly through the approved process, assess access scope, stop further exposure and preserve necessary evidence. Remove the value from current code/log workflow and coordinate history cleanup.

**Result to verify**

Old credential rejected, new workload connection works, leak path closed.

**Rollback boundary**

Never restore a compromised secret; replace affected identities.

**Follow-up — Does deleting the commit solve exposure?**

No. Clones, caches and previous access may persist.

**Prevent recurrence**

Secret scanning, least privilege, guarded outputs and approved store.

[Commands and interpretation](../cheatsheets/devsecops-secrets.md#case-sc403)

*References:* P0 · Original scenario · [Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use)

<a name="sc404"></a>
### 3. Kubernetes Pod fails because a Secret is missing. How do you diagnose?

**Situation and task**

Confirm namespace, deployment and event timeline; avoid revealing Secret data.

**Action**

Check referenced Secret name/key through safe metadata/authorized inspection, operator target sync status and service account permissions. Restore approved source or correct reference.

**Result to verify**

Pod becomes ready and application auth succeeds without secret in logs.

**Rollback boundary**

Revert incorrect manifest if safe; avoid embedding raw credentials.

**Follow-up — Can you use a Secret from another namespace directly in a Pod reference?**

No, ordinary Pod Secret references are namespace-local.

**Prevent recurrence**

Validate secret references and external reconciliation before release.

[Commands and interpretation](../cheatsheets/devsecops-secrets.md#case-sc404)

*References:* P0 · Original scenario · [secret](https://kubernetes.io/docs/concepts/configuration/secret/) · [latest](https://external-secrets.io/latest/) · [secrets good practices](https://kubernetes.io/docs/concepts/security/secrets-good-practices/)

<a name="sc408"></a>
### 4. A secret manager becomes unavailable and application errors increase. What next?

**Situation and task**

Check reachability, permission errors, provider status and cache/credential expiry.

**Action**

Restore documented access path or provider availability. Use approved caching and retry/backoff, without bypassing expired credentials or unsafe fallback.

**Result to verify**

Successful authorized retrieval and application health, refresh resumes.

**Rollback boundary**

Revert invalid consumer changes; activate approved continuity policy.

**Follow-up — Would you force all pods to restart?**

Not blindly; that can discard valid cached sessions and amplify outage.

**Prevent recurrence**

Resilience tests for store outage and expiry; independent alerts.

[Commands and interpretation](../cheatsheets/devsecops-secrets.md#case-sc408)

*References:* P0 · Original scenario · [intro](https://docs.aws.amazon.com/secretsmanager/latest/userguide/intro.html) · [Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

**Tricky questions**

<a name="sc501"></a>
### 5. Can I prove rotation with a secret manager timestamp?

**Interview answer**

No. Each consumer has its own refresh behavior and may need a controlled rollout. A timestamp shows a change to the stored record, not that the service accepts it or that applications are using it. I’d verify a safe authentication result from every relevant consumer and confirm old access is retired according to policy.

**Follow-up — What if long-lived sessions still work?**

Test fresh connections; sessions may survive a credential change.

*References:* P1 · Documentation-based · [Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · [rotating secrets](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html) · [secret](https://kubernetes.io/docs/concepts/configuration/secret/)

<a name="sc502"></a>
### 6. Is base64 encoding a Kubernetes Secret encryption mechanism?

**Interview answer**

No. Base64 is reversible encoding without a key. Anyone with the encoded value can decode it. Kubernetes Secrets need access controls and configured encryption at rest, plus secure application handling. I’d avoid storing encoded secrets in a Git repository and use managed secret integration where appropriate.

**Follow-up — Does encryption at rest protect a user authorized to read Secrets?**

No. Authorization controls who may retrieve decrypted data.

*References:* P1 · Documentation-based · [secret](https://kubernetes.io/docs/concepts/configuration/secret/) · [secrets good practices](https://kubernetes.io/docs/concepts/security/secrets-good-practices/)

<a name="sc503"></a>
### 7. Is CI log masking enough to protect credentials?

**Interview answer**

No. Masking can reduce accidental exposure of known raw values, but modified values or other artifacts may still leak. I’d avoid logging credentials entirely, limit the scope of secret injection and use protected workloads. If a leak is suspected, rotate or revoke and investigate, not just add a masking rule afterward.

**Follow-up — Can a generated diagnostic archive expose credentials?**

Yes. Review it using approved safe procedures before sharing.

*References:* P1 · Documentation-based · [secure use](https://docs.github.com/en/actions/reference/security/secure-use) · [Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

<a name="topic-2"></a>
## 2. TLS renewal, identity and trust incidents

**Scenarios**

<a name="sc401"></a>
### 8. A renewal succeeds but clients report expiry. What next?

**Situation and task**

Confirm affected client route, hostname, termination points and current time.

**Action**

I’d inspect the served chain per termination point and compare it with the new certificate. I’d correct a stale binding or reload the affected listener safely.

**Result to verify**

Check independent client trust paths, hostname verification and expiry; alert on served certificates.

**Rollback boundary**

Restore only an unexpired trusted certificate or deploy a fresh replacement. Keep verification enabled.

**Follow-up — Should you disable verification temporarily?**

No. Restore a valid trust path.

**Prevent recurrence**

Inventory certificate bindings and monitor actual endpoint expiry.

[Commands and interpretation](../cheatsheets/devsecops-secrets.md#case-sc401)

*References:* P0 · Original scenario · [openssl s_client](https://docs.openssl.org/3.0/man1/openssl-s_client/) · [rfc9525](https://datatracker.ietf.org/doc/html/rfc9525) · [certificate](https://cert-manager.io/docs/usage/certificate/)

<a name="sc405"></a>
### 9. A browser reports hostname mismatch but certificate is not expired. What next?

**Situation and task**

Confirm actual hostname, endpoint and certificate selection.

**Action**

Inspect served SAN and SNI-aware connection, then check DNS route and listener mapping. Bind an approved certificate covering the correct identity.

**Result to verify**

Test hostname and trust chain on representative client paths.

**Rollback boundary**

Restore prior valid certificate only if it matches the service identity.

**Follow-up — Can changing DNS alone fix identity verification?**

Only if it correctly routes to an endpoint that serves the intended identity; not a bypass.

**Prevent recurrence**

Automated SAN and binding verification.

[Commands and interpretation](../cheatsheets/devsecops-secrets.md#case-sc405)

*References:* P0 · Original scenario · [rfc9525](https://datatracker.ietf.org/doc/html/rfc9525) · [openssl s_client](https://docs.openssl.org/3.0/man1/openssl-s_client/)

<a name="sc406"></a>
### 10. Some clients reject the certificate chain after a change. What next?

**Situation and task**

Compare affected client trust stores and service endpoints.

**Action**

Inspect transmitted chain and expected trust roots. Restore required intermediate or authorized trust configuration through managed process.

**Result to verify**

Verify representative clean client trust stores and hostname; no insecure bypasses.

**Rollback boundary**

Rollback to prior valid trusted chain if appropriate.

**Follow-up — Why might one browser work when another fails?**

Different trust stores, cached intermediates or endpoints.

**Prevent recurrence**

Test full chain on independent clients before rollout.

[Commands and interpretation](../cheatsheets/devsecops-secrets.md#case-sc406)

*References:* P0 · Original scenario · [openssl verify](https://docs.openssl.org/3.0/man1/openssl-verify/) · [openssl s_client](https://docs.openssl.org/3.0/man1/openssl-s_client/) · [rfc9525](https://datatracker.ietf.org/doc/html/rfc9525)

<a name="sc407"></a>
### 11. mTLS succeeds from one service but fails from another. Where do you look?

**Situation and task**

Determine whether failure is TLS negotiation or application authorization.

**Action**

Compare permitted client certificate identity, chain/expiry, server trust config and intended endpoint. Check both sides’ evidence while protecting key material.

**Result to verify**

Both authorized workloads authenticate; unauthorized workload does not gain access.

**Rollback boundary**

Restore compatible valid trust configuration via change policy.

**Follow-up — Does HTTP 403 always mean TLS failure?**

No; TLS may succeed and application authorization deny the request.

**Prevent recurrence**

Monitor mTLS certs and test identity policies.

[Commands and interpretation](../cheatsheets/devsecops-secrets.md#case-sc407)

*References:* P0 · Original scenario · [rfc9846](https://datatracker.ietf.org/doc/html/rfc9846) · [rfc9525](https://datatracker.ietf.org/doc/html/rfc9525) · [openssl s_client](https://docs.openssl.org/3.0/man1/openssl-s_client/)

<a name="sc409"></a>
### 12. Certificate renewal requests repeatedly fail. What do you check?

**Situation and task**

Inspect certificate status, issuer availability, challenge or issuance errors, expiry deadline.

**Action**

Validate issuer config, permissions and domain challenge conditions as appropriate; correct first failure and retry via approved controller workflow.

**Result to verify**

New certificate issued and served; clients verify; next renewal scheduled.

**Rollback boundary**

Keep current valid certificate while correcting; prepare approved fresh replacement if near expiry.

**Follow-up — Will a generated CSR alone renew the listener?**

No. Issuance and deployment are separate stages.

**Prevent recurrence**

Alert before expiry with sufficient lead time and monitor issuer health.

[Commands and interpretation](../cheatsheets/devsecops-secrets.md#case-sc409)

*References:* P0 · Original scenario · [certificate](https://cert-manager.io/docs/usage/certificate/) · [openssl s_client](https://docs.openssl.org/3.0/man1/openssl-s_client/) · [openssl x509](https://docs.openssl.org/3.0/man1/openssl-x509/)

**Tricky questions**

<a name="sc504"></a>
### 13. Does HTTPS guarantee you reached the correct service?

**Interview answer**

Only when appropriate identity validation succeeds and the application connects to the intended endpoint. An encrypted connection without trusted chain and hostname verification can terminate at the wrong server. I’d explicitly verify both certificate chain and expected identity, rather than using insecure modes to make a request succeed.

**Follow-up — Would you use curl -k as a fix?**

No. Correct trust and identity validation instead.

*References:* P1 · Documentation-based · [rfc9525](https://datatracker.ietf.org/doc/html/rfc9525) · [rfc9846](https://datatracker.ietf.org/doc/html/rfc9846)

<a name="sc505"></a>
### 14. Does a certificate renewed in storage automatically update every listener?

**Interview answer**

No. Some listeners reload automatically, others need a controller update or controlled restart. I’d check the binding, actual served certificate fingerprint and validity at each relevant endpoint. Monitor renewal and serving independently so stale listener state is detected before the old certificate expires.

**Follow-up — What if a load balancer uses an independent certificate manager?**

Verify that specific binding and lifecycle separately.

*References:* P1 · Documentation-based · [certificate](https://cert-manager.io/docs/usage/certificate/) · [openssl s_client](https://docs.openssl.org/3.0/man1/openssl-s_client/)

<a name="sc506"></a>
### 15. Can you use the same private key everywhere to simplify TLS management?

**Interview answer**

I would not default to reusing private keys across unrelated services. A compromise would affect all services that use the key and complicate revocation. I’d choose the appropriate key and identity scope for each workload, use controlled distribution and monitor renewal. Some managed deployments share an approved certificate across replicated termination points; that should be deliberate.

**Follow-up — Is a wildcard certificate always best?**

No; assess identity scope, trust and blast radius.

*References:* P1 · Documentation-based · [Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · [rfc9846](https://datatracker.ietf.org/doc/html/rfc9846)

<a name="sc507"></a>
### 16. Does certificate authentication itself authorize API operations?

**Interview answer**

No. TLS authentication establishes identity when correctly configured, but the application or policy layer decides whether that identity can access a resource. For mTLS, I’d map verified workload identity to its allowed actions and keep authorization least-privilege. This prevents a trusted service from automatically accessing every other service.

**Follow-up — What does a valid client certificate prove?**

Possession of its matching key and accepted identity under trust policy, not arbitrary permissions.

*References:* P1 · Documentation-based · [rfc9846](https://datatracker.ietf.org/doc/html/rfc9846) · [rfc9525](https://datatracker.ietf.org/doc/html/rfc9525)

## Labs

### Offline certificate and encoding fixture
Run from repository root with OpenSSL 3 available:

```bash
python3 tools/check_secrets_certificates.py
```

 All keys are generated solely inside a private temporary directory and deleted on exit. The self-signed example is trusted for this command only, never installed into any real trust store. No network requests, real credentials or Kubernetes/AWS operations.

```text
PASS base64 reversible
PASS trusted fixture and correct hostname
PASS wrong hostname rejected and certificate valid for next hour
PASS private temporary files removed
```

Acceptance: correct hostname validates with explicit fixture CA, wrong hostname fails, certificate is valid for one hour and synthetic base64 value round-trips. This is not a real CA rotation or live TLS handshake.

[Home](../README.md) · [Concepts](devsecops-secrets.md) · [Scenarios and tricky](devsecops-secrets-scenarios-and-tricky.md) · [Debug](../cheatsheets/devsecops-secrets.md)
