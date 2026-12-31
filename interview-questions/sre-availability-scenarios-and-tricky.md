# Availability and scalability · 17 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/sre-availability.md) · [Concepts](sre-availability.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Capacity, zone and deployment incidents](#topic-1) · 9 questions · [Scenarios](#av401) / [Tricky questions](#av501)
- [2. Health, latency and cascading failures](#topic-2) · 8 questions · [Scenarios](#av403) / [Tricky questions](#av503)

<a name="topic-1"></a>
## 1. Capacity, zone and deployment incidents

**Scenarios**

<a name="av401"></a>
### 1. Traffic spikes while scaling is delayed. What next?

**Situation and task**

Check desired versus ready capacity, launch activity, request errors and dependency saturation.

**Action**

I’d check desired versus ready capacity, launch failures and dependency queues. I’d use proven spare capacity and throttle lower-priority work before increasing pressure.

**Result to verify**

Verify successful throughput, tail latency and backlog recovery.

**Rollback boundary**

Undo scaling-policy change and limit demand if database waits or errors worsen.

**Follow-up — Would you keep increasing max replicas?**

Not before checking bottlenecks and quota.

**Prevent recurrence**

Include warm-up time and quotas in rehearsals; prewarm predictable peaks.

[Commands and interpretation](../cheatsheets/sre-availability.md#case-av401)

*References:* P0 · Original scenario · [health checks overview](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-checks-overview.html) · [handling overload](https://sre.google/sre-book/handling-overload/) · [horizontal pod autoscale](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/)

<a name="av402"></a>
### 2. A zone fails and remaining targets become overloaded. What would you do?

**Situation and task**

Identify affected domain and user impact; confirm remaining capacity.

**Action**

Use approved routing to healthy capacity, reduce nonessential demand and address bottleneck. Avoid concentrating traffic beyond proven capability.

**Result to verify**

Success rate and latency recover, overload no longer growing.

**Rollback boundary**

Reverse a harmful routing change; keep fallback to eligible healthy capacity.

**Follow-up — Do all surviving targets have the same available capacity?**

No; check placement, workload and dependencies.

**Prevent recurrence**

Reserve failure-domain headroom and test representative failover.

[Commands and interpretation](../cheatsheets/sre-availability.md#case-av402)

*References:* P0 · Original scenario · [topology spread constraints](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/) · [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [handling overload](https://sre.google/sre-book/handling-overload/)

<a name="av404"></a>
### 3. The autoscaler adds replicas but throughput stays flat. Why?

**Situation and task**

Compare actual ready instances, request rate, successful throughput and dependency utilization.

**Action**

Check backend database/queue/connections, per-instance capacity and traffic distribution. Bound concurrency and fix measured bottleneck.

**Result to verify**

Useful throughput increases without more errors or waiting.

**Rollback boundary**

Revert scaling changes that worsen dependency contention.

**Follow-up — What if CPU is high but requests per second unchanged?**

Investigate contention, retries and CPU spent on failed work.

**Prevent recurrence**

Validate scaling metrics against end-to-end throughput.

[Commands and interpretation](../cheatsheets/sre-availability.md#case-av404)

*References:* P0 · Original scenario · [horizontal pod autoscale](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/) · [handling overload](https://sre.google/sre-book/handling-overload/) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)

<a name="av406"></a>
### 4. Users experience errors during rolling deployment. What next?

**Situation and task**

Correlate errors with revision, traffic routing and readiness.

**Action**

Pause further rollout where supported, inspect health checks, draining and schema compatibility, recover prior compatible revision if needed.

**Result to verify**

Healthy readiness, normal error and latency, successful representative operations.

**Rollback boundary**

Restore known-good compatible revision after review; avoid destructive schema rollback.

**Follow-up — Does rollback always restore database state?**

No. Schema/data effects may persist.

**Prevent recurrence**

Canary release, compatibility tests, capacity and drain verification.

[Commands and interpretation](../cheatsheets/sre-availability.md#case-av406)

*References:* P0 · Original scenario · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [configure liveness readiness startup probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)

<a name="av407"></a>
### 5. Queue backlog increases although incoming requests are stable. What do you check?

**Situation and task**

Check queue age, arrival rate, processing rate and consumer health.

**Action**

Identify slow or failing consumers, downstream dependency and retry behavior. Restore processing capacity or shed approved low-priority work.

**Result to verify**

Processing exceeds incoming rate long enough to drain backlog within target.

**Rollback boundary**

Undo worker scaling if DB or other dependency worsens.

**Follow-up — Can a steady queue count hide delay?**

Yes, queue age may increase despite stable count.

**Prevent recurrence**

Alert on age and service rate, not just queue size.

[Commands and interpretation](../cheatsheets/sre-availability.md#case-av407)

*References:* P0 · Original scenario · [handling overload](https://sre.google/sre-book/handling-overload/) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)

<a name="av409"></a>
### 6. Planned node maintenance leaves too few ready replicas. What next?

**Situation and task**

Confirm work planned, remaining capacity, placement and workload constraints.

**Action**

Pause further maintenance, restore eligible healthy capacity and review scheduling or readiness issue before proceeding.

**Result to verify**

Required ready replicas across domains and normal user operation.

**Rollback boundary**

Reverse only safe approved maintenance steps; do not evict more workloads to force progress.

**Follow-up — Do sufficient replicas guarantee no maintenance disruption?**

No. Placement, capacity and shared dependencies matter.

**Prevent recurrence**

Maintenance capacity checks, disruption controls and test procedures.

[Commands and interpretation](../cheatsheets/sre-availability.md#case-av409)

*References:* P0 · Original scenario · [topology spread constraints](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [configure liveness readiness startup probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)

**Tricky questions**

<a name="av501"></a>
### 7. Do three replicas guarantee zone resilience?

**Interview answer**

No. Placement, remaining capacity and shared dependencies decide the outcome. Three instances in a single zone may disappear together, while even one per zone may leave insufficient throughput after a failure. I’d check the actual distribution and required failover capacity, then verify the dependency path and user success during a representative test.

**Follow-up — Would a topology rule alone guarantee availability?**

No. It does not provide capacity or dependency resilience by itself.

*References:* P1 · Documentation-based · [topology spread constraints](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/) · [handling overload](https://sre.google/sre-book/handling-overload/)

<a name="av502"></a>
### 8. Does autoscaling guarantee zero downtime during traffic spikes?

**Interview answer**

No. Scaling depends on metrics, provisioning, scheduling and application warm-up. A sudden peak may arrive faster than new capacity is ready. I’d use proven headroom, appropriate limits, queue bounds and prewarming where predictable. I’d monitor actual success and recovery rather than only the desired instance count.

**Follow-up — Can a max capacity limit protect dependencies?**

Yes, but it must be balanced with demand and failure headroom.

*References:* P1 · Documentation-based · [horizontal pod autoscale](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/) · [handling overload](https://sre.google/sre-book/handling-overload/)

<a name="av507"></a>
### 9. Can a large queue fix sustained overload?

**Interview answer**

No. If arrivals remain faster than processing, the queue continues growing until it fills or delay becomes unacceptable. A bounded queue can absorb temporary bursts. I’d compare arrival and drain rates and oldest-item age, then increase actual processing capacity only where the downstream can support it or apply approved admission control.

**Follow-up — If arrival = processing, will an existing backlog drain?**

No; processing must exceed arrival or intake must fall.

*References:* P1 · Documentation-based · [handling overload](https://sre.google/sre-book/handling-overload/) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)

<a name="topic-2"></a>
## 2. Health, latency and cascading failures

**Scenarios**

<a name="av403"></a>
### 10. A readiness check marks every pod unready after a shared DB outage. What next?

**Situation and task**

Check whether all traffic requires DB and actual health behavior.

**Action**

Restore dependency where possible; review whether readiness check unintentionally removed healthy parts of service. Apply approved scoped degradation if supported.

**Result to verify**

Essential requests work, unaffected functions recovered, probes represent readiness accurately.

**Rollback boundary**

Revert faulty probe configuration only if service can safely accept traffic; never falsely mark broken functionality healthy.

**Follow-up — Should you disable all health checks?**

No; use meaningful checks aligned with actual service behavior.

**Prevent recurrence**

Separate liveness/readiness and test dependency failure.

[Commands and interpretation](../cheatsheets/sre-availability.md#case-av403)

*References:* P0 · Original scenario · [configure liveness readiness startup probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)

<a name="av405"></a>
### 11. A downstream service times out and retries multiply traffic. What next?

**Situation and task**

Confirm downstream errors, latency, retry rate and user impact.

**Action**

Use approved bounded retry policy/backoff, limit nonessential calls, activate existing circuit breaker or fallback. Restore dependency with its owner.

**Result to verify**

Retry rate and dependency load return to normal, successful operations recover.

**Rollback boundary**

Undo configuration change if it raises errors or hides essential failures.

**Follow-up — Should all callers retry at every layer?**

No. Multiplication across layers can overload the dependency.

**Prevent recurrence**

Test retry budget and jitter under dependency failure.

[Commands and interpretation](../cheatsheets/sre-availability.md#case-av405)

*References:* P0 · Original scenario · [timeouts retries and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/) · [circuit breaker](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker)

<a name="av408"></a>
### 12. A service is reachable but p99 latency is very high. What next?

**Situation and task**

Confirm user impact by endpoint, region and request type.

**Action**

Trace slow operations; compare saturation, dependency latency and queue wait. Reduce unnecessary load or mitigate known bottleneck.

**Result to verify**

p99 and success rate return to target across affected operations.

**Rollback boundary**

Revert recent harmful change if evidence supports it.

**Follow-up — Does average latency describe this incident?**

Not sufficiently; tail latency exposes slow subset.

**Prevent recurrence**

Latency-budget monitoring and representative load tests.

[Commands and interpretation](../cheatsheets/sre-availability.md#case-av408)

*References:* P0 · Original scenario · [service level objectives](https://sre.google/sre-book/service-level-objectives/) · [handling overload](https://sre.google/sre-book/handling-overload/) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)

**Tricky questions**

<a name="av503"></a>
### 13. Will increasing timeouts always make a service more reliable?

**Interview answer**

No. Long timeouts can hold resources while a dependency is stalled and create more queued requests. I’d set deadlines from measured behavior and user needs, then ensure downstream budgets and retries fit within the total. Longer timeouts may help genuinely slow but successful work; they do not resolve a saturated or failed dependency.

**Follow-up — Should you shorten every timeout indiscriminately?**

No. Use evidence and account for valid slow operations.

*References:* P1 · Documentation-based · [timeouts retries and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)

<a name="av504"></a>
### 14. Is a green health check proof that users are unaffected?

**Interview answer**

No. A health endpoint can pass while user-facing routes fail from permissions, dependencies or data problems. I’d compare synthetic user operations, request success and latency with target health. Health checks guide routing and lifecycle decisions; an end-to-end measurement is needed to assess actual availability.

**Follow-up — What would you change if check is too shallow?**

Review the intended routing decision and design a meaningful safe readiness signal.

*References:* P1 · Documentation-based · [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [configure liveness readiness startup probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/) · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

<a name="av505"></a>
### 15. Can retries turn a failed operation into duplicate side effects?

**Interview answer**

Yes. The server may perform an operation and lose the response, leaving the caller uncertain. Retrying a write without an idempotency strategy can create duplicate orders or updates. I’d verify operation semantics and use safe retry limits and documented idempotency keys where supported. A timeout does not prove the operation never happened.

**Follow-up — Are all GET calls necessarily safe to retry?**

They should be safe by protocol semantics, but verify actual behavior and limits.

*References:* P1 · Documentation-based · [timeouts retries and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)

<a name="av506"></a>
### 16. Is a circuit breaker the same as rate limiting?

**Interview answer**

No. A breaker reacts to dependency failure by temporarily avoiding or limiting calls. A rate limiter controls how much work is admitted over time. They can complement one another, but each has different triggers and recovery behavior. I’d measure their decisions and user impact separately to ensure protection does not unnecessarily deny healthy service.

**Follow-up — Does a breaker prevent all traffic spikes?**

No. Traffic admission may need separate limits.

*References:* P1 · Documentation-based · [circuit breaker](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker) · [handling overload](https://sre.google/sre-book/handling-overload/)

<a name="av508"></a>
### 17. Does 99.9% monthly availability always mean the same downtime?

**Interview answer**

No. The equivalent unavailable time depends on the window and how availability is measured. For a 30-day time-based window, 0.1% corresponds to 43.2 minutes. A request-based target instead allows a fraction of valid events to be bad, so there is no fixed minute conversion. I’d state the measurement definition before interpreting the target.

**Follow-up — What about planned maintenance?**

Apply the agreed SLI/SLO policy; do not silently exclude it.

*References:* P1 · Documentation-based · [service level objectives](https://sre.google/sre-book/service-level-objectives/)

## Labs

### Offline availability math and failure rehearsal
Run from the repository root:

```bash
python3 tools/check_availability_capacity.py
```

 These synthetic fixed-throughput and steady-rate models illustrate the calculations only; they do not prove actual system behavior. No load generation or infrastructure changes.

```text
PASS one-zone-loss capacity 400 rps; below 500 rps demand
PASS three layers with three attempts each: 27 worst-case downstream attempts
PASS ideal backlog drain 12 seconds
PASS time-based 30-day 99.9% unavailable budget 43.2 min
PASS request-based success 99% for 9900/10000
```

Try uneven placement, arrival greater than processing, or a larger downstream retry budget. Acceptance: explain why capacity can be insufficient, backlog cannot drain, or retries amplify load; distinguish event and time-based measures.

[Home](../README.md) · [Concepts](sre-availability.md) · [Scenarios and tricky](sre-availability-scenarios-and-tricky.md) · [Debug](../cheatsheets/sre-availability.md)
