# Container internals · 23 interview questions

<!-- expanded-subject: docker-internals -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/docker-internals.md) · [Scenarios and tricky](docker-internals-scenarios-and-tricky.md)

Learn the Linux mechanisms behind containers rather than repeating Docker commands: what a process sees, how it receives resources, when it is throttled or killed, and how to distinguish isolation from security controls.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](docker-internals-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/docker-internals.md).
- [1. Namespaces and runtime isolation](#topic-1) · 9 questions · [Basic](#di101) / [Intermediate](#di210) / [Advanced](#di304)
- [2. Cgroups and resource control](#topic-2) · 11 questions · [Basic](#di103) / [Intermediate](#di201) / [Advanced](#di301)
- [3. Pressure and storage internals](#topic-3) · 3 questions · [Intermediate](#di208) / [Advanced](#di305)

<a name="topic-1"></a>
## 1. Namespaces and runtime isolation

**Basic**

<a name="basic"></a>
<a name="di101"></a>
### 1. What makes a container different from a VM?

**Interview answer**

A Linux container runs processes sharing the host kernel, with namespaces separating what they can see and cgroups accounting for or limiting resources. A VM generally has its own guest kernel, virtual hardware and operating system. I choose based on workload compatibility and isolation needs: an app can run efficiently in a container, while a distinct kernel or stronger isolation may require a VM. Containers are not a complete security boundary by themselves.

**Follow-up — Does Docker Desktop share the Windows kernel for Linux containers?**

Linux containers run using a Linux VM or equivalent Linux environment.

*References:* P0 · Documentation-based · [namespaces.7](https://man7.org/linux/man-pages/man7/namespaces.7.html) · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [resource_constraints](https://docs.docker.com/engine/containers/resource_constraints/)

<a name="di102"></a>
### 2. What are Linux namespaces and why are they important?

**Interview answer**

A namespace separates a process's view of a particular kernel resource. For example a PID namespace changes visible process IDs, a mount namespace separates the mounted filesystem view and a network namespace isolates interfaces and routing. Containers combine namespaces with other controls. I check which namespaces a process actually belongs to before interpreting a host-versus-container difference.

**Follow-up — Do namespaces impose CPU limits?**

No; cgroups handle resource control.

*References:* P0 · Documentation-based · [namespaces.7](https://man7.org/linux/man-pages/man7/namespaces.7.html)

<a name="di104"></a>
### 3. What is special about PID 1 in a container?

**Interview answer**

The first process in a PID namespace is its init process. It has special signal handling rules and may become responsible for reaping adopted child processes. A containerized service or its init wrapper should properly forward termination signals and clean up child exits. If it ignores shutdown, the runtime may eventually force-kill it after a timeout.

**Follow-up — What does Docker --init add?**

A minimal init process for signal forwarding and child reaping.

*References:* P0 · Documentation-based · [pid_namespaces.7](https://man7.org/linux/man-pages/man7/pid_namespaces.7.html) · [signal.7](https://man7.org/linux/man-pages/man7/signal.7.html) · [multi service_container](https://docs.docker.com/engine/containers/multi-service_container/)

<a name="di105"></a>
### 4. What does a mount namespace change?

**Interview answer**

A mount namespace gives processes their own view of filesystem mount points. Docker can present a root filesystem assembled from image layers and mount selected host paths or volumes into that view. The same pathname from the host and container might refer to different objects. During diagnosis I inspect the actual mount table and target rather than assuming a file visible on the host is visible to the app.

**Follow-up — Does it prevent all access to shared data?**

No; explicit bind mounts and other sharing can expose data.

*References:* P0 · Documentation-based · [mount_namespaces.7](https://man7.org/linux/man-pages/man7/mount_namespaces.7.html) · [overlayfs](https://docs.kernel.org/filesystems/overlayfs.html)

<a name="di106"></a>
### 5. What is isolated by a network namespace?

**Interview answer**

A network namespace holds its own network devices, routing tables, firewall state and sockets. Container bridge networking commonly connects a container's namespace through a virtual Ethernet pair to the host's network. I check connectivity from the affected namespace, not just the host. Host networking or special configurations can deliberately change the isolation model.

**Follow-up — Do host and container loopback always refer to the same place?**

No, unless networking is shared; loopback normally refers to its own namespace.

*References:* P0 · Documentation-based · [network_namespaces.7](https://man7.org/linux/man-pages/man7/network_namespaces.7.html)

<a name="di107"></a>
### 6. How does a user namespace help isolate container identities?

**Interview answer**

A user namespace maps user and group IDs between the namespace and its parent. A process may appear to be root inside its namespace without having the same authority as root in the initial host namespace. Rootless runtimes use this idea to reduce host privileges. I still review mounts, socket access and capabilities because identity mapping alone does not prevent every risk.

**Follow-up — Is UID 0 inside always host root?**

No; inspect ID mappings and namespace configuration.

*References:* P0 · Documentation-based · [user_namespaces.7](https://man7.org/linux/man-pages/man7/user_namespaces.7.html) · [rootless](https://docs.docker.com/engine/security/rootless/)

<a name="di108"></a>
### 7. What are OCI image and runtime specifications?

**Interview answer**

OCI specifications standardize portable container images and runtime configuration. A container engine uses image content and metadata, then a runtime constructs the configured process with namespaces, mounts and resource controls. Tools such as containerd or runc may implement different layers of this process. I distinguish an image build failure from daemon, runtime creation or application startup failures.

**Follow-up — Does an image specification describe every runtime policy?**

No; runtime configuration and host/orchestrator policy also matter.

*References:* P0 · Documentation-based · [config linux.md](https://github.com/opencontainers/runtime-spec/blob/main/config-linux.md)

**Intermediate**

<a name="di210"></a>
### 8. What are capabilities and seccomp in a container?

**Interview answer**

Capabilities divide traditionally privileged kernel operations into narrower permissions; seccomp restricts which system calls a process can make. They are complementary, not interchangeable. I retain only the capabilities and syscall access required by a workload, running non-root where possible. When a syscall returns permission denied, I examine the actual runtime security policy and evidence instead of enabling privileged mode.

**Follow-up — Can disabling seccomp grant a missing capability?**

No; syscall filtering and capability checks are different.

*References:* P1 · Documentation-based · [capabilities.7](https://man7.org/linux/man-pages/man7/capabilities.7.html) · [seccomp](https://docs.docker.com/engine/security/seccomp/)

**Advanced**

<a name="di304"></a>
### 9. Can a container process escape root restrictions through Docker socket access?

**Interview answer**

Access to the Docker daemon socket can allow a client to request powerful runtime operations according to daemon configuration and authorization. Mounting that socket into a container can effectively grant extensive host control in a conventional rootful setup. I treat daemon access as privileged, avoid exposing it to untrusted jobs and use appropriately isolated build systems. Rootless configurations reduce some risks but require their own review.

**Follow-up — Does a read-only socket mount guarantee read-only daemon API operations?**

No; filesystem mount flags do not turn socket protocol requests into read-only operations.

*References:* P1 · Documentation-based · [rootless](https://docs.docker.com/engine/security/rootless/) · [run](https://docs.docker.com/reference/cli/docker/container/run/)

<a name="topic-2"></a>
## 2. Cgroups and resource control

**Basic**

<a name="di103"></a>
### 10. What is a Linux cgroup?

**Interview answer**

A control group organizes processes into a hierarchy for resource accounting and control. Controllers can manage CPU, memory, I/O and process limits. A container runtime generally places workloads in cgroups according to configured limits. I use the cgroup for the affected process, not only host averages, to diagnose whether a workload hits a resource boundary.

**Follow-up — Does a cgroup create a separate filesystem view?**

No; mount namespaces provide that isolation.

*References:* P0 · Documentation-based · [cgroups.7](https://man7.org/linux/man-pages/man7/cgroups.7.html) · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)

**Intermediate**

<a name="intermediate"></a>
<a name="di201"></a>
### 11. How does a CPU limit differ from a memory limit?

**Interview answer**

CPU quota limits how much CPU time a group may consume per scheduling period; work can wait when its budget is exhausted. Memory limits cap accounted usage, which can cause reclaim and, when allocation cannot be satisfied, an out-of-memory kill. I check throttling counters for CPU and memory events, usage and current limits for memory. They can produce different application symptoms.

**Follow-up — Does CPU throttling necessarily terminate the process?**

No; it normally delays execution rather than kills it.

*References:* P1 · Documentation-based · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [resource_constraints](https://docs.docker.com/engine/containers/resource_constraints/)

<a name="di202"></a>
### 12. What are cgroup v1 and v2, and how do you find which is in use?

**Interview answer**

Cgroup v1 can expose separate controller hierarchies, while v2 uses a unified hierarchy with a common interface. On a Linux host I inspect the cgroup mounts and the affected process's /proc entry. I then read the matching controller files rather than copying v1 paths into a v2 system. Runtime naming and delegated mount roots vary, so I resolve the path from actual evidence.

**Follow-up — Which file helps identify available v2 controllers?**

cgroup.controllers in the corresponding hierarchy.

*References:* P1 · Documentation-based · [cgroups.7](https://man7.org/linux/man-pages/man7/cgroups.7.html) · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [runmetrics](https://docs.docker.com/engine/containers/runmetrics/)

<a name="di203"></a>
### 13. How do CPU weight, quota and cpuset differ?

**Interview answer**

CPU weight is a relative preference when competing groups need CPU. Quota limits the amount of CPU time per period, while cpuset restricts eligible CPU placement. For example a quota equivalent to one core can be consumed across more than one eligible core over a period; it does not necessarily pin execution to one CPU. I inspect all relevant constraints and parent limits.

**Follow-up — Why can a workload throttle while many host cores are idle?**

Its group or ancestor can exhaust the allowed quota even while capacity exists elsewhere.

*References:* P1 · Documentation-based · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [resource_constraints](https://docs.docker.com/engine/containers/resource_constraints/) · [sched bwc](https://docs.kernel.org/scheduler/sched-bwc.html)

<a name="di204"></a>
### 14. How do you interpret cpu.max and cpu.stat on cgroup v2?

**Interview answer**

cpu.max holds a quota and period, where max means no local configured quota. With values of 100000 and 100000 microseconds, the local budget averages one CPU over that interval. cpu.stat includes usage and throttle-related counters where available. I sample counter deltas across comparable request windows and inspect parent groups before attributing latency to throttling.

**Follow-up — Can a single cumulative throttled_usec value prove current impact?**

No; compare time-aligned deltas and application latency or throughput.

*References:* P1 · Documentation-based · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [sched bwc](https://docs.kernel.org/scheduler/sched-bwc.html)

<a name="di205"></a>
### 15. What is the difference between memory.max and memory.high?

**Interview answer**

On cgroup v2 memory.max is a hard usage boundary with reclaim and potential OOM behavior if usage cannot be reduced. memory.high is a throttle/reclaim pressure boundary rather than an immediate hard kill threshold. I check current usage, events and memory.stat plus the workload's allocation behavior. High pressure can degrade latency even if there is no OOM event.

**Follow-up — Can memory.high be exceeded?**

Yes; it is a pressure threshold and not a strict hard cap.

*References:* P1 · Documentation-based · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)

<a name="di206"></a>
### 16. How do you distinguish cgroup OOM from application exit 137?

**Interview answer**

Exit 137 commonly reflects SIGKILL, but it does not prove OOM. I correlate runtime termination details, cgroup memory.events counters and authorized kernel or runtime events at the failure time. Manual kills, forced shutdown or ancestor constraints can also explain the termination. Once the cause is established, I address memory demand or limit sizing with observed workload behavior.

**Follow-up — Which counter suggests actual cgroup OOM kill?**

The oom_kill field in memory.events, interpreted in the correct scope and time window.

*References:* P1 · Documentation-based · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [resource_constraints](https://docs.docker.com/engine/containers/resource_constraints/) · [signal.7](https://man7.org/linux/man-pages/man7/signal.7.html)

<a name="di207"></a>
### 17. How does pids.max affect process and thread creation?

**Interview answer**

The cgroup PIDs controller limits the number of tasks in a group hierarchy, including threads counted by the controller. When creation would exceed the limit, fork or clone can fail even with free memory and CPU. I compare pids.current, pids.max and pids.events for the workload and parents and investigate unexpected process growth instead of immediately raising limits.

**Follow-up — Does reaching a lower newly configured limit kill existing tasks?**

No; existing usage can exceed the new limit, but new creation is constrained.

*References:* P1 · Documentation-based · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [resource_constraints](https://docs.docker.com/engine/containers/resource_constraints/)

**Advanced**

<a name="advanced"></a>
<a name="di301"></a>
### 18. Why can host dashboards miss the problem?

**Interview answer**

A parent cgroup can constrain a workload even when the host has spare resources. A child may have an apparently generous local limit while siblings share a smaller parent quota or memory boundary. I resolve the effective group hierarchy and compare time-aligned throttling, pressure and OOM counters at each applicable level. I also correlate customer latency and dependency bottlenecks before changing limits.

**Follow-up — Is host CPU average enough evidence?**

No; compare effective per-cgroup limits and request-level signals.

*References:* P1 · Documentation-based · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [psi](https://docs.kernel.org/accounting/psi.html) · [runmetrics](https://docs.docker.com/engine/containers/runmetrics/)

<a name="di302"></a>
### 19. How do you locate a container's actual cgroup path?

**Interview answer**

On an authorized host I obtain the actual host PID from runtime metadata, read its /proc PID cgroup membership and inspect the cgroup filesystem mount. I resolve the controller directory within the host hierarchy and look at applicable ancestor limits. A private cgroup namespace or runtime driver can change visible paths from inside the container, so I do not assume one hardcoded Docker path.

**Follow-up — What if the process exits before inspection?**

Use previously captured runtime, controller and termination metrics; PID paths can disappear or be reused.

*References:* P1 · Documentation-based · [runmetrics](https://docs.docker.com/engine/containers/runmetrics/) · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [cgroups.7](https://man7.org/linux/man-pages/man7/cgroups.7.html)

<a name="di303"></a>
### 20. How do CPU quota and thread pools interact?

**Interview answer**

An application might detect many eligible processors and start many parallel workers while the cgroup only has a small CPU time budget. The workers can consume that budget quickly in each period, then wait until replenishment. I inspect effective quota, threads, throttling rates and workload throughput and adjust concurrency or resources based on measured results rather than assuming more threads increase capacity.

**Follow-up — Can pinning cores alone solve this?**

Not necessarily; quota, parent constraints and blocking workload behavior also matter.

*References:* P1 · Documentation-based · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [sched bwc](https://docs.kernel.org/scheduler/sched-bwc.html)

<a name="topic-3"></a>
## 3. Pressure and storage internals

**Intermediate**

<a name="di208"></a>
### 21. What is pressure stall information (PSI)?

**Interview answer**

PSI records time during which tasks are stalled waiting for CPU, memory or I/O resources. It helps identify contention that a utilization figure might hide. I compare the relevant resource's pressure metrics for the host and cgroup with application latency and throughput. High I/O pressure with low CPU utilization can point toward storage waiting rather than insufficient compute.

**Follow-up — Which files expose cgroup pressure where supported?**

cpu.pressure, memory.pressure and io.pressure.

*References:* P1 · Documentation-based · [psi](https://docs.kernel.org/accounting/psi.html) · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)

<a name="di209"></a>
### 22. How does OverlayFS implement copy-on-write storage?

**Interview answer**

OverlayFS presents a merged directory view composed of lower layers and a writable upper layer. Reading an unchanged file can use the lower layer; modifying a lower-layer file can first copy it into the upper layer. Whiteouts represent certain deletions from the merged view. This is why large writes to container writable layers may be expensive and persistent application data should use suitable storage.

**Follow-up — Does deleting a file from the merged view erase its original image layer?**

No; a later layer can hide content without removing lower image bytes.

*References:* P1 · Documentation-based · [overlayfs](https://docs.kernel.org/filesystems/overlayfs.html) · [overlayfs driver](https://docs.docker.com/engine/storage/drivers/overlayfs-driver/)

**Advanced**

<a name="di305"></a>
### 23. How do you diagnose container-level storage I/O contention?

**Interview answer**

I compare application write latency, filesystem capacity, storage layer choice, cgroup io.stat and pressure with device metrics on the host. Overlay copy-up, noisy neighbors or underlying storage limits can all contribute. I identify the affected device and direction before testing a bounded storage or workload change. An I/O controller setting may not affect every access path identically.

**Follow-up — Does free disk space rule out I/O contention?**

No; capacity and latency or throughput are separate signals.

*References:* P1 · Documentation-based · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [psi](https://docs.kernel.org/accounting/psi.html) · [overlayfs driver](https://docs.docker.com/engine/storage/drivers/overlayfs-driver/)

## Quick revision

- [What makes a container different from a VM?](#di101) · [What are capabilities and seccomp in a container?](#di210) · [Can a container process escape root restrictions through Docker socket access?](#di304)
- [What is a Linux cgroup?](#di103) · [How does a CPU limit differ from a memory limit?](#di201) · [Why can host dashboards miss the problem?](#di301)
- [What is pressure stall information (PSI)?](#di208) · [How do you diagnose container-level storage I/O contention?](#di305)

## References

Official technical references reviewed in this chapter.

- [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)
- [resource_constraints](https://docs.docker.com/engine/containers/resource_constraints/)
- [namespaces.7](https://man7.org/linux/man-pages/man7/namespaces.7.html)
- [pid_namespaces.7](https://man7.org/linux/man-pages/man7/pid_namespaces.7.html)
- [user_namespaces.7](https://man7.org/linux/man-pages/man7/user_namespaces.7.html)
- [mount_namespaces.7](https://man7.org/linux/man-pages/man7/mount_namespaces.7.html)
- [network_namespaces.7](https://man7.org/linux/man-pages/man7/network_namespaces.7.html)
- [capabilities.7](https://man7.org/linux/man-pages/man7/capabilities.7.html)
- [seccomp](https://docs.docker.com/engine/security/seccomp/)
- [rootless](https://docs.docker.com/engine/security/rootless/)
- [overlayfs](https://docs.kernel.org/filesystems/overlayfs.html)
- [overlayfs driver](https://docs.docker.com/engine/storage/drivers/overlayfs-driver/)
- [config linux.md](https://github.com/opencontainers/runtime-spec/blob/main/config-linux.md)
- [psi](https://docs.kernel.org/accounting/psi.html)
- [cgroups.7](https://man7.org/linux/man-pages/man7/cgroups.7.html)
- [signal.7](https://man7.org/linux/man-pages/man7/signal.7.html)
- [runmetrics](https://docs.docker.com/engine/containers/runmetrics/)
- [multi service_container](https://docs.docker.com/engine/containers/multi-service_container/)
- [run](https://docs.docker.com/reference/cli/docker/container/run/)
- [sched bwc](https://docs.kernel.org/scheduler/sched-bwc.html)

[Home](../README.md) · [Concepts](docker-internals.md) · [Scenarios and tricky](docker-internals-scenarios-and-tricky.md) · [Debug](../cheatsheets/docker-internals.md)
