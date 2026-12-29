# Bash · Scenario-based

[Home](../README.md) · [Bash](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Advanced](03-advanced.md) · [Tricky questions →](05-tricky-questions.md)

## Questions

- [B401 · A backup works manually and fails under cron. Where do you start?](#b401)
- [B402 · A failed build still promotes an artifact. How would you investigate?](#b402)
- [B403 · A script processes the wrong number of files only in CI. What would you check?](#b403)
- [B404 · Two scheduled exports wrote overlapping data. How would you respond?](#b404)
- [B405 · A checked-out script exists but the runner says bad interpreter. Why?](#b405)
- [B406 · A CI trace prints a secret. What do you do first?](#b406)

## B401

**A backup works manually and fails under cron. Where do you start?**

P0 · Original scenario · [B8](https://man7.org/linux/man-pages/man1/bash.1.html) · [B12](https://man7.org/linux/man-pages/man5/crontab.5.html) · [B20](https://man7.org/linux/man-pages/man1/bash.1.html)

**Situation and task**

I’d identify the cron implementation, scheduled user, expected execution time and last valid backup. I’d check whether the job launched before debugging the script.

**What I’d do**

If there is no start event I’d check schedule, timezone and daemon logs. If the run starts but a command is missing, I’d compare PATH, working directory and interpreter in a sanitized test. My interactive crontab may belong to a different user. I’d pin approved executable paths and the working directory, then test with a harmless fixture under the scheduled identity.

**Result I’d verify**

I’d wait for a scheduled success and verify a sample restore. A log line alone cannot prove a usable backup.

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

[Questions ↑](#questions)

## B402

**A failed build still promotes an artifact. How would you investigate?**

P0 · Original scenario · [B1](https://man7.org/linux/man-pages/man1/bash.1.html) · [B4](https://man7.org/linux/man-pages/man1/bash.1.html) · [E2](../research/INTERVIEW-EXPERIENCES.md#e2)

**Situation and task**

I’d pause promotion and compare the failing command with the exact wrapper and interpreter used by the runner.

**What I’d do**

A clean Bash fixture prints zero then one. If the real wrapper pipes into a successful logger, I’d inspect stage statuses immediately. I’d also check CI rules that explicitly allow failure. I’d enforce failure propagation, validate the artifact and quarantine anything built by an untrusted run.

**Result I’d verify**

I’d inject a synthetic build failure and a logger failure separately. Neither may promote. A valid fixture must still pass.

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

[Questions ↑](#questions)

## B403

**A script processes the wrong number of files only in CI. What would you check?**

P0 · Original scenario · [B2](https://man7.org/linux/man-pages/man1/bash.1.html) · [B21](https://www.shellcheck.net/wiki/SC2086) · [B17](https://man7.org/linux/man-pages/man1/bash.1.html)

**Situation and task**

I’d stop any modifying step and compare harmless filenames, shell options and the working directory. I’d test argument boundaries before touching real files.

**What I’d do**

With normal splitting the counts are two and one. If the count varies by directory I’d also suspect glob expansion. Printing one redacted argument per line on fixtures helps distinguish these cases. I’d quote scalar expansions and use arrays or a NUL-safe interface for lists. I’d reconcile any outputs already produced against a manifest.

**Result I’d verify**

I’d verify one output per expected input, including empty, spaced and wildcard-like arguments.

**Follow-up — When would you back out?**

I’d return to the previously validated wrapper and restore affected outputs from a known-good copy if reconciliation fails.

**Prevent recurrence**

Test boundary cases and use static checks in CI.

**Checks behind the answer**

**P**

```bash
bash -c 'p="two words"; set -- $p; echo "$#"; set -- "$p"; echo "$#"'
```

[Questions ↑](#questions)

## B404

**Two scheduled exports wrote overlapping data. How would you respond?**

P1 · Original scenario · [B13](https://man7.org/linux/man-pages/man1/flock.1.html) · [B12](https://man7.org/linux/man-pages/man5/crontab.5.html) · [B18](https://man7.org/linux/man-pages/man1/timeout.1.html)

**Situation and task**

I’d pause further exports, preserve both run IDs and determine whether they share a host, destination or logical batch.

**What I’d do**

I’d align start and finish times with the schedule. If one host starts overlapping jobs I’d check the lock lifetime. If two hosts start together I’d check scheduler ownership and the shared coordination mechanism. I’d select one writer and reconcile records using a batch identifier before allowing a replay. A local lock only covers participants using the same effective lock.

**Result I’d verify**

I’d start two harmless test runs and prove only one publishes a correct batch. Then I’d verify a retry cannot duplicate records.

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

[Questions ↑](#questions)

## B405

**A checked-out script exists but the runner says bad interpreter. Why?**

P1 · Original scenario · [B8](https://man7.org/linux/man-pages/man1/bash.1.html) · [L20](https://man7.org/linux/man-pages/man2/execve.2.html) · [G20](https://git-scm.com/docs/gitattributes)

**Situation and task**

I’d check the precise error, the runner image and whether it launches the script directly. Missing interpreters and Windows line endings can look similar.

**What I’d do**

A first line ending in 0d 0a indicates CRLF. A Linux shebang may then include a stray carriage return. With LF only I’d check the interpreter path, executable bit and mount options. I’d normalize the affected script through reviewed Git attributes or select the correct runner image, depending on the evidence.

**Result I’d verify**

I’d verify a fresh checkout launches a harmless smoke fixture through the same execution path on the runner.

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

[Questions ↑](#questions)

## B406

**A CI trace prints a secret. What do you do first?**

P1 · Original scenario · [B19](https://man7.org/linux/man-pages/man1/bash.1.html) · [X34](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · [G25](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)

**Situation and task**

I’d treat the value as exposed, restrict access to the log, notify the security owner and identify the affected credential without copying it.

**What I’d do**

I’d correlate tracing settings with the incident and review the log audience and use history through approved tools. My current shell setting does not establish how a previous job ran. I’d revoke or rotate the credential promptly, update dependent jobs safely and remove the leaking trace path. I’d preserve restricted evidence under the incident policy.

**Result I’d verify**

I’d confirm the old credential is invalid through the provider, dependent jobs work and synthetic markers no longer appear in output.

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

[Questions ↑](#questions)

---

[Home](../README.md) · [Bash](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Advanced](03-advanced.md) · [Tricky questions →](05-tricky-questions.md)
