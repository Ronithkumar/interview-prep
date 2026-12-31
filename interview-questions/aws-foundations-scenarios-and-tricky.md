# AWS foundations · 26 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/aws-foundations.md) · [Concepts](aws-foundations.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Identity, inventory and change controls](#topic-1) · 8 questions · [Scenarios](#aw401) / [Tricky questions](#aw501)
- [2. Resilience, recovery and service scope](#topic-2) · 11 questions · [Scenarios](#aw403) / [Tricky questions](#aw504)
- [3. Capacity, cost and escalation](#topic-3) · 7 questions · [Scenarios](#aw405) / [Tricky questions](#aw507)

<a name="topic-1"></a>
## 1. Identity, inventory and change controls

**Scenarios**

<a name="aw401"></a>
### 1. A resource suddenly looks missing. What next?

**Situation and task**

Stop changes and record the last known resource ID and expected account and Region.

**Action**

I’d confirm account and Region with an independent inventory record, check permissions and review recent events before considering recreation.

**Result to verify**

I’d confirm the original resource ID, ownership and health, then add an account check to deployment jobs.

**Rollback boundary**

I’d restore the known-good profile and suspend changes if the identity or inventory still disagrees.

**Follow-up — Could it be deletion?**

Yes, after ruling out context, permissions, filters and inventory coverage; inspect audit history.

**Prevent recurrence**

Keep trusted inventory and explicit environment context in deployment automation.

[Commands and interpretation](../cheatsheets/aws-foundations.md#case-aw401)

*References:* P0 · Original scenario · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html) · [cli chap configure](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html) · [viewing resource details](https://docs.aws.amazon.com/resource-explorer/latest/userguide/viewing-resource-details.html) · [view cloudtrail events console](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events-console.html)

<a name="aw402"></a>
### 2. A pipeline unexpectedly targets production instead of staging. What do you do?

**Situation and task**

Stop rollout and notify the change owner; establish whether any mutation happened.

**Action**

Verify actual caller identity, Region, target IDs and remote operation status. Compare the selected profile and role with the trusted pipeline environment record; review CloudTrail and target state.

**Result to verify**

Check production health and state, staging target identity and a negative environment-guard test.

**Rollback boundary**

Reverse only confirmed unauthorized changes with a reviewed recovery plan; keep deployment paused if evidence is incomplete.

**Follow-up — Can cancelling the CI job undo a remote API call?**

No. Verify remote operation status and side effects separately.

**Prevent recurrence**

Use separate accounts, scoped roles, explicit Region and account checks before changes.

[Commands and interpretation](../cheatsheets/aws-foundations.md#case-aw402)

*References:* P0 · Original scenario · [cli chap configure](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html) · [aws account management and separation](https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/aws-account-management-and-separation.html) · [Welcome](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/Welcome.html)

<a name="aw407"></a>
### 3. A CLI command succeeds from your machine but fails in CI. What do you compare?

**Situation and task**

Record operation, account, Region, error and the CI execution context without exposing credentials.

**Action**

Compare caller role, profile or credential provider, Region, endpoint, CLI version, network connectivity and applicable policy conditions. Reproduce only a safe read request on the actual runner.

**Result to verify**

CI resolves the intended role and Region and performs the required allowed test; negative access remains blocked.

**Rollback boundary**

Rollback unnecessary permission or network modifications; restore approved identity configuration.

**Follow-up — Should you copy local access keys into CI?**

No; diagnose why the designated role fails and fix scoped access.

**Prevent recurrence**

Use short-lived role credentials, explicit environment checks and predictable runner configuration.

[Commands and interpretation](../cheatsheets/aws-foundations.md#case-aw407)

*References:* P0 · Original scenario · [cli chap configure](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html) · [cli chap authentication](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-authentication.html) · [cli configure endpoints](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-endpoints.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)

<a name="aw410"></a>
### 4. An infrastructure update times out. Do you rerun it?

**Situation and task**

Pause competing operations and preserve execution logs and target identifiers.

**Action**

Inspect stack or tool operation status, CloudTrail and actual resources. Determine if mutation completed, is pending or partially applied, and whether the tool supports a safe retry or rollback.

**Result to verify**

Actual resource state matches intended approved state and critical service checks pass.

**Rollback boundary**

Choose documented recovery with the resource owner; don't destroy partially configured resources to clear state.

**Follow-up — Can a failed client request still change cloud state?**

Yes, the remote action may have succeeded before the response was lost.

**Prevent recurrence**

Use reviewed IaC, locking and explicit handling of partial operations.

[Commands and interpretation](../cheatsheets/aws-foundations.md#case-aw410)

*References:* P0 · Original scenario · [Welcome](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/Welcome.html) · [view cloudtrail events console](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events-console.html) · [cli chap configure](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html)

**Tricky questions**

<a name="aw501"></a>
### 5. Does configuring a profile guarantee it is active?

**Interview answer**

No. Credential and configuration precedence matter. I’d verify the resolved caller. I check the actual command context, including the intended profile, effective Region and identity returned by STS. For example a runner may use role credentials supplied by its environment rather than the credentials I inspected on my own laptop.

**Follow-up — Which separate checks are necessary?**

Verify effective caller identity and Region against approved inventory.

*References:* P1 · Documentation-based · [cli chap configure](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html) · [cli configure envvars](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-envvars.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)

<a name="aw502"></a>
### 6. Does an AWS account correspond to a single Region?

**Interview answer**

No. Accounts can use multiple Regions available to them, subject to opt-in, service and governance settings. An EC2 instance is in a particular Region, while account identity is a separate concept. I explicitly select both account and Region. This is why a resource may look missing in one view even when it exists elsewhere.

**Follow-up — Are all Regions enabled automatically?**

No; some Regions require opt-in and organizational rules may restrict use.

*References:* P1 · Documentation-based · [aws regions](https://docs.aws.amazon.com/global-infrastructure/latest/regions/aws-regions.html) · [aws account management and separation](https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/aws-account-management-and-separation.html)

<a name="aw503"></a>
### 7. Do AZ names necessarily identify the same physical zone across AWS accounts?

**Interview answer**

No; the name mapping can differ across accounts, depending on Region and account mapping behavior. AZ IDs are the consistent identifiers across accounts for the same physical zone. When coordinating cross-account subnets or shared infrastructure I compare AZ IDs rather than assuming both accounts' named zones refer to exactly the same failure domain.

**Follow-up — Why does it matter?**

Incorrect mapping can break placement and resilience assumptions.

*References:* P1 · Documentation-based · [working with az ids](https://docs.aws.amazon.com/ram/latest/userguide/working-with-az-ids.html)

<a name="aw511"></a>
### 8. Will changing the AWS CLI Region switch your account?

**Interview answer**

No. Region chooses the applicable service endpoint, while credentials determine the account and principal. I could point the same identity at a different Region, potentially exposing an entirely different set of resources. I verify account through STS and resolved Region independently before any mutation. For global services, I check their documented endpoint behavior.

**Follow-up — Can one caller access several accounts automatically?**

Only when appropriately configured and authorized through that access path.

*References:* P1 · Documentation-based · [cli chap configure](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html) · [aws regions](https://docs.aws.amazon.com/global-infrastructure/latest/regions/aws-regions.html)

<a name="topic-2"></a>
## 2. Resilience, recovery and service scope

**Scenarios**

<a name="aw403"></a>
### 9. A zone is impaired; users see errors although you deployed into two zones. What next?

**Situation and task**

Use incident workflow and check user error rates, affected zone and healthy capacity.

**Action**

Inspect load-balancer routing, target health, surviving app capacity and database or other zonal dependencies. Compare AWS Health events and telemetry before choosing approved traffic mitigation.

**Result to verify**

Representative transactions recover and remaining zone handles expected traffic without saturation.

**Rollback boundary**

Restore prior routing only after validating recovered capacity and dependencies.

**Follow-up — Does having two subnets prove redundancy?**

No, they must contain functioning capacity and the dependencies must survive.

**Prevent recurrence**

Test failover and ensure N-1 capacity and independent dependencies.

[Commands and interpretation](../cheatsheets/aws-foundations.md#case-aw403)

*References:* P0 · Original scenario · [rel_fault_isolation_multiaz_region_system](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_fault_isolation_multiaz_region_system.html) · [availability zones](https://docs.aws.amazon.com/whitepapers/latest/aws-fault-isolation-boundaries/availability-zones.html) · [aws health account views](https://docs.aws.amazon.com/health/latest/ug/aws-health-account-views.html) · [WhatIsCloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html)

<a name="aw404"></a>
### 10. An application is down in the primary Region. Should you fail over immediately?

**Situation and task**

Assess incident scope and agreed regional failover threshold with the incident owner.

**Action**

Check actual recovery environment readiness, replication lag, traffic plan, secrets, capacity and database write ownership. Follow the approved regional failover procedure when the conditions warrant it.

**Result to verify**

Check business operations, service error rate, data recovery point and measured RTO.

**Rollback boundary**

Fail back only after old primary is healthy, data is reconciled and write fencing is safe.

**Follow-up — Why not switch DNS instantly?**

DNS alone does not make data current, prevent conflicting writes or ensure service readiness.

**Prevent recurrence**

Rehearse failover and failback with evidence of both data and routing behavior.

[Commands and interpretation](../cheatsheets/aws-foundations.md#case-aw404)

*References:* P0 · Original scenario · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [rel_fault_isolation_multiaz_region_system](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_fault_isolation_multiaz_region_system.html) · [aws health account views](https://docs.aws.amazon.com/health/latest/ug/aws-health-account-views.html)

<a name="aw408"></a>
### 11. AWS Health shows an event but the service dashboard looks normal. How do you respond?

**Situation and task**

Identify whether the event covers the actual account, Region, service and affected resources.

**Action**

Compare event timing and scope with user transactions and workload telemetry. Check the actual resource and proposed repair guidance; decide whether monitored watch or approved mitigation is warranted.

**Result to verify**

Continue monitoring through event resolution and validate user path and resource health.

**Rollback boundary**

Avoid unnecessary failover; revert only if the mitigation creates additional impact.

**Follow-up — Can an AWS Health event prove your app is down?**

No; verify user impact independently.

**Prevent recurrence**

Configure relevant event notifications and direct workload probes.

[Commands and interpretation](../cheatsheets/aws-foundations.md#case-aw408)

*References:* P0 · Original scenario · [aws health account views](https://docs.aws.amazon.com/health/latest/ug/aws-health-account-views.html) · [WhatIsCloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html) · [rel shared responsibility](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel-shared-responsibility.html)

<a name="aw409"></a>
### 12. Backups show success, but the restore exercise fails. What next?

**Situation and task**

Record recovery point, target environment and exact failure stage without changing production.

**Action**

Check backup compatibility, encryption key access, required role, service quota, infrastructure dependencies and restore instructions in an isolated approved environment. Repair the runbook or backup process as evidenced.

**Result to verify**

Restore and validate representative data, application functionality, duration and actual recoverable point.

**Rollback boundary**

Retain old backups and recovery configuration; avoid overwriting production data.

**Follow-up — Is successful backup creation enough?**

No; recovery must be demonstrated.

**Prevent recurrence**

Schedule restore exercises and monitor backup age, permissions and recovery times.

[Commands and interpretation](../cheatsheets/aws-foundations.md#case-aw409)

*References:* P0 · Original scenario · [whatisbackup](https://docs.aws.amazon.com/aws-backup/latest/devguide/whatisbackup.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html) · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)

**Tricky questions**

<a name="aw504"></a>
### 13. Does deploying in AWS automatically make a workload highly available?

**Interview answer**

No. AWS provides infrastructure and service capabilities, but customers must design workloads to survive the failures that matter. Two app instances with a single critical database dependency can still fail together. I verify capacity, routing and persistence across the intended failure boundaries and practice recovery. Managed service availability depends on its configuration and scope.

**Follow-up — Does a multi-AZ database remove all failures?**

No; application issues, corruption, dependencies and wider failures remain.

*References:* P1 · Documentation-based · [rel shared responsibility](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel-shared-responsibility.html) · [rel_fault_isolation_multiaz_region_system](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_fault_isolation_multiaz_region_system.html)

<a name="aw505"></a>
### 14. Does a managed service eliminate operational responsibility?

**Interview answer**

No. A managed service reduces infrastructure operations, but I remain responsible for appropriate use, access, data protection and recovery. With an object store I don't patch storage hosts, but I own permissions, lifecycle, replication and backup choices for my data. I verify the chosen service's responsibility model instead of assuming all operations are handled.

**Follow-up — Who configures application monitoring?**

The customer typically owns workload-specific monitoring and response.

*References:* P1 · Documentation-based · [sec shared responsibility](https://docs.aws.amazon.com/wellarchitected/latest/framework/sec-shared-responsibility.html) · [rel shared responsibility](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel-shared-responsibility.html)

<a name="aw506"></a>
### 15. Does an S3 global bucket namespace mean objects exist in every Region?

**Interview answer**

No. General purpose bucket names are unique within their AWS partition, but the bucket and its data have a regional location. Cross-Region replication has to be configured for supported scenarios. I choose the Region and verify residency and replication requirements rather than treating globally distinguishable naming as global data availability.

**Follow-up — Does replication replace independent backups?**

No; deletion, corruption and recovery requirements still need deliberate protection.

*References:* P1 · Documentation-based · [userguide](https://docs.aws.amazon.com/AmazonS3/latest/userguide/) · [aws regions](https://docs.aws.amazon.com/global-infrastructure/latest/regions/aws-regions.html)

<a name="aw509"></a>
### 16. Is cross-Region replication automatically zero-data-loss recovery?

**Interview answer**

No. Some replication is asynchronous and a failure can occur before the newest changes reach the recovery site. Even when replication is synchronous under specific conditions, data corruption or conflicting writes may still cause business-level issues. I measure the actual recovery point, consistency and failover behavior against agreed targets through exercises.

**Follow-up — What about backups?**

They protect recoverable history; replication and backup address different failure modes.

*References:* P1 · Documentation-based · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html)

<a name="aw510"></a>
### 17. Does an AWS status dashboard showing no issues prove the workload is healthy?

**Interview answer**

No. The public dashboard reports service-level events and may not include every account or workload condition. I also look at account-specific events, user-facing health and application metrics. A routing or configuration problem may affect only my application while AWS services operate normally. I use cloud status as supporting evidence, not a replacement for monitoring.

**Follow-up — What is the best health evidence?**

Representative end-user operations with relevant application and dependency signals.

*References:* P1 · Documentation-based · [aws health account views](https://docs.aws.amazon.com/health/latest/ug/aws-health-account-views.html) · [WhatIsCloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html)

<a name="aw512"></a>
### 18. Does a successful backup prove you can meet the RTO?

**Interview answer**

No. A successful backup records a recovery point, but restoring infrastructure, keys, data and dependencies takes time. I test recovery in a permitted isolated environment and measure the full user-facing result. A restore can succeed technically while the application still fails because of permissions, missing configuration or data incompatibility.

**Follow-up — How do you measure RPO during the test?**

Compare the recovered data point with the incident or simulated disruption time.

*References:* P1 · Documentation-based · [whatisbackup](https://docs.aws.amazon.com/aws-backup/latest/devguide/whatisbackup.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html)

<a name="aw514"></a>
### 19. Can active-active across Regions remove every single point of failure?

**Interview answer**

No. Both locations may share identity configuration, a data system, deployment automation or another common dependency. Active-active adds resilience but also complexity such as traffic routing, data consistency and recovery coordination. I identify shared dependencies and test partial failures and recovery before claiming the architecture meets its service objectives.

**Follow-up — Can one failed deployment affect both Regions?**

Yes, if changes are deployed everywhere together without isolation.

*References:* P1 · Documentation-based · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [global services](https://docs.aws.amazon.com/whitepapers/latest/aws-fault-isolation-boundaries/global-services.html)

<a name="topic-3"></a>
## 3. Capacity, cost and escalation

**Scenarios**

<a name="aw405"></a>
### 20. Your monthly AWS cost suddenly doubles. What do you investigate?

**Situation and task**

Record timeframe, anomaly magnitude and account or billing owner.

**Action**

Group spending by usage type, service, account and Region. Compare traffic, recent changes and inventory. Identify the charge driver and verify whether demand or configuration changed before stopping anything.

**Result to verify**

Affected spending trend normalizes after billing data updates and service health remains within objectives.

**Rollback boundary**

Undo only approved harmful changes; preserve required data and backups.

**Follow-up — What if billing data is delayed?**

Use current resource metrics and deployment records as supporting evidence; recheck billing later.

**Prevent recurrence**

Set budgets and anomaly notifications, mandatory ownership tags and approved cleanup process.

[Commands and interpretation](../cheatsheets/aws-foundations.md#case-aw405)

*References:* P0 · Original scenario · [ce what is](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html) · [manage ad](https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html) · [cost alloc tags](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/cost-alloc-tags.html) · [budgets best practices](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-best-practices.html)

<a name="aw406"></a>
### 21. EC2 launch fails with a quota or capacity error. How do you distinguish them?

**Situation and task**

Capture exact error code and account, Region, instance requirements and intended change.

**Action**

Compare applied quota with actual consumption and verify requested resources. A capacity error requires checking supported substitutions, placement or capacity reservation options; a quota error requires headroom or an authorized increase.

**Result to verify**

A representative replacement becomes healthy and quota and capacity plans remain sufficient.

**Rollback boundary**

Keep known-good existing capacity and roll back a harmful launch template update if needed.

**Follow-up — Does raising a quota reserve capacity?**

No, service quota and physical availability are different.

**Prevent recurrence**

Monitor headroom and test alternate instance or zone choices ahead of events.

[Commands and interpretation](../cheatsheets/aws-foundations.md#case-aw406)

*References:* P0 · Original scenario · [intro](https://docs.aws.amazon.com/servicequotas/latest/userguide/intro.html) · [rel01 bp02](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel01-bp02.html) · [concepts](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/concepts.html)

<a name="aw411"></a>
### 22. A service is throttling AWS API requests. How do you troubleshoot?

**Situation and task**

Record exact throttling operation, request pattern, account and Region.

**Action**

Separate API-rate quota from resource-count quota and application-side throttling. Examine retry rates and concurrency. Use bounded backoff with jitter and reduce unnecessary polling; seek quota adjustment if supported and justified.

**Result to verify**

Throttling and retry amplification decline while desired operations complete.

**Rollback boundary**

Revert the offending configuration or concurrency change without removing necessary safeguards.

**Follow-up — Should all failures be retried indefinitely?**

No; permanent errors need correction and retries must be bounded.

**Prevent recurrence**

Set sensible concurrency, retries, budgets and API monitoring; test burst behavior.

[Commands and interpretation](../cheatsheets/aws-foundations.md#case-aw411)

*References:* P0 · Original scenario · [intro](https://docs.aws.amazon.com/servicequotas/latest/userguide/intro.html) · [rel01 bp02](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel01-bp02.html)

<a name="aw412"></a>
### 23. How do you escalate a cloud incident to AWS Support?

**Situation and task**

Verify account, severity, owner and support entitlement; collect symptoms and customer impact.

**Action**

Prepare timestamps with time zone, Region/service, resource IDs through authorized channel, request IDs, sanitized errors, steps already tried and recovery needs. Check AWS Health and open an authorized support case if required.

**Result to verify**

Track case outcome and validate workload recovery independently.

**Rollback boundary**

Continue your own approved service recovery; don't make unreviewed changes just to satisfy a support request.

**Follow-up — Do you send secrets or session tokens in a support case?**

No; redact sensitive data and use approved secure channels.

**Prevent recurrence**

Maintain current contacts, support plan and incident evidence templates.

[Commands and interpretation](../cheatsheets/aws-foundations.md#case-aw412)

*References:* P0 · Original scenario · [case management](https://docs.aws.amazon.com/awssupport/latest/user/case-management.html) · [aws health account views](https://docs.aws.amazon.com/health/latest/ug/aws-health-account-views.html) · [view cloudtrail events console](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events-console.html)

**Tricky questions**

<a name="aw507"></a>
### 24. Is a budget notification a hard spending cap?

**Interview answer**

No. Billing data may arrive late and notifications are not automatic stop-all mechanisms. Some budget actions can enforce specific controls if configured and authorized, but they cannot reverse charges already incurred or guarantee every service stops. I combine alerts, resource controls and quota governance with regular cost review.

**Follow-up — What if spending continues after the alert?**

Investigate actual charges and usage; take approved targeted mitigation.

*References:* P1 · Documentation-based · [budgets best practices](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-best-practices.html) · [manage ad](https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html)

<a name="aw508"></a>
### 25. Does a service quota increase guarantee available EC2 capacity?

**Interview answer**

No. A quota defines how much use is permitted; available capacity is a separate resource issue. I distinguish quota exhaustion from a launch capacity error and assess alternatives such as supported instance types, zones or reservation mechanisms. A granted increase can still leave launches unsuccessful during a capacity shortage.

**Follow-up — Does a Savings Plan alone reserve capacity?**

No; savings and capacity reservations are different mechanisms.

*References:* P1 · Documentation-based · [intro](https://docs.aws.amazon.com/servicequotas/latest/userguide/intro.html) · [rel01 bp02](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel01-bp02.html) · [instance purchasing options](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-purchasing-options.html)

<a name="aw513"></a>
### 26. Does a CloudTrail event history contain every event forever?

**Interview answer**

No. The basic event history shows recent regional management events, generally within 90 days. Other records or longer retention require configured trails or relevant event data stores, and some data-plane event types require specific configuration. I choose audit evidence based on event type, Region and retention rather than assume a missing event proves something never happened.

**Follow-up — Does CloudTrail store application errors automatically?**

No; use workload logging and CloudWatch or an appropriate logging system.

*References:* P1 · Documentation-based · [view cloudtrail events console](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events-console.html)

## Labs

### AWS foundations: context and recovery readiness (offline)
Run from the repository root:

```bash
python3 tools/check_aws_foundations.py
```

 Explain why account and Region are separate checks and why capacity, RPO and RTO are independently evaluated. All examples are fictional; no real AWS credentials, resources or charges.
Acceptance: all 12 synthetic assertions pass; explain why an eligible result still requires a full authorized workload check.

[Home](../README.md) · [Concepts](aws-foundations.md) · [Scenarios and tricky](aws-foundations-scenarios-and-tricky.md) · [Debug](../cheatsheets/aws-foundations.md)
