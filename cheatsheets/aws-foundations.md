# AWS foundations · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/aws-foundations.md) · [Scenarios](../interview-questions/aws-foundations-scenarios-and-tricky.md) · [Safety guide](README.md)

For diagnostics, identify and verify the authorized account, Region, role and resource before any cloud action. STS identity does not establish the Region. Protect inventory, IDs, private configuration and credentials. No live AWS operations were used.

## Find the symptom

- [A resource suddenly looks missing. What next?](#case-aw401)
- [A pipeline unexpectedly targets production instead of staging. What do you do?](#case-aw402)
- [A zone is impaired; users see errors although you deployed into two zones. What next?](#case-aw403)
- [An application is down in the primary Region. Should you fail over immediately?](#case-aw404)
- [Your monthly AWS cost suddenly doubles. What do you investigate?](#case-aw405)
- [EC2 launch fails with a quota or capacity error. How do you distinguish them?](#case-aw406)
- [A CLI command succeeds from your machine but fails in CI. What do you compare?](#case-aw407)
- [AWS Health shows an event but the service dashboard looks normal. How do you respond?](#case-aw408)
- [Backups show success, but the restore exercise fails. What next?](#case-aw409)
- [An infrastructure update times out. Do you rerun it?](#case-aw410)
- [A service is throttling AWS API requests. How do you troubleshoot?](#case-aw411)
- [How do you escalate a cloud incident to AWS Support?](#case-aw412)

## Case AW401

[AW401 · A resource suddenly looks missing. What next?](../interview-questions/aws-foundations-scenarios-and-tricky.md#aw401)

**Scope** — Stop changes and record the last known resource ID and expected account and Region.

**P · Confirm approved context**

```bash
aws sts get-caller-identity --profile lab
aws configure list --profile lab
```

**R · Evidence:** console inventory and CloudTrail management events.

**Interpret** — Unexpected account or Region invalidates the inventory comparison. A missing audit event alone does not prove deletion.

**Mitigate · C** — I’d confirm account and Region with an independent inventory record, check permissions and review recent events before considering recreation.

**Rollback** — I’d restore the known-good profile and suspend changes if the identity or inventory still disagrees.

**Verify** — I’d confirm the original resource ID, ownership and health, then add an account check to deployment jobs.

**Prevent** — Keep trusted inventory and explicit environment context in deployment automation.

[get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html) · [cli chap configure](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html) · [viewing resource details](https://docs.aws.amazon.com/resource-explorer/latest/userguide/viewing-resource-details.html) · [view cloudtrail events console](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events-console.html)

## Case AW402

[AW402 · A pipeline unexpectedly targets production instead of staging. What do you do?](../interview-questions/aws-foundations-scenarios-and-tricky.md#aw402)

**Scope** — Stop rollout and notify the change owner; establish whether any mutation happened.

**R/P · Evidence and commands** — STS identity, pipeline parameters, IaC state and CloudTrail management events.

**Interpret** — A successful job may have changed the wrong resource; don't rerun blindly.

**Mitigate · C** — Verify actual caller identity, Region, target IDs and remote operation status. Compare the selected profile and role with the trusted pipeline environment record; review CloudTrail and target state.

**Rollback** — Reverse only confirmed unauthorized changes with a reviewed recovery plan; keep deployment paused if evidence is incomplete.

**Verify** — Check production health and state, staging target identity and a negative environment-guard test.

**Prevent** — Use separate accounts, scoped roles, explicit Region and account checks before changes.

[cli chap configure](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html) · [aws account management and separation](https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/aws-account-management-and-separation.html) · [Welcome](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/Welcome.html)

## Case AW403

[AW403 · A zone is impaired; users see errors although you deployed into two zones. What next?](../interview-questions/aws-foundations-scenarios-and-tricky.md#aw403)

**Scope** — Use incident workflow and check user error rates, affected zone and healthy capacity.

**R/P · Evidence and commands** — CloudWatch errors and capacity by zone, target health, AWS Health event.

**Interpret** — Errors limited to targets in one zone suggest routing or zonal dependency trouble; verify downstream impact.

**Mitigate · C** — Inspect load-balancer routing, target health, surviving app capacity and database or other zonal dependencies. Compare AWS Health events and telemetry before choosing approved traffic mitigation.

**Rollback** — Restore prior routing only after validating recovered capacity and dependencies.

**Verify** — Representative transactions recover and remaining zone handles expected traffic without saturation.

**Prevent** — Test failover and ensure N-1 capacity and independent dependencies.

[rel_fault_isolation_multiaz_region_system](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_fault_isolation_multiaz_region_system.html) · [availability zones](https://docs.aws.amazon.com/whitepapers/latest/aws-fault-isolation-boundaries/availability-zones.html) · [aws health account views](https://docs.aws.amazon.com/health/latest/ug/aws-health-account-views.html) · [WhatIsCloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html)

## Case AW404

[AW404 · An application is down in the primary Region. Should you fail over immediately?](../interview-questions/aws-foundations-scenarios-and-tricky.md#aw404)

**Scope** — Assess incident scope and agreed regional failover threshold with the incident owner.

**R/P · Evidence and commands** — Replication readiness, tested runbook, AWS Health and external probes.

**Interpret** — If data is too stale or two writers can diverge, involve the data owner before switching.

**Mitigate · C** — Check actual recovery environment readiness, replication lag, traffic plan, secrets, capacity and database write ownership. Follow the approved regional failover procedure when the conditions warrant it.

**Rollback** — Fail back only after old primary is healthy, data is reconciled and write fencing is safe.

**Verify** — Check business operations, service error rate, data recovery point and measured RTO.

**Prevent** — Rehearse failover and failback with evidence of both data and routing behavior.

[disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [rel_fault_isolation_multiaz_region_system](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_fault_isolation_multiaz_region_system.html) · [aws health account views](https://docs.aws.amazon.com/health/latest/ug/aws-health-account-views.html)

## Case AW405

[AW405 · Your monthly AWS cost suddenly doubles. What do you investigate?](../interview-questions/aws-foundations-scenarios-and-tricky.md#aw405)

**Scope** — Record timeframe, anomaly magnitude and account or billing owner.

**R/P · Evidence and commands** — Cost Explorer grouped view, anomaly root causes, CloudTrail, inventory and application usage.

**Interpret** — A charge increase can be legitimate demand; resource deletion without context may worsen the incident.

**Mitigate · C** — Group spending by usage type, service, account and Region. Compare traffic, recent changes and inventory. Identify the charge driver and verify whether demand or configuration changed before stopping anything.

**Rollback** — Undo only approved harmful changes; preserve required data and backups.

**Verify** — Affected spending trend normalizes after billing data updates and service health remains within objectives.

**Prevent** — Set budgets and anomaly notifications, mandatory ownership tags and approved cleanup process.

[ce what is](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html) · [manage ad](https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html) · [cost alloc tags](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/cost-alloc-tags.html) · [budgets best practices](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-best-practices.html)

## Case AW406

[AW406 · EC2 launch fails with a quota or capacity error. How do you distinguish them?](../interview-questions/aws-foundations-scenarios-and-tricky.md#aw406)

**Scope** — Capture exact error code and account, Region, instance requirements and intended change.

**R/P · Evidence and commands** — Service Quotas applied value, usage metrics, EC2 failed operation and scaling activities.

**Interpret** — A quota-exceeded message differs from an insufficient-capacity failure; follow the exact evidence.

**Mitigate · C** — Compare applied quota with actual consumption and verify requested resources. A capacity error requires checking supported substitutions, placement or capacity reservation options; a quota error requires headroom or an authorized increase.

**Rollback** — Keep known-good existing capacity and roll back a harmful launch template update if needed.

**Verify** — A representative replacement becomes healthy and quota and capacity plans remain sufficient.

**Prevent** — Monitor headroom and test alternate instance or zone choices ahead of events.

[intro](https://docs.aws.amazon.com/servicequotas/latest/userguide/intro.html) · [rel01 bp02](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel01-bp02.html) · [concepts](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/concepts.html)

## Case AW407

[AW407 · A CLI command succeeds from your machine but fails in CI. What do you compare?](../interview-questions/aws-foundations-scenarios-and-tricky.md#aw407)

**Scope** — Record operation, account, Region, error and the CI execution context without exposing credentials.

**P · Compare the designated contexts**

```bash
aws configure list --profile lab
aws sts get-caller-identity --profile lab
```

Repeat only for each explicitly approved diagnostic profile. Capture sanitized error and request ID.

**Interpret** — Different roles or endpoints explain seemingly identical command results.

**Mitigate · C** — Compare caller role, profile or credential provider, Region, endpoint, CLI version, network connectivity and applicable policy conditions. Reproduce only a safe read request on the actual runner.

**Rollback** — Rollback unnecessary permission or network modifications; restore approved identity configuration.

**Verify** — CI resolves the intended role and Region and performs the required allowed test; negative access remains blocked.

**Prevent** — Use short-lived role credentials, explicit environment checks and predictable runner configuration.

[cli chap configure](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html) · [cli chap authentication](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-authentication.html) · [cli configure endpoints](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-endpoints.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)

## Case AW408

[AW408 · AWS Health shows an event but the service dashboard looks normal. How do you respond?](../interview-questions/aws-foundations-scenarios-and-tricky.md#aw408)

**Scope** — Identify whether the event covers the actual account, Region, service and affected resources.

**R/P · Evidence and commands** — AWS Health account event, external synthetic checks and CloudWatch signals.

**Interpret** — An event with no current impact still warrants monitoring if affected resources match.

**Mitigate · C** — Compare event timing and scope with user transactions and workload telemetry. Check the actual resource and proposed repair guidance; decide whether monitored watch or approved mitigation is warranted.

**Rollback** — Avoid unnecessary failover; revert only if the mitigation creates additional impact.

**Verify** — Continue monitoring through event resolution and validate user path and resource health.

**Prevent** — Configure relevant event notifications and direct workload probes.

[aws health account views](https://docs.aws.amazon.com/health/latest/ug/aws-health-account-views.html) · [WhatIsCloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html) · [rel shared responsibility](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel-shared-responsibility.html)

## Case AW409

[AW409 · Backups show success, but the restore exercise fails. What next?](../interview-questions/aws-foundations-scenarios-and-tricky.md#aw409)

**Scope** — Record recovery point, target environment and exact failure stage without changing production.

**R/P · Evidence and commands** — Backup job and restore job reports, approved recovery inventory, key/role checks.

**Interpret** — Success in backup creation doesn't establish restore eligibility or business correctness.

**Mitigate · C** — Check backup compatibility, encryption key access, required role, service quota, infrastructure dependencies and restore instructions in an isolated approved environment. Repair the runbook or backup process as evidenced.

**Rollback** — Retain old backups and recovery configuration; avoid overwriting production data.

**Verify** — Restore and validate representative data, application functionality, duration and actual recoverable point.

**Prevent** — Schedule restore exercises and monitor backup age, permissions and recovery times.

[whatisbackup](https://docs.aws.amazon.com/aws-backup/latest/devguide/whatisbackup.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html) · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)

## Case AW410

[AW410 · An infrastructure update times out. Do you rerun it?](../interview-questions/aws-foundations-scenarios-and-tricky.md#aw410)

**Scope** — Pause competing operations and preserve execution logs and target identifiers.

**R/P · Evidence and commands** — CloudFormation or IaC status, CloudTrail request ID, target resource description.

**Interpret** — Client timeout is not proof of remote rollback.

**Mitigate · C** — Inspect stack or tool operation status, CloudTrail and actual resources. Determine if mutation completed, is pending or partially applied, and whether the tool supports a safe retry or rollback.

**Rollback** — Choose documented recovery with the resource owner; don't destroy partially configured resources to clear state.

**Verify** — Actual resource state matches intended approved state and critical service checks pass.

**Prevent** — Use reviewed IaC, locking and explicit handling of partial operations.

[Welcome](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/Welcome.html) · [view cloudtrail events console](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events-console.html) · [cli chap configure](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html)

## Case AW411

[AW411 · A service is throttling AWS API requests. How do you troubleshoot?](../interview-questions/aws-foundations-scenarios-and-tricky.md#aw411)

**Scope** — Record exact throttling operation, request pattern, account and Region.

**R/P · Evidence and commands** — Sanitized API errors, request IDs, operation metrics and service quota documentation.

**Interpret** — Rate-limit errors are not evidence of IAM denial; inspect exact service response.

**Mitigate · C** — Separate API-rate quota from resource-count quota and application-side throttling. Examine retry rates and concurrency. Use bounded backoff with jitter and reduce unnecessary polling; seek quota adjustment if supported and justified.

**Rollback** — Revert the offending configuration or concurrency change without removing necessary safeguards.

**Verify** — Throttling and retry amplification decline while desired operations complete.

**Prevent** — Set sensible concurrency, retries, budgets and API monitoring; test burst behavior.

[intro](https://docs.aws.amazon.com/servicequotas/latest/userguide/intro.html) · [rel01 bp02](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel01-bp02.html)

## Case AW412

[AW412 · How do you escalate a cloud incident to AWS Support?](../interview-questions/aws-foundations-scenarios-and-tricky.md#aw412)

**Scope** — Verify account, severity, owner and support entitlement; collect symptoms and customer impact.

**R/P · Evidence and commands** — Incident timeline, AWS Health event, CloudTrail/request IDs and symptom metrics.

**Interpret** — Support guidance complements rather than replaces service-health verification.

**Mitigate · C** — Prepare timestamps with time zone, Region/service, resource IDs through authorized channel, request IDs, sanitized errors, steps already tried and recovery needs. Check AWS Health and open an authorized support case if required.

**Rollback** — Continue your own approved service recovery; don't make unreviewed changes just to satisfy a support request.

**Verify** — Track case outcome and validate workload recovery independently.

**Prevent** — Maintain current contacts, support plan and incident evidence templates.

[case management](https://docs.aws.amazon.com/awssupport/latest/user/case-management.html) · [aws health account views](https://docs.aws.amazon.com/health/latest/ug/aws-health-account-views.html) · [view cloudtrail events console](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events-console.html)
