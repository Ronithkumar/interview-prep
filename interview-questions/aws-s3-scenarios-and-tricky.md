# AWS S3 · 33 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/aws-s3.md) · [Concepts](aws-s3.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Access, encryption and private publishing](#topic-1) · 10 questions · [Scenarios](#st401) / [Tricky questions](#st501)
- [2. Object integrity and recovery](#topic-2) · 8 questions · [Scenarios](#st403) / [Tricky questions](#st502)
- [3. Direct uploads and browser behavior](#topic-3) · 4 questions · [Scenarios](#st409) / [Tricky questions](#st508)
- [4. Lifecycle, classes, replication and cost](#topic-4) · 9 questions · [Scenarios](#st411) / [Tricky questions](#st507)
- [5. Asynchronous processing](#topic-5) · 2 questions · [Scenarios](#st414) / [Tricky questions](#st512)

<a name="topic-1"></a>
## 1. Access, encryption and private publishing

**Scenarios**

<a name="st401"></a>
### 1. Only one prefix returns 403. What next?

**Situation and task**

One key prefix fails while the same caller can read another prefix.

**Action**

I’d compare object keys, caller, policy conditions, encryption and endpoint policy with a working prefix. I’d correct a verified resource-scope mismatch without making the bucket public.

**Result to verify**

I’d confirm the intended role reads the approved object while unrelated access stays denied.

**Rollback boundary**

I’d restore the saved policy if the intended prefix still fails or other prefixes become readable.

**Follow-up — What if the failing object uses a different KMS key?**

Check permission and key state for that key, not just bucket settings.

**Prevent recurrence**

I’d retain a prefix-specific test.

[Commands and interpretation](../cheatsheets/aws-s3.md#case-st401)

*References:* P0 · Original scenario · [troubleshoot 403 errors](https://docs.aws.amazon.com/AmazonS3/latest/userguide/troubleshoot-403-errors.html) · [amazon s3 policy keys](https://docs.aws.amazon.com/AmazonS3/latest/userguide/amazon-s3-policy-keys.html) · [UsingKMSEncryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html) · [API_GetObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObject.html) · [gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html) · [head object](https://docs.aws.amazon.com/cli/latest/reference/s3api/head-object.html)

<a name="st402"></a>
### 2. An EC2 workload can list a bucket but cannot download an object.

**Situation and task**

A previously functioning download fails with AccessDenied; listing still works.

**Action**

Confirm caller with the workload's credential context, object ARN and exact action. Check bucket and identity policies, applicable boundaries and KMS key policy. Compare the failing key with an approved known-good key. Don't grant s3:* or make the bucket public.

**Result to verify**

Perform a controlled read of an approved test object and negative test another prefix.

**Rollback boundary**

Restore prior narrow policy if the new grant widens access or fails.

**Follow-up — Which ARN should ListBucket target?**

The bucket ARN without the object suffix.

**Prevent recurrence**

Test ListBucket and GetObject separately in policy review.

[Commands and interpretation](../cheatsheets/aws-s3.md#case-st402)

*References:* P0 · Original scenario · [troubleshoot 403 errors](https://docs.aws.amazon.com/AmazonS3/latest/userguide/troubleshoot-403-errors.html) · [bucket policies](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-policies.html) · [UsingKMSEncryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html) · [API_GetObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObject.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)

<a name="st406"></a>
### 3. SSE-KMS objects suddenly fail to download.

**Situation and task**

Unencrypted or SSE-S3 objects still read; a known SSE-KMS object fails.

**Action**

Check the specific object's encryption and KMS key ID through authorized metadata, IAM and key policy, key state and cross-account restrictions. Review existing audit events for denied Decrypt operations. Restore only required access or key availability through the owner; never replace encryption with public access.

**Result to verify**

Read a non-sensitive approved object encrypted by the same key and test deny for unrelated roles.

**Rollback boundary**

Undo any excessive grant or restore approved earlier role policy if diagnosis is wrong.

**Follow-up — Can an object encrypted under a deleted KMS key just be decrypted using a new key?**

No; access depends on usable original key material and valid recovery path.

**Prevent recurrence**

Track key dependencies and test key access during role or key policy changes.

[Commands and interpretation](../cheatsheets/aws-s3.md#case-st406)

*References:* P0 · Original scenario · [UsingKMSEncryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html) · [troubleshoot 403 errors](https://docs.aws.amazon.com/AmazonS3/latest/userguide/troubleshoot-403-errors.html) · [replication config for kms objects](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-config-for-kms-objects.html) · [describe key](https://docs.aws.amazon.com/cli/latest/reference/kms/describe-key.html)

<a name="st407"></a>
### 4. A private CloudFront site returns S3 403 errors.

**Situation and task**

CloudFront returns an error after switching origins or policies.

**Action**

Check the distribution's actual origin type, origin access control signing behavior, bucket policy for the CloudFront service principal scoped to distribution ARN, object key and KMS policy if applicable. Confirm viewer error cache and origin response; keep S3 Block Public Access on.

**Result to verify**

Fetch approved object via CloudFront and verify direct anonymous S3 access remains denied.

**Rollback boundary**

Restore previous working origin configuration without exposing the bucket.

**Follow-up — Can OAC authenticate to an S3 website endpoint?**

No.

**Prevent recurrence**

Test origin permissions and root-object behavior during infrastructure changes.

[Commands and interpretation](../cheatsheets/aws-s3.md#case-st407)

*References:* P0 · Original scenario · [private content restricting access to s3](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html) · [access control block public access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html) · [WebsiteHosting](https://docs.aws.amazon.com/AmazonS3/latest/userguide/WebsiteHosting.html) · [troubleshoot 403 errors](https://docs.aws.amazon.com/AmazonS3/latest/userguide/troubleshoot-403-errors.html) · [UsingKMSEncryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html) · [get distribution](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/get-distribution.html)

<a name="st416"></a>
### 5. A bucket accidentally becomes publicly readable.

**Situation and task**

A verified finding indicates unintended anonymous access.

**Action**

Scope exact exposure and data classification; notify designated incident owner. Identify public bucket policy/ACL and effective Block Public Access settings. Implement an approved minimal containment restoring private access and preserve audit evidence. Do not disable unrelated clients blindly without coordination.

**Result to verify**

Verify intended role still reads and an anonymous request to a safe test key is denied.

**Rollback boundary**

Restore only an approved safe policy if legitimate services fail, never reopen accidental exposure.

**Follow-up — Does encryption at rest mean a public object is private?**

No; authorized public retrieval may return decrypted content.

**Prevent recurrence**

Enable guardrails, access reviews and alarmed findings.

[Commands and interpretation](../cheatsheets/aws-s3.md#case-st416)

*References:* P0 · Original scenario · [access control block public access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html) · [bucket policies](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-policies.html) · [about object ownership](https://docs.aws.amazon.com/AmazonS3/latest/userguide/about-object-ownership.html) · [cloudtrail logging s3 info](https://docs.aws.amazon.com/AmazonS3/latest/userguide/cloudtrail-logging-s3-info.html) · [get public access block](https://docs.aws.amazon.com/cli/latest/reference/s3api/get-public-access-block.html)

**Tricky questions**

<a name="st501"></a>
### 6. Does 403 prove the key exists?

**Interview answer**

No. A missing key can also yield 403 if the requester lacks appropriate list permission. I first confirm the exact bucket and case-sensitive key with an authorized identity and check whether the caller is allowed to list. A 403 may also indicate a real permission or encryption failure. I never rely on status alone to assume that confidential data exists.

**Follow-up — What is the usual missing-object response when the caller has applicable ListBucket permission?**

404 Not Found.

*References:* P1 · Documentation-based · [API_GetObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObject.html) · [API_HeadObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_HeadObject.html) · [troubleshoot 403 errors](https://docs.aws.amazon.com/AmazonS3/latest/userguide/troubleshoot-403-errors.html)

<a name="st503"></a>
### 7. Does a bucket policy allowing GetObject override an explicit deny?

**Interview answer**

No. An explicit deny in an applicable policy takes precedence over an allow. I check the actual caller, bucket and identity policies, applicable organizational controls, permissions boundaries and endpoint restrictions. The goal is to find the specific denying condition, not to attach more broad permissions until something works.

**Follow-up — Can two allows cancel a deny?**

No.

*References:* P1 · Documentation-based · [reference_policies_evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html) · [troubleshoot 403 errors](https://docs.aws.amazon.com/AmazonS3/latest/userguide/troubleshoot-403-errors.html)

<a name="st504"></a>
### 8. Does turning on default encryption retroactively encrypt all old objects with the new key?

**Interview answer**

No. The default applies to new writes. Existing objects retain their existing encryption state unless they are rewritten or copied through an approved process. I inventory affected objects and versions and plan any re-encryption carefully, because a rewrite can create new versions and affect metadata, cost or downstream triggers.

**Follow-up — Will a new default KMS key decrypt an object encrypted using an old key?**

No.

*References:* P1 · Documentation-based · [UsingEncryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingEncryption.html) · [UsingKMSEncryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html)

<a name="st509"></a>
### 9. Can you use CloudFront OAC with an S3 static website endpoint?

**Interview answer**

No. An S3 website endpoint is configured as a custom origin and cannot use S3 Origin Access Control. If I want CloudFront to authenticate to a private bucket, I use the regular S3 REST origin with OAC and configure appropriate default-root or routing behavior separately. I verify direct anonymous access stays denied.

**Follow-up — Does the S3 website endpoint support HTTPS directly?**

No.

*References:* P1 · Documentation-based · [private content restricting access to s3](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html) · [WebsiteHosting](https://docs.aws.amazon.com/AmazonS3/latest/userguide/WebsiteHosting.html)

<a name="st513"></a>
### 10. Does S3 Block Public Access prevent all cross-account requests?

**Interview answer**

No. It is intended to block or restrict public access, and a bucket may still allow a specific trusted external principal through compatible policy. The actual result depends on all effective settings, policy and other authorization layers. If a cross-account read fails, I inspect the exact principal and policy instead of turning Block Public Access off.

**Follow-up — Can a broadly public policy trigger RestrictPublicBuckets limitations for cross-account access?**

Yes; inspect whether the policy is deemed public.

*References:* P1 · Documentation-based · [access control block public access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html) · [bucket policies](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-policies.html)

<a name="topic-2"></a>
## 2. Object integrity and recovery

**Scenarios**

<a name="st403"></a>
### 11. A recently uploaded object appears missing to the application.

**Situation and task**

Uploader reports successful completion; consuming app receives 404 or an unexpected 403.

**Action**

Confirm successful upload response, exact bucket/Region/key, URL encoding case and version. Check whether a delete marker became current, and whether a cache or replica is being used. S3 strong consistency rules out expected eventual listing delay for completed writes to the same bucket.

**Result to verify**

Verify correct source object and an approved fetch through the real client path.

**Rollback boundary**

Return to the last known-good key or version reference; preserve the uploaded object.

**Follow-up — Could an incomplete multipart upload be visible as a completed object?**

No; it appears only once completed.

**Prevent recurrence**

Record object version/key in deployment or application metadata.

[Commands and interpretation](../cheatsheets/aws-s3.md#case-st403)

*References:* P0 · Original scenario · [consistency](https://aws.amazon.com/s3/consistency/) · [API_GetObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObject.html) · [API_HeadObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_HeadObject.html) · [object keys](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-keys.html) · [list object versions](https://docs.aws.amazon.com/cli/latest/reference/s3api/list-object-versions.html)

<a name="st404"></a>
### 12. Someone accidentally overwrote a production artifact.

**Situation and task**

Deployment points to a mutable key and the currently served object differs from trusted release metadata.

**Action**

Freeze further writes using approved controls. Identify previous version IDs and retrieve the known-good artifact for isolated validation. Restore under a new key or promote only after approval, preserving both versions for incident review. If no retained version exists, locate an independent trusted artifact source.

**Result to verify**

Validate checksum, application behavior and expected release version.

**Rollback boundary**

Revert the release pointer to verified prior content; retain both versions.

**Follow-up — Should you permanently delete the bad version to recover?**

No; preserve evidence and use a controlled restore.

**Prevent recurrence**

Prefer unique immutable artifact keys and enable appropriate version retention.

[Commands and interpretation](../cheatsheets/aws-s3.md#case-st404)

*References:* P0 · Original scenario · [Versioning](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html) · [DeleteMarker](https://docs.aws.amazon.com/AmazonS3/latest/userguide/DeleteMarker.html) · [checking object integrity](https://docs.aws.amazon.com/AmazonS3/latest/userguide/checking-object-integrity.html) · [API_GetObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObject.html) · [list object versions](https://docs.aws.amazon.com/cli/latest/reference/s3api/list-object-versions.html)

<a name="st405"></a>
### 13. A versioned object was deleted by mistake.

**Situation and task**

The application gets NotFound for a formerly present key; versioning was reportedly enabled.

**Action**

Inspect current delete marker and historical versions with an authorized identity. Confirm good content exists, retention and legal hold constraints. Recover to a separate safe key or arrange an approved promotion; don't blindly remove delete markers or version IDs. If lifecycle removed historical data check replica or backup.

**Result to verify**

Check validated version and application reads.

**Rollback boundary**

Revert consuming application pointer if restore fails; retain all candidate versions.

**Follow-up — What if versioning was suspended at deletion time?**

Null-version behavior may differ; inspect history rather than assume previous versions survive.

**Prevent recurrence**

Restrict version deletion, retain tested recovery copies and periodically rehearse restore.

[Commands and interpretation](../cheatsheets/aws-s3.md#case-st405)

*References:* P0 · Original scenario · [Versioning](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html) · [DeleteMarker](https://docs.aws.amazon.com/AmazonS3/latest/userguide/DeleteMarker.html) · [lifecycle expire general considerations](https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-expire-general-considerations.html) · [object lock](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html) · [VersionSuspendedBehavior](https://docs.aws.amazon.com/AmazonS3/latest/userguide/VersionSuspendedBehavior.html) · [list object versions](https://docs.aws.amazon.com/cli/latest/reference/s3api/list-object-versions.html)

<a name="st408"></a>
### 14. CloudFront serves an old S3 file after a successful update.

**Situation and task**

Origin has the new version but viewers report stale asset content.

**Action**

Confirm exact object key/version and metadata directly with approved origin access. Inspect CDN cache behavior, TTL, query keys and response headers. Prefer versioned asset URLs for deployments; use a narrowly scoped invalidation only with approval when required.

**Result to verify**

Verify content from approved viewer path after cache behavior and origin update.

**Rollback boundary**

Restore previous release manifest or asset key if the new asset is incompatible.

**Follow-up — Does S3 strong consistency guarantee an edge cache refresh?**

No.

**Prevent recurrence**

Use immutable asset naming and release manifest tests.

[Commands and interpretation](../cheatsheets/aws-s3.md#case-st408)

*References:* P0 · Original scenario · [consistency](https://aws.amazon.com/s3/consistency/) · [private content restricting access to s3](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html) · [UsingMetadata](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingMetadata.html) · [Expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html) · [head object](https://docs.aws.amazon.com/cli/latest/reference/s3api/head-object.html)

<a name="st418"></a>
### 15. An uploaded file has an unexpected integrity checksum.

**Situation and task**

A deployment artifact hash does not match expected build output.

**Action**

Confirm source file, key, version, algorithm and checksum type. Distinguish composite multipart checksums from full-object hashes, and do not rely on arbitrary ETag equality. Quarantine the disputed artifact through approved workflow and rebuild or fetch a known-good copy. Preserve evidence for review.

**Result to verify**

Verify expected checksum and artifact behavior from a controlled read.

**Rollback boundary**

Restore previous trusted artifact pointer; do not overwrite disputed evidence.

**Follow-up — Is ETag always MD5 of bytes?**

No.

**Prevent recurrence**

Record trusted checksum and immutable version ID in release metadata.

[Commands and interpretation](../cheatsheets/aws-s3.md#case-st418)

*References:* P0 · Original scenario · [checking object integrity](https://docs.aws.amazon.com/AmazonS3/latest/userguide/checking-object-integrity.html) · [mpuoverview](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html) · [UsingMetadata](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingMetadata.html) · [API_HeadObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_HeadObject.html) · [head object](https://docs.aws.amazon.com/cli/latest/reference/s3api/head-object.html)

**Tricky questions**

<a name="st502"></a>
### 16. Is S3 always eventually consistent?

**Interview answer**

No. S3 offers strong read-after-write and list consistency on successful object writes and deletes. If an application sees an older object, I check the exact key/version, cache and whether it is reading an asynchronously replicated destination. I wouldn't insert arbitrary wait-and-retry logic just to solve supposed eventual consistency on the same bucket.

**Follow-up — Does asynchronous cross-region replication guarantee immediate visibility in the destination?**

No.

*References:* P1 · Documentation-based · [consistency](https://aws.amazon.com/s3/consistency/) · [Welcome](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html) · [replication](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication.html)

<a name="st505"></a>
### 17. Does versioning prevent all object deletion?

**Interview answer**

No. Versioning normally retains earlier versions after ordinary deletes, but authorized permanent version deletion and lifecycle expiration can remove them. Suspended buckets also have special null-version behavior. If retention must resist deletion, I consider Object Lock and independent backup controls, and I validate recovery through an actual approved test.

**Follow-up — Is a delete marker the file's content?**

No; it represents the current deleted state.

*References:* P1 · Documentation-based · [Versioning](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html) · [object lock](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html) · [lifecycle expire general considerations](https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-expire-general-considerations.html) · [VersionSuspendedBehavior](https://docs.aws.amazon.com/AmazonS3/latest/userguide/VersionSuspendedBehavior.html)

<a name="st506"></a>
### 18. Is a multipart ETag always the MD5 checksum of the full object?

**Interview answer**

No. For multipart uploads and some encryption configurations the ETag is not a simple MD5 of whole-object content. I use a supported explicit checksum algorithm and correct checksum type, and compare it with trusted expected data. ETags can still provide a useful opaque identity token for supported conditional requests; that does not make them a universal checksum.

**Follow-up — Can you compare a composite checksum against a full-object hash directly?**

No, use matching algorithm and checksum type.

*References:* P1 · Documentation-based · [checking object integrity](https://docs.aws.amazon.com/AmazonS3/latest/userguide/checking-object-integrity.html) · [mpuoverview](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html) · [UsingMetadata](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingMetadata.html)

<a name="topic-3"></a>
## 3. Direct uploads and browser behavior

**Scenarios**

<a name="st409"></a>
### 19. A signed upload link works on a server but fails in the browser.

**Situation and task**

Backend-generated PUT URL returns error from browser; server-side request may work.

**Action**

Separate browser preflight failure from S3 signature or authorization response. Compare exact URL, HTTP method and signed headers, original credential lifetime, clock skew, and bucket CORS allowed origin, method and headers. Do not log the signed URL or copy it into a ticket. Correct the specific CORS or signing mismatch.

**Result to verify**

Verify from the intended browser origin, validate object content and deny unrelated origin or authorization as applicable.

**Rollback boundary**

Return to previous approved upload path, not a public bucket policy.

**Follow-up — Does CORS grant permission to write an object?**

No.

**Prevent recurrence**

Test signed headers and CORS independently during deployments.

[Commands and interpretation](../cheatsheets/aws-s3.md#case-st409)

*References:* P0 · Original scenario · [using presigned url](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html) · [cors](https://docs.aws.amazon.com/AmazonS3/latest/userguide/cors.html) · [troubleshoot 403 errors](https://docs.aws.amazon.com/AmazonS3/latest/userguide/troubleshoot-403-errors.html) · [get bucket cors](https://docs.aws.amazon.com/cli/latest/reference/s3api/get-bucket-cors.html)

<a name="st410"></a>
### 20. An upload via presigned URL expires earlier than expected.

**Situation and task**

A link generated for a temporary role starts failing before the intended expiration.

**Action**

Check original signing credentials and effective expiry; the shorter credential lifetime may terminate access first. Review exact service error and signature age or network restrictions. Generate a new short-lived link only through the authorized application; do not expose long-lived credentials.

**Result to verify**

Use a permitted test object and verify expiry and authorization behavior.

**Rollback boundary**

Return to standard authenticated upload workflow if the new approved link fails.

**Follow-up — Does a presigned URL become invalid when temporary session expires?**

Yes.

**Prevent recurrence**

Set URL lifetimes below credential expiry and avoid distributing long-lived links.

[Commands and interpretation](../cheatsheets/aws-s3.md#case-st410)

*References:* P0 · Original scenario · [using presigned url](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html) · [troubleshoot 403 errors](https://docs.aws.amazon.com/AmazonS3/latest/userguide/troubleshoot-403-errors.html) · [amazon s3 policy keys](https://docs.aws.amazon.com/AmazonS3/latest/userguide/amazon-s3-policy-keys.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)

**Tricky questions**

<a name="st508"></a>
### 21. Does a presigned URL make an S3 bucket public?

**Interview answer**

No. It is a signed request that grants temporary use of a particular operation under the signer’s permissions. The bucket can remain private and Block Public Access can remain enabled. However, anyone holding the URL may be able to use it during its effective validity, so I treat it as sensitive and keep the lifetime short.

**Follow-up — Can a presigned URL grant permissions the signer lacks?**

No.

*References:* P1 · Documentation-based · [using presigned url](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html) · [access control block public access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html)

<a name="st514"></a>
### 22. Does a successful S3 upload mean a browser can display the file correctly?

**Interview answer**

No. The object can exist and still have the wrong content type, cache control or browser cross-origin settings. The intended reader may also lack access independently of upload permission. I check the object metadata, delivery path and actual client behavior rather than treating successful storage as proof of the user experience.

**Follow-up — Does CORS replace IAM authentication?**

No.

*References:* P1 · Documentation-based · [UsingMetadata](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingMetadata.html) · [cors](https://docs.aws.amazon.com/AmazonS3/latest/userguide/cors.html) · [using presigned url](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html)

<a name="topic-4"></a>
## 4. Lifecycle, classes, replication and cost

**Scenarios**

<a name="st411"></a>
### 23. Incomplete multipart uploads are causing rising S3 bills.

**Situation and task**

Storage cost grows though completed object sizes remain steady.

**Action**

Inspect existing multipart upload listings and compare age and key prefix with application transfer logs. Confirm which uploads are abandoned rather than active. Propose narrowly scoped lifecycle cleanup after owner review, leaving recoverable uploads intact.

**Result to verify**

Verify completed uploads remain valid and billing trends improve after cleanup.

**Rollback boundary**

Do not abort active uploads; roll back the proposed lifecycle before it affects new legitimate transfers.

**Follow-up — Does lifecycle aborting incomplete parts delete completed objects?**

No, that action concerns incomplete uploads.

**Prevent recurrence**

Configure appropriate abort-incomplete rules and transfer failure handling.

[Commands and interpretation](../cheatsheets/aws-s3.md#case-st411)

*References:* P0 · Original scenario · [mpuoverview](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html) · [object lifecycle mgmt](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html) · [pricing](https://aws.amazon.com/s3/pricing/) · [list multipart uploads](https://docs.aws.amazon.com/cli/latest/reference/s3api/list-multipart-uploads.html)

<a name="st412"></a>
### 24. A Glacier-archived file cannot be downloaded.

**Situation and task**

A user requests a file in a storage class that may need restoration.

**Action**

Inspect storage class and restore status; confirm archive tier and recovery time objective. For Flexible Retrieval or Deep Archive, arrange an approved restore with appropriate retrieval option and retention duration, explaining cost and expected delay. Glacier Instant Retrieval behaves differently.

**Result to verify**

After restore completion verify permitted retrieval, content checksum and temporary restored-copy expiry.

**Rollback boundary**

Preserve original archived object, do not alter lifecycle/delete it to force access.

**Follow-up — Does a restore automatically make the original archive Standard permanently?**

No; ordinary Glacier restore creates temporary accessible copy behavior.

**Prevent recurrence**

Document restore time by data class and rehearse important restores.

[Commands and interpretation](../cheatsheets/aws-s3.md#case-st412)

*References:* P0 · Original scenario · [restoring objects](https://docs.aws.amazon.com/AmazonS3/latest/userguide/restoring-objects.html) · [storage class intro](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html) · [pricing](https://aws.amazon.com/s3/pricing/) · [API_GetObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObject.html) · [head object](https://docs.aws.amazon.com/cli/latest/reference/s3api/head-object.html)

<a name="st413"></a>
### 25. A replication destination lacks objects that exist in the source.

**Situation and task**

Destination reads fail for certain source keys.

**Action**

Check source and destination bucket/version, matching replication rule and status on each failing object; verify encryption, role and destination permissions. Distinguish historical objects created before live replication from failed or pending ones. Arrange approved batch replication or recover from a verified copy if necessary.

**Result to verify**

Verify intended versions and checksum in destination plus cross-account recovery access.

**Rollback boundary**

Restore prior configuration if unintended copying or access occurs; avoid blindly duplicating protected data.

**Follow-up — Does changing the source rule instantly repair past failures?**

Not automatically; failed/historical objects may need batch replication.

**Prevent recurrence**

Monitor replication status and test actual failover.

[Commands and interpretation](../cheatsheets/aws-s3.md#case-st413)

*References:* P0 · Original scenario · [replication](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication.html) · [replication status](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-status.html) · [replication requirements](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-requirements.html) · [replication config for kms objects](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-config-for-kms-objects.html) · [get bucket replication](https://docs.aws.amazon.com/cli/latest/reference/s3api/get-bucket-replication.html)

<a name="st415"></a>
### 26. A lifecycle change could delete versions needed for recovery.

**Situation and task**

A rule review reveals broadly scoped expiry or noncurrent expiration.

**Action**

Inspect rule status, prefixes/tags, versioning and retention requirements. Determine objects/versions in scope using existing inventory and sample version listings. Escalate before destructive work, disable or narrow the risky rule under change control where safe, and preserve recovery copies. Prior permanent expiration cannot be undone by disabling the rule.

**Result to verify**

Check representative versions remain available and next scheduled lifecycle actions match approved scope.

**Rollback boundary**

Restore the reviewed prior rule only if it meets retention policy.

**Follow-up — Can a bucket policy deny prevent lifecycle from automatically performing configured deletion actions?**

No; manage the lifecycle configuration itself.

**Prevent recurrence**

Peer review expiry rules with versioned recovery tests.

[Commands and interpretation](../cheatsheets/aws-s3.md#case-st415)

*References:* P0 · Original scenario · [object lifecycle mgmt](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html) · [lifecycle expire general considerations](https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-expire-general-considerations.html) · [object lock](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html) · [Versioning](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html) · [get bucket lifecycle configuration](https://docs.aws.amazon.com/cli/latest/reference/s3api/get-bucket-lifecycle-configuration.html)

<a name="st417"></a>
### 27. A storage cost spike follows a deployment change.

**Situation and task**

S3 bill increases after releases; no obvious user traffic increase.

**Action**

Compare billing categories and existing inventory/storage metrics. Check old artifact versions, incomplete multipart parts, retrieval and transition operations, endpoint/data transfer and KMS requests. Propose concrete changes with current regional estimates and approved retention rules.

**Result to verify**

Verify bill trends over sufficient time and perform recovery tests.

**Rollback boundary**

Revert new lifecycle or application transfer change if it harms required access; do not permanently delete data for diagnosis.

**Follow-up — Does a storage-class transition always lower total cost?**

No.

**Prevent recurrence**

Review release artifact lifecycle and transfer cost before rollout.

[Commands and interpretation](../cheatsheets/aws-s3.md#case-st417)

*References:* P0 · Original scenario · [pricing](https://aws.amazon.com/s3/pricing/) · [storage class intro](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html) · [storage inventory](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-inventory.html) · [object lifecycle mgmt](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html) · [mpuoverview](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html) · [bucket key](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-key.html) · [get bucket versioning](https://docs.aws.amazon.com/cli/latest/reference/s3api/get-bucket-versioning.html)

**Tricky questions**

<a name="st507"></a>
### 28. Does enabling replication automatically create a rollback-safe backup of every object?

**Interview answer**

No. Live replication is asynchronous, applies to eligible objects and may not cover pre-existing objects without a batch replication process. Depending on configuration, delete markers may replicate too. For recovery I design independent retention, account permissions and version protections, then test representative destination retrieval instead of assuming replication is a backup.

**Follow-up — Do explicit version deletions replicate automatically as version deletion?**

No, S3 does not replicate deletion of specific versions.

*References:* P1 · Documentation-based · [replication](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication.html) · [replication requirements](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-requirements.html) · [delete marker replication](https://docs.aws.amazon.com/AmazonS3/latest/userguide/delete-marker-replication.html) · [replication status](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-status.html)

<a name="st510"></a>
### 29. Does choosing Glacier always make retrieval slow?

**Interview answer**

No. Glacier Instant Retrieval supports immediate access, while Flexible Retrieval and Deep Archive require restoring archived objects before normal retrieval. Each option has costs, minimum durations and access characteristics. I choose according to recovery-time requirements and realistic retrieval patterns rather than grouping all archive classes together.

**Follow-up — Should you archive an urgent frequently read artifact in Deep Archive?**

No; its restore latency is unsuitable.

*References:* P1 · Documentation-based · [storage class intro](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html) · [restoring objects](https://docs.aws.amazon.com/AmazonS3/latest/userguide/restoring-objects.html)

<a name="st511"></a>
### 30. Does disabling a bucket policy stop a configured Lifecycle expiry?

**Interview answer**

No. Lifecycle expiration is controlled by the lifecycle configuration. A bucket policy does not prevent Lifecycle from performing its configured object actions, so I must review or modify the intended rule with approval before required versions are removed. If deletion already occurred permanently, disabling the rule cannot reconstruct those objects.

**Follow-up — Can removing a lifecycle rule recover expired data automatically?**

No.

*References:* P1 · Documentation-based · [lifecycle expire general considerations](https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-expire-general-considerations.html) · [object lifecycle mgmt](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html)

<a name="st515"></a>
### 31. Is every S3 bucket name globally unique in the same way?

**Interview answer**

Traditional shared-global general purpose bucket names are unique across AWS accounts and Regions within a partition. Current AWS also supports an account regional namespace with names reserved to that account and Region using a specific suffix. The bucket itself is still created in a particular Region. Other bucket types have their own naming rules, so specify the bucket type and namespace.

**Follow-up — Does regional namespace mean anyone else can recreate your reserved name?**

No.

*References:* P1 · Documentation-based · [bucketnamingrules](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucketnamingrules.html) · [gpbucketnamespaces](https://docs.aws.amazon.com/AmazonS3/latest/userguide/gpbucketnamespaces.html)

<a name="topic-5"></a>
## 5. Asynchronous processing

**Scenarios**

<a name="st414"></a>
### 32. A Lambda triggered by S3 repeatedly processes the same object.

**Situation and task**

Repeated event invocations lead to duplicate records or unexpected charges.

**Action**

Inspect event type, source key/version and sequencer alongside consumer logs. Determine duplicate delivery, retry or feedback loop from outputs written to the triggering prefix. Add idempotent processing and separate input/output prefixes; pause only the affected approved workflow if necessary.

**Result to verify**

Inject a synthetic duplicate event in an isolated test and verify one business result with successful intended events.

**Rollback boundary**

Restore prior notification filter or consumer rollout if unrelated processing stops.

**Follow-up — Can notification order be assumed globally?**

No.

**Prevent recurrence**

Use idempotency and destination retry/failure monitoring.

[Commands and interpretation](../cheatsheets/aws-s3.md#case-st414)

*References:* P0 · Original scenario · [EventNotifications](https://docs.aws.amazon.com/AmazonS3/latest/userguide/EventNotifications.html) · [notification content structure](https://docs.aws.amazon.com/AmazonS3/latest/userguide/notification-content-structure.html) · [get bucket notification configuration](https://docs.aws.amazon.com/cli/latest/reference/s3api/get-bucket-notification-configuration.html)

**Tricky questions**

<a name="st512"></a>
### 33. Does an S3 event notification guarantee exactly-once ordered processing?

**Interview answer**

No. S3 notifications are designed for at-least-once delivery and may arrive out of order. I make downstream processing safe to repeat and use version and sequencer information where appropriate for a single key. I don't apply a sequencer from one key as ordering evidence for another. I verify behavior using duplicate and delayed test events.

**Follow-up — Should every repeated event trigger another irreversible business update?**

No; use idempotent logic.

*References:* P1 · Documentation-based · [EventNotifications](https://docs.aws.amazon.com/AmazonS3/latest/userguide/EventNotifications.html) · [notification content structure](https://docs.aws.amazon.com/AmazonS3/latest/userguide/notification-content-structure.html)

## Labs

### Lab 1 — Offline S3 reasoning (executed)

Run from the repository root:

```bash
python3 tools/check_s3_triage.py
```

 Models simplified read status, prefix scope, version recovery hints, archive and credential expiry, and same-key event ordering. It is not an AWS policy engine, live S3 implementation or proof of IAM authorization.

### Lab 2 — Access matrix (paper)

Sketch exact bucket/object ARNs, principal and KMS controls for a role reading one prefix. Acceptance: allow the required object read, deny another prefix, explain 403 versus 404. No cloud calls.

### Lab 3 — Recover and publish (paper)

Model a versioned object deleted or overwritten, a private CloudFront regular-origin/OAC delivery path, and a duplicate event. Acceptance: choose a verified recovery version, keep direct anonymous access denied, and process duplicate events safely. No cloud calls.

[Home](../README.md) · [Concepts](aws-s3.md) · [Scenarios and tricky](aws-s3-scenarios-and-tricky.md) · [Debug](../cheatsheets/aws-s3.md)
