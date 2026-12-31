# AWS S3 · 37 interview questions

<!-- expanded-subject: aws-s3 -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/aws-s3.md) · [Scenarios and tricky](aws-s3-scenarios-and-tricky.md)

Read by topic. These answers focus on general purpose S3 unless a different bucket type is explicitly identified. The examples are original interview practice, not a claim of employment experience.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](aws-s3-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/aws-s3.md).
- [1. S3 fundamentals, key layout and consistency](#topic-1) · 8 questions · [Basic](#st101) / [Intermediate](#st207) / [Advanced](#st304)
- [2. Access, isolation and encryption](#topic-2) · 10 questions · [Basic](#st105) / [Intermediate](#st201)
- [3. Data versions, retention and replication](#topic-3) · 7 questions · [Basic](#st110) / [Intermediate](#st212) / [Advanced](#st301)
- [4. Storage classes, cost and performance](#topic-4) · 5 questions · [Basic](#st111) / [Intermediate](#st211) / [Advanced](#st303)
- [5. Secure uploads, website delivery and events](#topic-5) · 7 questions · [Basic](#st112) / [Intermediate](#st205) / [Advanced](#st305)

<a name="topic-1"></a>
## 1. S3 fundamentals, key layout and consistency

**Basic**

<a name="st101"></a>
### 1. What is Amazon S3 and when would you use it?

**Interview answer**

S3 is a managed object storage service. I use it for files such as build artifacts, logs, backups, images and static website assets. Each object has a key within a bucket, contains data and can have metadata. I retrieve it through an API rather than treating it like an attached disk. For normal application files that need scalable, durable storage without managing a filesystem, S3 is a good choice.

**Follow-up — Would you use S3 as the boot disk for EC2?**

No; a block storage service such as EBS fits that use case.

*References:* P0 · Documentation-based · [Welcome](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html) · [UsingObjects](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingObjects.html)

<a name="st102"></a>
### 2. What are buckets, objects, keys and prefixes in S3?

**Interview answer**

A bucket is the container for objects. An object contains the file data and its metadata; its key identifies it within the bucket. In a general purpose bucket the namespace is flat, so a key such as reports/2026/jan.csv uses slashes as characters, and the console displays prefixes like folders. I design key prefixes around access patterns, lifecycle rules and permissions.

**Follow-up — Are report.csv and Report.csv the same key?**

No; keys are case-sensitive.

*References:* P0 · Original on a reported topic · [UsingBucket](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingBucket.html) · [UsingObjects](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingObjects.html) · [object keys](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-keys.html) · [E68](../research/INTERVIEW-EXPERIENCES.md#e68)

<a name="st103"></a>
### 3. Is Amazon S3 global or regional?

**Interview answer**

The S3 service is available across AWS Regions, and I create a bucket in a particular Region. General purpose buckets in the shared global namespace need unique names within an AWS partition; account regional namespace buckets are also available with a reserved naming format. The bucket's data does not automatically appear in other Regions. For disaster recovery I deliberately choose replication or another approved recovery design.

**Follow-up — Can someone reuse the name of a deleted shared-global bucket?**

Potentially yes; don't delete a bucket whose name must remain reserved.

*References:* P0 · Original on a reported topic · [Welcome](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html) · [bucketnamingrules](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucketnamingrules.html) · [gpbucketnamespaces](https://docs.aws.amazon.com/AmazonS3/latest/userguide/gpbucketnamespaces.html) · [E70](../research/INTERVIEW-EXPERIENCES.md#e70)

<a name="st104"></a>
### 4. What consistency does S3 provide?

**Interview answer**

S3 provides strong read-after-write and list consistency for object writes, overwrites and deletes. After a successful write, a subsequent GET or LIST reflects the new object state, assuming the request reaches that bucket and no intervening change occurs. If users still see old data, I check cache, object version, bucket, replication status and application behavior before blaming consistency. Replication to another bucket is a separate asynchronous process.

**Follow-up — Does strong consistency make multi-object updates transactional?**

No.

*References:* P0 · Documentation-based · [consistency](https://aws.amazon.com/s3/consistency/) · [Welcome](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html)

<a name="st114"></a>
### 5. How is S3 different from EBS or a database?

**Interview answer**

S3 stores whole objects behind APIs and scales independently of compute. EBS provides block storage attached to compute and is suitable for filesystems or workloads that require block access. A database supports structured records, indexing, queries and transaction semantics appropriate to its model. I may store documents in S3 and keep their keys and searchable metadata in a database rather than storing every file in database rows.

**Follow-up — Can S3 provide arbitrary relational joins and transactions?**

Not as an object store.

*References:* P0 · Original on a reported topic · [Welcome](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html) · [UsingObjects](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingObjects.html) · [E68](../research/INTERVIEW-EXPERIENCES.md#e68)

**Intermediate**

<a name="st207"></a>
### 6. What is the difference between metadata, tags and keys?

**Interview answer**

The key identifies an object. Metadata includes system properties like content type and custom user metadata that describes the object. Tags are separately managed key-value labels that can be used for access control or lifecycle filtering. I choose keys for lookup and prefix organization, metadata for delivery behavior, and tags for administrative classification.

**Follow-up — Can I update user metadata in place like a database field?**

Normally use a copy or replacement with new metadata; consider the version and headers.

*References:* P1 · Documentation-based · [UsingMetadata](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingMetadata.html) · [UsingObjects](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingObjects.html) · [object keys](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-keys.html) · [object lifecycle mgmt](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html)

<a name="st214"></a>
### 7. How do you transfer or rename an S3 object?

**Interview answer**

S3 general purpose objects are identified by keys, so a rename is normally a copy to a new key followed by separately authorized deletion of the original when safe. I validate version, metadata, encryption and checksum before deleting anything. CopyObject is suitable within the documented single-copy size limit and larger copies require multipart copy. In a versioned source bucket, ordinary deletion may create a delete marker.

**Follow-up — What API copies an object within the supported size limit?**

CopyObject.

*References:* P1 · Original on a reported topic · [API_CopyObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_CopyObject.html) · [object keys](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-keys.html) · [mpuoverview](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html) · [E68](../research/INTERVIEW-EXPERIENCES.md#e68)

**Advanced**

<a name="st304"></a>
### 8. How do you avoid lost updates when several clients write the same key?

**Interview answer**

Strong S3 consistency makes completed writes visible but doesn't automatically coordinate concurrent writers. I prefer unique immutable keys for artifacts and use versioning where recovery matters. If a shared key must be updated, I use supported conditional writes such as If-None-Match or If-Match and handle conflicts rather than silently overwriting. For coordinated multi-object operations I need an application-level design.

**Follow-up — Does versioning prevent overwrites?**

No; it preserves older versions within its retention constraints.

*References:* P1 · Documentation-based · [consistency](https://aws.amazon.com/s3/consistency/) · [conditional writes](https://docs.aws.amazon.com/AmazonS3/latest/userguide/conditional-writes.html) · [Versioning](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html)

<a name="topic-2"></a>
## 2. Access, isolation and encryption

**Basic**

<a name="basic"></a>
<a name="st105"></a>
### 9. How would you protect files stored in S3?

**Interview answer**

I’d keep access private by default, scope the workload role and bucket policy to the required operations and prefixes, and set retention and encryption according to recovery requirements. I’d test retrieval with the intended identity. For sensitive uploads I also keep Block Public Access on and require TLS as appropriate. I verify both an approved read and a denied request from an unrelated identity.

**Follow-up — Does encryption replace access control?**

No; it is another protection layer.

*References:* P0 · Original on a reported topic · [access management](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-management.html) · [access control block public access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html) · [bucket policies](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-policies.html) · [UsingEncryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingEncryption.html) · [E69](../research/INTERVIEW-EXPERIENCES.md#e69)

<a name="st106"></a>
### 10. What is the difference between an IAM policy and a bucket policy?

**Interview answer**

An IAM identity policy defines actions that a user or role can perform. An S3 bucket policy is a resource policy that defines who can access the bucket or its objects and under which conditions. I identify the caller and inspect all applicable policies, especially explicit denies. For cross-account access, normally both sides must authorize the request. I scope bucket actions and object actions to their correct ARNs.

**Follow-up — Does an allow override an explicit deny?**

No.

*References:* P0 · Documentation-based · [bucket policies](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-policies.html) · [access management](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-management.html) · [reference_policies_evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)

<a name="st107"></a>
### 11. What is S3 Block Public Access?

**Interview answer**

Block Public Access prevents or restricts public access through S3 access policies and ACLs, depending on the enabled options. It can be configured at applicable organization, account, bucket and access-point levels. I normally leave the protections enabled, then provide access through IAM, a private CloudFront origin or a presigned URL. Turning off public protections is not a normal fix for a 403.

**Follow-up — Can a private bucket grant access to a specific trusted role?**

Yes, through appropriate policy.

*References:* P0 · Documentation-based · [access control block public access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html) · [about object ownership](https://docs.aws.amazon.com/AmazonS3/latest/userguide/about-object-ownership.html)

<a name="st108"></a>
### 12. What does S3 Object Ownership do?

**Interview answer**

Object Ownership controls ownership and ACL usage. Bucket owner enforced, the default for new buckets, disables ACLs and makes the bucket owner own uploaded objects. This simplifies cross-account uploads because permissions rely on policies instead of individual object ACLs. I check old buckets before changing ownership settings because a legacy client may still send an incompatible ACL.

**Follow-up — Can you set a public-read ACL when ACLs are disabled?**

No; it is rejected.

*References:* P0 · Documentation-based · [about object ownership](https://docs.aws.amazon.com/AmazonS3/latest/userguide/about-object-ownership.html) · [access management](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-management.html)

<a name="st109"></a>
### 13. What is encryption at rest in S3?

**Interview answer**

S3 automatically encrypts new uploads at rest using SSE-S3 unless another supported encryption setting is specified. SSE-S3 uses S3-managed keys, while SSE-KMS uses a KMS key and adds key policy and access controls. I choose based on compliance and key control requirements. Encryption at rest is separate from TLS for data in transit, and neither replaces the need to restrict object access.

**Follow-up — Does changing default encryption automatically re-encrypt historical objects?**

No.

*References:* P0 · Documentation-based · [UsingEncryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingEncryption.html) · [UsingServerSideEncryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingServerSideEncryption.html) · [UsingKMSEncryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html)

**Intermediate**

<a name="intermediate"></a>
<a name="st201"></a>
### 14. Why can listing succeed while download fails?

**Interview answer**

Listing and reading objects are separate actions with different resource scopes. A KMS-encrypted object may also require suitable key access. I check s3:ListBucket against the bucket ARN and s3:GetObject against the exact object ARN, along with endpoint and resource policy restrictions and KMS decrypt access. I reproduce using the intended identity and correct only the missing permission.

**Follow-up — Does a successful list prove the caller can decrypt objects?**

No.

*References:* P1 · Documentation-based · [bucket policies](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-policies.html) · [troubleshoot 403 errors](https://docs.aws.amazon.com/AmazonS3/latest/userguide/troubleshoot-403-errors.html) · [API_GetObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObject.html) · [UsingKMSEncryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html)

<a name="st202"></a>
### 15. How do you scope access to only one bucket prefix?

**Interview answer**

I grant object operations on an ARN that includes the intended prefix, for example an approved reports subtree. If listing is needed, I grant ListBucket on the bucket ARN with a compatible s3:prefix condition. This separates object access from enumeration. I also check explicit deny rules and test a permitted key plus a nearby prohibited prefix, rather than granting s3:* on the whole bucket.

**Follow-up — Can a prefix condition by itself grant GetObject?**

No; scope the object action to the correct object ARN.

*References:* P1 · Documentation-based · [bucket policies](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-policies.html) · [amazon s3 policy keys](https://docs.aws.amazon.com/AmazonS3/latest/userguide/amazon-s3-policy-keys.html) · [reference_policies_evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)

<a name="st203"></a>
### 16. How does SSE-KMS differ from SSE-S3?

**Interview answer**

SSE-S3 encrypts objects using S3-managed keys. SSE-KMS uses KMS, so I can control the key, inspect key usage and restrict which roles may use it. A caller normally needs KMS decrypt permission to download an SSE-KMS object, and upload permissions differ. I account for KMS request cost and quotas; S3 Bucket Keys can reduce key request volume where appropriate.

**Follow-up — Does s3:GetObject alone guarantee SSE-KMS download?**

No; the relevant KMS authorization must also permit decryption.

*References:* P1 · Documentation-based · [UsingServerSideEncryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingServerSideEncryption.html) · [UsingKMSEncryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html) · [bucket key](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-key.html)

<a name="st204"></a>
### 17. How do you allow secure cross-account access to S3?

**Interview answer**

I identify the external role precisely. Its identity policy should authorize the intended S3 action and the bucket resource policy should allow that principal, with correct bucket and object ARNs. I prefer bucket-owner-enforced ownership so ACLs are not needed. If customer-managed KMS encryption is involved, I also configure approved key access across accounts. I verify only the required operations and deny unrelated access.

**Follow-up — Can another account use the AWS-managed aws/s3 KMS key for cross-account sharing?**

Not for this cross-account SSE-KMS sharing pattern; use an appropriate customer-managed key.

*References:* P1 · Documentation-based · [access management](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-management.html) · [bucket policies](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-policies.html) · [reference_policies_evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html) · [about object ownership](https://docs.aws.amazon.com/AmazonS3/latest/userguide/about-object-ownership.html) · [UsingKMSEncryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html)

<a name="st210"></a>
### 18. How does S3 communicate with private VPC workloads?

**Interview answer**

For resources in private subnets, I can use an S3 gateway VPC endpoint to reach supported regional S3 destinations without NAT or internet access. I associate it with the effective route tables and verify endpoint policy, IAM and bucket policy. The endpoint gives a route, not object permission. I test the exact bucket and Region from the private workload.

**Follow-up — Will a gateway endpoint automatically allow GetObject?**

No.

*References:* P1 · Documentation-based · [gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html) · [access management](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-management.html) · [troubleshoot 403 errors](https://docs.aws.amazon.com/AmazonS3/latest/userguide/troubleshoot-403-errors.html)

<a name="topic-3"></a>
## 3. Data versions, retention and replication

**Basic**

<a name="st110"></a>
### 19. What is S3 versioning?

**Interview answer**

Versioning keeps different versions of objects under the same key. If an object is overwritten, the old version remains available unless removed by an authorized version deletion or lifecycle rule. In a versioning-enabled bucket an ordinary delete typically creates a delete marker. This helps recover mistakes but also increases stored bytes. I pair versioning with an approved retention policy.

**Follow-up — Does deleting the current version always remove all historical data?**

No.

*References:* P0 · Documentation-based · [Versioning](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html) · [DeleteMarker](https://docs.aws.amazon.com/AmazonS3/latest/userguide/DeleteMarker.html)

<a name="st113"></a>
### 20. What is S3 Lifecycle?

**Interview answer**

Lifecycle automates storage management using rules and filters. I can transition objects to lower-cost classes based on age or expire objects according to retention policy. In versioned buckets I separately plan current and noncurrent versions. I review the exact prefix or tag, retention and transition charges before enabling a rule because expiration can permanently remove required versions.

**Follow-up — Can lifecycle clean incomplete multipart uploads?**

Yes, via an appropriate abort-incomplete rule.

*References:* P0 · Documentation-based · [object lifecycle mgmt](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html) · [lifecycle transition general considerations](https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-transition-general-considerations.html) · [lifecycle expire general considerations](https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-expire-general-considerations.html)

**Intermediate**

<a name="st212"></a>
### 21. How does S3 Cross-Region Replication work?

**Interview answer**

S3 replication asynchronously copies eligible objects between configured buckets, either within one Region or across Regions. Both source and destination require versioning and the replication role needs appropriate permissions, including KMS when relevant. I decide how to handle existing objects and delete markers separately. Replication improves resilience or locality, but isn't an instant mirror or a complete backup strategy.

**Follow-up — Will live replication automatically copy all objects uploaded before the rule?**

No; use S3 Batch Replication when appropriate.

*References:* P1 · Documentation-based · [replication](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication.html) · [replication requirements](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-requirements.html) · [replication config for kms objects](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-config-for-kms-objects.html) · [delete marker replication](https://docs.aws.amazon.com/AmazonS3/latest/userguide/delete-marker-replication.html)

<a name="st213"></a>
### 22. What is S3 Object Lock and why use it?

**Interview answer**

Object Lock protects specific object versions from deletion or overwrite during a retention period or legal hold. Governance mode can be bypassed only with the necessary permission and request, while compliance mode prevents shortening or deleting protected versions until retention ends. I select it from a retention requirement rather than casually applying it, and remember that a new version can still be created.

**Follow-up — Does Object Lock prevent a delete marker becoming the current entry?**

No; the protected version remains protected.

*References:* P1 · Documentation-based · [object lock](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html) · [Versioning](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html)

**Advanced**

<a name="advanced"></a>
<a name="st301"></a>
### 23. How would versioning affect recovery?

**Interview answer**

Multiple versions can survive replacement and ordinary deletes can leave a delete marker. I’d verify version IDs and lifecycle rules before promising recovery. I identify the last known good version and retrieve it securely for validation; then I use an approved restore to a separate key or promote that content through a controlled write. I keep the current and historical versions until recovery is verified.

**Follow-up — Is versioning a guaranteed backup?**

No; permitted deletion, lifecycle expiration and account compromise can remove versions.

*References:* P1 · Documentation-based · [Versioning](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html) · [DeleteMarker](https://docs.aws.amazon.com/AmazonS3/latest/userguide/DeleteMarker.html) · [lifecycle expire general considerations](https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-expire-general-considerations.html) · [object lock](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html)

<a name="st302"></a>
### 24. How would you design S3 retention for production backups?

**Interview answer**

I agree on retention, recovery time and acceptable data loss with the owner, then enable appropriate versioning and protect critical versions with Object Lock when required. I may replicate to an independently controlled destination and archive older data according to recovery needs. I separate normal access from deletion privileges, check lifecycle rules, and regularly restore a representative test object. Retention is useful only if recovery works.

**Follow-up — Would you expire noncurrent versions immediately to save money?**

No; align retention with recovery requirements.

*References:* P1 · Documentation-based · [Versioning](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html) · [object lifecycle mgmt](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html) · [object lock](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html) · [replication](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication.html) · [storage class intro](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html)

<a name="st307"></a>
### 25. How do you troubleshoot replication lag or failures?

**Interview answer**

I identify the source key and version, check replication configuration and status, then inspect whether the rule actually applies. I verify source and destination permissions, versioning, destination ownership and encryption key access. I distinguish a pending object from a failure and a pre-existing object outside live replication. After correcting a confirmed problem I verify destination integrity and use approved batch replication when needed.

**Follow-up — Is replication status COMPLETED proof of business-level recovery?**

No; validate the copied content and actual recovery path.

*References:* P1 · Documentation-based · [replication status](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-status.html) · [replication requirements](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-requirements.html) · [replication config for kms objects](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-config-for-kms-objects.html) · [replication](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication.html)

<a name="topic-4"></a>
## 4. Storage classes, cost and performance

**Basic**

<a name="st111"></a>
### 26. What is the S3 storage class?

**Interview answer**

The storage class controls the cost and access characteristics of an object. S3 Standard is designed for frequently accessed data, Standard-IA for less frequent access, and Glacier options for archival requirements. Intelligent-Tiering helps when access patterns change. I look at retrieval time, retrieval cost, retention and resilience rather than choosing the class with the lowest price per GB.

**Follow-up — Are all storage classes multi-AZ?**

No; One Zone-IA and Express One Zone have zonal resilience characteristics.

*References:* P0 · Documentation-based · [storage class intro](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html) · [pricing](https://aws.amazon.com/s3/pricing/)

**Intermediate**

<a name="st211"></a>
### 27. What is the difference between S3 Standard-IA and Glacier?

**Interview answer**

Standard-IA is intended for infrequent but immediate reads, with retrieval fees and a minimum storage duration. Glacier Instant Retrieval is also immediate, while Glacier Flexible Retrieval and Deep Archive require a restore before normal access. I design backward from the recovery time objective and retrieval frequency. Moving everything to the cheapest archive class can make an urgent restore slow or expensive.

**Follow-up — Is all Glacier storage inaccessible without restore?**

No; Glacier Instant Retrieval supports immediate retrieval.

*References:* P1 · Documentation-based · [storage class intro](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html) · [pricing](https://aws.amazon.com/s3/pricing/) · [restoring objects](https://docs.aws.amazon.com/AmazonS3/latest/userguide/restoring-objects.html)

<a name="st215"></a>
### 28. How do you monitor S3 requests and storage?

**Interview answer**

I use existing CloudWatch storage metrics, request metrics where enabled, S3 Inventory for object-level reporting, and CloudTrail when I need API audit events. S3 object-level CloudTrail data events must be configured; they are not guaranteed to be present by default. I correlate timestamp, bucket/key and request identity. Server access logs provide another request record but aren't real-time or complete.

**Follow-up — Can CloudTrail management event history alone show every GetObject?**

No.

*References:* P1 · Documentation-based · [enable server access logging](https://docs.aws.amazon.com/AmazonS3/latest/userguide/enable-server-access-logging.html) · [cloudtrail logging s3 info](https://docs.aws.amazon.com/AmazonS3/latest/userguide/cloudtrail-logging-s3-info.html) · [storage inventory](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-inventory.html) · [pricing](https://aws.amazon.com/s3/pricing/)

**Advanced**

<a name="st303"></a>
### 29. How do you reduce S3 storage costs without harming recovery?

**Interview answer**

I identify what's driving the bill: storage bytes and versions, requests, transfers, retrieval fees, lifecycle transitions, incomplete multipart parts and KMS operations. Then I map data by access pattern, size and retention, choose class changes where justified, and estimate total regional cost, not just storage price. I don't expire protected or recovery-critical versions to save money and test any archive restore.

**Follow-up — Do all small objects transition automatically under modern lifecycle defaults?**

No; current default prevents transitions below 128 KB unless configured otherwise.

*References:* P1 · Documentation-based · [pricing](https://aws.amazon.com/s3/pricing/) · [storage class intro](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html) · [lifecycle transition general considerations](https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-transition-general-considerations.html) · [object lifecycle mgmt](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html) · [storage inventory](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-inventory.html) · [bucket key](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-key.html)

<a name="st308"></a>
### 30. How do you improve S3 upload and download performance safely?

**Interview answer**

I first measure latency, request failures, object sizes and client location. For larger objects I use parallel multipart uploads or range reads where supported, suitable retry and timeout behavior and efficient clients. For frequently delivered public assets CloudFront can reduce origin calls. I avoid uncontrolled retries or optimizing a prefix layout without evidence; I verify error rates and successful content integrity.

**Follow-up — Should you remove retries for occasional throttling?**

No; use bounded backoff with jitter and observe the SDK behavior.

*References:* P1 · Documentation-based · [optimizing performance](https://docs.aws.amazon.com/AmazonS3/latest/userguide/optimizing-performance.html) · [mpuoverview](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html) · [storage class intro](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html)

<a name="topic-5"></a>
## 5. Secure uploads, website delivery and events

**Basic**

<a name="st112"></a>
### 31. What is an S3 presigned URL?

**Interview answer**

A presigned URL gives temporary permission to perform a particular S3 request, such as downloading or uploading an object, using the signing identity's credentials. The bucket can remain private. I scope it to the exact key and operation, use a short expiration, and treat it like a bearer credential because someone who obtains it may be able to use it until it expires or access is otherwise revoked.

**Follow-up — Can it last longer than the temporary credentials used to sign it?**

No.

*References:* P0 · Original on a reported topic · [using presigned url](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html) · [access management](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-management.html) · [E69](../research/INTERVIEW-EXPERIENCES.md#e69)

**Intermediate**

<a name="st205"></a>
### 32. What is multipart upload and why use it?

**Interview answer**

Multipart upload splits a large object into parts that can be uploaded in parallel. If one part fails, I retry just that part instead of the whole file. Completion assembles the uploaded parts into the final object. I validate checksums, handle incomplete uploads through controlled cleanup and use current limits: AWS documents up to 50 TB per object through multipart upload and 10,000 parts, so older 5 TB interview notes need updating. The high-level CLI and SDK transfer tools can manage the multipart process.

**Follow-up — Are incomplete uploaded parts free?**

No; they can incur storage charges until completed or aborted.

*References:* P1 · Documentation-based · [mpuoverview](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html) · [qfacts](https://docs.aws.amazon.com/AmazonS3/latest/userguide/qfacts.html) · [checking object integrity](https://docs.aws.amazon.com/AmazonS3/latest/userguide/checking-object-integrity.html)

<a name="st206"></a>
### 33. How do you verify the integrity of an S3 object?

**Interview answer**

I compare a supported checksum recorded by the application or supplied when uploading with the checksum returned by S3, using the same algorithm and checksum type. I also check object size and expected version. I don't assume the ETag is always an MD5 hash because multipart uploads and certain encryption modes change its meaning. Integrity confirmation and business-level validation are separate checks.

**Follow-up — Can I use ETag as a conditional update token?**

Yes, in supported conditions; it still isn't universally a content MD5.

*References:* P1 · Documentation-based · [checking object integrity](https://docs.aws.amazon.com/AmazonS3/latest/userguide/checking-object-integrity.html) · [UsingMetadata](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingMetadata.html) · [mpuoverview](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html)

<a name="st208"></a>
### 34. How would you host a static website safely with S3 and CloudFront?

**Interview answer**

For a production static site I normally keep the S3 bucket private, configure CloudFront with the regular S3 bucket origin and Origin Access Control, and grant access specifically to the intended distribution. I use HTTPS to viewers and manage caching and default-root behavior in CloudFront. The S3 website endpoint is different: it supports website routing behavior but does not support HTTPS or OAC as an S3 origin.

**Follow-up — Can OAC work with the S3 website endpoint?**

No; use the regular S3 origin for OAC.

*References:* P1 · Documentation-based · [WebsiteHosting](https://docs.aws.amazon.com/AmazonS3/latest/userguide/WebsiteHosting.html) · [private content restricting access to s3](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html) · [access control block public access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html) · [Expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html)

<a name="st209"></a>
### 35. What is the difference between S3 event notifications and a synchronous call?

**Interview answer**

S3 event notifications signal that a supported event occurred, such as object creation, and can target services such as SQS, SNS, Lambda or EventBridge as configured. Delivery is asynchronous, at least once and not guaranteed in order. I make the consumer idempotent, use retries and a failure queue where appropriate, and prevent it from writing back into the same triggering prefix.

**Follow-up — Can you assume each upload triggers exactly one Lambda invocation?**

No.

*References:* P1 · Documentation-based · [EventNotifications](https://docs.aws.amazon.com/AmazonS3/latest/userguide/EventNotifications.html) · [notification content structure](https://docs.aws.amazon.com/AmazonS3/latest/userguide/notification-content-structure.html)

**Advanced**

<a name="st305"></a>
### 36. How would you design secure direct client uploads to S3?

**Interview answer**

The backend authenticates the requester and decides which unique object key can be written. It issues a short-lived presigned upload URL rather than sharing AWS credentials or exposing the bucket. I configure CORS for permitted browser origins when needed, verify uploaded content, enforce application-level authorization and scan or quarantine untrusted files before processing. I keep the URL out of logs and define cleanup for abandoned uploads.

**Follow-up — Does successful upload prove the file is valid or safe?**

No; validate content and application constraints independently.

*References:* P1 · Documentation-based · [using presigned url](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html) · [access control block public access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html) · [access management](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-management.html) · [cors](https://docs.aws.amazon.com/AmazonS3/latest/userguide/cors.html) · [checking object integrity](https://docs.aws.amazon.com/AmazonS3/latest/userguide/checking-object-integrity.html)

<a name="st306"></a>
### 37. How do you handle duplicated or out-of-order S3 events?

**Interview answer**

I assume a consumer can receive the same event more than once and that events may arrive out of order. I design idempotent processing using bucket, key, version ID where present and event identity or sequencer. For the same key the sequencer can help order applicable events; I don't compare sequencers across unrelated keys. I make retries safe and retain failure evidence.

**Follow-up — Can duplicate notifications be ignored without recording processing state?**

Not safely; the consumer needs a reliable idempotency decision.

*References:* P1 · Documentation-based · [EventNotifications](https://docs.aws.amazon.com/AmazonS3/latest/userguide/EventNotifications.html) · [notification content structure](https://docs.aws.amazon.com/AmazonS3/latest/userguide/notification-content-structure.html) · [Versioning](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html)

## Quick revision

- [What is Amazon S3 and when would you use it?](#st101) · [What is the difference between metadata, tags and keys?](#st207) · [How do you avoid lost updates when several clients write the same key?](#st304)
- [How would you protect files stored in S3?](#st105) · [Why can listing succeed while download fails?](#st201)
- [What is S3 versioning?](#st110) · [How does S3 Cross-Region Replication work?](#st212) · [How would versioning affect recovery?](#st301)
- [What is the S3 storage class?](#st111) · [What is the difference between S3 Standard-IA and Glacier?](#st211) · [How do you reduce S3 storage costs without harming recovery?](#st303)
- [What is an S3 presigned URL?](#st112) · [What is multipart upload and why use it?](#st205) · [How would you design secure direct client uploads to S3?](#st305)

## References

Official technical references reviewed in this chapter.

- [Welcome](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html)
- [UsingObjects](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingObjects.html)
- [consistency](https://aws.amazon.com/s3/consistency/)
- [UsingBucket](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingBucket.html)
- [object keys](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-keys.html)
- [UsingMetadata](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingMetadata.html)
- [access management](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-management.html)
- [access control block public access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html)
- [about object ownership](https://docs.aws.amazon.com/AmazonS3/latest/userguide/about-object-ownership.html)
- [bucket policies](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-policies.html)
- [troubleshoot 403 errors](https://docs.aws.amazon.com/AmazonS3/latest/userguide/troubleshoot-403-errors.html)
- [API_GetObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObject.html)
- [reference_policies_evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)
- [UsingEncryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingEncryption.html)
- [UsingServerSideEncryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingServerSideEncryption.html)
- [UsingKMSEncryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html)
- [bucket key](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-key.html)
- [Versioning](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html)
- [DeleteMarker](https://docs.aws.amazon.com/AmazonS3/latest/userguide/DeleteMarker.html)
- [object lifecycle mgmt](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html)
- [lifecycle transition general considerations](https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-transition-general-considerations.html)
- [object lock](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html)
- [replication](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication.html)
- [replication requirements](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-requirements.html)
- [storage class intro](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html)
- [pricing](https://aws.amazon.com/s3/pricing/)
- [mpuoverview](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html)
- [checking object integrity](https://docs.aws.amazon.com/AmazonS3/latest/userguide/checking-object-integrity.html)
- [using presigned url](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html)
- [WebsiteHosting](https://docs.aws.amazon.com/AmazonS3/latest/userguide/WebsiteHosting.html)
- [private content restricting access to s3](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html)
- [EventNotifications](https://docs.aws.amazon.com/AmazonS3/latest/userguide/EventNotifications.html)
- [notification content structure](https://docs.aws.amazon.com/AmazonS3/latest/userguide/notification-content-structure.html)
- [enable server access logging](https://docs.aws.amazon.com/AmazonS3/latest/userguide/enable-server-access-logging.html)
- [cloudtrail logging s3 info](https://docs.aws.amazon.com/AmazonS3/latest/userguide/cloudtrail-logging-s3-info.html)
- [gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html)
- [amazon s3 policy keys](https://docs.aws.amazon.com/AmazonS3/latest/userguide/amazon-s3-policy-keys.html)
- [restoring objects](https://docs.aws.amazon.com/AmazonS3/latest/userguide/restoring-objects.html)
- [storage inventory](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-inventory.html)
- [optimizing performance](https://docs.aws.amazon.com/AmazonS3/latest/userguide/optimizing-performance.html)
- [API](https://docs.aws.amazon.com/AmazonS3/latest/API/)
- [MultiFactorAuthenticationDelete](https://docs.aws.amazon.com/AmazonS3/latest/userguide/MultiFactorAuthenticationDelete.html)
- [batch ops](https://docs.aws.amazon.com/AmazonS3/latest/userguide/batch-ops.html)
- [bucketnamingrules](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucketnamingrules.html)
- [VersionSuspendedBehavior](https://docs.aws.amazon.com/AmazonS3/latest/userguide/VersionSuspendedBehavior.html)
- [cors](https://docs.aws.amazon.com/AmazonS3/latest/userguide/cors.html)
- [API_CopyObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_CopyObject.html)
- [qfacts](https://docs.aws.amazon.com/AmazonS3/latest/userguide/qfacts.html)
- [API_HeadObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_HeadObject.html)
- [conditional writes](https://docs.aws.amazon.com/AmazonS3/latest/userguide/conditional-writes.html)
- [delete marker replication](https://docs.aws.amazon.com/AmazonS3/latest/userguide/delete-marker-replication.html)
- [replication status](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-status.html)
- [replication config for kms objects](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-config-for-kms-objects.html)
- [gpbucketnamespaces](https://docs.aws.amazon.com/AmazonS3/latest/userguide/gpbucketnamespaces.html)
- [directory bucket high performance](https://docs.aws.amazon.com/AmazonS3/latest/userguide/directory-bucket-high-performance.html)
- [lifecycle expire general considerations](https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-expire-general-considerations.html)
- [Expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html)
- [head object](https://docs.aws.amazon.com/cli/latest/reference/s3api/head-object.html)
- [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)
- [list object versions](https://docs.aws.amazon.com/cli/latest/reference/s3api/list-object-versions.html)
- [describe key](https://docs.aws.amazon.com/cli/latest/reference/kms/describe-key.html)
- [get distribution](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/get-distribution.html)
- [get bucket cors](https://docs.aws.amazon.com/cli/latest/reference/s3api/get-bucket-cors.html)
- [list multipart uploads](https://docs.aws.amazon.com/cli/latest/reference/s3api/list-multipart-uploads.html)
- [get bucket replication](https://docs.aws.amazon.com/cli/latest/reference/s3api/get-bucket-replication.html)
- [get bucket notification configuration](https://docs.aws.amazon.com/cli/latest/reference/s3api/get-bucket-notification-configuration.html)
- [get bucket lifecycle configuration](https://docs.aws.amazon.com/cli/latest/reference/s3api/get-bucket-lifecycle-configuration.html)
- [get public access block](https://docs.aws.amazon.com/cli/latest/reference/s3api/get-public-access-block.html)
- [get bucket versioning](https://docs.aws.amazon.com/cli/latest/reference/s3api/get-bucket-versioning.html)

[Home](../README.md) · [Concepts](aws-s3.md) · [Scenarios and tricky](aws-s3-scenarios-and-tricky.md) · [Debug](../cheatsheets/aws-s3.md)
