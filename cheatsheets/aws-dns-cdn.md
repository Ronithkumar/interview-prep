# AWS Route 53 and CloudFront · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/aws-dns-cdn.md) · [Scenarios](../interview-questions/aws-dns-cdn-scenarios-and-tricky.md) · [Safety guide](README.md)

P: CLI examples inspect existing configuration, require approved identity and target, and may be audited. Confirm account and approved profile first with `aws sts get-caller-identity --profile lab`. Use designated diagnostic credentials and approved web URLs; curl examples send bounded HEAD probes only when authorized, never signed links or secret-bearing paths. HEAD can differ from GET; verify application behavior separately. Preserve secrets, key IDs, account/resource details and configuration privately. No DNS edits, invalidations, distribution changes, health-check creation or DNSSEC/key changes without approved change and rollback review.

## Find the symptom

- [A new release serves old JavaScript. What next?](#case-dc401)
- [A custom domain returns NXDOMAIN after creating the hosted zone.](#case-dc402)
- [A DNS migration shows both old and new addresses.](#case-dc403)
- [A weighted DNS rollout doesn't match the configured 90/10 split.](#case-dc404)
- [Route 53 failover did not switch traffic quickly enough.](#case-dc405)
- [An internal hostname resolves publicly but not in an associated VPC.](#case-dc406)
- [CloudFront returns 403 for assets from a private bucket.](#case-dc407)
- [A CloudFront custom domain shows a certificate mismatch.](#case-dc408)
- [CloudFront responds 502 after an origin update.](#case-dc409)
- [CloudFront returns intermittent 504 errors under traffic.](#case-dc410)
- [A CloudFront cache is serving another user's data.](#case-dc411)
- [Cache hit ratio drops after a query-string change.](#case-dc412)
- [CloudFront keeps returning an error after the origin has recovered.](#case-dc413)
- [A signed CloudFront URL returns 403 before expected expiry.](#case-dc414)
- [CloudFront direct origin access remains publicly available despite OAC.](#case-dc415)
- [Validating resolvers return SERVFAIL after a DNSSEC migration.](#case-dc416)
- [CloudFront sends requests to the wrong origin for one path.](#case-dc417)
- [CloudFront charges rise even though user traffic is similar.](#case-dc418)

## Case DC401

[DC401 · A new release serves old JavaScript. What next?](../interview-questions/aws-dns-cdn-scenarios-and-tricky.md#dc401)

**Scope** — A new frontend release is deployed but users still run earlier JavaScript.

**P · Evidence command**

```bash
curl --head --connect-timeout 5 --max-time 15 "${APPROVED_ASSET_URL:?set approved public test asset URL}"
```

**Interpret** — Compare status, Age, Cache-Control, ETag and X-Cache where present with release manifest; use approved non-sensitive test URL only.

**Mitigate · C** — I’d check the HTML references and compare the edge and authorized origin version. I’d publish the missing versioned asset or correct the cached document with a scoped invalidation if required.

**Rollback** — I’d restore the compatible document and retain old assets if clients report new errors.

**Verify** — I’d verify the expected version from multiple client paths, monitor frontend errors and preserve compatibility through cache expiry.

**Prevent** — Publish immutable assets before HTML and retain previous assets for the expected client cache window.

[UpdatingExistingObjects](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/UpdatingExistingObjects.html) · [Expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html) · [Invalidation](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Invalidation.html) · [controlling the cache key](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/controlling-the-cache-key.html) · [manpage](https://curl.se/docs/manpage.html)

## Case DC402

[DC402 · A custom domain returns NXDOMAIN after creating the hosted zone.](../interview-questions/aws-dns-cdn-scenarios-and-tricky.md#dc402)

**Scope** — The Route 53 record is present in the console, but clients cannot resolve the new domain.

**P · Evidence command**

```bash
aws route53 get-hosted-zone --profile lab --id "${ZONE_ID:?set approved hosted zone ID}"
```

**Interpret** — Review delegation set, private/public flag and zone name; compare against actual parent delegation.

**Mitigate · C** — Check spelling, authoritative delegation at the registrar, exact hosted zone ID and expected NS records. Compare authoritative answer with a client resolver, and inspect negative cache duration. Correct the confirmed delegation or record mismatch under change control.

**Rollback** — Restore prior verified delegation or record only if appropriate and after DNS provider coordination.

**Verify** — Verify authoritative and client resolution and service availability; allow for cached negative answers.

**Prevent** — Check delegation and record in staging before announcing a domain.

[hosted zones working with](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-working-with.html) · [domain name servers glue records](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/domain-name-servers-glue-records.html) · [SOA NSrecords](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/SOA-NSrecords.html) · [API_GetChange](https://docs.aws.amazon.com/Route53/latest/APIReference/API_GetChange.html) · [get hosted zone](https://docs.aws.amazon.com/cli/latest/reference/route53/get-hosted-zone.html)

## Case DC403

[DC403 · A DNS migration shows both old and new addresses.](../interview-questions/aws-dns-cdn-scenarios-and-tricky.md#dc403)

**Scope** — Some client resolvers still return the old target after a successful Route 53 change.

**P · Evidence command**

```bash
aws route53 get-change --profile lab --id "${CHANGE_ID:?set approved existing change ID}"
```

**Interpret** — INSYNC confirms authoritative infrastructure propagation, not recursive or browser cache invalidation.

**Mitigate · C** — Check change status, exact authoritative zone and TTL before the change; compare resolver answers from approved client locations. Confirm weighted/routing policy does not intentionally return both. Keep old target serving and do not repeatedly edit records because of a valid cached answer.

**Rollback** — Restore saved record where a real regression is proven; keep both compatible targets during rollback.

**Verify** — Confirm authoritative answer, representative resolver transition and user success.

**Prevent** — Lower TTL ahead of migration and retain last-known-good endpoint until caches age out.

[resource record sets values basic](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-values-basic.html) · [API_GetChange](https://docs.aws.amazon.com/Route53/latest/APIReference/API_GetChange.html) · [resource record sets editing](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-editing.html) · [get change](https://docs.aws.amazon.com/cli/latest/reference/route53/get-change.html)

## Case DC404

[DC404 · A weighted DNS rollout doesn't match the configured 90/10 split.](../interview-questions/aws-dns-cdn-scenarios-and-tricky.md#dc404)

**Scope** — Canary receives an unexpectedly high or low share of observed HTTP requests.

**P · Evidence command**

```bash
aws route53 list-resource-record-sets --profile lab --hosted-zone-id "${ZONE_ID:?set approved zone ID}" --start-record-name "${RECORD_NAME:?set approved record name}" --max-items 10
```

**Interpret** — Inspect SetIdentifier, Weight, TTL or alias and HealthCheckId for matching record name/type, not unrelated adjacent items.

**Mitigate · C** — Confirm weights, record set identifiers, TTLs and health of both targets. Compare DNS answers with actual request distribution: recursive resolvers may serve many users from one cached answer. Check application routing and sample period. Reduce canary weight if error rate is unsafe under the release plan.

**Rollback** — Restore the saved weight policy and keep the stable target healthy.

**Verify** — Verify real requests, errors and expected DNS answers over sufficient time.

**Prevent** — Establish canary metrics and rollback threshold separately from configured weights.

[routing policy weighted](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-weighted.html) · [resource record sets values basic](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-values-basic.html) · [dns failover determining health of endpoints](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover-determining-health-of-endpoints.html) · [list resource record sets](https://docs.aws.amazon.com/cli/latest/reference/route53/list-resource-record-sets.html)

## Case DC405

[DC405 · Route 53 failover did not switch traffic quickly enough.](../interview-questions/aws-dns-cdn-scenarios-and-tricky.md#dc405)

**Scope** — Primary application is failing while some clients continue connecting to it.

**P · Evidence command**

```bash
aws route53 get-health-check-status --profile lab --health-check-id "${HEALTH_CHECK_ID:?set approved check ID}"
```

**Interpret** — Inspect checker observations and timestamps; alias target-health and cached clients are separate.

**Mitigate · C** — Check health-check configuration, threshold and observed state, primary/secondary record association and secondary readiness. Check DNS caches and existing connections; compare authoritative answers with real client resolution. Fix the failed check or route only after evidence; maintain recovery target capacity.

**Rollback** — Restore last reviewed records if the new path cannot serve traffic, coordinating incident owner.

**Verify** — Verify secondary functional requests, primary recovery and planned failback.

**Prevent** — Run controlled failover exercises and monitor readiness rather than only process liveness.

[routing policy failover](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-failover.html) · [dns failover](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover.html) · [dns failover determining health of endpoints](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover-determining-health-of-endpoints.html) · [resource record sets values basic](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-values-basic.html) · [get health check status](https://docs.aws.amazon.com/cli/latest/reference/route53/get-health-check-status.html)

## Case DC406

[DC406 · An internal hostname resolves publicly but not in an associated VPC.](../interview-questions/aws-dns-cdn-scenarios-and-tricky.md#dc406)

**Scope** — The public endpoint resolves but an internal client receives NXDOMAIN.

**P · Evidence command**

```bash
aws route53 get-hosted-zone --profile lab --id "${ZONE_ID:?set approved private zone ID}"
```

**Interpret** — Check zone visibility, name and associated VPCs; resolver rules and external associations may need separate checks.

**Mitigate · C** — Compare resolver configuration and private hosted zone associations, including overlapping zone names and resolver forwarding rules. Check the exact internal record; a matching private zone can prevent fallback to the public answer. Restore the missing approved private record or association, not publicize sensitive internal details.

**Rollback** — Remove unintended internal association or restore the prior private record if it regresses other clients.

**Verify** — Resolve and test from the intended VPC and confirm public DNS remains as intended.

**Prevent** — Maintain split-view record tests and association inventory.

[hosted zones private](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-private.html) · [hosted zone private considerations](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zone-private-considerations.html) · [resolver](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver.html) · [get hosted zone](https://docs.aws.amazon.com/cli/latest/reference/route53/get-hosted-zone.html)

## Case DC407

[DC407 · CloudFront returns 403 for assets from a private bucket.](../interview-questions/aws-dns-cdn-scenarios-and-tricky.md#dc407)

**Scope** — CloudFront viewers fail to load assets immediately after a private-origin configuration change.

**P · Evidence command**

```bash
aws cloudfront get-distribution-config --profile lab --id "${DIST_ID:?set approved distribution ID}"
```

**Interpret** — Inspect OriginAccessControlId, origin host/path, behaviors and restrictions; compare origin policy separately.

**Mitigate · C** — Check actual origin type and path, OAC signing, bucket policy scoped to intended distribution, source key, KMS where relevant and WAF or viewer access restrictions. Compare error logs and origin metadata; avoid making the bucket public. Account for cached errors after fixing access.

**Rollback** — Restore previous approved origin configuration and keep direct S3 anonymous access denied.

**Verify** — Verify approved asset through CloudFront and negative direct-origin anonymous test.

**Prevent** — Keep IaC validation for private-origin permissions and a smoke test.

[http 403 permission denied](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/http-403-permission-denied.html) · [private content restricting access to s3](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html) · [DownloadDistS3AndCustomOrigins](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistS3AndCustomOrigins.html) · [custom error pages expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/custom-error-pages-expiration.html) · [get distribution config](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/get-distribution-config.html)

## Case DC408

[DC408 · A CloudFront custom domain shows a certificate mismatch.](../interview-questions/aws-dns-cdn-scenarios-and-tricky.md#dc408)

**Scope** — The CloudFront-generated hostname works, but the custom HTTPS hostname fails.

**P · Evidence command**

```bash
aws cloudfront get-distribution --profile lab --id "${DIST_ID:?set approved distribution ID}"
```

**Interpret** — Inspect aliases, viewer certificate and distribution status; client certificate check is separate.

**Mitigate · C** — Check exact hostname, DNS target, alternate-domain assignment and viewer certificate SAN and validity. For an ACM-managed viewer certificate check us-east-1. Distinguish viewer handshake failure from origin TLS failure; restore correct approved certificate or alias after evidence.

**Rollback** — Return to prior working DNS/certificate combination if new config fails; retain both during safe transition.

**Verify** — Verify expected HTTPS hostname and certificate chain from approved client.

**Prevent** — Validate certificate coverage and DNS association before cutover.

[CNAMEs](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/CNAMEs.html) · [cnames and https requirements](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/cnames-and-https-requirements.html) · [using https](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-https.html) · [routing to cloudfront distribution](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-to-cloudfront-distribution.html) · [get distribution](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/get-distribution.html)

## Case DC409

[DC409 · CloudFront responds 502 after an origin update.](../interview-questions/aws-dns-cdn-scenarios-and-tricky.md#dc409)

**Scope** — Requests using the updated CloudFront behavior return Bad Gateway.

**P · Evidence command**

```bash
aws cloudfront get-distribution-config --profile lab --id "${DIST_ID:?set approved distribution ID}"
```

**Interpret** — Inspect Origin domain, protocol policy and ports; origin DNS/TLS and logs need independent evidence.

**Mitigate · C** — Check origin hostname resolution, origin protocol and port, HTTPS certificate chain/name and whether application origin responds within expectations. Compare origin and edge logs, validate behavior maps to the intended origin and correct verified TLS or routing mismatch. Never disable certificate validation as a quick fix.

**Rollback** — Restore previous validated origin configuration.

**Verify** — Test approved viewer request and origin-side healthy operation, monitor 5xx rates.

**Prevent** — Check origin TLS and routing before changing distribution.

[http 502 bad gateway](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/http-502-bad-gateway.html) · [DownloadDistS3AndCustomOrigins](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistS3AndCustomOrigins.html) · [using https](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-https.html) · [cnames and https requirements](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/cnames-and-https-requirements.html) · [get distribution config](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/get-distribution-config.html)

## Case DC410

[DC410 · CloudFront returns intermittent 504 errors under traffic.](../interview-questions/aws-dns-cdn-scenarios-and-tricky.md#dc410)

**Scope** — A larger traffic period coincides with gateway timeouts.

**P · Evidence command**

```bash
curl --head --connect-timeout 5 --max-time 15 "${APPROVED_HEALTH_URL:?set approved health URL}"
```

**Interpret** — Inspect safe response status and timing; HEAD is only a limited sample, not load or origin proof.

**Mitigate · C** — Identify affected behavior, origin and timing; compare origin latency, capacity, security path and upstream errors. Determine whether CloudFront timed out waiting for origin or origin returned 504 itself. Apply measured fix such as capacity or dependency remediation; do not blindly raise timeout and worsen queueing.

**Rollback** — Revert origin timeout/capacity or behavior changes if user errors increase.

**Verify** — Compare request success, origin latency and 504 rates during representative load.

**Prevent** — Monitor origin response time, saturation and request timeout budgets.

[http 504 gateway timeout](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/http-504-gateway-timeout.html) · [monitoring using cloudwatch](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/monitoring-using-cloudwatch.html) · [AccessLogs](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/AccessLogs.html) · [DownloadDistS3AndCustomOrigins](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistS3AndCustomOrigins.html) · [manpage](https://curl.se/docs/manpage.html)

## Case DC411

[DC411 · A CloudFront cache is serving another user's data.](../interview-questions/aws-dns-cdn-scenarios-and-tricky.md#dc411)

**Scope** — A credible report suggests an authenticated response was cached and exposed.

**P · Evidence command**

```bash
aws cloudfront get-cache-policy --profile lab --id "${CACHE_POLICY_ID:?set approved policy ID}"
```

**Interpret** — Inspect TTL bounds and inputs in CacheKeyParametersInCacheKey; inspect associated behavior and origin request policy separately.

**Mitigate · C** — Treat as security incident. Scope exact paths and stop unsafe caching via approved containment, preserve logs and coordinate incident owner. Inspect cache key and forwarded auth values, disable cache for private behavior, and invalidate affected edge objects under approved scope. Verify origin direct controls; client caches may retain copies.

**Rollback** — Do not roll back to unsafe shared caching. Use approved uncached service or maintenance response until safe.

**Verify** — Run controlled synthetic account-isolation checks and confirm no cached personalized content.

**Prevent** — Review every authenticated behavior and minimum TTL; security tests before release.

[cache key understand cache policy](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/cache-key-understand-cache-policy.html) · [origin request understand origin request policy](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/origin-request-understand-origin-request-policy.html) · [using managed cache policies](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-managed-cache-policies.html) · [DownloadDistValuesCacheBehavior](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistValuesCacheBehavior.html) · [get cache policy](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/get-cache-policy.html)

## Case DC412

[DC412 · Cache hit ratio drops after a query-string change.](../interview-questions/aws-dns-cdn-scenarios-and-tricky.md#dc412)

**Scope** — Origin requests and latency rise after a new tracking parameter is added.

**P · Evidence command**

```bash
aws cloudfront get-cache-policy --profile lab --id "${CACHE_POLICY_ID:?set approved policy ID}"
```

**Interpret** — Check query string, header and cookie behavior; metric and origin response evidence establish whether variation is necessary.

**Mitigate · C** — Identify affected distribution behavior and metric timeframe. Inspect which query strings, cookies and headers enter the key; compare response equivalence for non-content-changing parameters. Remove unnecessary variance only when approved and safe, retaining inputs affecting content. Verify origin receives any values it legitimately needs.

**Rollback** — Restore old cache policy if response correctness or isolation fails.

**Verify** — Measure cache hit rate and origin load, confirm intended content variants and negative privacy tests.

**Prevent** — Review cache-key dimensions with application changes.

[controlling the cache key](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/controlling-the-cache-key.html) · [cache key understand cache policy](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/cache-key-understand-cache-policy.html) · [monitoring using cloudwatch](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/monitoring-using-cloudwatch.html) · [origin request understand origin request policy](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/origin-request-understand-origin-request-policy.html) · [get cache policy](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/get-cache-policy.html)

## Case DC413

[DC413 · CloudFront keeps returning an error after the origin has recovered.](../interview-questions/aws-dns-cdn-scenarios-and-tricky.md#dc413)

**Scope** — Origin has a verified working response but edge returns previous 4xx or 5xx.

**P · Evidence command**

```bash
aws cloudfront get-distribution-config --profile lab --id "${DIST_ID:?set approved distribution ID}"
```

**Interpret** — Inspect CustomErrorResponses and ErrorCachingMinTTL; cache age and origin response evidence are separate.

**Mitigate · C** — Check cache error response configuration, response Age/status and custom error behavior. Confirm the exact affected path and origin recovery. If needed request a narrowly scoped invalidation or allow expected error TTL to expire, while monitoring user requests.

**Rollback** — Restore previous error TTL setting if a policy change harms origin protection or creates unexpected behavior.

**Verify** — Verify multiple client paths and monitor edge and origin error rates.

**Prevent** — Tune error caching consciously and document recovery checks.

[custom error pages expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/custom-error-pages-expiration.html) · [HTTPStatusCodes](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/HTTPStatusCodes.html) · [Invalidation](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Invalidation.html) · [Expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html) · [get distribution config](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/get-distribution-config.html)

## Case DC414

[DC414 · A signed CloudFront URL returns 403 before expected expiry.](../interview-questions/aws-dns-cdn-scenarios-and-tricky.md#dc414)

**Scope** — Authorized private content unexpectedly fails for some viewers.

**P · Evidence command**

```bash
aws cloudfront get-distribution-config --profile lab --id "${DIST_ID:?set approved distribution ID}"
```

**Interpret** — Inspect cache behavior TrustedKeyGroups and restriction settings; never expose a signed URL in diagnostic logs.

**Mitigate · C** — Check exact signed resource path and policy conditions, clock, expiry and trusted key group, then origin permissions and behavior. Confirm URL was not modified or encoded differently. Keep signed material out of logs, and reissue only through intended application flow.

**Rollback** — Use prior approved secure delivery method if newly issued links also fail; do not make content public.

**Verify** — Verify fresh short-lived link for authorized synthetic viewer and deny unsigned access.

**Prevent** — Automate signing-policy validation and key rotation checks.

[PrivateContent](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/PrivateContent.html) · [private content signed urls](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-signed-urls.html) · [private content signed cookies](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-signed-cookies.html) · [http 403 permission denied](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/http-403-permission-denied.html) · [get distribution config](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/get-distribution-config.html)

## Case DC415

[DC415 · CloudFront direct origin access remains publicly available despite OAC.](../interview-questions/aws-dns-cdn-scenarios-and-tricky.md#dc415)

**Scope** — Viewer delivery works, but an approved test shows origin is still accessible anonymously.

**P · Evidence command**

```bash
aws s3api get-public-access-block --profile lab --region ap-south-2 --bucket "${BUCKET:?set approved origin bucket}"
```

**Interpret** — Bucket-level public block evidence only; evaluate account/organization settings, policy and ACL plus direct access evidence.

**Mitigate · C** — Scope exact origin and exposure, check bucket public access and policy/ACL or custom-origin access controls. OAC signing alone does not automatically remove all other permissions. Under approved incident control restrict direct access while preserving authorized distribution path. Review sensitive data exposure with owner.

**Rollback** — If distribution loses access restore only a narrow approved policy; do not reopen unintended anonymous path.

**Verify** — Verify edge success and direct anonymous deny for approved test material.

**Prevent** — Review origin policy alongside CloudFront configuration and continuous negative access tests.

[private content restricting access to s3](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html) · [cloudfront features](https://docs.aws.amazon.com/waf/latest/developerguide/cloudfront-features.html) · [using https](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-https.html) · [get public access block](https://docs.aws.amazon.com/cli/latest/reference/s3api/get-public-access-block.html)

## Case DC416

[DC416 · Validating resolvers return SERVFAIL after a DNSSEC migration.](../interview-questions/aws-dns-cdn-scenarios-and-tricky.md#dc416)

**Scope** — Some clients cannot resolve a domain following a signing or delegation change.

**P · Evidence command**

```bash
aws route53 get-dnssec --profile lab --hosted-zone-id "${ZONE_ID:?set approved public zone ID}"
```

**Interpret** — Inspect signing status and KSK state; compare parent DS with approved DNS diagnostic evidence.

**Mitigate · C** — Compare authoritative responses, signature status and parent DS record, key changes and timing. Coordinate with registrar or DNS zone owner; restore an intact verified trust chain using the documented order, without ad hoc deletion. Keep old keys as required during transition.

**Rollback** — Restore prior known-good DNSSEC and DS configuration according to AWS procedure; don't leave parent DS pointing at absent keys.

**Verify** — Verify validated resolution from representative clients and normal service path.

**Prevent** — Follow signed-zone rollover and monitoring procedures, and retain recorded delegation.

[dns configuring dnssec](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-configuring-dnssec.html) · [domain name servers glue records](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/domain-name-servers-glue-records.html) · [SOA NSrecords](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/SOA-NSrecords.html) · [get dnssec](https://docs.aws.amazon.com/cli/latest/reference/route53/get-dnssec.html)

## Case DC417

[DC417 · CloudFront sends requests to the wrong origin for one path.](../interview-questions/aws-dns-cdn-scenarios-and-tricky.md#dc417)

**Scope** — The site serves assets but a specific API path is sent to S3 or wrong application.

**P · Evidence command**

```bash
aws cloudfront get-distribution-config --profile lab --id "${DIST_ID:?set approved distribution ID}"
```

**Interpret** — Compare CacheBehaviors order, PathPattern, TargetOriginId and default behavior.

**Mitigate · C** — Compare exact URL path against ordered cache behaviors, target origin ID and default behavior. Check origin path settings and new rollout changes. Correct the specific behavior ordering or path under change control, not the entire default origin. Verify authorization and cache setting for that path.

**Rollback** — Restore prior reviewed behavior configuration if other paths regress.

**Verify** — Test representative approved asset/API paths and expected status/authentication.

**Prevent** — Maintain route-to-origin mapping tests and avoid overlapping patterns without review.

[DownloadDistValuesCacheBehavior](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistValuesCacheBehavior.html) · [DownloadDistS3AndCustomOrigins](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistS3AndCustomOrigins.html) · [distribution web values specify](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/distribution-web-values-specify.html) · [get distribution config](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/get-distribution-config.html)

## Case DC418

[DC418 · CloudFront charges rise even though user traffic is similar.](../interview-questions/aws-dns-cdn-scenarios-and-tricky.md#dc418)

**Scope** — Spending increased after a configuration or release change.

**P · Evidence command**

```bash
aws cloudfront get-distribution-config --profile lab --id "${DIST_ID:?set approved distribution ID}"
```

**Interpret** — Inspect cache policy IDs and compression configuration; billing/metric evidence needed for cost.

**Mitigate · C** — Compare current billing components, traffic locations, request counts, cache hit rate, origin traffic, invalidations and enabled features. Check whether key variation or compression/TTL changed. Estimate current plan/unit costs before adjusting; preserve content correctness and privacy.

**Rollback** — Restore previous cache policy or delivery setting if correctness, isolation or latency regresses.

**Verify** — Verify billing trend over a sufficient period and service performance.

**Prevent** — Include delivery cost and edge cache review in release changes.

[pricing](https://aws.amazon.com/cloudfront/pricing/) · [controlling the cache key](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/controlling-the-cache-key.html) · [monitoring using cloudwatch](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/monitoring-using-cloudwatch.html) · [Invalidation](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Invalidation.html) · [ServingCompressedFiles](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/ServingCompressedFiles.html) · [get distribution config](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/get-distribution-config.html)
