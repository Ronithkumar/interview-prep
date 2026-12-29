# Linux · 55 scenario and tricky questions

[Home](../README.md) · [Concepts](../interview-questions/linux-concepts.md) · [Scenarios and tricky](../interview-questions/linux-scenarios-and-tricky.md) · [Debug](../cheatsheets/linux.md)

[Scenarios · 30](#scenarios) · [Tricky · 25](#tricky) · [Practice labs](#labs) · [Quick revision](../interview-questions/linux-concepts.md#quick-revision)

**Answer in your own voice.** For an unfamiliar incident use “I would”. Give the situation and your immediate task, pick evidence that separates two causes, choose a reversible action, then name the result you would check. For a real story, replace the hypothetical steps and results with what actually happened. [STAR examples](../mock-interviews/STAR.md)

**For a tricky question**, make a prediction before opening the answer. State the condition that could reverse it. P0 covers essentials, P1 practical situations and P2 specialist trade-offs. Technical sources are inside each answer. E links point to candidate themes. All cases are original exercises.

## Scenarios

- [P0 · L401 · The API is slow and load has doubled. Is CPU the cause?](#l401)
- [P0 · L402 · A worker exits with 137 while the host has free RAM. How do you prove an OOM kill?](#l402)
- [P0 · L403 · Writes fail after a large log was removed. Why is space still missing?](#l403)
- [P0 · L404 · There are free gigabytes but no new files can be created. What next?](#l404)
- [P0 · L405 · A service fails with permission denied after deployment. How do you isolate it?](#l405)
- [P1 · L406 · The host barely responds and many processes show D. What is safe to do?](#l406)
- [P1 · L407 · Why does an API stop accepting sockets with too many open files?](#l407)
- [P0 · L408 · A log grows by 2 GB every hour. Which process is writing it?](#l408)
- [P0 · L409 · You stop a noisy worker and it immediately comes back. How do you stop it safely?](#l409)
- [P0 · L410 · The new release fails with systemd status 203/EXEC. Where do you start?](#l410)
- [P0 · L411 · The backup timer keeps elapsing but the service ran only once. Why?](#l411)
- [P0 · L412 · One deployment user gets SSH publickey denied while teammates can log in. What next?](#l412)
- [P0 · L413 · After an fstab edit the VM boots into emergency mode. How do you recover?](#l413)
- [P1 · L414 · A database reports Read-only file system even though space is available. What now?](#l414)
- [P1 · L415 · A planned unmount returns target is busy. What do you check before maintenance?](#l415)
- [P1 · L416 · A worker reports fork failed with Resource temporarily unavailable. Is RAM the cause?](#l416)
- [P1 · L417 · A development agent reports ENOSPC from inotify_add_watch but df is healthy. What ran out?](#l417)
- [P1 · L418 · The API is stopped but its port still accepts connections. Is the service still running?](#l418)
- [P1 · L419 · A service is running but the last hour of its logs has vanished. How do you narrow the gap?](#l419)
- [P0 · L420 · One tenant cannot upload files while everyone else can. Blocks and inodes are available. What next?](#l420)
- [P1 · L421 · Even an administrator cannot replace one configuration file. The filesystem is writable. Why?](#l421)
- [P1 · L422 · The host sees a newly mounted volume but the API still reads yesterday’s data. What would you compare?](#l422)
- [P1 · L423 · A Java process grows in RSS while its heap graph is flat. Is it leaking?](#l423)
- [P1 · L424 · Latency rises on just one VM and vmstat shows high st. Is the application at fault?](#l424)
- [P1 · L425 · A new worker repeatedly exits with SIGSEGV. How do you keep evidence while restoring service?](#l425)
- [P1 · L426 · Two backups were created after migrating from cron to a timer. How do you prove why?](#l426)
- [P1 · L427 · A trusted ELF binary exists in a minimal image but exec returns ENOENT. What is missing?](#l427)
- [P2 · L428 · Nightly exports slow down the API without consuming much CPU. How do you show storage contention?](#l428)
- [P1 · L429 · The queue keeps growing but adding more workers decreases throughput. How would you investigate?](#l429)
- [P2 · L430 · A host rebooted overnight. How do you distinguish maintenance, a crash and loss of power?](#l430)

## L401

**The API is slow and load has doubled. Is CPU the cause?**

<details><summary>P0 · STAR answer and recovery check</summary>

**Situation and task**

I’d confirm which replicas are slow, what changed and how much CPU each can use. The immediate task is to separate runnable work from blocked work.

**Action**

I’d read the later vmstat rows. A sustained run queue above capacity with little idle CPU points toward compute pressure. Many blocked tasks with idle CPU send me to storage or other waits. I’d confirm a hot process with fresh samples.

If a new batch job is consuming the budget, I’d pause its intake through its scheduler or reduce concurrency on one worker.

**Result to verify**

I’d replay the affected operation and compare p95 latency, throughput and backlog with a healthy replica.

**Rollback boundary**

I’d restore the prior concurrency if the queue misses its recovery target or the API does not improve.

**Follow-up — What if only one CPU is saturated?**

I’d inspect thread-level samples and CPU affinity. An idle host can hide a single-threaded bottleneck, so I’d compare that thread’s work with request latency.

**Prevent recurrence**

Set concurrency budgets and alert on service latency alongside saturation.

[Commands and interpretation](../cheatsheets/linux.md#case-l401)

Original scenario · [proc_loadavg(5)](https://man7.org/linux/man-pages/man5/proc_loadavg.5.html) · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html) · [vmstat(8)](https://www.man7.org/linux/man-pages/man8/vmstat.8.html) · [top(1)](https://man7.org/linux/man-pages/man1/top.1.html) · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)

</details>

[Scenarios ↑](#scenarios)

## L402

**A worker exits with 137 while the host has free RAM. How do you prove an OOM kill?**

<details><summary>P0 · STAR answer and recovery check</summary>

**Situation and task**

I’d identify the exact worker, cgroup version and termination time. A supervisor or operator can also cause a forced exit.

**Action**

I’d correlate kernel messages with a rise in oom_kill for the affected cgroup and check local and ancestor limits. Exit 137 alone is inconclusive. A replacement process may belong to a new group.

If memory grows with concurrency, I’d cap worker intake on a canary and investigate retained memory. I’d increase limits only with verified headroom.

**Result to verify**

I’d verify stable memory under representative load, no new kills and a shrinking queue.

**Rollback boundary**

Restore the previous worker settings if throughput collapses and shift demand to proven capacity.

**Follow-up — The worker is gone. Can you read its proc files?**

No. I’d use retained kernel, runtime and cgroup history. I’d label a replacement worker’s counters separately and avoid assigning its limits to the original without evidence.

**Prevent recurrence**

Retain per-workload termination reasons and test peak memory during load tests.

[Commands and interpretation](../cheatsheets/linux.md#case-l402)

Original scenario · [proc_meminfo(5)](https://man7.org/linux/man-pages/man5/proc_meminfo.5.html) · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [vmstat(8)](https://www.man7.org/linux/man-pages/man8/vmstat.8.html) · [signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html)

</details>

[Scenarios ↑](#scenarios)

## L403

**Writes fail after a large log was removed. Why is space still missing?**

<details><summary>P0 · STAR answer and recovery check</summary>

**Situation and task**

I’d confirm the failing mount and whether the error concerns blocks, inodes or a quota. The goal is to recover space without losing active data.

**Action**

If blocks are full but visible files are small, I’d match an unlinked descriptor’s device and size to the affected filesystem. Without that evidence I’d check inaccessible trees, snapshots and reserved space.

For a confirmed deleted log I’d preserve required evidence, then use the application’s documented log-reopen procedure on one instance.

**Result to verify**

I’d check that the descriptor is gone, space recovered and fresh logs reach the correct file.

**Rollback boundary**

If logging fails, restore the previous logging configuration and redirect to an approved sink. Reopening cannot resurrect deleted content.

**Follow-up — What if there is no deleted descriptor?**

I’d confirm the same mount and permissions, then look for hidden files beneath another mount, snapshots and filesystem reservations. A partial du scan can also undercount.

**Prevent recurrence**

Test rotation and log reopening together. Alert on growth and remaining time to exhaustion.

[Commands and interpretation](../cheatsheets/linux.md#case-l403)

Original scenario · [df(1)](https://man7.org/linux/man-pages/man1/df.1.html) · [du(1)](https://man7.org/linux/man-pages/man1/du.1.html) · [unlink(2)](https://man7.org/linux/man-pages/man2/unlink.2.html) · [lsof(8)](https://man7.org/linux/man-pages/man8/lsof.8.html) · [findmnt(8)](https://man7.org/linux/man-pages/man8/findmnt.8.html) · [E8](../research/INTERVIEW-EXPERIENCES.md#e8)

</details>

[Scenarios ↑](#scenarios)

## L404

**There are free gigabytes but no new files can be created. What next?**

<details><summary>P0 · STAR answer and recovery check</summary>

**Situation and task**

I’d ask for the exact error, path and writer. A quota or inode shortage can look like a full disk.

**Action**

If IFree is zero on the target mount, I’d narrow the scan to the suspected producer. If inodes remain, I’d check quotas and whether the application writes through a different mount.

I’d stop the runaway producer and redirect new disposable work to an approved volume. Cleanup of confirmed expired data is X and requires its own recovery plan.

**Result to verify**

I’d confirm inode headroom, a successful application write and a normal creation rate.

**Rollback boundary**

I’d restore the prior target once capacity is healthy. If data must be recovered I’d use the validated backup.

**Follow-up — There are millions of inodes free. What changes?**

I’d capture the syscall and errno. User or project quotas, filesystem metadata limits and a full application-specific temporary path now move up the list.

**Prevent recurrence**

Monitor both capacity dimensions and enforce retention for caches and spools.

[Commands and interpretation](../cheatsheets/linux.md#case-l404)

Original scenario · [df(1)](https://man7.org/linux/man-pages/man1/df.1.html) · [du(1)](https://man7.org/linux/man-pages/man1/du.1.html) · [inode(7)](https://man7.org/linux/man-pages/man7/inode.7.html) · [quota(1)](https://man7.org/linux/man-pages/man1/quota.1.html) · [E19](../research/INTERVIEW-EXPERIENCES.md#e19)

</details>

[Scenarios ↑](#scenarios)

## L405

**A service fails with permission denied after deployment. How do you isolate it?**

<details><summary>P0 · STAR answer and recovery check</summary>

**Situation and task**

I’d compare the failing unit and last good deployment, identify its effective user and find the exact operation that failed.

**Action**

I’d check parent search permissions, group membership and ACL masks. If those allow access, I’d inspect the unit sandbox, mount flags and security-policy denials. A successful root test would hide the problem.

If packaging changed the group, I’d restore the expected group and narrow access through the deployment definition on one host.

**Result to verify**

I’d check that the service reads its file, an unrelated identity stays denied and a real request succeeds.

**Rollback boundary**

Revert the package or permission change from the recorded manifest if access expands unexpectedly or the service still fails.

**Follow-up — Why did a shell test as the service account succeed?**

A unit may have a private mount view, additional groups or a different security profile. I’d compare the actual process credentials and effective sandbox settings.

**Prevent recurrence**

Test packaging under the runtime identity, including parent directories.

[Commands and interpretation](../cheatsheets/linux.md#case-l405)

Original scenario · [systemctl](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [path_resolution(7)](https://man7.org/linux/man-pages/man7/path_resolution.7.html) · [namei(1)](https://man7.org/linux/man-pages/man1/namei.1.html) · [acl(5)](https://www.man7.org/linux/man-pages/man5/acl.5.html) · [systemd.exec](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html) · [selinux(8)](https://man7.org/linux/man-pages/man8/selinux.8.html) · [Ubuntu AppArmor](https://documentation.ubuntu.com/server/how-to/security/apparmor/)

</details>

[Scenarios ↑](#scenarios)

## L406

**The host barely responds and many processes show D. What is safe to do?**

<details><summary>P1 · STAR answer and recovery check</summary>

**Situation and task**

I’d first preserve the management channel and check provider health and peer metrics. I would avoid launching large scans on a stalled filesystem.

**Action**

I’d correlate blocked tasks with I/O stalls and later device samples. A shared wait channel is a clue. If local devices are quiet I’d check remote storage and kernel events.

If the storage dependency is impaired I’d drain traffic to verified healthy capacity and escalate with the affected volume and timeline.

**Result to verify**

I’d verify progress on the original I/O, recovery of request times and a declining blocked-task count.

**Rollback boundary**

If draining overloads peers I’d reduce nonessential demand and restore only targets that pass health checks.

**Follow-up — No local disk has a long queue. What else could block tasks?**

I’d check NFS or another remote dependency, shared wait channels and kernel records from a safe console. I’d avoid a recursive scan of a potentially stalled path.

**Prevent recurrence**

Monitor storage latency and pressure. Rehearse failover without relying on a login to the affected host.

[Commands and interpretation](../cheatsheets/linux.md#case-l406)

Original scenario · [iostat(1)](https://man7.org/linux/man-pages/man1/iostat.1.html) · [vmstat(8)](https://www.man7.org/linux/man-pages/man8/vmstat.8.html) · [Linux PSI](https://docs.kernel.org/accounting/psi.html) · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html)

</details>

[Scenarios ↑](#scenarios)

## L407

**Why does an API stop accepting sockets with too many open files?**

<details><summary>P1 · STAR answer and recovery check</summary>

**Situation and task**

I’d determine whether one process reports EMFILE or the machine reports ENFILE. The recovery scope differs.

**Action**

I’d compare descriptor counts with the process limit over time. Growth concentrated in sockets after traffic subsides suggests a pool or close-path problem. A machine-wide failure needs wider accounting.

I’d route around the affected worker and canary a corrected connection lifecycle. Blindly raising limits could push the problem to the host.

**Result to verify**

I’d verify new connections succeed and descriptors return toward baseline after a load cycle.

**Rollback boundary**

I’d roll the canary back to the last known-good build and keep the leaking worker out of service if counts keep growing.

**Follow-up — The developer doubled ulimit in a terminal. Why is the service unchanged?**

The existing worker inherited limits from its own launcher. I’d inspect its live limits and unit configuration and still investigate descriptor growth before changing them.

**Prevent recurrence**

Graph per-process descriptor use against its soft limit and test error paths for leaks.

[Commands and interpretation](../cheatsheets/linux.md#case-l407)

Original scenario · [getrlimit(2)](https://man7.org/linux/man-pages/man2/getrlimit.2.html) · [proc_pid_fd(5)](https://man7.org/linux/man-pages/man5/proc_pid_fd.5.html) · [open(2)](https://man7.org/linux/man-pages/man2/open.2.html)

</details>

[Scenarios ↑](#scenarios)

## L408

**A log grows by 2 GB every hour. Which process is writing it?**

<details><summary>P0 · STAR answer and recovery check</summary>

**Situation and task**

I’d establish how fast the target mount is filling and whether I’m looking at the active inode or an old rotated file.

**Action**

I’d match the device and inode and look for an FD such as 3w or 3u. That identifies a possible writer. I’d compare growth across samples and check the logging route. Process I/O counters cover all files. A logging daemon may be writing on another service’s behalf.

If a recent debug switch explains the spike, I’d restore normal verbosity on one source while preserving required logs.

**Result to verify**

I’d emit an approved test event, check its destination and compare bytes per minute and remaining disk time.

**Rollback boundary**

If important events disappear, restore the last approved level and move the flow to an approved sink with headroom.

**Follow-up — Both processes have writable descriptors. How do you distinguish them?**

I’d correlate a harmless known event with the configured logging route. If ambiguity remains, I’d use a short approved trace in a test replica. A writable handle alone cannot attribute a write.

**Prevent recurrence**

Alert on abnormal growth by source and give temporary debug settings an expiry.

[Commands and interpretation](../cheatsheets/linux.md#case-l408)

Original scenario · [lsof(8)](https://man7.org/linux/man-pages/man8/lsof.8.html) · [proc_pid_fd(5)](https://man7.org/linux/man-pages/man5/proc_pid_fd.5.html) · [stat(1)](https://man7.org/linux/man-pages/man1/stat.1.html) · [proc_pid_io(5)](https://man7.org/linux/man-pages/man5/proc_pid_io.5.html) · [logrotate(8)](https://man7.org/linux/man-pages/man8/logrotate.8.html) · [readlink(1)](https://man7.org/linux/man-pages/man1/readlink.1.html) · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html)

</details>

[Scenarios ↑](#scenarios)

## L409

**You stop a noisy worker and it immediately comes back. How do you stop it safely?**

<details><summary>P0 · STAR answer and recovery check</summary>

**Situation and task**

I’d establish who owns the workload, whether requests are in flight and which controller is responsible for the desired worker count.

**Action**

A different PID or start time suggests replacement. I’d check the service, timer, socket or orchestrator. The same PID in D suggests an outstanding wait. A zombie has already exited.

I’d drain intake and request a graceful stop through the owning manager with authorization. For an unmanaged lab process I control, I’d verify identity and use TERM, then wait for cleanup.

**Result to verify**

I’d confirm no unexpected respawn across the next trigger, no lost acknowledgements and healthy remaining workers.

**Rollback boundary**

If queue age or customer errors rise beyond the agreed limit, restore the previous desired count using the manager and reconcile incomplete jobs.

**Follow-up — The PID stayed the same. What changes?**

I’d recheck the start time to exclude reuse and inspect the state. A live draining worker, an uninterruptible wait and an unreaped exit each require different action.

**Prevent recurrence**

Document the actual owner, stop procedure, drain timeout and retry semantics.

[Commands and interpretation](../cheatsheets/linux.md#case-l409)

Original scenario · [pgrep(1)](https://man7.org/linux/man-pages/man1/pgrep.1.html) · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html) · [kill(2)](https://man7.org/linux/man-pages/man2/kill.2.html) · [signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html) · [systemd.kill](https://www.freedesktop.org/software/systemd/man/latest/systemd.kill.html) · [systemctl](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) · [E18](../research/INTERVIEW-EXPERIENCES.md#e18) · [wait(2)](https://man7.org/linux/man-pages/man2/wait.2.html)

</details>

[Scenarios ↑](#scenarios)

## L410

**The new release fails with systemd status 203/EXEC. Where do you start?**

<details><summary>P0 · STAR answer and recovery check</summary>

**Situation and task**

I’d pause rollout and compare the failed unit with the last successful release before editing anything.

**Action**

203/EXEC points to failure executing the configured program. I’d check the effective command, path traversal, executable mode, interpreter and noexec options. A missing loader can produce a confusing missing-file error.

I’d redeploy a known-good executable and unit pair to one drained host and reload the manager only if its unit definition changed.

**Result to verify**

I’d verify a clean start, stable PID, correct build identifier and a successful request.

**Rollback boundary**

If the older binary cannot use the current data or configuration, keep that host drained and use the compatible recovery release.

**Follow-up — The same file starts in your shell. What did that test miss?**

A shell can use another interpreter or environment and see different mounts. I’d compare the exact ExecStart invocation with the runtime identity and namespace.

**Prevent recurrence**

Exercise the packaged entry point under the real service identity in staging.

[Commands and interpretation](../cheatsheets/linux.md#case-l410)

Original scenario · [systemd.service](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html) · [systemctl](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [systemd.exec](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html) · [execve(2)](https://man7.org/linux/man-pages/man2/execve.2.html) · [ld.so(8)](https://man7.org/linux/man-pages/man8/ld.so.8.html)

</details>

[Scenarios ↑](#scenarios)

## L411

**The backup timer keeps elapsing but the service ran only once. Why?**

<details><summary>P0 · STAR answer and recovery check</summary>

**Situation and task**

I’d establish the last restorable backup and compare the timer’s last trigger with the service’s last actual start.

**Action**

A timer doesn’t restart a unit that is already active. A successful oneshot with RemainAfterExit=yes can stay active after its command ends. An actually running backup could also be taking longer than its interval.

For the completed oneshot I’d canary a reviewed unit that returns to inactive after success. I’d protect against overlapping manual jobs and arrange one supervised catch-up if needed.

**Result to verify**

I’d confirm two successive scheduled starts, distinct completed outputs and a successful sample restore.

**Rollback boundary**

Restore the unit definition if lifecycle or cleanup changes break the job. Maintain one verified backup path while correcting the schedule.

**Follow-up — The timer is active. Why is that a weak success metric?**

It says the trigger is scheduled. I need completed jobs and an independently restorable artifact. A timer can stay healthy as usable backup age grows.

**Prevent recurrence**

Alert on the age of the last restorable artifact and test a second timer cycle.

[Commands and interpretation](../cheatsheets/linux.md#case-l411)

Original scenario · [systemd.timer](https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html) · [systemd.service](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html) · [systemctl](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html)

</details>

[Scenarios ↑](#scenarios)

## L412

**One deployment user gets SSH publickey denied while teammates can log in. What next?**

<details><summary>P0 · STAR answer and recovery check</summary>

**Situation and task**

I’d keep an existing admin session open and confirm the intended account, host identity and last successful key change.

**Action**

An authentication refusal means I reached an SSH server. I’d correlate the client’s offered public key fingerprint with the server reason and the actual authorized key source. Some systems log under sshd or use a central identity service.

For a confirmed ownership regression I’d restore the approved owner and narrow permissions through configuration management. I’d keep all authentication checks enabled.

**Result to verify**

I’d verify a fresh login with the intended identity and check that the accepted key matches the change record.

**Rollback boundary**

If a second session still fails or access widens, revert the exact metadata change from the working session and involve the access owner.

**Follow-up — What if the client hangs before authentication?**

I’d switch to checking reachability, the listening endpoint and the handshake stage. Changing authorized_keys cannot repair a missing TCP connection.

**Prevent recurrence**

Test key rotations before retiring old access and maintain an audited recovery channel.

[Commands and interpretation](../cheatsheets/linux.md#case-l412)

Original scenario · [sshd_config](https://man.openbsd.org/sshd_config) · [sshd](https://man.openbsd.org/sshd) · [ssh(1)](https://man7.org/linux/man-pages/man1/ssh.1.html) · [path_resolution(7)](https://man7.org/linux/man-pages/man7/path_resolution.7.html) · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html)

</details>

[Scenarios ↑](#scenarios)

## L413

**After an fstab edit the VM boots into emergency mode. How do you recover?**

<details><summary>P0 · STAR answer and recovery check</summary>

**Situation and task**

I’d use authorized console access and establish whether the missing filesystem holds application data or is optional.

**Action**

I’d compare the failing mount unit and configured UUID with the attached filesystem. A typo, late device and damaged volume require different fixes. I’d avoid starting any writer on an empty mount point.

For a proven typo I’d preserve the bad entry, restore the validated mapping through the recovery procedure and test that specific mount before starting dependents.

**Result to verify**

I’d verify the source device, expected records and service operation, then confirm the next controlled boot.

**Rollback boundary**

If the filesystem identity or contents differ, keep applications stopped and revert the edit. Escalate to the volume owner.

**Follow-up — Why not use nofail everywhere?**

An optional mount can be skipped safely only when its consumers tolerate absence. Otherwise a database can write into an underlying root directory and split its data.

**Prevent recurrence**

Validate fstab in image tests and protect required paths with explicit mount dependencies.

[Commands and interpretation](../cheatsheets/linux.md#case-l413)

Original scenario · [fstab(5)](https://man7.org/linux/man-pages/man5/fstab.5.html) · [systemd.mount](https://www.freedesktop.org/software/systemd/man/latest/systemd.mount.html) · [bootup](https://www.freedesktop.org/software/systemd/man/latest/bootup.html) · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [lsblk(8)](https://man7.org/linux/man-pages/man8/lsblk.8.html) · [E17](../research/INTERVIEW-EXPERIENCES.md#e17) · [findmnt(8)](https://man7.org/linux/man-pages/man8/findmnt.8.html)

</details>

[Scenarios ↑](#scenarios)

## L414

**A database reports Read-only file system even though space is available. What now?**

<details><summary>P1 · STAR answer and recovery check</summary>

**Situation and task**

I’d stop the rollout and protect data integrity. I need to know whether the read-only view is deliberate or a storage failure.

**Action**

A read-only service view with a writable host mount suggests isolation policy. New device errors and filesystem warnings point toward a storage incident. A forced writable remount can compound damage.

I’d fence the affected writer and use a verified healthy replica through the database failover procedure. Offline repair is a separate X decision for the storage owner.

**Result to verify**

I’d verify a single active writer, a committed test transaction and no new I/O errors.

**Rollback boundary**

If replica freshness or fencing is uncertain, pause writes. Fail back only after consistency checks and explicit ownership transfer.

**Follow-up — The host still writes to that filesystem. What does that imply?**

I’d inspect the database process’s own mount table, read-only bind mounts and unit restrictions before escalating to disk repair.

**Prevent recurrence**

Alert on mount changes and rehearse fenced failover and restore.

[Commands and interpretation](../cheatsheets/linux.md#case-l414)

Original scenario · [findmnt(8)](https://man7.org/linux/man-pages/man8/findmnt.8.html) · [dmesg(1)](https://man7.org/linux/man-pages/man1/dmesg.1.html) · [fsck(8)](https://man7.org/linux/man-pages/man8/fsck.8.html) · [ext4 journal](https://docs.kernel.org/filesystems/ext4/journal.html) · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html)

</details>

[Scenarios ↑](#scenarios)

## L415

**A planned unmount returns target is busy. What do you check before maintenance?**

<details><summary>P1 · STAR answer and recovery check</summary>

**Situation and task**

I’d confirm the intended mount, namespace, application owner and whether new users are still entering the path.

**Action**

I’d check nested mounts and identify processes using a file, working directory or mapping on the filesystem. Even an operator’s shell can pin it. Limited privileges can hide other users.

I’d ask owners to move shells away and drain services in dependency order. I’d retry a normal unmount only when all known consumers have released it.

**Result to verify**

I’d check the mount table in the relevant namespace and test data access after the planned remount.

**Rollback boundary**

If a critical consumer remains, abort maintenance and restore drained services against the verified original mount. Avoid forced or lazy detachment as a shortcut.

**Follow-up — The only holder is a shell. Is killing it necessary?**

No. I’d ask the owner to move out of that directory and close any other open handles, then repeat the scoped check.

**Prevent recurrence**

Include mount users and dependency order in the maintenance checklist.

[Commands and interpretation](../cheatsheets/linux.md#case-l415)

Original scenario · [findmnt(8)](https://man7.org/linux/man-pages/man8/findmnt.8.html) · [fuser(1)](https://man7.org/linux/man-pages/man1/fuser.1.html) · [umount(8)](https://man7.org/linux/man-pages/man8/umount.8.html) · [proc_pid_cwd(5)](https://man7.org/linux/man-pages/man5/proc_pid_cwd.5.html)

</details>

[Scenarios ↑](#scenarios)

## L416

**A worker reports fork failed with Resource temporarily unavailable. Is RAM the cause?**

<details><summary>P1 · STAR answer and recovery check</summary>

**Situation and task**

I’d preserve an existing shell and identify whether one service, one real UID or the entire host has stopped creating tasks.

**Action**

A rising max event at a cgroup boundary supports a task limit. Threads count too. I’d check ancestor groups, per-user process limits and system ceilings before assuming memory pressure.

I’d stop new intake at the scheduler and canary a bounded worker pool on available capacity. I’d preserve a management path.

**Result to verify**

I’d confirm successful worker creation, stable task counts and a draining backlog over a full job cycle.

**Rollback boundary**

Restore the previous pool policy if recovery stalls while maintaining safe admission control.

**Follow-up — There are only a few processes. How can a tasks limit be exhausted?**

Threads also consume entries. I’d compare per-process thread counts with current usage across the whole cgroup and its parents.

**Prevent recurrence**

Budget threads as well as processes and alert on task headroom.

[Commands and interpretation](../cheatsheets/linux.md#case-l416)

Original scenario · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [getrlimit(2)](https://man7.org/linux/man-pages/man2/getrlimit.2.html) · [systemd.resource-control](https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html) · [proc_pid_status(5)](https://man7.org/linux/man-pages/man5/proc_pid_status.5.html) · [fork(2)](https://man7.org/linux/man-pages/man2/fork.2.html)

</details>

[Scenarios ↑](#scenarios)

## L417

**A development agent reports ENOSPC from inotify_add_watch but df is healthy. What ran out?**

<details><summary>P1 · STAR answer and recovery check</summary>

**Situation and task**

I’d verify which syscall failed and whether multiple watch-heavy processes share one real user ID.

**Action**

I’d first identify an inotify descriptor. Its records show watches on that instance only. ENOSPC can indicate the per-user watch limit or a kernel allocation failure. The instance count is a separate constraint.

I’d exclude generated trees from the watcher and canary a single reconciled instance. I’d increase shared limits only after estimating memory cost.

**Result to verify**

I’d confirm a controlled file change is detected once, creation succeeds and the watch count remains stable.

**Rollback boundary**

Restore the old watch scope if required updates disappear and perform a bounded rescan of missed paths.

**Follow-up — Why did restarting the agent help only briefly?**

Closing descriptors releases that instance’s watches. If recursive registration grows again or another process shares the same user budget the limit can quickly return.

**Prevent recurrence**

Track watcher growth per user and test event overflow recovery.

[Commands and interpretation](../cheatsheets/linux.md#case-l417)

Original scenario · [inotify(7)](https://man7.org/linux/man-pages/man7/inotify.7.html) · [inotify_add_watch(2)](https://man7.org/linux/man-pages/man2/inotify_add_watch.2.html) · [Filesystem settings](https://docs.kernel.org/admin-guide/sysctl/fs.html) · [proc_pid_fdinfo(5)](https://man7.org/linux/man-pages/man5/proc_pid_fdinfo.5.html) · [proc_pid_fd(5)](https://man7.org/linux/man-pages/man5/proc_pid_fd.5.html)

</details>

[Scenarios ↑](#scenarios)

## L418

**The API is stopped but its port still accepts connections. Is the service still running?**

<details><summary>P1 · STAR answer and recovery check</summary>

**Situation and task**

I’d identify whether a supervisor or an application owns the listening socket before reporting a failed maintenance stop.

**Action**

A systemd socket unit can keep listening while the service is inactive and activate a worker on demand. A successful connection alone doesn’t prove a request completed. I’d check for another listener or proxy if no socket unit matches.

If maintenance requires quiescence, I’d drain traffic and coordinate both the activation source and its service through the owner’s procedure.

**Result to verify**

I’d check the expected listener state during maintenance and verify a fresh request triggers the correct build after restoration.

**Rollback boundary**

Restore the prior socket and service activation policy in the documented order if healthy peer capacity drops below the agreed margin.

**Follow-up — How could a monitoring probe undo maintenance?**

A new connection can activate the socket’s target. I’d coordinate probes and routing with maintenance and validate the trigger state before testing.

**Prevent recurrence**

Document socket units, their targets and a tested maintenance sequence.

[Commands and interpretation](../cheatsheets/linux.md#case-l418)

Original scenario · [systemd.socket](https://www.freedesktop.org/software/systemd/man/latest/systemd.socket.html) · [ss(8)](https://man7.org/linux/man-pages/man8/ss.8.html) · [systemctl](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) · [systemd.service](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html)

</details>

[Scenarios ↑](#scenarios)

## L419

**A service is running but the last hour of its logs has vanished. How do you narrow the gap?**

<details><summary>P1 · STAR answer and recovery check</summary>

**Situation and task**

I’d record the missing interval in UTC and determine whether local events, forwarded events or both are absent.

**Action**

I’d check the service’s actual sink, reader access, previous boot, rate-limit notices and retention. Local records with a remote gap point to forwarding. A changed stdout destination points to the unit or application.

I’d repair the confirmed routing change on one instance and preserve buffered records before replaying through a deduplicating path.

**Result to verify**

I’d follow a harmless test request ID from source to destination and measure ingestion delay.

**Rollback boundary**

Revert routing if delivery duplicates or queues grow. Mark any unrecoverable interval explicitly.

**Follow-up — What if only your account sees the gap?**

I’d ask an authorized operator to check the same boot and time window. I’d compare log visibility before changing the system’s logging configuration.

**Prevent recurrence**

Monitor log freshness, dropped entries and forwarder backlog separately.

[Commands and interpretation](../cheatsheets/linux.md#case-l419)

Original scenario · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [journald.conf](https://www.freedesktop.org/software/systemd/man/latest/journald.conf.html) · [systemd-journald.service(8)](https://man7.org/linux/man-pages/man8/systemd-journald.service.8.html)

</details>

[Scenarios ↑](#scenarios)

## L420

**One tenant cannot upload files while everyone else can. Blocks and inodes are available. What next?**

<details><summary>P0 · STAR answer and recovery check</summary>

**Situation and task**

I’d capture the failing path, exact error and storage identity. Several application tenants may share one operating-system account.

**Action**

EDQUOT points toward a quota. I’d check user, group and project quotas where supported and compare the application’s own tenant limit. An ordinary access error would send me back to permissions.

If approved retention fell behind I’d pause the producer and move new writes to an approved destination. I’d request temporary quota relief only with capacity and ownership confirmed.

**Result to verify**

I’d verify a tenant upload and read-back, healthy peer usage and quota headroom.

**Rollback boundary**

Undo temporary routing after reconciling objects. Remove quota relief only after usage falls safely below the previous ceiling.

**Follow-up — What if two tenants share a single service UID?**

A simple per-user quota would normally affect both on the same filesystem. I’d compare project quotas, tenant-level policies and the actual paths used.

**Prevent recurrence**

Monitor storage and object limits per tenant as well as whole-volume capacity.

[Commands and interpretation](../cheatsheets/linux.md#case-l420)

Original scenario · [df(1)](https://man7.org/linux/man-pages/man1/df.1.html) · [findmnt(8)](https://man7.org/linux/man-pages/man8/findmnt.8.html) · [quota(1)](https://man7.org/linux/man-pages/man1/quota.1.html) · [inode(7)](https://man7.org/linux/man-pages/man7/inode.7.html) · [E19](../research/INTERVIEW-EXPERIENCES.md#e19)

</details>

[Scenarios ↑](#scenarios)

## L421

**Even an administrator cannot replace one configuration file. The filesystem is writable. Why?**

<details><summary>P1 · STAR answer and recovery check</summary>

**Situation and task**

I’d get the exact failing operation and error. Replacing a directory entry has different requirements from modifying its existing contents.

**Action**

On supporting filesystems an i flag indicates immutability. An append-only flag also changes permitted operations. I’d distinguish these from a policy denial, read-only bind or restricted administrative context.

I’d confirm whether the protection is intentional and use the owning team’s controlled update path. An unexpected flag on a sensitive file warrants investigation.

**Result to verify**

I’d confirm expected content and attributes, application reload and rejection of unauthorized changes.

**Rollback boundary**

If validation fails, restore the known-good version and recorded protection through that procedure. Escalate unexplained changes.

**Follow-up — What if lsattr reports an unsupported operation?**

I’d identify the filesystem type and server-side policy instead of interpreting unsupported attributes as proof that no restriction exists.

**Prevent recurrence**

Record intentional protections alongside deployment metadata and test replacement during release validation.

[Commands and interpretation](../cheatsheets/linux.md#case-l421)

Original scenario · [lsattr(1)](https://man7.org/linux/man-pages/man1/lsattr.1.html) · [chattr(1)](https://man7.org/linux/man-pages/man1/chattr.1.html) · [findmnt(8)](https://man7.org/linux/man-pages/man8/findmnt.8.html) · [acl(5)](https://www.man7.org/linux/man-pages/man5/acl.5.html) · [E19](../research/INTERVIEW-EXPERIENCES.md#e19)

</details>

[Scenarios ↑](#scenarios)

## L422

**The host sees a newly mounted volume but the API still reads yesterday’s data. What would you compare?**

<details><summary>P1 · STAR answer and recovery check</summary>

**Situation and task**

I’d establish which worker handled the request and whether new writes could be going to two locations.

**Action**

Different namespace IDs justify comparing actual mount sources and roots. They do not prove a mismatch. If both views match I’d inspect retained file descriptors, application cache and replica routing.

If the worker sees a stale bind I’d stop writes there, reconcile divergent data with its owner and recreate one worker with the intended mount.

**Result to verify**

I’d compare a known record and device identity from the worker’s view and check a controlled write through the intended path.

**Rollback boundary**

If the data sets differ unexpectedly, keep both preserved and block writes until the authoritative copy is established.

**Follow-up — What if host and worker see the same device and inode?**

I’d check whether the process has retained an earlier descriptor, whether its cache refreshed and whether the request reached that exact worker.

**Prevent recurrence**

Make mount readiness and data identity part of service startup checks.

[Commands and interpretation](../cheatsheets/linux.md#case-l422)

Original scenario · [mount_namespaces(7)](https://man7.org/linux/man-pages/man7/mount_namespaces.7.html) · [systemd.exec](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html) · [proc_pid_mountinfo(5)](https://man7.org/linux/man-pages/man5/proc_pid_mountinfo.5.html) · [findmnt(8)](https://man7.org/linux/man-pages/man8/findmnt.8.html) · [readlink(1)](https://man7.org/linux/man-pages/man1/readlink.1.html) · [proc_pid_fd(5)](https://man7.org/linux/man-pages/man5/proc_pid_fd.5.html)

</details>

[Scenarios ↑](#scenarios)

## L423

**A Java process grows in RSS while its heap graph is flat. Is it leaking?**

<details><summary>P1 · STAR answer and recovery check</summary>

**Situation and task**

I’d align process identity, workload, JVM measurements and cgroup memory over the same time interval.

**Action**

I’d separate anonymous and file-backed growth, changing thread counts and other processes in the group. A growing mapping or native allocator can increase RSS while managed heap stays stable. I’d compare equal workload cycles.

If native growth correlates with new concurrency, I’d cap intake on a canary and collect approved runtime memory diagnostics in staging.

**Result to verify**

I’d verify stable post-load memory, service latency and cgroup headroom across repeated cycles.

**Rollback boundary**

Restore the previous build or pool settings if memory continues growing or backlog breaches its bound.

**Follow-up — What if RSS stays high after load drops?**

An allocator may retain reusable pages. I’d compare repeated equal-load cycles, private dirty growth and runtime allocation evidence before labeling it a leak.

**Prevent recurrence**

Track heap, native memory, threads and total workload charge together.

[Commands and interpretation](../cheatsheets/linux.md#case-l423)

Original scenario · [proc_meminfo(5)](https://man7.org/linux/man-pages/man5/proc_meminfo.5.html) · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [proc_pid_smaps(5)](https://man7.org/linux/man-pages/man5/proc_pid_smaps.5.html) · [pidstat(1)](https://man7.org/linux/man-pages/man1/pidstat.1.html)

</details>

[Scenarios ↑](#scenarios)

## L424

**Latency rises on just one VM and vmstat shows high st. Is the application at fault?**

<details><summary>P1 · STAR answer and recovery check</summary>

**Situation and task**

I’d compare an affected VM and a healthy peer at the same workload and release version.

**Action**

Sustained steal time suggests virtual CPU time unavailable to the guest while the hypervisor serves other work. I’d compare with provider metrics and quota throttling. A single historic sample doesn’t establish contention.

If the pattern is isolated to one host, I’d shift a limited share to verified spare capacity and request a placement investigation.

**Result to verify**

I’d verify lower tail latency under comparable load and sustained improvement in CPU availability.

**Rollback boundary**

If peer latency rises I’d stop shifting, shed nonessential load and restore only healthy targets.

**Follow-up — Is steal time proof of a noisy neighbor?**

It shows unavailable guest CPU time. Identifying why requires platform evidence. I’d compare a matched placement and avoid naming a cause from one guest metric.

**Prevent recurrence**

Graph steal, guest CPU demand and throttling separately by instance.

[Commands and interpretation](../cheatsheets/linux.md#case-l424)

Original scenario · [vmstat(8)](https://www.man7.org/linux/man-pages/man8/vmstat.8.html) · [proc_stat(5)](https://man7.org/linux/man-pages/man5/proc_stat.5.html) · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html)

</details>

[Scenarios ↑](#scenarios)

## L425

**A new worker repeatedly exits with SIGSEGV. How do you keep evidence while restoring service?**

<details><summary>P1 · STAR answer and recovery check</summary>

**Situation and task**

I’d pause the rollout, identify the affected build and check whether repeated crash dumps threaten disk capacity.

**Action**

I’d align the signal and executable with the launch time. Several crashes on one input suggest a reproducible path. Multiple unrelated programs failing on one host would broaden the investigation.

I’d isolate failing work, preserve restricted crash metadata and send compatible jobs to the known-good build. I’d reproduce the fault using sanitized input.

**Result to verify**

I’d verify successful processing of a safe reproducer, stable restart counts and no duplicate side effects.

**Rollback boundary**

If jobs already changed format, stop replay and hold incompatible work until a compatible build is available.

**Follow-up — The worker crashed after acknowledging a job. Should you replay it?**

I’d inspect the job’s durable completion record and idempotency key first. A blind replay can duplicate a successful side effect.

**Prevent recurrence**

Store symbols by build, cap core retention and add a regression case.

[Commands and interpretation](../cheatsheets/linux.md#case-l425)

Original scenario · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [systemd.service](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html) · [coredumpctl(1)](https://man7.org/linux/man-pages/man1/coredumpctl.1.html) · [core(5)](https://man7.org/linux/man-pages/man5/core.5.html)

</details>

[Scenarios ↑](#scenarios)

## L426

**Two backups were created after migrating from cron to a timer. How do you prove why?**

<details><summary>P1 · STAR answer and recovery check</summary>

**Situation and task**

I’d identify the source host, job IDs and data ranges before assuming both files represent successful independent runs.

**Action**

I’d compare the calendar, timer catch-up behavior, remaining system crontabs and other hosts. Two distinct starts point toward overlap. One start with two objects points to application retries or naming.

I’d retain both artifacts, validate one recovery point and retire the confirmed duplicate trigger through the schedule owner.

**Result to verify**

I’d verify one run for the next interval and restore a sample from its output.

**Rollback boundary**

If the retained trigger misses its next run, restore exactly one previous schedule and supervise a safe catch-up.

**Follow-up — Why can’t a local lock guarantee one backup across two hosts?**

Two unrelated local lock files do not coordinate. I’d use a single scheduler or a tested shared coordination mechanism with a recovery plan.

**Prevent recurrence**

Use a unique interval key, explicit scheduler ownership and a shared lock where appropriate.

[Commands and interpretation](../cheatsheets/linux.md#case-l426)

Original scenario · [systemd.timer](https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html) · [timedatectl](https://www.freedesktop.org/software/systemd/man/latest/timedatectl.html) · [flock(1)](https://man7.org/linux/man-pages/man1/flock.1.html) · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [crontab(1)](https://man7.org/linux/man-pages/man1/crontab.1.html) · [crontab(5)](https://man7.org/linux/man-pages/man5/crontab.5.html)

</details>

[Scenarios ↑](#scenarios)

## L427

**A trusted ELF binary exists in a minimal image but exec returns ENOENT. What is missing?**

<details><summary>P1 · STAR answer and recovery check</summary>

**Situation and task**

I’d verify the exact image, architecture and path from the failing process’s environment.

**Action**

If the path resolves I’d use the program headers from the trusted artifact in build tooling. If PT_INTERP names a loader absent from the target root, exec can return ENOENT. A static executable may have no interpreter. Wrong architecture often produces a different execution error.

I’d rebuild from a compatible base with the required interpreter and test the packaged artifact in isolation. I’d avoid running ldd on untrusted files.

**Result to verify**

I’d confirm actual execution under the intended identity, the build version and a successful request.

**Rollback boundary**

If the rebuilt image fails its startup check, retain the last compatible release and stop promotion.

**Follow-up — The image has no readelf. How do you collect the evidence?**

I’d inspect a matching trusted build artifact outside production using its digest. Then I’d verify the exact interpreter path in the deployed filesystem.

**Prevent recurrence**

Run image-level startup tests on each target architecture.

[Commands and interpretation](../cheatsheets/linux.md#case-l427)

Original scenario · [execve(2)](https://man7.org/linux/man-pages/man2/execve.2.html) · [ld.so(8)](https://man7.org/linux/man-pages/man8/ld.so.8.html) · [ldd(1)](https://man7.org/linux/man-pages/man1/ldd.1.html) · [uname(1)](https://man7.org/linux/man-pages/man1/uname.1.html) · [GNU readelf](https://sourceware.org/binutils/docs/binutils/readelf.html) · [elf(5)](https://man7.org/linux/man-pages/man5/elf.5.html) · [path_resolution(7)](https://man7.org/linux/man-pages/man7/path_resolution.7.html)

</details>

[Scenarios ↑](#scenarios)

## L428

**Nightly exports slow down the API without consuming much CPU. How do you show storage contention?**

<details><summary>P2 · STAR answer and recovery check</summary>

**Situation and task**

I’d overlay request latency, export schedule and the mapping between application paths and their backing devices.

**Action**

I’d compare later await and queue samples with export write rates and stall time. I’d verify that database and export share a bottleneck. A distant network mount or a database lock needs different evidence.

With approval I’d lower export concurrency for one interval while keeping normal traffic and observe whether latency follows.

**Result to verify**

I’d confirm the API meets its latency objective and the export still finishes with a valid output.

**Rollback boundary**

Restore the prior export policy if the API is unchanged or the backup window is threatened. Investigate the competing dependency.

**Follow-up — The export is on a different volume. Does that clear it?**

No. Both volumes can share a host bandwidth limit or storage backend. I’d compare the actual underlying path and provider metrics before dismissing contention.

**Prevent recurrence**

Budget background I/O and rehearse recovery within the backup window.

[Commands and interpretation](../cheatsheets/linux.md#case-l428)

Original scenario · [iostat(1)](https://man7.org/linux/man-pages/man1/iostat.1.html) · [vmstat(8)](https://www.man7.org/linux/man-pages/man8/vmstat.8.html) · [Linux PSI](https://docs.kernel.org/accounting/psi.html) · [proc_pid_io(5)](https://man7.org/linux/man-pages/man5/proc_pid_io.5.html) · [pidstat(1)](https://man7.org/linux/man-pages/man1/pidstat.1.html) · [findmnt(8)](https://man7.org/linux/man-pages/man8/findmnt.8.html)

</details>

[Scenarios ↑](#scenarios)

## L429

**The queue keeps growing but adding more workers decreases throughput. How would you investigate?**

<details><summary>P1 · STAR answer and recovery check</summary>

**Situation and task**

I’d compare completion rate, retries and concurrency before and after the change under similar incoming demand.

**Action**

Rising context switches and throttling together with flat completions suggest scheduling overhead. Sleeping workers and a saturated connection pool suggest downstream limits instead. I’d look at useful completions per second.

I’d step down concurrency on one worker group with bounded intake and measure both queue age and dependency latency.

**Result to verify**

I’d confirm higher successful completion rate, falling oldest-job age and stable error rates over a full batch.

**Rollback boundary**

If useful throughput falls further, reverse that step and shift work only to capacity with verified downstream headroom.

**Follow-up — How would you tell saturation from retries creating extra work?**

I’d separate attempts from unique successful jobs and compare dependency errors and retry timing. If attempts rise while completions fall I’d contain the retry amplification.

**Prevent recurrence**

Load-test a range of pool sizes against downstream limits and document a safe ceiling.

[Commands and interpretation](../cheatsheets/linux.md#case-l429)

Original scenario · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [pidstat(1)](https://man7.org/linux/man-pages/man1/pidstat.1.html) · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html) · [Linux PSI](https://docs.kernel.org/accounting/psi.html)

</details>

[Scenarios ↑](#scenarios)

## L430

**A host rebooted overnight. How do you distinguish maintenance, a crash and loss of power?**

<details><summary>P2 · STAR answer and recovery check</summary>

**Situation and task**

I’d establish the previous boot boundary, user impact and provider event history before trusting a single log source.

**Action**

Orderly shutdown messages plus a matching change record support maintenance. A panic or watchdog message changes the hypothesis. An abruptly ending journal alone can also reflect lost logs. I’d compare remote telemetry and console records.

I’d preserve evidence and keep a repeatedly failing host drained while the platform owner investigates. I’d halt a correlated rollout.

**Result to verify**

I’d verify boot stability under load, expected mounts and successful service requests, and mark uncertain cause explicitly.

**Rollback boundary**

If draining exceeds the redundancy budget I’d provision verified replacement capacity before proceeding. I’d reverse a proven bad change through its recovery plan.

**Follow-up — No previous boot is listed. What can you still conclude?**

Current uptime can help bound the restart. I’d look for provider and remote records. Without corroboration I’d report an unexplained reboot and avoid claiming a kernel panic.

**Prevent recurrence**

Retain previous-boot and remote console records and correlate them with maintenance events.

[Commands and interpretation](../cheatsheets/linux.md#case-l430)

Original scenario · [dmesg(1)](https://man7.org/linux/man-pages/man1/dmesg.1.html) · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [bootup](https://www.freedesktop.org/software/systemd/man/latest/bootup.html) · [proc_uptime(5)](https://man7.org/linux/man-pages/man5/proc_uptime.5.html)

</details>

[Scenarios ↑](#scenarios)

## Tricky

- [P0 · L501 · Can a process really use more than 100 percent CPU?](#l501)
- [P0 · L502 · Does an active systemd unit prove the API is available?](#l502)
- [P1 · L503 · Why might kill -9 appear ineffective?](#l503)
- [P1 · L504 · Why does umask 022 usually produce 644 for files and 755 for directories?](#l504)
- [P1 · L505 · Does exit code 137 establish that a container ran out of memory?](#l505)
- [P0 · L506 · Can you remove a file you cannot write to?](#l506)
- [P0 · L507 · A file’s ctime changed but its checksum didn’t. Was the file recreated?](#l507)
- [P0 · L508 · Why does ls show a 100 GB file while du reports only a few megabytes?](#l508)
- [P1 · L509 · A relative symlink works in one release directory and breaks when copied. Why?](#l509)
- [P1 · L510 · Can you create a hard link between two mounts if both report the same physical disk?](#l510)
- [P1 · L511 · After chmod removes read permission, can an existing reader keep reading?](#l511)
- [P0 · L512 · A unit is masked but still shows active. Is systemd contradicting itself?](#l512)
- [P1 · L513 · Why might a shell pipeline never finish even after the named producer exits?](#l513)
- [P0 · L514 · Does a successful kill -0 mean the service is healthy?](#l514)
- [P1 · L515 · Is SIGTERM always graceful, and does SIGHUP always reload configuration?](#l515)
- [P1 · L516 · A package was upgraded. Why is the old program still shown as deleted in proc?](#l516)
- [P1 · L517 · The application logged a successful write. Can you promise the data survived a power failure?](#l517)
- [P1 · L518 · Can a wall-clock timestamp go backward while a service keeps running?](#l518)
- [P1 · L519 · Two processes both claim to be PID 1. Can that be legitimate?](#l519)
- [P2 · L520 · The lock file is still present after a crash. Is the job still locked?](#l520)
- [P1 · L521 · Can opening a file block before the first read happens?](#l521)
- [P1 · L522 · Can a falling iowait number coincide with worse storage latency?](#l522)
- [P2 · L523 · A process has a 40 GB virtual size on an 8 GB VM. Is the number impossible?](#l523)
- [P1 · L524 · Will a reboot always clear /tmp and preserve everything in /var/tmp?](#l524)
- [P1 · L525 · Can pressure be high while the host’s load average looks ordinary?](#l525)

## L501

**Can a process really use more than 100 percent CPU?**

<details><summary>P0 · Spoken answer and follow-up</summary>

Yes. In a per-core display a multithreaded process can consume more than one CPU. I’d ask which tool and normalization mode produced the number. I’d also distinguish interval sampling from a lifetime average.

A displayed 250 percent can mean about two and a half cores during a sample. I’d compare that with the workload’s quota before calling it saturation.

**Follow-up — Would ps and top always agree?**

No. Their sampling periods and normalization can differ.

Documentation-based · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html) · [top(1)](https://man7.org/linux/man-pages/man1/top.1.html)

</details>

[Tricky ↑](#tricky)

## L502

**Does an active systemd unit prove the API is available?**

<details><summary>P0 · Spoken answer and follow-up</summary>

No. Active describes a unit state. A oneshot can even remain active after its command exits. I’d check the unit type, expected process, socket and a user-visible operation.

If the health endpoint succeeds but purchases fail, I’d trace a purchase with safe test data and check downstream dependencies. Restarting the process could erase the evidence.

**Follow-up — Why might a unit start even when disabled?**

Another unit, socket activation or a manual request can start it.

Documentation-based · [systemctl](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html)

</details>

[Tricky ↑](#tricky)

## L503

**Why might kill -9 appear ineffective?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d distinguish a zombie, an uninterruptible wait and a supervisor launching a replacement. SIGKILL cannot be caught, but that does not guarantee immediate disappearance from a process listing. I’d compare PID, parent, start time and state across samples.

A Z needs the parent to collect status. A D task needs investigation of its wait. A new PID points to supervision. Repeatedly killing workers can prolong an outage.

**Follow-up — What detail protects against PID reuse?**

Verify start time and service identity immediately before any action.

Documentation-based · [signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html) · [wait(2)](https://man7.org/linux/man-pages/man2/wait.2.html) · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html)

</details>

[Tricky ↑](#tricky)

## L504

**Why does umask 022 usually produce 644 for files and 755 for directories?**

<details><summary>P1 · Spoken answer and follow-up</summary>

The creator requests a mode and the mask removes bits. Typical requests are 0666 for regular files and 0777 for directories. Applying the same mask leaves different results because the file did not request execute bits.

When an installer creates a private file with 0600, the same mask leaves it private. I’d also check for an inherited default ACL if observed permissions differ.

**Follow-up — Is subtraction a reliable model?**

No. The operation clears bits that were requested. It cannot borrow or add permissions.

Documentation-based · [umask(2)](https://man7.org/linux/man-pages/man2/umask.2.html) · [ls(1)](https://man7.org/linux/man-pages/man1/ls.1.html)

</details>

[Tricky ↑](#tricky)

## L505

**Does exit code 137 establish that a container ran out of memory?**

<details><summary>P1 · Spoken answer and follow-up</summary>

No. Under the usual shell convention 137 is consistent with signal 9. A forced shutdown or even a program explicitly returning 137 can look similar. I’d ask what recorded the termination and match the timestamp to kernel or runtime evidence.

If the supervisor reached its shutdown deadline and no OOM evidence appears, I’d investigate the stop path before increasing memory.

**Follow-up — What corroborates OOM?**

A matching runtime reason, kernel event or relevant increase in cgroup kill counters.

Documentation-based · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [proc_meminfo(5)](https://man7.org/linux/man-pages/man5/proc_meminfo.5.html) · [signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html)

</details>

[Tricky ↑](#tricky)

## L506

**Can you remove a file you cannot write to?**

<details><summary>P0 · Spoken answer and follow-up</summary>

Yes, if I’m allowed to remove the directory entry. On a normal writable filesystem I need write and search access on the containing directory plus traversal along the path. A read-only file inside my private scratch directory is a good example. Sticky directories, immutable flags and policy restrictions can change the result, so I’d inspect the parent as well.

**Follow-up — Can you edit the same file in place?**

That operation requires access to the file itself.

Documentation-based · [path_resolution(7)](https://man7.org/linux/man-pages/man7/path_resolution.7.html) · [unlink(2)](https://man7.org/linux/man-pages/man2/unlink.2.html) · [chmod(1)](https://man7.org/linux/man-pages/man1/chmod.1.html)

</details>

[Tricky ↑](#tricky)

## L507

**A file’s ctime changed but its checksum didn’t. Was the file recreated?**

<details><summary>P0 · Spoken answer and follow-up</summary>

I can’t infer that. ctime records a change to inode status, such as a mode or owner change. mtime tracks data modification, and atime relates to access subject to mount policy. I’d compare device, inode and change records. A deployment that fixes permissions can leave identical content and a more recent ctime.

**Follow-up — Where would you look for creation time?**

A birth timestamp if the filesystem and inspection interface expose one.

Documentation-based · [inode(7)](https://man7.org/linux/man-pages/man7/inode.7.html) · [stat(1)](https://man7.org/linux/man-pages/man1/stat.1.html) · [stat(2)](https://man7.org/linux/man-pages/man2/stat.2.html)

</details>

[Tricky ↑](#tricky)

## L508

**Why does ls show a 100 GB file while du reports only a few megabytes?**

<details><summary>P0 · Spoken answer and follow-up</summary>

A sparse file has a logical length that can include holes without allocated blocks. I’d compare `stat` size and blocks and check `du --apparent-size` against ordinary du. A disk image can therefore look huge while using little physical storage today. I’d check the destination and copy method because materializing those holes could exhaust space during migration.

**Follow-up — Can du ever be larger?**

Yes. Allocated block granularity can exceed the logical size of a tiny file.

Documentation-based · [du(1)](https://man7.org/linux/man-pages/man1/du.1.html) · [stat(1)](https://man7.org/linux/man-pages/man1/stat.1.html) · [fallocate(2)](https://man7.org/linux/man-pages/man2/fallocate.2.html)

</details>

[Tricky ↑](#tricky)

## L509

**A relative symlink works in one release directory and breaks when copied. Why?**

<details><summary>P1 · Spoken answer and follow-up</summary>

A relative link is interpreted from the directory containing the link. If a deployment copies the link itself into a different directory, the same stored text may now point elsewhere. I’d compare `readlink` with the actual parent layout and check each component with `namei -l`. Changing my shell’s working directory won’t repair a misplaced link.

**Follow-up — Would an absolute path always work?**

No. The process root and mount namespace also matter.

Documentation-based · [symlink(7)](https://man7.org/linux/man-pages/man7/symlink.7.html) · [path_resolution(7)](https://man7.org/linux/man-pages/man7/path_resolution.7.html) · [readlink(1)](https://man7.org/linux/man-pages/man1/readlink.1.html) · [namei(1)](https://man7.org/linux/man-pages/man1/namei.1.html)

</details>

[Tricky ↑](#tricky)

## L510

**Can you create a hard link between two mounts if both report the same physical disk?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I wouldn’t assume so. Linux hard links must be created within one mounted filesystem. Crossing mount points can fail with EXDEV even when the mounts expose the same underlying filesystem. I’d compare the mounts for both paths and test the release strategy in staging. A symbolic link can cross that boundary if its target resolves for the consumer.

**Follow-up — What does this mean for an atomic release?**

Keep rename-based publication on the same mount and verify that constraint beforehand.

Documentation-based · [inode(7)](https://man7.org/linux/man-pages/man7/inode.7.html) · [rename(2)](https://man7.org/linux/man-pages/man2/rename.2.html) · [path_resolution(7)](https://man7.org/linux/man-pages/man7/path_resolution.7.html) · [link(2)](https://man7.org/linux/man-pages/man2/link.2.html)

</details>

[Tricky ↑](#tricky)

## L511

**After chmod removes read permission, can an existing reader keep reading?**

<details><summary>P1 · Spoken answer and follow-up</summary>

Usually yes for an ordinary open file. Access was checked when the process opened it, and the descriptor may remain usable after a mode change. I’d distinguish an existing open handle from a fresh open under the affected identity. During a secret exposure I’d rotate the credential and address retained copies instead of relying on chmod to revoke all access.

**Follow-up — What about a fresh open?**

It faces current access checks, including ACLs and applicable policy.

Documentation-based · [open(2)](https://man7.org/linux/man-pages/man2/open.2.html) · [chown(1)](https://man7.org/linux/man-pages/man1/chown.1.html) · [chmod(1)](https://man7.org/linux/man-pages/man1/chmod.1.html)

</details>

[Tricky ↑](#tricky)

## L512

**A unit is masked but still shows active. Is systemd contradicting itself?**

<details><summary>P0 · Spoken answer and follow-up</summary>

No. Masking blocks future activation, while a unit that was already running can continue until it is stopped. I’d inspect the loaded state, current activity and activation sources before changing anything. During maintenance I’d make a separate decision about draining existing work because a policy about the next start says little about requests already in progress.

**Follow-up — Would an ordinary restart be safe?**

It could stop a working service and fail to start it again while masked.

Documentation-based · [systemctl](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) · [systemd.unit](https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html)

</details>

[Tricky ↑](#tricky)

## L513

**Why might a shell pipeline never finish even after the named producer exits?**

<details><summary>P1 · Spoken answer and follow-up</summary>

The reader sees end of file only once it consumes buffered data and every write end has closed. A background child can inherit a write descriptor and keep the pipe open without writing anything. I’d inspect the process tree and match pipe identifiers under /proc. I’d fix descriptor inheritance or close unused ends at the owner.

**Follow-up — Would a larger pipe solve this?**

No. More capacity changes buffering, while EOF depends on writer lifetime.

Documentation-based · [open(2)](https://man7.org/linux/man-pages/man2/open.2.html) · [pipe(7)](https://man7.org/linux/man-pages/man7/pipe.7.html) · [dup(2)](https://man7.org/linux/man-pages/man2/dup.2.html) · [proc_pid_fd(5)](https://man7.org/linux/man-pages/man5/proc_pid_fd.5.html)

</details>

[Tricky ↑](#tricky)

## L514

**Does a successful kill -0 mean the service is healthy?**

<details><summary>P0 · Spoken answer and follow-up</summary>

No signal is delivered. The call checks whether a target exists and whether the caller could signal it. A zombie can still have a PID, and a hung process can pass this check too. I’d examine state and start time and then test useful progress, such as a queue acknowledgement or an approved health operation.

**Follow-up — What does EPERM imply?**

The caller lacks permission to signal the target. It doesn’t demonstrate absence.

Documentation-based · [kill(2)](https://man7.org/linux/man-pages/man2/kill.2.html) · [signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html) · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html)

</details>

[Tricky ↑](#tricky)

## L515

**Is SIGTERM always graceful, and does SIGHUP always reload configuration?**

<details><summary>P1 · Spoken answer and follow-up</summary>

No. The application defines what its handlers do. TERM requests termination and can allow a cleanup handler to run. HUP has a terminating default for ordinary processes, although some daemons use it to reload. I’d read the service’s documented contract and test it in staging. Sending a guessed reload signal could take the service down.

**Follow-up — Which signals can’t have a handler installed?**

SIGKILL and SIGSTOP cannot be caught, blocked or ignored.

Documentation-based · [signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html) · [systemd.kill](https://www.freedesktop.org/software/systemd/man/latest/systemd.kill.html) · [kill(1)](https://man7.org/linux/man-pages/man1/kill.1.html)

</details>

[Tricky ↑](#tricky)

## L516

**A package was upgraded. Why is the old program still shown as deleted in proc?**

<details><summary>P1 · Spoken answer and follow-up</summary>

The package manager may have replaced the executable’s directory entry while a running process still references the previous object. I’d compare `/proc/1234/exe` with the installed binary and check the live service version. For a security update I’d plan a controlled rollout and verify each replacement. Installed package inventory alone can overstate effective patch coverage.

**Follow-up — Could libraries have the same problem?**

Yes. Existing mappings can retain earlier library versions.

Documentation-based · [proc_pid_exe(5)](https://man7.org/linux/man-pages/man5/proc_pid_exe.5.html) · [proc_pid_fd(5)](https://man7.org/linux/man-pages/man5/proc_pid_fd.5.html) · [execve(2)](https://man7.org/linux/man-pages/man2/execve.2.html) · [mmap(2)](https://man7.org/linux/man-pages/man2/mmap.2.html)

</details>

[Tricky ↑](#tricky)

## L517

**The application logged a successful write. Can you promise the data survived a power failure?**

<details><summary>P1 · Spoken answer and follow-up</summary>

No. A successful write can place bytes in the page cache and can also be shorter than requested. I’d check whether the application handled partial writes and sync errors, then examine its acknowledgement boundary. A buffered log message may describe a different stage from a durable database commit. I’d test recovery against acknowledged operations.

**Follow-up — Does closing prove durability?**

Closing alone doesn’t provide the required persistence guarantee.

Documentation-based · [fsync(2)](https://man7.org/linux/man-pages/man2/fsync.2.html) · [write(2)](https://man7.org/linux/man-pages/man2/write.2.html)

</details>

[Tricky ↑](#tricky)

## L518

**Can a wall-clock timestamp go backward while a service keeps running?**

<details><summary>P1 · Spoken answer and follow-up</summary>

Yes. Clock correction can move wall time, and local display can repeat an hour at a time-zone transition. I’d measure durations with an appropriate monotonic clock and record wall-clock timestamps with explicit offsets for correlation. During an incident I’d add the boot identifier and request ID before concluding two log lines appeared in impossible order.

**Follow-up — Does switching to UTC fix clock skew?**

It removes display ambiguity. The clocks still need synchronization.

Documentation-based · [timedatectl](https://www.freedesktop.org/software/systemd/man/latest/timedatectl.html) · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [proc_uptime(5)](https://man7.org/linux/man-pages/man5/proc_uptime.5.html) · [clock_gettime(2)](https://man7.org/linux/man-pages/man2/clock_gettime.2.html)

</details>

[Tricky ↑](#tricky)

## L519

**Two processes both claim to be PID 1. Can that be legitimate?**

<details><summary>P1 · Spoken answer and follow-up</summary>

Yes. Different PID namespaces have their own numbering. A process can be PID 1 inside its container while having another PID on the host. I’d compare namespace identifiers and the NSpid field where available before matching telemetry or collecting diagnostics. Using the number from a container directly on the host risks selecting an unrelated process.

**Follow-up — Can a child namespace see every host PID?**

No. Visibility follows the namespace hierarchy.

Documentation-based · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html) · [pid_namespaces(7)](https://man7.org/linux/man-pages/man7/pid_namespaces.7.html) · [namespaces(7)](https://man7.org/linux/man-pages/man7/namespaces.7.html) · [proc_pid_status(5)](https://man7.org/linux/man-pages/man5/proc_pid_status.5.html)

</details>

[Tricky ↑](#tricky)

## L520

**The lock file is still present after a crash. Is the job still locked?**

<details><summary>P2 · Spoken answer and follow-up</summary>

File presence alone doesn’t tell me that an advisory flock survives. The lock belongs to an open file description and is normally released when its last associated descriptor closes. A child may have inherited one. I’d verify the locking mechanism and current holders. A tool that merely creates a marker file can have completely different recovery semantics.

**Follow-up — Is removing the path a fix?**

It can introduce a second inode and let competing jobs run.

Documentation-based · [flock(2)](https://man7.org/linux/man-pages/man2/flock.2.html) · [lslocks(8)](https://man7.org/linux/man-pages/man8/lslocks.8.html)

</details>

[Tricky ↑](#tricky)

## L521

**Can opening a file block before the first read happens?**

<details><summary>P1 · Spoken answer and follow-up</summary>

Yes. A FIFO looks like a filesystem entry but opening it for reading in blocking mode normally waits for a writer. I’d inspect the file type with `stat` and check the peer’s lifecycle. If a log collector unexpectedly targets a FIFO I’d investigate startup order before treating it as a slow local disk.

**Follow-up — What if a nonblocking writer opens without a reader?**

The open can fail with ENXIO.

Documentation-based · [pipe(7)](https://man7.org/linux/man-pages/man7/pipe.7.html) · [fifo(7)](https://man7.org/linux/man-pages/man7/fifo.7.html)

</details>

[Tricky ↑](#tricky)

## L522

**Can a falling iowait number coincide with worse storage latency?**

<details><summary>P1 · Spoken answer and follow-up</summary>

Yes. CPU time accounting and request latency measure different things. If more CPU work becomes runnable, a CPU that previously sat idle can spend time executing while storage requests still queue. I’d compare application timings, device await, queue depth and I/O pressure over the same interval before declaring the storage issue resolved.

**Follow-up — Can iowait identify the affected disk?**

No. I need device and workload evidence.

Documentation-based · [vmstat(8)](https://www.man7.org/linux/man-pages/man8/vmstat.8.html) · [proc_stat(5)](https://man7.org/linux/man-pages/man5/proc_stat.5.html)

</details>

[Tricky ↑](#tricky)

## L523

**A process has a 40 GB virtual size on an 8 GB VM. Is the number impossible?**

<details><summary>P2 · Spoken answer and follow-up</summary>

No. Virtual size includes mapped address ranges that may be file-backed, shared or barely touched. I’d compare resident and proportional memory, private dirty pages and the service’s memory charge. A large read-only file mapping is different from a growing anonymous working set. I’d watch what happens when the workload touches those pages before promising headroom.

**Follow-up — Can virtual size still matter?**

Address-space limits or exhausted virtual ranges can cause allocation failures.

Documentation-based · [proc_pid_smaps(5)](https://man7.org/linux/man-pages/man5/proc_pid_smaps.5.html) · [mmap(2)](https://man7.org/linux/man-pages/man2/mmap.2.html) · [proc_meminfo(5)](https://man7.org/linux/man-pages/man5/proc_meminfo.5.html)

</details>

[Tricky ↑](#tricky)

## L524

**Will a reboot always clear /tmp and preserve everything in /var/tmp?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I wouldn’t promise either outcome. The actual mount type and local cleanup policy matter. A tmpfs loses its contents when the filesystem goes away, while a disk-backed directory can still have age-based cleanup. I’d check the mounts and tmpfiles rules. For an upload that must survive recovery I’d choose explicitly managed persistent storage and a documented retention policy.

**Follow-up — Can cleanup happen without rebooting?**

Yes. Scheduled cleanup can remove eligible entries during normal operation.

Documentation-based · [hier(7)](https://man7.org/linux/man-pages/man7/hier.7.html) · [tmpfiles.d(5)](https://man7.org/linux/man-pages/man5/tmpfiles.d.5.html) · [tmpfs](https://docs.kernel.org/filesystems/tmpfs.html)

</details>

[Tricky ↑](#tricky)

## L525

**Can pressure be high while the host’s load average looks ordinary?**

<details><summary>P1 · Spoken answer and follow-up</summary>

Yes. A small constrained workload can lose substantial time to memory reclaim or its own resource limits while the rest of the machine remains healthy. I’d compare that group’s pressure series with its request latency and the host trend over the same window. A host-wide average can hide which service is actually delayed.

**Follow-up — What would change your conclusion?**

If the affected group has little stall time I’d investigate application queues, locks or dependencies.

Documentation-based · [Linux PSI](https://docs.kernel.org/accounting/psi.html) · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [proc_loadavg(5)](https://man7.org/linux/man-pages/man5/proc_loadavg.5.html)

</details>

[Tricky ↑](#tricky)

## Labs

## A · Why did the log vanish?

Use a fresh directory in a disposable VM. **P** Create a tiny sample, give it two hard links and keep an open reader. Predict the inode and link count after each name is removed. Remove only your lab names. Close the reader last.

**Pass** if you can show the same device and inode, explain the surviving open descriptor and describe why a real disk may show no visible size change for a tiny file.

<details><summary>Hint</summary>

Compare `stat` with the reader’s `/proc/PID/fd` view. You do not need a full disk.

</details>

## B · Permission boundary

**P** Draw a path with a 0750 parent and 0644 file. Compare the owner, a group member and an unrelated service identity. Assume no ACL or special privileges. Repeat with a 0711 parent.

**Pass** if you distinguish listing from lookup and identify which identity can open a known filename in each case.

<details><summary>Check</summary>

With 0750 the unrelated identity cannot traverse the parent. With 0711 it can search for a known name but cannot list the directory.

</details>

## C · Timed triage

Use the sample in [the worked example](../cheatsheets/linux.md#worked-evidence). Within two minutes explain what you can infer, one rival cause and one observation that would distinguish local storage from a remote mount. Do not induce load.

**Pass** if you compare mount type, pressure and device evidence before suggesting any repair.

## D · Identify the writer

**P** In an isolated lab, have a process you own slowly append timestamps to a small scratch log. Open a separate reader. Identify both without using the window titles. Rename your lab log and create a replacement. Keep the test under a minute.

<details><summary>Hint</summary>

Use [the writer check](../cheatsheets/linux.md#case-l408). Compare the descriptor’s device and inode with both paths. Which is actually gaining bytes?

</details>

**Pass** if you distinguish reader and writer, explain why the replacement stays empty, request a graceful exit of only the lab writer and show both file sizes have stabilized. Close your reader and remove only the lab fixtures.

## E · Defend a diagnosis

A practice VM has eight CPUs. Host CPU is 40%. The API has a quota of one CPU. Over 30 seconds its throttling counter rises, throughput flattens and latency doubles. Another service reports the same latency spike without throttling.

<details><summary>Hint</summary>

Which evidence is unique to the API? Which dependency is shared? Choose one comparison that separates them.

</details>

**Pass** if you propose a bounded comparison at equal load, keep a shared dependency as a competing explanation, define an abort condition and specify a user-visible recovery measurement. [Review CPU limits](linux-concepts.md#l302).

## F · Make STAR honest

Pick [the backup timer incident](#l411). Give a 60-second hypothetical answer. Now change the premise so the backup ran on schedule but its restore failed. Explain how your definition of success changes.

**Pass** if you distinguish job exit from data recovery, protect the last good copy and can name the exact evidence you’d need before claiming a result.

[Home](../README.md) · [Concepts](../interview-questions/linux-concepts.md) · [Scenarios and tricky](../interview-questions/linux-scenarios-and-tricky.md) · [Debug](../cheatsheets/linux.md)
