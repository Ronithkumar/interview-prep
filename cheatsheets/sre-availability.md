# Availability and scalability · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/sre-availability.md) · [Scenarios](../interview-questions/sre-availability-scenarios-and-tricky.md) · [Safety guide](README.md)

Use approved monitoring and deployment records only; real load tests, failover, chaos experiments, scaling changes or capacity reductions can affect other services and require separate authorization. Synthetic fixtures do not change workloads.

## Find the symptom

- [Traffic spikes while scaling is delayed. What next?](#case-av401)
- [A zone fails and remaining targets become overloaded. What would you do?](#case-av402)
- [A readiness check marks every pod unready after a shared DB outage. What next?](#case-av403)
- [The autoscaler adds replicas but throughput stays flat. Why?](#case-av404)
- [A downstream service times out and retries multiply traffic. What next?](#case-av405)
- [Users experience errors during rolling deployment. What next?](#case-av406)
- [Queue backlog increases although incoming requests are stable. What do you check?](#case-av407)
- [A service is reachable but p99 latency is very high. What next?](#case-av408)
- [Planned node maintenance leaves too few ready replicas. What next?](#case-av409)

## Case AV401

[AV401 · Traffic spikes while scaling is delayed. What next?](../interview-questions/sre-availability-scenarios-and-tricky.md#av401)

**Scope** — Check desired versus ready capacity, launch activity, request errors and dependency saturation.

**R/P · Evidence and commands** — Read scaling events, pending/ready counts, queue age and dependency waits.

**Interpret** — Desired capacity rising without ready targets indicates provisioning/readiness delay.

**Mitigate · C** — I’d check desired versus ready capacity, launch failures and dependency queues. I’d use proven spare capacity and throttle lower-priority work before increasing pressure.

**Rollback** — Undo scaling-policy change and limit demand if database waits or errors worsen.

**Verify** — Verify successful throughput, tail latency and backlog recovery.

**Prevent** — Include warm-up time and quotas in rehearsals; prewarm predictable peaks.

[health checks overview](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-checks-overview.html) · [handling overload](https://sre.google/sre-book/handling-overload/) · [horizontal pod autoscale](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/)

## Case AV402

[AV402 · A zone fails and remaining targets become overloaded. What would you do?](../interview-questions/sre-availability-scenarios-and-tricky.md#av402)

**Scope** — Identify affected domain and user impact; confirm remaining capacity.

**R/P · Evidence and commands** — Compare per-zone target health, request rate, error, saturation.

**Interpret** — Healthy but saturated surviving targets explain continuing errors.

**Mitigate · C** — Use approved routing to healthy capacity, reduce nonessential demand and address bottleneck. Avoid concentrating traffic beyond proven capability.

**Rollback** — Reverse a harmful routing change; keep fallback to eligible healthy capacity.

**Verify** — Success rate and latency recover, overload no longer growing.

**Prevent** — Reserve failure-domain headroom and test representative failover.

[topology spread constraints](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/) · [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [handling overload](https://sre.google/sre-book/handling-overload/)

## Case AV403

[AV403 · A readiness check marks every pod unready after a shared DB outage. What next?](../interview-questions/sre-availability-scenarios-and-tricky.md#av403)

**Scope** — Check whether all traffic requires DB and actual health behavior.

**P · Approved cluster and namespace only**

```bash
kubectl get pods -n "${APPROVED_NS:?set namespace}" -o wide
```

Compare authorized Pod events, endpoint health and database availability.

**Interpret** — Synchronized readiness loss indicates common dependency or probe change.

**Mitigate · C** — Restore dependency where possible; review whether readiness check unintentionally removed healthy parts of service. Apply approved scoped degradation if supported.

**Rollback** — Revert faulty probe configuration only if service can safely accept traffic; never falsely mark broken functionality healthy.

**Verify** — Essential requests work, unaffected functions recovered, probes represent readiness accurately.

**Prevent** — Separate liveness/readiness and test dependency failure.

[configure liveness readiness startup probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)

## Case AV404

[AV404 · The autoscaler adds replicas but throughput stays flat. Why?](../interview-questions/sre-availability-scenarios-and-tricky.md#av404)

**Scope** — Compare actual ready instances, request rate, successful throughput and dependency utilization.

**R/P · Evidence and commands** — Read HPA/ASG activity, ready target count, DB waits and successful request rate.

**Interpret** — High ready count and flat success indicates likely non-replica bottleneck.

**Mitigate · C** — Check backend database/queue/connections, per-instance capacity and traffic distribution. Bound concurrency and fix measured bottleneck.

**Rollback** — Revert scaling changes that worsen dependency contention.

**Verify** — Useful throughput increases without more errors or waiting.

**Prevent** — Validate scaling metrics against end-to-end throughput.

[horizontal pod autoscale](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/) · [handling overload](https://sre.google/sre-book/handling-overload/) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)

## Case AV405

[AV405 · A downstream service times out and retries multiply traffic. What next?](../interview-questions/sre-availability-scenarios-and-tricky.md#av405)

**Scope** — Confirm downstream errors, latency, retry rate and user impact.

**R/P · Evidence and commands** — Compare original request count, downstream attempts, timeout and queue metrics.

**Interpret** — Attempts increasing faster than original demand indicate retry amplification.

**Mitigate · C** — Use approved bounded retry policy/backoff, limit nonessential calls, activate existing circuit breaker or fallback. Restore dependency with its owner.

**Rollback** — Undo configuration change if it raises errors or hides essential failures.

**Verify** — Retry rate and dependency load return to normal, successful operations recover.

**Prevent** — Test retry budget and jitter under dependency failure.

[timeouts retries and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/) · [circuit breaker](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker)

## Case AV406

[AV406 · Users experience errors during rolling deployment. What next?](../interview-questions/sre-availability-scenarios-and-tricky.md#av406)

**Scope** — Correlate errors with revision, traffic routing and readiness.

**P · Approved deployment status**

```bash
kubectl rollout status deployment/"${APPROVED_DEPLOYMENT:?set deployment}" -n "${APPROVED_NS:?set namespace}" --timeout=10s
kubectl describe deployment "${APPROVED_DEPLOYMENT}" -n "${APPROVED_NS}"
```

Compare per-revision traffic and error metrics with scoped diagnostic evidence.

**Interpret** — Errors tied to revision suggest application/compatibility; termination-linked errors suggest draining.

**Mitigate · C** — Pause further rollout where supported, inspect health checks, draining and schema compatibility, recover prior compatible revision if needed.

**Rollback** — Restore known-good compatible revision after review; avoid destructive schema rollback.

**Verify** — Healthy readiness, normal error and latency, successful representative operations.

**Prevent** — Canary release, compatibility tests, capacity and drain verification.

[deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [configure liveness readiness startup probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)

## Case AV407

[AV407 · Queue backlog increases although incoming requests are stable. What do you check?](../interview-questions/sre-availability-scenarios-and-tricky.md#av407)

**Scope** — Check queue age, arrival rate, processing rate and consumer health.

**R/P · Evidence and commands** — Compare oldest message age, publish/consume throughput and failure metrics.

**Interpret** — Consumption slower than arrival leads to growth; repeated retries may distort rates.

**Mitigate · C** — Identify slow or failing consumers, downstream dependency and retry behavior. Restore processing capacity or shed approved low-priority work.

**Rollback** — Undo worker scaling if DB or other dependency worsens.

**Verify** — Processing exceeds incoming rate long enough to drain backlog within target.

**Prevent** — Alert on age and service rate, not just queue size.

[handling overload](https://sre.google/sre-book/handling-overload/) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)

## Case AV408

[AV408 · A service is reachable but p99 latency is very high. What next?](../interview-questions/sre-availability-scenarios-and-tricky.md#av408)

**Scope** — Confirm user impact by endpoint, region and request type.

**R/P · Evidence and commands** — Compare p50/p95/p99, error and throughput by service and dependency.

**Interpret** — High tail with normal average suggests a subset of slow requests.

**Mitigate · C** — Trace slow operations; compare saturation, dependency latency and queue wait. Reduce unnecessary load or mitigate known bottleneck.

**Rollback** — Revert recent harmful change if evidence supports it.

**Verify** — p99 and success rate return to target across affected operations.

**Prevent** — Latency-budget monitoring and representative load tests.

[service level objectives](https://sre.google/sre-book/service-level-objectives/) · [handling overload](https://sre.google/sre-book/handling-overload/) · [addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/)

## Case AV409

[AV409 · Planned node maintenance leaves too few ready replicas. What next?](../interview-questions/sre-availability-scenarios-and-tricky.md#av409)

**Scope** — Confirm work planned, remaining capacity, placement and workload constraints.

**R/P · Evidence and commands** — Review pod placement, readiness, pending events and application metrics.

**Interpret** — Pending replacement pods indicate capacity, scheduling or startup issues.

**Mitigate · C** — Pause further maintenance, restore eligible healthy capacity and review scheduling or readiness issue before proceeding.

**Rollback** — Reverse only safe approved maintenance steps; do not evict more workloads to force progress.

**Verify** — Required ready replicas across domains and normal user operation.

**Prevent** — Maintenance capacity checks, disruption controls and test procedures.

[topology spread constraints](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/) · [deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [configure liveness readiness startup probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)
