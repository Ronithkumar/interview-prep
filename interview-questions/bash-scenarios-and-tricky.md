# Bash · 60 scenario and tricky questions

[Home](../README.md) · [Concepts](../interview-questions/bash-concepts.md) · [Scenarios and tricky](../interview-questions/bash-scenarios-and-tricky.md) · [Debug](../cheatsheets/bash.md) · [Speaking guide](../SPEAKING.md)

[Scenarios · 30](#scenarios) · [Tricky · 30](#tricky) · [Eight practice labs](#labs) · [Quick revision](bash-concepts.md#quick-revision)

**Scenario round.** Use [STAR](../practice/star.md) to name the problem, your immediate task, the evidence behind your decision and the result you’d verify. Answer hypothetically unless you’re describing your own work. The linked runbook gives commands, expected observations and recovery steps.

**Output round.** Predict stdout and exit status before revealing the answer. Explain the smallest change that would reverse your prediction. Practice examples use a fresh Bash 5.2 process, default options and a C locale. P0 marks essentials, P1 practical depth and P2 specialist details. [Probe safety](../cheatsheets/bash.md#probe-safety).

## Scenarios

- [P0 · B401 · A backup works manually and fails under cron. Where do you start?](#b401)
- [P0 · B402 · A failed build still promotes an artifact. How would you investigate?](#b402)
- [P0 · B403 · A script processes the wrong number of files only in CI. What would you check?](#b403)
- [P1 · B404 · Two scheduled exports wrote overlapping data. How would you respond?](#b404)
- [P1 · B405 · A checked-out script exists but the runner says bad interpreter. Why?](#b405)
- [P1 · B406 · A CI trace prints a secret. What do you do first?](#b406)
- [P0 · B407 · A log scan fails the release whenever there are zero errors. How do you fix it?](#b407)
- [P0 · B408 · A deployment reports success when preflight returns an error inside a function. What changed?](#b408)
- [P0 · B409 · A release publishes an empty version even though the version command failed. Where was the failure lost?](#b409)
- [P0 · B410 · A server inventory has 100 records but the job processes only 99. How do you isolate the missing one?](#b410)
- [P1 · B411 · A loop that calls a remote command stops after the first host. There is no loop error. What would you test?](#b411)
- [P1 · B412 · A report breaks only for request IDs that start with a dash. Isn’t quoting enough?](#b412)
- [P0 · B413 · On an empty export day the uploader tries to send a file called *.csv. How would you prevent it?](#b413)
- [P0 · B414 · A script intended to remove duplicate lines leaves the source completely empty. What happened?](#b414)
- [P1 · B415 · A generator exits nonzero but the deployment receives three seemingly valid targets. Why did the consumer succeed?](#b415)
- [P1 · B416 · An API request times out and the retry creates two exports. How would you respond?](#b416)
- [P1 · B417 · A wrapper emits valid JSON in a terminal but jq fails in CI. How do you distinguish logging from bad data?](#b417)
- [P0 · B418 · The readiness endpoint returns 200 but traffic fails after rollout. Why did the Bash gate pass?](#b418)
- [P1 · B419 · Two background tests fail but wait reports success. What evidence was discarded?](#b419)
- [P1 · B420 · A cleanup log names yesterday’s directory. How do you debug it without deleting anything?](#b420)
- [P1 · B421 · A cron command stops at the first date format character but works in Bash. Why?](#b421)
- [P0 · B422 · Jenkins shows a green stage even though its sh step returned 8. Where do you look?](#b422)
- [P1 · B423 · An exported release value exists in one Actions step and disappears in the next. Why?](#b423)
- [P1 · B424 · A noninteractive Bash tool suddenly prints a banner before its JSON. Why is the banner there even with --norc?](#b424)
- [P1 · B425 · A remote deployment template contains the agent’s hostname. Which machine expanded it?](#b425)
- [P1 · B426 · The compiler succeeded but the pipeline returned failure and the audit log is incomplete. What now?](#b426)
- [P1 · B427 · A log report lists one client twice with different request counts. Where would you start?](#b427)
- [P1 · B428 · A monthly job fails in August and September when it calculates the next date. Why?](#b428)
- [P1 · B429 · A cleanup preview reports one invocation when no files matched. What default matters?](#b429)
- [P2 · B430 · After one function returns, later job messages vanish from the CI console. How would you trace stdout?](#b430)

## B401

**A backup works manually and fails under cron. Where do you start?**

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d identify the cron implementation, scheduled user, expected execution time and last valid backup. I’d check whether the job launched before debugging the script.

**Action**

If there is no start event I’d check schedule, timezone and daemon logs. If the run starts but a command is missing, I’d compare PATH, working directory and interpreter in a sanitized test. My interactive crontab may belong to a different user.

I’d pin approved executable paths and the working directory, then test with a harmless fixture under the scheduled identity.

**Result to verify**

I’d wait for a scheduled success and verify a sample restore. A log line alone cannot prove a usable backup.

**Rollback boundary**

I’d restore the saved schedule and script revision if runs overlap or the output is incomplete.

**Follow-up — What if the script never started?**

I’d first check scheduler ownership, time zone and daemon events. A script trace cannot explain a job that was never launched.

**Prevent recurrence**

Alert on the age of the last restorable backup. Record minimal, redacted execution context.

[Commands and interpretation](../cheatsheets/bash.md#case-b401)

Original scenario · [Bash · BASH_ENV](https://man7.org/linux/man-pages/man1/bash.1.html) · [crontab(5)](https://man7.org/linux/man-pages/man5/crontab.5.html)

</details>

[Scenarios ↑](#scenarios)

## B402

**A failed build still promotes an artifact. How would you investigate?**

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d pause promotion and compare the failing command with the exact wrapper and interpreter used by the runner.

**Action**

A clean Bash fixture prints zero then one. If the real wrapper pipes into a successful logger, I’d inspect stage statuses immediately. I’d also check CI rules that explicitly allow failure.

I’d enforce failure propagation, validate the artifact and quarantine anything built by an untrusted run.

**Result to verify**

I’d inject a synthetic build failure and a logger failure separately. Neither may promote. A valid fixture must still pass.

**Rollback boundary**

If the wrapper breaks valid builds I’d revert that change with the promotion gate still closed until it passes the negative test.

**Follow-up — What if both stages report zero?**

I’d validate that the expected tests ran and inspect the artifact digest. A skipped step can also give a misleading green build.

**Prevent recurrence**

Make negative tests part of the shared pipeline library.

[Commands and interpretation](../cheatsheets/bash.md#case-b402)

Original scenario · [Bash · pipefail](https://man7.org/linux/man-pages/man1/bash.1.html) · [E2](../research/INTERVIEW-EXPERIENCES.md#e2) · [tee(1)](https://man7.org/linux/man-pages/man1/tee.1.html) · [Jenkins sh](https://www.jenkins.io/doc/pipeline/steps/workflow-durable-task-step/)

</details>

[Scenarios ↑](#scenarios)

## B403

**A script processes the wrong number of files only in CI. What would you check?**

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d stop any modifying step and compare harmless filenames, shell options and the working directory. I’d test argument boundaries before touching real files.

**Action**

With normal splitting the counts are two and one. If the count varies by directory I’d also suspect glob expansion. Printing one redacted argument per line on fixtures helps distinguish these cases.

I’d quote scalar expansions and use arrays or a NUL-safe interface for lists. I’d reconcile any outputs already produced against a manifest.

**Result to verify**

I’d verify one output per expected input, including empty, spaced and wildcard-like arguments.

**Rollback boundary**

I’d return to the previously validated wrapper and restore affected outputs from a known-good copy if reconciliation fails.

**Follow-up — What if the count is right but the names differ?**

I’d compare each argument, including empty values, against the synthetic manifest. Splitting can hide behind an unchanged count.

**Prevent recurrence**

Test boundary cases and use static checks in CI.

[Commands and interpretation](../cheatsheets/bash.md#case-b403)

Original scenario · [Bash · word splitting](https://man7.org/linux/man-pages/man1/bash.1.html) · [SC2086](https://www.shellcheck.net/wiki/SC2086)

</details>

[Scenarios ↑](#scenarios)

## B404

**Two scheduled exports wrote overlapping data. How would you respond?**

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d pause further exports, preserve both run IDs and determine whether they share a host, destination or logical batch.

**Action**

I’d align start and finish times with the schedule. If one host starts overlapping jobs I’d check the lock lifetime. If two hosts start together I’d check scheduler ownership and the shared coordination mechanism.

I’d select one writer and reconcile records using a batch identifier before allowing a replay. A local lock only covers participants using the same effective lock.

**Result to verify**

I’d start two harmless test runs and prove only one publishes a correct batch. Then I’d verify a retry cannot duplicate records.

**Rollback boundary**

If counts diverge I’d stop publication and serve the last verified export while preserving both attempts for reconciliation.

**Follow-up — Why not just kill the older run?**

It may have partially committed a batch. I need the writer’s state and a safe handoff before deciding which attempt can finish.

**Prevent recurrence**

Use unique batch keys, bounded run times and alerts for skipped or stale jobs.

[Commands and interpretation](../cheatsheets/bash.md#case-b404)

Original scenario · [flock(1)](https://man7.org/linux/man-pages/man1/flock.1.html) · [crontab(5)](https://man7.org/linux/man-pages/man5/crontab.5.html) · [timeout(1)](https://man7.org/linux/man-pages/man1/timeout.1.html)

</details>

[Scenarios ↑](#scenarios)

## B405

**A checked-out script exists but the runner says bad interpreter. Why?**

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d check the precise error, the runner image and whether it launches the script directly. Missing interpreters and Windows line endings can look similar.

**Action**

A first line ending in 0d 0a indicates CRLF. A Linux shebang may then include a stray carriage return. With LF only I’d check the interpreter path, executable bit and mount options.

I’d normalize the affected script through reviewed Git attributes or select the correct runner image, depending on the evidence.

**Result to verify**

I’d verify a fresh checkout launches a harmless smoke fixture through the same execution path on the runner.

**Rollback boundary**

I’d restore the prior script and image pair if another supported environment regresses.

**Follow-up — What if it runs with an explicit Bash invocation?**

The body may be fine. I’d check direct execution, interpreter path, line endings and execution permissions separately.

**Prevent recurrence**

Enforce LF for shell scripts in the repository and test the actual interpreter.

[Commands and interpretation](../cheatsheets/bash.md#case-b405)

Original scenario · [Bash · BASH_ENV](https://man7.org/linux/man-pages/man1/bash.1.html) · [execve(2)](https://man7.org/linux/man-pages/man2/execve.2.html) · [Git attributes](https://git-scm.com/docs/gitattributes) · [od(1)](https://man7.org/linux/man-pages/man1/od.1.html)

</details>

[Scenarios ↑](#scenarios)

## B406

**A CI trace prints a secret. What do you do first?**

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d treat the value as exposed, restrict access to the log, notify the security owner and identify the affected credential without copying it.

**Action**

I’d correlate tracing settings with the incident and review the log audience and use history through approved tools. My current shell setting does not establish how a previous job ran.

I’d revoke or rotate the credential promptly, update dependent jobs safely and remove the leaking trace path. I’d preserve restricted evidence under the incident policy.

**Result to verify**

I’d confirm the old credential is invalid through the provider, dependent jobs work and synthetic markers no longer appear in output.

**Rollback boundary**

If rotation breaks a consumer I’d deploy a fresh restricted replacement. I would never reactivate the exposed value.

**Follow-up — What if the job log was already removed?**

I’d still rotate the exposed credential and check access and downstream copies. Removing one log does not invalidate a secret.

**Prevent recurrence**

Use short-lived identities, minimal log access and negative log-leak tests.

[Commands and interpretation](../cheatsheets/bash.md#case-b406)

Original scenario · [Bash · trap](https://man7.org/linux/man-pages/man1/bash.1.html) · [OWASP secrets](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · [GitHub secret removal](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository) · [Jenkins credentials](https://www.jenkins.io/doc/pipeline/steps/credentials-binding/)

</details>

[Scenarios ↑](#scenarios)

## B407

**A log scan fails the release whenever there are zero errors. How do you fix it?**

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d pause the gate and establish the scanner’s status contract. A clean log and a broken scan must remain distinguishable.

**Action**

With GNU grep a status of one means no selected line. Two indicates an error. I’d also check the producer and verify the log belongs to this build.

I’d branch on the scan status explicitly, passing the verified clean case and blocking both detected errors and a failed scan for different reasons.

**Result to verify**

I’d test a clean file, an error line and an unreadable or missing input independently.

**Rollback boundary**

If a known error passes, reinstate the previous gate and hold releases for manual review.

**Follow-up — Why avoid appending an unconditional success?**

It would also hide permission errors and missing logs.

**Prevent recurrence**

Keep three separate fixtures in the pipeline tests.

[Commands and interpretation](../cheatsheets/bash.md#case-b407)

Original scenario · [grep(1)](https://man7.org/linux/man-pages/man1/grep.1.html) · [Bash · errexit](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Scenarios ↑](#scenarios)

## B408

**A deployment reports success when preflight returns an error inside a function. What changed?**

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d compare how the caller invokes the function after the refactor and whether a later command returns success.

**Action**

The conditional context suppresses errexit in the function. Its final print succeeds. If the check already returns failure explicitly I’d inspect the outer pipeline or CI policy.

I’d return on the first required failure and move the success log after the validated decision.

**Result to verify**

I’d exercise direct calls and conditional calls and verify failed preflight never reaches deployment.

**Rollback boundary**

I’d withdraw the changed helper if it rejects valid runs, keeping the gate closed to unverified builds.

**Follow-up — Why can the same function appear fine at the terminal?**

A direct call under errexit isn’t the same syntactic context as an if test.

**Prevent recurrence**

Give shared functions explicit return contracts and negative tests.

[Commands and interpretation](../cheatsheets/bash.md#case-b408)

Original scenario · [Bash · return](https://man7.org/linux/man-pages/man1/bash.1.html) · [SC2310](https://www.shellcheck.net/wiki/SC2310)

</details>

[Scenarios ↑](#scenarios)

## B409

**A release publishes an empty version even though the version command failed. Where was the failure lost?**

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d trace how the version is assigned and whether promotion requires a valid nonempty identifier.

**Action**

The local builtin’s success hides the substitution failure. A plain assignment exposes it. I’d distinguish that from a successful tool returning empty output.

I’d separate declaration from assignment, handle the lookup status and validate the identifier before tagging.

**Result to verify**

I’d check a failed lookup, empty success and a valid tag, then compare the published digest to the intended build.

**Rollback boundary**

Quarantine ambiguous artifacts and restore the last trusted mapping if an empty or duplicate tag was published.

**Follow-up — Would exporting the substitution inline be safer?**

Export can mask a failed substitution too. Assign and check first.

**Prevent recurrence**

Make release identifiers mandatory and validate before writing metadata.

[Commands and interpretation](../cheatsheets/bash.md#case-b409)

Original scenario · [SC2155](https://www.shellcheck.net/wiki/SC2155) · [Bash · command substitution](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Scenarios ↑](#scenarios)

## B410

**A server inventory has 100 records but the job processes only 99. How do you isolate the missing one?**

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d compare the last input record, its delimiter and the completed target IDs before rerunning anything.

**Action**

The last read receives b but returns failure at EOF without a delimiter. If missing records are in the middle I’d investigate filtering or a child consuming stdin.

If the format allows an unterminated final record, I’d handle it explicitly. Otherwise I’d reject the incomplete inventory before doing work.

**Result to verify**

I’d compare exact IDs for terminated, unterminated, blank and malformed records and replay only confirmed omissions.

**Rollback boundary**

If the new reader accepts truncated records, revert it and hold the batch until a validated inventory is available.

**Follow-up — Why might accepting the final fragment be unsafe?**

A producer failure can leave partial data that looks like a name.

**Prevent recurrence**

Specify the final delimiter and integrity checks in the producer contract.

[Commands and interpretation](../cheatsheets/bash.md#case-b410)

Original scenario · [SC2162](https://www.shellcheck.net/wiki/SC2162) · [Bash · while](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Scenarios ↑](#scenarios)

## B411

**A loop that calls a remote command stops after the first host. There is no loop error. What would you test?**

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d first replace the remote operation with a harmless local reader and check which process owns standard input.

**Action**

The child consumed the remaining list. A remote client can do the same. If the loop still stops with an inert child I’d inspect explicit exits and command status.

I’d move inventory reads to a dedicated descriptor or use the client’s no-stdin mode when there is no remote input payload.

**Result to verify**

I’d require one recorded result per fixture host and reconcile the prior run before repeating actions.

**Rollback boundary**

If a remote command needs input, restore its input channel and isolate the inventory separately before any replay.

**Follow-up — Does quoting the host fix this?**

It preserves arguments. The failure concerns shared file descriptors.

**Prevent recurrence**

Test at least three records and include a child that reads stdin.

[Commands and interpretation](../cheatsheets/bash.md#case-b411)

Original scenario · [Bash · read -u](https://man7.org/linux/man-pages/man1/bash.1.html) · [SC2095](https://www.shellcheck.net/wiki/SC2095) · [SSH client](https://man.openbsd.org/ssh)

</details>

[Scenarios ↑](#scenarios)

## B412

**A report breaks only for request IDs that start with a dash. Isn’t quoting enough?**

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d check the exact argument vector with synthetic IDs and confirm the search utility’s option rules.

**Action**

A quoted value stays one argument, but a tool can still interpret it as an option. Regex interpretation could also match the wrong ID. I’d test both failure modes.

I’d pass the pattern through a supported explicit pattern option or after an option terminator, choose fixed strings and reject an empty key.

**Result to verify**

I’d compare exact results for a leading dash, a dot, no match and a missing input.

**Rollback boundary**

If an unsupported tool rejects the new interface, use the documented equivalent and keep affected reports unpublished.

**Follow-up — What about filenames starting with a dash?**

Use the utility’s end-of-options marker where supported or a safe path prefix.

**Prevent recurrence**

Include option-like values in wrapper tests and validate tool versions.

[Commands and interpretation](../cheatsheets/bash.md#case-b412)

Original scenario · [grep(1)](https://man7.org/linux/man-pages/man1/grep.1.html) · [Bash · conditional expressions](https://man7.org/linux/man-pages/man1/bash.1.html) · [E23](../research/INTERVIEW-EXPERIENCES.md#e23)

</details>

[Scenarios ↑](#scenarios)

## B413

**On an empty export day the uploader tries to send a file called *.csv. How would you prevent it?**

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d determine whether zero files is allowed and identify the exact working directory and glob options.

**Action**

An unmatched pattern survives by default. If a required input is absent because the mount failed, a successful empty batch would conceal the original outage.

I’d build a scoped array, check the source is available and branch explicitly on its count before invoking the uploader.

**Result to verify**

I’d test empty, unavailable and nonempty sources and verify no remote call for an approved empty batch.

**Rollback boundary**

If legitimate input is skipped, hold publication and restore the prior selector with a mandatory manifest check.

**Follow-up — Why not rely on an empty array alone?**

Some commands read stdin or use default targets when no operands are passed.

**Prevent recurrence**

Record expected batch size and freshness independently of glob expansion.

[Commands and interpretation](../cheatsheets/bash.md#case-b413)

Original scenario · [Bash · pathname expansion](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Scenarios ↑](#scenarios)

## B414

**A script intended to remove duplicate lines leaves the source completely empty. What happened?**

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d stop reruns and preserve backups and the execution timeline. I’d test the redirection on a disposable file only.

**Action**

The shell normally truncates an output path before launching the command. Sorting or filtering into its own input can destroy the source even if the command then fails.

I’d recover from a verified copy and write each transform to a separate private candidate. Validate counts and permissions before same-filesystem publication.

**Result to verify**

I’d force a transform failure and confirm the original digest stays unchanged. Then test a successful deduplication.

**Rollback boundary**

If the candidate fails validation keep the verified source. Losing the only copy requires recovery escalation, not another run.

**Follow-up — Would append mode solve this?**

It can duplicate data or let a reader consume its own output. Separate the files.

**Prevent recurrence**

Reject source and destination aliases, including hard links. Use staged publication.

[Commands and interpretation](../cheatsheets/bash.md#case-b414)

Original scenario · [Bash · redirections](https://man7.org/linux/man-pages/man1/bash.1.html) · [mv(1)](https://man7.org/linux/man-pages/man1/mv.1.html) · [rename(2)](https://man7.org/linux/man-pages/man2/rename.2.html)

</details>

[Scenarios ↑](#scenarios)

## B415

**A generator exits nonzero but the deployment receives three seemingly valid targets. Why did the consumer succeed?**

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d identify who launches the generator and where its exit status is collected before the first change.

**Action**

The reader got three records and EOF. Its success says nothing about the separate producer’s exit status. I’d also check whether the source was genuinely complete.

I’d stage the manifest, verify generator success, schema and count, then authorize changes against that exact version.

**Result to verify**

I’d inject a failure after several records and assert zero changes. A valid complete manifest must target exactly the expected hosts.

**Rollback boundary**

If any host already changed, freeze the rollout and reconcile actual versions against the last confirmed manifest.

**Follow-up — Would counting records alone be sufficient?**

A duplicate can replace a missing target. Compare identifiers and expected membership.

**Prevent recurrence**

Make completeness and producer status independent requirements.

[Commands and interpretation](../cheatsheets/bash.md#case-b415)

Original scenario · [Bash · process substitution](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Scenarios ↑](#scenarios)

## B416

**An API request times out and the retry creates two exports. How would you respond?**

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d suspend retries for that operation and match client timestamps, request keys and server-side job IDs.

**Action**

The probe shows a local timeout. It cannot establish whether a server committed work. I’d look for an acknowledgement or durable job record before deciding a retry is safe.

I’d select the authoritative job with the owner, hold duplicate publication and use one stable idempotency key across attempts where supported.

**Result to verify**

I’d simulate a lost response after acceptance in staging and prove a retry produces one logical result.

**Rollback boundary**

If the results differ, keep both isolated and serve the last verified export until reconciled.

**Follow-up — What if the API has no deduplication support?**

Query existing state or escalate ambiguous operations. Avoid automatic retries of unsafe writes.

**Prevent recurrence**

Separate request deadlines from operation status and retain correlation keys.

[Commands and interpretation](../cheatsheets/bash.md#case-b416)

Original scenario · [timeout(1)](https://man7.org/linux/man-pages/man1/timeout.1.html) · [HTTP idempotence](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2) · [Bash · wait](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Scenarios ↑](#scenarios)

## B417

**A wrapper emits valid JSON in a terminal but jq fails in CI. How do you distinguish logging from bad data?**

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d capture stdout and stderr separately using synthetic values and compare the runner’s stream wiring.

**Action**

Separate files contain valid JSON and one diagnostic. A merged stream can contaminate the payload. I’d also check banners, tool versions and a response that is actually HTML.

I’d reserve stdout for the documented payload and move diagnostics to stderr. I’d parse before downstream promotion.

**Result to verify**

I’d test valid data with a warning, malformed JSON and nonzero producer exit. Only the first should pass.

**Rollback boundary**

If consumers still fail, hold publication and revert to the last verified producer and consumer pair.

**Follow-up — Can stderr still leak secrets?**

Yes. CI often captures both streams. Redact before logging.

**Prevent recurrence**

Define stream and schema contracts and test them at the interface.

[Commands and interpretation](../cheatsheets/bash.md#case-b417)

Original scenario · [Bash · printf](https://man7.org/linux/man-pages/man1/bash.1.html) · [jq 1.7](https://jqlang.org/manual/v1.7/)

</details>

[Scenarios ↑](#scenarios)

## B418

**The readiness endpoint returns 200 but traffic fails after rollout. Why did the Bash gate pass?**

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d freeze traffic expansion and compare the gate’s exact success condition with the readiness contract.

**Action**

Transport success and HTTP 200 don’t guarantee readiness. Merely printing false with jq can still return success without exit-status mode. I’d inspect schema and endpoint identity too.

I’d require acceptable HTTP status, a valid single payload and the expected readiness value, then restore traffic only to verified targets.

**Result to verify**

I’d test ready, false, missing field, malformed data, 503 and timeout, followed by a safe representative request.

**Rollback boundary**

If the new gate rejects a healthy version with a different schema, revert the rollout and update the contract in staging.

**Follow-up — Why verify a single payload?**

jq -e bases its status on the last output, which can conceal an earlier negative result.

**Prevent recurrence**

Version the health contract and track false-positive deployments.

[Commands and interpretation](../cheatsheets/bash.md#case-b418)

Original scenario · [jq 1.7](https://jqlang.org/manual/v1.7/) · [curl](https://curl.se/docs/manpage.html) · [Bash · exit status](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Scenarios ↑](#scenarios)

## B419

**Two background tests fail but wait reports success. What evidence was discarded?**

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d establish how workers are launched and whether the wrapper associates each test with a saved PID.

**Action**

Bash wait without operands waits for outstanding jobs and normally returns zero. An explicit PID returns that child’s status. I’d also check whether a new shell is trying to wait for another shell’s child.

I’d save each PID immediately, collect each result in the launching shell and block promotion if any required check fails or is unaccounted for.

**Result to verify**

I’d inject an early and a late failure and ensure all tasks are accounted for regardless of completion order.

**Rollback boundary**

Keep promotion disabled and fall back to serial checks if PID accounting proves unreliable.

**Follow-up — Would waiting for only the most recent PID help?**

It could miss earlier failures and unfinished work.

**Prevent recurrence**

Log task IDs and outcomes separately from the launcher’s status.

[Commands and interpretation](../cheatsheets/bash.md#case-b419)

Original scenario · [Bash · wait](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Scenarios ↑](#scenarios)

## B420

**A cleanup log names yesterday’s directory. How do you debug it without deleting anything?**

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d disable deletion and inspect when the cleanup target is captured. I’d test a handler that only prints synthetic names.

**Action**

The double-quoted handler expanded at registration. Delayed lookup has the opposite hazard if a reused variable changes. I’d also check inherited workspace names and local variable lifetime.

I’d allocate a private directory per run, bind its verified identity once and use a reviewed cleanup function that refuses other targets.

**Result to verify**

I’d verify normal exit, failure and cancellation using marker files, confirming neighboring runs remain intact.

**Rollback boundary**

If ownership cannot be proven, leave the resource for approved cleanup. Any lost data requires a separate recovery procedure.

**Follow-up — Would switching quote style alone solve it?**

No. The correct target depends on resource lifetime and ownership.

**Prevent recurrence**

Record ownership and test cleanup against a decoy directory.

[Commands and interpretation](../cheatsheets/bash.md#case-b420)

Original scenario · [Bash · trap](https://man7.org/linux/man-pages/man1/bash.1.html) · [SC2064](https://www.shellcheck.net/wiki/SC2064)

</details>

[Scenarios ↑](#scenarios)

## B421

**A cron command stops at the first date format character but works in Bash. Why?**

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d inspect the schedule privately and check whether date formatting occurs in the cron command itself or inside a script.

**Action**

GNU date accepts this format. Cron implementations such as cronie treat unescaped percent signs in the command specially before the shell gets it. Shell quotes alone don’t prevent that processing. This probe only tests date.

I’d move the formatting into a reviewed script so the cron entry only invokes the approved path.

**Result to verify**

I’d verify the next actual scheduler invocation and the expected date across the configured time-zone boundary.

**Rollback boundary**

Restore the previous schedule if the new command fires twice or generates the wrong business date. Hold ambiguous output.

**Follow-up — Would setting SHELL to Bash fix it?**

Cron can interpret the percent signs before starting Bash.

**Prevent recurrence**

Test the scheduler entry in its own parser as well as testing the script.

[Commands and interpretation](../cheatsheets/bash.md#case-b421)

Original scenario · [crontab(5)](https://man7.org/linux/man-pages/man5/crontab.5.html) · [date(1)](https://man7.org/linux/man-pages/man1/date.1.html) · [Bash · quoting](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Scenarios ↑](#scenarios)

## B422

**Jenkins shows a green stage even though its sh step returned 8. Where do you look?**

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d inspect the Pipeline’s returnStatus setting, error-catching wrappers and promotion conditions. A shell error may be correctly reported to a caller that ignores it.

**Action**

The probe distinguishes a captured failure from a successful later command. In Jenkins, returnStatus can hand the value to Groovy instead of failing the step. I’d check which layer made the decision.

I’d explicitly reject unexpected return codes at the Pipeline boundary or restore default step failure handling.

**Result to verify**

I’d test status zero, eight and an unavailable command in a disposable agent and verify only the permitted case progresses.

**Rollback boundary**

If the change blocks valid exceptions, restore the prior wrapper with manual approval required for promotion.

**Follow-up — Would pipefail fix a Groovy decision?**

No. It only changes the status Bash computes for a pipeline.

**Prevent recurrence**

Test shared Pipeline logic with failing inputs and assert deployment never starts.

[Commands and interpretation](../cheatsheets/bash.md#case-b422)

Original scenario · [Jenkins sh](https://www.jenkins.io/doc/pipeline/steps/workflow-durable-task-step/) · [Jenkins Pipeline](https://www.jenkins.io/doc/book/pipeline/jenkinsfile/) · [Bash · exit status](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Scenarios ↑](#scenarios)

## B423

**An exported release value exists in one Actions step and disappears in the next. Why?**

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d identify whether the consumer runs in the same shell, a new step or a different job. I’d use a harmless marker for the test.

**Action**

The child exports to its descendants. It cannot alter its parent or an independent step. A missing cross-job output is a different boundary from a shell export.

For a nonsecret same-job value I’d use the runner’s environment file. For another job I’d declare and consume a job output or a verified artifact.

**Result to verify**

I’d compare the harmless marker in both steps and validate the actual artifact identity before deployment.

**Rollback boundary**

If the consumer sees a stale value, stop promotion and restore the previous explicit handoff. Reject missing IDs.

**Follow-up — Is a value written to GITHUB_ENV immediately available in the writing step?**

It affects subsequent steps. Use a local assignment for the current process.

**Prevent recurrence**

Document data lifetime and test a new runner without ambient state.

[Commands and interpretation](../cheatsheets/bash.md#case-b423)

Original scenario · [GitHub workflow commands](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands) · [Bash · export](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Scenarios ↑](#scenarios)

## B424

**A noninteractive Bash tool suddenly prints a banner before its JSON. Why is the banner there even with --norc?**

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d compare the clean and affected runner images and check for approved startup hooks without printing the environment or sourcing an unknown file.

**Action**

The synthetic hook shows noninteractive Bash can read BASH_ENV despite --norc. If the hook is absent I’d inspect wrappers and the actual program’s stream handling.

I’d remove the unintended hook from the controlled job environment. An unrecognized hook on a trusted runner warrants security review and isolation.

**Result to verify**

I’d assert a clean payload and review the effective runner initialization against its trusted baseline.

**Rollback boundary**

Use the last approved runner image if removing the hook breaks required initialization. Do not restore unexplained code.

**Follow-up — Why avoid reproducing this with the original hook?**

Startup files can execute arbitrary commands before the intended script starts.

**Prevent recurrence**

Build minimal runner environments and test exact stdout contracts.

[Commands and interpretation](../cheatsheets/bash.md#case-b424)

Original scenario · [Bash · BASH_ENV](https://man7.org/linux/man-pages/man1/bash.1.html) · [env(1)](https://man7.org/linux/man-pages/man1/env.1.html)

</details>

[Scenarios ↑](#scenarios)

## B425

**A remote deployment template contains the agent’s hostname. Which machine expanded it?**

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d compare the rendered template with the source, then separate local shell processing from anything the remote shell might do.

**Action**

An unquoted here-document delimiter permits local expansion. Quoting it preserves the placeholder for a later stage. If it was already replaced earlier I’d inspect the CI template engine.

I’d assign one renderer to each variable and pass only validated data through a documented interface. I’d review the generated target list before deployment.

**Result to verify**

I’d use distinct local and remote fixture names and verify the actual target receives only the intended values.

**Rollback boundary**

Stop the rollout if targets differ, restore the prior reviewed template and reconcile any hosts already changed.

**Follow-up — Is a quoted delimiter a complete remote security control?**

No. The remote interpreter still processes what it receives.

**Prevent recurrence**

Keep a golden rendered template for each supported execution path.

[Commands and interpretation](../cheatsheets/bash.md#case-b425)

Original scenario · [Bash · here documents](https://man7.org/linux/man-pages/man1/bash.1.html) · [SSH client](https://man.openbsd.org/ssh)

</details>

[Scenarios ↑](#scenarios)

## B426

**The compiler succeeded but the pipeline returned failure and the audit log is incomplete. What now?**

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d freeze promotion if logs are required and collect the individual pipeline statuses before another command replaces them.

**Action**

The synthetic sink consumed everything and then failed. I’d inspect the actual sink’s disk, permissions and service health. An interrupted reader could also produce a secondary upstream broken pipe.

I’d restore the approved logging destination and quarantine artifacts whose required evidence is incomplete.

**Result to verify**

I’d test both a sink failure and a producer failure and prove the gate distinguishes them.

**Rollback boundary**

If the replacement sink loses data, stop new runs and return to a validated destination before regenerating evidence.

**Follow-up — Why not use only the overall pipeline status?**

It cannot tell me which stages failed or whether several failures occurred.

**Prevent recurrence**

Collect pipeline statuses alongside log-delivery health and retention checks.

[Commands and interpretation](../cheatsheets/bash.md#case-b426)

Original scenario · [tee(1)](https://man7.org/linux/man-pages/man1/tee.1.html) · [Bash · pipefail](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Scenarios ↑](#scenarios)

## B427

**A log report lists one client twice with different request counts. Where would you start?**

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d establish the identity field, normalization and rotation window before changing the report.

**Action**

Uniq groups adjacent values only. If duplicates remain after sorting, I’d check invisible carriage returns, inconsistent formatting or overlapping input windows.

I’d normalize verified fields, group deterministically and build a replacement report from a bounded immutable sample.

**Result to verify**

I’d reconcile total accepted records against the sum of grouped counts and test nonadjacent duplicates.

**Rollback boundary**

If totals diverge, keep the previous report marked stale and inspect rejected rows before publishing a correction.

**Follow-up — Could two genuinely different clients still appear as one?**

Yes. A shared proxy address can collapse client identities.

**Prevent recurrence**

Include shuffled keys, malformed input and a rotated boundary in fixtures.

[Commands and interpretation](../cheatsheets/bash.md#case-b427)

Original scenario · [grep(1)](https://man7.org/linux/man-pages/man1/grep.1.html) · [sort(1)](https://man7.org/linux/man-pages/man1/sort.1.html) · [uniq(1)](https://man7.org/linux/man-pages/man1/uniq.1.html) · [awk(1p)](https://man7.org/linux/man-pages/man1/awk.1p.html) · [E5](../research/INTERVIEW-EXPERIENCES.md#e5)

</details>

[Scenarios ↑](#scenarios)

## B428

**A monthly job fails in August and September when it calculates the next date. Why?**

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d capture the sanitized month string and compare padded and unpadded values. I’d also check the clock and date parser.

**Action**

A leading zero can make an arithmetic constant octal. Digits eight and nine are invalid in that base. The explicit base fixes numeric conversion after validation. Month rollover is a separate calendar issue.

I’d validate the input, convert trusted digits as base ten and delegate date rollover to a tested calendar implementation.

**Result to verify**

I’d test all twelve months, year rollover and malformed input with expected destination names.

**Rollback boundary**

If calendar boundaries change unexpectedly, suspend date-based publication and retain the last verified partition.

**Follow-up — Why validate before specifying the base?**

A base prefix does not make an unrestricted arithmetic expression safe.

**Prevent recurrence**

Keep date formatting separate from arithmetic and never evaluate arbitrary external expressions.

[Commands and interpretation](../cheatsheets/bash.md#case-b428)

Original scenario · [Bash · shell arithmetic](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Scenarios ↑](#scenarios)

## B429

**A cleanup preview reports one invocation when no files matched. What default matters?**

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d prevent real deletion and confirm the exact utility, arguments and empty-input behavior using a harmless printf.

**Action**

GNU xargs normally runs the command once on empty input. The no-run-if-empty option avoids it. I’d also check for an empty record, which is different from an empty stream.

I’d choose a tested empty-input policy and a NUL-safe batched interface. The worker must refuse an invocation without validated targets.

**Result to verify**

I’d prove zero calls for an empty directory and correct arguments for spaced and unusual names using a fake worker.

**Rollback boundary**

If a platform lacks the expected flag, keep writes disabled and fall back to the verified find exec form.

**Follow-up — Does xargs -0 solve empty input alone?**

It changes record boundaries. GNU xargs still needs the appropriate no-run policy.

**Prevent recurrence**

Test the installed tool implementation and keep a no-operand guard in the worker.

[Commands and interpretation](../cheatsheets/bash.md#case-b429)

Original scenario · [xargs(1)](https://man7.org/linux/man-pages/man1/xargs.1.html) · [find(1)](https://man7.org/linux/man-pages/man1/find.1.html)

</details>

[Scenarios ↑](#scenarios)

## B430

**After one function returns, later job messages vanish from the CI console. How would you trace stdout?**

<details><summary>P2 · STAR answer and follow-up</summary>

**Situation and task**

I’d find the last visible step and compare the wrapper’s descriptor changes with a successful execution.

**Action**

The function’s exec redirection persists in its current shell. The later line goes to the file too. The probe’s surrounding subshell confines the change. If the file lacks both lines I’d inspect termination and runner capture.

I’d scope redirection to a group or function call and keep diagnostics on the approved destination.

**Result to verify**

I’d assert the exact console and file contents for a normal run and a forced failure.

**Rollback boundary**

Restore the previous logging wrapper if required evidence is missing or any private data appears in public output.

**Follow-up — Would redirecting only the function call behave the same way?**

An ordinary call-level redirection is scoped to that call. A persistent exec changes the current shell.

**Prevent recurrence**

Add stream-routing tests for every shared wrapper.

[Commands and interpretation](../cheatsheets/bash.md#case-b430)

Original scenario · [Bash · redirections](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Scenarios ↑](#scenarios)

## Tricky

- [P0 · B501 · Do `>out 2>&1` and `2>&1 >out` send errors to the same place?](#b501)
- [P0 · B502 · Why might a script stop after the first counter increment?](#b502)
- [P1 · B503 · Can a successful early match make a pipeline look unsuccessful?](#b503)
- [P1 · B504 · What is the difference between a missing variable and an empty one?](#b504)
- [P1 · B505 · Is the right side of a double-bracket equality test always literal?](#b505)
- [P0 · B506 · How many arguments reach each call when one value is empty?](#b506)
- [P0 · B507 · Why did bash -c lose the first argument?](#b507)
- [P0 · B508 · Does $10 refer to the tenth parameter?](#b508)
- [P0 · B509 · Which status survives a successful log line?](#b509)
- [P0 · B510 · Is an AND-OR command list equivalent to if and else?](#b510)
- [P1 · B511 · What status do you see inside a branch entered with a negated failure?](#b511)
- [P1 · B512 · With pipefail, which of two failures wins?](#b512)
- [P1 · B513 · Which substitution controls a multi-assignment command’s status?](#b513)
- [P0 · B514 · Does quoting command substitution preserve all trailing newlines?](#b514)
- [P1 · B515 · What is the difference between a negative offset and a default value?](#b515)
- [P1 · B516 · Why doesn’t a variable produce a dynamic brace range?](#b516)
- [P1 · B517 · Why can a parser lose an empty middle column?](#b517)
- [P1 · B518 · Does an array length tell you its highest index?](#b518)
- [P1 · B519 · How does a prefix attach to a quoted array expansion?](#b519)
- [P0 · B520 · Is a string containing false actually false in a Bash test?](#b520)
- [P1 · B521 · Why does 10 compare below 2?](#b521)
- [P2 · B522 · What happens to a captured regex group after another match?](#b522)
- [P2 · B523 · Will two different Bash processes necessarily print different dollar-dollar values?](#b523)
- [P1 · B524 · Why does a temporary assignment seem to print the old value?](#b524)
- [P0 · B525 · Can a loop that processes no records succeed?](#b525)
- [P1 · B526 · Can more than one case arm execute?](#b526)
- [P1 · B527 · Why can printf appear to invent an empty record?](#b527)
- [P2 · B528 · Can a command substitution return text even when its command fails?](#b528)
- [P1 · B529 · Why does the second options parse skip the first flag?](#b529)
- [P2 · B530 · Does an ERR trap run for every failed command even without errexit?](#b530)

## B501

**Do `>out 2>&1` and `2>&1 >out` send errors to the same place?**

<details><summary>P0 · Spoken answer and follow-up</summary>

No. Bash processes redirections left to right. In `cmd >out 2>&1` both streams use the file. In `cmd 2>&1 >out` stderr keeps stdout’s original destination. I picture the destinations at the moment each duplication occurs.

If CI errors appear in the console but the archived file has only normal output, I’d check this ordering before blaming the logging service.

**Follow-up — Does the first form guarantee message order?**

No. Buffering and concurrent writes can reorder visible messages.

Original on a reported topic · [Bash · redirections](https://man7.org/linux/man-pages/man1/bash.1.html) · [E2](../research/INTERVIEW-EXPERIENCES.md#e2)

</details>

[Tricky ↑](#tricky)

## B502

**Why might a script stop after the first counter increment?**

<details><summary>P0 · Spoken answer and follow-up</summary>

An arithmetic command succeeds when its expression evaluates to a nonzero value. A post-increment starting at zero changes the counter to one but evaluates to the old value, zero. That gives the command status one and can trigger errexit in an ordinary command position.

For a pure update I’d use an assignment with arithmetic expansion. That separates changing a value from testing whether it is nonzero.

**Follow-up — Is a pre-increment always safe?**

No. It also returns failure if the new value is zero.

Documentation-based · [Bash · errexit](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Tricky ↑](#tricky)

## B503

**Can a successful early match make a pipeline look unsuccessful?**

<details><summary>P1 · Spoken answer and follow-up</summary>

Yes. A consumer such as grep with quiet mode may finish immediately after a match. The producer may then write to a closed pipe and receive SIGPIPE. With pipefail that producer status can make the pipeline fail even though a match was found.

I’d inspect both stage statuses and decide whether the task needs the full stream validated. If it does, I’d choose a consumer that reads to the end.

**Follow-up — Should I append a blanket success fallback?**

No. It could hide a real input or processing failure.

Documentation-based · [grep(1)](https://man7.org/linux/man-pages/man1/grep.1.html) · [Bash · pipefail](https://man7.org/linux/man-pages/man1/bash.1.html) · [pipe(7)](https://man7.org/linux/man-pages/man7/pipe.7.html)

</details>

[Tricky ↑](#tricky)

## B504

**What is the difference between a missing variable and an empty one?**

<details><summary>P1 · Spoken answer and follow-up</summary>

A variable can be set to an empty string. In Bash, `${v-default}` uses the default only when v is unset. `${v:-default}` also treats an empty value as missing. I choose the behavior according to the input contract.

For an optional prefix an empty value may be intentional. For a deployment environment I’d reject an empty selection explicitly, especially if the alternative could affect production.

**Follow-up — Does nounset reject empty strings?**

No. A defined empty value is still set.

Documentation-based · [Bash · positional parameters](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Tricky ↑](#tricky)

## B505

**Is the right side of a double-bracket equality test always literal?**

<details><summary>P1 · Spoken answer and follow-up</summary>

No. With Bash double brackets and equality, an unquoted right-hand value can act as a pattern. Quoting the value requests a literal comparison. That distinction matters when a user-provided value contains a wildcard.

If I need an exact environment match I’d compare with a quoted expected value and validate allowed names separately. I’d use an intentional pattern only when the spec calls for it.

**Follow-up — Is the regex operator the same?**

No. Bash’s =~ operator uses an extended regular expression with different quoting behavior.

Documentation-based · [Bash · conditional expressions](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Tricky ↑](#tricky)

## B506

**How many arguments reach each call when one value is empty?**

```bash
count() { printf '%s\n' "$#"; }
set -- 'a b' '' c
count "$@"
count "$*"
count $@
```

<details><summary>P0 · Reveal output and reasoning</summary>

**Expected stdout**

```text
3
1
3
```

The first call preserves all three values. The second joins them into one string. The third also gives three arguments here, but they’re a, b and c. It split the first argument and lost the empty one. A count-only wrapper test could therefore pass while corrupting the actual data.

**Follow-up — How would you strengthen the test?**

Compare each value and its position, including empty arguments and glob characters.

Documentation-based · [Bash · positional parameters](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Tricky ↑](#tricky)

## B507

**Why did bash -c lose the first argument?**

```bash
bash -c 'printf "zero=%s one=%s count=%s\n" "$0" "$1" "$#"' prod api
```

<details><summary>P0 · Reveal output and reasoning</summary>

**Expected stdout**

```text
zero=prod one=api count=1
```

The first argument after the command string supplies the inner shell’s name. Only the remaining values become positional arguments beginning at one. I’d give that first slot a deliberate label and pass the environment and service as separate arguments. This comes up when wrapping commands with find or xargs.

**Follow-up — What if I insert a label before prod?**

The inner shell then sees prod as its first positional argument and api as its second.

Documentation-based · [Bash · $0](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Tricky ↑](#tricky)

## B508

**Does $10 refer to the tenth parameter?**

```bash
set -- a b c d e f g h i j
printf '%s %s\n' "$10" "${10}"
```

<details><summary>P0 · Reveal output and reasoning</summary>

**Expected stdout**

```text
a0 j
```

Without braces Bash takes the first positional parameter and appends a literal zero. Braces delimit a multidigit number. In a release script, reading the wrong field this way can pick the wrong target while all arguments appear populated. I’d replace long positional interfaces with named flags and validate the final target.

**Follow-up — Does the same ambiguity affect ${1}0?**

That spelling intentionally appends a literal zero to the first parameter.

Documentation-based · [Bash · positional parameters](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Tricky ↑](#tricky)

## B509

**Which status survives a successful log line?**

```bash
false
first=$?
printf 'logged\n'
printf 'saved=%s current=%s\n' "$first" "$?"
```

<details><summary>P0 · Reveal output and reasoning</summary>

**Expected stdout**

```text
logged
saved=1 current=0
```

The assignment captured the failure immediately. The later print completed successfully, so the current status became zero. I’d capture the status at the branch where the tool failed before calling a logger or running cleanup. This keeps diagnostics from changing the result the caller sees.

**Follow-up — Would checking after a successful assignment work?**

No. A plain assignment without a command substitution normally returns zero.

Documentation-based · [Bash · exit status](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Tricky ↑](#tricky)

## B510

**Is an AND-OR command list equivalent to if and else?**

```bash
true && { printf 'chosen\n'; false; } || printf 'fallback\n'
```

<details><summary>P0 · Reveal output and reasoning</summary>

**Expected stdout**

```text
chosen
fallback
```

Both branches print. The first condition succeeds, then the selected group finishes with failure. That failure enables the fallback. If the two branches deploy to different destinations, this shortcut can cause two actions. I’d use a real conditional and a separate error path for the chosen operation.

**Follow-up — When is the fallback useful?**

When it is deliberately meant to handle failure of either preceding operation.

Documentation-based · [Bash · exit status](https://man7.org/linux/man-pages/man1/bash.1.html) · [SC2015](https://www.shellcheck.net/wiki/SC2015)

</details>

[Tricky ↑](#tricky)

## B511

**What status do you see inside a branch entered with a negated failure?**

```bash
if ! bash -c 'exit 7'; then printf '%s\n' "$?"; fi
```

<details><summary>P1 · Reveal output and reasoning</summary>

**Expected stdout**

```text
0
```

The exclamation mark negates the status for the condition. Entering that branch means the negated result is successful, so the original seven is gone from the current status. To preserve error classes I’d use an ordinary if with a failure branch and capture the status as its first action.

**Follow-up — Can the negated form still be appropriate?**

Yes, if all I need is a boolean decision and no downstream handling depends on the original code.

Documentation-based · [Bash · exit status](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Tricky ↑](#tricky)

## B512

**With pipefail, which of two failures wins?**

```bash
set -o pipefail
(exit 7) | (exit 4) | true
printf 'rc=%s parts=%s\n' "$?" "${PIPESTATUS[*]}"
```

<details><summary>P1 · Reveal output and reasoning</summary>

**Expected stdout**

```text
rc=4 parts=7 4 0
```

Bash returns the status of the rightmost failing pipeline element with pipefail. That’s based on pipeline position, independent of completion time or severity. Both failures remain visible here because the expansions happen before printf runs. I’d preserve the stage vector alongside the aggregate code for diagnosis.

**Follow-up — What if I disable pipefail?**

The pipeline returns the last stage’s zero, although the individual stage results remain available immediately afterward.

Documentation-based · [Bash · pipefail](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Tricky ↑](#tricky)

## B513

**Which substitution controls a multi-assignment command’s status?**

```bash
a=$(exit 6) b=$(printf ok)
printf 'rc=%s b=%s\n' "$?" "$b"
```

<details><summary>P1 · Reveal output and reasoning</summary>

**Expected stdout**

```text
rc=0 b=ok
```

The assignment-only command takes the status of its last command substitution. The successful second lookup hides the first failure. I’d assign required values separately and verify each before combining them into a deployment request. Otherwise a missing registry or tenant may be silently replaced by a downstream default.

**Follow-up — Would swapping the assignments change the outcome?**

The failed substitution would be last, so the command would return six.

Documentation-based · [Bash · command substitution](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Tricky ↑](#tricky)

## B514

**Does quoting command substitution preserve all trailing newlines?**

```bash
v="$(printf 'a\nb\n\n')"
printf 'length=%s value=%q\n' "${#v}" "$v"
```

<details><summary>P0 · Reveal output and reasoning</summary>

**Expected stdout**

```text
length=3 value=$'a\nb'
```

Bash removes trailing newlines as part of command substitution. Quoting prevents later splitting and globbing, so the newline between a and b survives. I’d keep exact byte sequences in a file or a stream if the final terminator matters. A shell scalar is also unsuitable for arbitrary NUL-containing data.

**Follow-up — How does a here-string change the result?**

It supplies a newline of its own, which may differ from the original ending.

Documentation-based · [Bash · command substitution](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Tricky ↑](#tricky)

## B515

**What is the difference between a negative offset and a default value?**

```bash
v=release
printf '%s %s\n' "${v:-2}" "${v: -2}"
```

<details><summary>P1 · Reveal output and reasoning</summary>

**Expected stdout**

```text
release se
```

The first form uses a default only when the variable is unset or empty. The second has a space that separates the substring colon from the negative offset. It returns the final two characters. In a review I’d use a named variable or an explicit expression if the difference was easy to miss.

**Follow-up — Would a parenthesized offset also work?**

Yes. A parenthesized negative arithmetic expression disambiguates substring extraction.

Documentation-based · [Bash · parameter expansion](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Tricky ↑](#tricky)

## B516

**Why doesn’t a variable produce a dynamic brace range?**

```bash
n=3
printf '%s\n' {1..$n}
for ((i=1;i<=n;i++)); do printf '%d\n' "$i"; done
```

<details><summary>P1 · Reveal output and reasoning</summary>

**Expected stdout**

```text
{1..3}
1
2
3
```

Brace expansion runs before parameter expansion. Bash never sees a valid literal numeric range at the brace stage. A later expansion inserts three into the original text without repeating the earlier step. For a runtime retry count I’d validate the number and use a bounded arithmetic loop.

**Follow-up — Would you use eval to force another parse?**

No. A bounded arithmetic loop avoids evaluating generated shell source.

Documentation-based · [Bash · brace expansion](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Tricky ↑](#tricky)

## B517

**Why can a parser lose an empty middle column?**

```bash
IFS=: read -r a b c <<< 'a::c'
printf '[%s][%s][%s]\n' "$a" "$b" "$c"
IFS=' ' read -r a b c <<< 'a  c'
printf '[%s][%s][%s]\n' "$a" "$b" "$c"
```

<details><summary>P1 · Reveal output and reasoning</summary>

**Expected stdout**

```text
[a][][c]
[a][c][]
```

A non-whitespace delimiter such as a colon can preserve an empty interior field. Consecutive IFS whitespace is treated differently and collapses in the second example. For a fixed schema I’d test missing interior fields explicitly and use a format-aware parser when quoting or escaped separators are possible.

**Follow-up — Can you use the same approach on a general CSV file?**

No. The shell does not implement CSV quoting and embedded records.

Documentation-based · [Bash · IFS](https://man7.org/linux/man-pages/man1/bash.1.html) · [SC2162](https://www.shellcheck.net/wiki/SC2162)

</details>

[Tricky ↑](#tricky)

## B518

**Does an array length tell you its highest index?**

```bash
a=([2]=blue [9]=green)
printf 'size=%s last=%s keys=%s\n' "${#a[@]}" "${a[-1]}" "${!a[*]}"
```

<details><summary>P1 · Reveal output and reasoning</summary>

**Expected stdout**

```text
size=2 last=green keys=2 9
```

Bash indexed arrays can be sparse. The count is the number of assigned elements. Negative one refers to the last element relative to the highest assigned index. A numeric loop from zero to count minus one misses both entries here. I’d iterate over the actual indices when I need keys.

**Follow-up — How do you retain empty values?**

Expand the elements with quoted array-at syntax so each present element remains one argument.

Documentation-based · [Bash · associative](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Tricky ↑](#tricky)

## B519

**How does a prefix attach to a quoted array expansion?**

```bash
a=('red one' blue green)
printf '<%s>\n' pre"${a[@]}"post
```

<details><summary>P1 · Reveal output and reasoning</summary>

**Expected stdout**

```text
<prered one>
<blue>
<greenpost>
```

The prefix joins the first element and the suffix joins the last. The middle element is unchanged. Quoting protects boundaries, but it doesn’t apply a transformation to each value. To build a repeated flag per server I’d loop over the array and append one separate flag and value pair for every server.

**Follow-up — What would an array of one element do?**

Both the prefix and suffix would attach to that element.

Documentation-based · [Bash · associative](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Tricky ↑](#tricky)

## B520

**Is a string containing false actually false in a Bash test?**

```bash
flag=false
if [[ $flag ]]; then printf 'nonempty\n'; fi
if [[ $flag == true ]]; then printf 'enabled\n'; else printf 'disabled\n'; fi
```

<details><summary>P0 · Reveal output and reasoning</summary>

**Expected stdout**

```text
nonempty
disabled
```

A single string is tested for nonzero length. The letters in false make it a true string condition. I’d parse a release toggle against an explicit set of permitted values and reject everything else. Missing, invalid and disabled can have different operational consequences, particularly for a dry-run flag.

**Follow-up — What about the string zero?**

It is also nonempty. A numeric expression would use different rules.

Documentation-based · [Bash · conditional expressions](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Tricky ↑](#tricky)

## B521

**Why does 10 compare below 2?**

```bash
[[ 10 < 2 ]] && printf 'text\n'
(( 10 > 2 )) && printf 'number\n'
```

<details><summary>P1 · Reveal output and reasoning</summary>

**Expected stdout**

```text
text
number
```

The double-bracket comparison uses string ordering in the active locale, while the arithmetic command compares numeric values. With the C locale the first character one sorts before two. I’d validate the numeric format and units before comparing a disk threshold or build counter. A dotted version string requires a different comparison policy.

**Follow-up — Could I treat 1.10 as a Bash decimal?**

Bash arithmetic uses integers. Parse version components under the versioning rules.

Documentation-based · [Bash · conditional expressions](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Tricky ↑](#tricky)

## B522

**What happens to a captured regex group after another match?**

```bash
[[ api-27 =~ ^api-([0-9]+)$ ]]
saved=${BASH_REMATCH[1]}
[[ job-8 =~ ^job-([0-9]+)$ ]]
printf '%s %s\n' "$saved" "${BASH_REMATCH[1]}"
```

<details><summary>P2 · Reveal output and reasoning</summary>

**Expected stdout**

```text
27 8
```

The second successful match replaced the shared BASH_REMATCH contents. The saved scalar retained the first ID. I’d copy needed captures as soon as a match succeeds and before calling helpers that may perform their own match. This is particularly important when one function parses several identifiers for a deployment.

**Follow-up — Can I trust capture contents after a failed test?**

Check the match result and only use captures from a confirmed success.

Documentation-based · [Bash · regular expression](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Tricky ↑](#tricky)

## B523

**Will two different Bash processes necessarily print different dollar-dollar values?**

```bash
parent=$BASHPID
( [[ $$ == "$parent" ]] && echo same-dollar; [[ $BASHPID != "$parent" ]] && echo different-process )
```

<details><summary>P2 · Reveal output and reasoning</summary>

**Expected stdout**

```text
same-dollar
different-process
```

Inside this parenthesized subshell, double-dollar still expands to the invoking shell’s PID. BASHPID reports the process executing the subshell, which is different. I’d use the actual recorded child PID for job tracking. Neither value is a safe source of unique predictable filenames in a shared directory.

**Follow-up — Why prefer mktemp for a scratch path?**

It creates the resource atomically instead of trusting a guessable name.

Documentation-based · [Bash · BASHPID](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Tricky ↑](#tricky)

## B524

**Why does a temporary assignment seem to print the old value?**

```bash
x=outer
x=inner printf '%s\n' "$x"
x=inner bash -c 'printf "%s\n" "$x"'
printf '%s\n' "$x"
```

<details><summary>P1 · Reveal output and reasoning</summary>

**Expected stdout**

```text
outer
inner
outer
```

The original shell expands the first printf argument before applying the temporary assignment. In the second example the child shell expands the variable from its own environment. Afterward the caller still holds the old value. I’d decide which process should perform expansion before debugging the environment.

**Follow-up — What would double quotes around the child script change?**

The parent could expand the variable before the child starts.

Documentation-based · [Bash · command execution environment](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Tricky ↑](#tricky)

## B525

**Can a loop that processes no records succeed?**

```bash
while false; do printf 'never\n'; done
printf 'loop=%s\n' "$?"
```

<details><summary>P0 · Reveal output and reasoning</summary>

**Expected stdout**

```text
loop=0
```

A while loop returns zero if its body never runs. That doesn’t establish that an inventory was present or that a backup restored anything. I’d count actual completed items and compare them with the expected manifest. Zero records should be an explicit business decision rather than an accidental success.

**Follow-up — How does a loop that did execute report status?**

It generally returns the status of the last command executed in its body.

Documentation-based · [Bash · while](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Tricky ↑](#tricky)

## B526

**Can more than one case arm execute?**

```bash
case api in
  api) echo first ;&
  other) echo second ;;&
  a*) echo third ;;
esac
```

<details><summary>P1 · Reveal output and reasoning</summary>

**Expected stdout**

```text
first
second
third
```

The first terminator deliberately falls through to the next body without checking its pattern. The next terminator resumes pattern testing and a-star matches api. I’d use ordinary double-semicolon termination in a deployment selector unless multiple actions were explicitly intended. These alternate terminators are Bash-specific in this context.

**Follow-up — What if the first arm ended normally?**

Only first would print.

Documentation-based · [Bash · case](https://man7.org/linux/man-pages/man1/bash.1.html) · [Bash 5.2 on Debian](https://manpages.debian.org/bookworm/bash/bash.1.en.html)

</details>

[Tricky ↑](#tricky)

## B527

**Why can printf appear to invent an empty record?**

```bash
rows=()
printf '<%s>\n' "${rows[@]}"
printf 'count=%s\n' "${#rows[@]}"
```

<details><summary>P1 · Reveal output and reasoning</summary>

**Expected stdout**

```text
<>
count=0
```

The empty array contributed no arguments, but the format string was still supplied. Bash printf processes the format once and substitutes an empty string for a missing string argument. I’d check the array count or iterate over the actual elements before emitting records. Otherwise a blank input can turn into a phantom record downstream.

**Follow-up — Does one empty element look the same here?**

The first printed line looks identical. The array count distinguishes the cases.

Documentation-based · [Bash · printf](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Tricky ↑](#tricky)

## B528

**Can a command substitution return text even when its command fails?**

```bash
value=$(printf 'partial'; exit 9)
printf 'rc=%s text=%s\n' "$?" "$value"
```

<details><summary>P2 · Reveal output and reasoning</summary>

**Expected stdout**

```text
rc=9 text=partial
```

Standard output and status are independent. Bash stores the partial text even though the command failed. A check that only looks for a nonempty version or artifact path can accept incomplete work. I’d require a successful operation and a validated value before updating any deployment record.

**Follow-up — What if the substitution succeeded but printed nothing?**

Treat empty output according to the explicit contract. It may still be invalid.

Documentation-based · [Bash · command substitution](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Tricky ↑](#tricky)

## B529

**Why does the second options parse skip the first flag?**

```bash
parse() { while getopts a opt; do printf 'flag=%s\n' "$opt"; done; }
parse -a
parse -a
OPTIND=1
parse -a
```

<details><summary>P1 · Reveal output and reasoning</summary>

**Expected stdout**

```text
flag=a
flag=a
```

The parsing index persists across calls unless it is reset or localized. The first call consumes the flag, the second starts too late, and the third sees the flag after the reset. For reusable parsers I’d give each invocation its own local OPTIND initialized to one and test repeated calls in one shell.

**Follow-up — Does starting a brand-new Bash instance carry over that parsing index?**

A new shell invocation initializes its own option parsing state.

Documentation-based · [Bash · getopts](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Tricky ↑](#tricky)

## B530

**Does an ERR trap run for every failed command even without errexit?**

```bash
trap 'printf "error\n"' ERR
if false; then :; fi
false
printf 'done\n'
```

<details><summary>P2 · Reveal output and reasoning</summary>

**Expected stdout**

```text
error
done
```

The false used as the conditional test is excluded from ERR handling. The standalone false runs the handler. Since this clean shell has errexit disabled, it proceeds to the final print. I’d use the trap to supplement explicit checks and make the job’s final status deliberate instead of assuming logging forces failure.

**Follow-up — What changes with errtrace?**

It extends ERR inheritance into additional contexts. Conditional exclusions still apply.

Documentation-based · [Bash · trap](https://man7.org/linux/man-pages/man1/bash.1.html)

</details>

[Tricky ↑](#tricky)

## Labs

For every lab use synthetic data and disposable resources only. State the expected outcome before you test it. These exercises do not increase the question count.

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

## D · Count without guessing

A release log contains three newline characters and one final record without a newline. The last record includes a literal backslash. Under a UTF-8 locale, one line contains a multibyte character. Explain your intended record definition, then count records, bytes and characters without changing the input.

<details><summary>Check the reasoning</summary>

The newline count is three. The logical record count is four if the format permits an unterminated final record. Byte and character counts can differ. Preserve backslashes and verify malformed input separately. [Review the boundary case](#b410) · [Candidate theme E24](../research/INTERVIEW-EXPERIENCES.md#e24).

</details>

## E · Build a host report

You have ten minutes. A synthetic process sample has RSS in KiB. Report processes at or above 512 MiB. Return the PID and command name without exposing arguments. Explain how you would add CPU and memory readings in production.

```text
701 524287 worker-a
702 524288 worker-b
703 800000 batch processing
704 unknown monitor
```

**Pass** if the threshold includes 702 and 703, preserves the command with a space and accounts for the bad value on 704. Distinguish cumulative CPU figures from an interval measurement and explain why a sum of RSS can double count memory. [Model explanation](bash-concepts.md#b227) · [E22](../research/INTERVIEW-EXPERIENCES.md#e22) · [E26](../research/INTERVIEW-EXPERIENCES.md#e26).

## F · Prove a deployment gate blocks bad builds

Use synthetic commands in a private scratch directory. Model a compiler, a logger and a validation step. The only allowed mock deployment is a marker file in that directory.

| Compiler | Logger | Valid output | Marker |
| --- | --- | --- | --- |
| 0 | 0 | yes | yes |
| 7 | 0 | yes | no |
| 0 | 6 | yes | no |
| 0 | 0 | no | no |
| 7 | 6 | no | no |

**Pass** if your report preserves the failed stages, never creates the marker for the four failed cases and leaves the previous artifact unchanged. [Logger failure](#b426) · [Pipeline ordering](#b512).

## G · Review a teammate’s wrapper

A wrapper accepts an environment, a version and extra flags. It shifts the first two arguments, joins the rest into one variable, and expands it unquoted. Give yourself five minutes to explain the defect and propose a regression test without accessing any real deployment tool.

<details><summary>Try this counterexample</summary>

Use the three arguments `"a b"`, `""` and `"c"`. A broken wrapper can return the right argument count while changing all three positions. Then add a literal wildcard in a directory containing two fixtures. Compare exact positions in a fake worker. [Review the puzzle](#b506).

</details>

## H · Timed recovery interview

Take eight minutes. The caller reports export failure after a timeout. A second attempt returned success, and two files now refer to the same billing interval. Explain your decisions while you work. Midway through, assume the first request committed before its response was lost.

**Pass** if you contain further publication, preserve both attempts, establish which result is authoritative, reconcile consumer impact and name a verification step. State what you know and what remains uncertain. Use a hypothetical answer unless this is your own incident.

[Timeout case](#b416) · [Overlapping writers](#b404) · [Timed format E25](../research/INTERVIEW-EXPERIENCES.md#e25) · [Explain while working E27](../research/INTERVIEW-EXPERIENCES.md#e27).

[Home](../README.md) · [Concepts](../interview-questions/bash-concepts.md) · [Scenarios and tricky](../interview-questions/bash-scenarios-and-tricky.md) · [Debug](../cheatsheets/bash.md) · [Speaking guide](../SPEAKING.md)
