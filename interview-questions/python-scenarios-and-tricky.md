# Python for DevOps · 25 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/python.md) · [Concepts](python.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Local scripting, files, CI and safe command execution](#topic-1) · 16 questions · [Scenarios](#py401) / [Tricky questions](#py501)
- [2. APIs, retries, idempotency and concurrency](#topic-2) · 9 questions · [Scenarios](#py404) / [Tricky questions](#py504)

<a name="topic-1"></a>
## 1. Local scripting, files, CI and safe command execution

**Scenarios**

<a name="py401"></a>
### 1. A helper command hangs in CI. What next?

**Situation and task**

A deployment helper has no progress and the CI job remains running.

**Action**

Inspect whether it is waiting for interactive input, a dependency or output pipe handling. Check the exact child command, elapsed time and last safe status, then reproduce with a harmless synthetic child. Set explicit stdin policy, subprocess timeout and CI-level deadline, and handle partial progress before any authorized retry. Confirm grandchild cleanup where relevant.

**Result to verify**

Test success, nonzero exit, timeout and bounded output; verify no duplicate effect and no remaining intended worker.

**Rollback boundary**

Restore last working helper if changed; pause retries when an operation may already have succeeded.

**Follow-up — Does subprocess.run timeout always kill every descendant?**

No. Process-tree lifecycle may need platform-specific handling.

**Prevent recurrence**

Document helper contract, deadlines, process-tree handling and CI failure reporting.

[Commands and interpretation](../cheatsheets/python.md#case-py401)

*References:* P0 · Original scenario · [subprocess](https://docs.python.org/3/library/subprocess.html) · [timeout.1](https://man7.org/linux/man-pages/man1/timeout.1.html) · [errors](https://docs.python.org/3/tutorial/errors.html)

<a name="py402"></a>
### 2. Your script runs locally but fails to import a package in CI. How do you investigate?

**Situation and task**

CI reports ModuleNotFoundError after a change, while developer environment works.

**Action**

Check CI interpreter path/version and installation command, isolated environment, working directory and project imports. Compare declared packages and actual environment using intended interpreter; verify same locked or pinned dependencies and supported platform. Reproduce in an isolated matching environment instead of globally installing an unverified package.

**Result to verify**

Same interpreter imports the expected module and local test suite passes in matching CI.

**Rollback boundary**

Restore verified environment/image/dependency set if approved; do not alter system Python blindly.

**Follow-up — Can pip and python refer to different environments?**

Yes; invoke pip through the intended interpreter.

**Prevent recurrence**

Pin versions and install with python -m pip in intended environment; test fresh builds.

[Commands and interpretation](../cheatsheets/python.md#case-py402)

*References:* P0 · Original scenario · [modules](https://docs.python.org/3/tutorial/modules.html) · [venv](https://docs.python.org/3/library/venv.html) · [sys](https://docs.python.org/3/library/sys.html) · [repeatable installs](https://pip.pypa.io/en/stable/topics/repeatable-installs/)

<a name="py403"></a>
### 3. A log parser consumes all memory on large input. What do you change?

**Situation and task**

A report script loads multi-gigabyte logs and is OOM-killed.

**Action**

Inspect input size and current algorithm; identify read-all or unbounded list/dictionary accumulation. Stream lines, validate records and aggregate bounded categories, or use a controlled external storage plan for high-cardinality data. Reproduce with synthetic inputs and measure counts and memory before replacing approved workflow.

**Result to verify**

Correct counts for representative valid/malformed lines, acceptable memory, and explicit incomplete status when input fails.

**Rollback boundary**

Restore previous bounded known-good version if new parser loses records; preserve original logs.

**Follow-up — Does streaming alone guarantee constant memory?**

No; retained aggregation or records can still grow.

**Prevent recurrence**

Large-input fixtures, bounded examples, aggregation limits and workload limits.

[Commands and interpretation](../cheatsheets/python.md#case-py403)

*References:* P0 · Original scenario · [inputoutput](https://docs.python.org/3/tutorial/inputoutput.html) · [collections](https://docs.python.org/3/library/collections.html) · [profile](https://docs.python.org/3/library/profile.html) · [E109](../research/INTERVIEW-EXPERIENCES.md#e109)

<a name="py407"></a>
### 4. A Python-generated config file is sometimes empty after failure. What now?

**Situation and task**

The script opens target with write mode and crashes midway through generation.

**Action**

Restore from the approved last good configuration if compatible and preserve evidence. Refactor to build and validate desired content before replacement; use safe temporary file on the same filesystem, restrictive permissions and approved atomic replacement method where supported. Investigate concurrent writers separately.

**Result to verify**

Simulated generation failure leaves prior target untouched; successful replacement yields complete expected bytes.

**Rollback boundary**

Keep prior config until generated content passes validation; restore verified compatible version if consumers fail.

**Follow-up — Is os.replace enough for every crash-safety requirement?**

No. Durability and multi-writer coordination have separate requirements.

**Prevent recurrence**

Atomic update pattern, schema validation, permissions and concurrency tests.

[Commands and interpretation](../cheatsheets/python.md#case-py407)

*References:* P0 · Original scenario · [os](https://docs.python.org/3/library/os.html) · [tempfile](https://docs.python.org/3/library/tempfile.html) · [pathlib](https://docs.python.org/3/library/pathlib.html) · [errors](https://docs.python.org/3/tutorial/errors.html)

<a name="py409"></a>
### 5. A pipeline says success even though several commands failed. What next?

**Situation and task**

A helper script catches exceptions and returns zero despite partial failures.

**Action**

Inspect child return codes, caught exceptions, script's exit status and CI configuration. Separate expected failures from unexpected ones, return explicit nonzero for required operation failure, and report partial outcomes without sensitive logs. Test failure and success paths with harmless commands.

**Result to verify**

Nonzero fixture causes intended failure status; successful fixture reports verified success; partial failure clearly indicated.

**Rollback boundary**

Restore known reliable status handling; pause automated promotion if mandatory checks were bypassed.

**Follow-up — Does stderr text alone prove failed execution?**

No; inspect documented result semantics and return code.

**Prevent recurrence**

Exit contract tests and explicit check gates.

[Commands and interpretation](../cheatsheets/python.md#case-py409)

*References:* P0 · Original scenario · [subprocess](https://docs.python.org/3/library/subprocess.html) · [sys](https://docs.python.org/3/library/sys.html) · [errors](https://docs.python.org/3/tutorial/errors.html)

<a name="py410"></a>
### 6. Your script prints an API token in CI logs. What next?

**Situation and task**

A debugging statement logged credentials or sensitive headers.

**Action**

Treat as a security incident according to policy, stop further leaks through an approved change and inform authorized credential owners. Remove unnecessary raw headers, environment dumps and response bodies from logs. Coordinate token rotation/revocation and retention handling with owners; don't copy leaked value during investigation. Test with fake tokens.

**Result to verify**

Synthetic secret is not present in any intended output; credential owners verify remediation and approved access.

**Rollback boundary**

If redaction causes logging issues, retain privacy protection and use approved safer logging instead of restoring leakage.

**Follow-up — Does removing one log line undo exposure in existing retained logs?**

No. Prior copies and credential revocation require separate handling.

**Prevent recurrence**

Redaction tests, structured allowlisted logs and secret management.

[Commands and interpretation](../cheatsheets/python.md#case-py410)

*References:* P0 · Original scenario · [logging](https://docs.python.org/3/library/logging.html) · [os](https://docs.python.org/3/library/os.html) · [advanced](https://requests.readthedocs.io/en/latest/user/advanced/)

<a name="py411"></a>
### 7. A date comparison fails for logs from different regions. How do you fix it?

**Situation and task**

A reporting script mixes local naive timestamps with timezone-aware values.

**Action**

Inspect source timestamp format and timezone metadata, determine whether offsets are trustworthy and normalize aware timestamps to UTC before comparison. Reject ambiguous naive timestamps or apply a documented source timezone, rather than assuming UTC. Use monotonic elapsed time for local deadlines.

**Result to verify**

Synthetic offsets compare and convert correctly; ambiguous values reported explicitly.

**Rollback boundary**

Restore verified report logic if conversion changes historically correct ordering; preserve original source timestamps.

**Follow-up — Can you simply append Z to a local timestamp?**

No. That changes its interpreted meaning without converting the time.

**Prevent recurrence**

Timestamp contract, UTC reporting and timezone test fixtures.

[Commands and interpretation](../cheatsheets/python.md#case-py411)

*References:* P0 · Original scenario · [datetime](https://docs.python.org/3/library/datetime.html) · [time](https://docs.python.org/3/library/time.html)

<a name="py412"></a>
### 8. A shell command receives a suspicious filename from user input. What do you do?

**Situation and task**

A script passes a user-supplied string to an executable; it begins with an option prefix.

**Action**

Do not execute unvalidated input. Define allowable file paths, resolve and restrict to an approved root where appropriate, validate argument shape and use a trusted executable with list arguments. Use option termination only if executable explicitly supports it. Check symlinks and races for sensitive paths; prefer native library operations when suitable.

**Result to verify**

Synthetic option-like and out-of-scope paths rejected; valid path processed safely under fixed command contract.

**Rollback boundary**

Stop unsafe invocation and inspect whether any unauthorized operation occurred; preserve evidence and correct the input validation before retry.

**Follow-up — Does shell=False neutralize an option beginning with -?**

No. The target executable may interpret it as an option.

**Prevent recurrence**

Input allowlists, no shell string building, least privilege and negative tests.

[Commands and interpretation](../cheatsheets/python.md#case-py412)

*References:* P0 · Original scenario · [subprocess](https://docs.python.org/3/library/subprocess.html) · [argparse](https://docs.python.org/3/library/argparse.html) · [pathlib](https://docs.python.org/3/library/pathlib.html) · [errors](https://docs.python.org/3/tutorial/errors.html)

**Tricky questions**

<a name="py501"></a>
### 9. Does shell=False make every argument safe?

**Interview answer**

No. It avoids normal shell parsing when an argument list is passed, but the target executable can still interpret an input as an option, path or special value. I validate the executable and its argument contract, restrict authorized paths and use native APIs where practical. On Windows, batch-file behavior can also involve shell interpretation.

**Follow-up — Does -- work for every executable?**

No. It is an application-specific option convention.

*References:* P1 · Documentation-based · [subprocess](https://docs.python.org/3/library/subprocess.html) · [argparse](https://docs.python.org/3/library/argparse.html) · [pathlib](https://docs.python.org/3/library/pathlib.html)

<a name="py502"></a>
### 10. Does a subprocess timeout stop the whole process tree?

**Interview answer**

No. subprocess.run handles its immediate child according to its timeout behavior, but descendants can remain depending on how the process was launched and OS semantics. I design explicit process ownership, cleanup and CI deadlines with platform-aware handling. I test harmless fixtures rather than assuming all grandchildren disappear.

**Follow-up — Does killing a child undo a remote operation it started?**

No. External effects require reconciliation.

*References:* P1 · Documentation-based · [subprocess](https://docs.python.org/3/library/subprocess.html) · [timeout.1](https://man7.org/linux/man-pages/man1/timeout.1.html)

<a name="py503"></a>
### 11. Is check=True enough to guarantee a command performed the desired action?

**Interview answer**

No. It converts nonzero child exit into an exception; a command may exit zero while skipping an action, writing partial valid-looking output, or encountering a business-level failure. I verify expected output and resulting state according to documented contract.

**Follow-up — Should every nonzero code be treated as generic failure?**

Interpret the command-specific status; some tools use different status meanings.

*References:* P1 · Documentation-based · [subprocess](https://docs.python.org/3/library/subprocess.html) · [errors](https://docs.python.org/3/tutorial/errors.html)

<a name="py507"></a>
### 12. Can you de-duplicate a deployment inventory with a set and preserve rollout order?

**Interview answer**

No. Removing duplicate host IDs through a set eliminates ordering guarantees for that workflow. A rollout may deliberately use an ordered list or batch plan, so I use stable deduplication and validate exact target scope. An unexpected duplicate could also indicate a faulty inventory source rather than something to silently discard.

**Follow-up — What should be reviewed before execution?**

Expected unique hosts and intended order or batches against approved scope.

*References:* P1 · Documentation-based · [stdtypes](https://docs.python.org/3/library/stdtypes.html) · [datastructures](https://docs.python.org/3/tutorial/datastructures.html)

<a name="py508"></a>
### 13. Does assigning one deployment config variable to another make an independent copy?

**Interview answer**

No. Assignment can create another reference to the same dictionary. If a test changes a value in one reference, another environment config may be unintentionally altered. I construct separate reviewed configurations and check the rendered differences before execution. This matters particularly for nested mutable fields and when generating several environment-specific manifests.

**Follow-up — What about nested values after a shallow copy?**

They may still be shared; explicitly construct or copy nested data when needed.

*References:* P1 · Documentation-based · [stdtypes](https://docs.python.org/3/library/stdtypes.html) · [datastructures](https://docs.python.org/3/tutorial/datastructures.html)

<a name="py509"></a>
### 14. Does yaml.safe_load validate every field and reject all risky input?

**Interview answer**

No. Safe loading restricts object construction for ordinary YAML, but valid data may contain unacceptable names, oversized structures or dangerous application settings. I impose relevant size limits and validate schema, required fields, values and authorization separately.

**Follow-up — Should I use unrestricted loading for ordinary YAML?**

No.

*References:* P1 · Documentation-based · [PyYAMLDocumentation](https://pyyaml.org/wiki/PyYAMLDocumentation) · [errors](https://docs.python.org/3/tutorial/errors.html)

<a name="py510"></a>
### 15. Does an exception handler mean the script recovered successfully?

**Interview answer**

No. Catching an exception can log or classify a failure, but the intended state may still be incomplete. I recover only if I know the outcome and a supported action is possible; otherwise propagate or return a clear nonzero status. A broad catch followed by success masks problems.

**Follow-up — Is finally intended for returning success?**

No; use it for cleanup, and avoid accidentally suppressing prior exceptions.

*References:* P1 · Documentation-based · [errors](https://docs.python.org/3/tutorial/errors.html) · [sys](https://docs.python.org/3/library/sys.html)

<a name="py511"></a>
### 16. Does a virtual environment prevent Python from reading system files?

**Interview answer**

No. It isolates installed Python dependencies and interpreter context, not operating-system permissions, file access or networking. I still run with minimal permissions, approved inputs and explicit credential handling.

**Follow-up — Can two virtual environments use the same Python version with different packages?**

Yes; that is a primary use case.

*References:* P1 · Documentation-based · [venv](https://docs.python.org/3/library/venv.html) · [os](https://docs.python.org/3/library/os.html)

<a name="topic-2"></a>
## 2. APIs, retries, idempotency and concurrency

**Scenarios**

<a name="py404"></a>
### 17. An inventory script reports fewer resources than expected. What do you check?

**Situation and task**

A read-only API inventory misses resources, despite successful first response.

**Action**

Verify account/Region and filters, endpoint contract and permissions. Inspect pagination token and page count; do not assume a successful first page is complete. Detect repeated tokens and partial failures, record scope and total verified count. Mock pagination before an authorized real query.

**Result to verify**

All expected synthetic pages processed including empty-with-token; real authorized inventory reconciled independently.

**Rollback boundary**

Restore previous verified inventory logic if new filters hide records; mark incomplete exports rather than overwriting known complete records.

**Follow-up — Should an empty page always end pagination?**

No; continue if contract supplies valid continuation token.

**Prevent recurrence**

Paginator tests, account/Region scope and explicit completeness flags.

[Commands and interpretation](../cheatsheets/python.md#case-py404)

*References:* P0 · Original scenario · [paginators](https://boto3.amazonaws.com/v1/documentation/api/latest/guide/paginators.html) · [quickstart](https://requests.readthedocs.io/en/latest/user/quickstart/) · [json](https://docs.python.org/3/library/json.html) · [E110](../research/INTERVIEW-EXPERIENCES.md#e110)

<a name="py405"></a>
### 18. An API write times out. Should your script retry?

**Situation and task**

The remote operation may have succeeded and its response was lost.

**Action**

Capture sanitized operation identity and determine whether the API supports status lookup or idempotency keys. Read current state through authorized interface and check desired effect. Retry only if the operation's contract and verified state permit it; otherwise stop and escalate. Do not create duplicates or replay irreversible actions.

**Result to verify**

Authoritative resulting state contains exactly the intended effect; operation status and retry decision recorded.

**Rollback boundary**

If an approved retry produces conflict or unexpected effects, stop further retries and coordinate reconciliation with owner.

**Follow-up — Does timeout mean server didn't process the request?**

No. Request delivery and response delivery are separate.

**Prevent recurrence**

Idempotency key/status tests, clear unknown-result handling and bounded retries.

[Commands and interpretation](../cheatsheets/python.md#case-py405)

*References:* P0 · Original scenario · [rfc9110](https://www.rfc-editor.org/rfc/rfc9110.html) · [quickstart](https://requests.readthedocs.io/en/latest/user/quickstart/) · [urllib3.util](https://urllib3.readthedocs.io/en/stable/reference/urllib3.util.html)

<a name="py406"></a>
### 19. A script hits rate limits while checking many hosts. What do you change?

**Situation and task**

A thread pool generates bursts of API requests and repeatedly receives throttling responses.

**Action**

Check service quota, response code and retry headers; review concurrency and retry amplification. Limit workers, respect documented Retry-After and use bounded backoff/jitter for safe transient retries. Keep an overall deadline and report unverified items explicitly. Validate behavior against mocked responses before approved workload.

**Result to verify**

Throttled responses decline, completed checks remain correct and elapsed time meets agreed limits.

**Rollback boundary**

Undo new worker/retry config if throttling worsens; stop repeated requests until policy allows.

**Follow-up — Does adding more threads always increase useful throughput?**

No; service quotas and retries can reduce real throughput.

**Prevent recurrence**

Concurrency caps, retry budget, mocked 429 cases and monitoring.

[Commands and interpretation](../cheatsheets/python.md#case-py406)

*References:* P0 · Original scenario · [urllib3.util](https://urllib3.readthedocs.io/en/stable/reference/urllib3.util.html) · [advanced](https://requests.readthedocs.io/en/latest/user/advanced/) · [concurrent.futures](https://docs.python.org/3/library/concurrent.futures.html) · [rfc9110](https://www.rfc-editor.org/rfc/rfc9110.html)

<a name="py408"></a>
### 20. The same automation succeeds twice but creates duplicates. How do you improve it?

**Situation and task**

A configuration or remote provisioning script appends or creates duplicate records on repeat runs.

**Action**

Identify intended state and unique key, compare prior and actual results, and inspect partial-progress behavior and concurrent writers. Change logic to reconcile current versus desired state rather than blindly append; use documented conditional or dedup mechanisms when supported. Test repeated execution with mocked state.

**Result to verify**

Two identical authorized runs yield the same intended final state; partial-failure and concurrent assumptions tested.

**Rollback boundary**

Stop repeat execution and coordinate cleanup of duplicate state under approved plan; do not delete automatically.

**Follow-up — Does a set solve duplicate remote writes?**

No; local uniqueness cannot enforce remote atomicity or deduplication.

**Prevent recurrence**

Stable resource IDs, idempotency tests, dry-run preview and audit logs.

[Commands and interpretation](../cheatsheets/python.md#case-py408)

*References:* P0 · Original scenario · [rfc9110](https://www.rfc-editor.org/rfc/rfc9110.html) · [os](https://docs.python.org/3/library/os.html) · [unittest](https://docs.python.org/3/library/unittest.html) · [E111](../research/INTERVIEW-EXPERIENCES.md#e111)

**Tricky questions**

<a name="py504"></a>
### 21. Does response.json() mean the HTTP request succeeded?

**Interview answer**

No. A server can return valid JSON for an error response. I check status with raise_for_status or explicit expected status handling, handle parsing errors, and validate expected fields and meaning. Success also depends on the operation contract, not just status and syntax.

**Follow-up — Can a 204 response have no JSON body?**

Yes; handle empty responses according to endpoint semantics.

*References:* P1 · Documentation-based · [quickstart](https://requests.readthedocs.io/en/latest/user/quickstart/) · [json](https://docs.python.org/3/library/json.html)

<a name="py505"></a>
### 22. Does requests timeout=10 guarantee the entire request stops after ten seconds?

**Interview answer**

No. The timeout settings control connection and read waits, not an absolute wall-clock deadline for all transfer, retries and other work. A server that continually sends data may take longer. I use per-operation limits and separate end-to-end deadline logic where required.

**Follow-up — Should a timeout be omitted when a job has its own deadline?**

No. Explicit appropriate request timeouts improve control and diagnosis.

*References:* P1 · Documentation-based · [quickstart](https://requests.readthedocs.io/en/latest/user/quickstart/) · [advanced](https://requests.readthedocs.io/en/latest/user/advanced/)

<a name="py506"></a>
### 23. Can a retry policy safely retry every HTTP request?

**Interview answer**

No. Read and write operations differ, and even a method described as idempotent can have service-specific effects and constraints. A write may succeed before its response is lost. I follow the operation contract, respect throttling, bound retries and reconcile unknown state before retrying risky operations.

**Follow-up — Does a 500 always make retry safe?**

No. Failure status alone does not establish whether side effects occurred.

*References:* P1 · Documentation-based · [rfc9110](https://www.rfc-editor.org/rfc/rfc9110.html) · [urllib3.util](https://urllib3.readthedocs.io/en/stable/reference/urllib3.util.html)

<a name="py512"></a>
### 24. Does a future timeout terminate a worker immediately?

**Interview answer**

No. Waiting with Future.result(timeout=...) can raise TimeoutError, but a running thread or task may keep working. Cancellation usually only succeeds if work has not started, depending on executor and task. I set actual per-operation timeouts and design cooperative cancellation when necessary.

**Follow-up — Can cancelling pending futures stop all completed side effects?**

No.

*References:* P1 · Documentation-based · [concurrent.futures](https://docs.python.org/3/library/concurrent.futures.html) · [threading](https://docs.python.org/3/library/threading.html)

<a name="py513"></a>
### 25. Do mocks mean a script is safe to run against production?

**Interview answer**

No. Mocks validate behavior against assumptions and can miss actual API contracts, permissions and connectivity. I supplement unit tests with approved isolated integration checks and review the intended production operation, dry-run behavior and rollback. Passing tests is not authorization to change production.

**Follow-up — When should test mocks cover failures?**

Include timeouts, malformed responses, missing fields, throttling, duplicate attempts and other expected error paths.

*References:* P1 · Documentation-based · [unittest.mock](https://docs.python.org/3/library/unittest.mock.html) · [unittest](https://docs.python.org/3/library/unittest.html)

## Labs

Run `python3 tools/check_python_automation_fixtures.py`. Standard library only; no network, package installation, AWS calls or production files.

### Lab 1 — Parse logs and validate CLI/configuration
Read synthetic logs incrementally, count INFO/ERROR lines, track malformed records and validate port values from JSON and CLI.
**Acceptance criteria** Correct counts, malformed record count, valid integer port, invalid JSON/types/range rejected and CLI integer parsed. Tests test_log, test_config, test_cli.

### Lab 2 — Safe child-process behavior
Use a harmless Python child to verify output, explicit nonzero exit and timeout handling.
**Acceptance criteria** Success outputs hello, failure raises with code 7, sleeping child times out. Tests test_child_success, test_child_failure, test_child_timeout. No grandchild tree cleanup tested.

### Lab 3 — Pagination and partial outcomes
Simulate three pages including empty-with-token; test repeated continuation token and timeout after earlier success.
**Acceptance criteria** Expected list a,b, correct calls, repeated token rejected, and partial failure raised instead of silently reporting complete inventory. Tests test_pagination, test_repeated_token, test_partial_failure.

### Lab 4 — Repeat-safe desired state and local file replacement
Run an identical desired-state update twice and preserve original synthetic configuration when validation fails. Then perform successful replacement in a temporary directory.
**Acceptance criteria** First operation changes state, second is no-op; invalid config leaves known-good file unchanged, valid config replaces it. Tests test_idempotent and test_atomic_local. No remote atomicity, durability or concurrency guarantee.

### Lab 5 — Normalize event timestamps
Convert 10:00 with +05:30 time offset to UTC.
**Acceptance criteria** 04:30 UTC on the same date; test_utc passes.

[Home](../README.md) · [Concepts](python.md) · [Scenarios and tricky](python-scenarios-and-tricky.md) · [Debug](../cheatsheets/python.md)
