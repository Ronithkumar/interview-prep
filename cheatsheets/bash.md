# Bash · Production debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/bash-concepts.md) · [Scenarios and tricky](../interview-questions/bash-scenarios-and-tricky.md) · [Debug](../cheatsheets/bash.md) · [Speaking guide](../SPEAKING.md)

[First five minutes](#first-five-minutes) · [Symptoms](#symptoms) · [Status codes](#read-the-status) · [Capture stages](#capture-the-failing-stage) · [Probe safety](#probe-safety)

**Start with evidence.** The test snippets intentionally reproduce failures. Use a fresh, empty scratch directory and a new shell for each example. Some snippets create and overwrite files. Never run them in a working checkout or production shell.

## Symptoms

- [B401 · Cron misses a backup](#case-b401)
- [B402 · Failed build still promotes](#case-b402)
- [B403 · CI sees the wrong file count](#case-b403)
- [B404 · Concurrent exports overlap](#case-b404)
- [B405 · Bad interpreter on checkout](#case-b405)
- [B406 · A secret appears in a trace](#case-b406)
- [B407 · No matches fail a healthy build](#case-b407)
- [B408 · Helper hides a failed check](#case-b408)
- [B409 · Missing build version](#case-b409)
- [B410 · Last record skipped](#case-b410)
- [B411 · Only first host runs](#case-b411)
- [B412 · Search term treated as an option](#case-b412)
- [B413 · Empty batch creates a phantom file](#case-b413)
- [B414 · Input truncated by redirection](#case-b414)
- [B415 · Partial manifest looks valid](#case-b415)
- [B416 · Timeout followed by duplicate jobs](#case-b416)
- [B417 · Log messages corrupt a JSON consumer](#case-b417)
- [B418 · Healthy HTTP with unhealthy response](#case-b418)
- [B419 · Parallel checks falsely pass](#case-b419)
- [B420 · Cleanup targets old directory](#case-b420)
- [B421 · Cron breaks a formatted date](#case-b421)
- [B422 · Jenkins ignores a returned status](#case-b422)
- [B423 · Environment lost between CI steps](#case-b423)
- [B424 · Unexpected startup output](#case-b424)
- [B425 · Template uses the wrong host](#case-b425)
- [B426 · Logger failure goes unnoticed](#case-b426)
- [B427 · Duplicate clients in a report](#case-b427)
- [B428 · September breaks a numeric check](#case-b428)
- [B429 · An empty search launches a command](#case-b429)
- [B430 · Later steps disappear from logs](#case-b430)

## First five minutes

1. **Contain impact.** Hold unsafe promotion or repeated writes. Identify the job, build, host, working directory, interpreter, invocation and last known good revision. Preserve the last good artifact.
2. **Locate the first divergence.** Did the scheduler launch it? Did Bash parse it? Did each external tool execute? Did each stage report success? Did the intended result actually arrive? A green job can fail the last test.
3. **Inspect a narrow slice.** Use only approved redacted logs and known inputs. Record the return status before another command changes it. Avoid environment dumps, live tracing, token-bearing command lines and rerunning a change to gather evidence.
4. **Prove a hypothesis.** Compare one failing fixture and one control. If the fault only appears under the runner, reproduce the runner’s shell options, locale and launch method on an isolated agent.
5. **Recover carefully.** Change one thing on a canary. Verify the original operation and a deliberate failure. If the target may already have changed, reconcile its actual state before retrying.

## Read the status

| Observed signal | First distinction |
| --- | --- |
| 0 with bad output | [Partial producer](#case-b415) or [invalid payload](#case-b418) |
| grep 1 | [No selected line](#case-b407) or inverted business logic |
| grep 2 | Input, permission, option or syntax error under GNU grep |
| 124 | [GNU timeout](#case-b416) or a program returning 124 itself |
| 126 or 127 | [Launch problem](#case-b405), missing command or wrong runner |
| 137 or 143 | Possible KILL or TERM. Check the supervisor and [Linux evidence](linux.md#case-l402) |
| 141 | Possible broken pipe under a conventional Linux signal mapping. [Early close](../interview-questions/bash-scenarios-and-tricky.md#b503) |
| Pipeline 0, output missing | [Wrapper decision](#case-b402), [step output](#case-b423) or [redirection](#case-b430) |

A numeric code alone rarely establishes a cause. Only a verified caller and tool contract can give it meaning. [Bash manual](https://man7.org/linux/man-pages/man1/bash.1.html) · [GNU timeout](https://man7.org/linux/man-pages/man1/timeout.1.html) · [GNU grep](https://man7.org/linux/man-pages/man1/grep.1.html).

## Capture the failing stage

**P · Isolated example.** This is a deliberately failing producer with a successful logger. A conditional allows the failure to be inspected even under errexit. Save the array first in both branches.

```bash
set -o pipefail
if (exit 7) | cat; then
  stages=("${PIPESTATUS[@]}")
else
  stages=("${PIPESTATUS[@]}")
fi
printf 'producer=%s logger=%s\n' "${stages[@]}"
```

Expected output is `producer=7 logger=0`. The final print itself succeeds. In a real wrapper explicitly return the correct status and block unsafe publication. The two identical assignments avoid overwriting the evidence before capturing it.

## Probe safety

**R** reads state and may reveal sensitive details. **P** is an isolated diagnostic. **C** changes behavior and requires the owner’s approval, an abort threshold and a recovery plan. **X** can cause data loss. [Incident procedure](README.md#risk-labels).

**Run the examples one at a time** in a fresh disposable directory, a new Bash 5.2 process with default options and the C locale, no startup hooks, real credentials or production mounts. The examples deliberately provoke failures. Some write local fixture files, set options or register traps. Do not paste them into a shared shell. Examples with jq use 1.7. Other external commands assume GNU/Linux utilities. Never replace a fake worker with a live deployment.

**Flags to recognize**

- `bash -n` parses. `-x` runs the script and exposes expanded arguments, so avoid it with sensitive data. `-o pipefail` changes pipeline status. `set -u` rejects many unset expansions. None validates an artifact.
- `read -r` preserves backslashes. `-u 3` selects descriptor 3. `IFS=` suppresses whitespace trimming for the read. `mapfile -t` removes record delimiters.
- `grep -F` uses fixed strings. `--` ends option parsing for tools that support it. `xargs -0` expects NUL separators and GNU `-r` skips empty input.
- `jq -e` maps the last output into a status. False, null, no output and malformed input need different handling. `curl --fail-with-body` requires curl 7.76.0 or newer. Treat response bodies as sensitive.
- `od -An -tx1` shows hexadecimal bytes without offsets. `0d 0a` indicates CRLF. `git ls-files --eol` distinguishes index and checkout endings.
- `wait "$pid"` collects one owned child’s status. GNU `timeout` bounds a local command. Neither tells you whether a remote side effect completed.

## Locate the failure

- **R** `bash -n ./job.sh` parses a trusted Bash script without running its body. It misses runtime errors, unavailable commands and most data-dependent failures. Use a clean shell environment. Check the invocation before assuming Bash.
- **R** `command -v tool` checks resolution in the current environment. Compare only allowlisted context such as working directory and interpreter. Avoid dumping a complete environment or enabling xtrace around sensitive inputs.
- **R** `git ls-files --eol -- job.sh` compares index and working tree endings. `i/lf w/crlf` signals conversion on checkout.
- **R** `crontab -l` lists the current user’s schedule. It can reveal arguments. Also consider system cron entries and service timers. A missing personal entry does not exclude another scheduler.
- **P** Reproduce failures with synthetic data in an isolated shell. A trace runs the script and prints expanded arguments. Never trace a live deploy or a real secret.
- **C** Keep promotion blocked until a negative and positive test both pass. **X** Avoid replaying a partial migration or replacing a good backup without a tested recovery plan.

## Interpret status in context

- `0` usually means success. GNU grep uses `1` for no selected line and `2` for an error.
- `126` often means a command was found but could not be executed. `127` usually means command lookup failed. Check the interpreter too.
- GNU timeout normally uses `124` when its deadline is reached unless status preservation is requested. A child can independently return the same number.
- For pipeline evidence, capture `stages=("${PIPESTATUS[@]}")` immediately. Even a simple intervening command replaces the array.

## Synthetic evidence

    build status  1
    logger status 0
    job status    0

The last stage masked the producer. Inspect wrapper logic and CI policy. If both stage statuses are zero, check the artifact contract separately.

## Case B401

**Cron misses a backup** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b401)

I’d identify the cron implementation, scheduled user, expected execution time and last valid backup. I’d check whether the job launched before debugging the script.

**R · Inspect first** — Review the job owner’s last trigger time, script path and exit record. Compare cron’s configured SHELL and PATH to a working invocation. The crontab listing can contain secrets.

**R**

```bash
crontab -l
head -n 1 ./backup.sh
bash -n ./backup.sh
command -v bash
```

**Interpret** — If there is no start event I’d check schedule, timezone and daemon logs. If the run starts but a command is missing, I’d compare PATH, working directory and interpreter in a sanitized test. My interactive crontab may belong to a different user.

**Mitigate · C** — I’d pin approved executable paths and the working directory, then test with a harmless fixture under the scheduled identity.

**Rollback** — I’d restore the saved schedule and script revision if runs overlap or the output is incomplete.

**Verify** — I’d wait for a scheduled success and verify a sample restore. A log line alone cannot prove a usable backup.

**Prevent** — Alert on the age of the last restorable backup. Record minimal, redacted execution context.

[Bash · BASH_ENV](https://man7.org/linux/man-pages/man1/bash.1.html) · [crontab(5)](https://man7.org/linux/man-pages/man5/crontab.5.html)

[Symptoms ↑](#symptoms)

## Case B402

**Failed build still promotes** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b402)

I’d pause promotion and compare the failing command with the exact wrapper and interpreter used by the runner.

**R · Inspect first** — Check the exact runner command and failure policy. Compare build, logger and step statuses on the same run ID.

**P**

```bash
bash -c 'false | cat; printf "status=%s\n" "$?"'
bash -o pipefail -c 'false | cat; printf "status=%s\n" "$?"'
```

**Interpret** — A clean Bash fixture prints zero then one. If the real wrapper pipes into a successful logger, I’d inspect stage statuses immediately. I’d also check CI rules that explicitly allow failure.

**Mitigate · C** — I’d enforce failure propagation, validate the artifact and quarantine anything built by an untrusted run.

**Rollback** — If the wrapper breaks valid builds I’d revert that change with the promotion gate still closed until it passes the negative test.

**Verify** — I’d inject a synthetic build failure and a logger failure separately. Neither may promote. A valid fixture must still pass.

**Prevent** — Make negative tests part of the shared pipeline library.

[Bash · pipefail](https://man7.org/linux/man-pages/man1/bash.1.html) · [E2](../research/INTERVIEW-EXPERIENCES.md#e2) · [tee(1)](https://man7.org/linux/man-pages/man1/tee.1.html) · [Jenkins sh](https://www.jenkins.io/doc/pipeline/steps/workflow-durable-task-step/)

[Symptoms ↑](#symptoms)

## Case B403

**CI sees the wrong file count** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b403)

I’d stop any modifying step and compare harmless filenames, shell options and the working directory. I’d test argument boundaries before touching real files.

**R · Inspect first** — Compare a redacted input manifest and the invocation’s argument boundaries. Check `shopt -p nullglob failglob dotglob` in a matching shell.

**P**

```bash
bash -c 'p="two words"; set -- $p; echo "$#"; set -- "$p"; echo "$#"'
```

**Interpret** — With normal splitting the counts are two and one. If the count varies by directory I’d also suspect glob expansion. Printing one redacted argument per line on fixtures helps distinguish these cases.

**Mitigate · C** — I’d quote scalar expansions and use arrays or a NUL-safe interface for lists. I’d reconcile any outputs already produced against a manifest.

**Rollback** — I’d return to the previously validated wrapper and restore affected outputs from a known-good copy if reconciliation fails.

**Verify** — I’d verify one output per expected input, including empty, spaced and wildcard-like arguments.

**Prevent** — Test boundary cases and use static checks in CI.

[Bash · word splitting](https://man7.org/linux/man-pages/man1/bash.1.html) · [SC2086](https://www.shellcheck.net/wiki/SC2086)

[Symptoms ↑](#symptoms)

## Case B404

**Concurrent exports overlap** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b404)

I’d pause further exports, preserve both run IDs and determine whether they share a host, destination or logical batch.

**R · Inspect first** — Match batch IDs to host, scheduler and destination. A process list from one host cannot rule out a second host.

**R**

```bash
crontab -l
ps -eo pid,ppid,etime,comm
```

**P**

```bash
flock --version
```

**Interpret** — I’d align start and finish times with the schedule. If one host starts overlapping jobs I’d check the lock lifetime. If two hosts start together I’d check scheduler ownership and the shared coordination mechanism.

**Mitigate · C** — I’d select one writer and reconcile records using a batch identifier before allowing a replay. A local lock only covers participants using the same effective lock.

**Rollback** — If counts diverge I’d stop publication and serve the last verified export while preserving both attempts for reconciliation.

**Verify** — I’d start two harmless test runs and prove only one publishes a correct batch. Then I’d verify a retry cannot duplicate records.

**Prevent** — Use unique batch keys, bounded run times and alerts for skipped or stale jobs.

[flock(1)](https://man7.org/linux/man-pages/man1/flock.1.html) · [crontab(5)](https://man7.org/linux/man-pages/man5/crontab.5.html) · [timeout(1)](https://man7.org/linux/man-pages/man1/timeout.1.html)

[Symptoms ↑](#symptoms)

## Case B405

**Bad interpreter on checkout** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b405)

I’d check the precise error, the runner image and whether it launches the script directly. Missing interpreters and Windows line endings can look similar.

**R · Inspect first** — Inspect the interpreter line, byte endings, trusted executable location and checkout attributes before changing permissions.

**R**

```bash
head -n 1 ./job.sh | od -An -tx1
command -v bash
git ls-files --eol -- job.sh
```

**Interpret** — A first line ending in 0d 0a indicates CRLF. A Linux shebang may then include a stray carriage return. With LF only I’d check the interpreter path, executable bit and mount options.

**Mitigate · C** — I’d normalize the affected script through reviewed Git attributes or select the correct runner image, depending on the evidence.

**Rollback** — I’d restore the prior script and image pair if another supported environment regresses.

**Verify** — I’d verify a fresh checkout launches a harmless smoke fixture through the same execution path on the runner.

**Prevent** — Enforce LF for shell scripts in the repository and test the actual interpreter.

[Bash · BASH_ENV](https://man7.org/linux/man-pages/man1/bash.1.html) · [execve(2)](https://man7.org/linux/man-pages/man2/execve.2.html) · [Git attributes](https://git-scm.com/docs/gitattributes) · [od(1)](https://man7.org/linux/man-pages/man1/od.1.html)

[Symptoms ↑](#symptoms)

## Case B406

**A secret appears in a trace** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b406)

I’d treat the value as exposed, restrict access to the log, notify the security owner and identify the affected credential without copying it.

**R · Inspect first** — Record who could access the exposed log and when. Use credential identifiers and provider audit events, never the value.

**R**

```bash
set -o | grep xtrace
bash -n ./job.sh
```

**Interpret** — I’d correlate tracing settings with the incident and review the log audience and use history through approved tools. My current shell setting does not establish how a previous job ran.

**Mitigate · C** — I’d revoke or rotate the credential promptly, update dependent jobs safely and remove the leaking trace path. I’d preserve restricted evidence under the incident policy.

**Rollback** — If rotation breaks a consumer I’d deploy a fresh restricted replacement. I would never reactivate the exposed value.

**Verify** — I’d confirm the old credential is invalid through the provider, dependent jobs work and synthetic markers no longer appear in output.

**Prevent** — Use short-lived identities, minimal log access and negative log-leak tests.

[Bash · trap](https://man7.org/linux/man-pages/man1/bash.1.html) · [OWASP secrets](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · [GitHub secret removal](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository) · [Jenkins credentials](https://www.jenkins.io/doc/pipeline/steps/credentials-binding/)

[Symptoms ↑](#symptoms)

## Case B407

**No matches fail a healthy build** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b407)

I’d pause the gate and establish the scanner’s status contract. A clean log and a broken scan must remain distinguishable.

**R · Inspect first** — Inspect the scan’s documented status mapping and whether a verified nonempty log was delivered. Check for an upstream I/O failure.

**P · Fresh disposable shell only** · [Fixture rules](#probe-safety)

```bash
printf '%s\n' healthy | grep -F ERROR
printf 'grep=%s\n' "$?"
```

**Expected stdout**

```text
grep=1
```

**Interpret** — With GNU grep a status of one means no selected line. Two indicates an error. I’d also check the producer and verify the log belongs to this build.

**Mitigate · C** — I’d branch on the scan status explicitly, passing the verified clean case and blocking both detected errors and a failed scan for different reasons.

**Rollback** — If a known error passes, reinstate the previous gate and hold releases for manual review.

**Verify** — I’d test a clean file, an error line and an unreadable or missing input independently.

**Prevent** — Keep three separate fixtures in the pipeline tests.

[grep(1)](https://man7.org/linux/man-pages/man1/grep.1.html) · [Bash · errexit](https://man7.org/linux/man-pages/man1/bash.1.html)

[Symptoms ↑](#symptoms)

## Case B408

**Helper hides a failed check** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b408)

I’d compare how the caller invokes the function after the refactor and whether a later command returns success.

**R · Inspect first** — Review the call site for `if`, `!`, `&&` and `||`. Identify the first unhandled failure in the function and the last status returned.

**P · Fresh disposable shell only** · [Fixture rules](#probe-safety)

```bash
set -e
check() { false; printf 'continued\n'; }
if check; then printf 'accepted\n'; fi
```

**Expected stdout**

```text
continued
accepted
```

**Interpret** — The conditional context suppresses errexit in the function. Its final print succeeds. If the check already returns failure explicitly I’d inspect the outer pipeline or CI policy.

**Mitigate · C** — I’d return on the first required failure and move the success log after the validated decision.

**Rollback** — I’d withdraw the changed helper if it rejects valid runs, keeping the gate closed to unverified builds.

**Verify** — I’d exercise direct calls and conditional calls and verify failed preflight never reaches deployment.

**Prevent** — Give shared functions explicit return contracts and negative tests.

[Bash · return](https://man7.org/linux/man-pages/man1/bash.1.html) · [SC2310](https://www.shellcheck.net/wiki/SC2310)

[Symptoms ↑](#symptoms)

## Case B409

**Missing build version** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b409)

I’d trace how the version is assigned and whether promotion requires a valid nonempty identifier.

**R · Inspect first** — Check whether declaration and lookup happen in the same command. Compare the lookup status against the first tag validation step.

**P · Fresh disposable shell only** · [Fixture rules](#probe-safety)

```bash
version() { local tag=$(false); printf 'declaration=%s\n' "$?"; }
version
tag=$(false)
printf 'assignment=%s\n' "$?"
```

**Expected stdout**

```text
declaration=0
assignment=1
```

**Interpret** — The local builtin’s success hides the substitution failure. A plain assignment exposes it. I’d distinguish that from a successful tool returning empty output.

**Mitigate · C** — I’d separate declaration from assignment, handle the lookup status and validate the identifier before tagging.

**Rollback** — Quarantine ambiguous artifacts and restore the last trusted mapping if an empty or duplicate tag was published.

**Verify** — I’d check a failed lookup, empty success and a valid tag, then compare the published digest to the intended build.

**Prevent** — Make release identifiers mandatory and validate before writing metadata.

[SC2155](https://www.shellcheck.net/wiki/SC2155) · [Bash · command substitution](https://man7.org/linux/man-pages/man1/bash.1.html)

[Symptoms ↑](#symptoms)

## Case B410

**Last record skipped** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b410)

I’d compare the last input record, its delimiter and the completed target IDs before rerunning anything.

**R · Inspect first** — On a trusted, nonsensitive copy, `tail -c 1 inventory | od -An -tx1` displays the final byte. A nonempty LF-terminated file ends in `0a`. Check both tools succeeded.

**P · Fresh disposable shell only** · [Fixture rules](#probe-safety)

```bash
while IFS= read -r x; do printf '%s\n' "$x"; done < <(printf 'a\nb')
while IFS= read -r x || [[ -n $x ]]; do printf '%s\n' "$x"; done < <(printf 'a\nb')
```

**Expected stdout**

```text
a
a
b
```

**Interpret** — The last read receives b but returns failure at EOF without a delimiter. If missing records are in the middle I’d investigate filtering or a child consuming stdin.

**Mitigate · C** — If the format allows an unterminated final record, I’d handle it explicitly. Otherwise I’d reject the incomplete inventory before doing work.

**Rollback** — If the new reader accepts truncated records, revert it and hold the batch until a validated inventory is available.

**Verify** — I’d compare exact IDs for terminated, unterminated, blank and malformed records and replay only confirmed omissions.

**Prevent** — Specify the final delimiter and integrity checks in the producer contract.

[SC2162](https://www.shellcheck.net/wiki/SC2162) · [Bash · while](https://man7.org/linux/man-pages/man1/bash.1.html)

[Symptoms ↑](#symptoms)

## Case B411

**Only first host runs** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b411)

I’d first replace the remote operation with a harmless local reader and check which process owns standard input.

**R · Inspect first** — Look for a command inside the loop that reads descriptor zero. Inspect input redirections in the actual wrapper before changing the remote client.

**P · Fresh disposable shell only** · [Fixture rules](#probe-safety)

```bash
while IFS= read -r host; do
  printf '%s\n' "$host"
  cat >/dev/null
done < <(printf 'one\ntwo\nthree\n')
```

**Expected stdout**

```text
one
```

**Interpret** — The child consumed the remaining list. A remote client can do the same. If the loop still stops with an inert child I’d inspect explicit exits and command status.

**Mitigate · C** — I’d move inventory reads to a dedicated descriptor or use the client’s no-stdin mode when there is no remote input payload.

**Rollback** — If a remote command needs input, restore its input channel and isolate the inventory separately before any replay.

**Verify** — I’d require one recorded result per fixture host and reconcile the prior run before repeating actions.

**Prevent** — Test at least three records and include a child that reads stdin.

[Bash · read -u](https://man7.org/linux/man-pages/man1/bash.1.html) · [SC2095](https://www.shellcheck.net/wiki/SC2095) · [SSH client](https://man.openbsd.org/ssh)

[Symptoms ↑](#symptoms)

## Case B412

**Search term treated as an option** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b412)

I’d check the exact argument vector with synthetic IDs and confirm the search utility’s option rules.

**R · Inspect first** — Inspect the tool’s documented option terminator and how the wrapper passes patterns. Use synthetic keys to compare literal and regex behavior.

**P · Fresh disposable shell only** · [Fixture rules](#probe-safety)

```bash
printf '%s\n' '-build.7' '-buildX7' | grep -F -- '-build.7'
```

**Expected stdout**

```text
-build.7
```

**Interpret** — A quoted value stays one argument, but a tool can still interpret it as an option. Regex interpretation could also match the wrong ID. I’d test both failure modes.

**Mitigate · C** — I’d pass the pattern through a supported explicit pattern option or after an option terminator, choose fixed strings and reject an empty key.

**Rollback** — If an unsupported tool rejects the new interface, use the documented equivalent and keep affected reports unpublished.

**Verify** — I’d compare exact results for a leading dash, a dot, no match and a missing input.

**Prevent** — Include option-like values in wrapper tests and validate tool versions.

[grep(1)](https://man7.org/linux/man-pages/man1/grep.1.html) · [Bash · conditional expressions](https://man7.org/linux/man-pages/man1/bash.1.html) · [E23](../research/INTERVIEW-EXPERIENCES.md#e23)

[Symptoms ↑](#symptoms)

## Case B413

**Empty batch creates a phantom file** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b413)

I’d determine whether zero files is allowed and identify the exact working directory and glob options.

**R · Inspect first** — Confirm the expected mount and working directory. Inspect `shopt -p nullglob failglob dotglob` in the actual execution context. A disabled option can itself give a nonzero status.

**P · Fresh disposable shell only** · [Fixture rules](#probe-safety)

```bash
shopt -u nullglob failglob
a=(./missing-*.csv)
printf 'default=%s\n' "${#a[@]}"
shopt -s nullglob
a=(./missing-*.csv)
printf 'nullglob=%s\n' "${#a[@]}"
```

**Expected stdout**

```text
default=1
nullglob=0
```

**Interpret** — An unmatched pattern survives by default. If a required input is absent because the mount failed, a successful empty batch would conceal the original outage.

**Mitigate · C** — I’d build a scoped array, check the source is available and branch explicitly on its count before invoking the uploader.

**Rollback** — If legitimate input is skipped, hold publication and restore the prior selector with a mandatory manifest check.

**Verify** — I’d test empty, unavailable and nonempty sources and verify no remote call for an approved empty batch.

**Prevent** — Record expected batch size and freshness independently of glob expansion.

[Bash · pathname expansion](https://man7.org/linux/man-pages/man1/bash.1.html)

[Symptoms ↑](#symptoms)

## Case B414

**Input truncated by redirection** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b414)

I’d stop reruns and preserve backups and the execution timeline. I’d test the redirection on a disposable file only.

**R · Inspect first** — Compare input and destination paths. On known files, `stat -Lc '%d:%i %s' -- "$src" "$dst"` compares device, inode and logical size, including aliases.

**P · Fresh disposable shell only** · [Fixture rules](#probe-safety)

```bash
file=$(mktemp) || exit 1
printf 'z\nz\n' > "$file"
printf 'before=%s\n' "$(wc -l < "$file")"
: > "$file"
printf 'after=%s\n' "$(wc -l < "$file")"
```

**Expected stdout**

```text
before=2
after=0
```

**Interpret** — The shell normally truncates an output path before launching the command. Sorting or filtering into its own input can destroy the source even if the command then fails.

**Mitigate · C** — I’d recover from a verified copy and write each transform to a separate private candidate. Validate counts and permissions before same-filesystem publication.

**Rollback** — If the candidate fails validation keep the verified source. Losing the only copy requires recovery escalation, not another run.

**Verify** — I’d force a transform failure and confirm the original digest stays unchanged. Then test a successful deduplication.

**Prevent** — Reject source and destination aliases, including hard links. Use staged publication.

[Bash · redirections](https://man7.org/linux/man-pages/man1/bash.1.html) · [mv(1)](https://man7.org/linux/man-pages/man1/mv.1.html) · [rename(2)](https://man7.org/linux/man-pages/man2/rename.2.html)

[Symptoms ↑](#symptoms)

## Case B415

**Partial manifest looks valid** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b415)

I’d identify who launches the generator and where its exit status is collected before the first change.

**R · Inspect first** — Check whether the manifest comes from `< <(...)`, a pipeline or an already verified file. Locate the producer’s own completion record.

**P · Fresh disposable shell only** · [Fixture rules](#probe-safety)

```bash
mapfile -t rows < <(printf 'one\ntwo\nthree\n'; exit 9)
printf 'reader=%s rows=%s\n' "$?" "${#rows[@]}"
```

**Expected stdout**

```text
reader=0 rows=3
```

**Interpret** — The reader got three records and EOF. Its success says nothing about the separate producer’s exit status. I’d also check whether the source was genuinely complete.

**Mitigate · C** — I’d stage the manifest, verify generator success, schema and count, then authorize changes against that exact version.

**Rollback** — If any host already changed, freeze the rollout and reconcile actual versions against the last confirmed manifest.

**Verify** — I’d inject a failure after several records and assert zero changes. A valid complete manifest must target exactly the expected hosts.

**Prevent** — Make completeness and producer status independent requirements.

[Bash · process substitution](https://man7.org/linux/man-pages/man1/bash.1.html)

[Symptoms ↑](#symptoms)

## Case B416

**Timeout followed by duplicate jobs** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b416)

I’d suspend retries for that operation and match client timestamps, request keys and server-side job IDs.

**R · Inspect first** — Compare client start and timeout with the server’s audit record for that request ID. Distinguish cancellation, process termination and accepted remote work.

**P · Fresh disposable shell only** · [Fixture rules](#probe-safety)

```bash
timeout 0.1s sleep 2
printf 'local=%s\n' "$?"
```

**Expected stdout**

```text
local=124
```

**Interpret** — The probe shows a local timeout. It cannot establish whether a server committed work. I’d look for an acknowledgement or durable job record before deciding a retry is safe.

**Mitigate · C** — I’d select the authoritative job with the owner, hold duplicate publication and use one stable idempotency key across attempts where supported.

**Rollback** — If the results differ, keep both isolated and serve the last verified export until reconciled.

**Verify** — I’d simulate a lost response after acceptance in staging and prove a retry produces one logical result.

**Prevent** — Separate request deadlines from operation status and retain correlation keys.

[timeout(1)](https://man7.org/linux/man-pages/man1/timeout.1.html) · [HTTP idempotence](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2) · [Bash · wait](https://man7.org/linux/man-pages/man1/bash.1.html)

[Symptoms ↑](#symptoms)

## Case B417

**Log messages corrupt a JSON consumer** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b417)

I’d capture stdout and stderr separately using synthetic values and compare the runner’s stream wiring.

**R · Inspect first** — Find every `2>&1`, `|&` and logging prefix between the producer and parser. Treat both outputs as sensitive.

**P · Fresh disposable shell only** · [Fixture rules](#probe-safety)

```bash
emit() { printf 'note\n' >&2; printf '{"ok":true}\n'; }
emit >payload 2>messages
jq -e '.ok == true' payload
wc -l < messages
```

**Expected stdout**

```text
true
1
```

**Interpret** — Separate files contain valid JSON and one diagnostic. A merged stream can contaminate the payload. I’d also check banners, tool versions and a response that is actually HTML.

**Mitigate · C** — I’d reserve stdout for the documented payload and move diagnostics to stderr. I’d parse before downstream promotion.

**Rollback** — If consumers still fail, hold publication and revert to the last verified producer and consumer pair.

**Verify** — I’d test valid data with a warning, malformed JSON and nonzero producer exit. Only the first should pass.

**Prevent** — Define stream and schema contracts and test them at the interface.

[Bash · printf](https://man7.org/linux/man-pages/man1/bash.1.html) · [jq 1.7](https://jqlang.org/manual/v1.7/)

[Symptoms ↑](#symptoms)

## Case B418

**Healthy HTTP with unhealthy response** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b418)

I’d freeze traffic expansion and compare the gate’s exact success condition with the readiness contract.

**R · Inspect first** — Compare endpoint identity, HTTP code, content type and the name and type of the readiness field. Use redacted response samples only.

**P · Fresh disposable shell only** · [Fixture rules](#probe-safety)

```bash
printf '%s\n' '{"ready":false}' | jq -e '.ready == true'
printf 'status=%s\n' "$?"
```

**Expected stdout**

```text
false
status=1
```

**Interpret** — Transport success and HTTP 200 don’t guarantee readiness. Merely printing false with jq can still return success without exit-status mode. I’d inspect schema and endpoint identity too.

**Mitigate · C** — I’d require acceptable HTTP status, a valid single payload and the expected readiness value, then restore traffic only to verified targets.

**Rollback** — If the new gate rejects a healthy version with a different schema, revert the rollout and update the contract in staging.

**Verify** — I’d test ready, false, missing field, malformed data, 503 and timeout, followed by a safe representative request.

**Prevent** — Version the health contract and track false-positive deployments.

[jq 1.7](https://jqlang.org/manual/v1.7/) · [curl](https://curl.se/docs/manpage.html) · [Bash · exit status](https://man7.org/linux/man-pages/man1/bash.1.html)

[Symptoms ↑](#symptoms)

## Case B419

**Parallel checks falsely pass** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b419)

I’d establish how workers are launched and whether the wrapper associates each test with a saved PID.

**R · Inspect first** — Find where each `$!` is captured and where each PID is waited on. Confirm both occur in the same shell.

**P · Fresh disposable shell only** · [Fixture rules](#probe-safety)

```bash
(exit 7) &
wait
printf 'all=%s\n' "$?"
(exit 7) &
pid=$!
wait "$pid"
printf 'one=%s\n' "$?"
```

**Expected stdout**

```text
all=0
one=7
```

**Interpret** — Bash wait without operands waits for outstanding jobs and normally returns zero. An explicit PID returns that child’s status. I’d also check whether a new shell is trying to wait for another shell’s child.

**Mitigate · C** — I’d save each PID immediately, collect each result in the launching shell and block promotion if any required check fails or is unaccounted for.

**Rollback** — Keep promotion disabled and fall back to serial checks if PID accounting proves unreliable.

**Verify** — I’d inject an early and a late failure and ensure all tasks are accounted for regardless of completion order.

**Prevent** — Log task IDs and outcomes separately from the launcher’s status.

[Bash · wait](https://man7.org/linux/man-pages/man1/bash.1.html)

[Symptoms ↑](#symptoms)

## Case B420

**Cleanup targets old directory** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b420)

I’d disable deletion and inspect when the cleanup target is captured. I’d test a handler that only prints synthetic names.

**R · Inspect first** — Review the registration line and variable scope. A trap listing can contain expanded secrets, so do not paste it into a ticket.

**P · Fresh disposable shell only** · [Fixture rules](#probe-safety)

```bash
place=old
trap "printf '%s\n' '$place'" EXIT
place=new
printf 'live=%s\n' "$place"
```

**Expected stdout**

```text
live=new
old
```

**Interpret** — The double-quoted handler expanded at registration. Delayed lookup has the opposite hazard if a reused variable changes. I’d also check inherited workspace names and local variable lifetime.

**Mitigate · C** — I’d allocate a private directory per run, bind its verified identity once and use a reviewed cleanup function that refuses other targets.

**Rollback** — If ownership cannot be proven, leave the resource for approved cleanup. Any lost data requires a separate recovery procedure.

**Verify** — I’d verify normal exit, failure and cancellation using marker files, confirming neighboring runs remain intact.

**Prevent** — Record ownership and test cleanup against a decoy directory.

[Bash · trap](https://man7.org/linux/man-pages/man1/bash.1.html) · [SC2064](https://www.shellcheck.net/wiki/SC2064)

[Symptoms ↑](#symptoms)

## Case B421

**Cron breaks a formatted date** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b421)

I’d inspect the schedule privately and check whether date formatting occurs in the cron command itself or inside a script.

**R · Inspect first** — Inspect the actual scheduled command privately for percent signs, including those inside quotes. Confirm the local cron implementation.

**P · Fresh disposable shell only** · [Fixture rules](#probe-safety)

```bash
date -u -d @0 +%Y-%m-%d
```

**Expected stdout**

```text
1970-01-01
```

**Interpret** — GNU date accepts this format. Cron implementations such as cronie treat unescaped percent signs in the command specially before the shell gets it. Shell quotes alone don’t prevent that processing. This probe only tests date.

**Mitigate · C** — I’d move the formatting into a reviewed script so the cron entry only invokes the approved path.

**Rollback** — Restore the previous schedule if the new command fires twice or generates the wrong business date. Hold ambiguous output.

**Verify** — I’d verify the next actual scheduler invocation and the expected date across the configured time-zone boundary.

**Prevent** — Test the scheduler entry in its own parser as well as testing the script.

[crontab(5)](https://man7.org/linux/man-pages/man5/crontab.5.html) · [date(1)](https://man7.org/linux/man-pages/man1/date.1.html) · [Bash · quoting](https://man7.org/linux/man-pages/man1/bash.1.html)

[Symptoms ↑](#symptoms)

## Case B422

**Jenkins ignores a returned status** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b422)

I’d inspect the Pipeline’s returnStatus setting, error-catching wrappers and promotion conditions. A shell error may be correctly reported to a caller that ignores it.

**R · Inspect first** — Trace the return value through `returnStatus`, `catchError` and the conditions on later stages. Check build and stage results separately.

**P · Fresh disposable shell only** · [Fixture rules](#probe-safety)

```bash
bash -c 'exit 8'
result=$?
printf 'captured=%d\n' "$result"
printf 'last=%s\n' "$?"
```

**Expected stdout**

```text
captured=8
last=0
```

**Interpret** — The probe distinguishes a captured failure from a successful later command. In Jenkins, returnStatus can hand the value to Groovy instead of failing the step. I’d check which layer made the decision.

**Mitigate · C** — I’d explicitly reject unexpected return codes at the Pipeline boundary or restore default step failure handling.

**Rollback** — If the change blocks valid exceptions, restore the prior wrapper with manual approval required for promotion.

**Verify** — I’d test status zero, eight and an unavailable command in a disposable agent and verify only the permitted case progresses.

**Prevent** — Test shared Pipeline logic with failing inputs and assert deployment never starts.

[Jenkins sh](https://www.jenkins.io/doc/pipeline/steps/workflow-durable-task-step/) · [Jenkins Pipeline](https://www.jenkins.io/doc/book/pipeline/jenkinsfile/) · [Bash · exit status](https://man7.org/linux/man-pages/man1/bash.1.html)

[Symptoms ↑](#symptoms)

## Case B423

**Environment lost between CI steps** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b423)

I’d identify whether the consumer runs in the same shell, a new step or a different job. I’d use a harmless marker for the test.

**R · Inspect first** — Check whether the value is shell-local, step output, job output or a file. Verify the recipient step runs in the correct job.

**P · Fresh disposable shell only** · [Fixture rules](#probe-safety)

```bash
unset RELEASE
bash -c 'export RELEASE=demo; printf "%s\n" "$RELEASE"'
printf '%s\n' "${RELEASE-unset}"
```

**Expected stdout**

```text
demo
unset
```

**Interpret** — The child exports to its descendants. It cannot alter its parent or an independent step. A missing cross-job output is a different boundary from a shell export.

**Mitigate · C** — For a nonsecret same-job value I’d use the runner’s environment file. For another job I’d declare and consume a job output or a verified artifact.

**Rollback** — If the consumer sees a stale value, stop promotion and restore the previous explicit handoff. Reject missing IDs.

**Verify** — I’d compare the harmless marker in both steps and validate the actual artifact identity before deployment.

**Prevent** — Document data lifetime and test a new runner without ambient state.

[GitHub workflow commands](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands) · [Bash · export](https://man7.org/linux/man-pages/man1/bash.1.html)

[Symptoms ↑](#symptoms)

## Case B424

**Unexpected startup output** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b424)

I’d compare the clean and affected runner images and check for approved startup hooks without printing the environment or sourcing an unknown file.

**R · Inspect first** — In an approved diagnostic context, `[[ -v BASH_ENV ]]` tests presence without printing its value. Do not launch a new shell with an unknown startup file.

**P · Fresh disposable shell only** · [Fixture rules](#probe-safety)

```bash
printf '%s\n' 'echo startup' > hook.sh
BASH_ENV="$PWD/hook.sh" bash --noprofile --norc -c 'echo payload'
```

**Expected stdout**

```text
startup
payload
```

**Interpret** — The synthetic hook shows noninteractive Bash can read BASH_ENV despite --norc. If the hook is absent I’d inspect wrappers and the actual program’s stream handling.

**Mitigate · C** — I’d remove the unintended hook from the controlled job environment. An unrecognized hook on a trusted runner warrants security review and isolation.

**Rollback** — Use the last approved runner image if removing the hook breaks required initialization. Do not restore unexplained code.

**Verify** — I’d assert a clean payload and review the effective runner initialization against its trusted baseline.

**Prevent** — Build minimal runner environments and test exact stdout contracts.

[Bash · BASH_ENV](https://man7.org/linux/man-pages/man1/bash.1.html) · [env(1)](https://man7.org/linux/man-pages/man1/env.1.html)

[Symptoms ↑](#symptoms)

## Case B425

**Template uses the wrong host** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b425)

I’d compare the rendered template with the source, then separate local shell processing from anything the remote shell might do.

**R · Inspect first** — Inspect the delimiter and each layer that renders the command. Compare a redacted pre-transfer payload with the intended template.

**P · Fresh disposable shell only** · [Fixture rules](#probe-safety)

```bash
node=agent
cat <<EOF
$node
EOF
cat <<'EOF'
$node
EOF
```

**Expected stdout**

```text
agent
$node
```

**Interpret** — An unquoted here-document delimiter permits local expansion. Quoting it preserves the placeholder for a later stage. If it was already replaced earlier I’d inspect the CI template engine.

**Mitigate · C** — I’d assign one renderer to each variable and pass only validated data through a documented interface. I’d review the generated target list before deployment.

**Rollback** — Stop the rollout if targets differ, restore the prior reviewed template and reconcile any hosts already changed.

**Verify** — I’d use distinct local and remote fixture names and verify the actual target receives only the intended values.

**Prevent** — Keep a golden rendered template for each supported execution path.

[Bash · here documents](https://man7.org/linux/man-pages/man1/bash.1.html) · [SSH client](https://man.openbsd.org/ssh)

[Symptoms ↑](#symptoms)

## Case B426

**Logger failure goes unnoticed** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b426)

I’d freeze promotion if logs are required and collect the individual pipeline statuses before another command replaces them.

**R · Inspect first** — Capture `PIPESTATUS` immediately in a controlled reproduction. Inspect the logger’s destination, quota and the original sink error.

**P · Fresh disposable shell only** · [Fixture rules](#probe-safety)

```bash
set -o pipefail
printf 'ok\n' | (cat >/dev/null; exit 6)
stages=("${PIPESTATUS[@]}")
printf 'producer=%s sink=%s\n' "${stages[@]}"
```

**Expected stdout**

```text
producer=0 sink=6
```

**Interpret** — The synthetic sink consumed everything and then failed. I’d inspect the actual sink’s disk, permissions and service health. An interrupted reader could also produce a secondary upstream broken pipe.

**Mitigate · C** — I’d restore the approved logging destination and quarantine artifacts whose required evidence is incomplete.

**Rollback** — If the replacement sink loses data, stop new runs and return to a validated destination before regenerating evidence.

**Verify** — I’d test both a sink failure and a producer failure and prove the gate distinguishes them.

**Prevent** — Collect pipeline statuses alongside log-delivery health and retention checks.

[tee(1)](https://man7.org/linux/man-pages/man1/tee.1.html) · [Bash · pipefail](https://man7.org/linux/man-pages/man1/bash.1.html)

[Symptoms ↑](#symptoms)

## Case B427

**Duplicate clients in a report** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b427)

I’d establish the identity field, normalization and rotation window before changing the report.

**R · Inspect first** — Check the selected field on a sanitized sample. Confirm whether keys are adjacent and whether overlapping time windows repeated records.

**P · Fresh disposable shell only** · [Fixture rules](#probe-safety)

```bash
printf 'a\nb\na\n' | uniq -c | awk '{print $1,$2}'
printf 'a\nb\na\n' | LC_ALL=C sort | uniq -c | awk '{print $1,$2}'
```

**Expected stdout**

```text
1 a
1 b
1 a
2 a
1 b
```

**Interpret** — Uniq groups adjacent values only. If duplicates remain after sorting, I’d check invisible carriage returns, inconsistent formatting or overlapping input windows.

**Mitigate · C** — I’d normalize verified fields, group deterministically and build a replacement report from a bounded immutable sample.

**Rollback** — If totals diverge, keep the previous report marked stale and inspect rejected rows before publishing a correction.

**Verify** — I’d reconcile total accepted records against the sum of grouped counts and test nonadjacent duplicates.

**Prevent** — Include shuffled keys, malformed input and a rotated boundary in fixtures.

[grep(1)](https://man7.org/linux/man-pages/man1/grep.1.html) · [sort(1)](https://man7.org/linux/man-pages/man1/sort.1.html) · [uniq(1)](https://man7.org/linux/man-pages/man1/uniq.1.html) · [awk(1p)](https://man7.org/linux/man-pages/man1/awk.1p.html) · [E5](../research/INTERVIEW-EXPERIENCES.md#e5)

[Symptoms ↑](#symptoms)

## Case B428

**September breaks a numeric check** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b428)

I’d capture the sanitized month string and compare padded and unpadded values. I’d also check the clock and date parser.

**R · Inspect first** — Compare sanitized month values with and without leading zeros. Inspect implicit arithmetic contexts including integer declarations.

**P · Fresh disposable shell only** · [Fixture rules](#probe-safety)

```bash
month=08
if [[ $month =~ ^(0[1-9]|1[0-2])$ ]]; then
  printf 'decimal=%d\n' "$((10#$month))"
fi
```

**Expected stdout**

```text
decimal=8
```

**Interpret** — A leading zero can make an arithmetic constant octal. Digits eight and nine are invalid in that base. The explicit base fixes numeric conversion after validation. Month rollover is a separate calendar issue.

**Mitigate · C** — I’d validate the input, convert trusted digits as base ten and delegate date rollover to a tested calendar implementation.

**Rollback** — If calendar boundaries change unexpectedly, suspend date-based publication and retain the last verified partition.

**Verify** — I’d test all twelve months, year rollover and malformed input with expected destination names.

**Prevent** — Keep date formatting separate from arithmetic and never evaluate arbitrary external expressions.

[Bash · shell arithmetic](https://man7.org/linux/man-pages/man1/bash.1.html)

[Symptoms ↑](#symptoms)

## Case B429

**An empty search launches a command** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b429)

I’d prevent real deletion and confirm the exact utility, arguments and empty-input behavior using a harmless printf.

**R · Inspect first** — Check the xargs implementation and empty-input policy. Distinguish no records from one deliberately empty argument.

**P · Fresh disposable shell only** · [Fixture rules](#probe-safety)

```bash
printf '' | xargs printf 'invoked\n'
printf '' | xargs -r printf 'unexpected\n'
printf 'done\n'
```

**Expected stdout**

```text
invoked
done
```

**Interpret** — GNU xargs normally runs the command once on empty input. The no-run-if-empty option avoids it. I’d also check for an empty record, which is different from an empty stream.

**Mitigate · C** — I’d choose a tested empty-input policy and a NUL-safe batched interface. The worker must refuse an invocation without validated targets.

**Rollback** — If a platform lacks the expected flag, keep writes disabled and fall back to the verified find exec form.

**Verify** — I’d prove zero calls for an empty directory and correct arguments for spaced and unusual names using a fake worker.

**Prevent** — Test the installed tool implementation and keep a no-operand guard in the worker.

[xargs(1)](https://man7.org/linux/man-pages/man1/xargs.1.html) · [find(1)](https://man7.org/linux/man-pages/man1/find.1.html)

[Symptoms ↑](#symptoms)

## Case B430

**Later steps disappear from logs** · [Interview answer](../interview-questions/bash-scenarios-and-tricky.md#b430)

I’d find the last visible step and compare the wrapper’s descriptor changes with a successful execution.

**R · Inspect first** — Find unscoped `exec` redirections and the last message visible before the stream changed. Verify whether the process continued in a separate sink.

**P · Fresh disposable shell only** · [Fixture rules](#probe-safety)

```bash
save() { exec >private.log; printf 'inside\n'; }
(save; printf 'later\n')
printf 'console\n'
cat private.log
```

**Expected stdout**

```text
console
inside
later
```

**Interpret** — The function’s exec redirection persists in its current shell. The later line goes to the file too. The probe’s surrounding subshell confines the change. If the file lacks both lines I’d inspect termination and runner capture.

**Mitigate · C** — I’d scope redirection to a group or function call and keep diagnostics on the approved destination.

**Rollback** — Restore the previous logging wrapper if required evidence is missing or any private data appears in public output.

**Verify** — I’d assert the exact console and file contents for a normal run and a forced failure.

**Prevent** — Add stream-routing tests for every shared wrapper.

[Bash · redirections](https://man7.org/linux/man-pages/man1/bash.1.html)

[Symptoms ↑](#symptoms)

[Home](../README.md) · [Concepts](../interview-questions/bash-concepts.md) · [Scenarios and tricky](../interview-questions/bash-scenarios-and-tricky.md) · [Debug](../cheatsheets/bash.md) · [Speaking guide](../SPEAKING.md)
