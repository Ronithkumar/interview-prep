# Linux · Quick revision

[Home](../README.md) · [Linux](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Debugging cheatsheet](06-debugging-cheatsheet.md) · [Hands-on labs →](08-hands-on-labs.md)

Cover the cue below each P0 question. Give your answer, then follow the link for the example and follow-up.

- [L101 · What is Linux, and what do you support as a DevOps engineer?](01-basic.md#l101)

  I think of Linux in two layers. The kernel manages processes, memory, devices and filesystems. A distribution adds the tools and services I operate.

- [L102 · How do processes and threads differ in practice?](01-basic.md#l102)

  A process gives an application its own address space. Threads in it share memory and open descriptors, while each has its own stack and execution state.

- [L103 · What does execute permission mean on a directory?](01-basic.md#l103)

  It allows searching the directory, so a process can reach a known child name. Read permission controls listing names. Creating or removing entries normally needs write and search permissions on the parent.

- [L104 · How would you explain a hard link versus a symbolic link?](01-basic.md#l104)

  A hard link is another directory entry for the same inode. A symbolic link is its own object containing a path that is resolved when used.

- [L105 · How do you check whether a filesystem is filling up?](01-basic.md#l105)

  I start with the path the application actually writes to. I use `df -h /var` for filesystem blocks and `df -i /var` for inodes.

- [L106 · How do you check that a service is running?](01-basic.md#l106)

  On a systemd host I’d check `systemctl status api.service` for state, its main process and recent failures. I’d follow with the unit journal around the incident and confirm the expected listener.

- [L107 · How would you stop a process safely?](01-basic.md#l107)

  I’d identify the owner and supervisor, check whether it is serving traffic, and drain work first. For a managed service I’d use its documented stop procedure.

- [L201 · How do you interpret the three load averages?](02-intermediate.md#l201)

  They describe recent demand over approximately one, five and fifteen minutes. Linux includes runnable tasks and tasks in uninterruptible sleep, so load alone cannot tell me CPU usage.

- [L202 · What matters more than the free memory number?](02-intermediate.md#l202)

  I look at MemAvailable, which estimates how much memory could be used without swapping. Linux can reclaim some cache, so a small free value alone is weak evidence.

- [L203 · What would you do about zombie processes?](02-intermediate.md#l203)

  A zombie has exited. The kernel keeps a small record until its parent collects the exit status. Sending signals to the zombie cannot make that parent wait.

- [L401 · The API is slow and load has doubled. Is CPU the cause?](04-scenario-based.md#l401)

  I’d read the later vmstat rows. A sustained run queue above capacity with little idle CPU points toward compute pressure. Many blocked tasks with idle CPU send me to storage or other waits. I’d confirm a hot process with fresh samples.

- [L402 · A worker exits with 137 while the host has free RAM. How do you prove an OOM kill?](04-scenario-based.md#l402)

  I’d correlate kernel messages with a rise in oom_kill for the affected cgroup and check local and ancestor limits. Exit 137 alone is inconclusive. A replacement process may belong to a new group.

- [L403 · Writes fail after a large log was removed. Why is space still missing?](04-scenario-based.md#l403)

  If blocks are full but visible files are small, I’d match an unlinked descriptor’s device and size to the affected filesystem. Without that evidence I’d check inaccessible trees, snapshots and reserved space.

- [L404 · There are free gigabytes but no new files can be created. What next?](04-scenario-based.md#l404)

  If IFree is zero on the target mount, I’d narrow the scan to the suspected producer. If inodes remain, I’d check quotas and whether the application writes through a different mount.

- [L405 · A service fails with permission denied after deployment. How do you isolate it?](04-scenario-based.md#l405)

  I’d check parent search permissions, group membership and ACL masks. If those allow access, I’d inspect the unit sandbox, mount flags and security-policy denials. A successful root test would hide the problem.

- [L501 · Can a process really use more than 100 percent CPU?](05-tricky-questions.md#l501)

  Yes. In a per-core display a multithreaded process can consume more than one CPU. I’d ask which tool and normalization mode produced the number.

- [L502 · Does an active systemd unit prove the API is available?](05-tricky-questions.md#l502)

  No. Active describes a unit state. A oneshot can even remain active after its command exits.

---

[Home](../README.md) · [Linux](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Debugging cheatsheet](06-debugging-cheatsheet.md) · [Hands-on labs →](08-hands-on-labs.md)
