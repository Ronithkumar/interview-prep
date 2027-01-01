# FinOps and cloud cost · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/cloud-cost.md) · [Scenarios](../interview-questions/cloud-cost-scenarios-and-tricky.md) · [Safety guide](README.md)

Use approved read-only billing/inventory reports. Never make cost commitments, delete resources or downsize production before owner review and workload validation. The fixture uses hypothetical units, not live AWS prices.

## Find the symptom

- [Data transfer cost doubles after a release. What next?](#case-fc401)
- [EC2 costs increase although traffic is unchanged. What do you investigate?](#case-fc402)
- [A team proposes deleting many idle EBS volumes immediately. What next?](#case-fc403)
- [A Savings Plan is underutilized. How would you respond?](#case-fc404)
- [Kubernetes costs rise after a deployment but request volume is similar. What next?](#case-fc405)
- [A budget alert fires during a planned traffic campaign. What next?](#case-fc406)
- [S3 cost increases after introducing archive lifecycle rules. What do you check?](#case-fc407)
- [An engineer wants to use only Spot for a critical service. What do you recommend?](#case-fc408)
- [A development environment runs all weekend with no expected usage. What next?](#case-fc409)

## Case FC401

[FC401 · Data transfer cost doubles after a release. What next?](../interview-questions/cloud-cost-scenarios-and-tricky.md#fc401)

**Scope** — Compare equivalent complete periods, usage categories and deployment timing.

**R/P · Evidence and commands** — Existing Cost Explorer usage type report, existing network traffic metrics and release diff.

**Interpret** — Increased processed bytes versus rate changes require different actions.

**Mitigate · C** — I’d check usage categories, traffic paths, cache hit rate and retry volume. If routing changed unexpectedly I’d pilot a correction on one traffic slice.

**Rollback** — Restore the old path if latency, availability or intended isolation worsens.

**Verify** — Compare bytes per successful request immediately and reconcile finalized cost data later.

**Prevent** — Add usage anomaly alert and routing review.

[AWS Cost Explorer](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html) · [NAT gateway pricing](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-pricing.html) · [AWS Cost Anomaly Detection](https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html)

## Case FC402

[FC402 · EC2 costs increase although traffic is unchanged. What do you investigate?](../interview-questions/cloud-cost-scenarios-and-tricky.md#fc402)

**Scope** — Confirm matching billing period, rate basis, account and region.

**R/P · Evidence and commands** — Existing Cost Explorer usage and coverage reports; utilization trends.

**Interpret** — More hours versus higher rate/discount expiry are distinct drivers.

**Mitigate · C** — Compare instance hours, type mix, autoscaler activity, commitment coverage and idle inventory; confirm owner and change history.

**Rollback** — Revert harmful recent size or scaling change only with owner approval.

**Verify** — Usage matches intended capacity, service metrics stable, actual cost confirms trend.

**Prevent** — Inventory ownership and scaling/coverage review.

[AWS Cost Explorer](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html) · [AWS Compute Optimizer](https://docs.aws.amazon.com/compute-optimizer/latest/ug/what-is-compute-optimizer.html) · [AWS Savings Plans](https://docs.aws.amazon.com/savingsplans/latest/userguide/what-is-savings-plans.html)

## Case FC403

[FC403 · A team proposes deleting many idle EBS volumes immediately. What next?](../interview-questions/cloud-cost-scenarios-and-tricky.md#fc403)

**Scope** — Confirm volume identifiers, ownership, attachment status, age, retention and backup requirements.

**R/P · Evidence and commands** — Read existing inventory and ownership/retention evidence.

**Interpret** — Unattached alone is a candidate signal, not approval or proof of waste.

**Mitigate · C** — Review dependencies and recovery use; select approved retention/snapshot and cleanup plan. Prefer reversible options when applicable.

**Rollback** — Do not delete until approved; if completed under policy recover only from verified backup where possible.

**Verify** — Approved inventory reduced, required restore path intact and savings reconciled.

**Prevent** — Owner tagging, lifecycle reviews and documented deletion policy.

[AWS Compute Optimizer](https://docs.aws.amazon.com/compute-optimizer/latest/ug/what-is-compute-optimizer.html) · [framework](https://www.finops.org/framework/)

## Case FC404

[FC404 · A Savings Plan is underutilized. How would you respond?](../interview-questions/cloud-cost-scenarios-and-tricky.md#fc404)

**Scope** — Review existing plan type, term, eligible consumption and workload changes.

**R/P · Evidence and commands** — Existing utilization/coverage reports with consistent period.

**Interpret** — Low utilization flags unused commitment; neither total spend nor coverage alone explains it.

**Mitigate · C** — Identify demand that no longer matches or baseline shrinkage; evaluate usage allocation according to policy with finance, but do not force unnecessary workloads just to fill commitment.

**Rollback** — Do not make another commitment without financial approval; correct erroneous reporting assumptions.

**Verify** — Coverage and utilization accurately reflect usage and cost forecast adjusted.

**Prevent** — Review baseline stability before future commitments.

[AWS Savings Plans](https://docs.aws.amazon.com/savingsplans/latest/userguide/what-is-savings-plans.html) · [AWS Budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html)

## Case FC405

[FC405 · Kubernetes costs rise after a deployment but request volume is similar. What next?](../interview-questions/cloud-cost-scenarios-and-tricky.md#fc405)

**Scope** — Identify changed namespaces/workloads, nodes, requests and cluster configuration.

**R/P · Evidence and commands** — Existing OpenCost allocation and CPU/memory requests/usage, node activity and SLO trends.

**Interpret** — Over-requesting may prevent efficient scheduling; validate before changing.

**Mitigate · C** — Check requests versus usage, replica count, node scaling, shared infrastructure and traffic. Pilot approved rightsizing based on peaks and readiness.

**Rollback** — Revert if latency, scheduling or resilience worsens.

**Verify** — Unit cost reduced with stable throughput, readiness and failover margin.

**Prevent** — Review resource requests and cluster cost labels during deployment.

[docs](https://opencost.io/docs/) · [AWS Compute Optimizer](https://docs.aws.amazon.com/compute-optimizer/latest/ug/what-is-compute-optimizer.html) · [unit economics](https://www.finops.org/framework/capabilities/unit-economics/)

## Case FC406

[FC406 · A budget alert fires during a planned traffic campaign. What next?](../interview-questions/cloud-cost-scenarios-and-tricky.md#fc406)

**Scope** — Confirm actual versus forecast alert, owner, launch scope and expected demand.

**R/P · Evidence and commands** — Existing budget alert, usage reports, campaign volume and success metrics.

**Interpret** — Costs proportional to growth may be expected; higher unit cost merits investigation.

**Mitigate · C** — Compare spend and unit efficiency against campaign forecast and approved limit. Notify owners; adjust technical inefficiency only when confirmed.

**Rollback** — Do not abruptly shut down production; revert risky optimization if user impact increases.

**Verify** — Reforecast with actual demand and track unit cost/reliability.

**Prevent** — Plan campaign budgets and expected seasonal alerts.

[AWS Budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html) · [AWS Cost Anomaly Detection](https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html) · [unit economics](https://www.finops.org/framework/capabilities/unit-economics/)

## Case FC407

[FC407 · S3 cost increases after introducing archive lifecycle rules. What do you check?](../interview-questions/cloud-cost-scenarios-and-tricky.md#fc407)

**Scope** — Compare storage, requests, transitions and retrieval usage types; confirm rule scope.

**R/P · Evidence and commands** — Existing Cost Explorer usage categories and approved lifecycle rules.

**Interpret** — Higher transitions or restores can explain increase even if stored-byte cost falls.

**Mitigate · C** — Evaluate access frequency, transition counts and retrieval behavior against assumptions; correct rules only with retention approval.

**Rollback** — Revert future transitions where safe; already transitioned objects may require separate action and incur cost.

**Verify** — Required data remains accessible, recurring savings and fees reconciled.

**Prevent** — Model object count, class characteristics and restore tests before changes.

[S3 object lifecycle management](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html) · [AWS Cost Explorer](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html)

## Case FC408

[FC408 · An engineer wants to use only Spot for a critical service. What do you recommend?](../interview-questions/cloud-cost-scenarios-and-tricky.md#fc408)

**Scope** — Determine service availability target, queue/state behavior and interruption tolerance.

**R/P · Evidence and commands** — Review historical capacity risk, workload recovery and existing metrics.

**Interpret** — Lower price does not compensate for repeated failed work or outages.

**Mitigate · C** — Evaluate diversified Spot for eligible workloads with baseline resilient capacity; test interruption recovery in approved nonproduction conditions.

**Rollback** — Retain or restore reliable capacity if interruption impacts objectives.

**Verify** — Successful service operations and recovery remain within target, actual cost improves.

**Prevent** — Define interruption policy, capacity baseline and monitoring.

[using spot instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-spot-instances.html) · [unit economics](https://www.finops.org/framework/capabilities/unit-economics/)

## Case FC409

[FC409 · A development environment runs all weekend with no expected usage. What next?](../interview-questions/cloud-cost-scenarios-and-tricky.md#fc409)

**Scope** — Confirm environment purpose, owners, scheduled tests and persistence requirements.

**R/P · Evidence and commands** — Review existing runtime activity and owner schedule.

**Interpret** — No observed activity is a candidate, not sole evidence to stop.

**Mitigate · C** — Propose approved schedule or reversible stop where supported; preserve necessary state and verify startup before working hours.

**Rollback** — Restore prior availability schedule if needed; avoid deleting state or essential resources.

**Verify** — Environment available when needed and recurring off-hours compute cost reduced.

**Prevent** — Owner-approved scheduling and exceptions.

[AWS Compute Optimizer](https://docs.aws.amazon.com/compute-optimizer/latest/ug/what-is-compute-optimizer.html) · [framework](https://www.finops.org/framework/) · [AWS Budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html)
