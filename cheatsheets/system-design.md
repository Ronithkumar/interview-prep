# System design · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/system-design.md) · [Scenarios](../interview-questions/system-design-scenarios-and-tricky.md) · [Safety guide](README.md)

Use evidence from approved system designs and synthetic fixtures. Production scaling, database changes, rejection policies and failover require verified scope, recovery path and owner approval.

## Find the symptom

- [Backlog grows while worker CPU stays low. What next?](#case-sd401)
- [Retries after timeouts produce duplicate completed operations. What next?](#case-sd402)
- [Database writes continue but the dependent queue receives no events. What next?](#case-sd403)
- [The dead-letter queue suddenly grows after deployment. What next?](#case-sd404)
- [CPU on backend rises after cache expiry. What do you check?](#case-sd405)
- [A worker restart leaves asynchronous operations pending. What next?](#case-sd406)
- [An API returns accepted responses but asynchronous completion latency rises. What next?](#case-sd407)
- [A replica serves stale status after an operational update. What next?](#case-sd408)

## Case SD401

[SD401 · Backlog grows while worker CPU stays low. What next?](../interview-questions/system-design-scenarios-and-tricky.md#sd401)

**Scope** — Compare arrival and successful completion rates, queue age and downstream latency.

**R/P · Evidence and commands** — Existing queue ingress/completion rates, worker wait and dependency latency.

**Interpret** — More consumers may worsen downstream saturation.

**Mitigate · C** — I’d compare arrival and completion rates with database waits and downstream latency. If the dependency is saturated, I’d bound concurrency and defer noncritical work.

**Rollback** — Restore prior limits gradually if throttling starves essential requests; verify capacity before scaling.

**Verify** — Backlog drains, accepted orders reconcile and tail latency stabilizes.

**Prevent** — Test slow dependencies under load; monitor queue age and completion.

[handling overload](https://sre.google/sre-book/handling-overload/) · [sqs visibility timeout](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html)

## Case SD402

[SD402 · Retries after timeouts produce duplicate completed operations. What next?](../interview-questions/system-design-scenarios-and-tricky.md#sd402)

**Scope** — Pause uncontrolled retries and identify operation IDs, timeout layer and affected users.

**R/P · Evidence and commands** — Review authorized operation IDs, request timing, retries and completion records.

**Interpret** — A missing acknowledgement can coexist with a committed operation; distinguish failure from ambiguity.

**Mitigate · C** — Compare producer/consumer records, accepted operation status and retry policy. Establish whether a timed-out operation completed before acknowledgement; coordinate an approved reconciliation with owners and restrict further retries to verified eligible failures.

**Rollback** — Restore prior bounded retry policy if changed behavior causes more duplication; do not reverse completed data blindly.

**Verify** — Reconcile expected accepted operations to actual outcomes and confirm duplicate rate and latency recover.

**Prevent** — Use monitored operation identities, bounded retries and negative duplicate tests.

[making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) · [standard queues at least once delivery](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html)

## Case SD403

[SD403 · Database writes continue but the dependent queue receives no events. What next?](../interview-questions/system-design-scenarios-and-tricky.md#sd403)

**Scope** — Scope the gap between accepted work and published messages, and preserve evidence.

**R/P · Evidence and commands** — Read source activity, producer send outcomes, queue ingress metrics and service errors.

**Interpret** — Normal writes with low queue ingress suggests a delivery boundary issue rather than worker capacity.

**Mitigate · C** — Compare source operation records, producer health, send errors and queue ingress. Identify the first failed delivery boundary and coordinate a bounded correction and approved reconciliation of affected operations. Avoid bulk replay before verifying deduplication and actual delivery status.

**Rollback** — Revert the proven faulty producer/config revision if compatible; restore accepted work only via reviewed recovery plan.

**Verify** — Queue ingress resumes and all affected accepted operations reconcile without duplicates or integrity errors.

**Prevent** — Monitor producer send errors, pending delivery records and queue age.

[framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html) · [standard queues at least once delivery](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html)

## Case SD404

[SD404 · The dead-letter queue suddenly grows after deployment. What next?](../interview-questions/system-design-scenarios-and-tricky.md#sd404)

**Scope** — Scope message types, version and failure reasons.

**R/P · Evidence and commands** — Existing DLQ count/age and consumer error/version metrics.

**Interpret** — Growth after change may indicate schema/config or dependency failure.

**Mitigate · C** — Pause risky change if needed; inspect sanitized failures, identify compatibility or dependency issue and deploy tested fix. Redrive approved subset with duplicate-safe handling.

**Rollback** — Revert compatible consumer revision when appropriate; preserve failed messages for investigation.

**Verify** — DLQ stabilizes, redriven jobs complete and downstream capacity remains healthy.

**Prevent** — Compatibility tests, DLQ alert and replay playbook.

[sqs dead letter queues](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html) · [sqs visibility timeout](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html)

## Case SD405

[SD405 · CPU on backend rises after cache expiry. What do you check?](../interview-questions/system-design-scenarios-and-tricky.md#sd405)

**Scope** — Compare cache hit rate, miss rate, origin throughput and timing.

**R/P · Evidence and commands** — Existing cache miss metrics, dependency latency and key distribution summaries.

**Interpret** — Sharp misses at expiry indicate potential stampede.

**Mitigate · C** — Check synchronized expiration and origin saturation; use approved bounded coalescing, staggered refresh or safe fallback.

**Rollback** — Revert risky cache policy and preserve freshness requirements.

**Verify** — Origin load normalizes, valid requests recover and data remains sufficiently fresh.

**Prevent** — Load test cold cache and expiry transitions.

[cache aside](https://learn.microsoft.com/en-us/azure/architecture/patterns/cache-aside) · [handling overload](https://sre.google/sre-book/handling-overload/)

## Case SD406

[SD406 · A worker restart leaves asynchronous operations pending. What next?](../interview-questions/system-design-scenarios-and-tricky.md#sd406)

**Scope** — Identify affected queue messages, operation age and worker termination timeline.

**R/P · Evidence and commands** — Compare queue age, in-flight and dead-letter counts, worker status and completion records.

**Interpret** — Restart may interrupt execution, but queue and persisted operation state determine recovery.

**Mitigate · C** — Check receipt/visibility state, retry counters, retained messages, worker logs and external dependency health. Determine whether processing completed before restart and avoid blind retries of ambiguous writes. Restore bounded worker capacity and reconcile outstanding tasks with owners if needed.

**Rollback** — Restore compatible previous worker version or concurrency policy if new behavior is unsafe.

**Verify** — Backlog age drains and accepted operations reconcile, with no unnecessary duplicates.

**Prevent** — Test worker termination, visibility deadlines and recoverable queue processing.

[handling overload](https://sre.google/sre-book/handling-overload/) · [making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)

## Case SD407

[SD407 · An API returns accepted responses but asynchronous completion latency rises. What next?](../interview-questions/system-design-scenarios-and-tricky.md#sd407)

**Scope** — Confirm impact on expected end-to-end operations and verify acceptance versus completion signals.

**R/P · Evidence and commands** — Review acceptance and completion rates, oldest pending age, worker readiness and dependency metrics.

**Interpret** — Healthy initial HTTP response can coexist with growing background queue or failed downstream work.

**Mitigate · C** — Compare arrival and completion rates, oldest-message age, workers, dead-letter queue and downstream latency. Locate the bottleneck and bound noncritical demand if approved. Communicate expected delay through the owner and avoid judging success solely from accepted HTTP responses.

**Rollback** — Restore previous reviewed capacity or queue policy if correction harms essential work.

**Verify** — Completion latency and backlog age recover and expected accepted work reconciles.

**Prevent** — Monitor accepted versus completed outcomes and define completion SLOs.

[service level objectives](https://sre.google/sre-book/service-level-objectives/) · [standard queues at least once delivery](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html) · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)

## Case SD408

[SD408 · A replica serves stale status after an operational update. What next?](../interview-questions/system-design-scenarios-and-tricky.md#sd408)

**Scope** — Identify affected traffic path, replica, update time and required read consistency.

**R/P · Evidence and commands** — Review approved endpoint, replica lag, failover timeline and representative authorized check.

**Interpret** — Replica connectivity and freshness are separate operational concerns.

**Mitigate · C** — Compare replication lag, writer/reader endpoint routing and recent failover. Determine whether stale reads violate the service contract or are expected within an allowed lag. Coordinate safe routing to appropriately consistent capacity and inspect replay/replication health.

**Rollback** — Restore previous verified routing if candidate overloads primary or increases errors; avoid destructive replica resets.

**Verify** — Representative operations read expected state, replication lag and database capacity return to safe ranges.

**Prevent** — Monitor replication lag and route consistency-sensitive reads deliberately.

[framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)
