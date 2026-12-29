# Bash · Debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/bash-concepts.md) · [Scenarios and tricky](../interview-questions/bash-scenarios-and-tricky.md) · [Debug](../cheatsheets/bash.md) · [Speaking guide](../SPEAKING.md)

Use the first matching symptom. Read the [safety guide](README.md) first. Examples assume the affected environment. All changes below are **C** unless labelled otherwise. Stop if the owner, scope or rollback is unclear.

- [A backup works manually and fails under cron. Where do you start?](#case-b401)
- [A failed build still promotes an artifact. How would you investigate?](#case-b402)
- [A script processes the wrong number of files only in CI. What would you check?](#case-b403)
- [Two scheduled exports wrote overlapping data. How would you respond?](#case-b404)
- [A checked-out script exists but the runner says bad interpreter. Why?](#case-b405)
- [A CI trace prints a secret. What do you do first?](#case-b406)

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

[B401 · A backup works manually and fails under cron. Where do you start?](../interview-questions/bash-scenarios-and-tricky.md#b401)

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

[B8](https://man7.org/linux/man-pages/man1/bash.1.html) · [B12](https://man7.org/linux/man-pages/man5/crontab.5.html) · [B20](https://man7.org/linux/man-pages/man1/bash.1.html)

## Case B402

[B402 · A failed build still promotes an artifact. How would you investigate?](../interview-questions/bash-scenarios-and-tricky.md#b402)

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

[B1](https://man7.org/linux/man-pages/man1/bash.1.html) · [B4](https://man7.org/linux/man-pages/man1/bash.1.html) · [E2](../research/INTERVIEW-EXPERIENCES.md#e2)

## Case B403

[B403 · A script processes the wrong number of files only in CI. What would you check?](../interview-questions/bash-scenarios-and-tricky.md#b403)

**P**

```bash
bash -c 'p="two words"; set -- $p; echo "$#"; set -- "$p"; echo "$#"'
```

**Interpret** — With normal splitting the counts are two and one. If the count varies by directory I’d also suspect glob expansion. Printing one redacted argument per line on fixtures helps distinguish these cases.

**Mitigate · C** — I’d quote scalar expansions and use arrays or a NUL-safe interface for lists. I’d reconcile any outputs already produced against a manifest.

**Rollback** — I’d return to the previously validated wrapper and restore affected outputs from a known-good copy if reconciliation fails.

**Verify** — I’d verify one output per expected input, including empty, spaced and wildcard-like arguments.

**Prevent** — Test boundary cases and use static checks in CI.

[B2](https://man7.org/linux/man-pages/man1/bash.1.html) · [B21](https://www.shellcheck.net/wiki/SC2086) · [B17](https://man7.org/linux/man-pages/man1/bash.1.html)

## Case B404

[B404 · Two scheduled exports wrote overlapping data. How would you respond?](../interview-questions/bash-scenarios-and-tricky.md#b404)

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

[B13](https://man7.org/linux/man-pages/man1/flock.1.html) · [B12](https://man7.org/linux/man-pages/man5/crontab.5.html) · [B18](https://man7.org/linux/man-pages/man1/timeout.1.html)

## Case B405

[B405 · A checked-out script exists but the runner says bad interpreter. Why?](../interview-questions/bash-scenarios-and-tricky.md#b405)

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

[B8](https://man7.org/linux/man-pages/man1/bash.1.html) · [L20](https://man7.org/linux/man-pages/man2/execve.2.html) · [G20](https://git-scm.com/docs/gitattributes)

## Case B406

[B406 · A CI trace prints a secret. What do you do first?](../interview-questions/bash-scenarios-and-tricky.md#b406)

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

[B19](https://man7.org/linux/man-pages/man1/bash.1.html) · [X34](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · [G25](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)

[Home](../README.md) · [Concepts](../interview-questions/bash-concepts.md) · [Scenarios and tricky](../interview-questions/bash-scenarios-and-tricky.md) · [Debug](../cheatsheets/bash.md) · [Speaking guide](../SPEAKING.md)
