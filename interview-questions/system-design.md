# System design · 28 interview questions

<!-- expanded-subject: system-design -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/system-design.md) · [Scenarios and tricky](system-design-scenarios-and-tricky.md)

DevOps operational system architecture only: availability, network paths, infrastructure capacity, storage durability, dependency health, observability and safe recovery. Business workflows are fictional context for infrastructure and reliability decisions, not application-design tutorials.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](system-design-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/system-design.md).
- [1. Operational architecture and infrastructure choices](#topic-1) · 12 questions · [Basic](#sd101)
- [2. Queue, database and cache reliability](#topic-2) · 8 questions · [Intermediate](#sd201)
- [3. Capacity, observability and design exercises](#topic-3) · 8 questions · [Intermediate](#sd209) / [Advanced](#sd301)

<a name="topic-1"></a>
## 1. Operational architecture and infrastructure choices

**Basic**

<a name="basic"></a>
<a name="sd101"></a>
### 1. How would you design a reliable order-processing system?

**Interview answer**

I clarify throughput, latency, durability and recovery requirements first. I would design a private application tier behind controlled traffic routing, persistent storage for accepted work, a durable queue and bounded workers across failure domains. I track accepted versus completed operations, queue age and dependency health. I plan rollout, backups, capacity headroom and owner-approved recovery so order processing remains observable and resilient.

**Follow-up — What if the queue publish fails?**

An outbox relay can retry the committed event; investigate and monitor its backlog.

*References:* P0 · Documentation-based · [handling overload](https://sre.google/sre-book/handling-overload/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html) · [standard queues at least once delivery](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html)

<a name="sd102"></a>
### 2. What operational requirements do you clarify before drawing a deployment architecture?

**Interview answer**

I clarify expected and peak traffic, latency and availability targets, data durability, recovery objectives, security boundaries and budget. I also identify dependency and failure domains and who owns each service. For example an API with peak-hour traffic may need multi-zone capacity, an approved rollout pattern and monitoring that identifies a failed dependency. These requirements determine the infrastructure and recovery trade-offs.

**Follow-up — Why quantify peak demand and recovery?**

Average traffic alone may underestimate capacity and recovery requirements.

*References:* P0 · Documentation-based · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

<a name="sd103"></a>
### 3. Which nonfunctional requirements drive a DevOps infrastructure design?

**Interview answer**

I focus on reliability, capacity, security, observability, recoverability, change safety and cost. For a customer-facing application I translate uptime and latency objectives into zone placement, health checks, resource sizing, deployment gates and an escalation plan. Functional requirements tell us what critical user operations must be kept healthy; operational requirements define how to sustain them.

**Follow-up — What if uptime and cost conflict?**

Discuss the impact and recovery requirement, then choose a documented trade-off.

*References:* P0 · Documentation-based · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

<a name="sd104"></a>
### 4. How would you deploy and operate a three-tier architecture?

**Interview answer**

I separate public traffic handling, private application workloads and restricted database access. For example an ALB routes to healthy workloads across approved subnets while the database is reachable only from the application tier. I apply scoped identities, TLS where required, metrics/logs and tested backups. I verify routing, capacity and failure behavior across the tiers rather than simply placing servers in three groups.

**Follow-up — Does a three-tier diagram guarantee high availability?**

No; validate redundancy, data recovery, capacity and shared dependencies.

*References:* P0 · Documentation-based · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)

<a name="sd105"></a>
### 5. What is a stateless application?

**Interview answer**

A stateless service avoids relying on durable user-specific state stored only within one instance between requests. For example, request authentication and durable order data can be handled through appropriate shared or external services. This allows load balancing and replacement across instances. It does not mean the whole system has no state; it means critical state lives in designed storage with its own reliability requirements.

**Follow-up — Would storing sessions only in one server memory affect scaling?**

Yes; failover and routing become dependent on that instance unless managed appropriately.

*References:* P0 · Documentation-based · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)

<a name="sd106"></a>
### 6. How do monolith and microservice architectures change DevOps operations?

**Interview answer**

A monolith often has fewer deployment units and simpler initial orchestration; microservices introduce independently deployable workloads but more network links, monitoring, release coordination and failure boundaries. I assess actual ownership, scaling patterns and compatibility rather than claiming microservices are inherently superior. The operational design should support predictable rollout, observability and recovery for whichever architecture exists.

**Follow-up — Can a monolith be scaled horizontally?**

Yes, where application state and dependencies permit it.

*References:* P0 · Documentation-based · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html) · [handling overload](https://sre.google/sre-book/handling-overload/)

<a name="sd107"></a>
### 7. What is synchronous versus asynchronous communication?

**Interview answer**

Synchronous callers wait for a response within their request deadline, which is useful when they need immediate results. Asynchronous work is accepted and processed independently, often via a queue. For example, order creation can respond after durable acceptance while a worker handles follow-up processing. I’d communicate completion status and errors explicitly rather than implying acceptance means all work finished.

**Follow-up — What does an HTTP 202 commonly indicate?**

Accepted for processing, not necessarily completed successfully.

*References:* P0 · Documentation-based · [standard queues at least once delivery](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html) · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)

<a name="sd108"></a>
### 8. What is a message queue?

**Interview answer**

A queue stores work until consumers process it, decoupling arrival rate from processing rate for a limited period. For example, image-processing requests can be accepted durably while workers operate at their sustainable rate. I’d account for delivery semantics, visibility timeouts, retention, duplicate handling and backpressure. A queue absorbs bursts but cannot solve permanent under-capacity.

**Follow-up — What happens if a consumer crashes before acknowledgment?**

Depending on queue behavior the work may be delivered again; design for redelivery.

*References:* P0 · Documentation-based · [standard queues at least once delivery](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html) · [sqs visibility timeout](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html)

<a name="sd109"></a>
### 9. What is a dead-letter queue?

**Interview answer**

A dead-letter queue isolates messages that repeatedly fail according to the configured handling policy. I’d monitor its size and age, investigate the underlying problem using sanitized evidence and replay approved messages only after the fix. A DLQ is not a successful business completion or permanent archive; its retention and ordering implications require explicit design.

**Follow-up — Should you redrive all failed messages immediately?**

No; validate cause, duplicate safety and downstream capacity first.

*References:* P0 · Documentation-based · [sqs dead letter queues](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html)

<a name="sd110"></a>
### 10. What is caching and when would you use it?

**Interview answer**

Caching stores reusable results nearer to the consumer to reduce latency or pressure on a source system. I’d identify data that can safely be reused, set expiry or invalidation rules and monitor hit rate and freshness. For example, public product catalog details may be cached, but account-specific transaction state needs stronger controls. A cache should not become an accidental source of truth.

**Follow-up — Does a cache always guarantee a faster user request?**

No; misses, network hops and stale data can introduce trade-offs.

*References:* P0 · Documentation-based · [cache aside](https://learn.microsoft.com/en-us/azure/architecture/patterns/cache-aside) · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)

<a name="sd111"></a>
### 11. What is replication versus partitioning?

**Interview answer**

Replication keeps additional copies of data for availability or read capacity. Partitioning divides data into subsets, often to distribute storage and workload. I’d evaluate consistency, failover and hot partitions before choosing either or both. For example, read replicas may help read-heavy traffic but do not necessarily increase primary write capacity. Replication is not a replacement for a recovery plan.

**Follow-up — Does partitioning automatically provide redundancy?**

No. Each partition may still need replication and recovery controls.

*References:* P0 · Documentation-based · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html) · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)

<a name="sd112"></a>
### 12. How do database availability and recovery requirements influence infrastructure design?

**Interview answer**

I check the service consistency contract, connection limits, replication/failover capability, storage performance, backup and restore objectives and operational ownership. These factors help choose a managed service configuration or deployment topology. For example a write-critical service may need an approved primary failover strategy and must not route strongly consistent reads to an unsuitable lagging replica. I verify restore and failover exercises in a disposable or authorized environment.

**Follow-up — Should the platform choose a schema based only on the infrastructure?**

No; database engine and application contracts are decided with the responsible owners.

*References:* P0 · Documentation-based · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)

<a name="topic-2"></a>
## 2. Queue, database and cache reliability

**Intermediate**

<a name="intermediate"></a>
<a name="sd201"></a>
### 13. How do you handle duplicate deliveries?

**Interview answer**

I’d use a stable operation key and enforce uniqueness with the state change where possible. A lost acknowledgment can cause the same message to return even after successful work. For example, an order worker records the event ID and its database update in one local transaction. For external effects I’d use supported idempotency and reconciliation mechanisms rather than rely on a separate best-effort flag.

**Follow-up — Why not deduplicate only in memory?**

Restarts, replicas and concurrent workers can bypass an in-memory flag.

*References:* P1 · Documentation-based · [standard queues at least once delivery](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html) · [making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)

<a name="sd202"></a>
### 14. Why use stable operation identifiers when retrying infrastructure or queued work?

**Interview answer**

A timeout can occur after the system already accepted a change. Stable operation identifiers help detect whether an attempted provisioning, deployment or background operation was already completed. I inspect recorded operation status and retry contract before reissuing it. For state-changing operations I require a bounded, verified idempotent mechanism or explicit reconciliation with actual state.

**Follow-up — Does a repeated success response prove there was only one side effect?**

No; verify resource identity or operation status.

*References:* P1 · Documentation-based · [making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) · [standard queues at least once delivery](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html)

<a name="sd203"></a>
### 15. What evidence would identify a backlog between persistent state and an event queue?

**Interview answer**

I compare accepted operation IDs, producer/exporter health, actual queue ingress, send failures and any pending delivery records. If persistent state changed but events are not published, I notify the responsible service owner and preserve records until recovery is agreed. I avoid blindly replaying events, because successful earlier delivery can be ambiguous and duplicate processing may be harmful.

**Follow-up — What should prove recovery?**

Expected accepted operations reconcile with dispatched/completed work and duplicate protection remains intact.

*References:* P1 · Documentation-based · [handling overload](https://sre.google/sre-book/handling-overload/) · [standard queues at least once delivery](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html) · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)

<a name="sd204"></a>
### 16. How do you coordinate recovery when several services complete only part of an operation?

**Interview answer**

I identify the actual committed states and affected users across the services before selecting recovery. I work with the owners to use a documented forward or compensating action when supported, respecting data integrity and the authorization boundary. I avoid global restart or rollback if part of a stateful change cannot be safely reversed. A recovered service must satisfy its end-to-end invariant, not merely return healthy.

**Follow-up — Does stopping a worker undo work already committed downstream?**

No; inspect actual state and use an approved recovery plan.

*References:* P1 · Documentation-based · [handling overload](https://sre.google/sre-book/handling-overload/) · [standard queues at least once delivery](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html) · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)

<a name="sd205"></a>
### 17. How does a visibility timeout affect queue processing?

**Interview answer**

Receiving a message can temporarily hide it from other consumers while processing. If the consumer does not delete or acknowledge it before the visibility period, it may become eligible for delivery again. I’d choose or extend the timeout based on bounded processing behavior and monitor expirations. I’d still design for duplicates because visibility does not guarantee exclusive exactly-once execution.

**Follow-up — What happens if timeout is too short?**

Concurrent or repeated processing can increase.

*References:* P1 · Documentation-based · [sqs visibility timeout](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html) · [standard queues at least once delivery](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html)

<a name="sd206"></a>
### 18. How do you diagnose out-of-order or replayed messages in production?

**Interview answer**

I inspect event identifiers, publish and consume timestamps, queue ordering guarantees, concurrency and retry or redrive activity. I compare actual completed operations against the expected processing contract and identify whether duplicates or reordering correlate with a deployment or timeout. Then I coordinate a safe scoped replay or worker change with the service owner and verify no accepted work is lost.

**Follow-up — Does a standard queue promise all messages arrive in order?**

No; use the actual queue and consumer contract.

*References:* P1 · Documentation-based · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html) · [standard queues at least once delivery](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html)

<a name="sd207"></a>
### 19. How do you handle cache consistency?

**Interview answer**

I’d define how stale each data item may be, then choose expiration and invalidation behavior appropriate to the source of truth. With cache-aside, a read miss fetches source data and populates the cache. On writes, coordinate invalidation or updates with the expected consistency model and consider race windows. I’d avoid using stale cached authorization or critical transaction state unless explicitly designed.

**Follow-up — Does TTL guarantee immediate consistency?**

No; stale values can persist until expiry or invalidation.

*References:* P1 · Documentation-based · [cache aside](https://learn.microsoft.com/en-us/azure/architecture/patterns/cache-aside)

<a name="sd208"></a>
### 20. What is a cache stampede?

**Interview answer**

A stampede occurs when many requests miss the same cache item and simultaneously query the underlying system, often after expiry or cache loss. I’d use suitably scoped request coalescing, staggered expiry or approved fallback for safe data, plus bounded concurrency. I’d measure origin load and cache behavior. Reloading the cache should not overwhelm its source of truth.

**Follow-up — Does increasing TTL always solve the problem?**

No. It can increase staleness and synchronized expiration can still occur.

*References:* P1 · Documentation-based · [cache aside](https://learn.microsoft.com/en-us/azure/architecture/patterns/cache-aside) · [handling overload](https://sre.google/sre-book/handling-overload/)

<a name="topic-3"></a>
## 3. Capacity, observability and design exercises

**Intermediate**

<a name="sd209"></a>
### 21. How do you estimate service and queue capacity?

**Interview answer**

I’d estimate arrival rates, payload size, sustainable completion rate and peak duration, then validate actual measurements. For example, 300 jobs per second arriving and 200 completing adds 100 jobs per second to a backlog. I’d plan capacity to meet latency and recovery targets and check downstream limits. For sizing estimates, state assumptions and do not treat them as tested limits.

**Follow-up — What if arrivals equal completions?**

An existing backlog will not drain unless completion rate exceeds arrival or arrivals drop.

*References:* P1 · Documentation-based · [handling overload](https://sre.google/sre-book/handling-overload/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

<a name="sd210"></a>
### 22. What is rate limiting at an API boundary?

**Interview answer**

Rate limiting restricts admitted traffic according to a defined policy, such as user, tenant or service limits. I’d apply it at appropriate boundaries and provide clear retry guidance, protect critical capacity and measure rejected requests. It can prevent one consumer from exhausting shared resources, but should not silently block legitimate essential operations or replace authentication and authorization.

**Follow-up — Should every customer receive exactly the same rate?**

Depends on agreed service policy and workload fairness requirements.

*References:* P1 · Documentation-based · [handling overload](https://sre.google/sre-book/handling-overload/)

<a name="sd211"></a>
### 23. How would you design observability for a distributed request?

**Interview answer**

I’d carry a correlation or trace identifier across services, collect structured and redacted logs, record latency and errors and track queue age and completion. For asynchronous work, acceptance and completion are different signals. I’d define user-facing objectives and monitor dependencies separately so an alert can be traced to the relevant component, not just the busiest service.

**Follow-up — What is a key metric for an async workflow?**

Accepted versus successful completion, oldest pending age and failures.

*References:* P1 · Documentation-based · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [resiliency](https://opentelemetry.io/docs/collector/resiliency/)

**Advanced**

<a name="advanced"></a>
<a name="sd301"></a>
### 24. How do you handle overload gracefully?

**Interview answer**

I’d set queue and concurrency limits, prioritize essential work and reject excess demand early with clear retry guidance. I’d watch oldest-message age and completion throughput. For example, while the database is saturated, preserve approved essential transactions and postpone optional reporting rather than repeatedly retrying every request. I’d avoid promising completion when work was never durably accepted.

**Follow-up — Should excess work always be queued?**

No. Bounded queues and explicit rejection prevent excessive delay or resource exhaustion.

*References:* P1 · Documentation-based · [handling overload](https://sre.google/sre-book/handling-overload/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

<a name="sd302"></a>
### 25. How would you design a scalable log aggregation service?

**Interview answer**

I’d clarify event volume, retention, query latency, access and tolerance for loss. Producers emit structured logs, agents collect and buffer them, processors parse and redact, and a backend stores and serves queries. I’d bound queues, monitor accepted versus exported records and protect sensitive access. I’d plan indexes or labels around query needs and account for delayed and duplicate events.

**Follow-up — What if destination is unavailable?**

Use finite monitored buffers, retry appropriately and define what happens on overflow.

*References:* P1 · Original on a reported topic · [resiliency](https://opentelemetry.io/docs/collector/resiliency/) · [handling overload](https://sre.google/sre-book/handling-overload/) · [E60](../research/INTERVIEW-EXPERIENCES.md#e60)

<a name="sd303"></a>
### 26. How would you design a reliable multi-AZ web API on AWS?

**Interview answer**

I’d put a suitable load balancer before replicated stateless application workloads across zones, keep databases protected with an appropriate high-availability setup and use workload identities. I’d account for surviving capacity, health checks, security, observability, deployment and backups. I’d test failure modes rather than assume that multiple zones alone meet the business availability target.

**Follow-up — Would I immediately use multiple regions?**

Only if recovery or other requirements justify the complexity and cost.

*References:* P1 · Original on a reported topic · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html) · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [E82](../research/INTERVIEW-EXPERIENCES.md#e82)

<a name="sd304"></a>
### 27. How would you design reliable AWS infrastructure for asynchronous object processing?

**Interview answer**

I place uploaded objects in private durable storage, emit approved work notifications, and consume them with bounded workers that can scale independently. I define identity permissions, network path, queue retention, dead-letter monitoring and stable object identifiers. I expose processing metrics and backed-up state so failures can be investigated and safely recovered. This architecture is about infrastructure availability and throughput, not the application feature implementation.

**Follow-up — How do you avoid overwhelming a downstream dependency?**

Limit worker concurrency, monitor queue age and scale based on completion rate and capacity.

*References:* P1 · Documentation-based · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html) · [standard queues at least once delivery](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html)

<a name="sd305"></a>
### 28. How would you design the service so it can recover from a serious failure?

**Interview answer**

I’d define recovery time and acceptable data-loss objectives and choose a suitable strategy. Durable authoritative state, versioned configuration, protected backups and documented restoration matter more than simply adding replicas. I’d regularly test recovery in approved environments, verify restored data and review dependency readiness before redirecting traffic. Availability and disaster recovery need separate evidence.

**Follow-up — Does replication alone protect against incorrect data deletion?**

No. Replicated mistakes need appropriate backup and recovery controls.

*References:* P1 · Documentation-based · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)

## Quick revision

- [How would you design a reliable order-processing system?](#sd101)
- [How do you handle duplicate deliveries?](#sd201)
- [How do you estimate service and queue capacity?](#sd209) · [How do you handle overload gracefully?](#sd301)

## References

Official technical references reviewed in this chapter.

- [handling overload](https://sre.google/sre-book/handling-overload/)
- [service level objectives](https://sre.google/sre-book/service-level-objectives/)
- [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)
- [framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)
- [standard queues at least once delivery](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html)
- [sqs dead letter queues](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html)
- [sqs visibility timeout](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html)
- [making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)
- [cache aside](https://learn.microsoft.com/en-us/azure/architecture/patterns/cache-aside)
- [resiliency](https://opentelemetry.io/docs/collector/resiliency/)

[Home](../README.md) · [Concepts](system-design.md) · [Scenarios and tricky](system-design-scenarios-and-tricky.md) · [Debug](../cheatsheets/system-design.md)
