# AWS S3 · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/aws-s3.md) · [Scenarios](../interview-questions/aws-s3-scenarios-and-tricky.md) · [Safety guide](README.md)

P: every example is an audited, read-only metadata request. Use an approved diagnostic role; first confirm account, profile and Region via `aws sts get-caller-identity --profile lab`. Set only authorized target variables in a disposable shell. Metadata, object keys, policies, signed URLs and key IDs may be sensitive; don't share them publicly. Listing and HEAD can incur request charges; limit scope and paginate only as approved. Do not use delete, restore, replication, lifecycle edit, invalidation, KMS changes or live upload commands without specifically approved change control.

## Find the symptom

- [Only one prefix returns 403. What next?](#case-st401)
- [An EC2 workload can list a bucket but cannot download an object.](#case-st402)
- [A recently uploaded object appears missing to the application.](#case-st403)
- [Someone accidentally overwrote a production artifact.](#case-st404)
- [A versioned object was deleted by mistake.](#case-st405)
- [SSE-KMS objects suddenly fail to download.](#case-st406)
- [A private CloudFront site returns S3 403 errors.](#case-st407)
- [CloudFront serves an old S3 file after a successful update.](#case-st408)
- [A signed upload link works on a server but fails in the browser.](#case-st409)
- [An upload via presigned URL expires earlier than expected.](#case-st410)
- [Incomplete multipart uploads are causing rising S3 bills.](#case-st411)
- [A Glacier-archived file cannot be downloaded.](#case-st412)
- [A replication destination lacks objects that exist in the source.](#case-st413)
- [A Lambda triggered by S3 repeatedly processes the same object.](#case-st414)
- [A lifecycle change could delete versions needed for recovery.](#case-st415)
- [A bucket accidentally becomes publicly readable.](#case-st416)
- [A storage cost spike follows a deployment change.](#case-st417)
- [An uploaded file has an unexpected integrity checksum.](#case-st418)

## Case ST401

[ST401 · Only one prefix returns 403. What next?](../interview-questions/aws-s3-scenarios-and-tricky.md#st401)

**Scope** — One key prefix fails while the same caller can read another prefix.

**P · Evidence command**

```bash
aws s3api head-object --profile lab --region ap-south-2 --bucket "${BUCKET:?set approved bucket}" --key "${KEY:?set exact approved key}"
```

**Interpret** — Check metadata if permitted; on 403 compare policy, exact key and encryption evidence; HEAD is not proof of KMS decrypt ability.

**Mitigate · C** — I’d compare object keys, caller, policy conditions, encryption and endpoint policy with a working prefix. I’d correct a verified resource-scope mismatch without making the bucket public.

**Rollback** — I’d restore the saved policy if the intended prefix still fails or other prefixes become readable.

**Verify** — I’d confirm the intended role reads the approved object while unrelated access stays denied.

**Prevent** — I’d retain a prefix-specific test.

[troubleshoot 403 errors](https://docs.aws.amazon.com/AmazonS3/latest/userguide/troubleshoot-403-errors.html) · [amazon s3 policy keys](https://docs.aws.amazon.com/AmazonS3/latest/userguide/amazon-s3-policy-keys.html) · [UsingKMSEncryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html) · [API_GetObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObject.html) · [gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html) · [head object](https://docs.aws.amazon.com/cli/latest/reference/s3api/head-object.html)

## Case ST402

[ST402 · An EC2 workload can list a bucket but cannot download an object.](../interview-questions/aws-s3-scenarios-and-tricky.md#st402)

**Scope** — A previously functioning download fails with AccessDenied; listing still works.

**P · Evidence command**

```bash
aws sts get-caller-identity --profile lab
```

**Interpret** — Check expected account and role; repeat under designated workload-equivalent diagnostic context before drawing conclusions.

**Mitigate · C** — Confirm caller with the workload's credential context, object ARN and exact action. Check bucket and identity policies, applicable boundaries and KMS key policy. Compare the failing key with an approved known-good key. Don't grant s3:* or make the bucket public.

**Rollback** — Restore prior narrow policy if the new grant widens access or fails.

**Verify** — Perform a controlled read of an approved test object and negative test another prefix.

**Prevent** — Test ListBucket and GetObject separately in policy review.

[troubleshoot 403 errors](https://docs.aws.amazon.com/AmazonS3/latest/userguide/troubleshoot-403-errors.html) · [bucket policies](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-policies.html) · [UsingKMSEncryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html) · [API_GetObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObject.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)

## Case ST403

[ST403 · A recently uploaded object appears missing to the application.](../interview-questions/aws-s3-scenarios-and-tricky.md#st403)

**Scope** — Uploader reports successful completion; consuming app receives 404 or an unexpected 403.

**P · Evidence command**

```bash
aws s3api list-object-versions --profile lab --region ap-south-2 --bucket "${BUCKET:?set bucket}" --prefix "${KEY:?set exact key prefix}" --max-items 20
```

**Interpret** — Compare exact keys and current-version/delete-marker indicators; limited pagination is not proof of complete history.

**Mitigate · C** — Confirm successful upload response, exact bucket/Region/key, URL encoding case and version. Check whether a delete marker became current, and whether a cache or replica is being used. S3 strong consistency rules out expected eventual listing delay for completed writes to the same bucket.

**Rollback** — Return to the last known-good key or version reference; preserve the uploaded object.

**Verify** — Verify correct source object and an approved fetch through the real client path.

**Prevent** — Record object version/key in deployment or application metadata.

[consistency](https://aws.amazon.com/s3/consistency/) · [API_GetObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObject.html) · [API_HeadObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_HeadObject.html) · [object keys](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-keys.html) · [list object versions](https://docs.aws.amazon.com/cli/latest/reference/s3api/list-object-versions.html)

## Case ST404

[ST404 · Someone accidentally overwrote a production artifact.](../interview-questions/aws-s3-scenarios-and-tricky.md#st404)

**Scope** — Deployment points to a mutable key and the currently served object differs from trusted release metadata.

**P · Evidence command**

```bash
aws s3api list-object-versions --profile lab --region ap-south-2 --bucket "${BUCKET:?set approved bucket}" --prefix "${KEY:?set exact key prefix}" --max-items 20
```

**Interpret** — Find candidate good version; verify exact key and version checksum independently.

**Mitigate · C** — Freeze further writes using approved controls. Identify previous version IDs and retrieve the known-good artifact for isolated validation. Restore under a new key or promote only after approval, preserving both versions for incident review. If no retained version exists, locate an independent trusted artifact source.

**Rollback** — Revert the release pointer to verified prior content; retain both versions.

**Verify** — Validate checksum, application behavior and expected release version.

**Prevent** — Prefer unique immutable artifact keys and enable appropriate version retention.

[Versioning](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html) · [DeleteMarker](https://docs.aws.amazon.com/AmazonS3/latest/userguide/DeleteMarker.html) · [checking object integrity](https://docs.aws.amazon.com/AmazonS3/latest/userguide/checking-object-integrity.html) · [API_GetObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObject.html) · [list object versions](https://docs.aws.amazon.com/cli/latest/reference/s3api/list-object-versions.html)

## Case ST405

[ST405 · A versioned object was deleted by mistake.](../interview-questions/aws-s3-scenarios-and-tricky.md#st405)

**Scope** — The application gets NotFound for a formerly present key; versioning was reportedly enabled.

**P · Evidence command**

```bash
aws s3api list-object-versions --profile lab --region ap-south-2 --bucket "${BUCKET:?set approved bucket}" --prefix "${KEY:?set exact key prefix}" --max-items 20
```

**Interpret** — Review exact-key delete markers, IsLatest, dates and VersionId.

**Mitigate · C** — Inspect current delete marker and historical versions with an authorized identity. Confirm good content exists, retention and legal hold constraints. Recover to a separate safe key or arrange an approved promotion; don't blindly remove delete markers or version IDs. If lifecycle removed historical data check replica or backup.

**Rollback** — Revert consuming application pointer if restore fails; retain all candidate versions.

**Verify** — Check validated version and application reads.

**Prevent** — Restrict version deletion, retain tested recovery copies and periodically rehearse restore.

[Versioning](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html) · [DeleteMarker](https://docs.aws.amazon.com/AmazonS3/latest/userguide/DeleteMarker.html) · [lifecycle expire general considerations](https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-expire-general-considerations.html) · [object lock](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html) · [VersionSuspendedBehavior](https://docs.aws.amazon.com/AmazonS3/latest/userguide/VersionSuspendedBehavior.html) · [list object versions](https://docs.aws.amazon.com/cli/latest/reference/s3api/list-object-versions.html)

## Case ST406

[ST406 · SSE-KMS objects suddenly fail to download.](../interview-questions/aws-s3-scenarios-and-tricky.md#st406)

**Scope** — Unencrypted or SSE-S3 objects still read; a known SSE-KMS object fails.

**P · Evidence command**

```bash
aws kms describe-key --profile lab --region ap-south-2 --key-id "${KMS_KEY_ID:?set approved key ID}"
```

**Interpret** — Inspect enabled state and key metadata; key policy and access grants are separate evidence.

**Mitigate · C** — Check the specific object's encryption and KMS key ID through authorized metadata, IAM and key policy, key state and cross-account restrictions. Review existing audit events for denied Decrypt operations. Restore only required access or key availability through the owner; never replace encryption with public access.

**Rollback** — Undo any excessive grant or restore approved earlier role policy if diagnosis is wrong.

**Verify** — Read a non-sensitive approved object encrypted by the same key and test deny for unrelated roles.

**Prevent** — Track key dependencies and test key access during role or key policy changes.

[UsingKMSEncryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html) · [troubleshoot 403 errors](https://docs.aws.amazon.com/AmazonS3/latest/userguide/troubleshoot-403-errors.html) · [replication config for kms objects](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-config-for-kms-objects.html) · [describe key](https://docs.aws.amazon.com/cli/latest/reference/kms/describe-key.html)

## Case ST407

[ST407 · A private CloudFront site returns S3 403 errors.](../interview-questions/aws-s3-scenarios-and-tricky.md#st407)

**Scope** — CloudFront returns an error after switching origins or policies.

**P · Evidence command**

```bash
aws cloudfront get-distribution --profile lab --id "${DISTRIBUTION_ID:?set approved distribution ID}"
```

**Interpret** — Inspect origins and OAC ID; don't expose returned configuration publicly.

**Mitigate · C** — Check the distribution's actual origin type, origin access control signing behavior, bucket policy for the CloudFront service principal scoped to distribution ARN, object key and KMS policy if applicable. Confirm viewer error cache and origin response; keep S3 Block Public Access on.

**Rollback** — Restore previous working origin configuration without exposing the bucket.

**Verify** — Fetch approved object via CloudFront and verify direct anonymous S3 access remains denied.

**Prevent** — Test origin permissions and root-object behavior during infrastructure changes.

[private content restricting access to s3](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html) · [access control block public access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html) · [WebsiteHosting](https://docs.aws.amazon.com/AmazonS3/latest/userguide/WebsiteHosting.html) · [troubleshoot 403 errors](https://docs.aws.amazon.com/AmazonS3/latest/userguide/troubleshoot-403-errors.html) · [UsingKMSEncryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html) · [get distribution](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/get-distribution.html)

## Case ST408

[ST408 · CloudFront serves an old S3 file after a successful update.](../interview-questions/aws-s3-scenarios-and-tricky.md#st408)

**Scope** — Origin has the new version but viewers report stale asset content.

**P · Evidence command**

```bash
aws s3api head-object --profile lab --region ap-south-2 --bucket "${BUCKET:?set approved bucket}" --key "${KEY:?set approved key}"
```

**Interpret** — Compare ETag, VersionId, LastModified and CacheControl; cache state is separate.

**Mitigate · C** — Confirm exact object key/version and metadata directly with approved origin access. Inspect CDN cache behavior, TTL, query keys and response headers. Prefer versioned asset URLs for deployments; use a narrowly scoped invalidation only with approval when required.

**Rollback** — Restore previous release manifest or asset key if the new asset is incompatible.

**Verify** — Verify content from approved viewer path after cache behavior and origin update.

**Prevent** — Use immutable asset naming and release manifest tests.

[consistency](https://aws.amazon.com/s3/consistency/) · [private content restricting access to s3](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html) · [UsingMetadata](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingMetadata.html) · [Expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html) · [head object](https://docs.aws.amazon.com/cli/latest/reference/s3api/head-object.html)

## Case ST409

[ST409 · A signed upload link works on a server but fails in the browser.](../interview-questions/aws-s3-scenarios-and-tricky.md#st409)

**Scope** — Backend-generated PUT URL returns error from browser; server-side request may work.

**P · Evidence command**

```bash
aws s3api get-bucket-cors --profile lab --region ap-south-2 --bucket "${BUCKET:?set approved bucket}"
```

**Interpret** — Compare allowed origins, methods and headers; never paste presigned URL into logs.

**Mitigate · C** — Separate browser preflight failure from S3 signature or authorization response. Compare exact URL, HTTP method and signed headers, original credential lifetime, clock skew, and bucket CORS allowed origin, method and headers. Do not log the signed URL or copy it into a ticket. Correct the specific CORS or signing mismatch.

**Rollback** — Return to previous approved upload path, not a public bucket policy.

**Verify** — Verify from the intended browser origin, validate object content and deny unrelated origin or authorization as applicable.

**Prevent** — Test signed headers and CORS independently during deployments.

[using presigned url](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html) · [cors](https://docs.aws.amazon.com/AmazonS3/latest/userguide/cors.html) · [troubleshoot 403 errors](https://docs.aws.amazon.com/AmazonS3/latest/userguide/troubleshoot-403-errors.html) · [get bucket cors](https://docs.aws.amazon.com/cli/latest/reference/s3api/get-bucket-cors.html)

## Case ST410

[ST410 · An upload via presigned URL expires earlier than expected.](../interview-questions/aws-s3-scenarios-and-tricky.md#st410)

**Scope** — A link generated for a temporary role starts failing before the intended expiration.

**P · Evidence command**

```bash
aws sts get-caller-identity --profile lab
```

**Interpret** — Confirms identity only; signing session expiration must be inspected from approved application evidence.

**Mitigate · C** — Check original signing credentials and effective expiry; the shorter credential lifetime may terminate access first. Review exact service error and signature age or network restrictions. Generate a new short-lived link only through the authorized application; do not expose long-lived credentials.

**Rollback** — Return to standard authenticated upload workflow if the new approved link fails.

**Verify** — Use a permitted test object and verify expiry and authorization behavior.

**Prevent** — Set URL lifetimes below credential expiry and avoid distributing long-lived links.

[using presigned url](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html) · [troubleshoot 403 errors](https://docs.aws.amazon.com/AmazonS3/latest/userguide/troubleshoot-403-errors.html) · [amazon s3 policy keys](https://docs.aws.amazon.com/AmazonS3/latest/userguide/amazon-s3-policy-keys.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)

## Case ST411

[ST411 · Incomplete multipart uploads are causing rising S3 bills.](../interview-questions/aws-s3-scenarios-and-tricky.md#st411)

**Scope** — Storage cost grows though completed object sizes remain steady.

**P · Evidence command**

```bash
aws s3api list-multipart-uploads --profile lab --region ap-south-2 --bucket "${BUCKET:?set approved bucket}" --max-items 20
```

**Interpret** — Review Initiated timestamps and keys, paginate with approved scope before drawing totals.

**Mitigate · C** — Inspect existing multipart upload listings and compare age and key prefix with application transfer logs. Confirm which uploads are abandoned rather than active. Propose narrowly scoped lifecycle cleanup after owner review, leaving recoverable uploads intact.

**Rollback** — Do not abort active uploads; roll back the proposed lifecycle before it affects new legitimate transfers.

**Verify** — Verify completed uploads remain valid and billing trends improve after cleanup.

**Prevent** — Configure appropriate abort-incomplete rules and transfer failure handling.

[mpuoverview](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html) · [object lifecycle mgmt](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html) · [pricing](https://aws.amazon.com/s3/pricing/) · [list multipart uploads](https://docs.aws.amazon.com/cli/latest/reference/s3api/list-multipart-uploads.html)

## Case ST412

[ST412 · A Glacier-archived file cannot be downloaded.](../interview-questions/aws-s3-scenarios-and-tricky.md#st412)

**Scope** — A user requests a file in a storage class that may need restoration.

**P · Evidence command**

```bash
aws s3api head-object --profile lab --region ap-south-2 --bucket "${BUCKET:?set approved bucket}" --key "${KEY:?set approved key}"
```

**Interpret** — Inspect StorageClass and Restore response fields; don't interpret absent Restore as guaranteed immediate access.

**Mitigate · C** — Inspect storage class and restore status; confirm archive tier and recovery time objective. For Flexible Retrieval or Deep Archive, arrange an approved restore with appropriate retrieval option and retention duration, explaining cost and expected delay. Glacier Instant Retrieval behaves differently.

**Rollback** — Preserve original archived object, do not alter lifecycle/delete it to force access.

**Verify** — After restore completion verify permitted retrieval, content checksum and temporary restored-copy expiry.

**Prevent** — Document restore time by data class and rehearse important restores.

[restoring objects](https://docs.aws.amazon.com/AmazonS3/latest/userguide/restoring-objects.html) · [storage class intro](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html) · [pricing](https://aws.amazon.com/s3/pricing/) · [API_GetObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObject.html) · [head object](https://docs.aws.amazon.com/cli/latest/reference/s3api/head-object.html)

## Case ST413

[ST413 · A replication destination lacks objects that exist in the source.](../interview-questions/aws-s3-scenarios-and-tricky.md#st413)

**Scope** — Destination reads fail for certain source keys.

**P · Evidence command**

```bash
aws s3api get-bucket-replication --profile lab --region ap-south-2 --bucket "${BUCKET:?set approved source bucket}"
```

**Interpret** — Check role, status, filters and destination; object-level replication status from HEAD is needed separately.

**Mitigate · C** — Check source and destination bucket/version, matching replication rule and status on each failing object; verify encryption, role and destination permissions. Distinguish historical objects created before live replication from failed or pending ones. Arrange approved batch replication or recover from a verified copy if necessary.

**Rollback** — Restore prior configuration if unintended copying or access occurs; avoid blindly duplicating protected data.

**Verify** — Verify intended versions and checksum in destination plus cross-account recovery access.

**Prevent** — Monitor replication status and test actual failover.

[replication](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication.html) · [replication status](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-status.html) · [replication requirements](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-requirements.html) · [replication config for kms objects](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-config-for-kms-objects.html) · [get bucket replication](https://docs.aws.amazon.com/cli/latest/reference/s3api/get-bucket-replication.html)

## Case ST414

[ST414 · A Lambda triggered by S3 repeatedly processes the same object.](../interview-questions/aws-s3-scenarios-and-tricky.md#st414)

**Scope** — Repeated event invocations lead to duplicate records or unexpected charges.

**P · Evidence command**

```bash
aws s3api get-bucket-notification-configuration --profile lab --region ap-south-2 --bucket "${BUCKET:?set approved bucket}"
```

**Interpret** — Check event types, destinations, key filters and possible self-triggering paths.

**Mitigate · C** — Inspect event type, source key/version and sequencer alongside consumer logs. Determine duplicate delivery, retry or feedback loop from outputs written to the triggering prefix. Add idempotent processing and separate input/output prefixes; pause only the affected approved workflow if necessary.

**Rollback** — Restore prior notification filter or consumer rollout if unrelated processing stops.

**Verify** — Inject a synthetic duplicate event in an isolated test and verify one business result with successful intended events.

**Prevent** — Use idempotency and destination retry/failure monitoring.

[EventNotifications](https://docs.aws.amazon.com/AmazonS3/latest/userguide/EventNotifications.html) · [notification content structure](https://docs.aws.amazon.com/AmazonS3/latest/userguide/notification-content-structure.html) · [get bucket notification configuration](https://docs.aws.amazon.com/cli/latest/reference/s3api/get-bucket-notification-configuration.html)

## Case ST415

[ST415 · A lifecycle change could delete versions needed for recovery.](../interview-questions/aws-s3-scenarios-and-tricky.md#st415)

**Scope** — A rule review reveals broadly scoped expiry or noncurrent expiration.

**P · Evidence command**

```bash
aws s3api get-bucket-lifecycle-configuration --profile lab --region ap-south-2 --bucket "${BUCKET:?set approved bucket}"
```

**Interpret** — Inspect status, filters, expiration, noncurrent expiration and transition actions.

**Mitigate · C** — Inspect rule status, prefixes/tags, versioning and retention requirements. Determine objects/versions in scope using existing inventory and sample version listings. Escalate before destructive work, disable or narrow the risky rule under change control where safe, and preserve recovery copies. Prior permanent expiration cannot be undone by disabling the rule.

**Rollback** — Restore the reviewed prior rule only if it meets retention policy.

**Verify** — Check representative versions remain available and next scheduled lifecycle actions match approved scope.

**Prevent** — Peer review expiry rules with versioned recovery tests.

[object lifecycle mgmt](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html) · [lifecycle expire general considerations](https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-expire-general-considerations.html) · [object lock](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html) · [Versioning](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html) · [get bucket lifecycle configuration](https://docs.aws.amazon.com/cli/latest/reference/s3api/get-bucket-lifecycle-configuration.html)

## Case ST416

[ST416 · A bucket accidentally becomes publicly readable.](../interview-questions/aws-s3-scenarios-and-tricky.md#st416)

**Scope** — A verified finding indicates unintended anonymous access.

**P · Evidence command**

```bash
aws s3api get-public-access-block --profile lab --region ap-south-2 --bucket "${BUCKET:?set approved bucket}"
```

**Interpret** — Check bucket-level settings; account and organization settings and policy/ACL also affect effective exposure.

**Mitigate · C** — Scope exact exposure and data classification; notify designated incident owner. Identify public bucket policy/ACL and effective Block Public Access settings. Implement an approved minimal containment restoring private access and preserve audit evidence. Do not disable unrelated clients blindly without coordination.

**Rollback** — Restore only an approved safe policy if legitimate services fail, never reopen accidental exposure.

**Verify** — Verify intended role still reads and an anonymous request to a safe test key is denied.

**Prevent** — Enable guardrails, access reviews and alarmed findings.

[access control block public access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html) · [bucket policies](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-policies.html) · [about object ownership](https://docs.aws.amazon.com/AmazonS3/latest/userguide/about-object-ownership.html) · [cloudtrail logging s3 info](https://docs.aws.amazon.com/AmazonS3/latest/userguide/cloudtrail-logging-s3-info.html) · [get public access block](https://docs.aws.amazon.com/cli/latest/reference/s3api/get-public-access-block.html)

## Case ST417

[ST417 · A storage cost spike follows a deployment change.](../interview-questions/aws-s3-scenarios-and-tricky.md#st417)

**Scope** — S3 bill increases after releases; no obvious user traffic increase.

**P · Evidence command**

```bash
aws s3api get-bucket-versioning --profile lab --region ap-south-2 --bucket "${BUCKET:?set approved bucket}"
```

**Interpret** — Establish current versioning state; use existing inventory and billing details to quantify retained data.

**Mitigate · C** — Compare billing categories and existing inventory/storage metrics. Check old artifact versions, incomplete multipart parts, retrieval and transition operations, endpoint/data transfer and KMS requests. Propose concrete changes with current regional estimates and approved retention rules.

**Rollback** — Revert new lifecycle or application transfer change if it harms required access; do not permanently delete data for diagnosis.

**Verify** — Verify bill trends over sufficient time and perform recovery tests.

**Prevent** — Review release artifact lifecycle and transfer cost before rollout.

[pricing](https://aws.amazon.com/s3/pricing/) · [storage class intro](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html) · [storage inventory](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-inventory.html) · [object lifecycle mgmt](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html) · [mpuoverview](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html) · [bucket key](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-key.html) · [get bucket versioning](https://docs.aws.amazon.com/cli/latest/reference/s3api/get-bucket-versioning.html)

## Case ST418

[ST418 · An uploaded file has an unexpected integrity checksum.](../interview-questions/aws-s3-scenarios-and-tricky.md#st418)

**Scope** — A deployment artifact hash does not match expected build output.

**P · Evidence command**

```bash
aws s3api head-object --profile lab --region ap-south-2 --bucket "${BUCKET:?set approved bucket}" --key "${KEY:?set approved key}" --checksum-mode ENABLED
```

**Interpret** — Compare checksum algorithm/type and metadata; encrypted objects can require extra KMS permission to return checksums.

**Mitigate · C** — Confirm source file, key, version, algorithm and checksum type. Distinguish composite multipart checksums from full-object hashes, and do not rely on arbitrary ETag equality. Quarantine the disputed artifact through approved workflow and rebuild or fetch a known-good copy. Preserve evidence for review.

**Rollback** — Restore previous trusted artifact pointer; do not overwrite disputed evidence.

**Verify** — Verify expected checksum and artifact behavior from a controlled read.

**Prevent** — Record trusted checksum and immutable version ID in release metadata.

[checking object integrity](https://docs.aws.amazon.com/AmazonS3/latest/userguide/checking-object-integrity.html) · [mpuoverview](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html) · [UsingMetadata](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingMetadata.html) · [API_HeadObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_HeadObject.html) · [head object](https://docs.aws.amazon.com/cli/latest/reference/s3api/head-object.html)
