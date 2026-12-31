# Availability and scalability · 27 interview questions

<!-- expanded-subject: sre-availability -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/sre-availability.md) · [Scenarios and tricky](sre-availability-scenarios-and-tricky.md)

Learn availability and scalability through capacity, failure isolation, load shedding, retries, queueing, health checks and recovery. Use simple calculations to explain the trade-offs, not as universal production guarantees.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](sre-availability-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/sre-availability.md).
- [1. Availability foundations and failure domains](#topic-1) · 11 questions · [Basic](#av101) / [Intermediate](#av205) / [Advanced](#av302)
- [2. Capacity, scaling and deployment](#topic-2) · 9 questions · [Basic](#av109) / [Intermediate](#av201) / [Advanced](#av301)
- [3. Dependency resilience and safe testing](#topic-3) · 7 questions · [Basic](#av111) / [Intermediate](#av206) / [Advanced](#av303)

<a name="topic-1"></a>
## 1. Availability foundations and failure domains

**Basic**

<a name="basic"></a>
<a name="av101"></a>
### 1. How would you design a highly available service?

**Interview answer**

I’d identify failure domains and dependencies, distribute replicas, use meaningful health checks and reserve enough capacity for the failures we intend to survive. I’d test how the service behaves when one domain disappears. For example, a web API spread across zones needs both healthy remaining replicas and a database reachable from those zones; simply adding instances is not enough.

**Follow-up — What would you measure?**

Successful requests and latency under normal and degraded conditions.

*References:* P0 · Original on a reported topic · [topology spread constraints](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/) · [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [health checks overview](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-checks-overview.html) · [E82](../research/INTERVIEW-EXPERIENCES.md#e82)

<a name="av102"></a>
### 2. What is the difference between availability and reliability?

**Interview answer**

Availability is how often users can successfully access a service over a period, while reliability is broader: whether it consistently behaves correctly under expected conditions. A service can be reachable but repeatedly return wrong data or slow responses. I’d define meaningful measurements around real user operations rather than treating process uptime as the only sign of reliability.

**Follow-up — Can an available service still be unreliable?**

Yes. It may return incorrect or unacceptably slow results.

*References:* P0 · Documentation-based · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [testing reliability](https://sre.google/sre-book/testing-reliability/)

<a name="av103"></a>
### 3. What does fault tolerance mean?

**Interview answer**

Fault tolerance means a service continues meeting a defined level of operation when certain components fail. For example, losing one application instance should not stop a replicated stateless API. I’d specify which failures the design handles, how traffic moves and how much capacity remains. Fault tolerance is not an unlimited guarantee against every possible failure.

**Follow-up — Does redundancy imply fault tolerance?**

Only when replicas and dependencies survive the target failure and remain usable.

*References:* P0 · Documentation-based · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/) · [topology spread constraints](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/)

<a name="av104"></a>
### 4. What is a single point of failure?

**Interview answer**

A single point of failure is a component whose loss interrupts an essential service operation because there is no usable alternate path. For example, multiple web replicas can all depend on one unavailable database. I’d map request paths, dependencies and shared resources, then address the highest-impact single points using redundancy, isolation or approved degraded behavior.

**Follow-up — Can a shared service be a single point of failure?**

Yes, even if all consuming applications are redundant.

*References:* P0 · Documentation-based · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/) · [topology spread constraints](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/)

<a name="av105"></a>
### 5. What is a failure domain?

**Interview answer**

A failure domain is a set of resources that can be affected together by a common problem, such as a node, rack or availability zone. I’d place replicas across independent domains where the architecture supports it and verify remaining capacity. A deployment with three pods on one node does not tolerate that node failing.

**Follow-up — Can failure domains overlap?**

Yes; shared dependencies may span physical domains.

*References:* P0 · Documentation-based · [topology spread constraints](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/)

<a name="av106"></a>
### 6. What is the difference between active-active and active-passive?

**Interview answer**

In active-active, multiple instances or sites handle live traffic. In active-passive, a standby takes over when the active component fails. I’d choose based on application state, consistency, failover time and operating complexity. Stateless web workloads often suit active-active, while stateful components may have a designated writer and standby. I’d test the actual failover rather than relying on labels.

**Follow-up — Does active-active mean no downtime?**

No. Common dependencies, routing and convergence can still interrupt users.

*References:* P0 · Documentation-based · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/) · [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)

<a name="av107"></a>
### 7. What is failover versus load balancing?

**Interview answer**

Load balancing distributes requests among eligible targets during ordinary operation. Failover shifts service to a surviving target or site when a component becomes unavailable. The same routing service may support both. I’d validate detection time, health thresholds, session and connection behavior and available capacity after failover. A fast routing change does not help if the alternate cannot actually serve traffic.

**Follow-up — Does the load balancer repair a broken application?**

No; it may route away while other mechanisms repair or replace it.

*References:* P0 · Documentation-based · [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [health checks overview](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-checks-overview.html)

<a name="av108"></a>
### 8. What makes a good health check?

**Interview answer**

A health check should reflect the decision it controls. A readiness check tells whether an instance can accept traffic, while liveness detects a condition that warrants restarting it. I’d make the check lightweight, meaningful and avoid cascading failure from overly broad dependency checks. For a web service, basic process health and readiness for the intended request path may be distinct.

**Follow-up — Should a database outage automatically restart every API pod?**

Usually no; restarting healthy processes can worsen shared dependency failure.

*References:* P0 · Documentation-based · [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [configure liveness readiness startup probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)

**Intermediate**

<a name="av205"></a>
### 9. How does a Kubernetes topology spread constraint improve availability?

**Interview answer**

Topology spread constraints can distribute matching pods across topology domains such as nodes or zones, based on specified skew and scheduling rules. I’d inspect node labels, eligible domains and actual placement. Strict constraints can leave pods pending when capacity is unavailable, so balance failure-domain requirements and scheduling flexibility. I’d combine placement rules with capacity planning.

**Follow-up — Does defining a constraint create extra nodes?**

No; node capacity and autoscaling are separate.

*References:* P1 · Documentation-based · [topology spread constraints](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/)

**Advanced**

<a name="av302"></a>
### 10. How do you calculate whether a service can survive a zone failure?

**Interview answer**

I’d measure sustainable throughput per replica at the latency target, count eligible replicas per zone and subtract capacity in the failed zone. For example, six replicas serving 100 requests per second each, two in each of three zones, leave 400 requests per second after one zone fails. If peak demand is 500, that design needs headroom or an accepted degraded mode.

**Follow-up — Can these numbers simply be added in real life?**

Only if workload and dependencies scale as assumed; validate with tests.

*References:* P1 · Documentation-based · [topology spread constraints](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/) · [handling overload](https://sre.google/sre-book/handling-overload/) · [testing reliability](https://sre.google/sre-book/testing-reliability/)

<a name="av304"></a>
### 11. How would you measure high availability from the user viewpoint?

**Interview answer**

I’d define a valid request or operation and what counts as good, such as success within a latency threshold. Then I’d compare good events with total valid events over the agreed window, using real traffic and appropriate synthetic checks. If one region is badly affected, a global average may conceal it, so I’d review per-service, region and critical operation breakdowns.

**Follow-up — Is uptime percentage the same as request success percentage?**

No. Time and request-weighted measures answer different questions.

*References:* P1 · Documentation-based · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [testing reliability](https://sre.google/sre-book/testing-reliability/)

<a name="topic-2"></a>
## 2. Capacity, scaling and deployment

**Basic**

<a name="av109"></a>
### 12. What is capacity planning?

**Interview answer**

I’d measure expected and peak workload, sustainable throughput per component, bottlenecks, startup delay and failure headroom. Then I’d plan capacity and quotas to meet demand without exhausting key resources. For example, if losing one zone leaves only half the fleet, the remaining half must be able to serve required demand or an approved reduced service.

**Follow-up — Is peak CPU alone adequate?**

No; observe requests, latency, queues, memory, connections and dependency constraints.

*References:* P0 · Documentation-based · [handling overload](https://sre.google/sre-book/handling-overload/) · [testing reliability](https://sre.google/sre-book/testing-reliability/)

<a name="av110"></a>
### 13. What is backpressure?

**Interview answer**

Backpressure is a way to limit incoming work when a consumer cannot keep up. It may involve bounded queues, reduced admission rate or explicit retry signals. For example, a worker service should slow intake when its downstream database is saturated rather than accumulating unlimited work. I’d monitor queue age as well as length because users care about how long work waits.

**Follow-up — Is backpressure the same as unlimited buffering?**

No; queues must have defined bounds and overload behavior.

*References:* P0 · Documentation-based · [handling overload](https://sre.google/sre-book/handling-overload/) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)

**Intermediate**

<a name="intermediate"></a>
<a name="av201"></a>
### 14. Scale up or out?

**Interview answer**

I’d consider a larger instance for a resource-bound single process. For parallel stateless work I’d usually scale out, provided the database and queues can absorb the added concurrency. Scaling up is simpler for some workloads but limited by machine size. Scaling out increases distributed complexity. I’d compare measured bottlenecks and throughput before choosing, rather than scaling from habit.

**Follow-up — Would you scale a database exactly like a web tier?**

No. Stateful workload and consistency constraints differ.

*References:* P1 · Documentation-based · [handling overload](https://sre.google/sre-book/handling-overload/) · [horizontal pod autoscale](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/)

<a name="av202"></a>
### 15. What are reactive and proactive scaling?

**Interview answer**

Reactive scaling adjusts capacity after observing demand or resource metrics. Proactive scaling prepares capacity ahead of predictable peaks, such as a scheduled launch. I’d combine these when warm-up is significant and keep appropriate limits to protect cost and dependencies. Scaling is not instantaneous, so spare capacity and graceful overload behavior still matter.

**Follow-up — What if a spike is shorter than provisioning time?**

Prewarm or limit demand rather than expecting instant scaling.

*References:* P1 · Documentation-based · [horizontal pod autoscale](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/) · [handling overload](https://sre.google/sre-book/handling-overload/)

<a name="av203"></a>
### 16. How do you choose an autoscaling metric?

**Interview answer**

I’d choose a metric that correlates with unmet demand and capacity of the component. CPU may suit compute-heavy work, while request count or backlog age could be more meaningful for an API or worker queue. I’d verify scaling actually increases successful throughput and does not overload a downstream service. A metric that stays high because of a shared failure can trigger ineffective scaling.

**Follow-up — Should you scale on all metrics without limits?**

No; use supported policies, tested thresholds and bounded capacity.

*References:* P1 · Documentation-based · [horizontal pod autoscale](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/) · [handling overload](https://sre.google/sre-book/handling-overload/)

<a name="av204"></a>
### 17. What is scaling warm-up and stabilization?

**Interview answer**

New instances or pods may take time to initialize and serve traffic. Scaling logic should account for that delay so new capacity is not counted prematurely and scale-in does not oscillate on noisy measurements. I’d observe desired, running and ready capacity separately and measure readiness time during load tests. Different platforms implement warm-up and stabilization differently.

**Follow-up — Can desired replicas equal usable capacity?**

No. Pending or unready workloads cannot yet serve normal traffic.

*References:* P1 · Documentation-based · [horizontal pod autoscale](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/) · [health checks overview](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-checks-overview.html)

<a name="av210"></a>
### 18. What is graceful shutdown and connection draining?

**Interview answer**

Before stopping a healthy replica, I’d stop sending it new work, allow bounded existing requests to finish and then terminate it. Load balancer deregistration, readiness state and application shutdown behavior need to align. This helps minimize failed requests during deployments or scale-in. I’d test long-running requests and ensure the platform grace period covers the expected drain.

**Follow-up — Can a process be terminated immediately after readiness changes?**

Not safely in general; routing convergence and in-flight requests need consideration.

*References:* P1 · Documentation-based · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [configure liveness readiness startup probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)

<a name="av211"></a>
### 19. How do rolling upgrades protect availability?

**Interview answer**

A rolling upgrade replaces instances gradually, allowing old and new versions to coexist for a period. I’d define readiness criteria, maximum unavailability, temporary capacity and a rollback trigger. Compatibility matters for APIs and shared data schemas. I’d measure successful user requests throughout deployment rather than trusting a completed rollout status as proof of no impact.

**Follow-up — Can a rolling update cause downtime?**

Yes, if probes, capacity, dependencies or version compatibility are wrong.

*References:* P1 · Documentation-based · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [configure liveness readiness startup probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)

**Advanced**

<a name="advanced"></a>
<a name="av301"></a>
### 20. Why might adding instances make an outage worse?

**Interview answer**

Each replica can add connections and retries to an already saturated dependency. I’d bound concurrency, shed nonessential work and use a signal tied to useful throughput. For example, if the database can handle only a fixed connection budget, doubling application replicas can actually reduce throughput. I’d verify the bottleneck and stabilize it before increasing upstream capacity.

**Follow-up — What would you monitor?**

Dependency wait time, queue age, success rate and connection utilization.

*References:* P1 · Documentation-based · [handling overload](https://sre.google/sre-book/handling-overload/) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)

<a name="topic-3"></a>
## 3. Dependency resilience and safe testing

**Basic**

<a name="av111"></a>
### 21. What is a load balancer timeout versus an application timeout?

**Interview answer**

Different layers have separate timeout decisions. The client or gateway may stop waiting before the application completes, and the app may have shorter timeouts for downstream calls. I’d align the total request deadline and internal budgets so a dependency does not consume the entire time available. I’d also account for work that may continue after the caller times out.

**Follow-up — Does a timeout always cancel the server operation?**

No. Cancellation and side effects must be designed explicitly.

*References:* P0 · Documentation-based · [timeouts retries and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) · [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)

**Intermediate**

<a name="av206"></a>
### 22. What is a retry storm?

**Interview answer**

A retry storm happens when many clients repeatedly retry failing or slow calls, creating extra load on a dependency that is already struggling. I’d use bounded attempts, deadline-aware exponential backoff with jitter and retry only operations that are safe to repeat. I’d avoid redundant retry layers and monitor original traffic versus retry traffic.

**Follow-up — Why add jitter?**

To reduce synchronized retries that create sudden bursts.

*References:* P1 · Documentation-based · [timeouts retries and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)

<a name="av207"></a>
### 23. What is a circuit breaker?

**Interview answer**

A circuit breaker stops or limits calls to a dependency after repeated failures. It can fail fast while open and allow controlled trial requests before returning to normal. For example, if an optional recommendation service times out, a breaker can prevent the API from filling all its worker slots waiting. Its thresholds and fallback should be tested, not assumed safe for every operation.

**Follow-up — Does opening a breaker fix the dependency?**

No. It protects callers while recovery occurs.

*References:* P1 · Documentation-based · [circuit breaker](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)

<a name="av208"></a>
### 24. What is a bulkhead pattern?

**Interview answer**

A bulkhead separates resources so one workload or dependency cannot easily consume everything shared. For example, separate worker pools for expensive reports and customer checkout can allow checkout to continue if reporting becomes overloaded. I’d choose isolation boundaries, reserve appropriate capacity and monitor each pool. It reduces blast radius but can introduce unused capacity and operational complexity.

**Follow-up — Is a separate thread pool enough for every failure?**

No. Other shared bottlenecks may remain.

*References:* P1 · Documentation-based · [bulkhead](https://learn.microsoft.com/en-us/azure/architecture/patterns/bulkhead) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)

<a name="av209"></a>
### 25. What is graceful degradation?

**Interview answer**

Graceful degradation preserves essential user operations at a defined reduced service level when full functionality is unavailable. For example, disable recommendations temporarily while the core product search continues. I’d define optional features, approved fallbacks and how the system signals reduced capability. I would not return fabricated success for a failed payment or hide a data-integrity problem.

**Follow-up — Is a cached response always a safe fallback?**

No; freshness and correctness requirements decide.

*References:* P1 · Documentation-based · [handling overload](https://sre.google/sre-book/handling-overload/) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)

**Advanced**

<a name="av303"></a>
### 26. How do you prevent cascading failures between services?

**Interview answer**

I’d set bounded deadlines, concurrency and queues, use safe limited retries and circuit breakers, isolate high-impact workloads and define fallbacks for optional features. I’d monitor saturation and failures across dependencies. During overload, preserving useful work can matter more than accepting every request. I’d verify these controls together under a representative failure scenario.

**Follow-up — Is retry always useful during overload?**

No. It can amplify the problem if uncontrolled.

*References:* P1 · Documentation-based · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/) · [timeouts retries and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) · [circuit breaker](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker) · [bulkhead](https://learn.microsoft.com/en-us/azure/architecture/patterns/bulkhead)

<a name="av305"></a>
### 27. How would you test a failure without risking production?

**Interview answer**

I’d begin with isolated synthetic tests or a representative staging environment. Define the failure, expected behavior, baseline, stop conditions and recovery checks, then test one bounded change. For example, remove a simulated replica and verify the remaining capacity model before a controlled environment exercises real failover. Production testing would require explicit approval, monitoring and a rollback plan.

**Follow-up — What establishes test success?**

User-facing success and latency stay within defined criteria or degrade as approved, and recovery is verified.

*References:* P1 · Documentation-based · [testing reliability](https://sre.google/sre-book/testing-reliability/) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)

## Quick revision

- [How would you design a highly available service?](#av101) · [How does a Kubernetes topology spread constraint improve availability?](#av205) · [How do you calculate whether a service can survive a zone failure?](#av302)
- [What is capacity planning?](#av109) · [Scale up or out?](#av201) · [Why might adding instances make an outage worse?](#av301)
- [What is a load balancer timeout versus an application timeout?](#av111) · [What is a retry storm?](#av206) · [How do you prevent cascading failures between services?](#av303)

## References

Official technical references reviewed in this chapter.

- [health checks overview](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-checks-overview.html)
- [handling overload](https://sre.google/sre-book/handling-overload/)
- [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)
- [service level objectives](https://sre.google/sre-book/service-level-objectives/)
- [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)
- [timeouts retries and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)
- [topology spread constraints](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/)
- [horizontal pod autoscale](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/)
- [circuit breaker](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker)
- [bulkhead](https://learn.microsoft.com/en-us/azure/architecture/patterns/bulkhead)
- [testing reliability](https://sre.google/sre-book/testing-reliability/)
- [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [configure liveness readiness startup probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)

[Home](../README.md) · [Concepts](sre-availability.md) · [Scenarios and tricky](sre-availability-scenarios-and-tricky.md) · [Debug](../cheatsheets/sre-availability.md)
