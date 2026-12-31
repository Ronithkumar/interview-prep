# Container internals · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/docker-internals.md) · [Scenarios](../interview-questions/docker-internals-scenarios-and-tricky.md) · [Safety guide](README.md)

Use a trusted authorized host or disposable local workload. Resolve actual process and cgroup paths before reading counters; never write cgroup limits, enter unfamiliar namespaces, enable privileged mode or deliberately exhaust host resources just to diagnose a problem.

## Find the symptom

- [Latency spikes every time workers scale. What next?](#case-di401)
- [A container exits 137 but monitoring reports modest memory use. What next?](#case-di402)
- [A service cannot create threads despite free CPU and memory. How do you diagnose?](#case-di403)
- [A container ignores graceful shutdown and is force-killed. What do you inspect?](#case-di404)
- [A container cannot see a file available on its host. What next?](#case-di405)
- [Container disk writes are slow even though the filesystem has free space. What would you investigate?](#case-di406)
- [A syscall works on a host but fails inside a container. How do you respond?](#case-di407)
- [A container reports little memory but its parent workload group is under pressure. What next?](#case-di408)

## Case DI401

[DI401 · Latency spikes every time workers scale. What next?](../interview-questions/docker-internals-scenarios-and-tricky.md#di401)

**Scope** — Compare equal-demand request latency, throughput and worker count before and after scaling.

**R/P · Evidence and commands** — Exact cgroup path and parent limits; cpu.max, cpu.stat sampled twice; application latency and throughput.

**Interpret** — Increased throttle delta with flat throughput supports quota contention; high dependency queue with no throttling points elsewhere.

**Mitigate · C** — Check quota and cpu.stat throttling deltas at the workload and parent groups while also inspecting dependency queues. If concurrency consumes the budget without increasing throughput, cap it in a controlled canary. Avoid increasing replica count blindly when a shared limit is binding.

**Rollback** — Restore old worker count if queue age rises or tail latency remains unchanged.

**Verify** — Compare throughput, throttling deltas and p95/p99 latency for comparable request load; load-test the effective budget.

**Prevent** — Track concurrency, CPU constraints and dependency queues when resizing.

[cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [sched bwc](https://docs.kernel.org/scheduler/sched-bwc.html) · [psi](https://docs.kernel.org/accounting/psi.html)

## Case DI402

[DI402 · A container exits 137 but monitoring reports modest memory use. What next?](../interview-questions/docker-internals-scenarios-and-tricky.md#di402)

**Scope** — Identify exact termination time, process and runtime termination status before changing memory.

**R/P · Evidence and commands** — Runtime termination record; cgroup memory.events, memory.current and memory.max; authorized timestamped kernel events.

**Interpret** — Exit 137 is a clue, not proof of an OOM kill.

**Mitigate · C** — Inspect runtime termination reason, cgroup memory.events from the correct scope and authorized host events. Sampling may miss a short allocation spike; SIGKILL can also come from a manual kill or timeout. If OOM is established, investigate working set and spikes and adjust the application's demand or reviewed limit.

**Rollback** — Restore previous tested configuration if a change fails to reduce kills or creates host resource risk.

**Verify** — The workload completes its expected operation without additional OOM kills and memory trends stay within budget.

**Prevent** — Capture OOM events and rapid allocation spikes alongside sampled usage.

[cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [runmetrics](https://docs.docker.com/engine/containers/runmetrics/) · [signal.7](https://man7.org/linux/man-pages/man7/signal.7.html)

## Case DI403

[DI403 · A service cannot create threads despite free CPU and memory. How do you diagnose?](../interview-questions/docker-internals-scenarios-and-tricky.md#di403)

**Scope** — Record the create-thread failure and identify the affected cgroup and service.

**R/P · Evidence and commands** — Read pids.current, pids.max, pids.events and process/thread inventory in the correct namespace.

**Interpret** — A PID event increment during failures supports a controller limit; other EAGAIN conditions still exist.

**Mitigate · C** — Read pids.current, pids.max and pids.events at the applicable group/parents. Compare expected thread counts and look for runaway process growth or zombies. Distinguish resource limits from other causes of EAGAIN; change limits only after a bounded review.

**Rollback** — Restore previous pool size if a concurrency change increases errors or pressure.

**Verify** — Thread creation succeeds at expected scale without PID events rising or process count growing without bound.

**Prevent** — Monitor task counts and enforce sensible worker limits.

[cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)

## Case DI404

[DI404 · A container ignores graceful shutdown and is force-killed. What do you inspect?](../interview-questions/docker-internals-scenarios-and-tricky.md#di404)

**Scope** — Identify requested stop signal, timeout, main process and application shutdown contract.

**R/P · Evidence and commands** — Inspect runtime entrypoint, stop signal, process tree and timestamps of shutdown logs.

**Interpret** — No termination log may indicate signal forwarding; logs showing ongoing work may point to insufficient grace time.

**Mitigate · C** — Inspect PID 1 command and process tree. Determine if a shell wrapper swallows signals, whether the app installs a suitable handler and whether child processes are reaped. Validate a minimal init or exec-form startup fix in a disposable container and test draining work before exit.

**Rollback** — Restore previous startup behavior if the correction disrupts normal startup; keep rollout halted until shutdown is safe.

**Verify** — A controlled stop forwards the intended signal and finishes within grace time without lost in-progress work.

**Prevent** — Test termination during deployments and avoid wrappers that swallow signals.

[pid_namespaces.7](https://man7.org/linux/man-pages/man7/pid_namespaces.7.html) · [multi service_container](https://docs.docker.com/engine/containers/multi-service_container/) · [signal.7](https://man7.org/linux/man-pages/man7/signal.7.html)

## Case DI405

[DI405 · A container cannot see a file available on its host. What next?](../interview-questions/docker-internals-scenarios-and-tricky.md#di405)

**Scope** — Check the exact host and container path and expected mount source.

**R/P · Evidence and commands** — Compare approved runtime Mounts metadata, readlink /proc/PID/ns/mnt and /proc/PID/mountinfo; inspect intended path.

**Interpret** — A mount can hide existing image files at that destination; distinguish absence from permissions.

**Mitigate · C** — Inspect host/container mount namespaces and mount metadata, container runtime mounts, permissions and whether a bind mount shadows image content. Confirm effective file identity from the app view using allowed read probes. Correct path or mount configuration in a disposable test first.

**Rollback** — Restore old mount configuration if the change exposes unintended data or breaks access.

**Verify** — The app can read only the intended file, correct mount is visible and unrelated data remains inaccessible.

**Prevent** — Explicit mount paths, ownership and startup validation.

[mount_namespaces.7](https://man7.org/linux/man-pages/man7/mount_namespaces.7.html) · [overlayfs](https://docs.kernel.org/filesystems/overlayfs.html) · [resource_constraints](https://docs.docker.com/engine/containers/resource_constraints/)

## Case DI406

[DI406 · Container disk writes are slow even though the filesystem has free space. What would you investigate?](../interview-questions/docker-internals-scenarios-and-tricky.md#di406)

**Scope** — Scope latency to writes and identify writable-layer versus mounted storage.

**R/P · Evidence and commands** — Inspect io.stat, io.pressure and authorized device metrics. Identify container mount/storage driver.

**Interpret** — High I/O pressure and write latency with available space suggest bottleneck, not disk fullness.

**Mitigate · C** — Compare device-level latency and group I/O metrics plus application write patterns. Inspect whether copy-up or excessive small synchronous writes contribute, and check underlying storage contention. Test a suitable volume for persistent data with a bounded representative workload before migration.

**Rollback** — Restore previous storage path if integrity or latency regresses; avoid deleting image layers or user data.

**Verify** — Candidate storage meets latency/throughput targets and data survives expected restart.

**Prevent** — Choose explicit persistent storage and watch I/O pressure and write latency.

[overlayfs](https://docs.kernel.org/filesystems/overlayfs.html) · [overlayfs driver](https://docs.docker.com/engine/storage/drivers/overlayfs-driver/) · [psi](https://docs.kernel.org/accounting/psi.html) · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)

## Case DI407

[DI407 · A syscall works on a host but fails inside a container. How do you respond?](../interview-questions/docker-internals-scenarios-and-tricky.md#di407)

**Scope** — Record failing operation, error and container security settings; do not disable isolation.

**R/P · Evidence and commands** — Inspect sanitized syscall error and approved runtime capabilities, seccomp and user namespace information.

**Interpret** — Distinguish access policy from application path or device permissions.

**Mitigate · C** — Compare capabilities, seccomp policy, user mapping and any applicable security module. Check service documentation for the minimum required permission and validate a scoped change in an isolated test. Do not switch the workload to privileged mode as a general fix.

**Rollback** — Revert added privilege if it enables unintended operations or does not fix the exact failure.

**Verify** — The required operation succeeds while representative forbidden operations remain blocked.

**Prevent** — Document minimum capabilities and security profile and test negative cases.

[capabilities.7](https://man7.org/linux/man-pages/man7/capabilities.7.html) · [seccomp](https://docs.docker.com/engine/security/seccomp/) · [user_namespaces.7](https://man7.org/linux/man-pages/man7/user_namespaces.7.html)

## Case DI408

[DI408 · A container reports little memory but its parent workload group is under pressure. What next?](../interview-questions/docker-internals-scenarios-and-tricky.md#di408)

**Scope** — Identify the correct child group and its parent hierarchy and compare time windows.

**R/P · Evidence and commands** — Inspect trusted raw controller files and runtime display definition; sample child and parent together.

**Interpret** — Effective parent constraints and cache accounting can explain apparently inconsistent displays.

**Mitigate · C** — Inspect memory.current, memory.high, memory.max and relevant events for child and ancestors, plus memory.stat and pressure. Determine whether multiple workloads share a parent boundary, memory cache is involved, or actual app growth exists. Test a narrowly scoped workload or sizing correction.

**Rollback** — Restore original resource allocations if pressure shifts to other services or error rate rises.

**Verify** — Memory pressure and relevant events stabilize while request latency and sibling services remain healthy.

**Prevent** — Monitor effective hierarchical budgets and per-workload memory composition.

[cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [psi](https://docs.kernel.org/accounting/psi.html)
