# AWS Route 53 and CloudFront · 33 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/aws-dns-cdn.md) · [Concepts](aws-dns-cdn.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. DNS delegation, rollout and private names](#topic-1) · 13 questions · [Scenarios](#dc402) / [Tricky questions](#dc502)
- [2. Private origins, custom domains and delivery](#topic-2) · 11 questions · [Scenarios](#dc407) / [Tricky questions](#dc511)
- [3. Cache behavior, release safety and cost](#topic-3) · 9 questions · [Scenarios](#dc401) / [Tricky questions](#dc501)

<a name="topic-1"></a>
## 1. DNS delegation, rollout and private names

**Scenarios**

<a name="dc402"></a>
### 1. A custom domain returns NXDOMAIN after creating the hosted zone.

**Situation and task**

The Route 53 record is present in the console, but clients cannot resolve the new domain.

**Action**

Check spelling, authoritative delegation at the registrar, exact hosted zone ID and expected NS records. Compare authoritative answer with a client resolver, and inspect negative cache duration. Correct the confirmed delegation or record mismatch under change control.

**Result to verify**

Verify authoritative and client resolution and service availability; allow for cached negative answers.

**Rollback boundary**

Restore prior verified delegation or record only if appropriate and after DNS provider coordination.

**Follow-up — Does creating a public hosted zone update the registrar automatically for an existing externally registered domain?**

No.

**Prevent recurrence**

Check delegation and record in staging before announcing a domain.

[Commands and interpretation](../cheatsheets/aws-dns-cdn.md#case-dc402)

*References:* P0 · Original scenario · [hosted zones working with](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-working-with.html) · [domain name servers glue records](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/domain-name-servers-glue-records.html) · [SOA NSrecords](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/SOA-NSrecords.html) · [API_GetChange](https://docs.aws.amazon.com/Route53/latest/APIReference/API_GetChange.html) · [get hosted zone](https://docs.aws.amazon.com/cli/latest/reference/route53/get-hosted-zone.html)

<a name="dc403"></a>
### 2. A DNS migration shows both old and new addresses.

**Situation and task**

Some client resolvers still return the old target after a successful Route 53 change.

**Action**

Check change status, exact authoritative zone and TTL before the change; compare resolver answers from approved client locations. Confirm weighted/routing policy does not intentionally return both. Keep old target serving and do not repeatedly edit records because of a valid cached answer.

**Result to verify**

Confirm authoritative answer, representative resolver transition and user success.

**Rollback boundary**

Restore saved record where a real regression is proven; keep both compatible targets during rollback.

**Follow-up — Does INSYNC force all browsers to use the new address?**

No.

**Prevent recurrence**

Lower TTL ahead of migration and retain last-known-good endpoint until caches age out.

[Commands and interpretation](../cheatsheets/aws-dns-cdn.md#case-dc403)

*References:* P0 · Original scenario · [resource record sets values basic](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-values-basic.html) · [API_GetChange](https://docs.aws.amazon.com/Route53/latest/APIReference/API_GetChange.html) · [resource record sets editing](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-editing.html) · [get change](https://docs.aws.amazon.com/cli/latest/reference/route53/get-change.html)

<a name="dc404"></a>
### 3. A weighted DNS rollout doesn't match the configured 90/10 split.

**Situation and task**

Canary receives an unexpectedly high or low share of observed HTTP requests.

**Action**

Confirm weights, record set identifiers, TTLs and health of both targets. Compare DNS answers with actual request distribution: recursive resolvers may serve many users from one cached answer. Check application routing and sample period. Reduce canary weight if error rate is unsafe under the release plan.

**Result to verify**

Verify real requests, errors and expected DNS answers over sufficient time.

**Rollback boundary**

Restore the saved weight policy and keep the stable target healthy.

**Follow-up — Can a weight of 10 guarantee exactly ten HTTP requests out of 100?**

No.

**Prevent recurrence**

Establish canary metrics and rollback threshold separately from configured weights.

[Commands and interpretation](../cheatsheets/aws-dns-cdn.md#case-dc404)

*References:* P0 · Original scenario · [routing policy weighted](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-weighted.html) · [resource record sets values basic](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-values-basic.html) · [dns failover determining health of endpoints](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover-determining-health-of-endpoints.html) · [list resource record sets](https://docs.aws.amazon.com/cli/latest/reference/route53/list-resource-record-sets.html)

<a name="dc405"></a>
### 4. Route 53 failover did not switch traffic quickly enough.

**Situation and task**

Primary application is failing while some clients continue connecting to it.

**Action**

Check health-check configuration, threshold and observed state, primary/secondary record association and secondary readiness. Check DNS caches and existing connections; compare authoritative answers with real client resolution. Fix the failed check or route only after evidence; maintain recovery target capacity.

**Result to verify**

Verify secondary functional requests, primary recovery and planned failback.

**Rollback boundary**

Restore last reviewed records if the new path cannot serve traffic, coordinating incident owner.

**Follow-up — Does failover transfer existing TCP sessions to another server?**

No.

**Prevent recurrence**

Run controlled failover exercises and monitor readiness rather than only process liveness.

[Commands and interpretation](../cheatsheets/aws-dns-cdn.md#case-dc405)

*References:* P0 · Original scenario · [routing policy failover](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-failover.html) · [dns failover](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover.html) · [dns failover determining health of endpoints](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover-determining-health-of-endpoints.html) · [resource record sets values basic](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-values-basic.html) · [get health check status](https://docs.aws.amazon.com/cli/latest/reference/route53/get-health-check-status.html)

<a name="dc406"></a>
### 5. An internal hostname resolves publicly but not in an associated VPC.

**Situation and task**

The public endpoint resolves but an internal client receives NXDOMAIN.

**Action**

Compare resolver configuration and private hosted zone associations, including overlapping zone names and resolver forwarding rules. Check the exact internal record; a matching private zone can prevent fallback to the public answer. Restore the missing approved private record or association, not publicize sensitive internal details.

**Result to verify**

Resolve and test from the intended VPC and confirm public DNS remains as intended.

**Rollback boundary**

Remove unintended internal association or restore the prior private record if it regresses other clients.

**Follow-up — Does a private zone automatically expose records to every VPC?**

No.

**Prevent recurrence**

Maintain split-view record tests and association inventory.

[Commands and interpretation](../cheatsheets/aws-dns-cdn.md#case-dc406)

*References:* P0 · Original scenario · [hosted zones private](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-private.html) · [hosted zone private considerations](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zone-private-considerations.html) · [resolver](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver.html) · [get hosted zone](https://docs.aws.amazon.com/cli/latest/reference/route53/get-hosted-zone.html)

<a name="dc416"></a>
### 6. Validating resolvers return SERVFAIL after a DNSSEC migration.

**Situation and task**

Some clients cannot resolve a domain following a signing or delegation change.

**Action**

Compare authoritative responses, signature status and parent DS record, key changes and timing. Coordinate with registrar or DNS zone owner; restore an intact verified trust chain using the documented order, without ad hoc deletion. Keep old keys as required during transition.

**Result to verify**

Verify validated resolution from representative clients and normal service path.

**Rollback boundary**

Restore prior known-good DNSSEC and DS configuration according to AWS procedure; don't leave parent DS pointing at absent keys.

**Follow-up — Does DNSSEC encrypt DNS queries?**

No.

**Prevent recurrence**

Follow signed-zone rollover and monitoring procedures, and retain recorded delegation.

[Commands and interpretation](../cheatsheets/aws-dns-cdn.md#case-dc416)

*References:* P0 · Original scenario · [dns configuring dnssec](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-configuring-dnssec.html) · [domain name servers glue records](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/domain-name-servers-glue-records.html) · [SOA NSrecords](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/SOA-NSrecords.html) · [get dnssec](https://docs.aws.amazon.com/cli/latest/reference/route53/get-dnssec.html)

**Tricky questions**

<a name="dc502"></a>
### 7. Can a Route 53 CNAME record be created at the root domain?

**Interview answer**

No. A normal CNAME cannot be used at the zone apex because required DNS records already exist there. Route 53 supports alias records at the apex for supported targets, such as CloudFront or an application load balancer. I use the appropriate record type and check target support rather than copying a temporary managed-service IP address into DNS.

**Follow-up — Does an alias work for every arbitrary external DNS name?**

No; Route 53 alias targets must be supported.

*References:* P1 · Documentation-based · [ResourceRecordTypes](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/ResourceRecordTypes.html) · [resource record sets choosing alias non alias](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-choosing-alias-non-alias.html)

<a name="dc503"></a>
### 8. Is Route 53 a request-level load balancer?

**Interview answer**

No. Route 53 provides DNS responses based on the selected routing policy. Clients and recursive resolvers cache those answers, and actual HTTP traffic may not follow the configured ratio exactly. An ELB accepts and routes requests between application targets. I often use both services for different layers and monitor real requests separately from DNS responses.

**Follow-up — Can weighted DNS guarantee exactly 10 percent of HTTP requests?**

No.

*References:* P1 · Documentation-based · [Welcome](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/Welcome.html) · [routing policy](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy.html) · [routing policy multivalue](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-multivalue.html)

<a name="dc504"></a>
### 9. Does DNS change status INSYNC mean every user gets the new answer?

**Interview answer**

No. INSYNC means the Route 53 DNS change has propagated to its authoritative servers. Recursive resolvers can still hold an old answer under its previous TTL, and client behavior may create additional delays. I check authoritative resolution and actual user paths separately, and retain the old target while existing clients transition.

**Follow-up — Does lowering the TTL after migration invalidate earlier cached answers?**

No.

*References:* P1 · Documentation-based · [API_GetChange](https://docs.aws.amazon.com/Route53/latest/APIReference/API_GetChange.html) · [resource record sets values basic](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-values-basic.html)

<a name="dc505"></a>
### 10. Does Route 53 latency routing always pick the physically closest Region?

**Interview answer**

No. Latency-based routing uses AWS latency data to select an eligible regional destination, and the resolver location or supported client-subnet information can influence the answer. Geographic closeness does not always mean lower latency. I choose geolocation when location rules matter and latency routing for estimated network performance, then check real user outcomes.

**Follow-up — Is geolocation an application authentication control?**

No.

*References:* P1 · Documentation-based · [routing policy latency](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-latency.html) · [routing policy geo](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-geo.html) · [routing policy](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy.html)

<a name="dc506"></a>
### 11. If all eligible Route 53 records are unhealthy, will DNS always return nothing?

**Interview answer**

No. Route 53 health-based routing can fail open for certain policies when all records are unhealthy; failover routing also has specific primary/secondary rules. I check the exact policy's documented behavior instead of assuming unhealthy automatically means no DNS answer. The recovery endpoint must be capable of safely handling requests even under failure conditions.

**Follow-up — If primary and secondary failover records are both unhealthy, which is generally returned?**

The primary, under the documented ordinary primary/secondary failover case.

*References:* P1 · Documentation-based · [dns failover determining health of endpoints](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover-determining-health-of-endpoints.html) · [dns failover](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover.html) · [routing policy failover](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-failover.html) · [health checks how route 53 chooses records](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/health-checks-how-route-53-chooses-records.html)

<a name="dc507"></a>
### 12. Do private hosted zones fall back to public DNS when a record is missing?

**Interview answer**

Not necessarily. When a VPC resolver finds a matching private hosted zone but the corresponding record is absent, it can return NXDOMAIN rather than checking a matching public zone. I explicitly maintain the required internal names and test from associated VPCs. Resolver rules can affect which zone is used, so I verify actual resolution context.

**Follow-up — Can the same domain resolve differently inside and outside a VPC?**

Yes.

*References:* P1 · Documentation-based · [hosted zone private considerations](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zone-private-considerations.html) · [hosted zones private](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-private.html) · [resolver](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver.html)

<a name="dc514"></a>
### 13. Can DNSSEC replace HTTPS?

**Interview answer**

No. DNSSEC validates authenticity of signed DNS data, while HTTPS protects the transport to the service and authenticates the server using certificate validation. I use each for its own purpose and monitor both trust chains. A valid DNSSEC answer does not make plain HTTP encrypted or an invalid TLS certificate acceptable.

**Follow-up — Can DNSSEC misconfiguration cause SERVFAIL?**

Yes for validating resolvers.

*References:* P1 · Documentation-based · [dns configuring dnssec](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-configuring-dnssec.html) · [using https](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-https.html)

<a name="topic-2"></a>
## 2. Private origins, custom domains and delivery

**Scenarios**

<a name="dc407"></a>
### 14. CloudFront returns 403 for assets from a private bucket.

**Situation and task**

CloudFront viewers fail to load assets immediately after a private-origin configuration change.

**Action**

Check actual origin type and path, OAC signing, bucket policy scoped to intended distribution, source key, KMS where relevant and WAF or viewer access restrictions. Compare error logs and origin metadata; avoid making the bucket public. Account for cached errors after fixing access.

**Result to verify**

Verify approved asset through CloudFront and negative direct-origin anonymous test.

**Rollback boundary**

Restore previous approved origin configuration and keep direct S3 anonymous access denied.

**Follow-up — Can OAC authenticate the S3 website endpoint?**

No.

**Prevent recurrence**

Keep IaC validation for private-origin permissions and a smoke test.

[Commands and interpretation](../cheatsheets/aws-dns-cdn.md#case-dc407)

*References:* P0 · Original scenario · [http 403 permission denied](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/http-403-permission-denied.html) · [private content restricting access to s3](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html) · [DownloadDistS3AndCustomOrigins](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistS3AndCustomOrigins.html) · [custom error pages expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/custom-error-pages-expiration.html) · [get distribution config](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/get-distribution-config.html)

<a name="dc408"></a>
### 15. A CloudFront custom domain shows a certificate mismatch.

**Situation and task**

The CloudFront-generated hostname works, but the custom HTTPS hostname fails.

**Action**

Check exact hostname, DNS target, alternate-domain assignment and viewer certificate SAN and validity. For an ACM-managed viewer certificate check us-east-1. Distinguish viewer handshake failure from origin TLS failure; restore correct approved certificate or alias after evidence.

**Result to verify**

Verify expected HTTPS hostname and certificate chain from approved client.

**Rollback boundary**

Return to prior working DNS/certificate combination if new config fails; retain both during safe transition.

**Follow-up — Can a wildcard cert for *.example.com cover example.com itself?**

No.

**Prevent recurrence**

Validate certificate coverage and DNS association before cutover.

[Commands and interpretation](../cheatsheets/aws-dns-cdn.md#case-dc408)

*References:* P0 · Original scenario · [CNAMEs](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/CNAMEs.html) · [cnames and https requirements](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/cnames-and-https-requirements.html) · [using https](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-https.html) · [routing to cloudfront distribution](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-to-cloudfront-distribution.html) · [get distribution](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/get-distribution.html)

<a name="dc409"></a>
### 16. CloudFront responds 502 after an origin update.

**Situation and task**

Requests using the updated CloudFront behavior return Bad Gateway.

**Action**

Check origin hostname resolution, origin protocol and port, HTTPS certificate chain/name and whether application origin responds within expectations. Compare origin and edge logs, validate behavior maps to the intended origin and correct verified TLS or routing mismatch. Never disable certificate validation as a quick fix.

**Result to verify**

Test approved viewer request and origin-side healthy operation, monitor 5xx rates.

**Rollback boundary**

Restore previous validated origin configuration.

**Follow-up — Can a viewer certificate issue cause a different failure from origin TLS failure?**

Yes; the two connections are separate.

**Prevent recurrence**

Check origin TLS and routing before changing distribution.

[Commands and interpretation](../cheatsheets/aws-dns-cdn.md#case-dc409)

*References:* P0 · Original scenario · [http 502 bad gateway](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/http-502-bad-gateway.html) · [DownloadDistS3AndCustomOrigins](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistS3AndCustomOrigins.html) · [using https](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-https.html) · [cnames and https requirements](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/cnames-and-https-requirements.html) · [get distribution config](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/get-distribution-config.html)

<a name="dc410"></a>
### 17. CloudFront returns intermittent 504 errors under traffic.

**Situation and task**

A larger traffic period coincides with gateway timeouts.

**Action**

Identify affected behavior, origin and timing; compare origin latency, capacity, security path and upstream errors. Determine whether CloudFront timed out waiting for origin or origin returned 504 itself. Apply measured fix such as capacity or dependency remediation; do not blindly raise timeout and worsen queueing.

**Result to verify**

Compare request success, origin latency and 504 rates during representative load.

**Rollback boundary**

Revert origin timeout/capacity or behavior changes if user errors increase.

**Follow-up — Does every 504 mean a blocked security group?**

No.

**Prevent recurrence**

Monitor origin response time, saturation and request timeout budgets.

[Commands and interpretation](../cheatsheets/aws-dns-cdn.md#case-dc410)

*References:* P0 · Original scenario · [http 504 gateway timeout](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/http-504-gateway-timeout.html) · [monitoring using cloudwatch](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/monitoring-using-cloudwatch.html) · [AccessLogs](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/AccessLogs.html) · [DownloadDistS3AndCustomOrigins](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistS3AndCustomOrigins.html) · [manpage](https://curl.se/docs/manpage.html)

<a name="dc414"></a>
### 18. A signed CloudFront URL returns 403 before expected expiry.

**Situation and task**

Authorized private content unexpectedly fails for some viewers.

**Action**

Check exact signed resource path and policy conditions, clock, expiry and trusted key group, then origin permissions and behavior. Confirm URL was not modified or encoded differently. Keep signed material out of logs, and reissue only through intended application flow.

**Result to verify**

Verify fresh short-lived link for authorized synthetic viewer and deny unsigned access.

**Rollback boundary**

Use prior approved secure delivery method if newly issued links also fail; do not make content public.

**Follow-up — Does a signed URL override origin authorization?**

No.

**Prevent recurrence**

Automate signing-policy validation and key rotation checks.

[Commands and interpretation](../cheatsheets/aws-dns-cdn.md#case-dc414)

*References:* P0 · Original scenario · [PrivateContent](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/PrivateContent.html) · [private content signed urls](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-signed-urls.html) · [private content signed cookies](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-signed-cookies.html) · [http 403 permission denied](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/http-403-permission-denied.html) · [get distribution config](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/get-distribution-config.html)

<a name="dc415"></a>
### 19. CloudFront direct origin access remains publicly available despite OAC.

**Situation and task**

Viewer delivery works, but an approved test shows origin is still accessible anonymously.

**Action**

Scope exact origin and exposure, check bucket public access and policy/ACL or custom-origin access controls. OAC signing alone does not automatically remove all other permissions. Under approved incident control restrict direct access while preserving authorized distribution path. Review sensitive data exposure with owner.

**Result to verify**

Verify edge success and direct anonymous deny for approved test material.

**Rollback boundary**

If distribution loses access restore only a narrow approved policy; do not reopen unintended anonymous path.

**Follow-up — Does OAC automatically change bucket policy on every setup?**

No; required resource policy must be configured.

**Prevent recurrence**

Review origin policy alongside CloudFront configuration and continuous negative access tests.

[Commands and interpretation](../cheatsheets/aws-dns-cdn.md#case-dc415)

*References:* P0 · Original scenario · [private content restricting access to s3](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html) · [cloudfront features](https://docs.aws.amazon.com/waf/latest/developerguide/cloudfront-features.html) · [using https](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-https.html) · [get public access block](https://docs.aws.amazon.com/cli/latest/reference/s3api/get-public-access-block.html)

<a name="dc417"></a>
### 20. CloudFront sends requests to the wrong origin for one path.

**Situation and task**

The site serves assets but a specific API path is sent to S3 or wrong application.

**Action**

Compare exact URL path against ordered cache behaviors, target origin ID and default behavior. Check origin path settings and new rollout changes. Correct the specific behavior ordering or path under change control, not the entire default origin. Verify authorization and cache setting for that path.

**Result to verify**

Test representative approved asset/API paths and expected status/authentication.

**Rollback boundary**

Restore prior reviewed behavior configuration if other paths regress.

**Follow-up — Does CloudFront always choose the most-specific pattern automatically?**

No; it uses the first matching behavior in configured order.

**Prevent recurrence**

Maintain route-to-origin mapping tests and avoid overlapping patterns without review.

[Commands and interpretation](../cheatsheets/aws-dns-cdn.md#case-dc417)

*References:* P0 · Original scenario · [DownloadDistValuesCacheBehavior](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistValuesCacheBehavior.html) · [DownloadDistS3AndCustomOrigins](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistS3AndCustomOrigins.html) · [distribution web values specify](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/distribution-web-values-specify.html) · [get distribution config](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/get-distribution-config.html)

**Tricky questions**

<a name="dc511"></a>
### 21. Does a viewer-side HTTPS certificate protect every origin connection?

**Interview answer**

No. Viewer-to-CloudFront and CloudFront-to-origin are separate network connections. The distribution has a viewer protocol policy and an origin protocol policy, and custom-origin HTTPS has its own certificate validation requirements. I check both sides independently and use appropriate secure settings. A green browser lock doesn't tell me how CloudFront communicated with the origin.

**Follow-up — Where must an ACM viewer certificate for CloudFront be created?**

us-east-1.

*References:* P1 · Documentation-based · [using https](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-https.html) · [cnames and https requirements](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/cnames-and-https-requirements.html) · [DownloadDistS3AndCustomOrigins](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistS3AndCustomOrigins.html)

<a name="dc512"></a>
### 22. Is a CloudFront signed URL equivalent to an S3 presigned URL?

**Interview answer**

No. A CloudFront signed URL controls viewer access to protected distribution content using a configured trust key, whereas an S3 presigned URL authorizes an S3 API operation using signing credentials. Both are sensitive links, but the intended service, policy and access path differ. I configure a private origin separately when using CloudFront signed content.

**Follow-up — Can direct bucket access bypass CloudFront viewer restrictions if bucket policy is public?**

Yes.

*References:* P1 · Documentation-based · [PrivateContent](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/PrivateContent.html) · [private content signed urls](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-signed-urls.html) · [private content restricting access to s3](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html)

<a name="dc513"></a>
### 23. Does CloudFront automatically retry all requests on a secondary origin?

**Interview answer**

No. Origin failover is available for configured origin groups and eligible GET, HEAD and OPTIONS requests after selected failures. It does not fail over general write requests such as POST. I design recovery carefully for APIs that modify data, because availability and consistency require application-specific handling rather than assuming the CDN can safely retry writes.

**Follow-up — Will a generic 200 response prove origin failover worked?**

No; identify which origin served it using evidence.

*References:* P1 · Documentation-based · [high_availability_origin_failover](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/high_availability_origin_failover.html) · [DownloadDistValuesCacheBehavior](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistValuesCacheBehavior.html)

<a name="dc515"></a>
### 24. Does CloudFront always choose the most specific matching path behavior?

**Interview answer**

No. CloudFront evaluates ordered cache behaviors and uses the first matching path pattern, with the default behavior as a fallback. I put more restrictive or specific paths before broader overlapping patterns and test actual target origin, caching and viewer authorization. Otherwise a broad earlier behavior can unintentionally bypass intended handling.

**Follow-up — Can /api/* behavior be shadowed by an earlier broad pattern?**

Yes.

*References:* P1 · Documentation-based · [DownloadDistValuesCacheBehavior](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistValuesCacheBehavior.html)

<a name="topic-3"></a>
## 3. Cache behavior, release safety and cost

**Scenarios**

<a name="dc401"></a>
### 25. A new release serves old JavaScript. What next?

**Situation and task**

A new frontend release is deployed but users still run earlier JavaScript.

**Action**

I’d check the HTML references and compare the edge and authorized origin version. I’d publish the missing versioned asset or correct the cached document with a scoped invalidation if required.

**Result to verify**

I’d verify the expected version from multiple client paths, monitor frontend errors and preserve compatibility through cache expiry.

**Rollback boundary**

I’d restore the compatible document and retain old assets if clients report new errors.

**Follow-up — Does the old asset imply DNS has not propagated?**

No; compare actual DNS result and content origin/edge versions separately.

**Prevent recurrence**

Publish immutable assets before HTML and retain previous assets for the expected client cache window.

[Commands and interpretation](../cheatsheets/aws-dns-cdn.md#case-dc401)

*References:* P0 · Original scenario · [UpdatingExistingObjects](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/UpdatingExistingObjects.html) · [Expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html) · [Invalidation](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Invalidation.html) · [controlling the cache key](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/controlling-the-cache-key.html) · [manpage](https://curl.se/docs/manpage.html)

<a name="dc411"></a>
### 26. A CloudFront cache is serving another user's data.

**Situation and task**

A credible report suggests an authenticated response was cached and exposed.

**Action**

Treat as security incident. Scope exact paths and stop unsafe caching via approved containment, preserve logs and coordinate incident owner. Inspect cache key and forwarded auth values, disable cache for private behavior, and invalidate affected edge objects under approved scope. Verify origin direct controls; client caches may retain copies.

**Result to verify**

Run controlled synthetic account-isolation checks and confirm no cached personalized content.

**Rollback boundary**

Do not roll back to unsafe shared caching. Use approved uncached service or maintenance response until safe.

**Follow-up — Can forwarding cookies to origin alone ensure cache isolation?**

No; forwarding and cache-key variation differ.

**Prevent recurrence**

Review every authenticated behavior and minimum TTL; security tests before release.

[Commands and interpretation](../cheatsheets/aws-dns-cdn.md#case-dc411)

*References:* P0 · Original scenario · [cache key understand cache policy](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/cache-key-understand-cache-policy.html) · [origin request understand origin request policy](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/origin-request-understand-origin-request-policy.html) · [using managed cache policies](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-managed-cache-policies.html) · [DownloadDistValuesCacheBehavior](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistValuesCacheBehavior.html) · [get cache policy](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/get-cache-policy.html)

<a name="dc412"></a>
### 27. Cache hit ratio drops after a query-string change.

**Situation and task**

Origin requests and latency rise after a new tracking parameter is added.

**Action**

Identify affected distribution behavior and metric timeframe. Inspect which query strings, cookies and headers enter the key; compare response equivalence for non-content-changing parameters. Remove unnecessary variance only when approved and safe, retaining inputs affecting content. Verify origin receives any values it legitimately needs.

**Result to verify**

Measure cache hit rate and origin load, confirm intended content variants and negative privacy tests.

**Rollback boundary**

Restore old cache policy if response correctness or isolation fails.

**Follow-up — Should every query parameter always form the cache key?**

No.

**Prevent recurrence**

Review cache-key dimensions with application changes.

[Commands and interpretation](../cheatsheets/aws-dns-cdn.md#case-dc412)

*References:* P0 · Original scenario · [controlling the cache key](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/controlling-the-cache-key.html) · [cache key understand cache policy](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/cache-key-understand-cache-policy.html) · [monitoring using cloudwatch](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/monitoring-using-cloudwatch.html) · [origin request understand origin request policy](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/origin-request-understand-origin-request-policy.html) · [get cache policy](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/get-cache-policy.html)

<a name="dc413"></a>
### 28. CloudFront keeps returning an error after the origin has recovered.

**Situation and task**

Origin has a verified working response but edge returns previous 4xx or 5xx.

**Action**

Check cache error response configuration, response Age/status and custom error behavior. Confirm the exact affected path and origin recovery. If needed request a narrowly scoped invalidation or allow expected error TTL to expire, while monitoring user requests.

**Result to verify**

Verify multiple client paths and monitor edge and origin error rates.

**Rollback boundary**

Restore previous error TTL setting if a policy change harms origin protection or creates unexpected behavior.

**Follow-up — Does fixing the origin always clear a cached error immediately?**

No.

**Prevent recurrence**

Tune error caching consciously and document recovery checks.

[Commands and interpretation](../cheatsheets/aws-dns-cdn.md#case-dc413)

*References:* P0 · Original scenario · [custom error pages expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/custom-error-pages-expiration.html) · [HTTPStatusCodes](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/HTTPStatusCodes.html) · [Invalidation](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Invalidation.html) · [Expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html) · [get distribution config](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/get-distribution-config.html)

<a name="dc418"></a>
### 29. CloudFront charges rise even though user traffic is similar.

**Situation and task**

Spending increased after a configuration or release change.

**Action**

Compare current billing components, traffic locations, request counts, cache hit rate, origin traffic, invalidations and enabled features. Check whether key variation or compression/TTL changed. Estimate current plan/unit costs before adjusting; preserve content correctness and privacy.

**Result to verify**

Verify billing trend over a sufficient period and service performance.

**Rollback boundary**

Restore previous cache policy or delivery setting if correctness, isolation or latency regresses.

**Follow-up — Is switching to longer TTL always a cost-safe choice?**

No; it can serve stale or private content incorrectly.

**Prevent recurrence**

Include delivery cost and edge cache review in release changes.

[Commands and interpretation](../cheatsheets/aws-dns-cdn.md#case-dc418)

*References:* P0 · Original scenario · [pricing](https://aws.amazon.com/cloudfront/pricing/) · [controlling the cache key](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/controlling-the-cache-key.html) · [monitoring using cloudwatch](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/monitoring-using-cloudwatch.html) · [Invalidation](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Invalidation.html) · [ServingCompressedFiles](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/ServingCompressedFiles.html) · [get distribution config](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/get-distribution-config.html)

**Tricky questions**

<a name="dc501"></a>
### 30. Does invalidating an edge object purge browser caches?

**Interview answer**

No. Client cache policy remains separate. CloudFront invalidation removes matching cached content from the CloudFront cache after processing, but a browser or corporate proxy may still have an older copy within its own lifetime. I use versioned asset names for predictable releases and make the linking HTML sufficiently fresh so clients can discover the new version.

**Follow-up — Does invalidation remove objects from the origin?**

No.

*References:* P1 · Documentation-based · [Invalidation](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Invalidation.html) · [UpdatingExistingObjects](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/UpdatingExistingObjects.html) · [Expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html)

<a name="dc508"></a>
### 31. Does forwarding a cookie to the origin add it to the cache key?

**Interview answer**

Not automatically. CloudFront origin request policies forward specified inputs, whereas cache policies control the cache key. Fields included in the key are forwarded to the origin, but the reverse does not hold. If a response depends on identity or cookie value, I disable caching or design proven safe variation rather than assuming the forwarded cookie isolates the response.

**Follow-up — Can this mismatch expose private data?**

Yes.

*References:* P1 · Documentation-based · [origin request understand origin request policy](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/origin-request-understand-origin-request-policy.html) · [cache key understand cache policy](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/cache-key-understand-cache-policy.html) · [controlling the cache key](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/controlling-the-cache-key.html)

<a name="dc509"></a>
### 32. Does an origin's no-store header always prevent CloudFront from caching?

**Interview answer**

No. If the cache policy has a minimum TTL greater than zero, CloudFront may cache for at least that duration even when the origin sends no-cache, no-store or private. I configure appropriate caching-disabled or zero-minimum-TTL policy for sensitive paths and validate behavior with separate accounts and responses. Origin freshness headers do not replace distribution policy review.

**Follow-up — Is setting minimum TTL to zero sufficient to guarantee every possible response is never cached?**

No; use an appropriate caching-disabled policy and verify behavior.

*References:* P1 · Documentation-based · [cache key understand cache policy](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/cache-key-understand-cache-policy.html) · [Expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html)

<a name="dc510"></a>
### 33. Does higher cache hit ratio always mean good performance?

**Interview answer**

No. A high hit ratio can hide stale or wrongly shared responses. I look at content correctness, authorization, latency and origin error rates alongside hit rate. For immutable static assets, caching is valuable; for personalized content, disabling caching may be the right decision. I never judge a cache configuration using one metric alone.

**Follow-up — Can a lower hit ratio be expected after a new versioned release?**

Yes.

*References:* P1 · Documentation-based · [controlling the cache key](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/controlling-the-cache-key.html) · [monitoring using cloudwatch](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/monitoring-using-cloudwatch.html) · [Expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html)

## Labs

### Lab 1 — Offline DNS and cache reasoning (executed)

Run from the repository root:

```bash
python3 tools/check_dns_cdn_triage.py
```

 Models simplified prior TTL, ordinary two-record failover, ordered glob behaviors, cache-key inputs and versioned releases. No DNS/CloudFront API calls or live implementation.

### Lab 2 — Low-risk migration (paper)

Design a public Route 53 alias cutover with existing/new healthy endpoints; specify prior TTL, rollback, authoritative plus client validation, and real request-based canary decision. No domain registrations or DNS changes.

### Lab 3 — Private distribution (paper)

Map static assets to private S3 OAC and API path to authenticated noncached origin. Sketch immutable release names and HTML freshness, negative origin access and cross-account/user cache isolation tests. No distribution or bucket created.

[Home](../README.md) · [Concepts](aws-dns-cdn.md) · [Scenarios and tricky](aws-dns-cdn-scenarios-and-tricky.md) · [Debug](../cheatsheets/aws-dns-cdn.md)
