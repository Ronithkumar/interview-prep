# Linux · Advanced

[Home](../README.md) · [Linux](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Intermediate](02-intermediate.md) · [Scenario-based →](04-scenario-based.md)

## Questions

- [L301 · How would you explain isolation and resource limits in containers?](#l301)
- [L302 · How can an application be CPU-starved on an idle machine?](#l302)
- [L303 · How would you use pressure stall information during an incident?](#l303)
- [L304 · Why use virtual memory even on a host with plenty of RAM?](#l304)
- [L305 · How do you distinguish I/O saturation from an application bottleneck?](#l305)

## L301

**How would you explain isolation and resource limits in containers?**

P1 · Documentation-based · [L14](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [L19](https://man7.org/linux/man-pages/man7/namespaces.7.html)

**Say it aloud**

Namespaces change what a process can see, such as a PID space, network stack or mount view. Control groups account for resources and can enforce limits. That distinction matters because a healthy host can still contain a throttled or memory-constrained service.

I’d check the process’s cgroup, then compare its counters against host metrics. A process might see a different list of interfaces while still competing for the same CPUs.

**Follow-up — Does a namespace reserve CPU?**

No. CPU distribution and quotas are controlled separately.

[Questions ↑](#questions)

## L302

**How can an application be CPU-starved on an idle machine?**

P1 · Documentation-based · [L14](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [L15](https://docs.kernel.org/accounting/psi.html)

**Say it aloud**

A cgroup can consume its CPU budget before the scheduling period ends. It then waits even if the machine has spare cores. On cgroup v2 I’d compare `cpu.max` and two samples of `cpu.stat`. Increasing throttled periods during latency spikes supports that explanation.

I’d also check parent limits and runnable demand. A canary with an approved budget adjustment helps distinguish throttling from a slow dependency.

**Follow-up — Is one old throttling counter enough?**

No. Measure its change over the affected interval.

[Questions ↑](#questions)

## L303

**How would you use pressure stall information during an incident?**

P2 · Documentation-based · [L15](https://docs.kernel.org/accounting/psi.html) · [L18](https://man7.org/linux/man-pages/man1/iostat.1.html)

**Say it aloud**

Pressure stall information measures time lost waiting for resources. I use it to test whether high utilization is actually slowing useful work. For memory and I/O, some means at least one task stalled and full means all non-idle tasks in scope stalled together. I compare trends at the relevant scope.

If I/O pressure rises with disk latency and application timeouts, I’d investigate the storage path. A busy device without stalls might be serving requests well.

**Follow-up — What do avg10 and avg60 describe?**

Smoothed percentages across different time horizons. The total field accumulates stall time in microseconds.

[Questions ↑](#questions)

## L304

**Why use virtual memory even on a host with plenty of RAM?**

P1 · Reported question, adapted · [L25](https://docs.kernel.org/admin-guide/mm/concepts.html) · [L2](https://man7.org/linux/man-pages/man5/proc_meminfo.5.html) · [E6](../research/INTERVIEW-EXPERIENCES.md#e6)

**Say it aloud**

Virtual memory gives each process its own view of addresses and lets the kernel control access to physical pages. That supports isolation, sharing of mapped files and demand paging. An application can reserve address space without touching every page immediately.

That’s why I wouldn’t call a large virtual size a leak. I’d compare resident memory, shared mappings and growth under comparable traffic before drawing a conclusion.

**Follow-up — Can I simply total process RSS?**

Shared pages can be counted repeatedly. Proportional accounting can give a better estimate.

[Questions ↑](#questions)

## L305

**How do you distinguish I/O saturation from an application bottleneck?**

P2 · Documentation-based · [L18](https://man7.org/linux/man-pages/man1/iostat.1.html) · [L15](https://docs.kernel.org/accounting/psi.html) · [L4](https://www.man7.org/linux/man-pages/man8/vmstat.8.html)

**Say it aloud**

I look for evidence across layers. I’d line up application latency, blocked tasks, I/O pressure and device latency over the same interval. In iostat, await includes queue and service time. I’d compare it with the device’s normal workload and queue depth.

If the service stalls but device metrics stay healthy, I’d check a network filesystem or a lock. The busy-time percentage alone is especially misleading on parallel storage.

**Follow-up — Why skip the first report?**

Many sampling tools start with a since-boot summary unless explicitly told otherwise.

[Questions ↑](#questions)

---

[Home](../README.md) · [Linux](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Intermediate](02-intermediate.md) · [Scenario-based →](04-scenario-based.md)
