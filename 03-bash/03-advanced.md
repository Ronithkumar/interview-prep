# Bash · Advanced

[Home](../README.md) · [Bash](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Intermediate](02-intermediate.md) · [Scenario-based →](04-scenario-based.md)

## Questions

- [B301 · Why is a counter zero after a pipeline reads ten records?](#b301)
- [B302 · How would you make cleanup safe after a failed script?](#b302)
- [B303 · How would you run checks concurrently without losing failures?](#b303)
- [B304 · How would you find the most active clients in a 100 GB access log?](#b304)
- [B305 · How do shell options affect command substitutions?](#b305)

## B301

**Why is a counter zero after a pipeline reads ten records?**

P1 · Documentation-based · [B5](https://man7.org/linux/man-pages/man1/bash.1.html) · [B23](https://www.shellcheck.net/wiki/SC2030)

**Say it aloud**

By default, Bash normally runs pipeline stages in subshell environments. A loop in the last stage can update a copy of my variable and then exit. I’d redirect a file directly into the loop if the loop needs to update the current shell.

For a generated stream, process substitution can keep the consumer local. I’d handle producer failure separately because the loop’s return status alone cannot establish that the producer finished successfully.

**Follow-up — What about lastpipe?**

With that option enabled and job control off, Bash can run the last pipeline stage in the current shell.

[Questions ↑](#questions)

## B302

**How would you make cleanup safe after a failed script?**

P1 · Documentation-based · [B19](https://man7.org/linux/man-pages/man1/bash.1.html) · [B14](https://man7.org/linux/man-pages/man1/mktemp.1.html)

**Say it aloud**

I’d create a private temporary resource, verify creation and register cleanup for the exact resource I own. I’d preserve the original exit status so a cleanup error cannot disguise the main failure. I’d make cleanup safe to repeat and handle termination deliberately.

For a report export, the previous good report stays visible until a complete replacement is validated. A failed run leaves the prior output intact and records any cleanup problem.

**Follow-up — Will an EXIT trap always run?**

No. A forced kill or machine failure can prevent cleanup. Plan stale-resource recovery.

[Questions ↑](#questions)

## B303

**How would you run checks concurrently without losing failures?**

P1 · Original on a reported topic · [B9](https://man7.org/linux/man-pages/man1/bash.1.html) · [B18](https://man7.org/linux/man-pages/man1/timeout.1.html) · [E2](../research/INTERVIEW-EXPERIENCES.md#e2)

**Say it aloud**

I’d bound concurrency to protect the dependency, set deadlines and keep a mapping from each background PID to its target. I’d collect individual statuses with wait and handle timeout separately. I’d also account for cancellation so work does not continue after a job is abandoned.

For a set of approved health checks I’d report per-target failures and an overall status. I’d retry only transient, safe requests with a cap and delay.

**Follow-up — Why not a bare wait?**

In Bash a no-argument wait can return zero after all jobs complete, hiding individual failures.

[Questions ↑](#questions)

## B304

**How would you find the most active clients in a 100 GB access log?**

P2 · Reported question, adapted · [B15](https://man7.org/linux/man-pages/man1/awk.1p.html) · [B25](https://man7.org/linux/man-pages/man1/sort.1.html) · [B26](https://man7.org/linux/man-pages/man1/uniq.1.html) · [E5](../research/INTERVIEW-EXPERIENCES.md#e5)

**Say it aloud**

First I’d verify the client field, proxy behavior, rotation boundary and whether the count must be exact. The memory requirement depends on the number of unique clients. With bounded cardinality I’d stream counts in awk. If distinct keys could exhaust memory I’d external-sort extracted keys, group adjacent duplicates, then rank by numeric count.

I’d run against a protected copy with a scratch quota and compare totals with a small known fixture. Sorting the live log on a busy node could make the incident worse.

**Follow-up — Why sort before uniq?**

It groups only adjacent equal records.

[Questions ↑](#questions)

## B305

**How do shell options affect command substitutions?**

P2 · Documentation-based · [B16](https://man7.org/linux/man-pages/man1/bash.1.html) · [B3](https://man7.org/linux/man-pages/man1/bash.1.html) · [B1](https://man7.org/linux/man-pages/man1/bash.1.html)

**Say it aloud**

I check the actual interpreter and options. In ordinary non-POSIX Bash, a command substitution normally clears errexit unless inherit_errexit is enabled. A failed command followed by a successful print inside the substitution can therefore leave a successful outer assignment.

I’d make the producer return failure explicitly and then validate its output. For release metadata I’d test both a failed lookup and a misleading fallback string under the runner’s exact shell.

**Follow-up — Will pipefail fix this case?**

It changes pipeline status. It cannot automatically handle an unrelated sequence of commands.

[Questions ↑](#questions)

---

[Home](../README.md) · [Bash](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Intermediate](02-intermediate.md) · [Scenario-based →](04-scenario-based.md)
