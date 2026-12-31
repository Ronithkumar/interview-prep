# System design · 15 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/system-design.md) · [Concepts](system-design.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Queue and dependency incidents](#topic-1) · 11 questions · [Scenarios](#sd401) / [Tricky questions](#sd501)
- [2. Architecture and scaling decisions](#topic-2) · 4 questions · [Scenarios](#sd405) / [Tricky questions](#sd502)

<a name="topic-1"></a>
## 1. Queue and dependency incidents

**Scenarios**

<a name="sd401"></a>
### 1. Backlog grows while worker CPU stays low. What next?

**Situation and task**

Compare arrival and successful completion rates, queue age and downstream latency.

**Action**

I’d compare arrival and completion rates with database waits and downstream latency. If the dependency is saturated, I’d bound concurrency and defer noncritical work.

**Result to verify**

Backlog drains, accepted orders reconcile and tail latency stabilizes.

**Rollback boundary**

Restore prior limits gradually if throttling starves essential requests; verify capacity before scaling.

**Follow-up — Would you add workers immediately?**

No. Low CPU plus DB waits suggests a different bottleneck.

**Prevent recurrence**

Test slow dependencies under load; monitor queue age and completion.

[Commands and interpretation](../cheatsheets/system-design.md#case-sd401)

*References:* P0 · Original scenario · [handling overload](https://sre.google/sre-book/handling-overload/) · [sqs visibility timeout](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html)

<a name="sd402"></a>
### 2. Retries after timeouts produce duplicate completed operations. What next?

**Situation and task**

Pause uncontrolled retries and identify operation IDs, timeout layer and affected users.

**Action**

Compare producer/consumer records, accepted operation status and retry policy. Establish whether a timed-out operation completed before acknowledgement; coordinate an approved reconciliation with owners and restrict further retries to verified eligible failures.

**Result to verify**

Reconcile expected accepted operations to actual outcomes and confirm duplicate rate and latency recover.

**Rollback boundary**

Restore prior bounded retry policy if changed behavior causes more duplication; do not reverse completed data blindly.

**Follow-up — Does timeout prove work was never accepted?**

No; confirm operation state before reissuing a mutation.

**Prevent recurrence**

Use monitored operation identities, bounded retries and negative duplicate tests.

[Commands and interpretation](../cheatsheets/system-design.md#case-sd402)

*References:* P0 · Original scenario · [making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) · [standard queues at least once delivery](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html)

<a name="sd403"></a>
### 3. Database writes continue but the dependent queue receives no events. What next?

**Situation and task**

Scope the gap between accepted work and published messages, and preserve evidence.

**Action**

Compare source operation records, producer health, send errors and queue ingress. Identify the first failed delivery boundary and coordinate a bounded correction and approved reconciliation of affected operations. Avoid bulk replay before verifying deduplication and actual delivery status.

**Result to verify**

Queue ingress resumes and all affected accepted operations reconcile without duplicates or integrity errors.

**Rollback boundary**

Revert the proven faulty producer/config revision if compatible; restore accepted work only via reviewed recovery plan.

**Follow-up — Can an empty queue mean everything is healthy?**

No; check expected input, actual published work and downstream completion.

**Prevent recurrence**

Monitor producer send errors, pending delivery records and queue age.

[Commands and interpretation](../cheatsheets/system-design.md#case-sd403)

*References:* P0 · Original scenario · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html) · [standard queues at least once delivery](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html)

<a name="sd404"></a>
### 4. The dead-letter queue suddenly grows after deployment. What next?

**Situation and task**

Scope message types, version and failure reasons.

**Action**

Pause risky change if needed; inspect sanitized failures, identify compatibility or dependency issue and deploy tested fix. Redrive approved subset with duplicate-safe handling.

**Result to verify**

DLQ stabilizes, redriven jobs complete and downstream capacity remains healthy.

**Rollback boundary**

Revert compatible consumer revision when appropriate; preserve failed messages for investigation.

**Follow-up — Would you clear the DLQ to stop alerts?**

No. Preserve evidence and resolve work.

**Prevent recurrence**

Compatibility tests, DLQ alert and replay playbook.

[Commands and interpretation](../cheatsheets/system-design.md#case-sd404)

*References:* P0 · Original scenario · [sqs dead letter queues](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html) · [sqs visibility timeout](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html)

<a name="sd406"></a>
### 5. A worker restart leaves asynchronous operations pending. What next?

**Situation and task**

Identify affected queue messages, operation age and worker termination timeline.

**Action**

Check receipt/visibility state, retry counters, retained messages, worker logs and external dependency health. Determine whether processing completed before restart and avoid blind retries of ambiguous writes. Restore bounded worker capacity and reconcile outstanding tasks with owners if needed.

**Result to verify**

Backlog age drains and accepted operations reconcile, with no unnecessary duplicates.

**Rollback boundary**

Restore compatible previous worker version or concurrency policy if new behavior is unsafe.

**Follow-up — Can a restarted worker leave a message unprocessed indefinitely?**

Check visibility, dead-letter and retry behavior before assuming the message is lost.

**Prevent recurrence**

Test worker termination, visibility deadlines and recoverable queue processing.

[Commands and interpretation](../cheatsheets/system-design.md#case-sd406)

*References:* P0 · Original scenario · [handling overload](https://sre.google/sre-book/handling-overload/) · [making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)

<a name="sd407"></a>
### 6. An API returns accepted responses but asynchronous completion latency rises. What next?

**Situation and task**

Confirm impact on expected end-to-end operations and verify acceptance versus completion signals.

**Action**

Compare arrival and completion rates, oldest-message age, workers, dead-letter queue and downstream latency. Locate the bottleneck and bound noncritical demand if approved. Communicate expected delay through the owner and avoid judging success solely from accepted HTTP responses.

**Result to verify**

Completion latency and backlog age recover and expected accepted work reconciles.

**Rollback boundary**

Restore previous reviewed capacity or queue policy if correction harms essential work.

**Follow-up — Does HTTP 202 mean the background action succeeded?**

No; it means the request was accepted according to HTTP semantics.

**Prevent recurrence**

Monitor accepted versus completed outcomes and define completion SLOs.

[Commands and interpretation](../cheatsheets/system-design.md#case-sd407)

*References:* P0 · Original scenario · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [standard queues at least once delivery](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html) · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)

<a name="sd408"></a>
### 7. A replica serves stale status after an operational update. What next?

**Situation and task**

Identify affected traffic path, replica, update time and required read consistency.

**Action**

Compare replication lag, writer/reader endpoint routing and recent failover. Determine whether stale reads violate the service contract or are expected within an allowed lag. Coordinate safe routing to appropriately consistent capacity and inspect replay/replication health.

**Result to verify**

Representative operations read expected state, replication lag and database capacity return to safe ranges.

**Rollback boundary**

Restore previous verified routing if candidate overloads primary or increases errors; avoid destructive replica resets.

**Follow-up — Does a healthy TCP connection prove a replica is up to date?**

No; verify replication state and the required read contract.

**Prevent recurrence**

Monitor replication lag and route consistency-sensitive reads deliberately.

[Commands and interpretation](../cheatsheets/system-design.md#case-sd408)

*References:* P0 · Original scenario · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

**Tricky questions**

<a name="sd501"></a>
### 8. Does a durable queue guarantee exactly-once business effects?

**Interview answer**

No. Delivery and external side effects can fail independently. I’d design for duplicate handling. For example, a worker may complete a write then lose its acknowledgment and receive the same message again. I’d enforce a durable operation key and atomic local state where possible, and reconcile external effects using their supported semantics.

**Follow-up — Does FIFO queue configuration remove every duplicate effect risk?**

No. Consumer crashes and external effects still require safe handling.

*References:* P1 · Documentation-based · [standard queues at least once delivery](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html) · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html) · [making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)

<a name="sd503"></a>
### 9. Does an HTTP 200 response prove all downstream service operations completed?

**Interview answer**

No. An HTTP response proves only the contract of that response. Asynchronous work or downstream changes may still be pending or may fail independently. I verify the documented user operation, completion records, queue age and dependent service health before declaring a release or incident resolved. This prevents a shallow health check from concealing a broken workflow.

**Follow-up — What else should be observed besides HTTP status?**

End-to-end success, completion latency, backlog and integrity checks.

*References:* P1 · Documentation-based · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)

<a name="sd504"></a>
### 10. Can message retries fix every failure?

**Interview answer**

No. Retries help certain transient errors, while invalid payloads, permission errors or incompatible schemas may repeat forever. I’d define bounded retry policy, identify permanent failures and isolate messages for investigation. Ensure external side effects are duplicate-safe and redrive only after correcting the root problem.

**Follow-up — Are infinite retries safe if a queue is durable?**

No. They consume capacity and may delay other work.

*References:* P1 · Documentation-based · [standard queues at least once delivery](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html) · [sqs dead letter queues](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html)

<a name="sd506"></a>
### 11. Does a successful local operation prove a distributed workflow recovered?

**Interview answer**

No. A service may commit its own work while downstream components remain unavailable or only partly process accepted work. I verify end-to-end service objectives and check queue/consumer completion and state consistency with the owning teams. If a retry might duplicate an effect I verify existing outcome before reissuing it. A local green status is only one piece of evidence.

**Follow-up — What if rollback is unsafe after partial completion?**

Coordinate a safe forward or reconciliation plan with the affected owners.

*References:* P1 · Documentation-based · [handling overload](https://sre.google/sre-book/handling-overload/) · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)

<a name="topic-2"></a>
## 2. Architecture and scaling decisions

**Scenarios**

<a name="sd405"></a>
### 12. CPU on backend rises after cache expiry. What do you check?

**Situation and task**

Compare cache hit rate, miss rate, origin throughput and timing.

**Action**

Check synchronized expiration and origin saturation; use approved bounded coalescing, staggered refresh or safe fallback.

**Result to verify**

Origin load normalizes, valid requests recover and data remains sufficiently fresh.

**Rollback boundary**

Revert risky cache policy and preserve freshness requirements.

**Follow-up — Should every cache item be retained indefinitely?**

No. Correctness and access policy matter.

**Prevent recurrence**

Load test cold cache and expiry transitions.

[Commands and interpretation](../cheatsheets/system-design.md#case-sd405)

*References:* P0 · Original scenario · [cache aside](https://learn.microsoft.com/en-us/azure/architecture/patterns/cache-aside) · [handling overload](https://sre.google/sre-book/handling-overload/)

**Tricky questions**

<a name="sd502"></a>
### 13. Does microservices architecture always scale better than a monolith?

**Interview answer**

No. Independent scaling can help when components have distinct workloads, but network overhead, distributed state and team coordination create new constraints. A monolith with a suitable database and replicated stateless application may serve the required traffic well. I’d compare actual bottlenecks and ownership needs before recommending a service split.

**Follow-up — What makes a good split candidate?**

Clearly distinct business boundary and measured independent release or scaling need.

*References:* P1 · Documentation-based · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)

<a name="sd505"></a>
### 14. Can a cache replace a durable database?

**Interview answer**

Not by default. A cache is designed around faster access and may expire, evict or lose data. Durable business state should reside in storage explicitly chosen for recovery and correctness. A system may intentionally use a storage engine with persistence as its source of truth, but then configure and test those guarantees; do not infer them from its cache use.

**Follow-up — Can a cache miss cause data loss?**

It should not if authoritative durable state remains available.

*References:* P1 · Documentation-based · [cache aside](https://learn.microsoft.com/en-us/azure/architecture/patterns/cache-aside) · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)

<a name="sd507"></a>
### 15. If a system can handle average traffic, is it adequately sized?

**Interview answer**

Not necessarily. Peak demand, burst length, failure headroom, dependency limits and latency targets matter. A queue can absorb a short burst if it has enough capacity and drains within the completion target, but average throughput alone says nothing about tail latency. I’d model and test representative peaks and degraded capacity.

**Follow-up — What if incoming rate exceeds sustainable rate indefinitely?**

Backlog grows; limit admission or improve actual processing capacity.

*References:* P1 · Documentation-based · [handling overload](https://sre.google/sre-book/handling-overload/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

## Labs

### Offline operational capacity and failure-domain exercise

Run from the repository root:

```bash
python3 tools/check_system_design.py
```

Compare a fictional arrival rate of 500 requests/s against completion of 400/s, recovery with 600/s completion, and service capacity across three zones. Explain why a backlog does not drain when arrivals equal processing, and why the remaining two zones may fail to meet demand after losing one zone. These are constant-rate synthetic calculations, not proof of real infrastructure capacity.

[Home](../README.md) · [Concepts](system-design.md) · [Scenarios and tricky](system-design-scenarios-and-tricky.md) · [Debug](../cheatsheets/system-design.md)
