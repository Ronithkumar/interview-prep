# Bash · Tricky questions

[Home](../README.md) · [Bash](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Scenario-based](04-scenario-based.md) · [Debugging cheatsheet →](06-debugging-cheatsheet.md)

## Questions

- [B501 · Do `>out 2>&1` and `2>&1 >out` send errors to the same place?](#b501)
- [B502 · Why might a script stop after the first counter increment?](#b502)
- [B503 · Can a successful early match make a pipeline look unsuccessful?](#b503)
- [B504 · What is the difference between a missing variable and an empty one?](#b504)
- [B505 · Is the right side of a double-bracket equality test always literal?](#b505)

## B501

**Do `>out 2>&1` and `2>&1 >out` send errors to the same place?**

P0 · Original on a reported topic · [B6](https://man7.org/linux/man-pages/man1/bash.1.html) · [E2](../research/INTERVIEW-EXPERIENCES.md#e2)

**Say it aloud**

No. Bash processes redirections left to right. In `cmd >out 2>&1` both streams use the file. In `cmd 2>&1 >out` stderr keeps stdout’s original destination. I picture the destinations at the moment each duplication occurs.

If CI errors appear in the console but the archived file has only normal output, I’d check this ordering before blaming the logging service.

**Follow-up — Does the first form guarantee message order?**

No. Buffering and concurrent writes can reorder visible messages.

[Questions ↑](#questions)

## B502

**Why might a script stop after the first counter increment?**

P0 · Documentation-based · [B3](https://man7.org/linux/man-pages/man1/bash.1.html) · [B20](https://man7.org/linux/man-pages/man1/bash.1.html)

**Say it aloud**

An arithmetic command succeeds when its expression evaluates to a nonzero value. A post-increment starting at zero changes the counter to one but evaluates to the old value, zero. That gives the command status one and can trigger errexit in an ordinary command position.

For a pure update I’d use an assignment with arithmetic expansion. That separates changing a value from testing whether it is nonzero.

**Follow-up — Is a pre-increment always safe?**

No. It also returns failure if the new value is zero.

[Questions ↑](#questions)

## B503

**Can a successful early match make a pipeline look unsuccessful?**

P1 · Documentation-based · [B10](https://man7.org/linux/man-pages/man1/grep.1.html) · [B1](https://man7.org/linux/man-pages/man1/bash.1.html)

**Say it aloud**

Yes. A consumer such as grep with quiet mode may finish immediately after a match. The producer may then write to a closed pipe and receive SIGPIPE. With pipefail that producer status can make the pipeline fail even though a match was found.

I’d inspect both stage statuses and decide whether the task needs the full stream validated. If it does, I’d choose a consumer that reads to the end.

**Follow-up — Should I append a blanket success fallback?**

No. It could hide a real input or processing failure.

[Questions ↑](#questions)

## B504

**What is the difference between a missing variable and an empty one?**

P1 · Documentation-based · [B7](https://man7.org/linux/man-pages/man1/bash.1.html) · [B2](https://man7.org/linux/man-pages/man1/bash.1.html)

**Say it aloud**

A variable can be set to an empty string. In Bash, `${v-default}` uses the default only when v is unset. `${v:-default}` also treats an empty value as missing. I choose the behavior according to the input contract.

For an optional prefix an empty value may be intentional. For a deployment environment I’d reject an empty selection explicitly, especially if the alternative could affect production.

**Follow-up — Does nounset reject empty strings?**

No. A defined empty value is still set.

[Questions ↑](#questions)

## B505

**Is the right side of a double-bracket equality test always literal?**

P1 · Documentation-based · [B20](https://man7.org/linux/man-pages/man1/bash.1.html) · [B2](https://man7.org/linux/man-pages/man1/bash.1.html)

**Say it aloud**

No. With Bash double brackets and equality, an unquoted right-hand value can act as a pattern. Quoting the value requests a literal comparison. That distinction matters when a user-provided value contains a wildcard.

If I need an exact environment match I’d compare with a quoted expected value and validate allowed names separately. I’d use an intentional pattern only when the spec calls for it.

**Follow-up — Is the regex operator the same?**

No. Bash’s =~ operator uses an extended regular expression with different quoting behavior.

[Questions ↑](#questions)

---

[Home](../README.md) · [Bash](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Scenario-based](04-scenario-based.md) · [Debugging cheatsheet →](06-debugging-cheatsheet.md)
