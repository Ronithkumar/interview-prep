# Secrets and certificates · 29 interview questions

<!-- expanded-subject: devsecops-secrets -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/devsecops-secrets.md) · [Scenarios and tricky](devsecops-secrets-scenarios-and-tricky.md)

Learn secret references and access scope, credential rotation, encryption and certificate trust. Then practice TLS diagnosis and safe operations without exposing actual credentials.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](devsecops-secrets-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/devsecops-secrets.md).
- [1. Credential lifecycle and secure stores](#topic-1) · 17 questions · [Basic](#sc101) / [Intermediate](#sc201) / [Advanced](#sc302)
- [2. TLS identity, trust and certificate lifecycle](#topic-2) · 12 questions · [Basic](#sc109) / [Intermediate](#sc208) / [Advanced](#sc301)

<a name="topic-1"></a>
## 1. Credential lifecycle and secure stores

**Basic**

<a name="basic"></a>
<a name="sc101"></a>
### 1. How would you manage secrets and TLS certificates?

**Interview answer**

I’d use controlled storage, restricted workload identities and an auditable rotation process. For TLS I’d also track the served identity, trust chain and expiry from the client’s viewpoint. Renewal in storage alone does not prove deployment. For example, after rotating a database credential I’d verify new connections, and after certificate renewal I’d check the certificate served by the actual listener.

**Follow-up — Where should secret values appear in deployment logs?**

Nowhere; record version identifiers and safe metadata instead.

*References:* P0 · Documentation-based · [Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · [rfc9525](https://datatracker.ietf.org/doc/html/rfc9525) · [certificate](https://cert-manager.io/docs/usage/certificate/)

<a name="sc102"></a>
### 2. What is a secret, and how is it different from configuration?

**Interview answer**

A secret is information that grants access or must remain confidential, such as a database password, API token or private key. Configuration tells an application how to behave, like a timeout or environment name. I’d separate the two so ordinary settings can be reviewed without revealing credentials. Secret references can be in source control, but actual values belong in protected storage.

**Follow-up — Can an endpoint URL be sensitive?**

Yes, depending on its contents and exposure; avoid embedding tokens.

*References:* P0 · Documentation-based · [Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · [secret](https://kubernetes.io/docs/concepts/configuration/secret/)

<a name="sc103"></a>
### 3. What is the lifecycle of a credential?

**Interview answer**

I’d create a credential with minimal permissions, store and distribute it securely, track ownership, rotate it before the planned expiry and revoke it when no longer needed or suspected exposed. Consumers need a documented refresh method. I’d distinguish updating the stored value from updating the service that actually accepts it, and verify the new credential works before ending planned transitions.

**Follow-up — What if credential ownership is unclear?**

Identify its consumers and authorized owner before planned changes; escalate suspected exposure promptly.

*References:* P0 · Documentation-based · [Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · [rotating secrets](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html)

<a name="sc104"></a>
### 4. What is a short-lived credential?

**Interview answer**

A short-lived credential expires automatically after a limited session. For example, a workload identity can obtain temporary cloud access rather than embedding a long-lived key in a CI job. I’d restrict its scope and ensure refresh before expiry. It reduces how long leaked credentials remain usable, but still needs secure transport and careful permissions.

**Follow-up — Does expiry replace revocation or containment?**

No; active exposure may require immediate mitigation depending on the service.

*References:* P0 · Documentation-based · [Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use)

<a name="sc105"></a>
### 5. What is AWS Secrets Manager?

**Interview answer**

AWS Secrets Manager stores and retrieves sensitive values and supports managed or configured rotation for supported secret types. I’d authenticate a workload with an IAM role and allow access only to the required secret. For a database password, both the corresponding database credential and consumers must be updated. I wouldn’t hardcode the value just because the application can read it through an API.

**Follow-up — Does all rotation use Lambda?**

No; AWS supports managed rotation and other modes depending on secret type.

*References:* P0 · Documentation-based · [intro](https://docs.aws.amazon.com/secretsmanager/latest/userguide/intro.html) · [rotating secrets](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html)

<a name="sc106"></a>
### 6. What is SSM Parameter Store, and how does it compare with Secrets Manager?

**Interview answer**

Parameter Store organizes named application configuration, including String, StringList and encrypted SecureString values. Secrets Manager is designed around managing secret lifecycles and supported rotation workflows. I’d consider which features, integrations, access controls and cost fit the data. For example, service region settings might be parameters while a frequently rotated database password could use Secrets Manager.

**Follow-up — Can SecureString store secrets?**

Yes, with KMS protection and appropriate permissions; lifecycle requirements still matter.

*References:* P0 · Documentation-based · [systems manager parameter store](https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-parameter-store.html) · [intro](https://docs.aws.amazon.com/secretsmanager/latest/userguide/intro.html)

<a name="sc107"></a>
### 7. What is a Kubernetes Secret?

**Interview answer**

A Kubernetes Secret is an API object intended for sensitive values used by workloads. Pods can receive selected values as environment variables or mounted files. The data field uses base64 encoding, which is not encryption. I’d restrict RBAC and workload permissions, enable appropriate encryption at rest and avoid committing plaintext or base64 credentials to Git.

**Follow-up — Does Kubernetes encrypt Secret content at rest by default?**

Do not assume it; verify the cluster configuration.

*References:* P0 · Documentation-based · [secret](https://kubernetes.io/docs/concepts/configuration/secret/) · [secrets good practices](https://kubernetes.io/docs/concepts/security/secrets-good-practices/)

<a name="sc108"></a>
### 8. What is an external secret manager integration?

**Interview answer**

A managed secret platform stores values outside application source control. An operator can retrieve approved values using its workload identity and synchronize selected data into Kubernetes Secrets, or other integrations can mount or retrieve values directly. I’d check the access scope and refresh policy. External storage does not automatically remove the need to secure any copies inside the cluster.

**Follow-up — Why monitor reconciliation status?**

A failed sync can leave workloads with stale or missing values.

*References:* P0 · Documentation-based · [latest](https://external-secrets.io/latest/) · [secrets good practices](https://kubernetes.io/docs/concepts/security/secrets-good-practices/)

**Intermediate**

<a name="intermediate"></a>
<a name="sc201"></a>
### 9. When is overlapping rotation appropriate?

**Interview answer**

For planned changes I’d allow a short transition if supported, move consumers, verify them and retire the old value. Suspected exposure requires prompt revocation and a security response. Some services cannot support simultaneous credentials, so I’d plan an approved coordinated cutover instead. I would not preserve a compromised credential simply to avoid an application restart.

**Follow-up — What marks completion?**

All relevant consumers work with the new credential and old access is retired.

*References:* P1 · Documentation-based · [Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · [rotating secrets](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html)

<a name="sc202"></a>
### 10. How do you inject secrets into a CI/CD job safely?

**Interview answer**

I’d put confidential values in the supported secret store and expose them only to the jobs and environment that require them. For cloud access, I’d prefer a short-lived identity where supported. I avoid echoing values or passing them as visible command-line arguments. I’d separate untrusted build jobs from privileged deployment jobs and verify reduced permissions.

**Follow-up — Does log masking always prevent leaks?**

No. Transformed values, artifacts and other outputs can expose them.

*References:* P1 · Documentation-based · [secure use](https://docs.github.com/en/actions/reference/security/secure-use) · [Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

<a name="sc203"></a>
### 11. How should a workload read Kubernetes Secret updates?

**Interview answer**

Environment variables are normally set when a container starts, so existing processes do not automatically get updated values. Mounted Secret volumes can receive eventually consistent updates, except constructs like subPath mounts. The application may also cache the file itself. I’d design a refresh or controlled rollout for each consumer, then test actual authentication using the updated value.

**Follow-up — Does a Secret resourceVersion prove app refresh?**

No; it proves only a change to the resource.

*References:* P1 · Documentation-based · [secret](https://kubernetes.io/docs/concepts/configuration/secret/)

<a name="sc204"></a>
### 12. How does a Kubernetes external secret operator refresh credentials?

**Interview answer**

The operator reconciles declared references by reading authorized values from an external provider and updating the target Secret according to the configured refresh policy. I’d verify the provider identity, mapping, target namespace and reconciliation status. Then I’d make sure the workload reloads or is rolled out to use the new value. Each layer can fail independently.

**Follow-up — What if provider version changes but target stays old?**

Check operator events, refresh policy and permission to update the target.

*References:* P1 · Documentation-based · [latest](https://external-secrets.io/latest/) · [secret](https://kubernetes.io/docs/concepts/configuration/secret/)

<a name="sc205"></a>
### 13. How do you restrict Kubernetes Secret access?

**Interview answer**

I’d restrict who can read or list Secrets and who can create workloads able to mount them in the namespace. I’d make service accounts specific to workload needs, configure encryption at rest and avoid broad roles. An identity able to create pods in a namespace may have indirect access to its Secrets, so defending only the Secret API is not sufficient.

**Follow-up — Is a namespace alone a security boundary?**

Not automatically; enforce authorization and workload isolation.

*References:* P1 · Documentation-based · [secrets good practices](https://kubernetes.io/docs/concepts/security/secrets-good-practices/) · [secret](https://kubernetes.io/docs/concepts/configuration/secret/)

<a name="sc206"></a>
### 14. How do you troubleshoot AWS Secrets Manager access denied?

**Interview answer**

I’d identify the workload principal, target secret ARN and region using safe metadata. Then I’d review the IAM identity and resource policies, relevant organization restrictions and KMS authorization if a customer-managed key is involved. I’d fix the narrow missing permission after approval rather than granting administrator access. Successful secret retrieval should be tested without printing the returned value.

**Follow-up — Would you copy the value into an environment variable as a workaround?**

Not without approved secure design; fix the authorization path.

*References:* P1 · Documentation-based · [intro](https://docs.aws.amazon.com/secretsmanager/latest/userguide/intro.html) · [Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

<a name="sc207"></a>
### 15. How do you monitor secrets without exposing their contents?

**Interview answer**

I’d record ownership, identifier, version, rotation status, expiry or age, and relevant access audit events. A synthetic health check can exercise the consuming service without emitting the secret. I’d alert on rotation failures, unauthorized access and stale consumers. I avoid returning raw values in diagnostics, logs or screenshots because those become additional exposure paths.

**Follow-up — Should secret fingerprints always be logged?**

Avoid them unless explicitly approved and safe for the credential type.

*References:* P1 · Documentation-based · [Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · [secrets good practices](https://kubernetes.io/docs/concepts/security/secrets-good-practices/)

**Advanced**

<a name="sc302"></a>
### 16. How would you design zero-downtime credential rotation?

**Interview answer**

I’d map consumers and how they refresh secrets, establish whether the upstream supports overlapping credentials, and create a safe transition plan. If overlap is supported, update a subset of consumers first, verify new connections, then complete the rollout and retire the old credential. If only one credential is allowed, coordinate a short cutover or alternate identity. Security requirements take priority during compromise.

**Follow-up — Can persistent connection pools hide problems?**

Yes; test fresh connections as well as current traffic.

*References:* P1 · Documentation-based · [rotating secrets](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html) · [Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · [secret](https://kubernetes.io/docs/concepts/configuration/secret/)

<a name="sc303"></a>
### 17. How do you design resilience around a central secret store?

**Interview answer**

I’d avoid fetching a secret on every request when an approved cache or client library can manage refresh safely. I’d plan availability, access controls, rotation behavior and a bounded cache lifetime appropriate to the credential type. On store failure, the application should follow an agreed fail-safe policy rather than silently falling back to a hardcoded password. Test recovery and credential expiry.

**Follow-up — Does caching eliminate rotation needs?**

No; it adds a refresh and stale-value risk to manage.

*References:* P1 · Documentation-based · [intro](https://docs.aws.amazon.com/secretsmanager/latest/userguide/intro.html) · [Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

<a name="topic-2"></a>
## 2. TLS identity, trust and certificate lifecycle

**Basic**

<a name="sc109"></a>
### 18. What is TLS and why does it use certificates?

**Interview answer**

TLS protects communication from interception and modification. In common HTTPS configurations, a client verifies the server’s certificate to establish the intended server identity, then establishes encrypted connection keys with the server. For a DevOps engineer, I’d verify both encryption and authentication: a connection to the wrong server is not safe simply because it is encrypted.

**Follow-up — Is SSL the modern protocol?**

No; modern deployments use TLS. SSL is obsolete terminology.

*References:* P0 · Original on a reported topic · [rfc9846](https://datatracker.ietf.org/doc/html/rfc9846) · [rfc9525](https://datatracker.ietf.org/doc/html/rfc9525) · [E29](../research/INTERVIEW-EXPERIENCES.md#e29)

<a name="sc110"></a>
### 19. What is the difference between a public certificate and a private key?

**Interview answer**

A public certificate contains identity information and a public key, signed by an issuer. The private key remains confidential and proves that the server or client possesses the corresponding key. I can inspect certificate dates, subject and fingerprint without exposing the private key. If the key is compromised, renewing the same certificate alone may not solve the problem.

**Follow-up — Can a certificate be shared publicly?**

Usually yes for server certificates, but private keys must stay protected.

*References:* P0 · Documentation-based · [rfc9846](https://datatracker.ietf.org/doc/html/rfc9846) · [openssl x509](https://docs.openssl.org/3.0/man1/openssl-x509/) · [Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

<a name="sc111"></a>
### 20. What is a certificate chain and a trust anchor?

**Interview answer**

A server typically presents its leaf certificate and needed intermediate CA certificates. The client builds and verifies a path to a trusted root or other configured trust anchor. The root is usually already in the client trust store. If an intermediate is missing, some clients may fail even while others succeed because they have different cached or configured trust material.

**Follow-up — Should a root normally be sent as part of the server chain?**

Usually not needed; clients choose their own trust anchors.

*References:* P0 · Documentation-based · [openssl verify](https://docs.openssl.org/3.0/man1/openssl-verify/) · [rfc9525](https://datatracker.ietf.org/doc/html/rfc9525)

<a name="sc112"></a>
### 21. What are SAN and hostname verification?

**Interview answer**

Subject Alternative Name identifies the DNS names or other supported identities a certificate covers. For HTTPS, the client compares the requested service identity against the certificate under its verification rules. A certificate signed by a trusted CA can still be wrong for a specific hostname. I’d check the actual requested hostname and SAN rather than relying on the common name.

**Follow-up — Does a trusted root alone guarantee hostname match?**

No. Identity validation is another required check.

*References:* P0 · Documentation-based · [rfc9525](https://datatracker.ietf.org/doc/html/rfc9525) · [openssl x509](https://docs.openssl.org/3.0/man1/openssl-x509/)

<a name="sc113"></a>
### 22. What is certificate expiry?

**Interview answer**

A certificate has a validity window with a start and end time. Clients reject it if the current time is outside that window under their verification rules. I’d monitor expiration well before the deadline and test renewal at the endpoint, not only certificate storage. If a client reports not-yet-valid, I’d consider the client clock and the actual served certificate.

**Follow-up — Why can only some clients report invalid dates?**

Clock differences or different termination points may explain it.

*References:* P0 · Documentation-based · [openssl x509](https://docs.openssl.org/3.0/man1/openssl-x509/) · [rfc9525](https://datatracker.ietf.org/doc/html/rfc9525)

**Intermediate**

<a name="sc208"></a>
### 23. What is mutual TLS (mTLS)?

**Interview answer**

With mutual TLS, both connection sides authenticate using certificates in certificate-based deployments. This can establish workload identities for service-to-service traffic rather than just server identity. I’d configure the expected identities and trust roots, manage renewal on both sides and enforce authorization separately. A valid certificate confirms an accepted identity, not permission to call every API.

**Follow-up — Does mTLS replace application authorization?**

No. Authentication and access decisions are separate.

*References:* P1 · Documentation-based · [rfc9846](https://datatracker.ietf.org/doc/html/rfc9846) · [rfc9525](https://datatracker.ietf.org/doc/html/rfc9525)

<a name="sc209"></a>
### 24. What is SNI and why does it matter for certificate checks?

**Interview answer**

Server Name Indication lets a client indicate the intended hostname during TLS negotiation so a shared listener can select the appropriate certificate. I’d test the actual DNS name with SNI and verify hostname separately, especially if several services share a load balancer. A raw IP connection may show a default certificate that is not the one normal clients receive.

**Follow-up — Does passing -servername also verify the hostname?**

No; use hostname verification explicitly when diagnosing.

*References:* P1 · Documentation-based · [rfc9846](https://datatracker.ietf.org/doc/html/rfc9846) · [openssl s_client](https://docs.openssl.org/3.0/man1/openssl-s_client/)

<a name="sc210"></a>
### 25. How does a certificate manager automate renewal?

**Interview answer**

A certificate controller can request certificates from a configured issuer, store the resulting certificate and key, and renew according to defined policy. That helps avoid manual expiration incidents. I’d monitor issuance status and also confirm the ingress or other termination point reloads the updated material. The issuer and workload still need appropriate permissions and compatible configuration.

**Follow-up — Does renewal always rotate the private key?**

Depends on certificate-manager version and configured key rotation policy; verify settings.

*References:* P1 · Documentation-based · [certificate](https://cert-manager.io/docs/usage/certificate/)

<a name="sc211"></a>
### 26. What is certificate revocation?

**Interview answer**

Revocation is a mechanism to mark a certificate untrusted before its normal expiry, for example following private key exposure. Actual client checking behavior depends on the PKI and deployment. I’d follow the issuer and incident procedures, replace compromised key material and verify relying services use the replacement. Revocation alone is not a substitute for removing compromised access and investigating scope.

**Follow-up — Does every client instantly learn revocation status?**

No. Checking, propagation and policy vary.

*References:* P1 · Documentation-based · [Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · [rfc9846](https://datatracker.ietf.org/doc/html/rfc9846)

<a name="sc212"></a>
### 27. How do you verify a server certificate using OpenSSL?

**Interview answer**

I’d connect to the authorized endpoint with the expected server name and explicit hostname verification, using the appropriate CA trust store. I’d inspect the served certificate validity and chain without printing any private keys. I would include verify-return-error so verification failures are not silently overlooked. This helps separate expiry, incomplete chain, wrong identity and trust issues.

**Follow-up — What does showcerts display?**

The certificates sent by the server, not necessarily a successfully verified chain.

*References:* P1 · Documentation-based · [openssl s_client](https://docs.openssl.org/3.0/man1/openssl-s_client/) · [rfc9525](https://datatracker.ietf.org/doc/html/rfc9525) · [openssl x509](https://docs.openssl.org/3.0/man1/openssl-x509/)

**Advanced**

<a name="advanced"></a>
<a name="sc301"></a>
### 28. How would you rotate a trust anchor safely?

**Interview answer**

I’d inventory consumers, distribute the approved new trust chain through managed channels and verify compatibility before retiring old trust, subject to the incident policy. Where supported for a planned rotation, I’d test a temporary overlap, issue and serve new certificates, and confirm each client can validate them. A compromised anchor requires incident-led containment instead of routine overlap.

**Follow-up — How do you verify retirement?**

Test authorized clients and confirm old trust is removed per policy.

*References:* P1 · Documentation-based · [rfc9525](https://datatracker.ietf.org/doc/html/rfc9525) · [openssl verify](https://docs.openssl.org/3.0/man1/openssl-verify/) · [Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

<a name="sc304"></a>
### 29. How should certificates be monitored across multiple endpoints?

**Interview answer**

I’d maintain an inventory of termination points, DNS names, issuers and client trust paths, then monitor the certificate actually served. Shared domains can have several listeners, regions or edge locations. Renewal alerts should leave enough time to diagnose issuance and deployment failures. I’d validate representative client paths and not assume one successful TLS probe covers the entire fleet.

**Follow-up — Would one central expiry timestamp be enough?**

No; verify served certs across relevant termination points.

*References:* P1 · Documentation-based · [openssl s_client](https://docs.openssl.org/3.0/man1/openssl-s_client/) · [openssl x509](https://docs.openssl.org/3.0/man1/openssl-x509/) · [certificate](https://cert-manager.io/docs/usage/certificate/)

## Quick revision

- [How would you manage secrets and TLS certificates?](#sc101) · [When is overlapping rotation appropriate?](#sc201) · [How would you design zero-downtime credential rotation?](#sc302)
- [What is TLS and why does it use certificates?](#sc109) · [What is mutual TLS (mTLS)?](#sc208) · [How would you rotate a trust anchor safely?](#sc301)

## References

Official technical references reviewed in this chapter.

- [Secrets_Management_Cheat_Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
- [rfc9525](https://datatracker.ietf.org/doc/html/rfc9525)
- [openssl s_client](https://docs.openssl.org/3.0/man1/openssl-s_client/)
- [rfc9846](https://datatracker.ietf.org/doc/html/rfc9846)
- [secret](https://kubernetes.io/docs/concepts/configuration/secret/)
- [secrets good practices](https://kubernetes.io/docs/concepts/security/secrets-good-practices/)
- [intro](https://docs.aws.amazon.com/secretsmanager/latest/userguide/intro.html)
- [rotating secrets](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html)
- [systems manager parameter store](https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-parameter-store.html)
- [secure use](https://docs.github.com/en/actions/reference/security/secure-use)
- [latest](https://external-secrets.io/latest/)
- [certificate](https://cert-manager.io/docs/usage/certificate/)
- [openssl verify](https://docs.openssl.org/3.0/man1/openssl-verify/)
- [openssl x509](https://docs.openssl.org/3.0/man1/openssl-x509/)

[Home](../README.md) · [Concepts](devsecops-secrets.md) · [Scenarios and tricky](devsecops-secrets-scenarios-and-tricky.md) · [Debug](../cheatsheets/devsecops-secrets.md)
