# Bash · Intermediate

[Home](../README.md) · [Bash](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Basic](01-basic.md) · [Advanced →](03-advanced.md)

## Questions

- [B201 · How do you prevent a failed build from looking green through tee?](#b201)
- [B202 · Would you use set -e in every automation script?](#b202)
- [B203 · How would you read a file without damaging whitespace or backslashes?](#b203)
- [B204 · How would you process filenames containing spaces and newlines?](#b204)
- [B205 · How do you capture output and still notice failure?](#b205)
- [B206 · How do you stop two scheduled jobs from overlapping?](#b206)
- [B207 · When is a Bash array better than a string of options?](#b207)

## B201

**How do you prevent a failed build from looking green through tee?**

P0 · Documentation-based · [B1](https://man7.org/linux/man-pages/man1/bash.1.html) · [B4](https://man7.org/linux/man-pages/man1/bash.1.html)

**Say it aloud**

By default Bash returns the last pipeline stage’s status. A successful logger can therefore hide a failed build. I’d use pipefail where appropriate and capture PIPESTATUS immediately when I need to distinguish producer and logger failures.

A failing build and a full log disk require different fixes. I’d keep both statuses, preserve the first useful error and stop promotion if either mandatory step failed.

**Follow-up — Which failure does pipefail return?**

The rightmost nonzero status by pipeline position, or zero when all stages succeed.

[Questions ↑](#questions)

## B202

**Would you use set -e in every automation script?**

P0 · Documentation-based · [B3](https://man7.org/linux/man-pages/man1/bash.1.html) · [B19](https://man7.org/linux/man-pages/man1/bash.1.html)

**Say it aloud**

I treat errexit as a guardrail with context-dependent exceptions. Commands used as conditions, some AND or OR list elements and most nonfinal pipeline elements can behave differently. I still handle critical failures explicitly and define which outcomes are acceptable.

If a migration fails, I’d stop promotion in an explicit branch and record the migration state. An automatic shell exit cannot decide whether partial changes are safe to retry.

**Follow-up — Does an ERR trap catch everything?**

No. Many of the same conditional exceptions apply.

[Questions ↑](#questions)

## B203

**How would you read a file without damaging whitespace or backslashes?**

P0 · Documentation-based · [B24](https://www.shellcheck.net/wiki/SC2162) · [B2](https://man7.org/linux/man-pages/man1/bash.1.html) · [B7](https://man7.org/linux/man-pages/man1/bash.1.html)

**Say it aloud**

For ordinary text I’d use a loop with `IFS= read -r line` and redirect the file into the loop. Empty IFS prevents trimming and -r keeps backslashes literal. I also decide whether to accept a final record without a newline.

For configuration imports I’d test a leading space, a blank line, a backslash and an unterminated final line. If the format allows the last one I’d explicitly handle the remaining nonempty value.

**Follow-up — Can this preserve arbitrary binary data?**

No. Shell variables cannot store embedded NUL bytes.

[Questions ↑](#questions)

## B204

**How would you process filenames containing spaces and newlines?**

P1 · Documentation-based · [B11](https://man7.org/linux/man-pages/man1/find.1.html) · [B28](https://man7.org/linux/man-pages/man1/xargs.1.html) · [B17](https://man7.org/linux/man-pages/man1/bash.1.html)

**Say it aloud**

I’d preserve filename boundaries end to end. When possible I’d ask find to pass names directly to a command using its exec action. For a pipeline between compatible tools I’d use a NUL-delimited producer and consumer. Newlines can be part of a valid filename.

I’d test the workflow with a leading dash, spaces and a newline in a disposable directory. The receiving program still needs to handle options safely.

**Follow-up — Why avoid parsing ls?**

Its display is meant for people and cannot reliably preserve arbitrary filename boundaries.

[Questions ↑](#questions)

## B205

**How do you capture output and still notice failure?**

P1 · Documentation-based · [B16](https://man7.org/linux/man-pages/man1/bash.1.html) · [B22](https://www.shellcheck.net/wiki/SC2155)

**Say it aloud**

I separate declaring a local variable from assigning a command substitution. An assignment-only command takes the status of its last substitution, while a declaration builtin can mask it. I test the assignment and handle failure immediately.

In a release lookup I’d stop if the command fails and separately validate that a successful lookup returned a nonempty version. A zero exit code alone is insufficient for that contract.

**Follow-up — Does command substitution preserve trailing newlines?**

It removes trailing newlines. Internal newlines survive in the value.

[Questions ↑](#questions)

## B206

**How do you stop two scheduled jobs from overlapping?**

P1 · Documentation-based · [B13](https://man7.org/linux/man-pages/man1/flock.1.html) · [B12](https://man7.org/linux/man-pages/man5/crontab.5.html)

**Say it aloud**

For a single host I’d use a lock held for the full critical section. With flock I can choose a bounded wait or a nonblocking attempt and report contention separately. I’d also make the operation repeatable in case the first run finishes only part of its work.

For a backup I’d record whether a run succeeded, failed or skipped because another copy was active. I’d alert if repeated skips threaten the recovery objective.

**Follow-up — Is a local lock enough for replicas on different machines?**

No. Use a coordinated lease or a scheduler with the required scope.

[Questions ↑](#questions)

## B207

**When is a Bash array better than a string of options?**

P1 · Documentation-based · [B17](https://man7.org/linux/man-pages/man1/bash.1.html) · [B21](https://www.shellcheck.net/wiki/SC2086)

**Say it aloud**

I use an array when constructing a command with optional flags and values. Each element stays one argument when expanded as `"${args[@]}"`. A plain string cannot reliably represent nested quoting, empty values and arbitrary whitespace.

For a deployment wrapper I’d append a flag and its validated value as separate elements and pass them directly. I’d avoid eval because it would interpret data as shell syntax.

**Follow-up — Can every sh run this?**

No. Require Bash or use a portable positional-parameter approach.

[Questions ↑](#questions)

---

[Home](../README.md) · [Bash](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Basic](01-basic.md) · [Advanced →](03-advanced.md)
