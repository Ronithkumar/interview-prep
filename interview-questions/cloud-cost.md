# FinOps and cloud cost · 27 interview questions

<!-- expanded-subject: cloud-cost -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/cloud-cost.md) · [Scenarios and tricky](cloud-cost-scenarios-and-tricky.md)

Learn cloud cost through consumption, rate, unit economics and ownership. Use fictional arithmetic for interview reasoning and verify real prices and workload constraints before spending decisions.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](cloud-cost-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/cloud-cost.md).
- [1. FinOps visibility and ownership](#topic-1) · 11 questions · [Basic](#fc101) / [Intermediate](#fc202) / [Advanced](#fc304)
- [2. Compute, storage and networking optimization](#topic-2) · 13 questions · [Basic](#fc108) / [Intermediate](#fc201)
- [3. Guardrails, measurement and reliability](#topic-3) · 3 questions · [Advanced](#fc301)

<a name="topic-1"></a>
## 1. FinOps visibility and ownership

**Basic**

<a name="basic"></a>
<a name="fc101"></a>
### 1. How would you investigate an unexpected AWS bill increase?

**Interview answer**

I’d compare equivalent periods and break the change down by account, service, Region and usage type. I’d separate changes in consumption from changes in effective rate and tie the largest contributor to an owner or release. For example, more NAT data processed after a new deployment may explain growth even if the EC2 count is unchanged. I’d confirm the explanation with usage evidence before changing anything.

**Follow-up — Which view would you start with?**

Existing Cost Explorer reports using consistent cost basis and complete comparable windows.

*References:* P0 · Documentation-based · [AWS Cost Explorer](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html) · [AWS Cost Anomaly Detection](https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html) · [cost alloc tags](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/cost-alloc-tags.html)

<a name="fc102"></a>
### 2. What is FinOps?

**Interview answer**

FinOps is a collaborative practice that helps engineering, finance and business teams understand technology spend and improve its value. It is not just cutting bills; I’d make costs visible, allocate ownership, prioritize improvements and verify the results. For example, lowering cost per successful request while maintaining reliability is more useful than a smaller bill caused by fewer customers.

**Follow-up — Is FinOps only a finance department responsibility?**

No; technical and business teams share accountability.

*References:* P0 · Documentation-based · [framework](https://www.finops.org/framework/) · [unit economics](https://www.finops.org/framework/capabilities/unit-economics/)

<a name="fc103"></a>
### 3. What is cost allocation?

**Interview answer**

Cost allocation assigns spend to meaningful owners such as products, teams or environments. On AWS I’d use account structure, activated cost allocation tags and defined allocation rules. Shared infrastructure needs transparent treatment, such as allocation by measured use or agreed proportions. I’d continually review unallocated spend rather than guessing which team owns a resource.

**Follow-up — Does tagging a resource immediately appear in every cost report?**

No. Activation, resource support and billing data timing matter.

*References:* P0 · Documentation-based · [framework](https://www.finops.org/framework/) · [cost alloc tags](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/cost-alloc-tags.html)

<a name="fc104"></a>
### 4. What is the difference between showback and chargeback?

**Interview answer**

Showback makes attributed spend visible to teams so they understand usage and drivers. Chargeback allocates cost to teams through actual internal financial processes. I’d first build trustworthy allocation and communicate shared-cost rules, then work with finance to adopt the right approach. Neither process should encourage teams to sacrifice availability merely to reduce their own line item.

**Follow-up — Can both use the same allocation model?**

Yes, if definitions and ownership rules match.

*References:* P0 · Documentation-based · [framework](https://www.finops.org/framework/) · [docs](https://opencost.io/docs/)

<a name="fc105"></a>
### 5. What is AWS Cost Explorer?

**Interview answer**

Cost Explorer visualizes and analyzes AWS spend and usage. I’d filter and group reports by service, account, region or usage type, compare consistent time periods and investigate cost drivers. It can also provide forecasts and recommendations. I’d avoid treating incomplete data as a final invoice, and note that API access can incur charges separately from the console interface.

**Follow-up — Can the report prove exact application ownership by itself?**

No; combine with tags, resource evidence and owner confirmation.

*References:* P0 · Documentation-based · [AWS Cost Explorer](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html)

<a name="fc106"></a>
### 6. What is an AWS Budget?

**Interview answer**

AWS Budgets monitors selected cost or usage against a configured target and can notify when actual or forecast spending crosses thresholds. It can also support configured actions, such as restricting additional provisioning. I’d establish budgets per owner and use recipients who can respond. A budget is not a guaranteed hard limit on every charge, so governance and service controls remain important.

**Follow-up — Will a budget alert stop resources automatically?**

Not by default; actions require separate configuration and scope.

*References:* P0 · Documentation-based · [AWS Budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html)

<a name="fc107"></a>
### 7. What is AWS Cost Anomaly Detection?

**Interview answer**

It detects unusual spend patterns relative to learned historical behavior and can notify owners. I’d use it alongside fixed budgets, because a sudden increase can be important even if total spend does not exceed a monthly target. Once alerted, I’d inspect the contributing service, account, region and usage type, validate the underlying change and document the outcome.

**Follow-up — Does every anomaly mean waste?**

No. Legitimate business demand or planned releases can create anomalies.

*References:* P0 · Documentation-based · [AWS Cost Anomaly Detection](https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html)

<a name="fc112"></a>
### 8. What is unit economics in cloud operations?

**Interview answer**

A unit cost relates spend to a useful business or technical output, for example cost per successful quote or thousand completed API requests. It tells me whether the system is becoming more efficient even if traffic grows. I’d define both allocated spend and valid successful output consistently and measure reliability alongside cost. Failed and retried requests can distort the result if definitions are unclear.

**Follow-up — Does total cost growing always imply inefficiency?**

No. Cost per useful unit may decline as demand increases.

*References:* P0 · Documentation-based · [unit economics](https://www.finops.org/framework/capabilities/unit-economics/)

**Intermediate**

<a name="fc202"></a>
### 9. How do cost allocation tags work on AWS?

**Interview answer**

I’d define a small consistent set of tags such as owner, application, environment and cost center, then activate relevant tags for cost reporting. Not every charge can be tagged, so I’d use additional account or category rules and track unallocated costs. I’d avoid sensitive information in tags, and review tag coverage continuously because resources can be provisioned outside the usual path.

**Follow-up — What about shared load balancer costs?**

Use an explicitly documented shared allocation rule.

*References:* P1 · Documentation-based · [cost alloc tags](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/cost-alloc-tags.html)

<a name="fc203"></a>
### 10. How do you build a cloud cost forecast?

**Interview answer**

I’d start with historical usage and effective rates, adjust for planned launches, seasonality and planned capacity changes, and record assumptions. I’d forecast a range rather than claiming exact future spend. For example, increased customer demand may add compute and transfer costs differently. I’d compare actual versus forecast periodically and involve owners when assumptions or business demand change.

**Follow-up — Why not extrapolate the last partial day?**

It may not represent complete usage or late-arriving billing data.

*References:* P1 · Documentation-based · [AWS Budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html) · [AWS Cost Explorer](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html) · [framework](https://www.finops.org/framework/)

**Advanced**

<a name="fc304"></a>
### 11. How would you allocate shared Kubernetes cost across teams?

**Interview answer**

I’d collect workload ownership labels and allocate compute and other supported costs using a documented model, while distinguishing direct usage, requested capacity, idle capacity and platform overhead. Shared components may need separate allocation based on measured use or agreed proportions. I’d reconcile totals to the billing source so the model remains useful for teams and finance.

**Follow-up — Is estimated pod cost always equal to final invoice?**

No; reconcile billing discounts, fixed charges and shared resources.

*References:* P1 · Documentation-based · [docs](https://opencost.io/docs/) · [framework](https://www.finops.org/framework/) · [cost alloc tags](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/cost-alloc-tags.html)

<a name="topic-2"></a>
## 2. Compute, storage and networking optimization

**Basic**

<a name="fc108"></a>
### 12. What is rightsizing?

**Interview answer**

Rightsizing means choosing resource capacity that matches actual workload needs instead of paying for unused or insufficient capacity. I’d consider CPU, memory, storage, throughput, peak demand and availability headroom. Recommendations can identify candidates, but I’d validate performance under realistic demand and roll back if service targets worsen. A low average CPU is not enough evidence to resize production safely.

**Follow-up — Can Compute Optimizer choose the final size for you?**

It recommends candidates; engineering must validate workload constraints.

*References:* P0 · Original on a reported topic · [AWS Compute Optimizer](https://docs.aws.amazon.com/compute-optimizer/latest/ug/what-is-compute-optimizer.html) · [E106](../research/INTERVIEW-EXPERIENCES.md#e106)

<a name="fc109"></a>
### 13. What are On-Demand, Reserved Instances, Savings Plans and Spot?

**Interview answer**

On-Demand provides flexible usage without the same long-term commitment. Reserved Instances are billing discounts tied to eligible matching usage, and Savings Plans exchange a sustained spending commitment for eligible usage discounts. Spot uses spare capacity and can be interrupted. I’d match each model to workload predictability and resilience, instead of buying discounts before understanding baseline demand.

**Follow-up — Which model fits interruption-tolerant batch work?**

Spot can be suitable when retry/checkpoint behavior is designed.

*References:* P0 · Documentation-based · [ec2 reserved instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-reserved-instances.html) · [AWS Savings Plans](https://docs.aws.amazon.com/savingsplans/latest/userguide/what-is-savings-plans.html) · [using spot instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-spot-instances.html)

<a name="fc110"></a>
### 14. What is S3 lifecycle cost optimization?

**Interview answer**

Lifecycle rules can transition eligible objects to different storage classes or expire them according to policy. I’d first understand access frequency, required retrieval speed, retention rules and the fees associated with transitions and retrieval. For example, approved archival logs may move to lower-cost storage, but frequently restored data can be more expensive or slower there. I’d scope rules carefully.

**Follow-up — Can lifecycle expiration delete data?**

Yes. Confirm retention, versioning behavior and approval before applying.

*References:* P0 · Original on a reported topic · [S3 object lifecycle management](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html) · [E106](../research/INTERVIEW-EXPERIENCES.md#e106)

<a name="fc111"></a>
### 15. What causes NAT gateway charges?

**Interview answer**

An AWS NAT gateway can incur hourly charges and data processing charges based on bytes handled, and other data transfer charges may also apply. I’d map which private resources send traffic through it and where the traffic goes. For S3 or supported AWS services, compare suitable VPC endpoints and their charges or constraints. Avoid changing routing without preserving connectivity and security.

**Follow-up — Can a NAT gateway with no traffic cost money?**

Yes. Availability hours are charged.

*References:* P0 · Documentation-based · [NAT gateway pricing](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-pricing.html)

**Intermediate**

<a name="intermediate"></a>
<a name="fc201"></a>
### 16. What would you optimize first?

**Interview answer**

I’d look for confirmed waste with a reversible action and a measurable saving. For variable traffic I’d compare cost per successful operation alongside total cost. For example, an unused dev resource with confirmed ownership can be scheduled off rather than resizing a critical production database. I’d prioritize financial impact, risk, engineering effort and verified savings, then measure the result.

**Follow-up — Would you immediately delete an unattached volume?**

No; verify ownership, dependencies, retention and approved actions.

*References:* P1 · Documentation-based · [AWS Compute Optimizer](https://docs.aws.amazon.com/compute-optimizer/latest/ug/what-is-compute-optimizer.html) · [unit economics](https://www.finops.org/framework/capabilities/unit-economics/)

<a name="fc204"></a>
### 17. What is the difference between Savings Plans and Reserved Instances?

**Interview answer**

Savings Plans are a financial commitment measured per hour for a term, with coverage depending on plan type. EC2 Reserved Instances provide eligible discounts against usage matching their attributes, and some zonal RIs also provide capacity benefits. I’d compare flexibility, baseline usage, existing commitments and risk before recommending either. I would not purchase a long-term commitment without financial approval.

**Follow-up — Does a Compute Savings Plan reserve physical EC2 capacity?**

No; billing commitment and capacity reservation are separate.

*References:* P1 · Documentation-based · [AWS Savings Plans](https://docs.aws.amazon.com/savingsplans/latest/userguide/what-is-savings-plans.html) · [ec2 reserved instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-reserved-instances.html)

<a name="fc205"></a>
### 18. What are commitment coverage and utilization?

**Interview answer**

Coverage describes the proportion of eligible usage receiving commitment benefit, while utilization describes how much purchased commitment is being used. A low coverage value may mean there is eligible On-Demand usage left, while low utilization can mean we bought too much or changed workloads. I’d examine both and the effective cost before making another financial commitment.

**Follow-up — Can high coverage and low utilization happen together?**

Yes, if commitments exceed matching demand.

*References:* P1 · Documentation-based · [AWS Savings Plans](https://docs.aws.amazon.com/savingsplans/latest/userguide/what-is-savings-plans.html) · [AWS Budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html) · [ec2 reserved instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-reserved-instances.html)

<a name="fc206"></a>
### 19. How do you decide when Spot Instances are appropriate?

**Interview answer**

I’d use Spot for workloads that can tolerate capacity interruptions, such as retryable background jobs with checkpointing or sufficiently redundant stateless components. I’d diversify capacity options and keep required service availability in mind. If the workload needs uninterrupted capacity or contains unprotected state, another purchase model may be safer despite a higher headline rate.

**Follow-up — Does cheaper Spot mean every production workload should use it?**

No. Compare operational risk, retries and recovery costs.

*References:* P1 · Original on a reported topic · [using spot instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-spot-instances.html) · [E107](../research/INTERVIEW-EXPERIENCES.md#e107)

<a name="fc207"></a>
### 20. How do you optimize Kubernetes cluster cost?

**Interview answer**

I’d allocate capacity and usage by namespace or workload using consistent metrics, examine idle node capacity, requests, utilization and scaling behavior, and match resource requests to measured needs. Then I’d evaluate node sizing and safe consolidation with owners. I’d keep spare capacity and scheduling constraints for failure recovery, and compare cost per useful operation rather than blindly packing nodes.

**Follow-up — Does a pod without CPU usage cost nothing?**

No. Allocated capacity and shared infrastructure still incur cost.

*References:* P1 · Documentation-based · [docs](https://opencost.io/docs/) · [AWS Compute Optimizer](https://docs.aws.amazon.com/compute-optimizer/latest/ug/what-is-compute-optimizer.html) · [unit economics](https://www.finops.org/framework/capabilities/unit-economics/)

<a name="fc208"></a>
### 21. How do you identify and safely handle idle resources?

**Interview answer**

I’d use existing utilization and inventory data to identify candidates such as unused dev instances, unattached storage, forgotten load balancers or unused addresses. I’d check ownership, schedules, monitoring, dependencies and whether resources are needed for recovery or compliance. A reversible stop or scheduled pause may be safer than deletion when supported and approved. Then reconcile savings with billing.

**Follow-up — Does stopping an EC2 instance stop every associated cost?**

No. Storage, addresses and other resources can still incur charges.

*References:* P1 · Documentation-based · [AWS Compute Optimizer](https://docs.aws.amazon.com/compute-optimizer/latest/ug/what-is-compute-optimizer.html) · [framework](https://www.finops.org/framework/)

<a name="fc209"></a>
### 22. How do you reduce cross-zone and internet transfer cost?

**Interview answer**

I’d identify traffic direction, region, zone and service-specific usage type before changing architecture. Locality-aware routing, caching, reduced payloads or private service endpoints can reduce unnecessary bytes if compatible with requirements. I’d model reliability, endpoint charges and latency trade-offs. A single centralized route may look cheaper until processing fees, cross-zone transfer and failure impact are included.

**Follow-up — Is all inbound data free?**

Do not generalize; check service and traffic-specific pricing.

*References:* P1 · Documentation-based · [NAT gateway pricing](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-pricing.html) · [AWS Cost Explorer](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html)

<a name="fc210"></a>
### 23. How do you assess a storage class transition?

**Interview answer**

I’d compare storage cost with transition, retrieval and any minimum duration or access characteristics, using the expected object sizes and access pattern. If archives are rarely accessed and the restore time is acceptable, colder storage may be suitable. I’d confirm the lifecycle scope, versioning and retention policy before applying and test that required restores remain possible.

**Follow-up — Can cheaper storage increase total cost?**

Yes, frequent retrieval or transition overhead can outweigh storage savings.

*References:* P1 · Documentation-based · [S3 object lifecycle management](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html) · [unit economics](https://www.finops.org/framework/capabilities/unit-economics/)

<a name="fc211"></a>
### 24. What is the difference between usage reduction and rate optimization?

**Interview answer**

Usage reduction removes unnecessary consumption or improves efficiency, like rightsizing a service. Rate optimization lowers the effective rate for usage that is still needed, such as an eligible commitment discount. I’d usually understand and optimize usage before considering commitments, because buying a discount for waste can lock in the wrong baseline. Track realized savings without counting both effects twice.

**Follow-up — Can an upfront payment distort month-to-month comparison?**

Yes; compare consistent amortized or other appropriate cost basis.

*References:* P1 · Documentation-based · [framework](https://www.finops.org/framework/) · [AWS Savings Plans](https://docs.aws.amazon.com/savingsplans/latest/userguide/what-is-savings-plans.html) · [AWS Compute Optimizer](https://docs.aws.amazon.com/compute-optimizer/latest/ug/what-is-compute-optimizer.html)

<a name="topic-3"></a>
## 3. Guardrails, measurement and reliability

**Advanced**

<a name="advanced"></a>
<a name="fc301"></a>
### 25. How do you avoid saving money at the cost of reliability?

**Interview answer**

I’d model peak demand, redundancy, storage retention and recovery objectives before resizing. A utilization average can hide a short but critical burst. I’d choose a controlled candidate, verify latency, error rates and failover capacity, then compare savings against the same workload. I’d reverse changes that undermine agreed service objectives even if the monthly bill appears lower.

**Follow-up — What if cost falls because many requests fail?**

That is not a successful efficiency improvement.

*References:* P1 · Documentation-based · [AWS Compute Optimizer](https://docs.aws.amazon.com/compute-optimizer/latest/ug/what-is-compute-optimizer.html) · [unit economics](https://www.finops.org/framework/capabilities/unit-economics/) · [dora metrics](https://dora.dev/guides/dora-metrics/)

<a name="fc302"></a>
### 26. How do you establish cloud cost guardrails?

**Interview answer**

I’d define ownership, budgets, anomaly alerts, required tags and approved resource classes or quotas. Restrictive actions should be carefully scoped so essential service and incident recovery are not blocked. I’d use pre-deployment review for expensive resources and regular reports for existing usage. Escalate financial commitments, shutdowns and retention changes to their authorized owners.

**Follow-up — Can budgets be your only guardrail?**

No. Delayed billing and service scope require complementary governance.

*References:* P1 · Documentation-based · [AWS Budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html) · [AWS Cost Anomaly Detection](https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html) · [cost alloc tags](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/cost-alloc-tags.html)

<a name="fc303"></a>
### 27. How do you report savings from an optimization?

**Interview answer**

I’d record a baseline with consistent billing basis, workload volume and service-quality metrics. After the change, I compare equivalent periods and separate actual spending reduction from projected or avoided cost. For example, doubled traffic with lower cost per successful request may represent efficiency even if total spend increases. I’d distinguish credits and one-off charges from recurring improvement.

**Follow-up — What makes an estimate credible?**

Documented assumptions and reconciliation with subsequent actual usage and spend.

*References:* P1 · Documentation-based · [unit economics](https://www.finops.org/framework/capabilities/unit-economics/) · [framework](https://www.finops.org/framework/) · [AWS Cost Explorer](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html)

## Quick revision

- [How would you investigate an unexpected AWS bill increase?](#fc101) · [How do cost allocation tags work on AWS?](#fc202) · [How would you allocate shared Kubernetes cost across teams?](#fc304)
- [What is rightsizing?](#fc108) · [What would you optimize first?](#fc201)
- [How do you avoid saving money at the cost of reliability?](#fc301)

## References

Official technical references reviewed in this chapter.

- [AWS Cost Explorer](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html)
- [dora metrics](https://dora.dev/guides/dora-metrics/)
- [framework](https://www.finops.org/framework/)
- [AWS Budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html)
- [AWS Cost Anomaly Detection](https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html)
- [cost alloc tags](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/cost-alloc-tags.html)
- [AWS Savings Plans](https://docs.aws.amazon.com/savingsplans/latest/userguide/what-is-savings-plans.html)
- [ec2 reserved instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-reserved-instances.html)
- [using spot instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-spot-instances.html)
- [AWS Compute Optimizer](https://docs.aws.amazon.com/compute-optimizer/latest/ug/what-is-compute-optimizer.html)
- [S3 object lifecycle management](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html)
- [NAT gateway pricing](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-pricing.html)
- [unit economics](https://www.finops.org/framework/capabilities/unit-economics/)
- [docs](https://opencost.io/docs/)

[Home](../README.md) · [Concepts](cloud-cost.md) · [Scenarios and tricky](cloud-cost-scenarios-and-tricky.md) · [Debug](../cheatsheets/cloud-cost.md)
