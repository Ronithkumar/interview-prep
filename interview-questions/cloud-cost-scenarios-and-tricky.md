# FinOps and cloud cost · 16 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/cloud-cost.md) · [Concepts](cloud-cost.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Cost investigation and cleanup](#topic-1) · 10 questions · [Scenarios](#fc401) / [Tricky questions](#fc501)
- [2. Commitments, guardrails and service quality](#topic-2) · 6 questions · [Scenarios](#fc404) / [Tricky questions](#fc502)

<a name="topic-1"></a>
## 1. Cost investigation and cleanup

**Scenarios**

<a name="fc401"></a>
### 1. Data transfer cost doubles after a release. What next?

**Situation and task**

Compare equivalent complete periods, usage categories and deployment timing.

**Action**

I’d check usage categories, traffic paths, cache hit rate and retry volume. If routing changed unexpectedly I’d pilot a correction on one traffic slice.

**Result to verify**

Compare bytes per successful request immediately and reconcile finalized cost data later.

**Rollback boundary**

Restore the old path if latency, availability or intended isolation worsens.

**Follow-up — Would you remove NAT gateways first?**

No. Identify traffic and validate alternative connectivity.

**Prevent recurrence**

Add usage anomaly alert and routing review.

[Commands and interpretation](../cheatsheets/cloud-cost.md#case-fc401)

*References:* P0 · Original scenario · [AWS Cost Explorer](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html) · [NAT gateway pricing](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-pricing.html) · [AWS Cost Anomaly Detection](https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html)

<a name="fc402"></a>
### 2. EC2 costs increase although traffic is unchanged. What do you investigate?

**Situation and task**

Confirm matching billing period, rate basis, account and region.

**Action**

Compare instance hours, type mix, autoscaler activity, commitment coverage and idle inventory; confirm owner and change history.

**Result to verify**

Usage matches intended capacity, service metrics stable, actual cost confirms trend.

**Rollback boundary**

Revert harmful recent size or scaling change only with owner approval.

**Follow-up — Could commitment expiry cause this?**

Yes, effective rates may rise despite unchanged usage.

**Prevent recurrence**

Inventory ownership and scaling/coverage review.

[Commands and interpretation](../cheatsheets/cloud-cost.md#case-fc402)

*References:* P0 · Original scenario · [AWS Cost Explorer](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html) · [AWS Compute Optimizer](https://docs.aws.amazon.com/compute-optimizer/latest/ug/what-is-compute-optimizer.html) · [AWS Savings Plans](https://docs.aws.amazon.com/savingsplans/latest/userguide/what-is-savings-plans.html)

<a name="fc403"></a>
### 3. A team proposes deleting many idle EBS volumes immediately. What next?

**Situation and task**

Confirm volume identifiers, ownership, attachment status, age, retention and backup requirements.

**Action**

Review dependencies and recovery use; select approved retention/snapshot and cleanup plan. Prefer reversible options when applicable.

**Result to verify**

Approved inventory reduced, required restore path intact and savings reconciled.

**Rollback boundary**

Do not delete until approved; if completed under policy recover only from verified backup where possible.

**Follow-up — Does unattached mean never needed?**

No; it can hold historical, recovery or temporarily detached data.

**Prevent recurrence**

Owner tagging, lifecycle reviews and documented deletion policy.

[Commands and interpretation](../cheatsheets/cloud-cost.md#case-fc403)

*References:* P0 · Original scenario · [AWS Compute Optimizer](https://docs.aws.amazon.com/compute-optimizer/latest/ug/what-is-compute-optimizer.html) · [framework](https://www.finops.org/framework/)

<a name="fc405"></a>
### 4. Kubernetes costs rise after a deployment but request volume is similar. What next?

**Situation and task**

Identify changed namespaces/workloads, nodes, requests and cluster configuration.

**Action**

Check requests versus usage, replica count, node scaling, shared infrastructure and traffic. Pilot approved rightsizing based on peaks and readiness.

**Result to verify**

Unit cost reduced with stable throughput, readiness and failover margin.

**Rollback boundary**

Revert if latency, scheduling or resilience worsens.

**Follow-up — Should you set all requests to observed average CPU?**

No. Memory, peak demand and workload requirements matter.

**Prevent recurrence**

Review resource requests and cluster cost labels during deployment.

[Commands and interpretation](../cheatsheets/cloud-cost.md#case-fc405)

*References:* P0 · Original scenario · [docs](https://opencost.io/docs/) · [AWS Compute Optimizer](https://docs.aws.amazon.com/compute-optimizer/latest/ug/what-is-compute-optimizer.html) · [unit economics](https://www.finops.org/framework/capabilities/unit-economics/)

<a name="fc407"></a>
### 5. S3 cost increases after introducing archive lifecycle rules. What do you check?

**Situation and task**

Compare storage, requests, transitions and retrieval usage types; confirm rule scope.

**Action**

Evaluate access frequency, transition counts and retrieval behavior against assumptions; correct rules only with retention approval.

**Result to verify**

Required data remains accessible, recurring savings and fees reconciled.

**Rollback boundary**

Revert future transitions where safe; already transitioned objects may require separate action and incur cost.

**Follow-up — Do colder classes always reduce total bill?**

No, retrieval and transition fees or access patterns can offset savings.

**Prevent recurrence**

Model object count, class characteristics and restore tests before changes.

[Commands and interpretation](../cheatsheets/cloud-cost.md#case-fc407)

*References:* P0 · Original scenario · [S3 object lifecycle management](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html) · [AWS Cost Explorer](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html)

<a name="fc409"></a>
### 6. A development environment runs all weekend with no expected usage. What next?

**Situation and task**

Confirm environment purpose, owners, scheduled tests and persistence requirements.

**Action**

Propose approved schedule or reversible stop where supported; preserve necessary state and verify startup before working hours.

**Result to verify**

Environment available when needed and recurring off-hours compute cost reduced.

**Rollback boundary**

Restore prior availability schedule if needed; avoid deleting state or essential resources.

**Follow-up — Can you assume all dev environments are disposable?**

No. Data, integrations and scheduled jobs may depend on them.

**Prevent recurrence**

Owner-approved scheduling and exceptions.

[Commands and interpretation](../cheatsheets/cloud-cost.md#case-fc409)

*References:* P0 · Original scenario · [AWS Compute Optimizer](https://docs.aws.amazon.com/compute-optimizer/latest/ug/what-is-compute-optimizer.html) · [framework](https://www.finops.org/framework/) · [AWS Budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html)

**Tricky questions**

<a name="fc501"></a>
### 7. Is today’s cost figure final?

**Interview answer**

No. Billing data can arrive late or be revised. I’d avoid treating a partial day as a complete period. I’d compare equivalent windows and distinguish estimates from finalized billing. For a recent optimization, usage metrics may show early progress while I wait for billing data to reconcile.

**Follow-up — Can a partial-day increase prove monthly overspend?**

No; check completeness, seasonality and forecast assumptions.

*References:* P1 · Documentation-based · [AWS Cost Explorer](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html) · [AWS Cost Anomaly Detection](https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html)

<a name="fc503"></a>
### 8. Will deleting an idle resource always reduce risk-free cost?

**Interview answer**

No. Apparently idle resources can contain recovery data, serve infrequent schedules or provide redundancy. I’d verify ownership, dependency and retention evidence and use reversible actions when practical. After approval, measure actual savings and ensure recovery remains possible. Cleanup should not remove needed evidence or resilience.

**Follow-up — Does low utilization prove resource is unnecessary?**

No. Evaluate peak, standby and recovery requirements.

*References:* P1 · Documentation-based · [AWS Compute Optimizer](https://docs.aws.amazon.com/compute-optimizer/latest/ug/what-is-compute-optimizer.html) · [framework](https://www.finops.org/framework/)

<a name="fc505"></a>
### 9. Does cheaper storage mean cheaper total operations?

**Interview answer**

No. Storage class charges, retrieval, transitions, data access time and retention constraints all affect the decision. For rarely accessed data, archival storage may save money; for frequent retrieval, a warmer class might be more appropriate. I’d estimate the full cost and test access requirements before transitioning.

**Follow-up — Should you expire data to save money without approval?**

No. Follow security, legal and recovery retention policy.

*References:* P1 · Documentation-based · [S3 object lifecycle management](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html) · [unit economics](https://www.finops.org/framework/capabilities/unit-economics/)

<a name="fc506"></a>
### 10. Can you reduce NAT costs by using one gateway across all AZs?

**Interview answer**

It may reduce gateway-hour charges, but cross-AZ traffic and a shared failure dependency can increase other costs and operational risk. I’d model total traffic path and availability requirements, including local NAT or suitable endpoint options. A successful architecture must preserve required internet/private service connectivity under expected failures.

**Follow-up — Does one gateway always cost less?**

No. Include processing, transfer, availability and traffic patterns.

*References:* P1 · Documentation-based · [NAT gateway pricing](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-pricing.html)

<a name="topic-2"></a>
## 2. Commitments, guardrails and service quality

**Scenarios**

<a name="fc404"></a>
### 11. A Savings Plan is underutilized. How would you respond?

**Situation and task**

Review existing plan type, term, eligible consumption and workload changes.

**Action**

Identify demand that no longer matches or baseline shrinkage; evaluate usage allocation according to policy with finance, but do not force unnecessary workloads just to fill commitment.

**Result to verify**

Coverage and utilization accurately reflect usage and cost forecast adjusted.

**Rollback boundary**

Do not make another commitment without financial approval; correct erroneous reporting assumptions.

**Follow-up — Does an underutilized plan instantly stop charging?**

No. Commitment terms remain applicable.

**Prevent recurrence**

Review baseline stability before future commitments.

[Commands and interpretation](../cheatsheets/cloud-cost.md#case-fc404)

*References:* P0 · Original scenario · [AWS Savings Plans](https://docs.aws.amazon.com/savingsplans/latest/userguide/what-is-savings-plans.html) · [AWS Budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html)

<a name="fc406"></a>
### 12. A budget alert fires during a planned traffic campaign. What next?

**Situation and task**

Confirm actual versus forecast alert, owner, launch scope and expected demand.

**Action**

Compare spend and unit efficiency against campaign forecast and approved limit. Notify owners; adjust technical inefficiency only when confirmed.

**Result to verify**

Reforecast with actual demand and track unit cost/reliability.

**Rollback boundary**

Do not abruptly shut down production; revert risky optimization if user impact increases.

**Follow-up — Is budget breach always an incident?**

No, but it requires review and authorized decisions.

**Prevent recurrence**

Plan campaign budgets and expected seasonal alerts.

[Commands and interpretation](../cheatsheets/cloud-cost.md#case-fc406)

*References:* P0 · Original scenario · [AWS Budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html) · [AWS Cost Anomaly Detection](https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html) · [unit economics](https://www.finops.org/framework/capabilities/unit-economics/)

<a name="fc408"></a>
### 13. An engineer wants to use only Spot for a critical service. What do you recommend?

**Situation and task**

Determine service availability target, queue/state behavior and interruption tolerance.

**Action**

Evaluate diversified Spot for eligible workloads with baseline resilient capacity; test interruption recovery in approved nonproduction conditions.

**Result to verify**

Successful service operations and recovery remain within target, actual cost improves.

**Rollback boundary**

Retain or restore reliable capacity if interruption impacts objectives.

**Follow-up — Is Spot suitable for all stateful workloads?**

Not automatically; workload design and recovery determine suitability.

**Prevent recurrence**

Define interruption policy, capacity baseline and monitoring.

[Commands and interpretation](../cheatsheets/cloud-cost.md#case-fc408)

*References:* P0 · Original scenario · [using spot instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-spot-instances.html) · [unit economics](https://www.finops.org/framework/capabilities/unit-economics/)

**Tricky questions**

<a name="fc502"></a>
### 14. Does AWS Budgets guarantee a maximum bill?

**Interview answer**

No. Notifications and configured actions are not a universal immediate cap on charges. Costs may continue from existing resources or charges outside the action scope, and reporting has delays. I’d use layered guardrails, least privilege, quotas and monitored budgets. A hard-stop action can also impact availability, so it needs approved scope.

**Follow-up — Should you shut everything down automatically at a threshold?**

No. Model consequences and obtain approval for scoped actions.

*References:* P1 · Documentation-based · [AWS Budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html)

<a name="fc504"></a>
### 15. Do reserved instances and Savings Plans remove the need for rightsizing?

**Interview answer**

No. A discount reduces the price of eligible usage, not the underlying waste. An oversized resource may still be inefficient on a discounted rate. I’d optimize workload consumption and understand stable demand before recommending commitments, while accounting for existing terms. This avoids using a discount to justify paying for unneeded resources.

**Follow-up — Can buying more commitment always lower total cost?**

No. Unused commitments may increase cost.

*References:* P1 · Documentation-based · [ec2 reserved instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-reserved-instances.html) · [AWS Savings Plans](https://docs.aws.amazon.com/savingsplans/latest/userguide/what-is-savings-plans.html) · [AWS Compute Optimizer](https://docs.aws.amazon.com/compute-optimizer/latest/ug/what-is-compute-optimizer.html)

<a name="fc507"></a>
### 16. Can a lower cost per request hide reliability problems?

**Interview answer**

Yes. If the denominator counts failed calls or retries, or if essential work is skipped, an apparently good number may not reflect useful outcomes. I’d define successful validated operations, align cost scope and compare error rates, latency and delivery quality. FinOps metrics are decision tools, not reasons to sacrifice customers.

**Follow-up — What if successful traffic volume falls much faster than cost?**

Unit cost may rise despite lower total spend.

*References:* P1 · Documentation-based · [unit economics](https://www.finops.org/framework/capabilities/unit-economics/) · [dora metrics](https://dora.dev/guides/dora-metrics/)

## Labs

### Offline FinOps arithmetic
Run from the repository root:

```bash
python3 tools/check_finops_arithmetic.py
```

 Fictional units only, no current pricing, cloud access or actual commitments. Utilization and coverage examples use separately defined hypothetical denominators, not a reproduction of AWS report calculations.

```text
PASS cost per successful request 0.10 -> 0.05 fictional units despite higher total
PASS synthetic commitment utilization 75%
PASS synthetic eligible usage coverage 40%
PASS separate consumption and rate savings total 36 fictional units
PASS sample NAT total 90 fictional units; not AWS pricing
```

Try changing successful volume, usage rate or NAT transfer component. Acceptance: isolate rate versus consumption, distinguish coverage from utilization and explain why unit cost and total cost may move differently.

[Home](../README.md) · [Concepts](cloud-cost.md) · [Scenarios and tricky](cloud-cost-scenarios-and-tricky.md) · [Debug](../cheatsheets/cloud-cost.md)
