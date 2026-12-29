# Linux · Basic

[Home](../README.md) · [Linux](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[Intermediate →](02-intermediate.md)

## Questions

- [L101 · What is Linux, and what do you support as a DevOps engineer?](#l101)
- [L102 · How do processes and threads differ in practice?](#l102)
- [L103 · What does execute permission mean on a directory?](#l103)
- [L104 · How would you explain a hard link versus a symbolic link?](#l104)
- [L105 · How do you check whether a filesystem is filling up?](#l105)
- [L106 · How do you check that a service is running?](#l106)
- [L107 · How would you stop a process safely?](#l107)
- [L108 · What happens between powering on a Linux VM and starting the application?](#l108)
- [L109 · How do you approach patching an Ubuntu host?](#l109)

## L101

**What is Linux, and what do you support as a DevOps engineer?**

P0 · Documentation-based · [L35](https://man7.org/linux/man-pages/man1/uname.1.html) · [L36](https://man7.org/linux/man-pages/man5/os-release.5.html)

**Say it aloud**

I think of Linux in two layers. The kernel manages processes, memory, devices and filesystems. A distribution adds the tools and services I operate. That distinction decides where I look when something breaks.

For instance, I’d check `uname -r` for a driver problem and `/etc/os-release` before choosing package instructions. Two hosts can share a distribution and run different kernels.

**Follow-up — Can a container have Ubuntu tools on another distribution?**

Yes. Its filesystem can differ while it shares the host kernel.

[Questions ↑](#questions)

## L102

**How do processes and threads differ in practice?**

P0 · Original on a reported topic · [L3](https://man7.org/linux/man-pages/man1/ps.1.html) · [L24](https://man7.org/linux/man-pages/man7/pthreads.7.html) · [E5](../research/INTERVIEW-EXPERIENCES.md#e5)

**Say it aloud**

A process gives an application its own address space. Threads in it share memory and open descriptors, while each has its own stack and execution state. Sharing makes communication cheap but a bad write can affect every worker.

If one application is using a whole core, I’d look at individual threads with `top -H -p 1234` before deciding whether the entire service needs more CPU.

**Follow-up — Does adding threads guarantee higher throughput?**

No. Contention, CPU limits and serial work can dominate.

[Questions ↑](#questions)

## L103

**What does execute permission mean on a directory?**

P0 · Original on a reported topic · [E3](../research/INTERVIEW-EXPERIENCES.md#e3) · [L7](https://man7.org/linux/man-pages/man7/path_resolution.7.html) · [L17](https://www.man7.org/linux/man-pages/man5/acl.5.html) · [L30](https://man7.org/linux/man-pages/man1/namei.1.html)

**Say it aloud**

It allows searching the directory, so a process can reach a known child name. Read permission controls listing names. Creating or removing entries normally needs write and search permissions on the parent. I check each component as the service identity.

A readable config can still fail if the service cannot cross its parent directory. I’d inspect `namei -l /srv/app/config` and any ACL before changing access.

**Follow-up — Can you delete a read-only file?**

Often yes, if parent permissions allow it. Sticky directories, immutable flags and read-only mounts can prevent it.

[Questions ↑](#questions)

## L104

**How would you explain a hard link versus a symbolic link?**

P0 · Documentation-based · [L5](https://man7.org/linux/man-pages/man7/inode.7.html) · [L6](https://man7.org/linux/man-pages/man2/unlink.2.html) · [L29](https://man7.org/linux/man-pages/man7/symlink.7.html)

**Say it aloud**

A hard link is another directory entry for the same inode. A symbolic link is its own object containing a path that is resolved when used. Hard links normally stay within one filesystem. A symlink can cross filesystems and can dangle.

For a release pointer I’d use a symlink so I can select another version. For two names that must share file content, I’d consider a hard link and check the device and inode.

**Follow-up — Does removing the first name destroy the file?**

A remaining hard link keeps it reachable. Open descriptors can also keep an unlinked file alive.

[Questions ↑](#questions)

## L105

**How do you check whether a filesystem is filling up?**

P0 · Original on a reported topic · [L10](https://man7.org/linux/man-pages/man1/df.1.html) · [L11](https://man7.org/linux/man-pages/man1/du.1.html) · [L5](https://man7.org/linux/man-pages/man7/inode.7.html) · [E8](../research/INTERVIEW-EXPERIENCES.md#e8)

**Say it aloud**

I start with the path the application actually writes to. I use `df -h /var` for filesystem blocks and `df -i /var` for inodes. If blocks are tight I’d use a bounded directory scan on the same mount. If inodes are tight I’d look for a surge of small files.

For example, millions of tiny session files can prevent new writes while a dashboard still shows gigabytes available.

**Follow-up — Why might du be smaller?**

It can miss open unlinked files, inaccessible directories and storage outside the selected tree.

[Questions ↑](#questions)

## L106

**How do you check that a service is running?**

P0 · Reported question, adapted · [L12](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) · [L13](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) · [E8](../research/INTERVIEW-EXPERIENCES.md#e8)

**Say it aloud**

On a systemd host I’d check `systemctl status api.service` for state, its main process and recent failures. I’d follow with the unit journal around the incident and confirm the expected listener. That tells me about the supervisor and the process.

To show that users can actually reach the API, I’d also check a representative request from the affected network. A running process can still fail database calls.

**Follow-up — What does enabled mean?**

The unit has enablement links for activation, which does not establish its current state.

[Questions ↑](#questions)

## L107

**How would you stop a process safely?**

P0 · Documentation-based · [L8](https://man7.org/linux/man-pages/man7/signal.7.html) · [L9](https://man7.org/linux/man-pages/man2/wait.2.html) · [L3](https://man7.org/linux/man-pages/man1/ps.1.html)

**Say it aloud**

I’d identify the owner and supervisor, check whether it is serving traffic, and drain work first. For a managed service I’d use its documented stop procedure. SIGTERM gives a process a chance to clean up. SIGKILL cannot be handled and bypasses application cleanup.

For a queue worker, I’d check in-flight work and redelivery before escalating. Afterward I’d verify completion and watch for automatic restart.

**Follow-up — Can SIGKILL always make a task disappear immediately?**

A task in uninterruptible sleep may remain until the kernel wait ends.

[Questions ↑](#questions)

## L108

**What happens between powering on a Linux VM and starting the application?**

P1 · Documentation-based · [L21](https://www.freedesktop.org/software/systemd/man/latest/bootup.html) · [L12](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html)

**Say it aloud**

On a typical system the firmware starts a boot loader, which loads the kernel and often an initramfs. Early userspace locates the root filesystem. The system manager then brings up dependent units. I use the last successful stage to narrow the search.

If the console shows the root volume cannot mount, I’d investigate storage and early boot. If login works, I can usually move straight to failed units and their journals.

**Follow-up — Does every container boot this way?**

No. Its initial process can be the application itself.

[Questions ↑](#questions)

## L109

**How do you approach patching an Ubuntu host?**

P1 · Documentation-based · [L39](https://manpages.debian.org/bookworm/apt/apt.8.en.html) · [L36](https://man7.org/linux/man-pages/man5/os-release.5.html)

**Say it aloud**

I separate refreshing package metadata from changing installed software. On an apt system, updating indexes changes what versions can be selected. Upgrading actually changes packages. Before an upgrade I’d review the proposed packages, dependencies and restart requirements.

I’d patch a drained canary, run a representative transaction, compare error rates and keep a known-good image available. Stateful data needs its own recovery plan.

**Follow-up — Does installing a new kernel change the running one immediately?**

In the ordinary package workflow the new kernel is selected on reboot.

[Questions ↑](#questions)

---

[Home](../README.md) · [Linux](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[Intermediate →](02-intermediate.md)
