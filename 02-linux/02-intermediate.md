# Linux · Intermediate

[Home](../README.md) · [Linux](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Basic](01-basic.md) · [Advanced →](03-advanced.md)

## Questions

- [L201 · How do you interpret the three load averages?](#l201)
- [L202 · What matters more than the free memory number?](#l202)
- [L203 · What would you do about zombie processes?](#l203)
- [L204 · What does a umask of 027 actually do?](#l204)
- [L205 · When do you choose reload, restart or daemon-reload?](#l205)
- [L206 · What is a file descriptor and why can an API run out?](#l206)
- [L207 · An attached disk is bigger. Why might the application still see the same space?](#l207)
- [L208 · What changes during fork and exec?](#l208)

## L201

**How do you interpret the three load averages?**

P0 · Documentation-based · [L1](https://man7.org/linux/man-pages/man5/proc_loadavg.5.html) · [L4](https://www.man7.org/linux/man-pages/man8/vmstat.8.html) · [L3](https://man7.org/linux/man-pages/man1/ps.1.html)

**Say it aloud**

They describe recent demand over approximately one, five and fifteen minutes. Linux includes runnable tasks and tasks in uninterruptible sleep, so load alone cannot tell me CPU usage. I compare runnable demand with usable cores and check blocked tasks and resource pressure.

A load of eight means something different on two available cores than on sixteen. If CPUs are idle and many tasks show D, I’d investigate what they are waiting on.

**Follow-up — Is the first number a percentage?**

No. It is an exponentially smoothed task count.

[Questions ↑](#questions)

## L202

**What matters more than the free memory number?**

P0 · Documentation-based · [L2](https://man7.org/linux/man-pages/man5/proc_meminfo.5.html) · [L41](https://man7.org/linux/man-pages/man1/free.1.html) · [L4](https://www.man7.org/linux/man-pages/man8/vmstat.8.html)

**Say it aloud**

I look at MemAvailable, which estimates how much memory could be used without swapping. Linux can reclaim some cache, so a small free value alone is weak evidence. I also check the trend, swap activity and workload limits to see whether processes are actually under pressure.

If available memory is stable and requests stay fast, I’d leave the cache alone. Falling availability plus sustained swap-ins would change my priority.

**Follow-up — Does allocated swap prove current thrashing?**

No. Look at current paging rates and latency.

[Questions ↑](#questions)

## L203

**What would you do about zombie processes?**

P0 · Documentation-based · [L9](https://man7.org/linux/man-pages/man2/wait.2.html) · [L3](https://man7.org/linux/man-pages/man1/ps.1.html)

**Say it aloud**

A zombie has exited. The kernel keeps a small record until its parent collects the exit status. Sending signals to the zombie cannot make that parent wait. I’d identify the parent, count how quickly zombies accumulate, and check whether process slots are running low.

If a worker manager is leaking child records, I’d fix its reaping logic and plan a controlled replacement if capacity is at risk.

**Follow-up — How is an orphan different?**

A child whose parent exits can be adopted and continue running. A zombie has already finished.

[Questions ↑](#questions)

## L204

**What does a umask of 027 actually do?**

P1 · Documentation-based · [L23](https://man7.org/linux/man-pages/man2/umask.2.html) · [L17](https://www.man7.org/linux/man-pages/man5/acl.5.html)

**Say it aloud**

It removes requested permission bits during creation when no default ACL overrides that calculation. It does not add rights. For a typical file requested as 0666 the result is 0640. A directory requested as 0777 becomes 0750.

If a shared log is unexpectedly unreadable I’d check the creating process, requested mode, group and any default ACL. Changing my interactive shell’s mask will not fix the running service.

**Follow-up — Does changing umask fix existing files?**

No. Review existing permissions separately.

[Questions ↑](#questions)

## L205

**When do you choose reload, restart or daemon-reload?**

P1 · Documentation-based · [L12](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) · [L13](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html)

**Say it aloud**

I first ask which component needs to reread something. A service reload asks the application to refresh supported settings. A restart recreates its running processes. A daemon-reload makes systemd reread unit definitions and dependencies. It does not by itself apply new process settings to running workers.

After an environment change in a unit, I’d reread definitions and schedule a controlled restart, then check the effective behavior and health.

**Follow-up — Is reload always available or safe?**

No. It depends on the service and the setting.

[Questions ↑](#questions)

## L206

**What is a file descriptor and why can an API run out?**

P1 · Documentation-based · [L31](https://man7.org/linux/man-pages/man2/open.2.html) · [L28](https://man7.org/linux/man-pages/man5/proc_pid_fd.5.html) · [L16](https://man7.org/linux/man-pages/man2/getrlimit.2.html)

**Say it aloud**

It’s a small process-local number referring to an open resource. Files, sockets and pipes all consume descriptors, so a network service can reach its limit without opening many ordinary files. I’d compare the count under the process’s fd directory with the process limit, then group descriptor targets by type.

If socket counts keep growing after load falls, I’d look for a missing close or pool leak before increasing capacity.

**Follow-up — Does my terminal’s ulimit describe the service?**

Only if it inherited those settings. Check the running process.

[Questions ↑](#questions)

## L207

**An attached disk is bigger. Why might the application still see the same space?**

P1 · Documentation-based · [L37](https://man7.org/linux/man-pages/man8/lsblk.8.html) · [L38](https://man7.org/linux/man-pages/man8/lvm.8.html) · [L26](https://man7.org/linux/man-pages/man8/findmnt.8.html)

**Say it aloud**

There can be several layers between the disk and the write path. A partition may back an LVM physical volume, a volume group provides extents, and a logical volume can hold the filesystem. I’d map the mount back through those layers before changing anything.

If the block device grew but the filesystem did not, I’d identify the first unchanged layer, confirm a recovery point and use the filesystem-specific expansion procedure.

**Follow-up — Can you always shrink it back?**

No. Some filesystems cannot shrink in place. Plan recovery before resizing.

[Questions ↑](#questions)

## L208

**What changes during fork and exec?**

P1 · Documentation-based · [L32](https://man7.org/linux/man-pages/man2/fork.2.html) · [L20](https://man7.org/linux/man-pages/man2/execve.2.html)

**Say it aloud**

A successful fork creates a child process with a separate address space, typically using copy-on-write. A successful exec replaces the running program within that process. The process ID survives exec. Descriptors without close-on-exec can survive too.

That explains how a shell can prepare redirections in a child and then run a program whose output reaches the chosen destination. Leaking descriptors into children can keep a file or pipe open unexpectedly.

**Follow-up — Does a successful exec return to the old code?**

No. A return to the caller indicates an error.

[Questions ↑](#questions)

---

[Home](../README.md) · [Linux](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Basic](01-basic.md) · [Advanced →](03-advanced.md)
