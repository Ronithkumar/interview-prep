# Python for DevOps · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/python.md) · [Scenarios](../interview-questions/python-scenarios-and-tricky.md) · [Safety guide](README.md)

All runnable examples use synthetic data, Python standard library and harmless child processes or a temporary local directory. Never run arbitrary filenames, untrusted executables, unsafe shell interpolation, real API writes or broad environment dumps. Restrict credentials and private log data, prefer approved read-only scopes, verify side effects before retries and honor change control. Third-party library behavior documented only; no package installation or AWS requests performed.

## Find the symptom

- [A helper command hangs in CI. What next?](#case-py401)
- [Your script runs locally but fails to import a package in CI. How do you investigate?](#case-py402)
- [A log parser consumes all memory on large input. What do you change?](#case-py403)
- [An inventory script reports fewer resources than expected. What do you check?](#case-py404)
- [An API write times out. Should your script retry?](#case-py405)
- [A script hits rate limits while checking many hosts. What do you change?](#case-py406)
- [A Python-generated config file is sometimes empty after failure. What now?](#case-py407)
- [The same automation succeeds twice but creates duplicates. How do you improve it?](#case-py408)
- [A pipeline says success even though several commands failed. What next?](#case-py409)
- [Your script prints an API token in CI logs. What next?](#case-py410)
- [A date comparison fails for logs from different regions. How do you fix it?](#case-py411)
- [A shell command receives a suspicious filename from user input. What do you do?](#case-py412)

## Case PY401

[PY401 · A helper command hangs in CI. What next?](../interview-questions/python-scenarios-and-tricky.md#py401)

**Scope** — A deployment helper has no progress and the CI job remains running.

**R/P · Evidence and commands** —

```bash
python3 -c 'import subprocess,sys; r=subprocess.run([sys.executable,"-c","print(123)"],stdin=subprocess.DEVNULL,timeout=2,capture_output=True,text=True,check=True); print(r.stdout.strip())'
```

**Interpret** — Harmless child prints 123; use local fixtures for actual timeout and nonzero tests.

**Mitigate · C** — Inspect whether it is waiting for interactive input, a dependency or output pipe handling. Check the exact child command, elapsed time and last safe status, then reproduce with a harmless synthetic child. Set explicit stdin policy, subprocess timeout and CI-level deadline, and handle partial progress before any authorized retry. Confirm grandchild cleanup where relevant.

**Rollback** — Restore last working helper if changed; pause retries when an operation may already have succeeded.

**Verify** — Test success, nonzero exit, timeout and bounded output; verify no duplicate effect and no remaining intended worker.

**Prevent** — Document helper contract, deadlines, process-tree handling and CI failure reporting.

[subprocess](https://docs.python.org/3/library/subprocess.html) · [timeout.1](https://man7.org/linux/man-pages/man1/timeout.1.html) · [errors](https://docs.python.org/3/tutorial/errors.html)

## Case PY402

[PY402 · Your script runs locally but fails to import a package in CI. How do you investigate?](../interview-questions/python-scenarios-and-tricky.md#py402)

**Scope** — CI reports ModuleNotFoundError after a change, while developer environment works.

**R/P · Evidence and commands** —

```bash
python3 -c 'import sys,os; print(sys.executable); print(sys.version.split()[0]); print(os.getcwd())'
```

**Interpret** — Read-only local identity checks; actual CI environment must be inspected separately.

**Mitigate · C** — Check CI interpreter path/version and installation command, isolated environment, working directory and project imports. Compare declared packages and actual environment using intended interpreter; verify same locked or pinned dependencies and supported platform. Reproduce in an isolated matching environment instead of globally installing an unverified package.

**Rollback** — Restore verified environment/image/dependency set if approved; do not alter system Python blindly.

**Verify** — Same interpreter imports the expected module and local test suite passes in matching CI.

**Prevent** — Pin versions and install with python -m pip in intended environment; test fresh builds.

[modules](https://docs.python.org/3/tutorial/modules.html) · [venv](https://docs.python.org/3/library/venv.html) · [sys](https://docs.python.org/3/library/sys.html) · [repeatable installs](https://pip.pypa.io/en/stable/topics/repeatable-installs/)

## Case PY403

[PY403 · A log parser consumes all memory on large input. What do you change?](../interview-questions/python-scenarios-and-tricky.md#py403)

**Scope** — A report script loads multi-gigabyte logs and is OOM-killed.

**R/P · Evidence and commands** —

```bash
python3 -c 'from collections import Counter; print(Counter(line.split()[0] for line in ["ERROR failed","INFO ok","ERROR slow"]))'
```

**Interpret** — Expected Counter with ERROR=2 and INFO=1, synthetic only.

**Mitigate · C** — Inspect input size and current algorithm; identify read-all or unbounded list/dictionary accumulation. Stream lines, validate records and aggregate bounded categories, or use a controlled external storage plan for high-cardinality data. Reproduce with synthetic inputs and measure counts and memory before replacing approved workflow.

**Rollback** — Restore previous bounded known-good version if new parser loses records; preserve original logs.

**Verify** — Correct counts for representative valid/malformed lines, acceptable memory, and explicit incomplete status when input fails.

**Prevent** — Large-input fixtures, bounded examples, aggregation limits and workload limits.

[inputoutput](https://docs.python.org/3/tutorial/inputoutput.html) · [collections](https://docs.python.org/3/library/collections.html) · [profile](https://docs.python.org/3/library/profile.html)

## Case PY404

[PY404 · An inventory script reports fewer resources than expected. What do you check?](../interview-questions/python-scenarios-and-tricky.md#py404)

**Scope** — A read-only API inventory misses resources, despite successful first response.

**R/P · Evidence and commands** —

```bash
python3 -c 'pages=[{"items":["a"],"next":"t"},{"items":[],"next":"u"},{"items":["b"]}]; print([v for p in pages for v in p["items"]])'
```

**Interpret** — Expected ['a','b']; this is synthetic page iteration, not an AWS call.

**Mitigate · C** — Verify account/Region and filters, endpoint contract and permissions. Inspect pagination token and page count; do not assume a successful first page is complete. Detect repeated tokens and partial failures, record scope and total verified count. Mock pagination before an authorized real query.

**Rollback** — Restore previous verified inventory logic if new filters hide records; mark incomplete exports rather than overwriting known complete records.

**Verify** — All expected synthetic pages processed including empty-with-token; real authorized inventory reconciled independently.

**Prevent** — Paginator tests, account/Region scope and explicit completeness flags.

[paginators](https://boto3.amazonaws.com/v1/documentation/api/latest/guide/paginators.html) · [quickstart](https://requests.readthedocs.io/en/latest/user/quickstart/) · [json](https://docs.python.org/3/library/json.html)

## Case PY405

[PY405 · An API write times out. Should your script retry?](../interview-questions/python-scenarios-and-tricky.md#py405)

**Scope** — The remote operation may have succeeded and its response was lost.

**R/P · Evidence and commands** —

```bash
python3 -c 'state={"op-1":"applied"}; print("reconcile, do not duplicate" if state.get("op-1")=="applied" else "unknown")'
```

**Interpret** — Synthetic remote-status example only; no external writes.

**Mitigate · C** — Capture sanitized operation identity and determine whether the API supports status lookup or idempotency keys. Read current state through authorized interface and check desired effect. Retry only if the operation's contract and verified state permit it; otherwise stop and escalate. Do not create duplicates or replay irreversible actions.

**Rollback** — If an approved retry produces conflict or unexpected effects, stop further retries and coordinate reconciliation with owner.

**Verify** — Authoritative resulting state contains exactly the intended effect; operation status and retry decision recorded.

**Prevent** — Idempotency key/status tests, clear unknown-result handling and bounded retries.

[rfc9110](https://www.rfc-editor.org/rfc/rfc9110.html) · [quickstart](https://requests.readthedocs.io/en/latest/user/quickstart/) · [urllib3.util](https://urllib3.readthedocs.io/en/stable/reference/urllib3.util.html)

## Case PY406

[PY406 · A script hits rate limits while checking many hosts. What do you change?](../interview-questions/python-scenarios-and-tricky.md#py406)

**Scope** — A thread pool generates bursts of API requests and repeatedly receives throttling responses.

**R/P · Evidence and commands** —

```bash
python3 -c 'print("planned waits (seconds):",[min(2**i,8) for i in range(4)])'
```

**Interpret** — Illustrative backoff 1,2,4,8; real policy should respect headers/jitter/deadline.

**Mitigate · C** — Check service quota, response code and retry headers; review concurrency and retry amplification. Limit workers, respect documented Retry-After and use bounded backoff/jitter for safe transient retries. Keep an overall deadline and report unverified items explicitly. Validate behavior against mocked responses before approved workload.

**Rollback** — Undo new worker/retry config if throttling worsens; stop repeated requests until policy allows.

**Verify** — Throttled responses decline, completed checks remain correct and elapsed time meets agreed limits.

**Prevent** — Concurrency caps, retry budget, mocked 429 cases and monitoring.

[urllib3.util](https://urllib3.readthedocs.io/en/stable/reference/urllib3.util.html) · [advanced](https://requests.readthedocs.io/en/latest/user/advanced/) · [concurrent.futures](https://docs.python.org/3/library/concurrent.futures.html) · [rfc9110](https://www.rfc-editor.org/rfc/rfc9110.html)

## Case PY407

[PY407 · A Python-generated config file is sometimes empty after failure. What now?](../interview-questions/python-scenarios-and-tricky.md#py407)

**Scope** — The script opens target with write mode and crashes midway through generation.

**R/P · Evidence and commands** —

```bash
python3 - <<'PY'
import tempfile, os
from pathlib import Path
with tempfile.TemporaryDirectory() as d:
    target=Path(d)/"config.txt"
    pending=Path(d)/"pending.txt"
    target.write_text("old",encoding="utf-8")
    pending.write_text("new",encoding="utf-8")
    os.replace(pending,target)
    print(target.read_text(encoding="utf-8"))
PY
```

**Interpret** — Harmless temp directory fixture prints new; no production path changed.

**Mitigate · C** — Restore from the approved last good configuration if compatible and preserve evidence. Refactor to build and validate desired content before replacement; use safe temporary file on the same filesystem, restrictive permissions and approved atomic replacement method where supported. Investigate concurrent writers separately.

**Rollback** — Keep prior config until generated content passes validation; restore verified compatible version if consumers fail.

**Verify** — Simulated generation failure leaves prior target untouched; successful replacement yields complete expected bytes.

**Prevent** — Atomic update pattern, schema validation, permissions and concurrency tests.

[os](https://docs.python.org/3/library/os.html) · [tempfile](https://docs.python.org/3/library/tempfile.html) · [pathlib](https://docs.python.org/3/library/pathlib.html) · [errors](https://docs.python.org/3/tutorial/errors.html)

## Case PY408

[PY408 · The same automation succeeds twice but creates duplicates. How do you improve it?](../interview-questions/python-scenarios-and-tricky.md#py408)

**Scope** — A configuration or remote provisioning script appends or creates duplicate records on repeat runs.

**R/P · Evidence and commands** —

```bash
python3 -c 's={}; s["svc"]="enabled"; s["svc"]="enabled"; print(s)'
```

**Interpret** — Local dict assignment demonstration, not a guarantee of remote idempotency.

**Mitigate · C** — Identify intended state and unique key, compare prior and actual results, and inspect partial-progress behavior and concurrent writers. Change logic to reconcile current versus desired state rather than blindly append; use documented conditional or dedup mechanisms when supported. Test repeated execution with mocked state.

**Rollback** — Stop repeat execution and coordinate cleanup of duplicate state under approved plan; do not delete automatically.

**Verify** — Two identical authorized runs yield the same intended final state; partial-failure and concurrent assumptions tested.

**Prevent** — Stable resource IDs, idempotency tests, dry-run preview and audit logs.

[rfc9110](https://www.rfc-editor.org/rfc/rfc9110.html) · [os](https://docs.python.org/3/library/os.html) · [unittest](https://docs.python.org/3/library/unittest.html)

## Case PY409

[PY409 · A pipeline says success even though several commands failed. What next?](../interview-questions/python-scenarios-and-tricky.md#py409)

**Scope** — A helper script catches exceptions and returns zero despite partial failures.

**R/P · Evidence and commands** —

```bash
python3 -c 'import subprocess,sys; r=subprocess.run([sys.executable,"-c","import sys;sys.exit(7)"]); print("returncode:",r.returncode)'
```

**Interpret** — Prints returncode 7; outer demonstration exits normally because it is a diagnostic fixture.

**Mitigate · C** — Inspect child return codes, caught exceptions, script's exit status and CI configuration. Separate expected failures from unexpected ones, return explicit nonzero for required operation failure, and report partial outcomes without sensitive logs. Test failure and success paths with harmless commands.

**Rollback** — Restore known reliable status handling; pause automated promotion if mandatory checks were bypassed.

**Verify** — Nonzero fixture causes intended failure status; successful fixture reports verified success; partial failure clearly indicated.

**Prevent** — Exit contract tests and explicit check gates.

[subprocess](https://docs.python.org/3/library/subprocess.html) · [sys](https://docs.python.org/3/library/sys.html) · [errors](https://docs.python.org/3/tutorial/errors.html)

## Case PY410

[PY410 · Your script prints an API token in CI logs. What next?](../interview-questions/python-scenarios-and-tricky.md#py410)

**Scope** — A debugging statement logged credentials or sensitive headers.

**R/P · Evidence and commands** —

```bash
python3 -c 'r={"status":200,"token":"fake-fixture-only"}; print({k:v for k,v in r.items() if k in {"status"}})'
```

**Interpret** — Prints only status; illustrative allowlist not comprehensive redaction.

**Mitigate · C** — Treat as a security incident according to policy, stop further leaks through an approved change and inform authorized credential owners. Remove unnecessary raw headers, environment dumps and response bodies from logs. Coordinate token rotation/revocation and retention handling with owners; don't copy leaked value during investigation. Test with fake tokens.

**Rollback** — If redaction causes logging issues, retain privacy protection and use approved safer logging instead of restoring leakage.

**Verify** — Synthetic secret is not present in any intended output; credential owners verify remediation and approved access.

**Prevent** — Redaction tests, structured allowlisted logs and secret management.

[logging](https://docs.python.org/3/library/logging.html) · [os](https://docs.python.org/3/library/os.html) · [advanced](https://requests.readthedocs.io/en/latest/user/advanced/)

## Case PY411

[PY411 · A date comparison fails for logs from different regions. How do you fix it?](../interview-questions/python-scenarios-and-tricky.md#py411)

**Scope** — A reporting script mixes local naive timestamps with timezone-aware values.

**R/P · Evidence and commands** —

```bash
python3 -c 'from datetime import datetime,timezone; a=datetime.fromisoformat("2026-01-01T10:00:00+05:30"); print(a.astimezone(timezone.utc).isoformat())'
```

**Interpret** — Expected 2026-01-01T04:30:00+00:00.

**Mitigate · C** — Inspect source timestamp format and timezone metadata, determine whether offsets are trustworthy and normalize aware timestamps to UTC before comparison. Reject ambiguous naive timestamps or apply a documented source timezone, rather than assuming UTC. Use monotonic elapsed time for local deadlines.

**Rollback** — Restore verified report logic if conversion changes historically correct ordering; preserve original source timestamps.

**Verify** — Synthetic offsets compare and convert correctly; ambiguous values reported explicitly.

**Prevent** — Timestamp contract, UTC reporting and timezone test fixtures.

[datetime](https://docs.python.org/3/library/datetime.html) · [time](https://docs.python.org/3/library/time.html)

## Case PY412

[PY412 · A shell command receives a suspicious filename from user input. What do you do?](../interview-questions/python-scenarios-and-tricky.md#py412)

**Scope** — A script passes a user-supplied string to an executable; it begins with an option prefix.

**R/P · Evidence and commands** —

```bash
python3 -c 'from pathlib import Path; candidates=["report.txt","--unexpected","../escape"]; print([p for p in candidates if not p.startswith("-") and Path(p).name==p])'
```

**Interpret** — Illustrates limited shape filtering; does not fully prevent path traversal, symlink or race risks.

**Mitigate · C** — Do not execute unvalidated input. Define allowable file paths, resolve and restrict to an approved root where appropriate, validate argument shape and use a trusted executable with list arguments. Use option termination only if executable explicitly supports it. Check symlinks and races for sensitive paths; prefer native library operations when suitable.

**Rollback** — Stop unsafe invocation and inspect whether any unauthorized operation occurred; preserve evidence and correct the input validation before retry.

**Verify** — Synthetic option-like and out-of-scope paths rejected; valid path processed safely under fixed command contract.

**Prevent** — Input allowlists, no shell string building, least privilege and negative tests.

[subprocess](https://docs.python.org/3/library/subprocess.html) · [argparse](https://docs.python.org/3/library/argparse.html) · [pathlib](https://docs.python.org/3/library/pathlib.html) · [errors](https://docs.python.org/3/tutorial/errors.html)
