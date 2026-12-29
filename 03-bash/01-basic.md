# Bash · Basic

[Home](../README.md) · [Bash](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[Intermediate →](02-intermediate.md)

## Questions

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

P0 · Documentation-based · [B8](https://man7.org/linux/man-pages/man1/bash.1.html) · [L20](https://man7.org/linux/man-pages/man2/execve.2.html)

**Say it aloud**

I check how the script was launched. Direct execution uses its interpreter line on Linux. Running `sh job.sh` explicitly selects sh, which may be a different shell. That matters for arrays, double brackets and Bash-specific variables.

If a CI job works locally but rejects an array, I’d check the runner’s invocation and Bash version. I’d either declare Bash as a dependency or rewrite for the required portable shell.

**Follow-up — Does a Bash shebang fix an explicit sh invocation?**

No. The chosen interpreter already has control.

[Questions ↑](#questions)

## B102

**Why do you quote variable expansions?**

P0 · Documentation-based · [B2](https://man7.org/linux/man-pages/man1/bash.1.html) · [B21](https://www.shellcheck.net/wiki/SC2086)

**Say it aloud**

I quote an expansion when I want its value to remain one argument. Otherwise Bash can split it into words and then expand filename patterns. That can silently change which files a command receives.

For a path like `build results/log` I’d pass `"$path"`. For several paths I’d store each as an array element. That preserves boundaries without escaping a command string manually.

**Follow-up — Does quoting stop option interpretation?**

No. Use an option terminator where supported or an unambiguous path.

[Questions ↑](#questions)

## B103

**How would you forward arguments without changing them?**

P0 · Documentation-based · [B7](https://man7.org/linux/man-pages/man1/bash.1.html) · [B2](https://man7.org/linux/man-pages/man1/bash.1.html)

**Say it aloud**

Inside a wrapper I’d use `"$@"` because each positional parameter stays a separate argument, even an empty one. Quoted `"$*"` joins them using the first character of IFS under normal settings. That distinction is visible when callers supply spaces.

For example, forwarding a two-word release label and an empty optional field should still pass two arguments. I’d test the count and print each harmless fixture argument separately.

**Follow-up — What happens with no arguments?**

Quoted `"$@"` expands to zero arguments when used alone.

[Questions ↑](#questions)

## B104

**How should a deployment script handle exit status?**

P0 · Documentation-based · [B1](https://man7.org/linux/man-pages/man1/bash.1.html) · [B10](https://man7.org/linux/man-pages/man1/grep.1.html)

**Say it aloud**

I treat an exit code as part of the command’s interface. Zero normally means success, but a nonzero value may describe an expected outcome. I test the command directly or capture its status immediately before another command overwrites it.

For grep, a missing match returns one and a normal execution error returns two in GNU grep. I’d allow a missing optional marker, while a read error should fail the step.

**Follow-up — What can quiet grep hide?**

GNU grep with -q can return success after finding a match even if an error occurred.

[Questions ↑](#questions)

## B105

**How do stdout and stderr affect a CI pipeline?**

P0 · Documentation-based · [B6](https://man7.org/linux/man-pages/man1/bash.1.html)

**Say it aloud**

Standard output usually carries results, while standard error carries diagnostics. A normal pipe connects stdout to the next command’s input. If I mix diagnostics into structured data I can break the consumer even though the producer succeeded.

For a script returning JSON I’d send progress messages to stderr, validate the result separately and preserve both streams with appropriate redaction in CI.

**Follow-up — What does 2>&1 mean?**

Duplicate the current destination of descriptor 1 onto descriptor 2 at this point in the redirections.

[Questions ↑](#questions)

## B106

**What does $! tell you after starting a background job?**

P0 · Reported question, adapted · [B7](https://man7.org/linux/man-pages/man1/bash.1.html) · [B9](https://man7.org/linux/man-pages/man1/bash.1.html) · [E5](../research/INTERVIEW-EXPERIENCES.md#e5)

**Say it aloud**

In Bash it gives the PID associated with the most recently backgrounded job. I save it immediately because another launch can replace it. Starting successfully tells me very little about whether the work completed.

For two independent package checks, I’d save each PID, wait for each explicitly and report the status for each package. That keeps a failed background check from being hidden by a successful foreground step.

**Follow-up — Is $? the same value?**

No. It records the most recent foreground pipeline status.

[Questions ↑](#questions)

## B107

**Why does a variable vanish when I run another script?**

P1 · Documentation-based · [B8](https://man7.org/linux/man-pages/man1/bash.1.html) · [B7](https://man7.org/linux/man-pages/man1/bash.1.html)

**Say it aloud**

A regular shell variable stays in its shell. Exporting it includes it in the environment of programs started afterward, and a child cannot directly change its parent’s variables. I decide which values are inputs and which need to be returned.

For a release identifier I’d pass an explicit argument or a scoped environment value. To return a result I’d capture a clean output stream. I avoid exporting sensitive values broadly.

**Follow-up — Would sourcing the script change that?**

Yes. It runs in the caller and can change its variables, options and working directory.

[Questions ↑](#questions)

## B108

**When would you choose grep, sed or awk?**

P1 · Original on a reported topic · [B15](https://man7.org/linux/man-pages/man1/awk.1p.html) · [B10](https://man7.org/linux/man-pages/man1/grep.1.html) · [B27](https://man7.org/linux/man-pages/man1/sed.1.html) · [E8](../research/INTERVIEW-EXPERIENCES.md#e8)

**Say it aloud**

I choose by the shape of the task. Grep selects matching records, sed applies stream edits and awk handles fields and aggregation. I’d first confirm whether the input is a simple line format or structured data requiring a parser.

For whitespace-separated service and status fields, I’d use awk to count failures by service. I wouldn’t split arbitrary JSON or quoted CSV on punctuation because valid values can contain it.

**Follow-up — What do you test first?**

A small fixture with malformed, empty and representative successful records.

[Questions ↑](#questions)

---

[Home](../README.md) · [Bash](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[Intermediate →](02-intermediate.md)
