# AWS Route 53 and CloudFront · 36 interview questions

<!-- expanded-subject: aws-dns-cdn -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/aws-dns-cdn.md) · [Scenarios and tricky](aws-dns-cdn-scenarios-and-tricky.md)

Read by AWS-specific topic. Route 53 determines DNS answers; CloudFront serves or forwards HTTP requests. Generic resolution mechanics are in Networking; focus here on AWS policy, delivery and operational decisions.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](aws-dns-cdn-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/aws-dns-cdn.md).
- [1. Route 53 hosted zones, records and naming](#topic-1) · 9 questions · [Basic](#dc101) / [Intermediate](#dc206) / [Advanced](#dc302)
- [2. Routing, health checks and regional failover](#topic-2) · 8 questions · [Basic](#dc106) / [Intermediate](#dc201) / [Advanced](#dc303)
- [3. CloudFront foundations and origins](#topic-3) · 7 questions · [Basic](#dc107) / [Intermediate](#dc215) / [Advanced](#dc307)
- [4. Caching, versioning and private content](#topic-4) · 9 questions · [Basic](#dc111) / [Intermediate](#dc208) / [Advanced](#dc301)
- [5. Monitoring, troubleshooting and cost](#topic-5) · 3 questions · [Intermediate](#dc214) / [Advanced](#dc305)

<a name="topic-1"></a>
## 1. Route 53 hosted zones, records and naming

**Basic**

<a name="dc101"></a>
### 1. What is Amazon Route 53?

**Interview answer**

Route 53 is AWS's managed DNS service. I use public hosted zones for internet-facing names and private hosted zones for internal VPC names. It can also register domains, route DNS answers using policies such as weighted or failover routing, and perform health checks. It does not proxy application traffic: it answers the DNS query, and the client then connects to the returned destination.

**Follow-up — Can you use Route 53 without registering the domain there?**

Yes; configure the registrar's delegation to the Route 53 name servers.

*References:* P0 · Documentation-based · [Welcome](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/Welcome.html) · [hosted zones working with](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-working-with.html) · [routing policy](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy.html)

<a name="dc102"></a>
### 2. What is a Route 53 hosted zone?

**Interview answer**

A hosted zone is a collection of DNS records for a domain or subdomain. In a public zone, authoritative name servers answer public DNS queries when the domain is delegated to them. A private hosted zone makes records available to associated VPCs through the VPC resolver. I verify the exact zone ID and whether it is public or private before editing, because similarly named zones can coexist.

**Follow-up — Does creating a public hosted zone automatically delegate a registered domain?**

No.

*References:* P0 · Documentation-based · [hosted zones working with](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-working-with.html) · [hosted zones private](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-private.html) · [domain name servers glue records](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/domain-name-servers-glue-records.html)

<a name="dc103"></a>
### 3. What is the difference between Route 53 A, AAAA, CNAME and alias records?

**Interview answer**

A maps a name to an IPv4 address, AAAA maps to IPv6 and CNAME points a name to another DNS name. A Route 53 alias is a service-specific record feature that can target supported AWS resources such as CloudFront or an ALB and returns the appropriate DNS data. Unlike a CNAME, supported alias records can be used at the zone apex. I select records based on target and address family.

**Follow-up — Can I use a CNAME record at the zone apex?**

No; use a suitable alias or other supported record approach.

*References:* P0 · Documentation-based · [ResourceRecordTypes](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/ResourceRecordTypes.html) · [resource record sets choosing alias non alias](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-choosing-alias-non-alias.html)

<a name="basic"></a>
<a name="dc104"></a>
### 4. How do Route 53 and CloudFront fit together?

**Interview answer**

Route 53 answers DNS queries for the application name. A suitable alias can point to CloudFront, whose edge locations serve cached responses or fetch from an origin. I’d investigate records and cached content independently. For a custom HTTPS site I also configure the same alternate domain name and a matching certificate on the distribution, so DNS resolves to an edge that recognizes the hostname.

**Follow-up — Does Route 53 sit in the HTTP request path?**

No.

*References:* P0 · Original on a reported topic · [routing to cloudfront distribution](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-to-cloudfront-distribution.html) · [HowCloudFrontWorks](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/HowCloudFrontWorks.html) · [resource record sets choosing alias non alias](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-choosing-alias-non-alias.html) · [E2](../research/INTERVIEW-EXPERIENCES.md#e2)

<a name="dc105"></a>
### 5. What is DNS TTL in Route 53?

**Interview answer**

TTL tells DNS resolvers how long they can normally cache a record. A lower TTL can reduce the time clients retain old answers after a change, but produces more DNS queries and does not erase cached answers already obtained. For an alias to an AWS resource, the target determines TTL behavior. I plan changes ahead and verify both authoritative answers and actual client resolution.

**Follow-up — Does changing TTL now shorten an old answer already cached under the previous TTL?**

No.

*References:* P0 · Original on a reported topic · [resource record sets values basic](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-values-basic.html) · [API_GetChange](https://docs.aws.amazon.com/Route53/latest/APIReference/API_GetChange.html) · [resource record sets choosing alias non alias](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-choosing-alias-non-alias.html) · [E76](../research/INTERVIEW-EXPERIENCES.md#e76)

**Intermediate**

<a name="dc206"></a>
### 6. How do public and private hosted zones work with the same domain name?

**Interview answer**

A public hosted zone can serve external users while a matching private zone serves internal names for associated VPCs. This is useful for different internal and public service endpoints. I verify VPC association and resolver behavior, and deliberately maintain the internal records. If a matching private zone has no record, the VPC resolver may return NXDOMAIN instead of falling back to public DNS, so I test both views.

**Follow-up — Does creating a private hosted zone change all internet DNS results?**

No.

*References:* P1 · Documentation-based · [hosted zones private](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-private.html) · [hosted zone private considerations](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zone-private-considerations.html) · [resolver](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver.html)

<a name="dc207"></a>
### 7. How would you point Route 53 to an ALB or CloudFront?

**Interview answer**

I identify the correct target DNS name and resource, then create an appropriate alias in the authoritative hosted zone. For CloudFront the alternate domain name must match the intended record and the distribution needs a suitable TLS certificate for HTTPS. I choose A and, if supported/enabled, AAAA as required. I do not pin the current service IP because managed targets can change their addresses.

**Follow-up — Can you enable Evaluate Target Health for an alias to CloudFront?**

No; that option is not supported for CloudFront alias targets.

*References:* P1 · Documentation-based · [resource record sets choosing alias non alias](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-choosing-alias-non-alias.html) · [routing to cloudfront distribution](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-to-cloudfront-distribution.html) · [CNAMEs](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/CNAMEs.html) · [resource record sets values failover](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-values-failover.html)

**Advanced**

<a name="dc302"></a>
### 8. How would you perform a low-risk DNS migration?

**Interview answer**

I capture existing records, delegation, target health and TTLs before changing anything. Where possible I lower the existing TTL sufficiently early, verify the new endpoint and certificate, then change a narrow record or weighted policy with a retained rollback target. I check authoritative DNS, propagation status and multiple client paths. I keep the old service available until the previous TTL and expected client transition have passed.

**Follow-up — Does GetChange INSYNC mean all recursive resolver caches are refreshed?**

No; it confirms Route 53 change propagation, not every client cache.

*References:* P1 · Documentation-based · [resource record sets values basic](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-values-basic.html) · [domain name servers glue records](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/domain-name-servers-glue-records.html) · [API_GetChange](https://docs.aws.amazon.com/Route53/latest/APIReference/API_GetChange.html) · [resource record sets editing](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-editing.html) · [SOA NSrecords](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/SOA-NSrecords.html)

<a name="dc308"></a>
### 9. How do you use DNSSEC securely with Route 53?

**Interview answer**

DNSSEC signing helps DNS validators verify DNS response authenticity. I prepare the hosted zone signing key, configure the appropriate DS relationship at the parent zone or registrar, and verify the validation chain before changing other settings. A broken chain can produce SERVFAIL for validating resolvers, so I plan rollovers and rollback carefully. DNSSEC does not encrypt DNS query content.

**Follow-up — Can you remove signing before removing the parent's DS safely?**

No; follow AWS's carefully ordered disabling procedure.

*References:* P1 · Documentation-based · [dns configuring dnssec](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-configuring-dnssec.html) · [domain name servers glue records](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/domain-name-servers-glue-records.html)

<a name="topic-2"></a>
## 2. Routing, health checks and regional failover

**Basic**

<a name="dc106"></a>
### 10. What routing policies does Route 53 support?

**Interview answer**

Route 53 lets me choose DNS answers using simple, weighted, latency, failover, geolocation, geoproximity, multivalue, IP-based and AZ-affinity routing where supported. I select the policy based on the outcome: weighted for gradual migrations, latency for lower estimated regional latency, and failover for primary/secondary recovery. These are DNS decisions, not a guarantee of exact HTTP traffic distribution or immediate failover.

**Follow-up — What is a simple policy useful for?**

A straightforward resource or group of values without advanced traffic policy.

*References:* P0 · Documentation-based · [routing policy](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy.html) · [routing policy weighted](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-weighted.html) · [routing policy latency](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-latency.html) · [routing policy geo](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-geo.html) · [routing policy failover](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-failover.html) · [routing policy multivalue](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-multivalue.html) · [routing policy azaffinity](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-azaffinity.html) · [routing policy ipbased](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-ipbased.html)

**Intermediate**

<a name="dc201"></a>
### 11. How would you configure weighted routing for a canary release?

**Interview answer**

I create records of the same name and type with unique set identifiers and assign weights, for example 90 for the existing target and 10 for the new one. I check both targets and keep rollback ready before updating weights. DNS resolvers cache answers, so the configured ratio guides DNS responses, not an exact percentage of HTTP requests. I watch actual errors and traffic before increasing the weight.

**Follow-up — Does a zero weight guarantee no answers under every health configuration?**

No; zero-weight behavior depends on health and other records.

*References:* P1 · Documentation-based · [routing policy weighted](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-weighted.html) · [dns failover determining health of endpoints](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover-determining-health-of-endpoints.html) · [resource record sets values basic](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-values-basic.html) · [health checks how route 53 chooses records](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/health-checks-how-route-53-chooses-records.html)

<a name="dc202"></a>
### 12. How does Route 53 failover routing work?

**Interview answer**

I configure primary and secondary records for the same DNS name and associate appropriate health checks or eligible alias target-health evaluation. Route 53 selects answers based on the health and failover configuration. I make the secondary genuinely ready to serve the workload, then test failover and recovery. Existing resolver caches and connections may continue using earlier destinations temporarily, so I verify from representative clients.

**Follow-up — Is DNS failover a substitute for database replication?**

No; the secondary application and data path must already support recovery.

*References:* P1 · Original on a reported topic · [routing policy failover](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-failover.html) · [dns failover](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover.html) · [dns failover determining health of endpoints](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover-determining-health-of-endpoints.html) · [resource record sets values basic](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-values-basic.html) · [health checks how route 53 chooses records](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/health-checks-how-route-53-chooses-records.html) · [E76](../research/INTERVIEW-EXPERIENCES.md#e76)

<a name="dc203"></a>
### 13. How do latency, geolocation and geoproximity policies differ?

**Interview answer**

Latency-based routing chooses an eligible AWS Region based on AWS latency measurements, not simply the closest geographic point. Geolocation picks records using the geographic origin of DNS queries and is useful for regional content decisions. Geoproximity considers location of resources and users with optional bias. I select based on the business requirement, add fallbacks and verify actual client results; DNS location is not the same as authenticated customer identity.

**Follow-up — Does geolocation enforce legal access restrictions by itself?**

No; enforce policy at the application or approved access layer.

*References:* P1 · Documentation-based · [routing policy latency](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-latency.html) · [routing policy geo](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-geo.html) · [routing policy geoproximity](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-geoproximity.html)

<a name="dc204"></a>
### 14. What is multivalue answer routing and why isn't it a load balancer?

**Interview answer**

Multivalue routing can return up to eight healthy records for a DNS query when health evaluation is configured. It helps clients receive multiple possible addresses, but clients and resolvers decide which answers to use and cache them. An application load balancer actively accepts and distributes requests among targets. I choose Route 53 for DNS-level decisions and a load balancer for request-level behavior.

**Follow-up — Can multivalue routing guarantee even HTTP request distribution?**

No.

*References:* P1 · Documentation-based · [routing policy multivalue](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-multivalue.html) · [routing policy](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy.html) · [dns failover determining health of endpoints](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover-determining-health-of-endpoints.html)

<a name="dc205"></a>
### 15. How do Route 53 health checks work?

**Interview answer**

Route 53 can check endpoint health using configured HTTP, HTTPS or TCP checks, combine checks, or monitor a CloudWatch alarm where appropriate. The result can influence eligible DNS records. I use a health target that represents real service readiness, allow the relevant checker access, and configure thresholds that avoid flapping. I also verify the actual user request, because a passing health endpoint may not cover all dependencies.

**Follow-up — Can public endpoint health checkers directly reach arbitrary private addresses?**

No; choose an appropriate supported private-health monitoring design.

*References:* P1 · Documentation-based · [dns failover](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover.html) · [health checks types](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/health-checks-types.html) · [dns failover determining health of endpoints](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover-determining-health-of-endpoints.html) · [health checks types](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/health-checks-types.html)

**Advanced**

<a name="dc303"></a>
### 16. How would you design multi-region failover with Route 53 and CloudFront?

**Interview answer**

I begin with the recovery objective and a tested second regional application and data path. Route 53 failover can steer DNS to a healthy regional service; CloudFront origin groups can instead fail over eligible requests between configured origins when prescribed errors occur. I decide which layer is appropriate and test recovery and failback. DNS caching and origin failover method limitations matter, so I don't promise zero downtime.

**Follow-up — Does CloudFront origin failover retry all methods?**

No; it supports failover for GET, HEAD and OPTIONS, subject to settings.

*References:* P1 · Documentation-based · [routing policy failover](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-failover.html) · [dns failover](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover.html) · [high_availability_origin_failover](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/high_availability_origin_failover.html) · [resource record sets values basic](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-values-basic.html)

<a name="dc309"></a>
### 17. When would you use Route 53 AZ-affinity or IP-based routing?

**Interview answer**

AZ-affinity routing can keep private VPC DNS traffic close to the querying workload's Availability Zone and fall back to less specific locations when configured health or matching records require it. IP-based routing can choose answers for defined client IP ranges when the operator understands their network distribution. I use these where their specific locality control is needed and test fallback; they are not substitutes for authorization or an application load balancer.

**Follow-up — What happens if the closest AZ-affinity record is unhealthy?**

Route 53 can consider the next less specific configured location, according to the policy and health setup.

*References:* P1 · Documentation-based · [routing policy azaffinity](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-azaffinity.html) · [routing policy ipbased](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-ipbased.html) · [health checks how route 53 chooses records](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/health-checks-how-route-53-chooses-records.html)

<a name="topic-3"></a>
## 3. CloudFront foundations and origins

**Basic**

<a name="dc107"></a>
### 18. What is Amazon CloudFront?

**Interview answer**

CloudFront is AWS's content delivery network. Users connect to its edge network, which can serve cached content or communicate with an origin such as S3 or an application load balancer. This can reduce latency and origin workload and provide a common HTTPS delivery layer. I can use it for static assets and dynamic content, selecting cache behavior carefully for the path.

**Follow-up — Does every request reach the origin?**

No; eligible cache hits may be served at the edge.

*References:* P0 · Original on a reported topic · [Introduction](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Introduction.html) · [HowCloudFrontWorks](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/HowCloudFrontWorks.html) · [E75](../research/INTERVIEW-EXPERIENCES.md#e75)

<a name="dc108"></a>
### 19. What are CloudFront origins, distributions and cache behaviors?

**Interview answer**

A distribution is the CloudFront configuration that receives viewer requests. Origins define where CloudFront fetches content, and behaviors map request path patterns to origins and settings such as allowed methods, cache and access rules. For example I may send /assets/* to a private S3 origin and /api/* to an application origin with caching disabled. The default behavior handles requests that do not match another ordered behavior.

**Follow-up — Can one distribution have multiple origins?**

Yes.

*References:* P0 · Documentation-based · [distribution web values specify](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/distribution-web-values-specify.html) · [DownloadDistS3AndCustomOrigins](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistS3AndCustomOrigins.html) · [DownloadDistValuesCacheBehavior](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistValuesCacheBehavior.html)

<a name="dc109"></a>
### 20. What is a CloudFront cache hit versus a cache miss?

**Interview answer**

A cache hit means CloudFront can answer from a suitable cached object, while a miss means it needs to obtain content upstream, subject to the distribution and cache behavior. After fetching an eligible response it may cache it for the configured lifetime. I use response cache status, Age where present and origin metrics to identify misses rather than assuming that every response is cached.

**Follow-up — Does a miss always indicate a failure?**

No; initial requests and new cache-key variants normally miss.

*References:* P0 · Documentation-based · [HowCloudFrontWorks](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/HowCloudFrontWorks.html) · [controlling the cache key](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/controlling-the-cache-key.html) · [Expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html)

<a name="dc110"></a>
### 21. What is Origin Access Control in CloudFront?

**Interview answer**

OAC allows CloudFront to authenticate requests to supported private origins, commonly a regular S3 bucket origin. I keep the bucket private and authorize the intended distribution through a narrowly scoped bucket policy. For S3 the recommended signing option uses signed origin requests. This prevents direct anonymous reads while viewers can access approved content through CloudFront. The S3 website endpoint is a different origin type and does not support S3 OAC.

**Follow-up — Is OAC the same as authenticating the viewer?**

No; it governs the CloudFront-to-origin path.

*References:* P0 · Documentation-based · [private content restricting access to s3](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html) · [DownloadDistS3AndCustomOrigins](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistS3AndCustomOrigins.html)

<a name="dc112"></a>
### 22. How do you secure HTTPS on a CloudFront custom domain?

**Interview answer**

I add the alternate domain name to the distribution and attach a trusted certificate that covers the hostname. For an ACM certificate used by CloudFront on the viewer side, it must be in us-east-1. Then I route the custom name to the distribution and enforce appropriate viewer HTTPS behavior. CloudFront-to-origin HTTPS is a separate connection with its own certificate and hostname requirements.

**Follow-up — Does a valid viewer certificate guarantee the origin certificate is valid?**

No.

*References:* P0 · Documentation-based · [CNAMEs](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/CNAMEs.html) · [cnames and https requirements](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/cnames-and-https-requirements.html) · [using https](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-https.html) · [routing to cloudfront distribution](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-to-cloudfront-distribution.html)

**Intermediate**

<a name="dc215"></a>
### 23. What are CloudFront VPC origins?

**Interview answer**

CloudFront can use supported application and network load balancers or EC2 instances in private VPC subnets as origins through its VPC origin feature. I consider it when the application origin should not be directly internet-facing. I check current feature and origin constraints, security rules, route requirements and viewer access configuration. Keeping a private origin reduces direct exposure, but the application still needs authentication and secure network controls.

**Follow-up — Can an ordinary public HTTP origin automatically become private because CloudFront points to it?**

No; configure a supported VPC origin or other approved origin access design.

*References:* P1 · Documentation-based · [private content vpc origins](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-vpc-origins.html) · [DownloadDistS3AndCustomOrigins](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistS3AndCustomOrigins.html)

**Advanced**

<a name="dc307"></a>
### 24. How do you secure a public website delivered by CloudFront?

**Interview answer**

I enforce HTTPS with a trusted certificate, restrict the origin so it cannot be bypassed where supported, use least-privilege access policies and apply WAF or other approved protections based on risk. For private content I use authenticated delivery and signed requests where appropriate. I monitor blocked and allowed requests and test the legitimate path; I do not expose the origin to simplify debugging.

**Follow-up — Does attaching WAF guarantee an application has no vulnerabilities?**

No; application security and correct rules still matter.

*References:* P1 · Documentation-based · [private content restricting access to s3](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html) · [using https](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-https.html) · [cloudfront features](https://docs.aws.amazon.com/waf/latest/developerguide/cloudfront-features.html) · [PrivateContent](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/PrivateContent.html) · [modifying response headers](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/modifying-response-headers.html) · [private content vpc origins](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-vpc-origins.html)

<a name="topic-4"></a>
## 4. Caching, versioning and private content

**Basic**

<a name="dc111"></a>
### 25. What are CloudFront invalidations?

**Interview answer**

An invalidation asks CloudFront to remove cached objects matching specified paths so subsequent eligible requests fetch fresh content. I use a narrow invalidation for an urgent replacement when versioned filenames are not practical. It is asynchronous and doesn't remove copies in browser or third-party caches. I prefer immutable asset filenames for normal releases and track invalidation completion when I must use one.

**Follow-up — Does invalidation delete the object in S3?**

No.

*References:* P0 · Documentation-based · [Invalidation](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Invalidation.html) · [UpdatingExistingObjects](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/UpdatingExistingObjects.html)

**Intermediate**

<a name="dc208"></a>
### 26. What is the difference between a CloudFront cache policy and origin request policy?

**Interview answer**

The cache policy determines which request values form the cache key and sets cache lifetime bounds. An origin request policy forwards extra request information to the origin without necessarily adding it to the cache key. Values in the cache key are also sent to the origin. I separate them deliberately: only key by response-changing inputs and forward additional values if needed by an uncached or correctly varied origin.

**Follow-up — Can forwarding an authorization-related value without varying the cache be unsafe?**

Yes; private responses can be mixed if caching is not designed safely.

*References:* P1 · Documentation-based · [cache key understand cache policy](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/cache-key-understand-cache-policy.html) · [origin request understand origin request policy](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/origin-request-understand-origin-request-policy.html) · [controlling the cache key](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/controlling-the-cache-key.html) · [controlling origin requests](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/controlling-origin-requests.html)

<a name="dc209"></a>
### 27. How does CloudFront decide which content is cached?

**Interview answer**

CloudFront selects the matching behavior, considers the method and cache policy, and uses origin freshness headers within configured minimum and maximum TTL constraints. When headers are missing, a default TTL may apply. I choose long cache lifetimes for immutable assets and short or disabled caching for HTML and personalized APIs. A nonzero minimum TTL can override no-cache, no-store and private directives, so I use care with sensitive responses.

**Follow-up — Does Cache-Control: no-store always guarantee CloudFront will not cache?**

Not if the cache policy's minimum TTL is greater than zero.

*References:* P1 · Documentation-based · [Expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html) · [DownloadDistValuesCacheBehavior](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistValuesCacheBehavior.html) · [cache key understand cache policy](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/cache-key-understand-cache-policy.html) · [using managed cache policies](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-managed-cache-policies.html)

<a name="intermediate"></a>
<a name="dc210"></a>
### 28. What is your asset update strategy?

**Interview answer**

I’d give immutable assets versioned filenames and keep the document linking them appropriately fresh. That lets old and new pages resolve their own assets during rollout. I publish the new assets before switching the HTML or manifest, keep earlier assets until client cache lifetimes expire, and use a targeted invalidation only if necessary. This means I can roll back the document without depending on immediate cache clearing.

**Follow-up — Should you delete old JavaScript files as soon as deployment finishes?**

No; older cached pages can still reference them.

*References:* P1 · Documentation-based · [UpdatingExistingObjects](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/UpdatingExistingObjects.html) · [Expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html) · [Invalidation](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Invalidation.html)

<a name="dc211"></a>
### 29. How do signed URLs and signed cookies differ in CloudFront?

**Interview answer**

Signed URLs provide controlled access to specific protected content using a signed policy and expiration. Signed cookies are convenient when a user needs multiple restricted files without adding signatures to each URL. I configure trusted key groups and restrict access in the behavior, protect the signing key and keep the origin private. A CloudFront signed request differs from an S3 presigned request.

**Follow-up — Does a signed viewer URL automatically protect the direct S3 URL?**

No; configure origin access separately.

*References:* P1 · Documentation-based · [PrivateContent](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/PrivateContent.html) · [private content signed urls](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-signed-urls.html) · [private content signed cookies](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-signed-cookies.html)

<a name="dc212"></a>
### 30. How do you deliver dynamic APIs safely using CloudFront?

**Interview answer**

I create an API behavior with the necessary HTTP methods and origin request forwarding, usually disabling caching for authenticated or user-specific responses. I enforce HTTPS and origin access controls, and test correct authorization and response headers. If an API response is deliberately cacheable, I ensure all response-changing dimensions appear in the cache key. I never sacrifice data isolation for a better hit rate.

**Follow-up — Are POST requests cached like GET responses?**

No; CloudFront supports forwarding methods but only specific response methods are cacheable.

*References:* P1 · Documentation-based · [DownloadDistValuesCacheBehavior](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistValuesCacheBehavior.html) · [cache key understand cache policy](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/cache-key-understand-cache-policy.html) · [origin request understand origin request policy](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/origin-request-understand-origin-request-policy.html) · [using managed cache policies](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-managed-cache-policies.html)

<a name="dc213"></a>
### 31. What is a response headers policy in CloudFront?

**Interview answer**

A response headers policy adds or changes selected viewer response headers, for example CORS or security headers, consistently at the distribution. It is separate from cache policy and origin request policy. I choose headers to match the application's behavior, test browser preflight and request authorization, and avoid broad production CORS or blanket header overrides without review.

**Follow-up — Does adding a CORS response header authenticate the viewer?**

No.

*References:* P1 · Documentation-based · [modifying response headers](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/modifying-response-headers.html) · [DownloadDistValuesCacheBehavior](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistValuesCacheBehavior.html)

**Advanced**

<a name="advanced"></a>
<a name="dc301"></a>
### 32. Why can users see different versions?

**Interview answer**

Resolver and edge caches have separate lifetimes. Cache keys can create variants. I’d compare DNS, response age, origin version and the request dimensions that choose the variant. I would also consider browser caching, stale content and the configured old/new release references. I fix the responsible layer rather than changing DNS, invalidating everything and restarting the origin at once.

**Follow-up — Does changing a DNS record purge CloudFront cached objects?**

No.

*References:* P1 · Documentation-based · [Expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html) · [controlling the cache key](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/controlling-the-cache-key.html) · [resource record sets values basic](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-values-basic.html) · [UpdatingExistingObjects](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/UpdatingExistingObjects.html)

<a name="dc304"></a>
### 33. How do you design a cache key without causing a security or cost issue?

**Interview answer**

I identify exactly which values change the origin response, such as permitted language or format selectors. I avoid adding every header, cookie or tracking query parameter to the key because that fragments the cache. For personalized responses I normally disable caching instead of trying to key by every identity. I test same-input hits, necessary variants and negative cross-user isolation before release.

**Follow-up — Should you use a shared cache for authenticated account data to improve performance?**

Generally no; disable caching unless isolation has been deliberately proven.

*References:* P1 · Documentation-based · [cache key understand cache policy](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/cache-key-understand-cache-policy.html) · [controlling the cache key](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/controlling-the-cache-key.html) · [origin request understand origin request policy](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/origin-request-understand-origin-request-policy.html) · [using managed cache policies](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-managed-cache-policies.html)

<a name="topic-5"></a>
## 5. Monitoring, troubleshooting and cost

**Intermediate**

<a name="dc214"></a>
### 34. How do you monitor Route 53 and CloudFront?

**Interview answer**

For Route 53 I inspect relevant public hosted-zone query logs or VPC resolver logs where enabled, and health check status. For CloudFront I check request counts, error rates, cache-hit metrics where available and standard or real-time logs as appropriate. I correlate hostname, path, response status, edge information and time, then compare origin logs. DNS query volume and HTTP request volume are different signals.

**Follow-up — Does Route 53 public query logging record all browser HTTP requests?**

No.

*References:* P1 · Documentation-based · [query logs](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/query-logs.html) · [resolver query logs](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver-query-logs.html) · [monitoring using cloudwatch](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/monitoring-using-cloudwatch.html) · [AccessLogs](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/AccessLogs.html)

**Advanced**

<a name="dc305"></a>
### 35. How do you debug CloudFront 403, 502 and 504 responses?

**Interview answer**

I first establish the path, distribution, time and response error, then compare a safe viewer response with origin-side evidence. A 403 can be access policy, WAF or geographic/signed-content restrictions; 502 can be origin TLS, DNS or upstream issues; 504 often means timeout or an upstream gateway failure. I use logs and configuration to identify the cause and account for cached error responses after the fix.

**Follow-up — Does a CloudFront 502 always mean the origin process crashed?**

No.

*References:* P1 · Documentation-based · [http 403 permission denied](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/http-403-permission-denied.html) · [http 502 bad gateway](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/http-502-bad-gateway.html) · [http 504 gateway timeout](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/http-504-gateway-timeout.html) · [custom error pages expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/custom-error-pages-expiration.html)

<a name="dc306"></a>
### 36. How do you optimize CloudFront cost while improving performance?

**Interview answer**

I measure transfer, request volumes, hit rate, origin traffic, optional features and current plan pricing. I use compression where supported, immutable asset names, suitable TTLs and a small meaningful cache key to avoid unnecessary origin calls and invalidations. I consider current cost plans and workload location without assuming a fixed rate. I never increase caching on personalized data solely to save money.

**Follow-up — Does increasing hit rate always improve user experience?**

No; stale or wrongly shared content can be worse.

*References:* P1 · Documentation-based · [pricing](https://aws.amazon.com/cloudfront/pricing/) · [pricing](https://aws.amazon.com/route53/pricing/) · [controlling the cache key](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/controlling-the-cache-key.html) · [UpdatingExistingObjects](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/UpdatingExistingObjects.html) · [ServingCompressedFiles](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/ServingCompressedFiles.html) · [monitoring using cloudwatch](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/monitoring-using-cloudwatch.html)

## Quick revision

- [What is Amazon Route 53?](#dc101) · [How do public and private hosted zones work with the same domain name?](#dc206) · [How would you perform a low-risk DNS migration?](#dc302)
- [What routing policies does Route 53 support?](#dc106) · [How would you configure weighted routing for a canary release?](#dc201) · [How would you design multi-region failover with Route 53 and CloudFront?](#dc303)
- [What is Amazon CloudFront?](#dc107) · [What are CloudFront VPC origins?](#dc215) · [How do you secure a public website delivered by CloudFront?](#dc307)
- [What are CloudFront invalidations?](#dc111) · [What is the difference between a CloudFront cache policy and origin request policy?](#dc208) · [Why can users see different versions?](#dc301)
- [How do you monitor Route 53 and CloudFront?](#dc214) · [How do you debug CloudFront 403, 502 and 504 responses?](#dc305)

## References

Official technical references reviewed in this chapter.

- [http 403 permission denied](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/http-403-permission-denied.html)
- [http 502 bad gateway](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/http-502-bad-gateway.html)
- [http 504 gateway timeout](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/http-504-gateway-timeout.html)
- [Welcome](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/Welcome.html)
- [hosted zones working with](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-working-with.html)
- [hosted zones private](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-private.html)
- [domain register](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/domain-register.html)
- [ResourceRecordTypes](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/ResourceRecordTypes.html)
- [resource record sets choosing alias non alias](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-choosing-alias-non-alias.html)
- [routing to cloudfront distribution](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-to-cloudfront-distribution.html)
- [routing policy](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy.html)
- [routing policy simple](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-simple.html)
- [routing policy weighted](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-weighted.html)
- [routing policy latency](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-latency.html)
- [routing policy geo](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-geo.html)
- [routing policy failover](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-failover.html)
- [routing policy multivalue](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-multivalue.html)
- [routing policy geoproximity](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-geoproximity.html)
- [dns failover](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover.html)
- [dns failover determining health of endpoints](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover-determining-health-of-endpoints.html)
- [dns failover](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover.html)
- [resource record sets values basic](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-values-basic.html)
- [domain name servers glue records](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/domain-name-servers-glue-records.html)
- [resource record sets editing](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-editing.html)
- [resolver](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver.html)
- [hosted zone private considerations](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zone-private-considerations.html)
- [query logs](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/query-logs.html)
- [resolver query logs](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver-query-logs.html)
- [dns configuring dnssec](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-configuring-dnssec.html)
- [pricing](https://aws.amazon.com/route53/pricing/)
- [Introduction](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Introduction.html)
- [HowCloudFrontWorks](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/HowCloudFrontWorks.html)
- [distribution web values specify](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/distribution-web-values-specify.html)
- [DownloadDistS3AndCustomOrigins](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistS3AndCustomOrigins.html)
- [DownloadDistValuesCacheBehavior](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistValuesCacheBehavior.html)
- [controlling the cache key](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/controlling-the-cache-key.html)
- [cache key understand cache policy](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/cache-key-understand-cache-policy.html)
- [controlling origin requests](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/controlling-origin-requests.html)
- [Expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html)
- [Invalidation](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Invalidation.html)
- [UpdatingExistingObjects](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/UpdatingExistingObjects.html)
- [using https](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-https.html)
- [cnames and https requirements](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/cnames-and-https-requirements.html)
- [CNAMEs](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/CNAMEs.html)
- [private content restricting access to s3](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html)
- [HTTPStatusCodes](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/HTTPStatusCodes.html)
- [custom error pages expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/custom-error-pages-expiration.html)
- [AccessLogs](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/AccessLogs.html)
- [monitoring using cloudwatch](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/monitoring-using-cloudwatch.html)
- [PrivateContent](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/PrivateContent.html)
- [private content signed urls](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-signed-urls.html)
- [private content signed cookies](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-signed-cookies.html)
- [modifying response headers](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/modifying-response-headers.html)
- [ServingCompressedFiles](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/ServingCompressedFiles.html)
- [cloudfront features](https://docs.aws.amazon.com/waf/latest/developerguide/cloudfront-features.html)
- [high_availability_origin_failover](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/high_availability_origin_failover.html)
- [pricing](https://aws.amazon.com/cloudfront/pricing/)
- [API_GetChange](https://docs.aws.amazon.com/Route53/latest/APIReference/API_GetChange.html)
- [health checks types](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/health-checks-types.html)
- [SOA NSrecords](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/SOA-NSrecords.html)
- [using managed cache policies](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-managed-cache-policies.html)
- [origin request understand origin request policy](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/origin-request-understand-origin-request-policy.html)
- [dns failover simple configs](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover-simple-configs.html)
- [resource record sets values failover](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-values-failover.html)
- [health checks how route 53 chooses records](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/health-checks-how-route-53-chooses-records.html)
- [routing policy azaffinity](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-azaffinity.html)
- [private content vpc origins](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-vpc-origins.html)
- [routing policy ipbased](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-ipbased.html)
- [manpage](https://curl.se/docs/manpage.html)
- [get hosted zone](https://docs.aws.amazon.com/cli/latest/reference/route53/get-hosted-zone.html)
- [get change](https://docs.aws.amazon.com/cli/latest/reference/route53/get-change.html)
- [list resource record sets](https://docs.aws.amazon.com/cli/latest/reference/route53/list-resource-record-sets.html)
- [get health check status](https://docs.aws.amazon.com/cli/latest/reference/route53/get-health-check-status.html)
- [get distribution config](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/get-distribution-config.html)
- [get distribution](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/get-distribution.html)
- [get cache policy](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/get-cache-policy.html)
- [get public access block](https://docs.aws.amazon.com/cli/latest/reference/s3api/get-public-access-block.html)
- [get dnssec](https://docs.aws.amazon.com/cli/latest/reference/route53/get-dnssec.html)

[Home](../README.md) · [Concepts](aws-dns-cdn.md) · [Scenarios and tricky](aws-dns-cdn-scenarios-and-tricky.md) · [Debug](../cheatsheets/aws-dns-cdn.md)
