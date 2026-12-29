# Linux · 85 interview questions

[Home](../README.md) · [Concepts](../interview-questions/linux-concepts.md) · [Scenarios and tricky](../interview-questions/linux-scenarios-and-tricky.md) · [Debug](../cheatsheets/linux.md)

[Basic · 30](#basic) · [Intermediate · 30](#intermediate) · [Advanced · 25](#advanced) · [Quick revision](#quick-revision) · [References](#references)

Start with process state, permissions and storage. Then diagnose one failure using evidence from a workload and its host. Assume a GNU/Linux VM with procfs. The systemd and cgroup v2 examples require those facilities.

**Rehearse first.** Pick a prompt from the level index. Give a direct answer, explain why it works, then use one example from a lab or project. Open the answer to check your reasoning and try the follow-up with one assumption changed. [Speaking guide](../SPEAKING.md)

**P0** essentials · **P1** practical depth · **P2** specialist trade-offs. E links identify public interview themes. The linked manuals support the mechanisms. Use commands only in an authorized environment and [check the risk labels](../troubleshooting/README.md#risk-labels).

## Basic

- [P0 · L101 · What is Linux, and what do you support as a DevOps engineer?](#l101)
- [P0 · L102 · How do processes and threads differ in practice?](#l102)
- [P0 · L103 · What does execute permission mean on a directory?](#l103)
- [P0 · L104 · How would you explain a hard link versus a symbolic link?](#l104)
- [P0 · L105 · How do you check whether a filesystem is filling up?](#l105)
- [P0 · L106 · How do you check that a service is running?](#l106)
- [P0 · L107 · How would you stop a process safely?](#l107)
- [P1 · L108 · What happens between powering on a Linux VM and starting the application?](#l108)
- [P1 · L109 · How do you approach patching an Ubuntu host?](#l109)
- [P0 · L110 · You land on an unfamiliar VM. How do you identify the environment before changing it?](#l110)
- [P0 · L111 · How do you decide whether to look in /etc, /var, /run, /proc or /sys?](#l111)
- [P0 · L112 · What exactly does an inode tell you about a file?](#l112)
- [P0 · L113 · How would you explain mode 0640 on a service configuration file?](#l113)
- [P0 · L114 · How would you explain passwd, shadow and the group database to a new teammate?](#l114)
- [P1 · L115 · When would you use sudo instead of opening a privileged shell with su?](#l115)
- [P0 · L116 · How do you identify the right process when many workers share one name?](#l116)
- [P0 · L117 · Walk me through R, S, D, T and Z in process output.](#l117)
- [P0 · L118 · How would you find recent errors without opening a multi-gigabyte log in an editor?](#l118)
- [P1 · L119 · How do you locate unusually large files under one application directory?](#l119)
- [P1 · L120 · How would you count HTTP failures by client in an access log?](#l120)
- [P0 · L121 · What are standard input, output and error, and when would you separate them?](#l121)
- [P0 · L122 · What’s the difference between a disk, a partition, a filesystem and a mount point?](#l122)
- [P1 · L123 · How would you package a release directory and check that it can be restored?](#l123)
- [P0 · L124 · How do start, enable and mask differ for a systemd service?](#l124)
- [P1 · L125 · How do you choose between cron and a systemd timer?](#l125)
- [P0 · L126 · Where would you look for an application error versus a kernel error?](#l126)
- [P1 · L127 · What permissions matter when setting up SSH key access?](#l127)
- [P1 · L128 · Why shouldn’t a production API depend on a terminal staying connected?](#l128)
- [P1 · L129 · How do you find the installed package responsible for a failing command on Debian or Ubuntu?](#l129)
- [P1 · L130 · How do you check which local process serves a port or a Unix socket?](#l130)

## L101

**What is Linux, and what do you support as a DevOps engineer?**

<details><summary>P0 · Spoken answer and follow-up</summary>

I think of Linux in two layers. The kernel manages processes, memory, devices and filesystems. A distribution adds the tools and services I operate. That distinction decides where I look when something breaks.

For instance, I’d check `uname -r` for a driver problem and `/etc/os-release` before choosing package instructions. Two hosts can share a distribution and run different kernels.

**Follow-up — Can a container have Ubuntu tools on another distribution?**

Yes. Its filesystem can differ while it shares the host kernel.

Documentation-based · [uname(1)](https://man7.org/linux/man-pages/man1/uname.1.html) · [os-release(5)](https://man7.org/linux/man-pages/man5/os-release.5.html)

</details>

[Basic ↑](#basic)

## L102

**How do processes and threads differ in practice?**

<details><summary>P0 · Spoken answer and follow-up</summary>

A process gives an application its own address space. Threads in it share memory and open descriptors, while each has its own stack and execution state. Sharing makes communication cheap but a bad write can affect every worker.

If one application is using a whole core, I’d look at individual threads with `top -H -p 1234` before deciding whether the entire service needs more CPU.

**Follow-up — Does adding threads guarantee higher throughput?**

No. Contention, CPU limits and serial work can dominate.

Original on a reported topic · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html) · [pthreads(7)](https://man7.org/linux/man-pages/man7/pthreads.7.html) · [E5](../research/INTERVIEW-EXPERIENCES.md#e5)

</details>

[Basic ↑](#basic)

## L103

**What does execute permission mean on a directory?**

<details><summary>P0 · Spoken answer and follow-up</summary>

It allows searching the directory, so a process can reach a known child name. Read permission controls listing names. Creating or removing entries normally needs write and search permissions on the parent. I check each component as the service identity.

A readable config can still fail if the service cannot cross its parent directory. I’d inspect `namei -l /srv/app/config` and any ACL before changing access.

**Follow-up — Can you delete a read-only file?**

Often yes, if parent permissions allow it. Sticky directories, immutable flags and read-only mounts can prevent it.

Original on a reported topic · [path_resolution(7)](https://man7.org/linux/man-pages/man7/path_resolution.7.html) · [acl(5)](https://www.man7.org/linux/man-pages/man5/acl.5.html) · [namei(1)](https://man7.org/linux/man-pages/man1/namei.1.html) · [E3](../research/INTERVIEW-EXPERIENCES.md#e3)

</details>

[Basic ↑](#basic)

## L104

**How would you explain a hard link versus a symbolic link?**

<details><summary>P0 · Spoken answer and follow-up</summary>

A hard link is another directory entry for the same inode. A symbolic link is its own object containing a path that is resolved when used. Hard links normally stay within one filesystem. A symlink can cross filesystems and can dangle.

For a release pointer I’d use a symlink so I can select another version. For two names that must share file content, I’d consider a hard link and check the device and inode.

**Follow-up — Does removing the first name destroy the file?**

A remaining hard link keeps it reachable. Open descriptors can also keep an unlinked file alive.

Original on a reported topic · [inode(7)](https://man7.org/linux/man-pages/man7/inode.7.html) · [unlink(2)](https://man7.org/linux/man-pages/man2/unlink.2.html) · [symlink(7)](https://man7.org/linux/man-pages/man7/symlink.7.html) · [E20](../research/INTERVIEW-EXPERIENCES.md#e20) · [link(2)](https://man7.org/linux/man-pages/man2/link.2.html)

</details>

[Basic ↑](#basic)

## L105

**How do you check whether a filesystem is filling up?**

<details><summary>P0 · Spoken answer and follow-up</summary>

I start with the path the application actually writes to. I use `df -h /var` for filesystem blocks and `df -i /var` for inodes. If blocks are tight I’d use a bounded directory scan on the same mount. If inodes are tight I’d look for a surge of small files.

For example, millions of tiny session files can prevent new writes while a dashboard still shows gigabytes available.

**Follow-up — Why might du be smaller?**

It can miss open unlinked files, inaccessible directories and storage outside the selected tree.

Original on a reported topic · [df(1)](https://man7.org/linux/man-pages/man1/df.1.html) · [du(1)](https://man7.org/linux/man-pages/man1/du.1.html) · [inode(7)](https://man7.org/linux/man-pages/man7/inode.7.html) · [E8](../research/INTERVIEW-EXPERIENCES.md#e8)

</details>

[Basic ↑](#basic)

## L106

**How do you check that a service is running?**

<details><summary>P0 · Spoken answer and follow-up</summary>

On a systemd host I’d check `systemctl status api.service` for state, its main process and recent failures. I’d follow with the unit journal around the incident and confirm the expected listener. That tells me about the supervisor and the process.

To show that users can actually reach the API, I’d also check a representative request from the affected network. A running process can still fail database calls.

**Follow-up — What does enabled mean?**

The unit has enablement links for activation, which does not establish its current state.

Adapted report · [systemctl](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [E8](../research/INTERVIEW-EXPERIENCES.md#e8)

</details>

[Basic ↑](#basic)

## L107

**How would you stop a process safely?**

<details><summary>P0 · Spoken answer and follow-up</summary>

I’d identify the owner and supervisor, check whether it is serving traffic, and drain work first. For a managed service I’d use its documented stop procedure. SIGTERM gives a process a chance to clean up. SIGKILL cannot be handled and bypasses application cleanup.

For a queue worker, I’d check in-flight work and redelivery before escalating. Afterward I’d verify completion and watch for automatic restart.

**Follow-up — Can SIGKILL always make a task disappear immediately?**

A task in uninterruptible sleep may remain until the kernel wait ends.

Original on a reported topic · [signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html) · [wait(2)](https://man7.org/linux/man-pages/man2/wait.2.html) · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html) · [E18](../research/INTERVIEW-EXPERIENCES.md#e18)

</details>

[Basic ↑](#basic)

## L108

**What happens between powering on a Linux VM and starting the application?**

<details><summary>P1 · Spoken answer and follow-up</summary>

On a typical system the firmware starts a boot loader, which loads the kernel and often an initramfs. Early userspace locates the root filesystem. The system manager then brings up dependent units. I use the last successful stage to narrow the search.

If the console shows the root volume cannot mount, I’d investigate storage and early boot. If login works, I can usually move straight to failed units and their journals.

**Follow-up — Does every container boot this way?**

No. Its initial process can be the application itself.

Original on a reported topic · [bootup](https://www.freedesktop.org/software/systemd/man/latest/bootup.html) · [systemctl](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) · [E17](../research/INTERVIEW-EXPERIENCES.md#e17)

</details>

[Basic ↑](#basic)

## L109

**How do you approach patching an Ubuntu host?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I separate refreshing package metadata from changing installed software. On an apt system, updating indexes changes what versions can be selected. Upgrading actually changes packages. Before an upgrade I’d review the proposed packages, dependencies and restart requirements.

I’d patch a drained canary, run a representative transaction, compare error rates and keep a known-good image available. Stateful data needs its own recovery plan.

**Follow-up — Does installing a new kernel change the running one immediately?**

In the ordinary package workflow the new kernel is selected on reboot.

Documentation-based · [apt(8)](https://manpages.debian.org/bookworm/apt/apt.8.en.html) · [os-release(5)](https://man7.org/linux/man-pages/man5/os-release.5.html)

</details>

[Basic ↑](#basic)

## L110

**You land on an unfamiliar VM. How do you identify the environment before changing it?**

<details><summary>P0 · Spoken answer and follow-up</summary>

I’d start with `id`, `uname -r` and `/etc/os-release` to separate my privileges, the running kernel and the distribution. I’d check `lscpu` and the root mount to understand the resources I can see. On a build agent I’d also confirm whether the shell is in a container. Otherwise I could plan a host fix using the container’s package list.

**Follow-up — Why check identity first?**

It tells me whose access and limits my observations represent.

Original on a reported topic · [uname(1)](https://man7.org/linux/man-pages/man1/uname.1.html) · [os-release(5)](https://man7.org/linux/man-pages/man5/os-release.5.html) · [id(1)](https://man7.org/linux/man-pages/man1/id.1.html) · [lscpu(1)](https://man7.org/linux/man-pages/man1/lscpu.1.html) · [E14](../research/INTERVIEW-EXPERIENCES.md#e14) · [E16](../research/INTERVIEW-EXPERIENCES.md#e16)

</details>

[Basic ↑](#basic)

## L111

**How do you decide whether to look in /etc, /var, /run, /proc or /sys?**

<details><summary>P0 · Spoken answer and follow-up</summary>

For an API I’d look under `/etc` for configuration, `/var` for changing data such as logs or state, and `/run` for runtime objects like sockets. I use `/proc` for process and kernel views and `/sys` for device and kernel interfaces. If the API loses state after reboot I’d check whether someone put persistent data under `/run`.

**Follow-up — Can you edit these like ordinary files?**

Some virtual files change live kernel settings when written. I’d inspect first.

Documentation-based · [hier(7)](https://man7.org/linux/man-pages/man7/hier.7.html) · [proc(5)](https://man7.org/linux/man-pages/man5/proc.5.html) · [procfs](https://docs.kernel.org/filesystems/proc.html)

</details>

[Basic ↑](#basic)

## L112

**What exactly does an inode tell you about a file?**

<details><summary>P0 · Spoken answer and follow-up</summary>

I think of a directory entry as a name pointing to an inode. The inode holds metadata such as ownership, mode, timestamps and link count. I use `ls -li` for a quick comparison and `stat` to check the device as well. During log rotation the same pathname can point to a different file while the application still holds the original open.

**Follow-up — Is an inode number globally unique?**

Compare it within a filesystem at a point in time. Numbers can be reused.

Original on a reported topic · [inode(7)](https://man7.org/linux/man-pages/man7/inode.7.html) · [stat(1)](https://man7.org/linux/man-pages/man1/stat.1.html) · [ls(1)](https://man7.org/linux/man-pages/man1/ls.1.html) · [E16](../research/INTERVIEW-EXPERIENCES.md#e16) · [E21](../research/INTERVIEW-EXPERIENCES.md#e21)

</details>

[Basic ↑](#basic)

## L113

**How would you explain mode 0640 on a service configuration file?**

<details><summary>P0 · Spoken answer and follow-up</summary>

The owner can read and write, the group can read and others have no access through those ordinary bits. For a root-managed configuration I’d set ownership through deployment so the service group can read it without editing it. I’d check `id` and the parent directory permissions too. A correct file mode alone can still leave the service unable to start.

**Follow-up — What does chown change?**

Ownership. chmod changes mode bits. An extended ACL can further affect access.

Original on a reported topic · [chmod(1)](https://man7.org/linux/man-pages/man1/chmod.1.html) · [chown(1)](https://man7.org/linux/man-pages/man1/chown.1.html) · [id(1)](https://man7.org/linux/man-pages/man1/id.1.html) · [acl(5)](https://www.man7.org/linux/man-pages/man5/acl.5.html) · [E18](../research/INTERVIEW-EXPERIENCES.md#e18) · [E20](../research/INTERVIEW-EXPERIENCES.md#e20)

</details>

[Basic ↑](#basic)

## L114

**How would you explain passwd, shadow and the group database to a new teammate?**

<details><summary>P0 · Spoken answer and follow-up</summary>

On a local Linux system `/etc/passwd` describes accounts including UID, primary GID, home and shell. Protected password and expiry fields usually live in shadow. Group records describe groups and listed members. I’d use `getent passwd api` and `id api` because the host may resolve accounts through a directory service. I wouldn’t collect password hashes in an incident ticket.

**Follow-up — Why can a user be missing from a group listing?**

Their primary GID comes from the account record.

Documentation-based · [passwd(5)](https://man7.org/linux/man-pages/man5/passwd.5.html) · [shadow(5)](https://man7.org/linux/man-pages/man5/shadow.5.html) · [getent(1)](https://man7.org/linux/man-pages/man1/getent.1.html) · [nsswitch.conf(5)](https://man7.org/linux/man-pages/man5/nsswitch.conf.5.html)

</details>

[Basic ↑](#basic)

## L115

**When would you use sudo instead of opening a privileged shell with su?**

<details><summary>P1 · Spoken answer and follow-up</summary>

For a single operational step I’d prefer a narrowly authorized sudo command because the policy can restrict the target identity and command and record the invocation. With su I’m switching user identity, often into a shell with broader scope. For example I’d request access to inspect a specific service instead of routinely working as root. Either path depends on local authentication policy.

**Follow-up — Does sudo always mean root?**

No. A policy can permit a different target user.

Documentation-based · [sudo(8)](https://manpages.debian.org/bookworm/sudo/sudo.8.en.html) · [su(1)](https://man7.org/linux/man-pages/man1/su.1.html) · [credentials(7)](https://man7.org/linux/man-pages/man7/credentials.7.html)

</details>

[Basic ↑](#basic)

## L116

**How do you identify the right process when many workers share one name?**

<details><summary>P0 · Spoken answer and follow-up</summary>

I’d start with `pgrep -x worker` to find candidates. For one candidate I’d inspect the PID, PPID, owner, start time and state with `ps`. I’d match the cgroup or parent to the service I’m responsible for. On a shared build host two jobs may launch identical binaries, so a name match is too weak to justify stopping anything.

**Follow-up — What can a PPID tell you?**

It identifies the current parent, which may have adopted the process.

Original on a reported topic · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html) · [pgrep(1)](https://man7.org/linux/man-pages/man1/pgrep.1.html) · [proc_pid_status(5)](https://man7.org/linux/man-pages/man5/proc_pid_status.5.html) · [E18](../research/INTERVIEW-EXPERIENCES.md#e18)

</details>

[Basic ↑](#basic)

## L117

**Walk me through R, S, D, T and Z in process output.**

<details><summary>P0 · Spoken answer and follow-up</summary>

R is running or ready to run. S is an interruptible sleep, D an uninterruptible wait, T a stopped task and Z a process that exited but still has status to collect. I’d expect an idle API to spend time sleeping. If workers accumulate in D as latency rises I’d sample their wait channels and check storage or other kernel waits.

**Follow-up — Does S mean unhealthy?**

No. A healthy listener often sleeps until work arrives.

Original on a reported topic · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html) · [proc_pid_stat(5)](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html) · [vmstat(8)](https://www.man7.org/linux/man-pages/man8/vmstat.8.html) · [E14](../research/INTERVIEW-EXPERIENCES.md#e14)

</details>

[Basic ↑](#basic)

## L118

**How would you find recent errors without opening a multi-gigabyte log in an editor?**

<details><summary>P0 · Spoken answer and follow-up</summary>

I’d bound the search first. For a service I’d use `journalctl -u api.service --since '10 min ago' -n 100 --no-pager`. For a file I might start with `tail -n 500 app.log | grep -F 'request-72'`. I’d compare the first failure with the deployment time and widen the window if needed. I’d redact identifiers before sharing evidence.

**Follow-up — What can this miss?**

The tail can exclude the first error or an earlier rotated file.

Original on a reported topic · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [tail(1)](https://man7.org/linux/man-pages/man1/tail.1.html) · [grep(1)](https://man7.org/linux/man-pages/man1/grep.1.html) · [E8](../research/INTERVIEW-EXPERIENCES.md#e8)

</details>

[Basic ↑](#basic)

## L119

**How do you locate unusually large files under one application directory?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d confirm which mount holds the directory and start with a scoped search such as `find /srv/app -xdev -type f -size +100M -print`. It selects regular files by logical size and skips descent into different filesystems. I’d compare allocated blocks before blaming a large result. A broad scan can add I/O during an incident, so I’d avoid starting at the root.

**Follow-up — Would this include hidden files?**

Yes. Starting at the directory avoids shell wildcard exclusions.

Documentation-based · [find(1)](https://man7.org/linux/man-pages/man1/find.1.html) · [stat(1)](https://man7.org/linux/man-pages/man1/stat.1.html)

</details>

[Basic ↑](#basic)

## L120

**How would you count HTTP failures by client in an access log?**

<details><summary>P1 · Spoken answer and follow-up</summary>

First I’d validate a sample and the logging format. For a bounded common-format log with the status in field nine, `awk '$9 ~ /^5[0-9][0-9]$/ {print $1}' sample.log | sort | uniq -c | sort -nr` ranks clients. I’d confirm whether field one is a proxy and protect client data. A different format needs a different parser.

**Follow-up — Why sort before uniq?**

It groups adjacent repeated values. A large sort may also need scratch space.

Original on a reported topic · [grep(1)](https://man7.org/linux/man-pages/man1/grep.1.html) · [awk(1p)](https://man7.org/linux/man-pages/man1/awk.1p.html) · [sort(1)](https://man7.org/linux/man-pages/man1/sort.1.html) · [uniq(1)](https://man7.org/linux/man-pages/man1/uniq.1.html) · [E5](../research/INTERVIEW-EXPERIENCES.md#e5) · [E8](../research/INTERVIEW-EXPERIENCES.md#e8)

</details>

[Basic ↑](#basic)

## L121

**What are standard input, output and error, and when would you separate them?**

<details><summary>P0 · Spoken answer and follow-up</summary>

The conventional descriptors are 0 for input, 1 for output and 2 for errors. I’d keep a deployment tool’s JSON on stdout and its diagnostic messages on stderr so the next parser gets clean input. Sending both to `/dev/null` removes useful evidence. Even with clean output I’d check the exit status before calling the step successful.

**Follow-up — Does stderr always mean failure?**

Programs can send progress and warnings there on a successful run.

Original on a reported topic · [proc_pid_fd(5)](https://man7.org/linux/man-pages/man5/proc_pid_fd.5.html) · [dup(2)](https://man7.org/linux/man-pages/man2/dup.2.html) · [null(4)](https://man7.org/linux/man-pages/man4/null.4.html) · [E20](../research/INTERVIEW-EXPERIENCES.md#e20)

</details>

[Basic ↑](#basic)

## L122

**What’s the difference between a disk, a partition, a filesystem and a mount point?**

<details><summary>P0 · Spoken answer and follow-up</summary>

A disk exposes blocks. A partition divides its address space. A filesystem organizes data on a device or logical volume, and a mount exposes that filesystem at a path. I’d trace `lsblk -f` to `findmnt -T /srv/data` and check `df -h /srv/data`. A newly attached disk can be present while the application still writes to the root filesystem.

**Follow-up — Do you always need a partition?**

No. A filesystem can also occupy a whole suitable block device.

Original on a reported topic · [lsblk(8)](https://man7.org/linux/man-pages/man8/lsblk.8.html) · [findmnt(8)](https://man7.org/linux/man-pages/man8/findmnt.8.html) · [df(1)](https://man7.org/linux/man-pages/man1/df.1.html) · [mount(8)](https://man7.org/linux/man-pages/man8/mount.8.html) · [E17](../research/INTERVIEW-EXPERIENCES.md#e17)

</details>

[Basic ↑](#basic)

## L123

**How would you package a release directory and check that it can be restored?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d use an archive to keep related files and directory structure together. Compression is a separate choice. I’d inspect its member list with `tar -tf release.tar` and restore a trusted build in a fresh unprivileged test directory. Then I’d compare expected files, executable bits and links against the build manifest. I’d explicitly test any required ACL or extended attribute support.

**Follow-up — Is listing enough?**

No. It doesn’t prove that the application can use the restored content.

Documentation-based · [tar(1)](https://man7.org/linux/man-pages/man1/tar.1.html) · [acl(5)](https://www.man7.org/linux/man-pages/man5/acl.5.html)

</details>

[Basic ↑](#basic)

## L124

**How do start, enable and mask differ for a systemd service?**

<details><summary>P0 · Spoken answer and follow-up</summary>

Start requests activation now. Enable installs the relationships defined for startup or another target. Mask blocks ordinary activation by linking the unit to `/dev/null`. I’d check `systemctl is-active api` and `systemctl is-enabled api` separately. An engineer might start a worker during a release, see it running and still discover after reboot that nothing pulls it in.

**Follow-up — Does disabling stop a running unit?**

Disabling alone leaves its current state unchanged.

Documentation-based · [systemctl](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) · [systemd.unit](https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html) · [systemd.service](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html)

</details>

[Basic ↑](#basic)

## L125

**How do you choose between cron and a systemd timer?**

<details><summary>P1 · Spoken answer and follow-up</summary>

For a simple recurring job on an existing cron host I’d keep cron and explicitly define the environment and log destination. For a managed backup I’d lean toward a timer paired with a service. I get unit status, dependency control and optional catch-up for missed calendar runs. I’d decide how to handle overlap and failures before choosing the schedule.

**Follow-up — Does Persistent replay every missed run?**

A missed calendar schedule can trigger a catch-up activation. It isn’t a replay queue.

Original on a reported topic · [crontab(5)](https://man7.org/linux/man-pages/man5/crontab.5.html) · [systemd.timer](https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html) · [E14](../research/INTERVIEW-EXPERIENCES.md#e14)

</details>

[Basic ↑](#basic)

## L126

**Where would you look for an application error versus a kernel error?**

<details><summary>P0 · Spoken answer and follow-up</summary>

I’d query the application unit’s journal or its own log sink for request failures. For storage resets or a killed process I’d use `journalctl -k -b` and correlate timestamps. `dmesg` reads a bounded kernel buffer that may wrap or be restricted. If the host rebooted I’d check whether the prior boot’s records were retained centrally or locally.

**Follow-up — What if there is no unit?**

Check the actual supervisor and where the process sends stdout and stderr.

Documentation-based · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [dmesg(1)](https://man7.org/linux/man-pages/man1/dmesg.1.html) · [systemd-journald.service(8)](https://man7.org/linux/man-pages/man8/systemd-journald.service.8.html)

</details>

[Basic ↑](#basic)

## L127

**What permissions matter when setting up SSH key access?**

<details><summary>P1 · Spoken answer and follow-up</summary>

The private key stays with the client and should be readable only by the intended identity. On the server I’d confirm the target account, configured authorized keys path and ownership of the home and SSH files. For a conventional private setup I’d expect 0700 on .ssh and 0600 on authorized_keys. The server’s checks also consider who can modify the path.

**Follow-up — Would you paste a private key to compare it?**

Never. I’d compare approved public key fingerprints.

Documentation-based · [sshd_config](https://man.openbsd.org/sshd_config) · [sshd](https://man.openbsd.org/sshd) · [ssh(1)](https://man7.org/linux/man-pages/man1/ssh.1.html)

</details>

[Basic ↑](#basic)

## L128

**Why shouldn’t a production API depend on a terminal staying connected?**

<details><summary>P1 · Spoken answer and follow-up</summary>

A shell job can be tied to a login session and its terminal. nohup can make a command ignore hangup and handle terminal streams, but it provides no health checks or restart policy. I’d use a managed service with an explicit identity, working directory, logging and shutdown behavior. Then I can diagnose it after logout and verify startup on reboot.

**Follow-up — Does nohup put a command in the background?**

No. Background execution is a separate shell choice.

Documentation-based · [nohup(1)](https://man7.org/linux/man-pages/man1/nohup.1.html) · [signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html) · [daemon(7)](https://man7.org/linux/man-pages/man7/daemon.7.html)

</details>

[Basic ↑](#basic)

## L129

**How do you find the installed package responsible for a failing command on Debian or Ubuntu?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d resolve the executable path and use `dpkg-query -S /usr/bin/grep` to find its package. Then I’d check the installed version with `dpkg-query -W grep` and compare it with a healthy host. A symlink, manually installed binary or container layer can change what actually runs. A repository candidate alone doesn’t tell me which executable failed.

**Follow-up — Why check the running process too?**

A long-lived process can still run the old executable after an upgrade.

Documentation-based · [apt(8)](https://manpages.debian.org/bookworm/apt/apt.8.en.html) · [dpkg-query(1)](https://manpages.debian.org/bookworm/dpkg/dpkg-query.1.en.html) · [proc_pid_exe(5)](https://man7.org/linux/man-pages/man5/proc_pid_exe.5.html)

</details>

[Basic ↑](#basic)

## L130

**How do you check which local process serves a port or a Unix socket?**

<details><summary>P1 · Spoken answer and follow-up</summary>

For TCP I’d inspect `ss -ltnp` and match the bound address and port with the expected service. For a Unix socket I’d check `ss -lxnp` and the socket path. I’d run the check in the right network namespace and remember that process details may be hidden. After identifying the listener I’d test the application’s actual operation.

**Follow-up — What does 127.0.0.1 imply?**

That IPv4 listener accepts connections on loopback in its own network namespace.

Documentation-based · [ss(8)](https://man7.org/linux/man-pages/man8/ss.8.html) · [unix(7)](https://man7.org/linux/man-pages/man7/unix.7.html)

</details>

[Basic ↑](#basic)

## Intermediate

- [P0 · L201 · How do you interpret the three load averages?](#l201)
- [P0 · L202 · What matters more than the free memory number?](#l202)
- [P0 · L203 · What would you do about zombie processes?](#l203)
- [P1 · L204 · What does a umask of 027 actually do?](#l204)
- [P1 · L205 · When do you choose reload, restart or daemon-reload?](#l205)
- [P1 · L206 · What is a file descriptor and why can an API run out?](#l206)
- [P1 · L207 · An attached disk is bigger. Why might the application still see the same space?](#l207)
- [P1 · L208 · What changes during fork and exec?](#l208)
- [P0 · L209 · What responsibilities does PID 1 have inside a container?](#l209)
- [P0 · L210 · How do you read a Linux ACL when a named user still cannot write?](#l210)
- [P1 · L211 · How would you design a directory shared by several deployment users?](#l211)
- [P0 · L212 · Why might a running service have different groups from the account shown by id?](#l212)
- [P1 · L213 · When would you use nice for a batch job, and when would you need a CPU limit?](#l213)
- [P1 · L214 · How would you locate a hot thread inside a Java service?](#l214)
- [P1 · L215 · How do you distinguish a harmless swap allocation from thrashing?](#l215)
- [P0 · L216 · How would you explain soft and hard resource limits to a developer?](#l216)
- [P1 · L217 · How would you rotate a busy service log without silently losing lines?](#l217)
- [P1 · L218 · How would you make a data mount reliable across reboots?](#l218)
- [P1 · L219 · How would you compare LVM, RAID and backups for a database volume?](#l219)
- [P1 · L220 · When would you use a bind mount and how would you debug it?](#l220)
- [P1 · L221 · When is tmpfs a good choice and what would you monitor?](#l221)
- [P0 · L222 · How do Requires, Wants and After change service startup?](#l222)
- [P1 · L223 · How would you configure recovery from a crashing systemd worker?](#l223)
- [P1 · L224 · How would you preserve useful logs across a reboot without filling the disk?](#l224)
- [P1 · L225 · How do SELinux and AppArmor change the way you debug permission errors?](#l225)
- [P1 · L226 · Why grant a Linux capability to a service instead of running it as root?](#l226)
- [P1 · L227 · How do you prevent two scheduled backups from running at once?](#l227)
- [P1 · L228 · How do you correlate logs when hosts show different local times?](#l228)
- [P1 · L229 · How would you synchronize a release directory between two Linux hosts safely?](#l229)
- [P1 · L230 · Which assumptions would you recheck when a Linux lab runs in WSL?](#l230)

## L201

**How do you interpret the three load averages?**

<details><summary>P0 · Spoken answer and follow-up</summary>

They describe recent demand over approximately one, five and fifteen minutes. Linux includes runnable tasks and tasks in uninterruptible sleep, so load alone cannot tell me CPU usage. I compare runnable demand with usable cores and check blocked tasks and resource pressure.

A load of eight means something different on two available cores than on sixteen. If CPUs are idle and many tasks show D, I’d investigate what they are waiting on.

**Follow-up — Is the first number a percentage?**

No. It is an exponentially smoothed task count.

Documentation-based · [proc_loadavg(5)](https://man7.org/linux/man-pages/man5/proc_loadavg.5.html) · [vmstat(8)](https://www.man7.org/linux/man-pages/man8/vmstat.8.html) · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html)

</details>

[Intermediate ↑](#intermediate)

## L202

**What matters more than the free memory number?**

<details><summary>P0 · Spoken answer and follow-up</summary>

I look at MemAvailable, which estimates how much memory could be used without swapping. Linux can reclaim some cache, so a small free value alone is weak evidence. I also check the trend, swap activity and workload limits to see whether processes are actually under pressure.

If available memory is stable and requests stay fast, I’d leave the cache alone. Falling availability plus sustained swap-ins would change my priority.

**Follow-up — Does allocated swap prove current thrashing?**

No. Look at current paging rates and latency.

Documentation-based · [proc_meminfo(5)](https://man7.org/linux/man-pages/man5/proc_meminfo.5.html) · [free(1)](https://man7.org/linux/man-pages/man1/free.1.html) · [vmstat(8)](https://www.man7.org/linux/man-pages/man8/vmstat.8.html)

</details>

[Intermediate ↑](#intermediate)

## L203

**What would you do about zombie processes?**

<details><summary>P0 · Spoken answer and follow-up</summary>

A zombie has exited. The kernel keeps a small record until its parent collects the exit status. Sending signals to the zombie cannot make that parent wait. I’d identify the parent, count how quickly zombies accumulate, and check whether process slots are running low.

If a worker manager is leaking child records, I’d fix its reaping logic and plan a controlled replacement if capacity is at risk.

**Follow-up — How is an orphan different?**

A child whose parent exits can be adopted and continue running. A zombie has already finished.

Documentation-based · [wait(2)](https://man7.org/linux/man-pages/man2/wait.2.html) · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html)

</details>

[Intermediate ↑](#intermediate)

## L204

**What does a umask of 027 actually do?**

<details><summary>P1 · Spoken answer and follow-up</summary>

It removes requested permission bits during creation when no default ACL overrides that calculation. It does not add rights. For a typical file requested as 0666 the result is 0640. A directory requested as 0777 becomes 0750.

If a shared log is unexpectedly unreadable I’d check the creating process, requested mode, group and any default ACL. Changing my interactive shell’s mask will not fix the running service.

**Follow-up — Does changing umask fix existing files?**

No. Review existing permissions separately.

Documentation-based · [umask(2)](https://man7.org/linux/man-pages/man2/umask.2.html) · [acl(5)](https://www.man7.org/linux/man-pages/man5/acl.5.html)

</details>

[Intermediate ↑](#intermediate)

## L205

**When do you choose reload, restart or daemon-reload?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I first ask which component needs to reread something. A service reload asks the application to refresh supported settings. A restart recreates its running processes. A daemon-reload makes systemd reread unit definitions and dependencies. It does not by itself apply new process settings to running workers.

After an environment change in a unit, I’d reread definitions and schedule a controlled restart, then check the effective behavior and health.

**Follow-up — Is reload always available or safe?**

No. It depends on the service and the setting.

Documentation-based · [systemctl](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [systemd.service](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html)

</details>

[Intermediate ↑](#intermediate)

## L206

**What is a file descriptor and why can an API run out?**

<details><summary>P1 · Spoken answer and follow-up</summary>

It’s a small process-local number referring to an open resource. Files, sockets and pipes all consume descriptors, so a network service can reach its limit without opening many ordinary files. I’d compare the count under the process’s fd directory with the process limit, then group descriptor targets by type.

If socket counts keep growing after load falls, I’d look for a missing close or pool leak before increasing capacity.

**Follow-up — Does my terminal’s ulimit describe the service?**

Only if it inherited those settings. Check the running process.

Documentation-based · [open(2)](https://man7.org/linux/man-pages/man2/open.2.html) · [proc_pid_fd(5)](https://man7.org/linux/man-pages/man5/proc_pid_fd.5.html) · [getrlimit(2)](https://man7.org/linux/man-pages/man2/getrlimit.2.html)

</details>

[Intermediate ↑](#intermediate)

## L207

**An attached disk is bigger. Why might the application still see the same space?**

<details><summary>P1 · Spoken answer and follow-up</summary>

There can be several layers between the disk and the write path. A partition may back an LVM physical volume, a volume group provides extents, and a logical volume can hold the filesystem. I’d map the mount back through those layers before changing anything.

If the block device grew but the filesystem did not, I’d identify the first unchanged layer, confirm a recovery point and use the filesystem-specific expansion procedure.

**Follow-up — Can you always shrink it back?**

No. Some filesystems cannot shrink in place. Plan recovery before resizing.

Documentation-based · [lsblk(8)](https://man7.org/linux/man-pages/man8/lsblk.8.html) · [lvm(8)](https://man7.org/linux/man-pages/man8/lvm.8.html) · [findmnt(8)](https://man7.org/linux/man-pages/man8/findmnt.8.html)

</details>

[Intermediate ↑](#intermediate)

## L208

**What changes during fork and exec?**

<details><summary>P1 · Spoken answer and follow-up</summary>

A successful fork creates a child process with a separate address space, typically using copy-on-write. A successful exec replaces the running program within that process. The process ID survives exec. Descriptors without close-on-exec can survive too.

That explains how a shell can prepare redirections in a child and then run a program whose output reaches the chosen destination. Leaking descriptors into children can keep a file or pipe open unexpectedly.

**Follow-up — Does a successful exec return to the old code?**

No. A return to the caller indicates an error.

Documentation-based · [fork(2)](https://man7.org/linux/man-pages/man2/fork.2.html) · [execve(2)](https://man7.org/linux/man-pages/man2/execve.2.html)

</details>

[Intermediate ↑](#intermediate)

## L209

**What responsibilities does PID 1 have inside a container?**

<details><summary>P0 · Spoken answer and follow-up</summary>

PID 1 is the init process for its PID namespace. Orphaned children can reach it for reaping unless a nearer subreaper takes them. It also has special signal handling rules. I’d check whether a shell wrapper forwards termination to the actual server and collects child exits. Otherwise deployments can end in forced shutdowns or a growing zombie count.

**Follow-up — What would you test?**

Send the normal stop request in staging and confirm the worker drains and exits within its grace period.

Original on a reported topic · [pid_namespaces(7)](https://man7.org/linux/man-pages/man7/pid_namespaces.7.html) · [wait(2)](https://man7.org/linux/man-pages/man2/wait.2.html) · [signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html) · [E15](../research/INTERVIEW-EXPERIENCES.md#e15) · [daemon(7)](https://man7.org/linux/man-pages/man7/daemon.7.html)

</details>

[Intermediate ↑](#intermediate)

## L210

**How do you read a Linux ACL when a named user still cannot write?**

<details><summary>P0 · Spoken answer and follow-up</summary>

I’d use `getfacl` to find the matching user entry and the mask. A named user entry of rw- with a mask of r-- gives that user effective read access only. I’d also check parent traversal. On an extended ACL the group bits displayed by ls reflect the mask, so changing those bits can alter access for several people.

**Follow-up — Does the mask constrain the owner entry?**

No. It limits named users, the owning group and named groups.

Documentation-based · [acl(5)](https://www.man7.org/linux/man-pages/man5/acl.5.html) · [getfacl(1)](https://man7.org/linux/man-pages/man1/getfacl.1.html) · [chmod(1)](https://man7.org/linux/man-pages/man1/chmod.1.html)

</details>

[Intermediate ↑](#intermediate)

## L211

**How would you design a directory shared by several deployment users?**

<details><summary>P1 · Spoken answer and follow-up</summary>

For a project directory I’d use a dedicated group and setgid on the directory so new entries inherit its group on Linux. I’d define default ACLs or suitable creation modes for collaborative writes. For a shared scratch area where users mustn’t remove each other’s files I’d consider the sticky bit. I’d test actual create, read and rename operations with two identities.

**Follow-up — Can sticky prevent edits to writable files?**

It restricts removal and renaming of entries. File contents still follow access permissions.

Documentation-based · [inode(7)](https://man7.org/linux/man-pages/man7/inode.7.html) · [chmod(1)](https://man7.org/linux/man-pages/man1/chmod.1.html) · [unlink(2)](https://man7.org/linux/man-pages/man2/unlink.2.html) · [acl(5)](https://www.man7.org/linux/man-pages/man5/acl.5.html)

</details>

[Intermediate ↑](#intermediate)

## L212

**Why might a running service have different groups from the account shown by id?**

<details><summary>P0 · Spoken answer and follow-up</summary>

The process has a set of credentials loaded when it started or changed identity. Updating the account database doesn’t rewrite every running process. I’d compare `id api` with Uid, Gid and Groups in `/proc/1234/status` and check unit overrides. After a controlled credential refresh I’d verify the operation under the service, including an unrelated path that must stay denied.

**Follow-up — Which identity matters for file checks?**

Linux uses filesystem IDs and supplementary groups, typically aligned with effective IDs.

Documentation-based · [credentials(7)](https://man7.org/linux/man-pages/man7/credentials.7.html) · [proc_pid_status(5)](https://man7.org/linux/man-pages/man5/proc_pid_status.5.html) · [id(1)](https://man7.org/linux/man-pages/man1/id.1.html)

</details>

[Intermediate ↑](#intermediate)

## L213

**When would you use nice for a batch job, and when would you need a CPU limit?**

<details><summary>P1 · Spoken answer and follow-up</summary>

A higher nice value generally gives ordinary scheduled work less weight under contention. A nightly compressor can still use idle CPU, which is often desirable. If I need a hard bandwidth budget for the job tree I’d use a cgroup CPU quota instead. I’d watch interactive latency and batch completion together because reducing interference can move the delay into tomorrow’s workload.

**Follow-up — Is nice an I/O limit?**

No. I’d measure storage separately.

Documentation-based · [sched(7)](https://man7.org/linux/man-pages/man7/sched.7.html) · [nice(1)](https://man7.org/linux/man-pages/man1/nice.1.html) · [renice(1)](https://man7.org/linux/man-pages/man1/renice.1.html) · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)

</details>

[Intermediate ↑](#intermediate)

## L214

**How would you locate a hot thread inside a Java service?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d confirm the process and sample threads using `top -H -p 1234` or `pidstat -t -p 1234 1 5`. If one TID stays hot I’d match it to a runtime thread dump captured in the same time window and PID namespace. Some JVM dumps use hexadecimal native IDs. I’d check the stack before deciding whether scaling out helps.

**Follow-up — Why repeat the sample?**

A brief garbage collection or compilation burst can disappear before intervention.

Original on a reported topic · [pidstat(1)](https://man7.org/linux/man-pages/man1/pidstat.1.html) · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html) · [top(1)](https://man7.org/linux/man-pages/man1/top.1.html) · [E21](../research/INTERVIEW-EXPERIENCES.md#e21)

</details>

[Intermediate ↑](#intermediate)

## L215

**How do you distinguish a harmless swap allocation from thrashing?**

<details><summary>P1 · Spoken answer and follow-up</summary>

Swap usage can reflect an older peak. I’d compare current swap-in and swap-out rates in later `vmstat` samples with memory pressure and request times. If cold pages stay swapped while traffic is healthy I wouldn’t intervene. Frequent paging with rising stall time and a collapsing completion rate would make me reduce demand and investigate which workload expanded.

**Follow-up — Why avoid turning swap off during the incident?**

Bringing pages back can exhaust remaining memory.

Documentation-based · [proc_meminfo(5)](https://man7.org/linux/man-pages/man5/proc_meminfo.5.html) · [vmstat(8)](https://www.man7.org/linux/man-pages/man8/vmstat.8.html) · [swapon(8)](https://man7.org/linux/man-pages/man8/swapon.8.html) · [Linux PSI](https://docs.kernel.org/accounting/psi.html) · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)

</details>

[Intermediate ↑](#intermediate)

## L216

**How would you explain soft and hard resource limits to a developer?**

<details><summary>P0 · Spoken answer and follow-up</summary>

The soft limit is the current enforced threshold. The hard limit normally bounds how far an unprivileged process may raise its own soft value. I’d inspect `/proc/1234/limits` for the worker, then check its launcher. A shell’s ulimit can differ from a systemd unit’s LimitNOFILE. I’d size the limit from observed demand after checking for a leak.

**Follow-up — Does changing a login profile fix an existing service?**

Its running process retains the limits it actually received.

Original on a reported topic · [getrlimit(2)](https://man7.org/linux/man-pages/man2/getrlimit.2.html) · [proc_pid_limits(5)](https://man7.org/linux/man-pages/man5/proc_pid_limits.5.html) · [systemd.exec](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html) · [E14](../research/INTERVIEW-EXPERIENCES.md#e14) · [systemd.resource-control](https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html)

</details>

[Intermediate ↑](#intermediate)

## L217

**How would you rotate a busy service log without silently losing lines?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d check whether the application can reopen the log after rename and creation of a correctly owned replacement. I’d test that new records reach the fresh inode and that the old descriptor closes before compression. copytruncate can help with some applications that cannot reopen, but records written between copy and truncation can be lost. I’d document that risk before choosing it.

**Follow-up — Does tail follow rotation?**

GNU tail -F follows the name and retries. The default -f usually follows the descriptor.

Documentation-based · [logrotate(8)](https://man7.org/linux/man-pages/man8/logrotate.8.html) · [tail(1)](https://man7.org/linux/man-pages/man1/tail.1.html) · [lsof(8)](https://man7.org/linux/man-pages/man8/lsof.8.html)

</details>

[Intermediate ↑](#intermediate)

## L218

**How would you make a data mount reliable across reboots?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d identify the filesystem with `lsblk -f` and use a verified UUID in fstab where appropriate. Device enumeration can change. I’d check the intended mount options, boot dependencies and behavior if the device is absent. For a required database path I’d make startup conditional on the correct mount. A successful boot that writes to the underlying directory is a data risk.

**Follow-up — What does nofail change?**

Boot can proceed without the mount. The application still needs an explicit availability policy.

Documentation-based · [fstab(5)](https://man7.org/linux/man-pages/man5/fstab.5.html) · [blkid(8)](https://man7.org/linux/man-pages/man8/blkid.8.html) · [systemd.mount](https://www.freedesktop.org/software/systemd/man/latest/systemd.mount.html) · [findmnt(8)](https://man7.org/linux/man-pages/man8/findmnt.8.html) · [systemd.unit](https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html)

</details>

[Intermediate ↑](#intermediate)

## L219

**How would you compare LVM, RAID and backups for a database volume?**

<details><summary>P1 · Spoken answer and follow-up</summary>

LVM lets me pool storage and allocate logical volumes. RAID determines how data is distributed across devices and, depending on the level, which device failures are tolerated. Neither automatically supplies an independent recovery point for accidental deletion. I’d map the storage layers, monitor degradation and require a tested restore from a separately protected copy with a known recovery time.

**Follow-up — Why isn’t a local snapshot enough?**

Loss of its backing storage can also remove the snapshot.

Documentation-based · [lvm(8)](https://man7.org/linux/man-pages/man8/lvm.8.html) · [lsblk(8)](https://man7.org/linux/man-pages/man8/lsblk.8.html) · [Linux RAID](https://docs.kernel.org/admin-guide/md.html)

</details>

[Intermediate ↑](#intermediate)

## L220

**When would you use a bind mount and how would you debug it?**

<details><summary>P1 · Spoken answer and follow-up</summary>

A bind mount exposes an existing directory tree at another path. It’s useful when an application expects a fixed path but the data lives elsewhere. I’d check `findmnt -T /srv/app/data` and compare the process’s mount information with the host view. Files underneath a new mount can be hidden and still consume space on their original filesystem.

**Follow-up — Does a bind mount copy the data?**

No. Writes through a writable view reach the same underlying objects.

Documentation-based · [mount(8)](https://man7.org/linux/man-pages/man8/mount.8.html) · [mount_namespaces(7)](https://man7.org/linux/man-pages/man7/mount_namespaces.7.html) · [proc_pid_mountinfo(5)](https://man7.org/linux/man-pages/man5/proc_pid_mountinfo.5.html) · [findmnt(8)](https://man7.org/linux/man-pages/man8/findmnt.8.html)

</details>

[Intermediate ↑](#intermediate)

## L221

**When is tmpfs a good choice and what would you monitor?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d use tmpfs for bounded, disposable runtime data that can disappear when the filesystem goes away. It grows with use and its pages can generally be swapped. I’d account for its size limit, inode ceiling and the workload’s memory budget. Moving a large build cache there can replace a disk incident with memory pressure or an OOM kill.

**Follow-up — Is a tmpfs size limit a reservation?**

No. It caps growth without reserving all that memory up front.

Documentation-based · [tmpfs](https://docs.kernel.org/filesystems/tmpfs.html) · [proc_meminfo(5)](https://man7.org/linux/man-pages/man5/proc_meminfo.5.html) · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)

</details>

[Intermediate ↑](#intermediate)

## L222

**How do Requires, Wants and After change service startup?**

<details><summary>P0 · Spoken answer and follow-up</summary>

Wants pulls in another unit with a weaker dependency. Requires creates a stronger requirement. After orders jobs when both are scheduled. For an API that needs a local database I’d model both activation and ordering, then handle database readiness and retries in the application. Two processes starting in order still leaves room for the second to arrive before the first can serve.

**Follow-up — Can After start the dependency alone?**

No. It contributes ordering only.

Documentation-based · [systemd.unit](https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html) · [systemd.service](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html) · [systemd-analyze](https://www.freedesktop.org/software/systemd/man/latest/systemd-analyze.html)

</details>

[Intermediate ↑](#intermediate)

## L223

**How would you configure recovery from a crashing systemd worker?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d first decide which exits should be retried. For a long-running worker I’d consider Restart=on-failure with a delay and start-rate limits. I’d make work idempotent and allow time for shutdown. I’d also alert on restart frequency so an unstable worker doesn’t look healthy simply because another process starts quickly. I’d test failure and an intentional stop separately.

**Follow-up — What about bad configuration?**

Stop the rollout and correct it. Retrying invalid input indefinitely increases impact.

Documentation-based · [systemd.service](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html) · [systemd.unit](https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html) · [systemd.kill](https://www.freedesktop.org/software/systemd/man/latest/systemd.kill.html)

</details>

[Intermediate ↑](#intermediate)

## L224

**How would you preserve useful logs across a reboot without filling the disk?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d check `journalctl --list-boots`, `journalctl --disk-usage` and journald’s storage policy. Volatile journals live under /run. Persistent storage can use /var/log/journal. I’d size retention from the investigation window and send important records to an approved remote sink. I’d test a reboot in a disposable host and locate the pre-reboot marker locally and remotely.

**Follow-up — Why keep remote records?**

A failed disk or inaccessible host can take local evidence with it.

Documentation-based · [journald.conf](https://www.freedesktop.org/software/systemd/man/latest/journald.conf.html) · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [systemd-journald.service(8)](https://man7.org/linux/man-pages/man8/systemd-journald.service.8.html)

</details>

[Intermediate ↑](#intermediate)

## L225

**How do SELinux and AppArmor change the way you debug permission errors?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I check ordinary user and file permissions first, then look for a policy denial at the matching timestamp. On SELinux I’d compare process and object contexts and the denied operation. With AppArmor I’d identify the loaded profile and denied path or operation. I’d repair an incorrect deployment label or adjust the narrow policy through review while keeping enforcement enabled.

**Follow-up — Does sudo rule out a policy issue?**

No. Privileged processes can still be confined.

Documentation-based · [selinux(8)](https://man7.org/linux/man-pages/man8/selinux.8.html) · [Ubuntu AppArmor](https://documentation.ubuntu.com/server/how-to/security/apparmor/) · [ausearch(8)](https://man7.org/linux/man-pages/man8/ausearch.8.html)

</details>

[Intermediate ↑](#intermediate)

## L226

**Why grant a Linux capability to a service instead of running it as root?**

<details><summary>P1 · Spoken answer and follow-up</summary>

Capabilities divide many privileged checks into specific rights. If the host reserves low ports, a server could use CAP_NET_BIND_SERVICE to bind one without a fully privileged process. I’d first consider an existing proxy or socket activation. If a capability is necessary, I’d restrict the service’s permitted and effective rights and verify that unrelated privileged actions stay blocked.

**Follow-up — Is every individual capability narrow?**

No. CAP_SYS_ADMIN in particular covers many operations.

Documentation-based · [capabilities(7)](https://man7.org/linux/man-pages/man7/capabilities.7.html) · [proc_pid_status(5)](https://man7.org/linux/man-pages/man5/proc_pid_status.5.html)

</details>

[Intermediate ↑](#intermediate)

## L227

**How do you prevent two scheduled backups from running at once?**

<details><summary>P1 · Spoken answer and follow-up</summary>

On a single host I’d have each invocation take the same exclusive advisory lock on a stable local file before beginning. With `flock -n` I can handle contention explicitly and report a skipped run. I’d check how long the lock’s descriptor stays open and whether a child inherits it. For multiple hosts I’d choose coordination with tested failure behavior.

**Follow-up — Why avoid deleting a busy lock file?**

A new file at the same path can admit a second lock on a different inode.

Documentation-based · [lslocks(8)](https://man7.org/linux/man-pages/man8/lslocks.8.html) · [flock(2)](https://man7.org/linux/man-pages/man2/flock.2.html) · [flock(1)](https://man7.org/linux/man-pages/man1/flock.1.html)

</details>

[Intermediate ↑](#intermediate)

## L228

**How do you correlate logs when hosts show different local times?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d preserve the original timestamps and offsets, normalize the incident window to UTC and check synchronization status with `timedatectl` where available. A request ID helps align events even when clocks differ. Within one boot I can use monotonic journal timestamps to check sequence across a wall-clock correction. I’d state the uncertainty before blaming a dependency for a negative duration.

**Follow-up — Can you directly compare monotonic times across hosts?**

No. Their origins differ.

Documentation-based · [timedatectl](https://www.freedesktop.org/software/systemd/man/latest/timedatectl.html) · [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [systemd.time](https://www.freedesktop.org/software/systemd/man/latest/systemd.time.html) · [clock_gettime(2)](https://man7.org/linux/man-pages/man2/clock_gettime.2.html)

</details>

[Intermediate ↑](#intermediate)

## L229

**How would you synchronize a release directory between two Linux hosts safely?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d confirm source and target, decide whether I want the directory or its contents and preview a scoped rsync using --dry-run and --itemize-changes. A trailing slash on the source changes the resulting layout. I’d stage in a versioned directory, verify the manifest and test activation before switching traffic. I’d keep the previous release available for rollback.

**Follow-up — Does archive mode preserve everything?**

ACLs, extended attributes and hard-link relationships need separate consideration and support.

Original on a reported topic · [rsync(1)](https://man7.org/linux/man-pages/man1/rsync.1.html) · [acl(5)](https://www.man7.org/linux/man-pages/man5/acl.5.html) · [E15](../research/INTERVIEW-EXPERIENCES.md#e15)

</details>

[Intermediate ↑](#intermediate)

## L230

**Which assumptions would you recheck when a Linux lab runs in WSL?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d inspect PID 1 and the filesystem containing the exercise. WSL can run systemd when enabled in a supported setup. A Windows-backed path under /mnt/c may evaluate permissions through Windows ACLs and optional Linux metadata. I’d repeat a permissions exercise in the distribution’s home directory and confirm the failure on a representative Linux VM before recommending a production change.

**Follow-up — Why can chmod appear ineffective?**

Windows permissions still bound access on a Windows-backed mount.

Documentation-based · [WSL systemd](https://learn.microsoft.com/en-us/windows/wsl/systemd) · [WSL permissions](https://learn.microsoft.com/en-us/windows/wsl/file-permissions) · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html)

</details>

[Intermediate ↑](#intermediate)

## Advanced

- [P1 · L301 · How would you explain isolation and resource limits in containers?](#l301)
- [P1 · L302 · How can an application be CPU-starved on an idle machine?](#l302)
- [P2 · L303 · How would you use pressure stall information during an incident?](#l303)
- [P1 · L304 · Why use virtual memory even on a host with plenty of RAM?](#l304)
- [P2 · L305 · How do you distinguish I/O saturation from an application bottleneck?](#l305)
- [P1 · L306 · What happens between a process opening a path and getting a file descriptor?](#l306)
- [P2 · L307 · Why can two descriptors interfere with each other’s file offsets?](#l307)
- [P1 · L308 · How would you publish a generated configuration atomically and make it crash-resilient?](#l308)
- [P1 · L309 · How do you explain major and minor page faults during a cold start?](#l309)
- [P1 · L310 · How would you estimate actual memory use when twenty workers share libraries?](#l310)
- [P2 · L311 · Can a successful allocation still leave an application vulnerable to memory failure?](#l311)
- [P1 · L312 · What changes when a workload crosses memory.high versus memory.max on cgroup v2?](#l312)
- [P2 · L313 · How do you identify the limiting cgroup when a leaf reports unlimited resources?](#l313)
- [P2 · L314 · How would you split CPU between a latency-sensitive API and a batch queue?](#l314)
- [P1 · L315 · When would you use syscall tracing during an incident?](#l315)
- [P1 · L316 · How can a healthy producer hang when its downstream process slows down?](#l316)
- [P1 · L317 · What risk do memory-mapped readers face when a data file is refreshed?](#l317)
- [P2 · L318 · What does an ext4 journal protect after an unexpected power loss?](#l318)
- [P1 · L319 · How would you harden an existing service without breaking its write path?](#l319)
- [P2 · L320 · How would you budget graceful shutdown for a worker that spawns children?](#l320)
- [P2 · L321 · What failure modes would you design for in a filesystem watcher?](#l321)
- [P1 · L322 · How does an NFS outage change your Linux recovery strategy?](#l322)
- [P2 · L323 · How would you investigate a native crash while protecting customer data?](#l323)
- [P1 · L324 · How would you roll out a kernel update across a fleet with minimal risk?](#l324)
- [P2 · L325 · How do you make a kernel tuning change survive reboot without creating drift?](#l325)

## L301

**How would you explain isolation and resource limits in containers?**

<details><summary>P1 · Spoken answer and follow-up</summary>

Namespaces change what a process can see, such as a PID space, network stack or mount view. Control groups account for resources and can enforce limits. That distinction matters because a healthy host can still contain a throttled or memory-constrained service.

I’d check the process’s cgroup, then compare its counters against host metrics. A process might see a different list of interfaces while still competing for the same CPUs.

**Follow-up — Does a namespace reserve CPU?**

No. CPU distribution and quotas are controlled separately.

Documentation-based · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [namespaces(7)](https://man7.org/linux/man-pages/man7/namespaces.7.html)

</details>

[Advanced ↑](#advanced)

## L302

**How can an application be CPU-starved on an idle machine?**

<details><summary>P1 · Spoken answer and follow-up</summary>

A cgroup can consume its CPU budget before the scheduling period ends. It then waits even if the machine has spare cores. On cgroup v2 I’d compare `cpu.max` and two samples of `cpu.stat`. Increasing throttled periods during latency spikes supports that explanation.

I’d also check parent limits and runnable demand. A canary with an approved budget adjustment helps distinguish throttling from a slow dependency.

**Follow-up — Is one old throttling counter enough?**

No. Measure its change over the affected interval.

Documentation-based · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [Linux PSI](https://docs.kernel.org/accounting/psi.html)

</details>

[Advanced ↑](#advanced)

## L303

**How would you use pressure stall information during an incident?**

<details><summary>P2 · Spoken answer and follow-up</summary>

Pressure stall information measures time lost waiting for resources. I use it to test whether high utilization is actually slowing useful work. For memory and I/O, some means at least one task stalled and full means all non-idle tasks in scope stalled together. I compare trends at the relevant scope.

If I/O pressure rises with disk latency and application timeouts, I’d investigate the storage path. A busy device without stalls might be serving requests well.

**Follow-up — What do avg10 and avg60 describe?**

Smoothed percentages across different time horizons. The total field accumulates stall time in microseconds.

Documentation-based · [Linux PSI](https://docs.kernel.org/accounting/psi.html) · [iostat(1)](https://man7.org/linux/man-pages/man1/iostat.1.html)

</details>

[Advanced ↑](#advanced)

## L304

**Why use virtual memory even on a host with plenty of RAM?**

<details><summary>P1 · Spoken answer and follow-up</summary>

Virtual memory gives each process its own view of addresses and lets the kernel control access to physical pages. That supports isolation, sharing of mapped files and demand paging. An application can reserve address space without touching every page immediately.

That’s why I wouldn’t call a large virtual size a leak. I’d compare resident memory, shared mappings and growth under comparable traffic before drawing a conclusion.

**Follow-up — Can I simply total process RSS?**

Shared pages can be counted repeatedly. Proportional accounting can give a better estimate.

Adapted report · [Kernel memory](https://docs.kernel.org/admin-guide/mm/concepts.html) · [proc_meminfo(5)](https://man7.org/linux/man-pages/man5/proc_meminfo.5.html) · [E6](../research/INTERVIEW-EXPERIENCES.md#e6) · [Overcommit](https://docs.kernel.org/mm/overcommit-accounting.html)

</details>

[Advanced ↑](#advanced)

## L305

**How do you distinguish I/O saturation from an application bottleneck?**

<details><summary>P2 · Spoken answer and follow-up</summary>

I look for evidence across layers. I’d line up application latency, blocked tasks, I/O pressure and device latency over the same interval. In iostat, await includes queue and service time. I’d compare it with the device’s normal workload and queue depth.

If the service stalls but device metrics stay healthy, I’d check a network filesystem or a lock. The busy-time percentage alone is especially misleading on parallel storage.

**Follow-up — Why skip the first report?**

Many sampling tools start with a since-boot summary unless explicitly told otherwise.

Documentation-based · [iostat(1)](https://man7.org/linux/man-pages/man1/iostat.1.html) · [Linux PSI](https://docs.kernel.org/accounting/psi.html) · [vmstat(8)](https://www.man7.org/linux/man-pages/man8/vmstat.8.html)

</details>

[Advanced ↑](#advanced)

## L306

**What happens between a process opening a path and getting a file descriptor?**

<details><summary>P1 · Spoken answer and follow-up</summary>

The kernel resolves path components from a starting directory in the process’s mount view. The virtual filesystem gives applications a common interface across filesystems. After relevant checks, a successful open creates an open file description and returns a descriptor referencing it. That explains why the process can keep using an old file after a deployment replaces the pathname.

**Follow-up — What would you compare on a live host?**

The device and inode behind the descriptor and the current path.

Original on a reported topic · [open(2)](https://man7.org/linux/man-pages/man2/open.2.html) · [inode(7)](https://man7.org/linux/man-pages/man7/inode.7.html) · [path_resolution(7)](https://man7.org/linux/man-pages/man7/path_resolution.7.html) · [E13](../research/INTERVIEW-EXPERIENCES.md#e13) · [mount_namespaces(7)](https://man7.org/linux/man-pages/man7/mount_namespaces.7.html)

</details>

[Advanced ↑](#advanced)

## L307

**Why can two descriptors interfere with each other’s file offsets?**

<details><summary>P2 · Spoken answer and follow-up</summary>

A duplicated descriptor refers to the same open file description, which holds the current offset and file status flags. A fork can share that description across processes too. If two workers inherit a reader, one may advance the offset the other expects. I’d choose independent opens or explicit offsets where workers need separate read positions and test the actual access pattern.

**Follow-up — Are all flags shared?**

No. Close-on-exec is a descriptor flag.

Documentation-based · [open(2)](https://man7.org/linux/man-pages/man2/open.2.html) · [dup(2)](https://man7.org/linux/man-pages/man2/dup.2.html) · [fork(2)](https://man7.org/linux/man-pages/man2/fork.2.html)

</details>

[Advanced ↑](#advanced)

## L308

**How would you publish a generated configuration atomically and make it crash-resilient?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d create a private temporary file on the destination filesystem, set the intended metadata, write and validate it, then sync the file and check errors. I’d rename it over the target and sync the containing directory where supported. Atomic visibility and durability are different guarantees. I’d retain a validated previous version and test filesystem-specific failure behavior before promising crash recovery.

**Follow-up — What about existing readers?**

Open descriptors can keep reading the old inode until the application reopens it.

Documentation-based · [rename(2)](https://man7.org/linux/man-pages/man2/rename.2.html) · [fsync(2)](https://man7.org/linux/man-pages/man2/fsync.2.html) · [write(2)](https://man7.org/linux/man-pages/man2/write.2.html)

</details>

[Advanced ↑](#advanced)

## L309

**How do you explain major and minor page faults during a cold start?**

<details><summary>P1 · Spoken answer and follow-up</summary>

A minor fault can be resolved without fetching the page from storage, for example on first use of zero-filled memory. A major fault generally requires I/O. I’d compare fault rates with startup latency and device reads across cold and warm runs. A burst of minor faults during initialization may be normal, while repeated major faults under steady traffic deserve investigation.

**Follow-up — Does a page fault mean the process crashed?**

No. Many faults are resolved transparently.

Documentation-based · [Kernel memory](https://docs.kernel.org/admin-guide/mm/concepts.html) · [proc_pid_stat(5)](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html) · [pidstat(1)](https://man7.org/linux/man-pages/man1/pidstat.1.html)

</details>

[Advanced ↑](#advanced)

## L310

**How would you estimate actual memory use when twenty workers share libraries?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d avoid summing resident set sizes as the only estimate because shared pages can appear in each worker. Proportional set size divides shared page cost among mappings. I’d use smaps_rollup where available for a representative sample and compare with cgroup accounting. For capacity planning I’d include cache, kernel charges and peaks that a per-process snapshot can miss.

**Follow-up — Why sample selectively?**

Walking many process mappings adds cost and may require extra access.

Documentation-based · [proc_pid_smaps(5)](https://man7.org/linux/man-pages/man5/proc_pid_smaps.5.html) · [proc_pid_status(5)](https://man7.org/linux/man-pages/man5/proc_pid_status.5.html) · [procfs](https://docs.kernel.org/filesystems/proc.html) · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)

</details>

[Advanced ↑](#advanced)

## L311

**Can a successful allocation still leave an application vulnerable to memory failure?**

<details><summary>P2 · Spoken answer and follow-up</summary>

Yes. Reserving virtual address space and backing touched pages are different stages. Linux overcommit policy affects what the kernel accepts up front, while later demand can exceed available memory or a cgroup budget. I’d check allocation errors, commit accounting, resident growth and workload limits. I’d reproduce peak concurrency before considering an overcommit change that affects every service.

**Follow-up — Does strict accounting guarantee no OOM?**

No. Other constraints, including cgroup limits, still apply.

Documentation-based · [Overcommit](https://docs.kernel.org/mm/overcommit-accounting.html) · [proc_meminfo(5)](https://man7.org/linux/man-pages/man5/proc_meminfo.5.html) · [VM settings](https://docs.kernel.org/admin-guide/sysctl/vm.html)

</details>

[Advanced ↑](#advanced)

## L312

**What changes when a workload crosses memory.high versus memory.max on cgroup v2?**

<details><summary>P1 · Spoken answer and follow-up</summary>

Above memory.high the kernel can throttle tasks and push them into reclaim. Latency may increase while the service stays alive. memory.max is the hard boundary where failed reclaim can result in a cgroup OOM. I’d correlate high, max, oom and oom_kill counter changes with request times and parent budgets. I’d adjust the workload before relaxing protection for neighbors.

**Follow-up — Does a high event prove a kill?**

No. A process can spend significant time reclaiming without a kill.

Documentation-based · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [systemd.resource-control](https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html)

</details>

[Advanced ↑](#advanced)

## L313

**How do you identify the limiting cgroup when a leaf reports unlimited resources?**

<details><summary>P2 · Spoken answer and follow-up</summary>

I’d locate the worker’s cgroup and walk its visible ancestors from a host view with permission. A leaf showing max may share a constrained parent with busy siblings. I’d compare the parent’s resource settings and pressure with the leaf’s local and hierarchical events over the same interval. If only the parent saturates, raising the leaf limit won’t fix contention.

**Follow-up — Why distinguish events.local?**

Hierarchical memory events can include descendants. The local file separates events attributed to that level.

Documentation-based · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [Linux PSI](https://docs.kernel.org/accounting/psi.html) · [cgroups(7)](https://man7.org/linux/man-pages/man7/cgroups.7.html)

</details>

[Advanced ↑](#advanced)

## L314

**How would you split CPU between a latency-sensitive API and a batch queue?**

<details><summary>P2 · Spoken answer and follow-up</summary>

I’d distinguish relative weight, bandwidth quota and allowed CPUs. A higher weight gives the API preference under contention, while a quota bounds consumption across a period. An allowed CPU set can restrict where work runs even with spare host capacity. I’d choose weights for sharing and introduce a hard ceiling only for a measured isolation need, then test burst latency.

**Follow-up — What reveals a poor quota?**

Increasing throttled time aligned with tail latency despite capacity elsewhere.

Documentation-based · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [systemd.resource-control](https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html) · [sched(7)](https://man7.org/linux/man-pages/man7/sched.7.html)

</details>

[Advanced ↑](#advanced)

## L315

**When would you use syscall tracing during an incident?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d start with logs and counters. If an authorized test replica still fails to open a known file, I’d trace only the relevant open calls for a short window and inspect the path and returned errno. ENOENT changes my investigation from permissions to missing components. Tracing can pause threads and reveal sensitive data, so I’d minimize scope and stop if latency changes.

**Follow-up — What would a quiet trace mean?**

The chosen process, thread, time window or syscall filter may be wrong.

Original on a reported topic · [strace(1)](https://man7.org/linux/man-pages/man1/strace.1.html) · [open(2)](https://man7.org/linux/man-pages/man2/open.2.html) · [E14](../research/INTERVIEW-EXPERIENCES.md#e14) · [E15](../research/INTERVIEW-EXPERIENCES.md#e15)

</details>

[Advanced ↑](#advanced)

## L316

**How can a healthy producer hang when its downstream process slows down?**

<details><summary>P1 · Spoken answer and follow-up</summary>

A pipe has finite buffering. If readers keep the pipe open but stop draining it, a blocking writer can wait when it fills. I’d inspect both ends and verify the consumer is making progress before scaling producers. If every read end closes instead, the writer can receive SIGPIPE or observe EPIPE when that signal is handled or ignored.

**Follow-up — Why can EOF be delayed?**

Any surviving write descriptor can keep the pipe open.

Documentation-based · [pipe(7)](https://man7.org/linux/man-pages/man7/pipe.7.html) · [signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html)

</details>

[Advanced ↑](#advanced)

## L317

**What risk do memory-mapped readers face when a data file is refreshed?**

<details><summary>P1 · Spoken answer and follow-up</summary>

With a mapping the reader accesses file-backed pages through memory. If an updater truncates the same file, later access beyond the new end can raise SIGBUS. I’d build and validate a replacement separately and publish it atomically on the same filesystem. Readers still need a version boundary and a safe remap strategy, because existing mappings can continue referencing old data.

**Follow-up — Does changing the pathname update the mapping?**

No. It refers to the previously mapped object.

Documentation-based · [mmap(2)](https://man7.org/linux/man-pages/man2/mmap.2.html) · [inode(7)](https://man7.org/linux/man-pages/man7/inode.7.html) · [rename(2)](https://man7.org/linux/man-pages/man2/rename.2.html)

</details>

[Advanced ↑](#advanced)

## L318

**What does an ext4 journal protect after an unexpected power loss?**

<details><summary>P2 · Spoken answer and follow-up</summary>

It helps restore filesystem consistency by replaying committed journal transactions. What happens to application data depends on the journaling mode, write ordering and durability requests. I’d avoid promising the latest database transaction simply because the filesystem mounts cleanly. I’d check the database’s own recovery log and verify acknowledged writes under the configured storage guarantees.

**Follow-up — Can journaling replace backups?**

No. A valid deletion can also be committed and replayed.

Documentation-based · [ext4 journal](https://docs.kernel.org/filesystems/ext4/journal.html) · [fsync(2)](https://man7.org/linux/man-pages/man2/fsync.2.html) · [write(2)](https://man7.org/linux/man-pages/man2/write.2.html)

</details>

[Advanced ↑](#advanced)

## L319

**How would you harden an existing service without breaking its write path?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d inventory required files, runtime directories, devices and network operations on a test replica. Then I’d run under a dedicated identity, restrict privileges and make most paths read-only with explicit writable areas where systemd supports them. I’d test startup, rotation, uploads and recovery. A service that reads configuration successfully may still fail much later when it needs temporary storage.

**Follow-up — Does ReadWritePaths override Unix permissions?**

No. It doesn’t grant access denied by the underlying filesystem.

Documentation-based · [systemd.exec](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html) · [mount_namespaces(7)](https://man7.org/linux/man-pages/man7/mount_namespaces.7.html) · [capabilities(7)](https://man7.org/linux/man-pages/man7/capabilities.7.html)

</details>

[Advanced ↑](#advanced)

## L320

**How would you budget graceful shutdown for a worker that spawns children?**

<details><summary>P2 · Spoken answer and follow-up</summary>

I’d map the process tree and identify which component receives the stop request. The worker should stop taking jobs, finish or safely hand off existing work and reap its children. I’d align the application deadline, supervisor timeout and traffic drain window. With systemd I’d review KillMode and stop behavior so descendants don’t outlive a unit or lose in-flight work.

**Follow-up — What would you measure?**

Last accepted job, final acknowledgement, remaining processes and any replayed jobs.

Documentation-based · [systemd.service](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html) · [systemd.kill](https://www.freedesktop.org/software/systemd/man/latest/systemd.kill.html) · [signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html) · [systemd.unit](https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html)

</details>

[Advanced ↑](#advanced)

## L321

**What failure modes would you design for in a filesystem watcher?**

<details><summary>P2 · Spoken answer and follow-up</summary>

I’d treat notifications as a hint to reconcile with the directory. Watches can run out, queues can overflow and atomic replacement can leave a watch attached to the old inode. I’d monitor the parent directory when replacement is expected, handle overflow by rescanning within a bounded scope and make updates idempotent. I’d measure watch use before changing shared kernel limits.

**Follow-up — Will every write generate a distinct event?**

No. Identical unread events may be coalesced.

Documentation-based · [inotify(7)](https://man7.org/linux/man-pages/man7/inotify.7.html) · [inotify_add_watch(2)](https://man7.org/linux/man-pages/man2/inotify_add_watch.2.html) · [Filesystem settings](https://docs.kernel.org/admin-guide/sysctl/fs.html)

</details>

[Advanced ↑](#advanced)

## L322

**How does an NFS outage change your Linux recovery strategy?**

<details><summary>P1 · Spoken answer and follow-up</summary>

The application may block in a filesystem operation while local disks look idle. I’d inspect mount options and server telemetry without recursively touching the stalled tree. Hard mounts can retry for a long time. Switching to soft behavior can return errors to applications and risk data integrity. I’d favor restoring connectivity or a coordinated failover with explicit writer ownership.

**Follow-up — Why avoid an immediate second writer?**

The original client can resume outstanding operations when the server recovers.

Original on a reported topic · [nfs(5)](https://man7.org/linux/man-pages/man5/nfs.5.html) · [findmnt(8)](https://man7.org/linux/man-pages/man8/findmnt.8.html) · [vmstat(8)](https://www.man7.org/linux/man-pages/man8/vmstat.8.html) · [E14](../research/INTERVIEW-EXPERIENCES.md#e14)

</details>

[Advanced ↑](#advanced)

## L323

**How would you investigate a native crash while protecting customer data?**

<details><summary>P2 · Spoken answer and follow-up</summary>

I’d capture the signal, time, executable build and deployment version first. On a configured system I’d inspect core metadata with `coredumpctl list` before requesting the dump itself. Memory images may contain tokens and user data. I’d analyze an authorized copy with matching symbols in a restricted environment and record only sanitized stack evidence. I’d prefer a reproducible staging crash.

**Follow-up — Why might no core exist?**

Resource limits, dumpability, storage policy and the configured handler all matter.

Documentation-based · [coredumpctl(1)](https://man7.org/linux/man-pages/man1/coredumpctl.1.html) · [core(5)](https://man7.org/linux/man-pages/man5/core.5.html) · [getrlimit(2)](https://man7.org/linux/man-pages/man2/getrlimit.2.html)

</details>

[Advanced ↑](#advanced)

## L324

**How would you roll out a kernel update across a fleet with minimal risk?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d group hosts by hardware and workload and verify recovery access and a known-good boot option. After draining one representative canary I’d boot the new kernel and confirm `uname -r`, mounts, drivers and real service traffic. I’d compare latency and kernel errors through a workload cycle before expanding in batches that preserve redundancy. New boot failures would halt the rollout.

**Follow-up — What would trigger rollback?**

A reproducible driver regression or a service error increase beyond the agreed budget.

Original on a reported topic · [uname(1)](https://man7.org/linux/man-pages/man1/uname.1.html) · [bootup](https://www.freedesktop.org/software/systemd/man/latest/bootup.html) · [lsblk(8)](https://man7.org/linux/man-pages/man8/lsblk.8.html) · [E13](../research/INTERVIEW-EXPERIENCES.md#e13)

</details>

[Advanced ↑](#advanced)

## L325

**How do you make a kernel tuning change survive reboot without creating drift?**

<details><summary>P2 · Spoken answer and follow-up</summary>

I’d identify the exact parameter, scope and owning configuration first. A live sysctl value can differ from the file that will be applied at boot, and some settings are namespaced. I’d record the old value, test a measured hypothesis on a canary and manage the persistent definition through configuration review. I’d verify both after reboot and restore both if behavior regresses.

**Follow-up — What can override a drop-in?**

A later applicable configuration or another component writing the live value.

Documentation-based · [sysctl(8)](https://man7.org/linux/man-pages/man8/sysctl.8.html) · [sysctl.d(5)](https://man7.org/linux/man-pages/man5/sysctl.d.5.html) · [namespaces(7)](https://man7.org/linux/man-pages/man7/namespaces.7.html)

</details>

[Advanced ↑](#advanced)

## Quick revision

Cover the cues and answer these 46 P0 questions aloud. Return to the linked question to check the full answer.

- [L101 · What is Linux, and what do you support as a DevOps engineer?](#l101)

  I think of Linux in two layers.

- [L102 · How do processes and threads differ in practice?](#l102)

  A process gives an application its own address space.

- [L103 · What does execute permission mean on a directory?](#l103)

  It allows searching the directory, so a process can reach a known child name.

- [L104 · How would you explain a hard link versus a symbolic link?](#l104)

  A hard link is another directory entry for the same inode.

- [L105 · How do you check whether a filesystem is filling up?](#l105)

  I start with the path the application actually writes to.

- [L106 · How do you check that a service is running?](#l106)

  On a systemd host I’d check `systemctl status api.service` for state, its main process and recent failures.

- [L107 · How would you stop a process safely?](#l107)

  I’d identify the owner and supervisor, check whether it is serving traffic, and drain work first.

- [L110 · You land on an unfamiliar VM. How do you identify the environment before changing it?](#l110)

  I’d start with `id`, `uname -r` and `/etc/os-release` to separate my privileges, the running kernel and the distribution.

- [L111 · How do you decide whether to look in /etc, /var, /run, /proc or /sys?](#l111)

  For an API I’d look under `/etc` for configuration, `/var` for changing data such as logs or state, and `/run` for runtime objects like sockets.

- [L112 · What exactly does an inode tell you about a file?](#l112)

  I think of a directory entry as a name pointing to an inode.

- [L113 · How would you explain mode 0640 on a service configuration file?](#l113)

  The owner can read and write, the group can read and others have no access through those ordinary bits.

- [L114 · How would you explain passwd, shadow and the group database to a new teammate?](#l114)

  On a local Linux system `/etc/passwd` describes accounts including UID, primary GID, home and shell.

- [L116 · How do you identify the right process when many workers share one name?](#l116)

  I’d start with `pgrep -x worker` to find candidates.

- [L117 · Walk me through R, S, D, T and Z in process output.](#l117)

  R is running or ready to run.

- [L118 · How would you find recent errors without opening a multi-gigabyte log in an editor?](#l118)

  I’d bound the search first. For a service I’d use `journalctl -u api.service --since '10 min ago' -n 100 --no-pager`.

- [L121 · What are standard input, output and error, and when would you separate them?](#l121)

  The conventional descriptors are 0 for input, 1 for output and 2 for errors.

- [L122 · What’s the difference between a disk, a partition, a filesystem and a mount point?](#l122)

  A disk exposes blocks. A partition divides its address space.

- [L124 · How do start, enable and mask differ for a systemd service?](#l124)

  Start requests activation now. Enable installs the relationships defined for startup or another target.

- [L126 · Where would you look for an application error versus a kernel error?](#l126)

  I’d query the application unit’s journal or its own log sink for request failures.

- [L201 · How do you interpret the three load averages?](#l201)

  They describe recent demand over approximately one, five and fifteen minutes.

- [L202 · What matters more than the free memory number?](#l202)

  I look at MemAvailable, which estimates how much memory could be used without swapping.

- [L203 · What would you do about zombie processes?](#l203)

  A zombie has exited. The kernel keeps a small record until its parent collects the exit status.

- [L209 · What responsibilities does PID 1 have inside a container?](#l209)

  PID 1 is the init process for its PID namespace.

- [L210 · How do you read a Linux ACL when a named user still cannot write?](#l210)

  I’d use `getfacl` to find the matching user entry and the mask.

- [L212 · Why might a running service have different groups from the account shown by id?](#l212)

  The process has a set of credentials loaded when it started or changed identity.

- [L216 · How would you explain soft and hard resource limits to a developer?](#l216)

  The soft limit is the current enforced threshold.

- [L222 · How do Requires, Wants and After change service startup?](#l222)

  Wants pulls in another unit with a weaker dependency.

- [L401 · The API is slow and load has doubled. Is CPU the cause?](../interview-questions/linux-scenarios-and-tricky.md#l401)

  I’d read the later vmstat rows. A sustained run queue above capacity with little idle CPU points toward compute pressure. Many blocked tasks with idle CPU send me to storage or other waits. I’d confirm a hot process with fresh samples.

- [L402 · A worker exits with 137 while the host has free RAM. How do you prove an OOM kill?](../interview-questions/linux-scenarios-and-tricky.md#l402)

  I’d correlate kernel messages with a rise in oom_kill for the affected cgroup and check local and ancestor limits. Exit 137 alone is inconclusive. A replacement process may belong to a new group.

- [L403 · Writes fail after a large log was removed. Why is space still missing?](../interview-questions/linux-scenarios-and-tricky.md#l403)

  If blocks are full but visible files are small, I’d match an unlinked descriptor’s device and size to the affected filesystem. Without that evidence I’d check inaccessible trees, snapshots and reserved space.

- [L404 · There are free gigabytes but no new files can be created. What next?](../interview-questions/linux-scenarios-and-tricky.md#l404)

  If IFree is zero on the target mount, I’d narrow the scan to the suspected producer. If inodes remain, I’d check quotas and whether the application writes through a different mount.

- [L405 · A service fails with permission denied after deployment. How do you isolate it?](../interview-questions/linux-scenarios-and-tricky.md#l405)

  I’d check parent search permissions, group membership and ACL masks. If those allow access, I’d inspect the unit sandbox, mount flags and security-policy denials. A successful root test would hide the problem.

- [L408 · A log grows by 2 GB every hour. Which process is writing it?](../interview-questions/linux-scenarios-and-tricky.md#l408)

  I’d match the device and inode and look for an FD such as 3w or 3u. That identifies a possible writer. I’d compare growth across samples and check the logging route. Process I/O counters cover all files. A logging daemon may be writing on another service’s behalf.

- [L409 · You stop a noisy worker and it immediately comes back. How do you stop it safely?](../interview-questions/linux-scenarios-and-tricky.md#l409)

  A different PID or start time suggests replacement. I’d check the service, timer, socket or orchestrator. The same PID in D suggests an outstanding wait. A zombie has already exited.

- [L410 · The new release fails with systemd status 203/EXEC. Where do you start?](../interview-questions/linux-scenarios-and-tricky.md#l410)

  203/EXEC points to failure executing the configured program. I’d check the effective command, path traversal, executable mode, interpreter and noexec options. A missing loader can produce a confusing missing-file error.

- [L411 · The backup timer keeps elapsing but the service ran only once. Why?](../interview-questions/linux-scenarios-and-tricky.md#l411)

  A timer doesn’t restart a unit that is already active. A successful oneshot with RemainAfterExit=yes can stay active after its command ends. An actually running backup could also be taking longer than its interval.

- [L412 · One deployment user gets SSH publickey denied while teammates can log in. What next?](../interview-questions/linux-scenarios-and-tricky.md#l412)

  An authentication refusal means I reached an SSH server. I’d correlate the client’s offered public key fingerprint with the server reason and the actual authorized key source. Some systems log under sshd or use a central identity service.

- [L413 · After an fstab edit the VM boots into emergency mode. How do you recover?](../interview-questions/linux-scenarios-and-tricky.md#l413)

  I’d compare the failing mount unit and configured UUID with the attached filesystem. A typo, late device and damaged volume require different fixes. I’d avoid starting any writer on an empty mount point.

- [L420 · One tenant cannot upload files while everyone else can. Blocks and inodes are available. What next?](../interview-questions/linux-scenarios-and-tricky.md#l420)

  EDQUOT points toward a quota. I’d check user, group and project quotas where supported and compare the application’s own tenant limit. An ordinary access error would send me back to permissions.

- [L501 · Can a process really use more than 100 percent CPU?](../interview-questions/linux-scenarios-and-tricky.md#l501)

  Yes. In a per-core display a multithreaded process can consume more than one CPU.

- [L502 · Does an active systemd unit prove the API is available?](../interview-questions/linux-scenarios-and-tricky.md#l502)

  No. Active describes a unit state.

- [L506 · Can you remove a file you cannot write to?](../interview-questions/linux-scenarios-and-tricky.md#l506)

  Yes, if I’m allowed to remove the directory entry.

- [L507 · A file’s ctime changed but its checksum didn’t. Was the file recreated?](../interview-questions/linux-scenarios-and-tricky.md#l507)

  I can’t infer that. ctime records a change to inode status, such as a mode or owner change.

- [L508 · Why does ls show a 100 GB file while du reports only a few megabytes?](../interview-questions/linux-scenarios-and-tricky.md#l508)

  A sparse file has a logical length that can include holes without allocated blocks.

- [L512 · A unit is masked but still shows active. Is systemd contradicting itself?](../interview-questions/linux-scenarios-and-tricky.md#l512)

  No. Masking blocks future activation, while a unit that was already running can continue until it is stopped.

- [L514 · Does a successful kill -0 mean the service is healthy?](../interview-questions/linux-scenarios-and-tricky.md#l514)

  No signal is delivered. The call checks whether a target exists and whether the caller could signal it.

## References

Reviewed 2026-12-29. Links inside each answer go directly to the applicable manual or candidate report. This index covers both Linux files and the incident cards. Search terms are included for earlier reference IDs. Check the target host’s version before applying guidance.

- [E3](../research/INTERVIEW-EXPERIENCES.md#e3) · Candidate account
- [E5](../research/INTERVIEW-EXPERIENCES.md#e5) · Candidate account
- [E6](../research/INTERVIEW-EXPERIENCES.md#e6) · Candidate account
- [E8](../research/INTERVIEW-EXPERIENCES.md#e8) · Candidate account
- [E13](../research/INTERVIEW-EXPERIENCES.md#e13) · Candidate account
- [E14](../research/INTERVIEW-EXPERIENCES.md#e14) · Candidate account
- [E15](../research/INTERVIEW-EXPERIENCES.md#e15) · Candidate account
- [E16](../research/INTERVIEW-EXPERIENCES.md#e16) · Candidate account
- [E17](../research/INTERVIEW-EXPERIENCES.md#e17) · Candidate account
- [E18](../research/INTERVIEW-EXPERIENCES.md#e18) · Candidate account
- [E19](../research/INTERVIEW-EXPERIENCES.md#e19) · Candidate account
- [E20](../research/INTERVIEW-EXPERIENCES.md#e20) · Candidate account
- [E21](../research/INTERVIEW-EXPERIENCES.md#e21) · Candidate account
- [L1 · proc_loadavg(5)](https://man7.org/linux/man-pages/man5/proc_loadavg.5.html) — find `runnable`
- [L2 · proc_meminfo(5)](https://man7.org/linux/man-pages/man5/proc_meminfo.5.html) — find `MemAvailable`
- [L3 · ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html) — find `defunct`
- [L4 · vmstat(8)](https://www.man7.org/linux/man-pages/man8/vmstat.8.html) — find `reboot`
- [L5 · inode(7)](https://man7.org/linux/man-pages/man7/inode.7.html) — find `links`
- [L6 · unlink(2)](https://man7.org/linux/man-pages/man2/unlink.2.html) — find `open`
- [L7 · path_resolution(7)](https://man7.org/linux/man-pages/man7/path_resolution.7.html) — find `permission`
- [L8 · signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html) — find `SIGKILL`
- [L9 · wait(2)](https://man7.org/linux/man-pages/man2/wait.2.html) — find `zombie`
- [L10 · df(1)](https://man7.org/linux/man-pages/man1/df.1.html) — find `inodes`
- [L11 · du(1)](https://man7.org/linux/man-pages/man1/du.1.html) — find `file system`
- [L12 · systemctl](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) — find `reload`
- [L13 · journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) — find `--since`
- [L14 · cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) — find `oom_kill`
- [L15 · Linux PSI](https://docs.kernel.org/accounting/psi.html) — find `some`
- [L16 · getrlimit(2)](https://man7.org/linux/man-pages/man2/getrlimit.2.html) — find `RLIMIT_NOFILE`
- [L17 · acl(5)](https://www.man7.org/linux/man-pages/man5/acl.5.html) — find `mask`
- [L18 · iostat(1)](https://man7.org/linux/man-pages/man1/iostat.1.html) — find `await`
- [L19 · namespaces(7)](https://man7.org/linux/man-pages/man7/namespaces.7.html) — find `isolates`
- [L20 · execve(2)](https://man7.org/linux/man-pages/man2/execve.2.html) — find `interpreter`
- [L21 · bootup](https://www.freedesktop.org/software/systemd/man/latest/bootup.html) — find `initrd`
- [L22 · lsof(8)](https://man7.org/linux/man-pages/man8/lsof.8.html) — find `+L1`
- [L23 · umask(2)](https://man7.org/linux/man-pages/man2/umask.2.html) — find `default ACL`
- [L24 · pthreads(7)](https://man7.org/linux/man-pages/man7/pthreads.7.html) — find `stack`
- [L25 · Kernel memory](https://docs.kernel.org/admin-guide/mm/concepts.html) — find `virtual`
- [L26 · findmnt(8)](https://man7.org/linux/man-pages/man8/findmnt.8.html) — find `--target`
- [L27 · top(1)](https://man7.org/linux/man-pages/man1/top.1.html) — find `threads`
- [L28 · proc_pid_fd(5)](https://man7.org/linux/man-pages/man5/proc_pid_fd.5.html) — find `descriptors`
- [L29 · symlink(7)](https://man7.org/linux/man-pages/man7/symlink.7.html) — find `symbolic`
- [L30 · namei(1)](https://man7.org/linux/man-pages/man1/namei.1.html) — find `mode`
- [L31 · open(2)](https://man7.org/linux/man-pages/man2/open.2.html) — find `descriptor`
- [L32 · fork(2)](https://man7.org/linux/man-pages/man2/fork.2.html) — find `child`
- [L33 · id(1)](https://man7.org/linux/man-pages/man1/id.1.html) — find `groups`
- [L34 · ls(1)](https://man7.org/linux/man-pages/man1/ls.1.html) — find `long`
- [L35 · uname(1)](https://man7.org/linux/man-pages/man1/uname.1.html) — find `kernel`
- [L36 · os-release(5)](https://man7.org/linux/man-pages/man5/os-release.5.html) — find `operating`
- [L37 · lsblk(8)](https://man7.org/linux/man-pages/man8/lsblk.8.html) — find `mountpoints`
- [L38 · lvm(8)](https://man7.org/linux/man-pages/man8/lvm.8.html) — find `physical`
- [L39 · apt(8)](https://manpages.debian.org/bookworm/apt/apt.8.en.html) — find `update`
- [L40 · stat(1)](https://man7.org/linux/man-pages/man1/stat.1.html) — find `inode`
- [L41 · free(1)](https://man7.org/linux/man-pages/man1/free.1.html) — find `available`
- [L42 · hier(7)](https://man7.org/linux/man-pages/man7/hier.7.html)
- [L43 · credentials(7)](https://man7.org/linux/man-pages/man7/credentials.7.html)
- [L44 · passwd(5)](https://man7.org/linux/man-pages/man5/passwd.5.html)
- [L45 · shadow(5)](https://man7.org/linux/man-pages/man5/shadow.5.html)
- [L46 · getent(1)](https://man7.org/linux/man-pages/man1/getent.1.html)
- [L47 · chmod(1)](https://man7.org/linux/man-pages/man1/chmod.1.html)
- [L48 · chown(1)](https://man7.org/linux/man-pages/man1/chown.1.html)
- [L49 · capabilities(7)](https://man7.org/linux/man-pages/man7/capabilities.7.html)
- [L50 · pgrep(1)](https://man7.org/linux/man-pages/man1/pgrep.1.html)
- [L51 · kill(2)](https://man7.org/linux/man-pages/man2/kill.2.html)
- [L52 · proc_pid_io(5)](https://man7.org/linux/man-pages/man5/proc_pid_io.5.html)
- [L53 · proc_pid_fdinfo(5)](https://man7.org/linux/man-pages/man5/proc_pid_fdinfo.5.html)
- [L55 · proc_pid_status(5)](https://man7.org/linux/man-pages/man5/proc_pid_status.5.html)
- [L56 · proc_pid_smaps(5)](https://man7.org/linux/man-pages/man5/proc_pid_smaps.5.html)
- [L57 · proc_pid_stat(5)](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html)
- [L58 · pidstat(1)](https://man7.org/linux/man-pages/man1/pidstat.1.html)
- [L59 · sched(7)](https://man7.org/linux/man-pages/man7/sched.7.html)
- [L60 · renice(1)](https://man7.org/linux/man-pages/man1/renice.1.html)
- [L62 · pipe(7)](https://man7.org/linux/man-pages/man7/pipe.7.html)
- [L63 · tail(1)](https://man7.org/linux/man-pages/man1/tail.1.html)
- [L64 · find(1)](https://man7.org/linux/man-pages/man1/find.1.html)
- [L65 · grep(1)](https://man7.org/linux/man-pages/man1/grep.1.html)
- [L67 · fstab(5)](https://man7.org/linux/man-pages/man5/fstab.5.html)
- [L68 · mount(8)](https://man7.org/linux/man-pages/man8/mount.8.html)
- [L69 · umount(8)](https://man7.org/linux/man-pages/man8/umount.8.html)
- [L70 · swapon(8)](https://man7.org/linux/man-pages/man8/swapon.8.html)
- [L71 · logrotate(8)](https://man7.org/linux/man-pages/man8/logrotate.8.html)
- [L72 · lslocks(8)](https://man7.org/linux/man-pages/man8/lslocks.8.html)
- [L73 · flock(2)](https://man7.org/linux/man-pages/man2/flock.2.html)
- [L74 · rename(2)](https://man7.org/linux/man-pages/man2/rename.2.html)
- [L75 · fsync(2)](https://man7.org/linux/man-pages/man2/fsync.2.html)
- [L76 · write(2)](https://man7.org/linux/man-pages/man2/write.2.html)
- [L77 · dup(2)](https://man7.org/linux/man-pages/man2/dup.2.html)
- [L78 · tmpfs](https://docs.kernel.org/filesystems/tmpfs.html)
- [L79 · mount_namespaces(7)](https://man7.org/linux/man-pages/man7/mount_namespaces.7.html)
- [L81 · cgroups(7)](https://man7.org/linux/man-pages/man7/cgroups.7.html)
- [L82 · kill(1)](https://man7.org/linux/man-pages/man1/kill.1.html)
- [L84 · strace(1)](https://man7.org/linux/man-pages/man1/strace.1.html)
- [L85 · dmesg(1)](https://man7.org/linux/man-pages/man1/dmesg.1.html)
- [L86 · proc(5)](https://man7.org/linux/man-pages/man5/proc.5.html)
- [L87 · nice(1)](https://man7.org/linux/man-pages/man1/nice.1.html)
- [L88 · nohup(1)](https://man7.org/linux/man-pages/man1/nohup.1.html)
- [L89 · proc_pid_exe(5)](https://man7.org/linux/man-pages/man5/proc_pid_exe.5.html)
- [L90 · fuser(1)](https://man7.org/linux/man-pages/man1/fuser.1.html)
- [L91 · ss(8)](https://man7.org/linux/man-pages/man8/ss.8.html)
- [L94 · nsswitch.conf(5)](https://man7.org/linux/man-pages/man5/nsswitch.conf.5.html)
- [L95 · lsattr(1)](https://man7.org/linux/man-pages/man1/lsattr.1.html)
- [L96 · chattr(1)](https://man7.org/linux/man-pages/man1/chattr.1.html)
- [L98 · ld.so(8)](https://man7.org/linux/man-pages/man8/ld.so.8.html)
- [L99 · ldd(1)](https://man7.org/linux/man-pages/man1/ldd.1.html)
- [L101 · systemd.service](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html)
- [L102 · systemd.unit](https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html)
- [L103 · systemd.exec](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html)
- [L104 · systemd.timer](https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html)
- [L105 · systemd.kill](https://www.freedesktop.org/software/systemd/man/latest/systemd.kill.html)
- [L106 · systemd.resource-control](https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html)
- [L107 · systemd-analyze](https://www.freedesktop.org/software/systemd/man/latest/systemd-analyze.html)
- [L108 · journald.conf](https://www.freedesktop.org/software/systemd/man/latest/journald.conf.html)
- [L109 · systemd.time](https://www.freedesktop.org/software/systemd/man/latest/systemd.time.html)
- [L110 · timedatectl](https://www.freedesktop.org/software/systemd/man/latest/timedatectl.html)
- [L111 · systemd.mount](https://www.freedesktop.org/software/systemd/man/latest/systemd.mount.html)
- [L113 · crontab(5)](https://man7.org/linux/man-pages/man5/crontab.5.html)
- [L114 · flock(1)](https://man7.org/linux/man-pages/man1/flock.1.html)
- [L115 · ausearch(8)](https://man7.org/linux/man-pages/man8/ausearch.8.html)
- [L116 · selinux(8)](https://man7.org/linux/man-pages/man8/selinux.8.html)
- [L117 · Ubuntu AppArmor](https://documentation.ubuntu.com/server/how-to/security/apparmor/)
- [L119 · VM settings](https://docs.kernel.org/admin-guide/sysctl/vm.html)
- [L121 · Overcommit](https://docs.kernel.org/mm/overcommit-accounting.html)
- [L122 · Filesystem settings](https://docs.kernel.org/admin-guide/sysctl/fs.html)
- [L123 · proc_pid_mountinfo(5)](https://man7.org/linux/man-pages/man5/proc_pid_mountinfo.5.html)
- [L124 · procfs](https://docs.kernel.org/filesystems/proc.html)
- [L125 · pid_namespaces(7)](https://man7.org/linux/man-pages/man7/pid_namespaces.7.html)
- [L126 · fallocate(2)](https://man7.org/linux/man-pages/man2/fallocate.2.html)
- [L127 · blkid(8)](https://man7.org/linux/man-pages/man8/blkid.8.html)
- [L128 · proc_stat(5)](https://man7.org/linux/man-pages/man5/proc_stat.5.html)
- [L129 · fifo(7)](https://man7.org/linux/man-pages/man7/fifo.7.html)
- [L131 · ls(1)](https://man7.org/linux/man-pages/man1/ls.1.html)
- [L132 · dpkg-query(1)](https://manpages.debian.org/bookworm/dpkg/dpkg-query.1.en.html)
- [L133 · sshd_config](https://man.openbsd.org/sshd_config)
- [L134 · sshd](https://man.openbsd.org/sshd)
- [L135 · ssh(1)](https://man7.org/linux/man-pages/man1/ssh.1.html)
- [L138 · systemd-journald.service(8)](https://man7.org/linux/man-pages/man8/systemd-journald.service.8.html)
- [L139 · fsck(8)](https://man7.org/linux/man-pages/man8/fsck.8.html)
- [L141 · nfs(5)](https://man7.org/linux/man-pages/man5/nfs.5.html)
- [L142 · ext4 journal](https://docs.kernel.org/filesystems/ext4/journal.html)
- [L146 · getfacl(1)](https://man7.org/linux/man-pages/man1/getfacl.1.html)
- [L147 · stat(2)](https://man7.org/linux/man-pages/man2/stat.2.html)
- [L148 · proc_pid_limits(5)](https://man7.org/linux/man-pages/man5/proc_pid_limits.5.html)
- [L150 · proc_uptime(5)](https://man7.org/linux/man-pages/man5/proc_uptime.5.html)
- [L151 · sysctl(8)](https://man7.org/linux/man-pages/man8/sysctl.8.html)
- [L152 · sysctl.d(5)](https://man7.org/linux/man-pages/man5/sysctl.d.5.html)
- [L153 · awk(1p)](https://man7.org/linux/man-pages/man1/awk.1p.html)
- [L154 · sort(1)](https://man7.org/linux/man-pages/man1/sort.1.html)
- [L155 · uniq(1)](https://man7.org/linux/man-pages/man1/uniq.1.html)
- [L157 · null(4)](https://man7.org/linux/man-pages/man4/null.4.html)
- [L158 · inotify(7)](https://man7.org/linux/man-pages/man7/inotify.7.html)
- [L160 · lscpu(1)](https://man7.org/linux/man-pages/man1/lscpu.1.html)
- [L162 · Linux RAID](https://docs.kernel.org/admin-guide/md.html)
- [L163 · tar(1)](https://man7.org/linux/man-pages/man1/tar.1.html)
- [L172 · quota(1)](https://man7.org/linux/man-pages/man1/quota.1.html)
- [L175 · mmap(2)](https://man7.org/linux/man-pages/man2/mmap.2.html)
- [L176 · unix(7)](https://man7.org/linux/man-pages/man7/unix.7.html)
- [L177 · coredumpctl(1)](https://man7.org/linux/man-pages/man1/coredumpctl.1.html)
- [L178 · core(5)](https://man7.org/linux/man-pages/man5/core.5.html)
- [L180 · proc_pid_cwd(5)](https://man7.org/linux/man-pages/man5/proc_pid_cwd.5.html)
- [L183 · daemon(7)](https://man7.org/linux/man-pages/man7/daemon.7.html)
- [L185 · readlink(1)](https://man7.org/linux/man-pages/man1/readlink.1.html)
- [L188 · tmpfiles.d(5)](https://man7.org/linux/man-pages/man5/tmpfiles.d.5.html)
- [L190 · WSL permissions](https://learn.microsoft.com/en-us/windows/wsl/file-permissions)
- [L191 · WSL systemd](https://learn.microsoft.com/en-us/windows/wsl/systemd)
- [L192 · rsync(1)](https://man7.org/linux/man-pages/man1/rsync.1.html)
- [L193 · sudo(8)](https://manpages.debian.org/bookworm/sudo/sudo.8.en.html)
- [L194 · inotify_add_watch(2)](https://man7.org/linux/man-pages/man2/inotify_add_watch.2.html)
- [L195 · su(1)](https://man7.org/linux/man-pages/man1/su.1.html)
- [L196 · crontab(1)](https://man7.org/linux/man-pages/man1/crontab.1.html)
- [L197 · link(2)](https://man7.org/linux/man-pages/man2/link.2.html)
- [L198 · clock_gettime(2)](https://man7.org/linux/man-pages/man2/clock_gettime.2.html)
- [L199 · systemd.socket](https://www.freedesktop.org/software/systemd/man/latest/systemd.socket.html)
- [L200 · GNU readelf](https://sourceware.org/binutils/docs/binutils/readelf.html)
- [L201 · elf(5)](https://man7.org/linux/man-pages/man5/elf.5.html)

[Home](../README.md) · [Concepts](../interview-questions/linux-concepts.md) · [Scenarios and tricky](../interview-questions/linux-scenarios-and-tricky.md) · [Debug](../cheatsheets/linux.md)
