# Linux · Scenario-based

[Home](../README.md) · [Linux](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Advanced](03-advanced.md) · [Tricky questions →](05-tricky-questions.md)

## Questions

- [L401 · The API is slow and load has doubled. Is CPU the cause?](#l401)
- [L402 · A worker exits with 137 while the host has free RAM. How do you prove an OOM kill?](#l402)
- [L403 · Writes fail after a large log was removed. Why is space still missing?](#l403)
- [L404 · There are free gigabytes but no new files can be created. What next?](#l404)
- [L405 · A service fails with permission denied after deployment. How do you isolate it?](#l405)
- [L406 · The host barely responds and many processes show D. What is safe to do?](#l406)
- [L407 · Why does an API stop accepting sockets with too many open files?](#l407)

## L401

**The API is slow and load has doubled. Is CPU the cause?**

P0 · Original scenario · [L1](https://man7.org/linux/man-pages/man5/proc_loadavg.5.html) · [L3](https://man7.org/linux/man-pages/man1/ps.1.html) · [L4](https://www.man7.org/linux/man-pages/man8/vmstat.8.html) · [L27](https://man7.org/linux/man-pages/man1/top.1.html) · [L14](https://docs.kernel.org/admin-guide/cgroup-v2.html)

**Situation and task**

I’d confirm which replicas are slow, what changed and how much CPU each can use. The immediate task is to separate runnable work from blocked work.

**What I’d do**

I’d read the later vmstat rows. A sustained run queue above capacity with little idle CPU points toward compute pressure. Many blocked tasks with idle CPU send me to storage or other waits. I’d confirm a hot process with fresh samples. If a new batch job is consuming the budget, I’d pause its intake through its scheduler or reduce concurrency on one worker.

**Result I’d verify**

I’d replay the affected operation and compare p95 latency, throughput and backlog with a healthy replica.

**Follow-up — When would you back out?**

I’d restore the prior concurrency if the queue misses its recovery target or the API does not improve.

**Prevent recurrence**

Set concurrency budgets and alert on service latency alongside saturation.

**Checks behind the answer**

**R**

```bash
uptime
vmstat 1 5
ps -eo pid,stat,pcpu,comm --sort=-pcpu | head
top -b -n 2 -p 1234
```

[Questions ↑](#questions)

## L402

**A worker exits with 137 while the host has free RAM. How do you prove an OOM kill?**

P0 · Original scenario · [L2](https://man7.org/linux/man-pages/man5/proc_meminfo.5.html) · [L14](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [L13](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [L4](https://www.man7.org/linux/man-pages/man8/vmstat.8.html)

**Situation and task**

I’d identify the exact worker, cgroup version and termination time. A supervisor or operator can also cause a forced exit.

**What I’d do**

I’d correlate kernel messages with a rise in oom_kill for the affected cgroup and check local and ancestor limits. Exit 137 alone is inconclusive. A replacement process may belong to a new group. If memory grows with concurrency, I’d cap worker intake on a canary and investigate retained memory. I’d increase limits only with verified headroom.

**Result I’d verify**

I’d verify stable memory under representative load, no new kills and a shrinking queue.

**Follow-up — When would you back out?**

Restore the previous worker settings if throughput collapses and shift demand to proven capacity.

**Prevent recurrence**

Retain per-workload termination reasons and test peak memory during load tests.

**Checks behind the answer**

**R**

```bash
journalctl -k -b --since '15 min ago' -n 80 --no-pager
cat /proc/1234/cgroup
cat /sys/fs/cgroup/example/memory.{current,max,events}
```

[Questions ↑](#questions)

## L403

**Writes fail after a large log was removed. Why is space still missing?**

P0 · Original scenario · [L10](https://man7.org/linux/man-pages/man1/df.1.html) · [L11](https://man7.org/linux/man-pages/man1/du.1.html) · [L6](https://man7.org/linux/man-pages/man2/unlink.2.html) · [L22](https://man7.org/linux/man-pages/man8/lsof.8.html) · [L26](https://man7.org/linux/man-pages/man8/findmnt.8.html) · [E8](../research/INTERVIEW-EXPERIENCES.md#e8)

**Situation and task**

I’d confirm the failing mount and whether the error concerns blocks, inodes or a quota. The goal is to recover space without losing active data.

**What I’d do**

If blocks are full but visible files are small, I’d match an unlinked descriptor’s device and size to the affected filesystem. Without that evidence I’d check inaccessible trees, snapshots and reserved space. For a confirmed deleted log I’d preserve required evidence, then use the application’s documented log-reopen procedure on one instance.

**Result I’d verify**

I’d check that the descriptor is gone, space recovered and fresh logs reach the correct file.

**Follow-up — When would you back out?**

If logging fails, restore the previous logging configuration and redirect to an approved sink. Reopening cannot resurrect deleted content.

**Prevent recurrence**

Test rotation and log reopening together. Alert on growth and remaining time to exhaustion.

**Checks behind the answer**

**R**

```bash
findmnt -T /var/log
df -h /var/log
df -i /var/log
```

**P**

```bash
du -xhd1 /var/log
lsof -nP +L1
```

[Questions ↑](#questions)

## L404

**There are free gigabytes but no new files can be created. What next?**

P0 · Original scenario · [L10](https://man7.org/linux/man-pages/man1/df.1.html) · [L11](https://man7.org/linux/man-pages/man1/du.1.html) · [L5](https://man7.org/linux/man-pages/man7/inode.7.html)

**Situation and task**

I’d ask for the exact error, path and writer. A quota or inode shortage can look like a full disk.

**What I’d do**

If IFree is zero on the target mount, I’d narrow the scan to the suspected producer. If inodes remain, I’d check quotas and whether the application writes through a different mount. I’d stop the runaway producer and redirect new disposable work to an approved volume. Cleanup of confirmed expired data is X and requires its own recovery plan.

**Result I’d verify**

I’d confirm inode headroom, a successful application write and a normal creation rate.

**Follow-up — When would you back out?**

I’d restore the prior target once capacity is healthy. If data must be recovered I’d use the validated backup.

**Prevent recurrence**

Monitor both capacity dimensions and enforce retention for caches and spools.

**Checks behind the answer**

**R**

```bash
df -h /var/cache
df -i /var/cache
```

**P**

```bash
du -x --inodes --max-depth=1 /var/cache
```

[Questions ↑](#questions)

## L405

**A service fails with permission denied after deployment. How do you isolate it?**

P0 · Original scenario · [L12](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) · [L13](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [L7](https://man7.org/linux/man-pages/man7/path_resolution.7.html) · [L30](https://man7.org/linux/man-pages/man1/namei.1.html) · [L17](https://www.man7.org/linux/man-pages/man5/acl.5.html)

**Situation and task**

I’d compare the failing unit and last good deployment, identify its effective user and find the exact operation that failed.

**What I’d do**

I’d check parent search permissions, group membership and ACL masks. If those allow access, I’d inspect the unit sandbox, mount flags and security-policy denials. A successful root test would hide the problem. If packaging changed the group, I’d restore the expected group and narrow access through the deployment definition on one host.

**Result I’d verify**

I’d check that the service reads its file, an unrelated identity stays denied and a real request succeeds.

**Follow-up — When would you back out?**

Revert the package or permission change from the recorded manifest if access expands unexpectedly or the service still fails.

**Prevent recurrence**

Test packaging under the runtime identity, including parent directories.

**Checks behind the answer**

**R**

```bash
systemctl show api.service -p User -p Group -p Result
journalctl -u api.service -b -n 60 --no-pager
namei -l /srv/app/config
getfacl /srv/app/config
```

[Questions ↑](#questions)

## L406

**The host barely responds and many processes show D. What is safe to do?**

P1 · Original scenario · [L18](https://man7.org/linux/man-pages/man1/iostat.1.html) · [L4](https://www.man7.org/linux/man-pages/man8/vmstat.8.html) · [L15](https://docs.kernel.org/accounting/psi.html) · [L3](https://man7.org/linux/man-pages/man1/ps.1.html)

**Situation and task**

I’d first preserve the management channel and check provider health and peer metrics. I would avoid launching large scans on a stalled filesystem.

**What I’d do**

I’d correlate blocked tasks with I/O stalls and later device samples. A shared wait channel is a clue. If local devices are quiet I’d check remote storage and kernel events. If the storage dependency is impaired I’d drain traffic to verified healthy capacity and escalate with the affected volume and timeline.

**Result I’d verify**

I’d verify progress on the original I/O, recovery of request times and a declining blocked-task count.

**Follow-up — When would you back out?**

If draining overloads peers I’d reduce nonessential demand and restore only targets that pass health checks.

**Prevent recurrence**

Monitor storage latency and pressure. Rehearse failover without relying on a login to the affected host.

**Checks behind the answer**

**R**

```bash
vmstat 1 4
ps -eo state,pid,wchan:24,comm | head -40
cat /proc/pressure/io
iostat -xz 1 4
```

[Questions ↑](#questions)

## L407

**Why does an API stop accepting sockets with too many open files?**

P1 · Original scenario · [L16](https://man7.org/linux/man-pages/man2/getrlimit.2.html) · [L28](https://man7.org/linux/man-pages/man5/proc_pid_fd.5.html) · [L31](https://man7.org/linux/man-pages/man2/open.2.html)

**Situation and task**

I’d determine whether one process reports EMFILE or the machine reports ENFILE. The recovery scope differs.

**What I’d do**

I’d compare descriptor counts with the process limit over time. Growth concentrated in sockets after traffic subsides suggests a pool or close-path problem. A machine-wide failure needs wider accounting. I’d route around the affected worker and canary a corrected connection lifecycle. Blindly raising limits could push the problem to the host.

**Result I’d verify**

I’d verify new connections succeed and descriptors return toward baseline after a load cycle.

**Follow-up — When would you back out?**

I’d roll the canary back to the last known-good build and keep the leaking worker out of service if counts keep growing.

**Prevent recurrence**

Graph per-process descriptor use against its soft limit and test error paths for leaks.

**Checks behind the answer**

**R**

```bash
grep 'open files' /proc/1234/limits
ls -1 /proc/1234/fd | wc -l
cat /proc/sys/fs/file-nr
```

**P**

```bash
lsof -nP -p 1234 | head -40
```

[Questions ↑](#questions)

---

[Home](../README.md) · [Linux](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Advanced](03-advanced.md) · [Tricky questions →](05-tricky-questions.md)
