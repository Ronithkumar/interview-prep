# Linux · Tricky questions

[Home](../README.md) · [Linux](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Scenario-based](04-scenario-based.md) · [Debugging cheatsheet →](06-debugging-cheatsheet.md)

## Questions

- [L501 · Can a process really use more than 100 percent CPU?](#l501)
- [L502 · Does an active systemd unit prove the API is available?](#l502)
- [L503 · Why might kill -9 appear ineffective?](#l503)
- [L504 · Why does umask 022 usually produce 644 for files and 755 for directories?](#l504)
- [L505 · Does exit code 137 establish that a container ran out of memory?](#l505)

## L501

**Can a process really use more than 100 percent CPU?**

P0 · Documentation-based · [L3](https://man7.org/linux/man-pages/man1/ps.1.html) · [L27](https://man7.org/linux/man-pages/man1/top.1.html)

**Say it aloud**

Yes. In a per-core display a multithreaded process can consume more than one CPU. I’d ask which tool and normalization mode produced the number. I’d also distinguish interval sampling from a lifetime average.

A displayed 250 percent can mean about two and a half cores during a sample. I’d compare that with the workload’s quota before calling it saturation.

**Follow-up — Would ps and top always agree?**

No. Their sampling periods and normalization can differ.

[Questions ↑](#questions)

## L502

**Does an active systemd unit prove the API is available?**

P0 · Documentation-based · [L12](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) · [L13](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html)

**Say it aloud**

No. Active describes a unit state. A oneshot can even remain active after its command exits. I’d check the unit type, expected process, socket and a user-visible operation.

If the health endpoint succeeds but purchases fail, I’d trace a purchase with safe test data and check downstream dependencies. Restarting the process could erase the evidence.

**Follow-up — Why might a unit start even when disabled?**

Another unit, socket activation or a manual request can start it.

[Questions ↑](#questions)

## L503

**Why might kill -9 appear ineffective?**

P1 · Documentation-based · [L8](https://man7.org/linux/man-pages/man7/signal.7.html) · [L9](https://man7.org/linux/man-pages/man2/wait.2.html) · [L3](https://man7.org/linux/man-pages/man1/ps.1.html)

**Say it aloud**

I’d distinguish a zombie, an uninterruptible wait and a supervisor launching a replacement. SIGKILL cannot be caught, but that does not guarantee immediate disappearance from a process listing. I’d compare PID, parent, start time and state across samples.

A Z needs the parent to collect status. A D task needs investigation of its wait. A new PID points to supervision. Repeatedly killing workers can prolong an outage.

**Follow-up — What detail protects against PID reuse?**

Verify start time and service identity immediately before any action.

[Questions ↑](#questions)

## L504

**Why does umask 022 usually produce 644 for files and 755 for directories?**

P1 · Documentation-based · [L23](https://man7.org/linux/man-pages/man2/umask.2.html) · [L34](https://man7.org/linux/man-pages/man1/ls.1.html)

**Say it aloud**

The creator requests a mode and the mask removes bits. Typical requests are 0666 for regular files and 0777 for directories. Applying the same mask leaves different results because the file did not request execute bits.

When an installer creates a private file with 0600, the same mask leaves it private. I’d also check for an inherited default ACL if observed permissions differ.

**Follow-up — Is subtraction a reliable model?**

No. The operation clears bits that were requested. It cannot borrow or add permissions.

[Questions ↑](#questions)

## L505

**Does exit code 137 establish that a container ran out of memory?**

P1 · Documentation-based · [L14](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [L2](https://man7.org/linux/man-pages/man5/proc_meminfo.5.html)

**Say it aloud**

No. Under the usual shell convention 137 is consistent with signal 9. A forced shutdown or even a program explicitly returning 137 can look similar. I’d ask what recorded the termination and match the timestamp to kernel or runtime evidence.

If the supervisor reached its shutdown deadline and no OOM evidence appears, I’d investigate the stop path before increasing memory.

**Follow-up — What corroborates OOM?**

A matching runtime reason, kernel event or relevant increase in cgroup kill counters.

[Questions ↑](#questions)

---

[Home](../README.md) · [Linux](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Scenario-based](04-scenario-based.md) · [Debugging cheatsheet →](06-debugging-cheatsheet.md)
