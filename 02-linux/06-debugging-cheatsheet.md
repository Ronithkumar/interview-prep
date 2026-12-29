# Linux · Debugging cheatsheet

[Home](../README.md) · [Linux](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Tricky questions](05-tricky-questions.md) · [Quick revision →](07-quick-revision.md)

Use the first matching symptom. Read the [safety guide](../troubleshooting/README.md) first. Examples assume the affected environment. All changes below are **C** unless labelled otherwise. Stop if the owner, scope or rollback is unclear.

- [The API is slow and load has doubled. Is CPU the cause?](#case-l401)
- [A worker exits with 137 while the host has free RAM. How do you prove an OOM kill?](#case-l402)
- [Writes fail after a large log was removed. Why is space still missing?](#case-l403)
- [There are free gigabytes but no new files can be created. What next?](#case-l404)
- [A service fails with permission denied after deployment. How do you isolate it?](#case-l405)
- [The host barely responds and many processes show D. What is safe to do?](#case-l406)
- [Why does an API stop accepting sockets with too many open files?](#case-l407)

## Read the columns first

- **R** `uptime` gives load over 1, 5 and 15 minutes. Compare usable CPU capacity and waits. `vmstat 1 5` prints five reports. Use subsequent rows for rates. `r` shows runnable tasks, `b` blocked tasks, `si/so` swap activity and `st` stolen CPU time.
- **R** `ps -eo pid,ppid,stat,etime,comm` selects all processes and explicit columns. R can run, S sleeps, D waits uninterruptibly and Z has exited. `ps` CPU is a lifetime measure. Use repeated `top` samples for a live trend.
- **R** `free -h` shows human-readable host memory. Compare available memory with the actual workload limit. Host and container views differ.
- **R** `journalctl -u api.service -b --since '10 min ago' -n 50 --no-pager` restricts by unit, boot, time and count. `-k` selects kernel events. Missing entries may reflect permissions, retention or a different logging backend.
- **R** `df -h` shows readable units. `-i` switches to inodes. **P** GNU `du -xhd1` stays on a filesystem, prints human units and reports one level. It still traverses descendants. Stop on I/O pressure.
- **P** `lsof -nP +L1` skips name and port resolution and selects files with zero links. Inspect only with appropriate visibility. Cross-user descriptor inspection may require extra privileges.
- **R** `iostat -xz 1 4` requests extended device statistics, omits idle devices and samples at one-second intervals. It needs sysstat. Compare await and queues with a baseline.

## Worked evidence

    r  b  si  so  us  sy  id  wa
    1 12   0   0   4   3  68  25

Illustrative later sample with selected columns. Twelve blocked tasks and considerable idle time make CPU consumption a poor first explanation. Look at pressure and wait channels. I/O wait alone cannot identify a failing disk.

## If a tool is missing

PSI requires kernel support and visibility. If /proc/pressure is absent, compare provider metrics and available process and device samples. On a minimal container, read permitted files in `/proc` or ask for host telemetry. On WSL, first check PID 1. Without systemd use the actual supervisor. Never install diagnostics on a failing production host without approval.

## Case L401

[L401 · The API is slow and load has doubled. Is CPU the cause?](04-scenario-based.md#l401)

**R**

```bash
uptime
vmstat 1 5
ps -eo pid,stat,pcpu,comm --sort=-pcpu | head
top -b -n 2 -p 1234
```

**Interpret** — I’d read the later vmstat rows. A sustained run queue above capacity with little idle CPU points toward compute pressure. Many blocked tasks with idle CPU send me to storage or other waits. I’d confirm a hot process with fresh samples.

**Mitigate · C** — If a new batch job is consuming the budget, I’d pause its intake through its scheduler or reduce concurrency on one worker.

**Rollback** — I’d restore the prior concurrency if the queue misses its recovery target or the API does not improve.

**Verify** — I’d replay the affected operation and compare p95 latency, throughput and backlog with a healthy replica.

**Prevent** — Set concurrency budgets and alert on service latency alongside saturation.

[L1](https://man7.org/linux/man-pages/man5/proc_loadavg.5.html) · [L3](https://man7.org/linux/man-pages/man1/ps.1.html) · [L4](https://www.man7.org/linux/man-pages/man8/vmstat.8.html) · [L27](https://man7.org/linux/man-pages/man1/top.1.html) · [L14](https://docs.kernel.org/admin-guide/cgroup-v2.html)

## Case L402

[L402 · A worker exits with 137 while the host has free RAM. How do you prove an OOM kill?](04-scenario-based.md#l402)

**R**

```bash
journalctl -k -b --since '15 min ago' -n 80 --no-pager
cat /proc/1234/cgroup
cat /sys/fs/cgroup/example/memory.{current,max,events}
```

**Interpret** — I’d correlate kernel messages with a rise in oom_kill for the affected cgroup and check local and ancestor limits. Exit 137 alone is inconclusive. A replacement process may belong to a new group.

**Mitigate · C** — If memory grows with concurrency, I’d cap worker intake on a canary and investigate retained memory. I’d increase limits only with verified headroom.

**Rollback** — Restore the previous worker settings if throughput collapses and shift demand to proven capacity.

**Verify** — I’d verify stable memory under representative load, no new kills and a shrinking queue.

**Prevent** — Retain per-workload termination reasons and test peak memory during load tests.

[L2](https://man7.org/linux/man-pages/man5/proc_meminfo.5.html) · [L14](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [L13](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [L4](https://www.man7.org/linux/man-pages/man8/vmstat.8.html)

## Case L403

[L403 · Writes fail after a large log was removed. Why is space still missing?](04-scenario-based.md#l403)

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

**Interpret** — If blocks are full but visible files are small, I’d match an unlinked descriptor’s device and size to the affected filesystem. Without that evidence I’d check inaccessible trees, snapshots and reserved space.

**Mitigate · C** — For a confirmed deleted log I’d preserve required evidence, then use the application’s documented log-reopen procedure on one instance.

**Rollback** — If logging fails, restore the previous logging configuration and redirect to an approved sink. Reopening cannot resurrect deleted content.

**Verify** — I’d check that the descriptor is gone, space recovered and fresh logs reach the correct file.

**Prevent** — Test rotation and log reopening together. Alert on growth and remaining time to exhaustion.

[L10](https://man7.org/linux/man-pages/man1/df.1.html) · [L11](https://man7.org/linux/man-pages/man1/du.1.html) · [L6](https://man7.org/linux/man-pages/man2/unlink.2.html) · [L22](https://man7.org/linux/man-pages/man8/lsof.8.html) · [L26](https://man7.org/linux/man-pages/man8/findmnt.8.html) · [E8](../research/INTERVIEW-EXPERIENCES.md#e8)

## Case L404

[L404 · There are free gigabytes but no new files can be created. What next?](04-scenario-based.md#l404)

**R**

```bash
df -h /var/cache
df -i /var/cache
```

**P**

```bash
du -x --inodes --max-depth=1 /var/cache
```

**Interpret** — If IFree is zero on the target mount, I’d narrow the scan to the suspected producer. If inodes remain, I’d check quotas and whether the application writes through a different mount.

**Mitigate · C** — I’d stop the runaway producer and redirect new disposable work to an approved volume. Cleanup of confirmed expired data is X and requires its own recovery plan.

**Rollback** — I’d restore the prior target once capacity is healthy. If data must be recovered I’d use the validated backup.

**Verify** — I’d confirm inode headroom, a successful application write and a normal creation rate.

**Prevent** — Monitor both capacity dimensions and enforce retention for caches and spools.

[L10](https://man7.org/linux/man-pages/man1/df.1.html) · [L11](https://man7.org/linux/man-pages/man1/du.1.html) · [L5](https://man7.org/linux/man-pages/man7/inode.7.html)

## Case L405

[L405 · A service fails with permission denied after deployment. How do you isolate it?](04-scenario-based.md#l405)

**R**

```bash
systemctl show api.service -p User -p Group -p Result
journalctl -u api.service -b -n 60 --no-pager
namei -l /srv/app/config
getfacl /srv/app/config
```

**Interpret** — I’d check parent search permissions, group membership and ACL masks. If those allow access, I’d inspect the unit sandbox, mount flags and security-policy denials. A successful root test would hide the problem.

**Mitigate · C** — If packaging changed the group, I’d restore the expected group and narrow access through the deployment definition on one host.

**Rollback** — Revert the package or permission change from the recorded manifest if access expands unexpectedly or the service still fails.

**Verify** — I’d check that the service reads its file, an unrelated identity stays denied and a real request succeeds.

**Prevent** — Test packaging under the runtime identity, including parent directories.

[L12](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) · [L13](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [L7](https://man7.org/linux/man-pages/man7/path_resolution.7.html) · [L30](https://man7.org/linux/man-pages/man1/namei.1.html) · [L17](https://www.man7.org/linux/man-pages/man5/acl.5.html)

## Case L406

[L406 · The host barely responds and many processes show D. What is safe to do?](04-scenario-based.md#l406)

**R**

```bash
vmstat 1 4
ps -eo state,pid,wchan:24,comm | head -40
cat /proc/pressure/io
iostat -xz 1 4
```

**Interpret** — I’d correlate blocked tasks with I/O stalls and later device samples. A shared wait channel is a clue. If local devices are quiet I’d check remote storage and kernel events.

**Mitigate · C** — If the storage dependency is impaired I’d drain traffic to verified healthy capacity and escalate with the affected volume and timeline.

**Rollback** — If draining overloads peers I’d reduce nonessential demand and restore only targets that pass health checks.

**Verify** — I’d verify progress on the original I/O, recovery of request times and a declining blocked-task count.

**Prevent** — Monitor storage latency and pressure. Rehearse failover without relying on a login to the affected host.

[L18](https://man7.org/linux/man-pages/man1/iostat.1.html) · [L4](https://www.man7.org/linux/man-pages/man8/vmstat.8.html) · [L15](https://docs.kernel.org/accounting/psi.html) · [L3](https://man7.org/linux/man-pages/man1/ps.1.html)

## Case L407

[L407 · Why does an API stop accepting sockets with too many open files?](04-scenario-based.md#l407)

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

**Interpret** — I’d compare descriptor counts with the process limit over time. Growth concentrated in sockets after traffic subsides suggests a pool or close-path problem. A machine-wide failure needs wider accounting.

**Mitigate · C** — I’d route around the affected worker and canary a corrected connection lifecycle. Blindly raising limits could push the problem to the host.

**Rollback** — I’d roll the canary back to the last known-good build and keep the leaking worker out of service if counts keep growing.

**Verify** — I’d verify new connections succeed and descriptors return toward baseline after a load cycle.

**Prevent** — Graph per-process descriptor use against its soft limit and test error paths for leaks.

[L16](https://man7.org/linux/man-pages/man2/getrlimit.2.html) · [L28](https://man7.org/linux/man-pages/man5/proc_pid_fd.5.html) · [L31](https://man7.org/linux/man-pages/man2/open.2.html)

---

[Home](../README.md) · [Linux](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Tricky questions](05-tricky-questions.md) · [Quick revision →](07-quick-revision.md)
