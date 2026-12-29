# Bash · Interview questions

[Home](../README.md) · [Concepts](../interview-questions/bash-concepts.md) · [Scenarios and tricky](../interview-questions/bash-scenarios-and-tricky.md) · [Debug](../cheatsheets/bash.md) · [Speaking guide](../SPEAKING.md)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Quick revision](#quick-revision) · [References](#references)

Predict each result before looking at the explanation. Then explain the smallest test that would prove your answer. Examples target Bash 5 on GNU/Linux. Cron implementations and CI runner shells vary.

## Basic

- [B101 · Why might the same script behave differently under sh and Bash?](#b101)
- [B102 · Why do you quote variable expansions?](#b102)
- [B103 · How would you forward arguments without changing them?](#b103)
- [B104 · How should a deployment script handle exit status?](#b104)
- [B105 · How do stdout and stderr affect a CI pipeline?](#b105)
- [B106 · What does $! tell you after starting a background job?](#b106)
- [B107 · Why does a variable vanish when I run another script?](#b107)
- [B108 · When would you choose grep, sed or awk?](#b108)

## B101

**Why might the same script behave differently under sh and Bash?**

<details><summary>Answer and follow-up</summary>

P0 · Documentation-based · [B8](https://man7.org/linux/man-pages/man1/bash.1.html) · [L20](https://man7.org/linux/man-pages/man2/execve.2.html)

**Say it aloud**

I check how the script was launched. Direct execution uses its interpreter line on Linux. Running `sh job.sh` explicitly selects sh, which may be a different shell. That matters for arrays, double brackets and Bash-specific variables.

If a CI job works locally but rejects an array, I’d check the runner’s invocation and Bash version. I’d either declare Bash as a dependency or rewrite for the required portable shell.

**Follow-up — Does a Bash shebang fix an explicit sh invocation?**

No. The chosen interpreter already has control.

</details>

[Basic ↑](#basic)

## B102

**Why do you quote variable expansions?**

<details><summary>Answer and follow-up</summary>

P0 · Documentation-based · [B2](https://man7.org/linux/man-pages/man1/bash.1.html) · [B21](https://www.shellcheck.net/wiki/SC2086)

**Say it aloud**

I quote an expansion when I want its value to remain one argument. Otherwise Bash can split it into words and then expand filename patterns. That can silently change which files a command receives.

For a path like `build results/log` I’d pass `"$path"`. For several paths I’d store each as an array element. That preserves boundaries without escaping a command string manually.

**Follow-up — Does quoting stop option interpretation?**

No. Use an option terminator where supported or an unambiguous path.

</details>

[Basic ↑](#basic)

## B103

**How would you forward arguments without changing them?**

<details><summary>Answer and follow-up</summary>

P0 · Documentation-based · [B7](https://man7.org/linux/man-pages/man1/bash.1.html) · [B2](https://man7.org/linux/man-pages/man1/bash.1.html)

**Say it aloud**

Inside a wrapper I’d use `"$@"` because each positional parameter stays a separate argument, even an empty one. Quoted `"$*"` joins them using the first character of IFS under normal settings. That distinction is visible when callers supply spaces.

For example, forwarding a two-word release label and an empty optional field should still pass two arguments. I’d test the count and print each harmless fixture argument separately.

**Follow-up — What happens with no arguments?**

Quoted `"$@"` expands to zero arguments when used alone.

</details>

[Basic ↑](#basic)

## B104

**How should a deployment script handle exit status?**

<details><summary>Answer and follow-up</summary>

P0 · Documentation-based · [B1](https://man7.org/linux/man-pages/man1/bash.1.html) · [B10](https://man7.org/linux/man-pages/man1/grep.1.html)

**Say it aloud**

I treat an exit code as part of the command’s interface. Zero normally means success, but a nonzero value may describe an expected outcome. I test the command directly or capture its status immediately before another command overwrites it.

For grep, a missing match returns one and a normal execution error returns two in GNU grep. I’d allow a missing optional marker, while a read error should fail the step.

**Follow-up — What can quiet grep hide?**

GNU grep with -q can return success after finding a match even if an error occurred.

</details>

[Basic ↑](#basic)

## B105

**How do stdout and stderr affect a CI pipeline?**

<details><summary>Answer and follow-up</summary>

P0 · Documentation-based · [B6](https://man7.org/linux/man-pages/man1/bash.1.html)

**Say it aloud**

Standard output usually carries results, while standard error carries diagnostics. A normal pipe connects stdout to the next command’s input. If I mix diagnostics into structured data I can break the consumer even though the producer succeeded.

For a script returning JSON I’d send progress messages to stderr, validate the result separately and preserve both streams with appropriate redaction in CI.

**Follow-up — What does 2>&1 mean?**

Duplicate the current destination of descriptor 1 onto descriptor 2 at this point in the redirections.

</details>

[Basic ↑](#basic)

## B106

**What does $! tell you after starting a background job?**

<details><summary>Answer and follow-up</summary>

P0 · Reported question, adapted · [B7](https://man7.org/linux/man-pages/man1/bash.1.html) · [B9](https://man7.org/linux/man-pages/man1/bash.1.html) · [E5](../research/INTERVIEW-EXPERIENCES.md#e5)

**Say it aloud**

In Bash it gives the PID associated with the most recently backgrounded job. I save it immediately because another launch can replace it. Starting successfully tells me very little about whether the work completed.

For two independent package checks, I’d save each PID, wait for each explicitly and report the status for each package. That keeps a failed background check from being hidden by a successful foreground step.

**Follow-up — Is $? the same value?**

No. It records the most recent foreground pipeline status.

</details>

[Basic ↑](#basic)

## B107

**Why does a variable vanish when I run another script?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [B8](https://man7.org/linux/man-pages/man1/bash.1.html) · [B7](https://man7.org/linux/man-pages/man1/bash.1.html)

**Say it aloud**

A regular shell variable stays in its shell. Exporting it includes it in the environment of programs started afterward, and a child cannot directly change its parent’s variables. I decide which values are inputs and which need to be returned.

For a release identifier I’d pass an explicit argument or a scoped environment value. To return a result I’d capture a clean output stream. I avoid exporting sensitive values broadly.

**Follow-up — Would sourcing the script change that?**

Yes. It runs in the caller and can change its variables, options and working directory.

</details>

[Basic ↑](#basic)

## B108

**When would you choose grep, sed or awk?**

<details><summary>Answer and follow-up</summary>

P1 · Original on a reported topic · [B15](https://man7.org/linux/man-pages/man1/awk.1p.html) · [B10](https://man7.org/linux/man-pages/man1/grep.1.html) · [B27](https://man7.org/linux/man-pages/man1/sed.1.html) · [E8](../research/INTERVIEW-EXPERIENCES.md#e8)

**Say it aloud**

I choose by the shape of the task. Grep selects matching records, sed applies stream edits and awk handles fields and aggregation. I’d first confirm whether the input is a simple line format or structured data requiring a parser.

For whitespace-separated service and status fields, I’d use awk to count failures by service. I wouldn’t split arbitrary JSON or quoted CSV on punctuation because valid values can contain it.

**Follow-up — What do you test first?**

A small fixture with malformed, empty and representative successful records.

</details>

[Basic ↑](#basic)

## Intermediate

- [B201 · How do you prevent a failed build from looking green through tee?](#b201)
- [B202 · Would you use set -e in every automation script?](#b202)
- [B203 · How would you read a file without damaging whitespace or backslashes?](#b203)
- [B204 · How would you process filenames containing spaces and newlines?](#b204)
- [B205 · How do you capture output and still notice failure?](#b205)
- [B206 · How do you stop two scheduled jobs from overlapping?](#b206)
- [B207 · When is a Bash array better than a string of options?](#b207)

## B201

**How do you prevent a failed build from looking green through tee?**

<details><summary>Answer and follow-up</summary>

P0 · Documentation-based · [B1](https://man7.org/linux/man-pages/man1/bash.1.html) · [B4](https://man7.org/linux/man-pages/man1/bash.1.html)

**Say it aloud**

By default Bash returns the last pipeline stage’s status. A successful logger can therefore hide a failed build. I’d use pipefail where appropriate and capture PIPESTATUS immediately when I need to distinguish producer and logger failures.

A failing build and a full log disk require different fixes. I’d keep both statuses, preserve the first useful error and stop promotion if either mandatory step failed.

**Follow-up — Which failure does pipefail return?**

The rightmost nonzero status by pipeline position, or zero when all stages succeed.

</details>

[Intermediate ↑](#intermediate)

## B202

**Would you use set -e in every automation script?**

<details><summary>Answer and follow-up</summary>

P0 · Documentation-based · [B3](https://man7.org/linux/man-pages/man1/bash.1.html) · [B19](https://man7.org/linux/man-pages/man1/bash.1.html)

**Say it aloud**

I treat errexit as a guardrail with context-dependent exceptions. Commands used as conditions, some AND or OR list elements and most nonfinal pipeline elements can behave differently. I still handle critical failures explicitly and define which outcomes are acceptable.

If a migration fails, I’d stop promotion in an explicit branch and record the migration state. An automatic shell exit cannot decide whether partial changes are safe to retry.

**Follow-up — Does an ERR trap catch everything?**

No. Many of the same conditional exceptions apply.

</details>

[Intermediate ↑](#intermediate)

## B203

**How would you read a file without damaging whitespace or backslashes?**

<details><summary>Answer and follow-up</summary>

P0 · Documentation-based · [B24](https://www.shellcheck.net/wiki/SC2162) · [B2](https://man7.org/linux/man-pages/man1/bash.1.html) · [B7](https://man7.org/linux/man-pages/man1/bash.1.html)

**Say it aloud**

For ordinary text I’d use a loop with `IFS= read -r line` and redirect the file into the loop. Empty IFS prevents trimming and -r keeps backslashes literal. I also decide whether to accept a final record without a newline.

For configuration imports I’d test a leading space, a blank line, a backslash and an unterminated final line. If the format allows the last one I’d explicitly handle the remaining nonempty value.

**Follow-up — Can this preserve arbitrary binary data?**

No. Shell variables cannot store embedded NUL bytes.

</details>

[Intermediate ↑](#intermediate)

## B204

**How would you process filenames containing spaces and newlines?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [B11](https://man7.org/linux/man-pages/man1/find.1.html) · [B28](https://man7.org/linux/man-pages/man1/xargs.1.html) · [B17](https://man7.org/linux/man-pages/man1/bash.1.html)

**Say it aloud**

I’d preserve filename boundaries end to end. When possible I’d ask find to pass names directly to a command using its exec action. For a pipeline between compatible tools I’d use a NUL-delimited producer and consumer. Newlines can be part of a valid filename.

I’d test the workflow with a leading dash, spaces and a newline in a disposable directory. The receiving program still needs to handle options safely.

**Follow-up — Why avoid parsing ls?**

Its display is meant for people and cannot reliably preserve arbitrary filename boundaries.

</details>

[Intermediate ↑](#intermediate)

## B205

**How do you capture output and still notice failure?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [B16](https://man7.org/linux/man-pages/man1/bash.1.html) · [B22](https://www.shellcheck.net/wiki/SC2155)

**Say it aloud**

I separate declaring a local variable from assigning a command substitution. An assignment-only command takes the status of its last substitution, while a declaration builtin can mask it. I test the assignment and handle failure immediately.

In a release lookup I’d stop if the command fails and separately validate that a successful lookup returned a nonempty version. A zero exit code alone is insufficient for that contract.

**Follow-up — Does command substitution preserve trailing newlines?**

It removes trailing newlines. Internal newlines survive in the value.

</details>

[Intermediate ↑](#intermediate)

## B206

**How do you stop two scheduled jobs from overlapping?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [B13](https://man7.org/linux/man-pages/man1/flock.1.html) · [B12](https://man7.org/linux/man-pages/man5/crontab.5.html)

**Say it aloud**

For a single host I’d use a lock held for the full critical section. With flock I can choose a bounded wait or a nonblocking attempt and report contention separately. I’d also make the operation repeatable in case the first run finishes only part of its work.

For a backup I’d record whether a run succeeded, failed or skipped because another copy was active. I’d alert if repeated skips threaten the recovery objective.

**Follow-up — Is a local lock enough for replicas on different machines?**

No. Use a coordinated lease or a scheduler with the required scope.

</details>

[Intermediate ↑](#intermediate)

## B207

**When is a Bash array better than a string of options?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [B17](https://man7.org/linux/man-pages/man1/bash.1.html) · [B21](https://www.shellcheck.net/wiki/SC2086)

**Say it aloud**

I use an array when constructing a command with optional flags and values. Each element stays one argument when expanded as `"${args[@]}"`. A plain string cannot reliably represent nested quoting, empty values and arbitrary whitespace.

For a deployment wrapper I’d append a flag and its validated value as separate elements and pass them directly. I’d avoid eval because it would interpret data as shell syntax.

**Follow-up — Can every sh run this?**

No. Require Bash or use a portable positional-parameter approach.

</details>

[Intermediate ↑](#intermediate)

## Advanced

- [B301 · Why is a counter zero after a pipeline reads ten records?](#b301)
- [B302 · How would you make cleanup safe after a failed script?](#b302)
- [B303 · How would you run checks concurrently without losing failures?](#b303)
- [B304 · How would you find the most active clients in a 100 GB access log?](#b304)
- [B305 · How do shell options affect command substitutions?](#b305)

## B301

**Why is a counter zero after a pipeline reads ten records?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [B5](https://man7.org/linux/man-pages/man1/bash.1.html) · [B23](https://www.shellcheck.net/wiki/SC2030)

**Say it aloud**

By default, Bash normally runs pipeline stages in subshell environments. A loop in the last stage can update a copy of my variable and then exit. I’d redirect a file directly into the loop if the loop needs to update the current shell.

For a generated stream, process substitution can keep the consumer local. I’d handle producer failure separately because the loop’s return status alone cannot establish that the producer finished successfully.

**Follow-up — What about lastpipe?**

With that option enabled and job control off, Bash can run the last pipeline stage in the current shell.

</details>

[Advanced ↑](#advanced)

## B302

**How would you make cleanup safe after a failed script?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [B19](https://man7.org/linux/man-pages/man1/bash.1.html) · [B14](https://man7.org/linux/man-pages/man1/mktemp.1.html)

**Say it aloud**

I’d create a private temporary resource, verify creation and register cleanup for the exact resource I own. I’d preserve the original exit status so a cleanup error cannot disguise the main failure. I’d make cleanup safe to repeat and handle termination deliberately.

For a report export, the previous good report stays visible until a complete replacement is validated. A failed run leaves the prior output intact and records any cleanup problem.

**Follow-up — Will an EXIT trap always run?**

No. A forced kill or machine failure can prevent cleanup. Plan stale-resource recovery.

</details>

[Advanced ↑](#advanced)

## B303

**How would you run checks concurrently without losing failures?**

<details><summary>Answer and follow-up</summary>

P1 · Original on a reported topic · [B9](https://man7.org/linux/man-pages/man1/bash.1.html) · [B18](https://man7.org/linux/man-pages/man1/timeout.1.html) · [E2](../research/INTERVIEW-EXPERIENCES.md#e2)

**Say it aloud**

I’d bound concurrency to protect the dependency, set deadlines and keep a mapping from each background PID to its target. I’d collect individual statuses with wait and handle timeout separately. I’d also account for cancellation so work does not continue after a job is abandoned.

For a set of approved health checks I’d report per-target failures and an overall status. I’d retry only transient, safe requests with a cap and delay.

**Follow-up — Why not a bare wait?**

In Bash a no-argument wait can return zero after all jobs complete, hiding individual failures.

</details>

[Advanced ↑](#advanced)

## B304

**How would you find the most active clients in a 100 GB access log?**

<details><summary>Answer and follow-up</summary>

P2 · Reported question, adapted · [B15](https://man7.org/linux/man-pages/man1/awk.1p.html) · [B25](https://man7.org/linux/man-pages/man1/sort.1.html) · [B26](https://man7.org/linux/man-pages/man1/uniq.1.html) · [E5](../research/INTERVIEW-EXPERIENCES.md#e5)

**Say it aloud**

First I’d verify the client field, proxy behavior, rotation boundary and whether the count must be exact. The memory requirement depends on the number of unique clients. With bounded cardinality I’d stream counts in awk. If distinct keys could exhaust memory I’d external-sort extracted keys, group adjacent duplicates, then rank by numeric count.

I’d run against a protected copy with a scratch quota and compare totals with a small known fixture. Sorting the live log on a busy node could make the incident worse.

**Follow-up — Why sort before uniq?**

It groups only adjacent equal records.

</details>

[Advanced ↑](#advanced)

## B305

**How do shell options affect command substitutions?**

<details><summary>Answer and follow-up</summary>

P2 · Documentation-based · [B16](https://man7.org/linux/man-pages/man1/bash.1.html) · [B3](https://man7.org/linux/man-pages/man1/bash.1.html) · [B1](https://man7.org/linux/man-pages/man1/bash.1.html)

**Say it aloud**

I check the actual interpreter and options. In ordinary non-POSIX Bash, a command substitution normally clears errexit unless inherit_errexit is enabled. A failed command followed by a successful print inside the substitution can therefore leave a successful outer assignment.

I’d make the producer return failure explicitly and then validate its output. For release metadata I’d test both a failed lookup and a misleading fallback string under the runner’s exact shell.

**Follow-up — Will pipefail fix this case?**

It changes pipeline status. It cannot automatically handle an unrelated sequence of commands.

</details>

[Advanced ↑](#advanced)

## Quick revision

Cover the cue below each P0 question. Give your answer, then follow the link for the example and follow-up.

- [B101 · Why might the same script behave differently under sh and Bash?](#b101)

  I check how the script was launched. Direct execution uses its interpreter line on Linux. Running `sh job.sh` explicitly selects sh, which may be a different shell.

- [B102 · Why do you quote variable expansions?](#b102)

  I quote an expansion when I want its value to remain one argument. Otherwise Bash can split it into words and then expand filename patterns.

- [B103 · How would you forward arguments without changing them?](#b103)

  Inside a wrapper I’d use `"$@"` because each positional parameter stays a separate argument, even an empty one. Quoted `"$*"` joins them using the first character of IFS under normal settings.

- [B104 · How should a deployment script handle exit status?](#b104)

  I treat an exit code as part of the command’s interface. Zero normally means success, but a nonzero value may describe an expected outcome.

- [B105 · How do stdout and stderr affect a CI pipeline?](#b105)

  Standard output usually carries results, while standard error carries diagnostics. A normal pipe connects stdout to the next command’s input.

- [B106 · What does $! tell you after starting a background job?](#b106)

  In Bash it gives the PID associated with the most recently backgrounded job. I save it immediately because another launch can replace it.

- [B201 · How do you prevent a failed build from looking green through tee?](#b201)

  By default Bash returns the last pipeline stage’s status. A successful logger can therefore hide a failed build.

- [B202 · Would you use set -e in every automation script?](#b202)

  I treat errexit as a guardrail with context-dependent exceptions. Commands used as conditions, some AND or OR list elements and most nonfinal pipeline elements can behave differently.

- [B203 · How would you read a file without damaging whitespace or backslashes?](#b203)

  For ordinary text I’d use a loop with `IFS= read -r line` and redirect the file into the loop. Empty IFS prevents trimming and -r keeps backslashes literal.

- [B401 · A backup works manually and fails under cron. Where do you start?](bash-scenarios-and-tricky.md#b401)

  If there is no start event I’d check schedule, timezone and daemon logs. If the run starts but a command is missing, I’d compare PATH, working directory and interpreter in a sanitized test. My interactive crontab may belong to a different user.

- [B402 · A failed build still promotes an artifact. How would you investigate?](bash-scenarios-and-tricky.md#b402)

  A clean Bash fixture prints zero then one. If the real wrapper pipes into a successful logger, I’d inspect stage statuses immediately. I’d also check CI rules that explicitly allow failure.

- [B403 · A script processes the wrong number of files only in CI. What would you check?](bash-scenarios-and-tricky.md#b403)

  With normal splitting the counts are two and one. If the count varies by directory I’d also suspect glob expansion. Printing one redacted argument per line on fixtures helps distinguish these cases.

- [B501 · Do `>out 2>&1` and `2>&1 >out` send errors to the same place?](bash-scenarios-and-tricky.md#b501)

  No. Bash processes redirections left to right. In `cmd >out 2>&1` both streams use the file. In `cmd 2>&1 >out` stderr keeps stdout’s original destination.

- [B502 · Why might a script stop after the first counter increment?](bash-scenarios-and-tricky.md#b502)

  An arithmetic command succeeds when its expression evaluates to a nonzero value. A post-increment starting at zero changes the counter to one but evaluates to the old value, zero.

## References

Reviewed 2026-12-29. Reference IDs point to a manual or standard and a search term. Different sections of the same manual may share a URL. Check the version on the target machine.

- [B1 · bash(1) - Linux manual page](https://man7.org/linux/man-pages/man1/bash.1.html) — find `pipefail`
- [B2 · bash(1) - Linux manual page](https://man7.org/linux/man-pages/man1/bash.1.html) — find `word splitting`
- [B3 · bash(1) - Linux manual page](https://man7.org/linux/man-pages/man1/bash.1.html) — find `errexit`
- [B4 · bash(1) - Linux manual page](https://man7.org/linux/man-pages/man1/bash.1.html) — find `PIPESTATUS`
- [B5 · bash(1) - Linux manual page](https://man7.org/linux/man-pages/man1/bash.1.html) — find `lastpipe`
- [B6 · bash(1) - Linux manual page](https://man7.org/linux/man-pages/man1/bash.1.html) — find `redirections`
- [B7 · bash(1) - Linux manual page](https://man7.org/linux/man-pages/man1/bash.1.html) — find `positional parameters`
- [B8 · bash(1) - Linux manual page](https://man7.org/linux/man-pages/man1/bash.1.html) — find `BASH_ENV`
- [B9 · bash(1) - Linux manual page](https://man7.org/linux/man-pages/man1/bash.1.html) — find `wait`
- [B10 · grep(1) - Linux manual page](https://man7.org/linux/man-pages/man1/grep.1.html) — find `exit status`
- [B11 · find(1) - Linux manual page](https://man7.org/linux/man-pages/man1/find.1.html) — find `print0`
- [B12 · crontab(5) - Linux manual page](https://man7.org/linux/man-pages/man5/crontab.5.html) — find `SHELL`
- [B13 · flock(1) - Linux manual page](https://man7.org/linux/man-pages/man1/flock.1.html) — find `nonblock`
- [B14 · mktemp(1) - Linux manual page](https://man7.org/linux/man-pages/man1/mktemp.1.html) — find `template`
- [B15 · awk(1p) - Linux manual page](https://man7.org/linux/man-pages/man1/awk.1p.html) — find `fields`
- [B16 · bash(1) - Linux manual page](https://man7.org/linux/man-pages/man1/bash.1.html) — find `command substitution`
- [B17 · bash(1) - Linux manual page](https://man7.org/linux/man-pages/man1/bash.1.html) — find `associative`
- [B18 · timeout(1) - Linux manual page](https://man7.org/linux/man-pages/man1/timeout.1.html) — find `124`
- [B19 · bash(1) - Linux manual page](https://man7.org/linux/man-pages/man1/bash.1.html) — find `trap`
- [B20 · bash(1) - Linux manual page](https://man7.org/linux/man-pages/man1/bash.1.html) — find `conditional expressions`
- [B21 · ShellCheck: SC2086 – Double quote to prevent globbing and word splitting.](https://www.shellcheck.net/wiki/SC2086) — find `globbing`
- [B22 · ShellCheck: SC2155 – Declare and assign separately to avoid masking return values.](https://www.shellcheck.net/wiki/SC2155) — find `masking`
- [B23 · ShellCheck: SC2030 – Modification of var is local (to subshell caused by pipeline).](https://www.shellcheck.net/wiki/SC2030) — find `subshell`
- [B24 · ShellCheck: SC2162 – `read` without `-r` will mangle backslashes.](https://www.shellcheck.net/wiki/SC2162) — find `backslashes`
- [B25 · sort(1) - Linux manual page](https://man7.org/linux/man-pages/man1/sort.1.html) — find `numeric`
- [B26 · uniq(1) - Linux manual page](https://man7.org/linux/man-pages/man1/uniq.1.html) — find `adjacent`
- [B27 · sed(1) - Linux manual page](https://man7.org/linux/man-pages/man1/sed.1.html) — find `print`
- [B28 · xargs(1) - Linux manual page](https://man7.org/linux/man-pages/man1/xargs.1.html) — find `null`
- [E2](../research/INTERVIEW-EXPERIENCES.md#e2) · Candidate report
- [E5](../research/INTERVIEW-EXPERIENCES.md#e5) · Candidate report
- [E8](../research/INTERVIEW-EXPERIENCES.md#e8) · Candidate report
- [G20 · Git - gitattributes Documentation](https://git-scm.com/docs/gitattributes) — find `eol`
- [G25 · Removing sensitive data from a repository - GitHub Docs](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository) — find `rotate`
- [L20 · execve(2) - Linux manual page](https://man7.org/linux/man-pages/man2/execve.2.html) — find `interpreter`
- [X34 · Secrets Management - OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) — find `rotation`

[Home](../README.md) · [Concepts](../interview-questions/bash-concepts.md) · [Scenarios and tricky](../interview-questions/bash-scenarios-and-tricky.md) · [Debug](../cheatsheets/bash.md) · [Speaking guide](../SPEAKING.md)
