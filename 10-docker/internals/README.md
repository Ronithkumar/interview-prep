# Container internals

[Home](../../README.md) · [Answer strategy](../../SPEAKING.md) · [Safety](../../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**What makes a container different from a VM?**

A Linux container runs processes sharing the host kernel, with namespaces separating views and cgroups accounting for resources. A VM generally has its own guest kernel. I choose according to workload compatibility and isolation needs.

## Intermediate

P1 · Decision follow-up

**How does a CPU limit differ from a memory limit?**

CPU quota can throttle work until budget returns. Memory pressure can trigger reclaim and, if that fails, an OOM kill. I’d look at different counters for each.

## Advanced

P2 · Trade-off follow-up

**Why can host dashboards miss the problem?**

A parent cgroup can constrain a child even when the host has spare resources. I’d compare the effective hierarchy and rate of throttling or kills.

## Scenario

P0 · Original practice incident

**Latency spikes every time workers scale. What next?**

I’d compare concurrency, quota and throttling deltas while checking dependency queues. I’d cap worker concurrency if it burns the budget without increasing throughput.

**Rollback** — I’d restore the old worker count if queue age rises or latency remains unchanged.

**Result I’d verify** — I’d compare throughput, throttle deltas and tail latency at equal demand. I’d load-test the budget before increasing replicas.

## Tricky

P1 · Challenge the assumption

**Does a CPU share guarantee a fixed number of cores?**

No. Relative weighting under contention differs from a hard quota or a CPU set.

## Debugging

**R** — `cat /proc/1234/cgroup` identifies the group. On v2 inspect cpu.max, cpu.stat and memory.events for that group and parents.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X12](https://docs.docker.com/engine/containers/resource_constraints/) · [L14](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [L19](https://man7.org/linux/man-pages/man7/namespaces.7.html)

- [Resource constraints | Docker Docs](https://docs.docker.com/engine/containers/resource_constraints/)
- [Control Group v2 — The Linux Kernel documentation](https://docs.kernel.org/admin-guide/cgroup-v2.html)
- [namespaces(7) - Linux manual page](https://man7.org/linux/man-pages/man7/namespaces.7.html)


---

[Docker](../../10-docker/README.md) · [Kubernetes](../../11-kubernetes/README.md)
