# Container internals · 14 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/docker-internals.md) · [Concepts](docker-internals.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. CPU, memory, PID and I/O evidence](#topic-1) · 8 questions · [Scenarios](#di401) / [Tricky questions](#di501)
- [2. Namespaces, shutdown and permissions](#topic-2) · 6 questions · [Scenarios](#di404) / [Tricky questions](#di503)

<a name="topic-1"></a>
## 1. CPU, memory, PID and I/O evidence

**Scenarios**

<a name="di401"></a>
### 1. Latency spikes every time workers scale. What next?

**Situation and task**

Compare equal-demand request latency, throughput and worker count before and after scaling.

**Action**

Check quota and cpu.stat throttling deltas at the workload and parent groups while also inspecting dependency queues. If concurrency consumes the budget without increasing throughput, cap it in a controlled canary. Avoid increasing replica count blindly when a shared limit is binding.

**Result to verify**

Compare throughput, throttling deltas and p95/p99 latency for comparable request load; load-test the effective budget.

**Rollback boundary**

Restore old worker count if queue age rises or tail latency remains unchanged.

**Follow-up — Can worker scaling worsen latency when host CPU is low?**

Yes; a cgroup or parent quota can throttle the workload.

**Prevent recurrence**

Track concurrency, CPU constraints and dependency queues when resizing.

[Commands and interpretation](../cheatsheets/docker-internals.md#case-di401)

*References:* P0 · Original scenario · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [sched bwc](https://docs.kernel.org/scheduler/sched-bwc.html) · [psi](https://docs.kernel.org/accounting/psi.html)

<a name="di402"></a>
### 2. A container exits 137 but monitoring reports modest memory use. What next?

**Situation and task**

Identify exact termination time, process and runtime termination status before changing memory.

**Action**

Inspect runtime termination reason, cgroup memory.events from the correct scope and authorized host events. Sampling may miss a short allocation spike; SIGKILL can also come from a manual kill or timeout. If OOM is established, investigate working set and spikes and adjust the application's demand or reviewed limit.

**Result to verify**

The workload completes its expected operation without additional OOM kills and memory trends stay within budget.

**Rollback boundary**

Restore previous tested configuration if a change fails to reduce kills or creates host resource risk.

**Follow-up — Is exit code enough to raise memory?**

No; confirm kill cause and understand actual demand.

**Prevent recurrence**

Capture OOM events and rapid allocation spikes alongside sampled usage.

[Commands and interpretation](../cheatsheets/docker-internals.md#case-di402)

*References:* P0 · Original scenario · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [runmetrics](https://docs.docker.com/engine/containers/runmetrics/) · [signal.7](https://man7.org/linux/man-pages/man7/signal.7.html)

<a name="di403"></a>
### 3. A service cannot create threads despite free CPU and memory. How do you diagnose?

**Situation and task**

Record the create-thread failure and identify the affected cgroup and service.

**Action**

Read pids.current, pids.max and pids.events at the applicable group/parents. Compare expected thread counts and look for runaway process growth or zombies. Distinguish resource limits from other causes of EAGAIN; change limits only after a bounded review.

**Result to verify**

Thread creation succeeds at expected scale without PID events rising or process count growing without bound.

**Rollback boundary**

Restore previous pool size if a concurrency change increases errors or pressure.

**Follow-up — Can a namespace PID difference explain task limits?**

Different PID views do not change the cgroup controller's accounting scope.

**Prevent recurrence**

Monitor task counts and enforce sensible worker limits.

[Commands and interpretation](../cheatsheets/docker-internals.md#case-di403)

*References:* P0 · Original scenario · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)

<a name="di406"></a>
### 4. Container disk writes are slow even though the filesystem has free space. What would you investigate?

**Situation and task**

Scope latency to writes and identify writable-layer versus mounted storage.

**Action**

Compare device-level latency and group I/O metrics plus application write patterns. Inspect whether copy-up or excessive small synchronous writes contribute, and check underlying storage contention. Test a suitable volume for persistent data with a bounded representative workload before migration.

**Result to verify**

Candidate storage meets latency/throughput targets and data survives expected restart.

**Rollback boundary**

Restore previous storage path if integrity or latency regresses; avoid deleting image layers or user data.

**Follow-up — Does df output identify I/O latency?**

No; it reports capacity rather than performance.

**Prevent recurrence**

Choose explicit persistent storage and watch I/O pressure and write latency.

[Commands and interpretation](../cheatsheets/docker-internals.md#case-di406)

*References:* P0 · Original scenario · [overlayfs](https://docs.kernel.org/filesystems/overlayfs.html) · [overlayfs driver](https://docs.docker.com/engine/storage/drivers/overlayfs-driver/) · [psi](https://docs.kernel.org/accounting/psi.html) · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)

<a name="di408"></a>
### 5. A container reports little memory but its parent workload group is under pressure. What next?

**Situation and task**

Identify the correct child group and its parent hierarchy and compare time windows.

**Action**

Inspect memory.current, memory.high, memory.max and relevant events for child and ancestors, plus memory.stat and pressure. Determine whether multiple workloads share a parent boundary, memory cache is involved, or actual app growth exists. Test a narrowly scoped workload or sizing correction.

**Result to verify**

Memory pressure and relevant events stabilize while request latency and sibling services remain healthy.

**Rollback boundary**

Restore original resource allocations if pressure shifts to other services or error rate rises.

**Follow-up — Does Docker stats memory display exactly equal raw memory.current?**

Not necessarily; CLI may adjust for cache and metrics differ by cgroup version.

**Prevent recurrence**

Monitor effective hierarchical budgets and per-workload memory composition.

[Commands and interpretation](../cheatsheets/docker-internals.md#case-di408)

*References:* P0 · Original scenario · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [psi](https://docs.kernel.org/accounting/psi.html)

**Tricky questions**

<a name="di501"></a>
### 6. Does a CPU share guarantee a fixed number of cores?

**Interview answer**

No. CPU shares or weights define relative preference among competing tasks or groups. They do not reserve a fixed number of cores and may have little effect when CPU is otherwise idle. A quota defines how much CPU time can be used in a period, while a cpuset limits where tasks can run. I inspect effective constraints and contention before diagnosing a CPU issue.

**Follow-up — Can two groups share an idle core despite different weights?**

Yes; weighting matters during competition.

*References:* P1 · Documentation-based · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [resource_constraints](https://docs.docker.com/engine/containers/resource_constraints/)

<a name="di502"></a>
### 7. Is every exit code 137 an OOM kill?

**Interview answer**

No. 137 usually represents a process terminated by SIGKILL, but a human, runtime shutdown or another supervisor can send the same signal. I check runtime termination details, memory.events delta and relevant logs at the incident time. Changing memory based on exit code alone can hide the real cause and increase unnecessary capacity allocation.

**Follow-up — What if runtime says OOMKilled is true?**

That is strong runtime evidence; still correlate scope and timing with the workload.

*References:* P1 · Documentation-based · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [signal.7](https://man7.org/linux/man-pages/man7/signal.7.html)

<a name="di504"></a>
### 8. Does free RAM on the host prove a container cannot OOM?

**Interview answer**

No. A memory-limited cgroup or parent can hit its own boundary even when the host has available RAM. The kernel may reclaim memory or kill an allocating task in the relevant group depending on configuration and state. I compare the actual group limit, accounted memory and local or hierarchical OOM events.

**Follow-up — Can a parent's memory boundary affect a child?**

Yes; inspect the hierarchy, not only child memory.max.

*References:* P1 · Documentation-based · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)

<a name="topic-2"></a>
## 2. Namespaces, shutdown and permissions

**Scenarios**

<a name="di404"></a>
### 9. A container ignores graceful shutdown and is force-killed. What do you inspect?

**Situation and task**

Identify requested stop signal, timeout, main process and application shutdown contract.

**Action**

Inspect PID 1 command and process tree. Determine if a shell wrapper swallows signals, whether the app installs a suitable handler and whether child processes are reaped. Validate a minimal init or exec-form startup fix in a disposable container and test draining work before exit.

**Result to verify**

A controlled stop forwards the intended signal and finishes within grace time without lost in-progress work.

**Rollback boundary**

Restore previous startup behavior if the correction disrupts normal startup; keep rollout halted until shutdown is safe.

**Follow-up — Will simply increasing the stop timeout fix a missing signal handler?**

No; it only extends the waiting period.

**Prevent recurrence**

Test termination during deployments and avoid wrappers that swallow signals.

[Commands and interpretation](../cheatsheets/docker-internals.md#case-di404)

*References:* P0 · Original scenario · [pid_namespaces.7](https://man7.org/linux/man-pages/man7/pid_namespaces.7.html) · [multi service_container](https://docs.docker.com/engine/containers/multi-service_container/) · [signal.7](https://man7.org/linux/man-pages/man7/signal.7.html)

<a name="di405"></a>
### 10. A container cannot see a file available on its host. What next?

**Situation and task**

Check the exact host and container path and expected mount source.

**Action**

Inspect host/container mount namespaces and mount metadata, container runtime mounts, permissions and whether a bind mount shadows image content. Confirm effective file identity from the app view using allowed read probes. Correct path or mount configuration in a disposable test first.

**Result to verify**

The app can read only the intended file, correct mount is visible and unrelated data remains inaccessible.

**Rollback boundary**

Restore old mount configuration if the change exposes unintended data or breaks access.

**Follow-up — Can a host ls prove the app sees the same file?**

No; namespace and mount context determine what that path resolves to.

**Prevent recurrence**

Explicit mount paths, ownership and startup validation.

[Commands and interpretation](../cheatsheets/docker-internals.md#case-di405)

*References:* P0 · Original scenario · [mount_namespaces.7](https://man7.org/linux/man-pages/man7/mount_namespaces.7.html) · [overlayfs](https://docs.kernel.org/filesystems/overlayfs.html) · [resource_constraints](https://docs.docker.com/engine/containers/resource_constraints/)

<a name="di407"></a>
### 11. A syscall works on a host but fails inside a container. How do you respond?

**Situation and task**

Record failing operation, error and container security settings; do not disable isolation.

**Action**

Compare capabilities, seccomp policy, user mapping and any applicable security module. Check service documentation for the minimum required permission and validate a scoped change in an isolated test. Do not switch the workload to privileged mode as a general fix.

**Result to verify**

The required operation succeeds while representative forbidden operations remain blocked.

**Rollback boundary**

Revert added privilege if it enables unintended operations or does not fix the exact failure.

**Follow-up — Does EPERM prove seccomp blocked the call?**

No; multiple access controls can produce permission errors.

**Prevent recurrence**

Document minimum capabilities and security profile and test negative cases.

[Commands and interpretation](../cheatsheets/docker-internals.md#case-di407)

*References:* P0 · Original scenario · [capabilities.7](https://man7.org/linux/man-pages/man7/capabilities.7.html) · [seccomp](https://docs.docker.com/engine/security/seccomp/) · [user_namespaces.7](https://man7.org/linux/man-pages/man7/user_namespaces.7.html)

**Tricky questions**

<a name="di503"></a>
### 12. Does root inside a container always mean host root?

**Interview answer**

No. User namespaces can map namespace root to an unprivileged host identity. Without such mapping a conventional rootful container may run host UID 0 with restricted capabilities and other controls. I verify actual UID mappings, capabilities, mounts and daemon access rather than making a blanket statement about privilege. Running as non-root is useful but not the only security measure.

**Follow-up — Can a non-root process have extra capability?**

Yes; effective capabilities and non-root UID are separate dimensions.

*References:* P1 · Documentation-based · [user_namespaces.7](https://man7.org/linux/man-pages/man7/user_namespaces.7.html) · [rootless](https://docs.docker.com/engine/security/rootless/)

<a name="di505"></a>
### 13. Does a separate mount namespace make every container filesystem write persistent?

**Interview answer**

No. Namespace isolation describes which mounts are visible, not their persistence. Writing to a container's writable layer can be lost when the container is removed, while an explicit volume or bind mount has different lifecycle behavior. I choose storage according to data lifetime and verify mount destination and recovery plan before any cleanup.

**Follow-up — Do lower image layers change when writes reach upper layers?**

No; OverlayFS generally handles changes in the writable upper layer.

*References:* P1 · Documentation-based · [mount_namespaces.7](https://man7.org/linux/man-pages/man7/mount_namespaces.7.html) · [overlayfs driver](https://docs.docker.com/engine/storage/drivers/overlayfs-driver/)

<a name="di506"></a>
### 14. Can seccomp replace removing dangerous capabilities?

**Interview answer**

No. Seccomp filters syscall access, while capabilities control authority for privileged operations. A syscall allowed by seccomp can still require a capability, and removing a capability does not block every potentially risky syscall. I combine least privilege, non-root identity, appropriate syscall filtering and other runtime protections based on workload needs.

**Follow-up — Does privileged mode make a useful default debug step?**

No; it widens the trust boundary and can hide the actual missing permission.

*References:* P1 · Documentation-based · [seccomp](https://docs.docker.com/engine/security/seccomp/) · [capabilities.7](https://man7.org/linux/man-pages/man7/capabilities.7.html)

## Labs

These local exercises do not create memory pressure or change cgroup limits.

### Lab 1. Interpret quota and pressure counters

```bash
python3 tools/check_container_internals.py
```

Compare synthetic cpu.max values and deltas in throttling or OOM counters. A reset or lower counter does not count as a negative event rate; treat it as missing comparison evidence. Verify that exit 137 without OOM evidence remains inconclusive. The exercise models selected arithmetic and decisions only.

### Lab 2. Observe the current process view

With a permitted Linux lab, inspect the current process's `/proc/self/cgroup` and namespace links and determine whether a readable cgroup mount exists. The fixture only reads its own membership and checks for the controller directory. In this execution environment a unified entry existed but `/sys/fs/cgroup` was unavailable; workload limits and actual pressure could not be measured.

[Home](../README.md) · [Concepts](docker-internals.md) · [Scenarios and tricky](docker-internals-scenarios-and-tricky.md) · [Debug](../cheatsheets/docker-internals.md)
