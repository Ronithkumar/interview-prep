# Bash · Scenarios and tricky questions

[Home](../README.md) · [Concepts](../interview-questions/bash-concepts.md) · [Scenarios and tricky](../interview-questions/bash-scenarios-and-tricky.md) · [Debug](../cheatsheets/bash.md) · [Speaking guide](../SPEAKING.md)

[Scenarios](#scenarios) · [Tricky](#tricky) · [Labs](#labs)

Give the impact, your first check, a competing explanation and a recovery test before revealing the answer. [Risk labels](../cheatsheets/README.md#risk-labels)

## Scenarios

- [B401 · A backup works manually and fails under cron. Where do you start?](#b401)
- [B402 · A failed build still promotes an artifact. How would you investigate?](#b402)
- [B403 · A script processes the wrong number of files only in CI. What would you check?](#b403)
- [B404 · Two scheduled exports wrote overlapping data. How would you respond?](#b404)
- [B405 · A checked-out script exists but the runner says bad interpreter. Why?](#b405)
- [B406 · A CI trace prints a secret. What do you do first?](#b406)

## B401

**A backup works manually and fails under cron. Where do you start?**

<details><summary>Answer and follow-up</summary>

P0 · Original scenario · [B8](https://man7.org/linux/man-pages/man1/bash.1.html) · [B12](https://man7.org/linux/man-pages/man5/crontab.5.html) · [B20](https://man7.org/linux/man-pages/man1/bash.1.html)

**Situation and task**

I’d identify the cron implementation, scheduled user, expected execution time and last valid backup. I’d check whether the job launched before debugging the script.

**Action**

If there is no start event I’d check schedule, timezone and daemon logs. If the run starts but a command is missing, I’d compare PATH, working directory and interpreter in a sanitized test. My interactive crontab may belong to a different user. I’d pin approved executable paths and the working directory, then test with a harmless fixture under the scheduled identity.

**Result to verify**

I’d wait for a scheduled success and verify a sample restore. A log line alone cannot prove a usable backup.

**Rollback boundary**

**Follow-up — When would you back out?**

I’d restore the saved schedule and script revision if runs overlap or the output is incomplete.

**Prevent recurrence**

Alert on the age of the last restorable backup. Record minimal, redacted execution context.

**Checks behind the answer**

**R**

```bash
crontab -l
head -n 1 ./backup.sh
bash -n ./backup.sh
command -v bash
```

[Open the incident card](../cheatsheets/bash.md#case-b401)

</details>

[Scenarios ↑](#scenarios)

## B402

**A failed build still promotes an artifact. How would you investigate?**

<details><summary>Answer and follow-up</summary>

P0 · Original scenario · [B1](https://man7.org/linux/man-pages/man1/bash.1.html) · [B4](https://man7.org/linux/man-pages/man1/bash.1.html) · [E2](../research/INTERVIEW-EXPERIENCES.md#e2)

**Situation and task**

I’d pause promotion and compare the failing command with the exact wrapper and interpreter used by the runner.

**Action**

A clean Bash fixture prints zero then one. If the real wrapper pipes into a successful logger, I’d inspect stage statuses immediately. I’d also check CI rules that explicitly allow failure. I’d enforce failure propagation, validate the artifact and quarantine anything built by an untrusted run.

**Result to verify**

I’d inject a synthetic build failure and a logger failure separately. Neither may promote. A valid fixture must still pass.

**Rollback boundary**

**Follow-up — When would you back out?**

If the wrapper breaks valid builds I’d revert that change with the promotion gate still closed until it passes the negative test.

**Prevent recurrence**

Make negative tests part of the shared pipeline library.

**Checks behind the answer**

**P**

```bash
bash -c 'false | cat; printf "status=%s\n" "$?"'
bash -o pipefail -c 'false | cat; printf "status=%s\n" "$?"'
```

[Open the incident card](../cheatsheets/bash.md#case-b402)

</details>

[Scenarios ↑](#scenarios)

## B403

**A script processes the wrong number of files only in CI. What would you check?**

<details><summary>Answer and follow-up</summary>

P0 · Original scenario · [B2](https://man7.org/linux/man-pages/man1/bash.1.html) · [B21](https://www.shellcheck.net/wiki/SC2086) · [B17](https://man7.org/linux/man-pages/man1/bash.1.html)

**Situation and task**

I’d stop any modifying step and compare harmless filenames, shell options and the working directory. I’d test argument boundaries before touching real files.

**Action**

With normal splitting the counts are two and one. If the count varies by directory I’d also suspect glob expansion. Printing one redacted argument per line on fixtures helps distinguish these cases. I’d quote scalar expansions and use arrays or a NUL-safe interface for lists. I’d reconcile any outputs already produced against a manifest.

**Result to verify**

I’d verify one output per expected input, including empty, spaced and wildcard-like arguments.

**Rollback boundary**

**Follow-up — When would you back out?**

I’d return to the previously validated wrapper and restore affected outputs from a known-good copy if reconciliation fails.

**Prevent recurrence**

Test boundary cases and use static checks in CI.

**Checks behind the answer**

**P**

```bash
bash -c 'p="two words"; set -- $p; echo "$#"; set -- "$p"; echo "$#"'
```

[Open the incident card](../cheatsheets/bash.md#case-b403)

</details>

[Scenarios ↑](#scenarios)

## B404

**Two scheduled exports wrote overlapping data. How would you respond?**

<details><summary>Answer and follow-up</summary>

P1 · Original scenario · [B13](https://man7.org/linux/man-pages/man1/flock.1.html) · [B12](https://man7.org/linux/man-pages/man5/crontab.5.html) · [B18](https://man7.org/linux/man-pages/man1/timeout.1.html)

**Situation and task**

I’d pause further exports, preserve both run IDs and determine whether they share a host, destination or logical batch.

**Action**

I’d align start and finish times with the schedule. If one host starts overlapping jobs I’d check the lock lifetime. If two hosts start together I’d check scheduler ownership and the shared coordination mechanism. I’d select one writer and reconcile records using a batch identifier before allowing a replay. A local lock only covers participants using the same effective lock.

**Result to verify**

I’d start two harmless test runs and prove only one publishes a correct batch. Then I’d verify a retry cannot duplicate records.

**Rollback boundary**

**Follow-up — When would you back out?**

If counts diverge I’d stop publication and serve the last verified export while preserving both attempts for reconciliation.

**Prevent recurrence**

Use unique batch keys, bounded run times and alerts for skipped or stale jobs.

**Checks behind the answer**

**R**

```bash
crontab -l
ps -eo pid,ppid,etime,comm
```

**P**

```bash
flock --version
```

[Open the incident card](../cheatsheets/bash.md#case-b404)

</details>

[Scenarios ↑](#scenarios)

## B405

**A checked-out script exists but the runner says bad interpreter. Why?**

<details><summary>Answer and follow-up</summary>

P1 · Original scenario · [B8](https://man7.org/linux/man-pages/man1/bash.1.html) · [L20](https://man7.org/linux/man-pages/man2/execve.2.html) · [G20](https://git-scm.com/docs/gitattributes)

**Situation and task**

I’d check the precise error, the runner image and whether it launches the script directly. Missing interpreters and Windows line endings can look similar.

**Action**

A first line ending in 0d 0a indicates CRLF. A Linux shebang may then include a stray carriage return. With LF only I’d check the interpreter path, executable bit and mount options. I’d normalize the affected script through reviewed Git attributes or select the correct runner image, depending on the evidence.

**Result to verify**

I’d verify a fresh checkout launches a harmless smoke fixture through the same execution path on the runner.

**Rollback boundary**

**Follow-up — When would you back out?**

I’d restore the prior script and image pair if another supported environment regresses.

**Prevent recurrence**

Enforce LF for shell scripts in the repository and test the actual interpreter.

**Checks behind the answer**

**R**

```bash
head -n 1 ./job.sh | od -An -tx1
command -v bash
git ls-files --eol -- job.sh
```

[Open the incident card](../cheatsheets/bash.md#case-b405)

</details>

[Scenarios ↑](#scenarios)

## B406

**A CI trace prints a secret. What do you do first?**

<details><summary>Answer and follow-up</summary>

P1 · Original scenario · [B19](https://man7.org/linux/man-pages/man1/bash.1.html) · [X34](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · [G25](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)

**Situation and task**

I’d treat the value as exposed, restrict access to the log, notify the security owner and identify the affected credential without copying it.

**Action**

I’d correlate tracing settings with the incident and review the log audience and use history through approved tools. My current shell setting does not establish how a previous job ran. I’d revoke or rotate the credential promptly, update dependent jobs safely and remove the leaking trace path. I’d preserve restricted evidence under the incident policy.

**Result to verify**

I’d confirm the old credential is invalid through the provider, dependent jobs work and synthetic markers no longer appear in output.

**Rollback boundary**

**Follow-up — When would you back out?**

If rotation breaks a consumer I’d deploy a fresh restricted replacement. I would never reactivate the exposed value.

**Prevent recurrence**

Use short-lived identities, minimal log access and negative log-leak tests.

**Checks behind the answer**

**R**

```bash
set -o | grep xtrace
bash -n ./job.sh
```

[Open the incident card](../cheatsheets/bash.md#case-b406)

</details>

[Scenarios ↑](#scenarios)

## Tricky

- [B501 · Do `>out 2>&1` and `2>&1 >out` send errors to the same place?](#b501)
- [B502 · Why might a script stop after the first counter increment?](#b502)
- [B503 · Can a successful early match make a pipeline look unsuccessful?](#b503)
- [B504 · What is the difference between a missing variable and an empty one?](#b504)
- [B505 · Is the right side of a double-bracket equality test always literal?](#b505)

## B501

**Do `>out 2>&1` and `2>&1 >out` send errors to the same place?**

<details><summary>Answer and follow-up</summary>

P0 · Original on a reported topic · [B6](https://man7.org/linux/man-pages/man1/bash.1.html) · [E2](../research/INTERVIEW-EXPERIENCES.md#e2)

**Say it aloud**

No. Bash processes redirections left to right. In `cmd >out 2>&1` both streams use the file. In `cmd 2>&1 >out` stderr keeps stdout’s original destination. I picture the destinations at the moment each duplication occurs.

If CI errors appear in the console but the archived file has only normal output, I’d check this ordering before blaming the logging service.

**Follow-up — Does the first form guarantee message order?**

No. Buffering and concurrent writes can reorder visible messages.

</details>

[Tricky ↑](#tricky)

## B502

**Why might a script stop after the first counter increment?**

<details><summary>Answer and follow-up</summary>

P0 · Documentation-based · [B3](https://man7.org/linux/man-pages/man1/bash.1.html) · [B20](https://man7.org/linux/man-pages/man1/bash.1.html)

**Say it aloud**

An arithmetic command succeeds when its expression evaluates to a nonzero value. A post-increment starting at zero changes the counter to one but evaluates to the old value, zero. That gives the command status one and can trigger errexit in an ordinary command position.

For a pure update I’d use an assignment with arithmetic expansion. That separates changing a value from testing whether it is nonzero.

**Follow-up — Is a pre-increment always safe?**

No. It also returns failure if the new value is zero.

</details>

[Tricky ↑](#tricky)

## B503

**Can a successful early match make a pipeline look unsuccessful?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [B10](https://man7.org/linux/man-pages/man1/grep.1.html) · [B1](https://man7.org/linux/man-pages/man1/bash.1.html)

**Say it aloud**

Yes. A consumer such as grep with quiet mode may finish immediately after a match. The producer may then write to a closed pipe and receive SIGPIPE. With pipefail that producer status can make the pipeline fail even though a match was found.

I’d inspect both stage statuses and decide whether the task needs the full stream validated. If it does, I’d choose a consumer that reads to the end.

**Follow-up — Should I append a blanket success fallback?**

No. It could hide a real input or processing failure.

</details>

[Tricky ↑](#tricky)

## B504

**What is the difference between a missing variable and an empty one?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [B7](https://man7.org/linux/man-pages/man1/bash.1.html) · [B2](https://man7.org/linux/man-pages/man1/bash.1.html)

**Say it aloud**

A variable can be set to an empty string. In Bash, `${v-default}` uses the default only when v is unset. `${v:-default}` also treats an empty value as missing. I choose the behavior according to the input contract.

For an optional prefix an empty value may be intentional. For a deployment environment I’d reject an empty selection explicitly, especially if the alternative could affect production.

**Follow-up — Does nounset reject empty strings?**

No. A defined empty value is still set.

</details>

[Tricky ↑](#tricky)

## B505

**Is the right side of a double-bracket equality test always literal?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [B20](https://man7.org/linux/man-pages/man1/bash.1.html) · [B2](https://man7.org/linux/man-pages/man1/bash.1.html)

**Say it aloud**

No. With Bash double brackets and equality, an unquoted right-hand value can act as a pattern. Quoting the value requests a literal comparison. That distinction matters when a user-provided value contains a wildcard.

If I need an exact environment match I’d compare with a quoted expected value and validate allowed names separately. I’d use an intentional pattern only when the spec calls for it.

**Follow-up — Is the regex operator the same?**

No. Bash’s =~ operator uses an extended regular expression with different quoting behavior.

</details>

[Tricky ↑](#tricky)

## Labs

## A · Predict three outputs

**P** Run these independently in a clean Bash session with default options. No real data is needed.

```bash
bash -c 'false | true; echo "$?"'
bash -o pipefail -c 'false | true; echo "$?"'
bash -c 'v=""; echo "${v-A}/${v:-B}"'
```

<details><summary>Answer and reasoning</summary>

0, 1, then `/B`. The rightmost stage succeeded. Pipefail exposed the left failure. The value exists but is empty.

</details>

## B · Produce an honest job status

Design a wrapper around two harmless checks, one successful and one unsuccessful. Add a simulated logger failure, then test missing input. Work only in a temporary lab.

**Pass** if your wrapper reports which stage failed, preserves arguments with spaces and rejects partial outputs. An expected no-match must remain distinguishable from an unreadable file.

## C · Count a small log before a huge one

Use this synthetic format with client in column one and HTTP status in column two.

```text
192.0.2.1 503
192.0.2.2 200
192.0.2.1 502
bad
192.0.2.2 429
```

**Pass** if the first client has two server errors, the second has none, and one record is rejected. Explain why client cardinality matters to memory and why a proxy can distort the result.

[Home](../README.md) · [Concepts](../interview-questions/bash-concepts.md) · [Scenarios and tricky](../interview-questions/bash-scenarios-and-tricky.md) · [Debug](../cheatsheets/bash.md) · [Speaking guide](../SPEAKING.md)
