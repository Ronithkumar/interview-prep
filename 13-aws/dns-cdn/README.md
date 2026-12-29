# Route 53 and CloudFront

[Home](../../README.md) · [Answer strategy](../../SPEAKING.md) · [Safety](../../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**How do Route 53 and CloudFront fit together?**

Route 53 answers DNS queries for the application name. A suitable alias can point to CloudFront, whose edge locations serve cached responses or fetch from an origin. I’d investigate records and cached content independently.

## Intermediate

P1 · Decision follow-up

**What is your asset update strategy?**

I’d give immutable assets versioned filenames and keep the document linking them appropriately fresh. That lets old and new pages resolve their own assets during rollout.

## Advanced

P2 · Trade-off follow-up

**Why can users see different versions?**

Resolver and edge caches have separate lifetimes. Cache keys can create variants. I’d compare DNS, response age, origin version and the request dimensions that choose the variant.

## Scenario

P0 · Original practice incident

**A new release serves old JavaScript. What next?**

I’d check the HTML references and compare the edge and authorized origin version. I’d publish the missing versioned asset or correct the cached document with a scoped invalidation if required.

**Rollback** — I’d restore the compatible document and retain old assets if clients report new errors.

**Result I’d verify** — I’d verify the expected version from multiple client paths, monitor frontend errors and preserve compatibility through cache expiry.

## Tricky

P1 · Challenge the assumption

**Does invalidating an edge object purge browser caches?**

No. Client cache policy remains separate.

## Debugging

**P** — Check one safe response’s Age, Cache-Control, content identifier and cache status. Compare with the deployed manifest before invalidating anything.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X21](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html) · [X52](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-working-with.html) · [Y24](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-to-cloudfront-distribution.html) · [Y27](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Invalidation.html)

- [Manage how long content stays in the cache (expiration) - Amazon CloudFront](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html)
- [Working with hosted zones - Amazon Route 53](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-working-with.html)
- [Routing traffic to an Amazon CloudFront distribution by using your domain name - Amazon Route 53](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-to-cloudfront-distribution.html)
- [Invalidate files to remove content - Amazon CloudFront](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Invalidation.html)


---

[Load balancing and Auto Scaling](../../13-aws/load-balancing/README.md) · [RDS](../../13-aws/rds/README.md)
