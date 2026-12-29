# Linux · Production debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/linux-concepts.md) · [Scenarios and tricky](../interview-questions/linux-scenarios-and-tricky.md) · [Debug](../cheatsheets/linux.md)

[Find a symptom](#symptoms) · [First checks](#first-checks) · [Command flags](#command-flags) · [Worked evidence](#worked-evidence) · [Missing tools](#if-a-tool-is-missing)

**R** inspects state. **P** can cost resources or probe a target. **C** changes production state and requires approval, an owner, a rollback plan and an abort threshold. **X** risks data loss and needs a reviewed recovery procedure. [Full safety guide](../troubleshooting/README.md#risk-labels)

**Before using a command**, replace every example path, service, user, cgroup, descriptor and PID with a verified target. Examples assume GNU/Linux, procfs and, where shown, systemd or cgroup v2. Use the correct host, boot and namespace. Redact credentials, process details, customer data and logs. Read one line at a time. A blank result can reflect access limits.

## Symptoms

- [L401 · Slow API and high load](#case-l401)
- [L402 · Exit 137 and OOM evidence](#case-l402)
- [L403 · Missing space after log removal](#case-l403)
- [L404 · Free space but creation fails](#case-l404)
- [L405 · Release permission denied](#case-l405)
- [L406 · Host hangs and D state](#case-l406)
- [L407 · Too many open files](#case-l407)
- [L408 · Identify a log writer](#case-l408)
- [L409 · Stop a respawning worker](#case-l409)
- [L410 · Startup fails with 203/EXEC](#case-l410)
- [L411 · Timer triggers but backup runs once](#case-l411)
- [L412 · SSH key rejected](#case-l412)
- [L413 · Emergency mode after fstab edit](#case-l413)
- [L414 · Read-only database path](#case-l414)
- [L415 · Busy mount](#case-l415)
- [L416 · Cannot fork](#case-l416)
- [L417 · Watch creation returns ENOSPC](#case-l417)
- [L418 · Socket listens after service stop](#case-l418)
- [L419 · Log gap](#case-l419)
- [L420 · One tenant cannot upload](#case-l420)
- [L421 · Administrator cannot replace file](#case-l421)
- [L422 · Stale mount in a service](#case-l422)
- [L423 · RSS grows but heap is flat](#case-l423)
- [L424 · High VM steal time](#case-l424)
- [L425 · Repeated native crashes](#case-l425)
- [L426 · Duplicate scheduled jobs](#case-l426)
- [L427 · Missing executable interpreter](#case-l427)
- [L428 · Slow API during exports](#case-l428)
- [L429 · Throughput falls with more workers](#case-l429)
- [L430 · Unexplained reboot](#case-l430)

## First checks

1. **Establish the boundary.** Record UTC, request ID, impact, first failure and last change. Compare one affected instance with a healthy peer. Preserve a working session.
2. **Decide which path to follow.** Can the service start? If it starts, is it listening? Can it complete a representative request? For a failed write collect the exact operation, path, identity and error code first.
3. **Protect the data.** If storage is unstable, avoid scans, repeated writes, forced remounts or repair on a mounted filesystem. Protect single-writer ownership. Escalate signs of corruption or compromise.
4. **Set a stop condition.** Agree on acceptable latency, errors, queue age, data loss risk and peer capacity. Make one approved change at a time. Validate the original symptom using the same path.

### A writer in under two minutes

[Log grows](#case-l408) → [Worker comes back](#case-l409) → [Deleted log still occupies space](#case-l403)

Illustrative output for a disposable worker, with unrelated columns omitted.

    COMMAND    PID     FD    NODE     NAME
    worker     1234    3w    72341    /var/log/app.log
    collector  2098    6r    72341    /var/log/app.log

**Read the FD column.** `3w` is descriptor 3 open for writing. `6r` is read-only. `u` means read/write. Compare device and inode with the live path, especially after rotation. A writable descriptor shows capability. Confirm activity with correlated file growth and application or logging evidence. Short-lived opens can disappear between samples. An empty result may mean insufficient access.

**C · Stopping a confirmed writer.** Prefer reducing the source’s log level or pausing intake. For an approved systemd stop, drain first and use the identified unit’s stop procedure. For a disposable, unmanaged process you launched, the shell pattern is `kill -TERM "$verified_pid"`. Use only its current positive individual PID greater than 1 after checking owner, start time, command and supervision. A numeric PID can be reused. Never target an entire name or group by guesswork. Wait for clean exit and verify backlog, disk growth and continued required logging. Escalate a missed deadline rather than sending repeated signals.

## Command flags

- **R** `ps -p` selects a PID. `-o` sets exact columns. `lstart` distinguishes sequential processes that reuse a number. `comm` avoids printing the full argument list.
- **R** `stat -L` follows a descriptor symlink. `-c '%d:%i %s'` prints device, inode and logical bytes. `readlink` prints the link target. `/proc/PID/io` is cumulative across that process. Compare two samples of the same identity.
- **R** `findmnt -T` resolves the filesystem for a path. `-R` includes submounts. Read mount options carefully and redact credentials. **P** `fuser -vmM` shows users of a filesystem in verbose mode and requires the supplied path to be a mount point.
- **R** `ss -ltnp` selects listening TCP sockets with numeric endpoints and visible processes. `-u` selects UDP in place of `-t`. A listener can be healthy even when its upstream is broken.
- **R** `systemctl show -p` selects unit properties. `journalctl -b -1` selects the prior boot when retained. `-u` filters a unit. `--since` bounds time. `-n` bounds entries.
- **R** `pidstat -d` samples I/O. `-w` reports context switches. `1 5` requests five one-second samples. `vmstat` and `iostat` commonly begin with statistics since boot, so compare later intervals.
- **R** For cgroup v2, find the process’s `0::` entry in `/proc/PID/cgroup` and the correct visible cgroup mount before using any sample path. A restarted process may have a fresh group. Capture event deltas while the original group still exists.

### Match the error to the next observation

- `EACCES` → [search permissions and ACLs](#case-l405). `EPERM` → [policy or file flags](#case-l421).
- `ENOSPC` → [inodes](#case-l404), [allocated blocks](#case-l403) or a [watch limit](#case-l417) depending on the failing call.
- `EROFS` → [mount state](#case-l414). `EDQUOT` → [quota boundary](#case-l420).
- `EMFILE` or `ENFILE` → [descriptor scope](#case-l407). `EAGAIN` on fork → [task limits](#case-l416).
- `ENOENT` at execution → [loader and interpreter](#case-l427). Unexpected listener → [socket activation](#case-l418).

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

**Slow API and high load** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l401)

I’d confirm which replicas are slow, what changed and how much CPU each can use. The immediate task is to separate runnable work from blocked work.

**R · Inspect**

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

[proc_loadavg(5)](https://man7.org/linux/man-pages/man5/proc_loadavg.5.html) · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html) · [vmstat(8)](https://www.man7.org/linux/man-pages/man8/vmstat.8.html) · [top(1)](https://man7.org/linux/man-pages/man1/top.1.html) · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)

[Symptoms ↑](#symptoms)

## Case L402

**Exit 137 and OOM evidence** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l402)

I’d identify the exact worker, cgroup version and termination time. A supervisor or operator can also cause a forced exit.

**R · Inspect**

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

[proc_meminfo(5)](https://man7.org/linux/man-pages/man5/proc_meminfo.5.html) · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [vmstat(8)](https://www.man7.org/linux/man-pages/man8/vmstat.8.html) · [signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html)

[Symptoms ↑](#symptoms)

## Case L403

**Missing space after log removal** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l403)

I’d confirm the failing mount and whether the error concerns blocks, inodes or a quota. The goal is to recover space without losing active data.

**R · Inspect**

```bash
findmnt -T /var/log
df -h /var/log
df -i /var/log
```

**P · Scoped probe**

```bash
du -xhd1 /var/log
lsof -nP +L1
```

**Interpret** — If blocks are full but visible files are small, I’d match an unlinked descriptor’s device and size to the affected filesystem. Without that evidence I’d check inaccessible trees, snapshots and reserved space.

**Mitigate · C** — For a confirmed deleted log I’d preserve required evidence, then use the application’s documented log-reopen procedure on one instance.

**Rollback** — If logging fails, restore the previous logging configuration and redirect to an approved sink. Reopening cannot resurrect deleted content.

**Verify** — I’d check that the descriptor is gone, space recovered and fresh logs reach the correct file.

**Prevent** — Test rotation and log reopening together. Alert on growth and remaining time to exhaustion.

[df(1)](https://man7.org/linux/man-pages/man1/df.1.html) · [du(1)](https://man7.org/linux/man-pages/man1/du.1.html) · [unlink(2)](https://man7.org/linux/man-pages/man2/unlink.2.html) · [lsof(8)](https://man7.org/linux/man-pages/man8/lsof.8.html) · [findmnt(8)](https://man7.org/linux/man-pages/man8/findmnt.8.html) · [E8](../research/INTERVIEW-EXPERIENCES.md#e8)

[Symptoms ↑](#symptoms)

## Case L404

**Free space but creation fails** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l404)

I’d ask for the exact error, path and writer. A quota or inode shortage can look like a full disk.

**R · Inspect**

```bash
df -h /var/cache
df -i /var/cache
```

**P · Scoped probe**

```bash
du -x --inodes --max-depth=1 /var/cache
```

**Interpret** — If IFree is zero on the target mount, I’d narrow the scan to the suspected producer. If inodes remain, I’d check quotas and whether the application writes through a different mount.

**Mitigate · C** — I’d stop the runaway producer and redirect new disposable work to an approved volume. Cleanup of confirmed expired data is X and requires its own recovery plan.

**Rollback** — I’d restore the prior target once capacity is healthy. If data must be recovered I’d use the validated backup.

**Verify** — I’d confirm inode headroom, a successful application write and a normal creation rate.

**Prevent** — Monitor both capacity dimensions and enforce retention for caches and spools.

[df(1)](https://man7.org/linux/man-pages/man1/df.1.html) · [du(1)](https://man7.org/linux/man-pages/man1/du.1.html) · [inode(7)](https://man7.org/linux/man-pages/man7/inode.7.html) · [quota(1)](https://man7.org/linux/man-pages/man1/quota.1.html) · [E19](../research/INTERVIEW-EXPERIENCES.md#e19)

[Symptoms ↑](#symptoms)

## Case L405

**Release permission denied** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l405)

I’d compare the failing unit and last good deployment, identify its effective user and find the exact operation that failed.

**R · Inspect**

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

[systemctl](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [path_resolution(7)](https://man7.org/linux/man-pages/man7/path_resolution.7.html) · [namei(1)](https://man7.org/linux/man-pages/man1/namei.1.html) · [acl(5)](https://www.man7.org/linux/man-pages/man5/acl.5.html) · [systemd.exec](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html) · [selinux(8)](https://man7.org/linux/man-pages/man8/selinux.8.html) · [Ubuntu AppArmor](https://documentation.ubuntu.com/server/how-to/security/apparmor/)

[Symptoms ↑](#symptoms)

## Case L406

**Host hangs and D state** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l406)

I’d first preserve the management channel and check provider health and peer metrics. I would avoid launching large scans on a stalled filesystem.

**R · Inspect**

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

[iostat(1)](https://man7.org/linux/man-pages/man1/iostat.1.html) · [vmstat(8)](https://www.man7.org/linux/man-pages/man8/vmstat.8.html) · [Linux PSI](https://docs.kernel.org/accounting/psi.html) · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html)

[Symptoms ↑](#symptoms)

## Case L407

**Too many open files** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l407)

I’d determine whether one process reports EMFILE or the machine reports ENFILE. The recovery scope differs.

**R · Inspect**

```bash
grep 'open files' /proc/1234/limits
ls -1 /proc/1234/fd | wc -l
cat /proc/sys/fs/file-nr
```

**P · Scoped probe**

```bash
lsof -nP -p 1234 | head -40
```

**Interpret** — I’d compare descriptor counts with the process limit over time. Growth concentrated in sockets after traffic subsides suggests a pool or close-path problem. A machine-wide failure needs wider accounting.

**Mitigate · C** — I’d route around the affected worker and canary a corrected connection lifecycle. Blindly raising limits could push the problem to the host.

**Rollback** — I’d roll the canary back to the last known-good build and keep the leaking worker out of service if counts keep growing.

**Verify** — I’d verify new connections succeed and descriptors return toward baseline after a load cycle.

**Prevent** — Graph per-process descriptor use against its soft limit and test error paths for leaks.

[getrlimit(2)](https://man7.org/linux/man-pages/man2/getrlimit.2.html) · [proc_pid_fd(5)](https://man7.org/linux/man-pages/man5/proc_pid_fd.5.html) · [open(2)](https://man7.org/linux/man-pages/man2/open.2.html)

[Symptoms ↑](#symptoms)

## Case L408

**Identify a log writer** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l408)

I’d establish how fast the target mount is filling and whether I’m looking at the active inode or an old rotated file.

**R · Inspect**

```bash
stat -Lc '%d:%i %s' /var/log/app.log
```

**P · Scoped probe**

```bash
lsof -nP -- /var/log/app.log
ps -p 1234 -o pid,ppid,user,lstart,stat,comm
readlink /proc/1234/fd/3
stat -Lc '%d:%i %s' /proc/1234/fd/3
cat /proc/1234/io
```

**Interpret** — I’d match the device and inode and look for an FD such as 3w or 3u. That identifies a possible writer. I’d compare growth across samples and check the logging route. Process I/O counters cover all files. A logging daemon may be writing on another service’s behalf.

**Mitigate · C** — If a recent debug switch explains the spike, I’d restore normal verbosity on one source while preserving required logs.

**Rollback** — If important events disappear, restore the last approved level and move the flow to an approved sink with headroom.

**Verify** — I’d emit an approved test event, check its destination and compare bytes per minute and remaining disk time.

**Prevent** — Alert on abnormal growth by source and give temporary debug settings an expiry.

[lsof(8)](https://man7.org/linux/man-pages/man8/lsof.8.html) · [proc_pid_fd(5)](https://man7.org/linux/man-pages/man5/proc_pid_fd.5.html) · [stat(1)](https://man7.org/linux/man-pages/man1/stat.1.html) · [proc_pid_io(5)](https://man7.org/linux/man-pages/man5/proc_pid_io.5.html) · [logrotate(8)](https://man7.org/linux/man-pages/man8/logrotate.8.html) · [readlink(1)](https://man7.org/linux/man-pages/man1/readlink.1.html) · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html)

[Symptoms ↑](#symptoms)

## Case L409

**Stop a respawning worker** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l409)

I’d establish who owns the workload, whether requests are in flight and which controller is responsible for the desired worker count.

**R · Inspect**

```bash
pgrep -x worker
ps -p 1234 -o pid,ppid,user,lstart,stat,comm
cat /proc/1234/cgroup
systemctl show worker.service -p MainPID -p Restart -p NRestarts -p TriggeredBy
```

**Interpret** — A different PID or start time suggests replacement. I’d check the service, timer, socket or orchestrator. The same PID in D suggests an outstanding wait. A zombie has already exited.

**Mitigate · C** — I’d drain intake and request a graceful stop through the owning manager with authorization. For an unmanaged lab process I control, I’d verify identity and use TERM, then wait for cleanup.

**Rollback** — If queue age or customer errors rise beyond the agreed limit, restore the previous desired count using the manager and reconcile incomplete jobs.

**Verify** — I’d confirm no unexpected respawn across the next trigger, no lost acknowledgements and healthy remaining workers.

**Prevent** — Document the actual owner, stop procedure, drain timeout and retry semantics.

[pgrep(1)](https://man7.org/linux/man-pages/man1/pgrep.1.html) · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html) · [kill(2)](https://man7.org/linux/man-pages/man2/kill.2.html) · [signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html) · [systemd.kill](https://www.freedesktop.org/software/systemd/man/latest/systemd.kill.html) · [systemctl](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) · [E18](../research/INTERVIEW-EXPERIENCES.md#e18) · [wait(2)](https://man7.org/linux/man-pages/man2/wait.2.html)

[Symptoms ↑](#symptoms)

## Case L410

**Startup fails with 203/EXEC** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l410)

I’d pause rollout and compare the failed unit with the last successful release before editing anything.

**R · Inspect**

```bash
systemctl show api.service -p User -p ExecMainStatus -p FragmentPath
journalctl -u api.service -b -n 30 --no-pager
namei -l /srv/app/bin/start
findmnt -T /srv/app/bin/start
```

**Interpret** — 203/EXEC points to failure executing the configured program. I’d check the effective command, path traversal, executable mode, interpreter and noexec options. A missing loader can produce a confusing missing-file error.

**Mitigate · C** — I’d redeploy a known-good executable and unit pair to one drained host and reload the manager only if its unit definition changed.

**Rollback** — If the older binary cannot use the current data or configuration, keep that host drained and use the compatible recovery release.

**Verify** — I’d verify a clean start, stable PID, correct build identifier and a successful request.

**Prevent** — Exercise the packaged entry point under the real service identity in staging.

[systemd.service](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html) · [systemctl](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [systemd.exec](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html) · [execve(2)](https://man7.org/linux/man-pages/man2/execve.2.html) · [ld.so(8)](https://man7.org/linux/man-pages/man8/ld.so.8.html)

[Symptoms ↑](#symptoms)

## Case L411

**Timer triggers but backup runs once** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l411)

I’d establish the last restorable backup and compare the timer’s last trigger with the service’s last actual start.

**R · Inspect**

```bash
systemctl list-timers --all --no-pager
systemctl show backup.service -p Type -p RemainAfterExit -p ActiveState -p SubState -p Result
journalctl -u backup.service -b -n 40 --no-pager
```

**Interpret** — A timer doesn’t restart a unit that is already active. A successful oneshot with RemainAfterExit=yes can stay active after its command ends. An actually running backup could also be taking longer than its interval.

**Mitigate · C** — For the completed oneshot I’d canary a reviewed unit that returns to inactive after success. I’d protect against overlapping manual jobs and arrange one supervised catch-up if needed.

**Rollback** — Restore the unit definition if lifecycle or cleanup changes break the job. Maintain one verified backup path while correcting the schedule.

**Verify** — I’d confirm two successive scheduled starts, distinct completed outputs and a successful sample restore.

**Prevent** — Alert on the age of the last restorable artifact and test a second timer cycle.

[systemd.timer](https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html) · [systemd.service](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html) · [systemctl](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html)

[Symptoms ↑](#symptoms)

## Case L412

**SSH key rejected** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l412)

I’d keep an existing admin session open and confirm the intended account, host identity and last successful key change.

**R · Inspect**

```bash
journalctl -u ssh.service -b -n 40 --no-pager
namei -l /home/deploy/.ssh/authorized_keys
id deploy
```

**Interpret** — An authentication refusal means I reached an SSH server. I’d correlate the client’s offered public key fingerprint with the server reason and the actual authorized key source. Some systems log under sshd or use a central identity service.

**Mitigate · C** — For a confirmed ownership regression I’d restore the approved owner and narrow permissions through configuration management. I’d keep all authentication checks enabled.

**Rollback** — If a second session still fails or access widens, revert the exact metadata change from the working session and involve the access owner.

**Verify** — I’d verify a fresh login with the intended identity and check that the accepted key matches the change record.

**Prevent** — Test key rotations before retiring old access and maintain an audited recovery channel.

[sshd_config](https://man.openbsd.org/sshd_config) · [sshd](https://man.openbsd.org/sshd) · [ssh(1)](https://man7.org/linux/man-pages/man1/ssh.1.html) · [path_resolution(7)](https://man7.org/linux/man-pages/man7/path_resolution.7.html) · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html)

[Symptoms ↑](#symptoms)

## Case L413

**Emergency mode after fstab edit** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l413)

I’d use authorized console access and establish whether the missing filesystem holds application data or is optional.

**R · Inspect**

```bash
systemctl --failed --no-pager
journalctl -b -p err -n 50 --no-pager
lsblk -f
findmnt --verify --verbose
```

**Interpret** — I’d compare the failing mount unit and configured UUID with the attached filesystem. A typo, late device and damaged volume require different fixes. I’d avoid starting any writer on an empty mount point.

**Mitigate · C** — For a proven typo I’d preserve the bad entry, restore the validated mapping through the recovery procedure and test that specific mount before starting dependents.

**Rollback** — If the filesystem identity or contents differ, keep applications stopped and revert the edit. Escalate to the volume owner.

**Verify** — I’d verify the source device, expected records and service operation, then confirm the next controlled boot.

**Prevent** — Validate fstab in image tests and protect required paths with explicit mount dependencies.

[fstab(5)](https://man7.org/linux/man-pages/man5/fstab.5.html) · [systemd.mount](https://www.freedesktop.org/software/systemd/man/latest/systemd.mount.html) · [bootup](https://www.freedesktop.org/software/systemd/man/latest/bootup.html) · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [lsblk(8)](https://man7.org/linux/man-pages/man8/lsblk.8.html) · [E17](../research/INTERVIEW-EXPERIENCES.md#e17) · [findmnt(8)](https://man7.org/linux/man-pages/man8/findmnt.8.html)

[Symptoms ↑](#symptoms)

## Case L414

**Read-only database path** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l414)

I’d stop the rollout and protect data integrity. I need to know whether the read-only view is deliberate or a storage failure.

**R · Inspect**

```bash
findmnt -T /srv/db -o TARGET,SOURCE,FSTYPE,OPTIONS
journalctl -k -b -n 60 --no-pager
cat /proc/1234/mountinfo
```

**Interpret** — A read-only service view with a writable host mount suggests isolation policy. New device errors and filesystem warnings point toward a storage incident. A forced writable remount can compound damage.

**Mitigate · C** — I’d fence the affected writer and use a verified healthy replica through the database failover procedure. Offline repair is a separate X decision for the storage owner.

**Rollback** — If replica freshness or fencing is uncertain, pause writes. Fail back only after consistency checks and explicit ownership transfer.

**Verify** — I’d verify a single active writer, a committed test transaction and no new I/O errors.

**Prevent** — Alert on mount changes and rehearse fenced failover and restore.

[findmnt(8)](https://man7.org/linux/man-pages/man8/findmnt.8.html) · [dmesg(1)](https://man7.org/linux/man-pages/man1/dmesg.1.html) · [fsck(8)](https://man7.org/linux/man-pages/man8/fsck.8.html) · [ext4 journal](https://docs.kernel.org/filesystems/ext4/journal.html) · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html)

[Symptoms ↑](#symptoms)

## Case L415

**Busy mount** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l415)

I’d confirm the intended mount, namespace, application owner and whether new users are still entering the path.

**R · Inspect**

```bash
findmnt -R /srv/data
```

**P · Scoped probe**

```bash
fuser -vmM /srv/data
```

**Interpret** — I’d check nested mounts and identify processes using a file, working directory or mapping on the filesystem. Even an operator’s shell can pin it. Limited privileges can hide other users.

**Mitigate · C** — I’d ask owners to move shells away and drain services in dependency order. I’d retry a normal unmount only when all known consumers have released it.

**Rollback** — If a critical consumer remains, abort maintenance and restore drained services against the verified original mount. Avoid forced or lazy detachment as a shortcut.

**Verify** — I’d check the mount table in the relevant namespace and test data access after the planned remount.

**Prevent** — Include mount users and dependency order in the maintenance checklist.

[findmnt(8)](https://man7.org/linux/man-pages/man8/findmnt.8.html) · [fuser(1)](https://man7.org/linux/man-pages/man1/fuser.1.html) · [umount(8)](https://man7.org/linux/man-pages/man8/umount.8.html) · [proc_pid_cwd(5)](https://man7.org/linux/man-pages/man5/proc_pid_cwd.5.html)

[Symptoms ↑](#symptoms)

## Case L416

**Cannot fork** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l416)

I’d preserve an existing shell and identify whether one service, one real UID or the entire host has stopped creating tasks.

**R · Inspect**

```bash
cat /proc/1234/limits
grep -E 'Threads|Uid' /proc/1234/status
cat /sys/fs/cgroup/example/pids.{current,max,events}
systemctl show worker.service -p TasksCurrent -p TasksMax
```

**Interpret** — A rising max event at a cgroup boundary supports a task limit. Threads count too. I’d check ancestor groups, per-user process limits and system ceilings before assuming memory pressure.

**Mitigate · C** — I’d stop new intake at the scheduler and canary a bounded worker pool on available capacity. I’d preserve a management path.

**Rollback** — Restore the previous pool policy if recovery stalls while maintaining safe admission control.

**Verify** — I’d confirm successful worker creation, stable task counts and a draining backlog over a full job cycle.

**Prevent** — Budget threads as well as processes and alert on task headroom.

[cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [getrlimit(2)](https://man7.org/linux/man-pages/man2/getrlimit.2.html) · [systemd.resource-control](https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html) · [proc_pid_status(5)](https://man7.org/linux/man-pages/man5/proc_pid_status.5.html) · [fork(2)](https://man7.org/linux/man-pages/man2/fork.2.html)

[Symptoms ↑](#symptoms)

## Case L417

**Watch creation returns ENOSPC** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l417)

I’d verify which syscall failed and whether multiple watch-heavy processes share one real user ID.

**R · Inspect**

```bash
cat /proc/sys/fs/inotify/max_user_watches
cat /proc/sys/fs/inotify/max_user_instances
```

**P · Scoped probe**

```bash
grep -c '^inotify' /proc/1234/fdinfo/7
```

**Interpret** — I’d first identify an inotify descriptor. Its records show watches on that instance only. ENOSPC can indicate the per-user watch limit or a kernel allocation failure. The instance count is a separate constraint.

**Mitigate · C** — I’d exclude generated trees from the watcher and canary a single reconciled instance. I’d increase shared limits only after estimating memory cost.

**Rollback** — Restore the old watch scope if required updates disappear and perform a bounded rescan of missed paths.

**Verify** — I’d confirm a controlled file change is detected once, creation succeeds and the watch count remains stable.

**Prevent** — Track watcher growth per user and test event overflow recovery.

[inotify(7)](https://man7.org/linux/man-pages/man7/inotify.7.html) · [inotify_add_watch(2)](https://man7.org/linux/man-pages/man2/inotify_add_watch.2.html) · [Filesystem settings](https://docs.kernel.org/admin-guide/sysctl/fs.html) · [proc_pid_fdinfo(5)](https://man7.org/linux/man-pages/man5/proc_pid_fdinfo.5.html) · [proc_pid_fd(5)](https://man7.org/linux/man-pages/man5/proc_pid_fd.5.html)

[Symptoms ↑](#symptoms)

## Case L418

**Socket listens after service stop** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l418)

I’d identify whether a supervisor or an application owns the listening socket before reporting a failed maintenance stop.

**R · Inspect**

```bash
ss -ltnp 'sport = :8080'
systemctl list-sockets --no-pager
systemctl show api.socket -p ActiveState -p Triggers
systemctl show api.service -p TriggeredBy -p MainPID
```

**Interpret** — A systemd socket unit can keep listening while the service is inactive and activate a worker on demand. A successful connection alone doesn’t prove a request completed. I’d check for another listener or proxy if no socket unit matches.

**Mitigate · C** — If maintenance requires quiescence, I’d drain traffic and coordinate both the activation source and its service through the owner’s procedure.

**Rollback** — Restore the prior socket and service activation policy in the documented order if healthy peer capacity drops below the agreed margin.

**Verify** — I’d check the expected listener state during maintenance and verify a fresh request triggers the correct build after restoration.

**Prevent** — Document socket units, their targets and a tested maintenance sequence.

[systemd.socket](https://www.freedesktop.org/software/systemd/man/latest/systemd.socket.html) · [ss(8)](https://man7.org/linux/man-pages/man8/ss.8.html) · [systemctl](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) · [systemd.service](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html)

[Symptoms ↑](#symptoms)

## Case L419

**Log gap** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l419)

I’d record the missing interval in UTC and determine whether local events, forwarded events or both are absent.

**R · Inspect**

```bash
journalctl --list-boots
journalctl --disk-usage
journalctl -u api.service --utc --since '1 hour ago' -n 40 --no-pager
systemctl show api.service -p StandardOutput -p StandardError
```

**Interpret** — I’d check the service’s actual sink, reader access, previous boot, rate-limit notices and retention. Local records with a remote gap point to forwarding. A changed stdout destination points to the unit or application.

**Mitigate · C** — I’d repair the confirmed routing change on one instance and preserve buffered records before replaying through a deduplicating path.

**Rollback** — Revert routing if delivery duplicates or queues grow. Mark any unrecoverable interval explicitly.

**Verify** — I’d follow a harmless test request ID from source to destination and measure ingestion delay.

**Prevent** — Monitor log freshness, dropped entries and forwarder backlog separately.

[journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [journald.conf](https://www.freedesktop.org/software/systemd/man/latest/journald.conf.html) · [systemd-journald.service(8)](https://man7.org/linux/man-pages/man8/systemd-journald.service.8.html)

[Symptoms ↑](#symptoms)

## Case L420

**One tenant cannot upload** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l420)

I’d capture the failing path, exact error and storage identity. Several application tenants may share one operating-system account.

**R · Inspect**

```bash
findmnt -T /srv/uploads
df -hi /srv/uploads
id uploader
quota -s -u uploader
```

**Interpret** — EDQUOT points toward a quota. I’d check user, group and project quotas where supported and compare the application’s own tenant limit. An ordinary access error would send me back to permissions.

**Mitigate · C** — If approved retention fell behind I’d pause the producer and move new writes to an approved destination. I’d request temporary quota relief only with capacity and ownership confirmed.

**Rollback** — Undo temporary routing after reconciling objects. Remove quota relief only after usage falls safely below the previous ceiling.

**Verify** — I’d verify a tenant upload and read-back, healthy peer usage and quota headroom.

**Prevent** — Monitor storage and object limits per tenant as well as whole-volume capacity.

[df(1)](https://man7.org/linux/man-pages/man1/df.1.html) · [findmnt(8)](https://man7.org/linux/man-pages/man8/findmnt.8.html) · [quota(1)](https://man7.org/linux/man-pages/man1/quota.1.html) · [inode(7)](https://man7.org/linux/man-pages/man7/inode.7.html) · [E19](../research/INTERVIEW-EXPERIENCES.md#e19)

[Symptoms ↑](#symptoms)

## Case L421

**Administrator cannot replace file** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l421)

I’d get the exact failing operation and error. Replacing a directory entry has different requirements from modifying its existing contents.

**R · Inspect**

```bash
namei -l /etc/app/api.conf
getfacl /etc/app
lsattr -d /etc/app /etc/app/api.conf
findmnt -T /etc/app/api.conf
```

**Interpret** — On supporting filesystems an i flag indicates immutability. An append-only flag also changes permitted operations. I’d distinguish these from a policy denial, read-only bind or restricted administrative context.

**Mitigate · C** — I’d confirm whether the protection is intentional and use the owning team’s controlled update path. An unexpected flag on a sensitive file warrants investigation.

**Rollback** — If validation fails, restore the known-good version and recorded protection through that procedure. Escalate unexplained changes.

**Verify** — I’d confirm expected content and attributes, application reload and rejection of unauthorized changes.

**Prevent** — Record intentional protections alongside deployment metadata and test replacement during release validation.

[lsattr(1)](https://man7.org/linux/man-pages/man1/lsattr.1.html) · [chattr(1)](https://man7.org/linux/man-pages/man1/chattr.1.html) · [findmnt(8)](https://man7.org/linux/man-pages/man8/findmnt.8.html) · [acl(5)](https://www.man7.org/linux/man-pages/man5/acl.5.html) · [E19](../research/INTERVIEW-EXPERIENCES.md#e19)

[Symptoms ↑](#symptoms)

## Case L422

**Stale mount in a service** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l422)

I’d establish which worker handled the request and whether new writes could be going to two locations.

**R · Inspect**

```bash
readlink /proc/1234/ns/mnt
readlink /proc/self/ns/mnt
findmnt -T /srv/data
grep ' /srv/data ' /proc/1234/mountinfo
```

**Interpret** — Different namespace IDs justify comparing actual mount sources and roots. They do not prove a mismatch. If both views match I’d inspect retained file descriptors, application cache and replica routing.

**Mitigate · C** — If the worker sees a stale bind I’d stop writes there, reconcile divergent data with its owner and recreate one worker with the intended mount.

**Rollback** — If the data sets differ unexpectedly, keep both preserved and block writes until the authoritative copy is established.

**Verify** — I’d compare a known record and device identity from the worker’s view and check a controlled write through the intended path.

**Prevent** — Make mount readiness and data identity part of service startup checks.

[mount_namespaces(7)](https://man7.org/linux/man-pages/man7/mount_namespaces.7.html) · [systemd.exec](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html) · [proc_pid_mountinfo(5)](https://man7.org/linux/man-pages/man5/proc_pid_mountinfo.5.html) · [findmnt(8)](https://man7.org/linux/man-pages/man8/findmnt.8.html) · [readlink(1)](https://man7.org/linux/man-pages/man1/readlink.1.html) · [proc_pid_fd(5)](https://man7.org/linux/man-pages/man5/proc_pid_fd.5.html)

[Symptoms ↑](#symptoms)

## Case L423

**RSS grows but heap is flat** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l423)

I’d align process identity, workload, JVM measurements and cgroup memory over the same time interval.

**R · Inspect**

```bash
grep -E 'VmRSS|RssAnon|RssFile|Threads' /proc/1234/status
cat /sys/fs/cgroup/example/memory.stat
```

**P · Scoped probe**

```bash
cat /proc/1234/smaps_rollup
```

**Interpret** — I’d separate anonymous and file-backed growth, changing thread counts and other processes in the group. A growing mapping or native allocator can increase RSS while managed heap stays stable. I’d compare equal workload cycles.

**Mitigate · C** — If native growth correlates with new concurrency, I’d cap intake on a canary and collect approved runtime memory diagnostics in staging.

**Rollback** — Restore the previous build or pool settings if memory continues growing or backlog breaches its bound.

**Verify** — I’d verify stable post-load memory, service latency and cgroup headroom across repeated cycles.

**Prevent** — Track heap, native memory, threads and total workload charge together.

[proc_meminfo(5)](https://man7.org/linux/man-pages/man5/proc_meminfo.5.html) · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [proc_pid_smaps(5)](https://man7.org/linux/man-pages/man5/proc_pid_smaps.5.html) · [pidstat(1)](https://man7.org/linux/man-pages/man1/pidstat.1.html)

[Symptoms ↑](#symptoms)

## Case L424

**High VM steal time** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l424)

I’d compare an affected VM and a healthy peer at the same workload and release version.

**R · Inspect**

```bash
vmstat 1 6
grep '^cpu ' /proc/stat
cat /sys/fs/cgroup/example/cpu.stat
```

**Interpret** — Sustained steal time suggests virtual CPU time unavailable to the guest while the hypervisor serves other work. I’d compare with provider metrics and quota throttling. A single historic sample doesn’t establish contention.

**Mitigate · C** — If the pattern is isolated to one host, I’d shift a limited share to verified spare capacity and request a placement investigation.

**Rollback** — If peer latency rises I’d stop shifting, shed nonessential load and restore only healthy targets.

**Verify** — I’d verify lower tail latency under comparable load and sustained improvement in CPU availability.

**Prevent** — Graph steal, guest CPU demand and throttling separately by instance.

[vmstat(8)](https://www.man7.org/linux/man-pages/man8/vmstat.8.html) · [proc_stat(5)](https://man7.org/linux/man-pages/man5/proc_stat.5.html) · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html)

[Symptoms ↑](#symptoms)

## Case L425

**Repeated native crashes** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l425)

I’d pause the rollout, identify the affected build and check whether repeated crash dumps threaten disk capacity.

**R · Inspect**

```bash
systemctl show worker.service -p Result -p ExecMainCode -p ExecMainStatus -p NRestarts
journalctl -u worker.service -b -n 30 --no-pager
coredumpctl --since '15 min ago' --no-pager list worker
```

**Interpret** — I’d align the signal and executable with the launch time. Several crashes on one input suggest a reproducible path. Multiple unrelated programs failing on one host would broaden the investigation.

**Mitigate · C** — I’d isolate failing work, preserve restricted crash metadata and send compatible jobs to the known-good build. I’d reproduce the fault using sanitized input.

**Rollback** — If jobs already changed format, stop replay and hold incompatible work until a compatible build is available.

**Verify** — I’d verify successful processing of a safe reproducer, stable restart counts and no duplicate side effects.

**Prevent** — Store symbols by build, cap core retention and add a regression case.

[journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [systemd.service](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html) · [coredumpctl(1)](https://man7.org/linux/man-pages/man1/coredumpctl.1.html) · [core(5)](https://man7.org/linux/man-pages/man5/core.5.html)

[Symptoms ↑](#symptoms)

## Case L426

**Duplicate scheduled jobs** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l426)

I’d identify the source host, job IDs and data ranges before assuming both files represent successful independent runs.

**R · Inspect**

```bash
systemctl list-timers --all --no-pager
journalctl -u backup.service -b -n 40 --no-pager
crontab -l
```

**Interpret** — I’d compare the calendar, timer catch-up behavior, remaining system crontabs and other hosts. Two distinct starts point toward overlap. One start with two objects points to application retries or naming.

**Mitigate · C** — I’d retain both artifacts, validate one recovery point and retire the confirmed duplicate trigger through the schedule owner.

**Rollback** — If the retained trigger misses its next run, restore exactly one previous schedule and supervise a safe catch-up.

**Verify** — I’d verify one run for the next interval and restore a sample from its output.

**Prevent** — Use a unique interval key, explicit scheduler ownership and a shared lock where appropriate.

[systemd.timer](https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html) · [timedatectl](https://www.freedesktop.org/software/systemd/man/latest/timedatectl.html) · [flock(1)](https://man7.org/linux/man-pages/man1/flock.1.html) · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [crontab(1)](https://man7.org/linux/man-pages/man1/crontab.1.html) · [crontab(5)](https://man7.org/linux/man-pages/man5/crontab.5.html)

[Symptoms ↑](#symptoms)

## Case L427

**Missing executable interpreter** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l427)

I’d verify the exact image, architecture and path from the failing process’s environment.

**R · Inspect**

```bash
uname -m
namei -l /opt/app/server
stat /opt/app/server
readelf -l /opt/app/server
```

**Interpret** — If the path resolves I’d use the program headers from the trusted artifact in build tooling. If PT_INTERP names a loader absent from the target root, exec can return ENOENT. A static executable may have no interpreter. Wrong architecture often produces a different execution error.

**Mitigate · C** — I’d rebuild from a compatible base with the required interpreter and test the packaged artifact in isolation. I’d avoid running ldd on untrusted files.

**Rollback** — If the rebuilt image fails its startup check, retain the last compatible release and stop promotion.

**Verify** — I’d confirm actual execution under the intended identity, the build version and a successful request.

**Prevent** — Run image-level startup tests on each target architecture.

[execve(2)](https://man7.org/linux/man-pages/man2/execve.2.html) · [ld.so(8)](https://man7.org/linux/man-pages/man8/ld.so.8.html) · [ldd(1)](https://man7.org/linux/man-pages/man1/ldd.1.html) · [uname(1)](https://man7.org/linux/man-pages/man1/uname.1.html) · [GNU readelf](https://sourceware.org/binutils/docs/binutils/readelf.html) · [elf(5)](https://man7.org/linux/man-pages/man5/elf.5.html) · [path_resolution(7)](https://man7.org/linux/man-pages/man7/path_resolution.7.html)

[Symptoms ↑](#symptoms)

## Case L428

**Slow API during exports** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l428)

I’d overlay request latency, export schedule and the mapping between application paths and their backing devices.

**R · Inspect**

```bash
iostat -xz 1 5
pidstat -d 1 5
cat /proc/pressure/io
findmnt -T /srv/export
```

**Interpret** — I’d compare later await and queue samples with export write rates and stall time. I’d verify that database and export share a bottleneck. A distant network mount or a database lock needs different evidence.

**Mitigate · C** — With approval I’d lower export concurrency for one interval while keeping normal traffic and observe whether latency follows.

**Rollback** — Restore the prior export policy if the API is unchanged or the backup window is threatened. Investigate the competing dependency.

**Verify** — I’d confirm the API meets its latency objective and the export still finishes with a valid output.

**Prevent** — Budget background I/O and rehearse recovery within the backup window.

[iostat(1)](https://man7.org/linux/man-pages/man1/iostat.1.html) · [vmstat(8)](https://www.man7.org/linux/man-pages/man8/vmstat.8.html) · [Linux PSI](https://docs.kernel.org/accounting/psi.html) · [proc_pid_io(5)](https://man7.org/linux/man-pages/man5/proc_pid_io.5.html) · [pidstat(1)](https://man7.org/linux/man-pages/man1/pidstat.1.html) · [findmnt(8)](https://man7.org/linux/man-pages/man8/findmnt.8.html)

[Symptoms ↑](#symptoms)

## Case L429

**Throughput falls with more workers** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l429)

I’d compare completion rate, retries and concurrency before and after the change under similar incoming demand.

**R · Inspect**

```bash
vmstat 1 5
pidstat -w -p 1234 1 5
cat /sys/fs/cgroup/example/cpu.stat
cat /proc/pressure/cpu
```

**Interpret** — Rising context switches and throttling together with flat completions suggest scheduling overhead. Sleeping workers and a saturated connection pool suggest downstream limits instead. I’d look at useful completions per second.

**Mitigate · C** — I’d step down concurrency on one worker group with bounded intake and measure both queue age and dependency latency.

**Rollback** — If useful throughput falls further, reverse that step and shift work only to capacity with verified downstream headroom.

**Verify** — I’d confirm higher successful completion rate, falling oldest-job age and stable error rates over a full batch.

**Prevent** — Load-test a range of pool sizes against downstream limits and document a safe ceiling.

[cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [pidstat(1)](https://man7.org/linux/man-pages/man1/pidstat.1.html) · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html) · [Linux PSI](https://docs.kernel.org/accounting/psi.html)

[Symptoms ↑](#symptoms)

## Case L430

**Unexplained reboot** · [Interview answer](../interview-questions/linux-scenarios-and-tricky.md#l430)

I’d establish the previous boot boundary, user impact and provider event history before trusting a single log source.

**R · Inspect**

```bash
journalctl --list-boots
journalctl -b -1 -n 60 --no-pager
journalctl -k -b -1 -n 40 --no-pager
cat /proc/uptime
```

**Interpret** — Orderly shutdown messages plus a matching change record support maintenance. A panic or watchdog message changes the hypothesis. An abruptly ending journal alone can also reflect lost logs. I’d compare remote telemetry and console records.

**Mitigate · C** — I’d preserve evidence and keep a repeatedly failing host drained while the platform owner investigates. I’d halt a correlated rollout.

**Rollback** — If draining exceeds the redundancy budget I’d provision verified replacement capacity before proceeding. I’d reverse a proven bad change through its recovery plan.

**Verify** — I’d verify boot stability under load, expected mounts and successful service requests, and mark uncertain cause explicitly.

**Prevent** — Retain previous-boot and remote console records and correlate them with maintenance events.

[dmesg(1)](https://man7.org/linux/man-pages/man1/dmesg.1.html) · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [bootup](https://www.freedesktop.org/software/systemd/man/latest/bootup.html) · [proc_uptime(5)](https://man7.org/linux/man-pages/man5/proc_uptime.5.html)

[Symptoms ↑](#symptoms)

[Home](../README.md) · [Concepts](../interview-questions/linux-concepts.md) · [Scenarios and tricky](../interview-questions/linux-scenarios-and-tricky.md) · [Debug](../cheatsheets/linux.md)
