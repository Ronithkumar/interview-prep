# Secrets and certificates · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/devsecops-secrets.md) · [Scenarios](../interview-questions/devsecops-secrets-scenarios-and-tricky.md) · [Safety guide](README.md)

Use authorized endpoints, test certificates or scoped read permissions. Never copy real secret values, private keys, tokens or decoded Kubernetes Secrets into diagnostics. TLS probes send network traffic; confirm approved target. Certificate renewal, rotation and trust changes require review and verification.

## Find the symptom

- [A renewal succeeds but clients report expiry. What next?](#case-sc401)
- [A deployment fails with database authentication errors after secret rotation. What next?](#case-sc402)
- [A credential is committed to Git or exposed in CI logs. What do you do?](#case-sc403)
- [Kubernetes Pod fails because a Secret is missing. How do you diagnose?](#case-sc404)
- [A browser reports hostname mismatch but certificate is not expired. What next?](#case-sc405)
- [Some clients reject the certificate chain after a change. What next?](#case-sc406)
- [mTLS succeeds from one service but fails from another. Where do you look?](#case-sc407)
- [A secret manager becomes unavailable and application errors increase. What next?](#case-sc408)
- [Certificate renewal requests repeatedly fail. What do you check?](#case-sc409)

## Case SC401

[SC401 · A renewal succeeds but clients report expiry. What next?](../interview-questions/devsecops-secrets-scenarios-and-tricky.md#sc401)

**Scope** — Confirm affected client route, hostname, termination points and current time.

**P · Approved TLS endpoint probe**

```bash
openssl s_client -connect "${APPROVED_HOST:?set approved host}:443" \
  -servername "${APPROVED_HOST}" -verify_hostname "${APPROVED_HOST}" \
  -verify_return_error </dev/null
```

Inspect public certificate dates and chain. This contacts the approved endpoint; use the appropriate CA trust for the environment.

**Interpret** — Valid stored certificate plus expired served certificate points to binding/reload issue.

**Mitigate · C** — I’d inspect the served chain per termination point and compare it with the new certificate. I’d correct a stale binding or reload the affected listener safely.

**Rollback** — Restore only an unexpired trusted certificate or deploy a fresh replacement. Keep verification enabled.

**Verify** — Check independent client trust paths, hostname verification and expiry; alert on served certificates.

**Prevent** — Inventory certificate bindings and monitor actual endpoint expiry.

[openssl s_client](https://docs.openssl.org/3.0/man1/openssl-s_client/) · [rfc9525](https://datatracker.ietf.org/doc/html/rfc9525) · [certificate](https://cert-manager.io/docs/usage/certificate/)

## Case SC402

[SC402 · A deployment fails with database authentication errors after secret rotation. What next?](../interview-questions/devsecops-secrets-scenarios-and-tricky.md#sc402)

**Scope** — Confirm timeline, affected workloads and credential version metadata.

**R/P · Evidence and commands** — Review sanitized auth errors, rotation status and rollout timestamps.

**Interpret** — Failed new connections with old pods indicate stale injection or cache.

**Mitigate · C** — Check secret store rotation completion, database acceptance, application refresh and connection pools. Coordinate fresh connections and controlled rollout.

**Rollback** — Use prior credential only if approved, still valid and not compromised; otherwise deploy a fresh replacement.

**Verify** — Verify new connections and successful transactions; retire old credential when safe.

**Prevent** — Document consumer refresh behavior and test rotation across all workloads.

[Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · [rotating secrets](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html) · [secret](https://kubernetes.io/docs/concepts/configuration/secret/)

## Case SC403

[SC403 · A credential is committed to Git or exposed in CI logs. What do you do?](../interview-questions/devsecops-secrets-scenarios-and-tricky.md#sc403)

**Scope** — Treat as possible compromise; notify security/incident owner.

**R/P · Evidence and commands** — Review authorized timestamps and identity audit metadata without copying the value.

**Interpret** — Exposure scope informs further containment and investigation.

**Mitigate · C** — Revoke or rotate promptly through the approved process, assess access scope, stop further exposure and preserve necessary evidence. Remove the value from current code/log workflow and coordinate history cleanup.

**Rollback** — Never restore a compromised secret; replace affected identities.

**Verify** — Old credential rejected, new workload connection works, leak path closed.

**Prevent** — Secret scanning, least privilege, guarded outputs and approved store.

[Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use)

## Case SC404

[SC404 · Kubernetes Pod fails because a Secret is missing. How do you diagnose?](../interview-questions/devsecops-secrets-scenarios-and-tricky.md#sc404)

**Scope** — Confirm namespace, deployment and event timeline; avoid revealing Secret data.

**P · Approved cluster, namespace and object scope**

```bash
kubectl describe pod "${APPROVED_POD:?set pod}" -n "${APPROVED_NS:?set namespace}"
kubectl get secret "${APPROVED_SECRET_NAME:?set name}" -n "${APPROVED_NS}" -o name
```

Review sanitized events and object existence only; do not print secret values.

**Interpret** — NotFound or key error differs from external provider sync or authorization failure.

**Mitigate · C** — Check referenced Secret name/key through safe metadata/authorized inspection, operator target sync status and service account permissions. Restore approved source or correct reference.

**Rollback** — Revert incorrect manifest if safe; avoid embedding raw credentials.

**Verify** — Pod becomes ready and application auth succeeds without secret in logs.

**Prevent** — Validate secret references and external reconciliation before release.

[secret](https://kubernetes.io/docs/concepts/configuration/secret/) · [latest](https://external-secrets.io/latest/) · [secrets good practices](https://kubernetes.io/docs/concepts/security/secrets-good-practices/)

## Case SC405

[SC405 · A browser reports hostname mismatch but certificate is not expired. What next?](../interview-questions/devsecops-secrets-scenarios-and-tricky.md#sc405)

**Scope** — Confirm actual hostname, endpoint and certificate selection.

**R/P · Evidence and commands** — Use SNI and -verify_hostname with the actual hostname.

**Interpret** — Correct dates do not compensate for name mismatch.

**Mitigate · C** — Inspect served SAN and SNI-aware connection, then check DNS route and listener mapping. Bind an approved certificate covering the correct identity.

**Rollback** — Restore prior valid certificate only if it matches the service identity.

**Verify** — Test hostname and trust chain on representative client paths.

**Prevent** — Automated SAN and binding verification.

[rfc9525](https://datatracker.ietf.org/doc/html/rfc9525) · [openssl s_client](https://docs.openssl.org/3.0/man1/openssl-s_client/)

## Case SC406

[SC406 · Some clients reject the certificate chain after a change. What next?](../interview-questions/devsecops-secrets-scenarios-and-tricky.md#sc406)

**Scope** — Compare affected client trust stores and service endpoints.

**R/P · Evidence and commands** — Inspect served chain with -showcerts and validate using correct CA trust.

**Interpret** — Missing intermediate versus unknown root requires different fixes.

**Mitigate · C** — Inspect transmitted chain and expected trust roots. Restore required intermediate or authorized trust configuration through managed process.

**Rollback** — Rollback to prior valid trusted chain if appropriate.

**Verify** — Verify representative clean client trust stores and hostname; no insecure bypasses.

**Prevent** — Test full chain on independent clients before rollout.

[openssl verify](https://docs.openssl.org/3.0/man1/openssl-verify/) · [openssl s_client](https://docs.openssl.org/3.0/man1/openssl-s_client/) · [rfc9525](https://datatracker.ietf.org/doc/html/rfc9525)

## Case SC407

[SC407 · mTLS succeeds from one service but fails from another. Where do you look?](../interview-questions/devsecops-secrets-scenarios-and-tricky.md#sc407)

**Scope** — Determine whether failure is TLS negotiation or application authorization.

**R/P · Evidence and commands** — Review sanitized client and server TLS/auth logs and public cert metadata.

**Interpret** — Handshake errors differ from post-handshake access decisions.

**Mitigate · C** — Compare permitted client certificate identity, chain/expiry, server trust config and intended endpoint. Check both sides’ evidence while protecting key material.

**Rollback** — Restore compatible valid trust configuration via change policy.

**Verify** — Both authorized workloads authenticate; unauthorized workload does not gain access.

**Prevent** — Monitor mTLS certs and test identity policies.

[rfc9846](https://datatracker.ietf.org/doc/html/rfc9846) · [rfc9525](https://datatracker.ietf.org/doc/html/rfc9525) · [openssl s_client](https://docs.openssl.org/3.0/man1/openssl-s_client/)

## Case SC408

[SC408 · A secret manager becomes unavailable and application errors increase. What next?](../interview-questions/devsecops-secrets-scenarios-and-tricky.md#sc408)

**Scope** — Check reachability, permission errors, provider status and cache/credential expiry.

**R/P · Evidence and commands** — Review provider/API status, sanitized errors and cache age.

**Interpret** — Network failure, denied access and expired cached credential have different mitigation.

**Mitigate · C** — Restore documented access path or provider availability. Use approved caching and retry/backoff, without bypassing expired credentials or unsafe fallback.

**Rollback** — Revert invalid consumer changes; activate approved continuity policy.

**Verify** — Successful authorized retrieval and application health, refresh resumes.

**Prevent** — Resilience tests for store outage and expiry; independent alerts.

[intro](https://docs.aws.amazon.com/secretsmanager/latest/userguide/intro.html) · [Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

## Case SC409

[SC409 · Certificate renewal requests repeatedly fail. What do you check?](../interview-questions/devsecops-secrets-scenarios-and-tricky.md#sc409)

**Scope** — Inspect certificate status, issuer availability, challenge or issuance errors, expiry deadline.

**R/P · Evidence and commands** — Authorized cert-manager Certificate/issuer status and events; actual endpoint certificate check.

**Interpret** — Issuance success does not imply deployment success.

**Mitigate · C** — Validate issuer config, permissions and domain challenge conditions as appropriate; correct first failure and retry via approved controller workflow.

**Rollback** — Keep current valid certificate while correcting; prepare approved fresh replacement if near expiry.

**Verify** — New certificate issued and served; clients verify; next renewal scheduled.

**Prevent** — Alert before expiry with sufficient lead time and monitor issuer health.

[certificate](https://cert-manager.io/docs/usage/certificate/) · [openssl s_client](https://docs.openssl.org/3.0/man1/openssl-s_client/) · [openssl x509](https://docs.openssl.org/3.0/man1/openssl-x509/)
