# S3

[Home](../../README.md) · [Answer strategy](../../SPEAKING.md) · [Safety](../../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**How would you protect files stored in S3?**

I’d keep access private by default, scope the workload role and bucket policy to the required operations and prefixes, and set retention and encryption according to recovery requirements. I’d test retrieval with the intended identity.

## Intermediate

P1 · Decision follow-up

**Why can listing succeed while download fails?**

Listing and reading objects are separate actions with different resource scopes. A KMS-encrypted object may also require suitable key access.

## Advanced

P2 · Trade-off follow-up

**How would versioning affect recovery?**

Multiple versions can survive replacement and ordinary deletes can leave a delete marker. I’d verify version IDs and lifecycle rules before promising recovery.

## Scenario

P0 · Original practice incident

**Only one prefix returns 403. What next?**

I’d compare object keys, caller, policy conditions, encryption and endpoint policy with a working prefix. I’d correct a verified resource-scope mismatch without making the bucket public.

**Rollback** — I’d restore the saved policy if the intended prefix still fails or other prefixes become readable.

**Result I’d verify** — I’d confirm the intended role reads the approved object while unrelated access stays denied. I’d retain a prefix-specific test.

## Tricky

P1 · Challenge the assumption

**Does 403 prove the key exists?**

No. A missing key can also yield 403 if the requester lacks appropriate list permission.

## Debugging

**R** — Check the exact key, object version and policy evaluation. Compare case and prefix before assuming an IAM change.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X19](https://docs.aws.amazon.com/AmazonS3/latest/userguide/troubleshoot-403-errors.html) · [Y18](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html) · [Z22](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObject.html) · [X16](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)

- [Troubleshoot access denied (403 Forbidden) errors in Amazon S3 - Amazon Simple Storage Service](https://docs.aws.amazon.com/AmazonS3/latest/userguide/troubleshoot-403-errors.html)
- [Retaining multiple versions of objects with S3 Versioning - Amazon Simple Storage Service](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html)
- [GetObject - Amazon S3](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObject.html)
- [Policy evaluation logic - AWS Identity and Access Management](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)


---

[VPC](../../13-aws/vpc/README.md) · [Load balancing and Auto Scaling](../../13-aws/load-balancing/README.md)
