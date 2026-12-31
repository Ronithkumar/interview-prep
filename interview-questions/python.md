# Python for DevOps · 37 interview questions

<!-- expanded-subject: python -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/python.md) · [Scenarios and tricky](python-scenarios-and-tricky.md)

Python strictly for DevOps automation: inventory and APIs, subprocesses, CI, files/configuration, log processing, retries, idempotence and testing. No algorithm puzzles or general software-development curriculum.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](python-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/python.md).
- [1. Operational inventory, configuration and log/file handling](#topic-1) · 11 questions · [Basic](#py101) / [Intermediate](#py203)
- [2. CLI, environment, errors and subprocess management](#topic-2) · 11 questions · [Basic](#py108) / [Intermediate](#py201) / [Advanced](#py301)
- [3. HTTP APIs, pagination and rate control](#topic-3) · 6 questions · [Intermediate](#py204) / [Advanced](#py305)
- [4. Repeatable automation, testing and concurrency](#topic-4) · 9 questions · [Intermediate](#py215) / [Advanced](#py302)

<a name="topic-1"></a>
## 1. Operational inventory, configuration and log/file handling

**Basic**

<a name="basic"></a>
<a name="py101"></a>
### 1. When would you move a Bash automation task to Python?

**Interview answer**

I keep short shell tasks in Bash when they mostly combine existing commands. I switch to Python when the script needs structured inputs, JSON or YAML validation, API pagination, complex decisions, retries or reusable tests. For example, a single disk check can be shell, but collecting and validating health results from many APIs is easier to maintain in Python. I define inputs and exit behavior either way.

**Follow-up — Is Python always faster than Bash?**

No. Choose based on maintainability, workload and dependencies.

*References:* P0 · Documentation-based · [controlflow](https://docs.python.org/3/tutorial/controlflow.html) · [json](https://docs.python.org/3/library/json.html) · [unittest](https://docs.python.org/3/library/unittest.html) · [quickstart](https://requests.readthedocs.io/en/latest/user/quickstart/)

<a name="py102"></a>
### 2. Which Python data representations are useful when processing inventory and configuration?

**Interview answer**

I use dictionaries for keyed configuration or API records, lists for ordered inventory results, and sets to compare unique IDs when order is irrelevant. For example after reading a cloud API response I validate required fields and types before acting on a resource. The choice is about representing operational data clearly, not demonstrating a data-structure puzzle.

**Follow-up — What if an API field is absent or null?**

Treat it according to the schema and stop scoped mutations when required identity or configuration is missing.

*References:* P0 · Documentation-based · [stdtypes](https://docs.python.org/3/library/stdtypes.html) · [datastructures](https://docs.python.org/3/tutorial/datastructures.html)

<a name="py103"></a>
### 3. How would you select a data structure for comparing expected and discovered cloud resources?

**Interview answer**

I store discovered records by their stable resource ID and compare their ID set to the approved expected set. If processing or reporting must preserve order, I retain an ordered list as well. I explicitly check duplicate IDs and missing resources rather than mutating everything returned by discovery. A mismatch may indicate pagination, permission or account context problems.

**Follow-up — Should missing IDs be recreated automatically?**

No; verify account, scope, permissions and actual resource state first.

*References:* P0 · Documentation-based · [stdtypes](https://docs.python.org/3/library/stdtypes.html) · [datastructures](https://docs.python.org/3/tutorial/datastructures.html)

<a name="py104"></a>
### 4. How do you organize a Python automation script to fail safely?

**Interview answer**

I split discovery, validation, planning and execution into small functions with explicit outcomes. I use conditions to block out-of-scope or invalid inputs and bounded loops to process approved resources. For example an inventory script can validate all required resource IDs before making any change. This structure helps unit-test failure paths and avoids hidden side effects when troubleshooting.

**Follow-up — Why keep discovery separate from mutation?**

Read-only review can identify incorrect scope before any disruptive operation.

*References:* P0 · Documentation-based · [controlflow](https://docs.python.org/3/tutorial/controlflow.html)

<a name="py105"></a>
### 5. How can shared configuration objects cause bugs in automation?

**Interview answer**

Python dictionaries and lists can be modified through references shared by multiple operations. For example changing a nested environment setting for a test run could unexpectedly alter the candidate config used later for production. I construct a separate scoped configuration object, avoid in-place mutation of common inputs and verify a rendered diff. I test environments independently rather than assuming assignment creates a copy.

**Follow-up — Does a shallow copy duplicate nested values?**

Not necessarily; choose explicit data construction or deep copying where justified.

*References:* P0 · Documentation-based · [stdtypes](https://docs.python.org/3/library/stdtypes.html) · [datastructures](https://docs.python.org/3/tutorial/datastructures.html) · [controlflow](https://docs.python.org/3/tutorial/controlflow.html)

<a name="py106"></a>
### 6. How do you read and write files safely in Python?

**Interview answer**

I use a context manager so files close even if processing raises an exception, specify encoding for text, and choose the correct mode. I validate the path and inputs before opening writable files, avoid overwriting important state directly and handle permission or missing-file errors clearly. For huge logs I iterate line by line instead of loading everything.

**Follow-up — What happens if a file is opened with mode w?**

It truncates an existing file or creates a new one; avoid it for unapproved originals.

*References:* P0 · Documentation-based · [inputoutput](https://docs.python.org/3/tutorial/inputoutput.html) · [pathlib](https://docs.python.org/3/library/pathlib.html) · [errors](https://docs.python.org/3/tutorial/errors.html)

<a name="py107"></a>
### 7. What is the difference between JSON and YAML in DevOps?

**Interview answer**

JSON is a structured data interchange format common in APIs. YAML is often used for human-readable configuration such as Kubernetes manifests. In Python I use the standard json module and a trusted YAML library such as PyYAML with safe_load for ordinary configuration. I validate required keys and types after parsing because syntactically valid data may still be wrong.

**Follow-up — Is YAML supported by the Python standard library?**

No. A separate trusted dependency is usually needed.

*References:* P0 · Original on a reported topic · [json](https://docs.python.org/3/library/json.html) · [PyYAMLDocumentation](https://pyyaml.org/wiki/PyYAMLDocumentation) · [E108](../research/INTERVIEW-EXPERIENCES.md#e108)

**Intermediate**

<a name="py203"></a>
### 8. How do you parse a large log file without high memory usage?

**Interview answer**

I open the file with a suitable encoding and iterate through one line at a time, filtering or parsing only the relevant records. I aggregate with a dictionary or Counter instead of retaining every line, handle malformed records explicitly, and keep a bounded set of examples if needed. This keeps memory related to the aggregation rather than all raw data.

**Follow-up — What if every line has a distinct key?**

The aggregation itself can grow; restrict dimensions, chunk data or use external storage.

*References:* P1 · Original on a reported topic · [inputoutput](https://docs.python.org/3/tutorial/inputoutput.html) · [re](https://docs.python.org/3/library/re.html) · [collections](https://docs.python.org/3/library/collections.html) · [E109](../research/INTERVIEW-EXPERIENCES.md#e109)

<a name="py205"></a>
### 9. How do you safely parse JSON files and API responses in a DevOps script?

**Interview answer**

I use json.load with an open file and json.loads for a JSON string or bytes. More important than the function name is validating the input, required fields and types before performing operations. For example a deployment script should reject a malformed artifact manifest or missing digest rather than silently selecting a default. I handle parse errors and keep sensitive response content out of logs.

**Follow-up — Does valid JSON imply the schema is correct?**

No; validate the expected data structure separately.

*References:* P1 · Documentation-based · [json](https://docs.python.org/3/library/json.html) · [inputoutput](https://docs.python.org/3/tutorial/inputoutput.html)

<a name="py206"></a>
### 10. How do you safely load a YAML configuration?

**Interview answer**

I use a pinned trusted YAML library and safe_load for normal YAML, not an unrestricted loader that can construct arbitrary Python objects. I set input size and complexity limits where relevant, check required fields and expected types, and reject any unsupported configuration. I don't print raw secret values or deploy just because parsing succeeded.

**Follow-up — Does safe_load prove Kubernetes manifest validity?**

No. It parses suitable data safely; schema and service-specific validation are separate.

*References:* P1 · Documentation-based · [PyYAMLDocumentation](https://pyyaml.org/wiki/PyYAMLDocumentation) · [errors](https://docs.python.org/3/tutorial/errors.html)

<a name="py214"></a>
### 11. How do you handle dates and timezones in automation?

**Interview answer**

I use timezone-aware datetime values for event timestamps, typically UTC, and parse input with explicit offsets and formats. For elapsed durations I use time.monotonic because wall clocks can change. This avoids errors when comparing logs across timezones or daylight-saving changes. I format timestamps consistently for CI records.

**Follow-up — Is datetime.now() always UTC-aware?**

No; without explicit timezone it commonly returns a naive local time.

*References:* P1 · Documentation-based · [datetime](https://docs.python.org/3/library/datetime.html) · [time](https://docs.python.org/3/library/time.html)

<a name="topic-2"></a>
## 2. CLI, environment, errors and subprocess management

**Basic**

<a name="py108"></a>
### 12. What are modules, packages and virtual environments?

**Interview answer**

A module contains reusable Python code. A package organizes modules, and a virtual environment isolates an interpreter's installed packages from other environments. I create a project environment, install documented approved dependencies with the intended interpreter and verify versions in CI. This prevents another project's packages or system updates from unexpectedly breaking automation.

**Follow-up — Does a virtual environment isolate operating-system files and network access?**

No; it is dependency isolation, not a security sandbox.

*References:* P0 · Documentation-based · [modules](https://docs.python.org/3/tutorial/modules.html) · [venv](https://docs.python.org/3/library/venv.html) · [repeatable installs](https://pip.pypa.io/en/stable/topics/repeatable-installs/)

<a name="py109"></a>
### 13. What is exception handling and why is it important?

**Interview answer**

Exceptions represent failures such as missing files, malformed data or API timeouts. I catch specific expected exceptions, add enough context for troubleshooting and return a meaningful failure status or recover if the action can safely continue. I use finally or a context manager for cleanup, and let unexpected failures surface rather than silently ignoring them.

**Follow-up — Should I always catch Exception and continue?**

No; use specific handlers, propagate unexpected failures and avoid reporting success when work failed.

*References:* P0 · Documentation-based · [errors](https://docs.python.org/3/tutorial/errors.html)

<a name="py110"></a>
### 14. What is the purpose of argparse and logging?

**Interview answer**

Argparse gives a script a clear CLI with help text, typed arguments and validation. Logging provides severity, timestamps and consistent diagnostic messages. Together they make automation usable in CI and on-call work: I can require an environment argument, validate allowed values and record what was attempted without exposing tokens or personal data.

**Follow-up — Why not just use print everywhere?**

Print suits simple output, but configurable structured logging gives better separation of results and diagnostics.

*References:* P0 · Original on a reported topic · [argparse](https://docs.python.org/3/library/argparse.html) · [logging](https://docs.python.org/3/library/logging.html) · [E112](../research/INTERVIEW-EXPERIENCES.md#e112)

**Intermediate**

<a name="intermediate"></a>
<a name="py201"></a>
### 15. How do you launch a subprocess safely?

**Interview answer**

I use subprocess.run with an argument list and shell disabled, select a trusted executable, validate the allowed arguments and set an explicit timeout. I use check=True when a nonzero code means failure, or inspect the return code myself. I capture only bounded diagnostic output and make sure I don't log secrets or blindly retry a command with side effects.

**Follow-up — Does shell=False prevent every kind of argument injection?**

No. The executable can still interpret values as options; validate the command contract.

*References:* P1 · Documentation-based · [subprocess](https://docs.python.org/3/library/subprocess.html) · [errors](https://docs.python.org/3/tutorial/errors.html)

<a name="py202"></a>
### 16. How do you handle subprocess exit codes, stdout and stderr?

**Interview answer**

A child command returns an exit status and may produce output on stdout or stderr. I interpret exit codes according to the executable's documented contract, capture or stream appropriate output, and report a meaningful script exit status. stderr can contain warnings even on success, and stdout can contain errors or unexpected results, so I verify the operation outcome too.

**Follow-up — Does stderr always mean failure?**

No. Use status and documented behavior, not stream name alone.

*References:* P1 · Documentation-based · [subprocess](https://docs.python.org/3/library/subprocess.html) · [sys](https://docs.python.org/3/library/sys.html)

<a name="py207"></a>
### 17. How do you handle configuration and environment variables?

**Interview answer**

I separate script logic from environment-specific values. I accept validated CLI inputs or environment variables and optionally a configuration file, define precedence explicitly and require critical values with clear errors. For credentials I use approved secret mechanisms and avoid hardcoding, logging or passing them in process arguments if avoidable.

**Follow-up — Does os.getenv return an integer automatically?**

No. Environment values are strings or the supplied default; parse and validate them.

*References:* P1 · Documentation-based · [os](https://docs.python.org/3/library/os.html) · [argparse](https://docs.python.org/3/library/argparse.html) · [errors](https://docs.python.org/3/tutorial/errors.html)

<a name="py208"></a>
### 18. How do you manage reproducible Python dependencies in CI?

**Interview answer**

I use an appropriate pinned interpreter version and an isolated environment, install declared dependencies using the same interpreter and test the result. A lock or fully pinned requirements with verified hashes can reduce unexpected dependency changes, including transitive packages. I avoid installing from unknown sources and periodically update dependencies through review and tests.

**Follow-up — Does pip freeze always make a cross-platform reproducible lock?**

No. It records installed versions in one environment and may include incidental dependencies or platform differences.

*References:* P1 · Documentation-based · [venv](https://docs.python.org/3/library/venv.html) · [repeatable installs](https://pip.pypa.io/en/stable/topics/repeatable-installs/) · [modules](https://docs.python.org/3/tutorial/modules.html)

<a name="py209"></a>
### 19. How do you keep imported Python DevOps helpers from executing production actions?

**Interview answer**

I place executable automation behind an explicit entry point and guard it with if __name__ == "__main__" where appropriate. Helper functions can then be imported into tests without running a deployment or cloud operation. I also keep credentials and target selection inside the reviewed execution path and avoid side effects at import time. The guard is useful but is not an authorization boundary.

**Follow-up — How do you test this?**

Import the module with a mocked client and verify no mutation is invoked.

*References:* P1 · Documentation-based · [modules](https://docs.python.org/3/tutorial/modules.html) · [unittest](https://docs.python.org/3/library/unittest.html)

<a name="py219"></a>
### 20. How do you debug ModuleNotFoundError in CI?

**Interview answer**

I check which Python executable CI uses, its version, environment, installed dependencies and working directory. Then I confirm the package and module names, imports and whether the deployment installed the expected requirements. I avoid installing random packages globally to mask the error. I fix the project environment and reproduce the failure with the same interpreter.

**Follow-up — What command checks the installed package manager for that interpreter?**

Use the intended Python executable with -m pip, when pip is available.

*References:* P1 · Documentation-based · [modules](https://docs.python.org/3/tutorial/modules.html) · [venv](https://docs.python.org/3/library/venv.html) · [sys](https://docs.python.org/3/library/sys.html) · [repeatable installs](https://pip.pypa.io/en/stable/topics/repeatable-installs/)

**Advanced**

<a name="advanced"></a>
<a name="py301"></a>
### 21. What can go wrong with output capture?

**Interview answer**

Capturing a child's entire output in memory can be expensive when logs are huge, and the data may contain sensitive values. I decide how much output I need, stream or write approved bounded diagnostics when appropriate, set deadlines and redact before sharing. If using pipes, I ensure output streams are drained correctly to avoid deadlocks.

**Follow-up — Does capture_output=True impose a size limit?**

No. It captures stdout and stderr; choose another strategy for potentially huge output.

*References:* P1 · Documentation-based · [subprocess](https://docs.python.org/3/library/subprocess.html) · [logging](https://docs.python.org/3/library/logging.html) · [errors](https://docs.python.org/3/tutorial/errors.html)

<a name="py304"></a>
### 22. How do you make automation failures observable without leaking secrets?

**Interview answer**

I log operation identity, elapsed time, non-sensitive status, and enough sanitized context to explain failure. I use structured severity and correlation fields, preserve stack traces in restricted systems where appropriate and exit nonzero when automation fails. I avoid logging authorization headers, credentials, full environment variables or unbounded child output.

**Follow-up — How should a CI job report partially successful inventory?**

State failure or incomplete status explicitly and report which items were verified; don't label partial results complete.

*References:* P1 · Documentation-based · [logging](https://docs.python.org/3/library/logging.html) · [errors](https://docs.python.org/3/tutorial/errors.html) · [subprocess](https://docs.python.org/3/library/subprocess.html)

<a name="topic-3"></a>
## 3. HTTP APIs, pagination and rate control

**Intermediate**

<a name="py204"></a>
### 23. How do you parse an API response and validate its structure?

**Interview answer**

I call the authorized endpoint with a timeout, check the HTTP status, parse JSON with error handling, then validate that the expected structure and field types are present. I don't assume a 200 status means the result meets business requirements. I return or log a sanitized summary and explicitly handle missing fields or an empty list.

**Follow-up — Can response.json succeed for a 500 response?**

Yes. Parsing JSON and checking HTTP success are separate.

*References:* P1 · Documentation-based · [quickstart](https://requests.readthedocs.io/en/latest/user/quickstart/) · [json](https://docs.python.org/3/library/json.html) · [errors](https://docs.python.org/3/tutorial/errors.html)

<a name="py210"></a>
### 24. How do you set timeout and retry behavior for an HTTP request?

**Interview answer**

I specify connect and read timeouts, handle the relevant exceptions and set a bounded retry policy with backoff for eligible transient failures. I check the method and service contract before retrying because a write may already have succeeded even if the response was lost. I also respect Retry-After where applicable and maintain an overall deadline separately.

**Follow-up — Does requests timeout=5 limit the entire operation to five seconds?**

No. Its connection/read behavior is not a total wall-clock deadline.

*References:* P1 · Documentation-based · [quickstart](https://requests.readthedocs.io/en/latest/user/quickstart/) · [advanced](https://requests.readthedocs.io/en/latest/user/advanced/) · [urllib3.util](https://urllib3.readthedocs.io/en/stable/reference/urllib3.util.html) · [rfc9110](https://www.rfc-editor.org/rfc/rfc9110.html)

<a name="py211"></a>
### 25. What is API pagination and how do you handle it?

**Interview answer**

An API can return a page of results and a token or link for the next page instead of all items at once. I read the response, process that page, continue according to the documented token contract, and stop when pagination completes. I guard against repeated tokens, unexpectedly large results and partial failures, then report whether inventory is complete.

**Follow-up — Does an empty page always mean the API is finished?**

No. Some APIs can return an empty page with a continuation token; follow the documented contract.

*References:* P1 · Original on a reported topic · [paginators](https://boto3.amazonaws.com/v1/documentation/api/latest/guide/paginators.html) · [quickstart](https://requests.readthedocs.io/en/latest/user/quickstart/) · [rfc9110](https://www.rfc-editor.org/rfc/rfc9110.html) · [E110](../research/INTERVIEW-EXPERIENCES.md#e110)

<a name="py212"></a>
### 26. How do you respond to HTTP rate limiting?

**Interview answer**

When the service returns a documented throttling response such as 429, I check Retry-After if provided, reduce concurrency and use bounded exponential backoff with jitter if supported. I avoid retry storms across parallel workers and respect the overall deadline. I log counts and outcomes without leaking credentials.

**Follow-up — Should you retry every 4xx status?**

No; most client errors require correction, and retry eligibility depends on the API.

*References:* P1 · Documentation-based · [rfc9110](https://www.rfc-editor.org/rfc/rfc9110.html) · [advanced](https://requests.readthedocs.io/en/latest/user/advanced/) · [urllib3.util](https://urllib3.readthedocs.io/en/stable/reference/urllib3.util.html)

<a name="py213"></a>
### 27. How do you use Python for AWS APIs?

**Interview answer**

I use Boto3 with the approved AWS credential chain, Region and scoped permissions. For read operations I choose the appropriate client function and paginator, validate the response and handle access denial, throttling and network failures. For write operations I require explicit authorization and verify idempotency and resulting state. I would test logic with mocks before touching resources.

**Follow-up — Does Boto3 automatically paginate every client call?**

No. Use the operation's supported paginator or follow documented tokens.

*References:* P1 · Documentation-based · [paginators](https://boto3.amazonaws.com/v1/documentation/api/latest/guide/paginators.html) · [retries](https://boto3.amazonaws.com/v1/documentation/api/latest/guide/retries.html)

**Advanced**

<a name="py305"></a>
### 28. How would you decide whether to retry a non-idempotent write after timeout?

**Interview answer**

A timeout may occur after the server applied the request, so I never assume failure means no change. I inspect service state or operation identity, look for a documented idempotency token or transaction status, and retry only if the contract allows it and the intended effect is still absent or safely deduplicated. Otherwise I escalate for manual reconciliation.

**Follow-up — Is POST always unsafe to retry?**

Not universally. A specific operation may implement idempotency keys, but the contract must establish this.

*References:* P1 · Documentation-based · [rfc9110](https://www.rfc-editor.org/rfc/rfc9110.html) · [quickstart](https://requests.readthedocs.io/en/latest/user/quickstart/) · [unittest](https://docs.python.org/3/library/unittest.html)

<a name="topic-4"></a>
## 4. Repeatable automation, testing and concurrency

**Intermediate**

<a name="py215"></a>
### 29. What is an idempotent automation script?

**Interview answer**

Idempotent automation aims for the same intended state when the operation is repeated rather than applying the effect repeatedly. I check current versus desired state, validate identity and only perform approved changes when needed. For example, rewriting deterministic configuration only if it differs is safer than appending duplicates every run. I verify the resulting state.

**Follow-up — Does checking before create eliminate races?**

No; concurrent clients can race. Use conditional updates, locking or service idempotency mechanisms where appropriate.

*References:* P1 · Original on a reported topic · [rfc9110](https://www.rfc-editor.org/rfc/rfc9110.html) · [os](https://docs.python.org/3/library/os.html) · [hashlib](https://docs.python.org/3/library/hashlib.html) · [E111](../research/INTERVIEW-EXPERIENCES.md#e111)

<a name="py216"></a>
### 30. How do you safely replace a generated configuration file?

**Interview answer**

I generate and validate content in a temporary file in the same target directory, ensure permissions are correct, then use an approved atomic replacement where supported. I preserve the last good version and verify expected content. I do not assume atomic replacement alone guarantees crash durability or safe multiple writers; those may need synchronization and appropriate filesystem guarantees.

**Follow-up — Can rename be atomic across filesystems?**

Not generally. Use the same filesystem and verify the operating system behavior.

*References:* P1 · Documentation-based · [os](https://docs.python.org/3/library/os.html) · [tempfile](https://docs.python.org/3/library/tempfile.html) · [pathlib](https://docs.python.org/3/library/pathlib.html)

<a name="py217"></a>
### 31. How do you write unit tests for DevOps scripts?

**Interview answer**

I separate pure validation or transformation logic from external side effects. I test representative success and failure inputs, including missing values, timeout, malformed output and duplicated data. I mock external HTTP or subprocess calls where practical, assert what was called and verify errors and return status. Integration tests can then exercise approved isolated dependencies.

**Follow-up — Does passing mocked API tests prove live API connectivity?**

No. It validates local behavior and assumptions, not real credentials or endpoint behavior.

*References:* P1 · Documentation-based · [unittest](https://docs.python.org/3/library/unittest.html) · [unittest.mock](https://docs.python.org/3/library/unittest.mock.html)

<a name="py218"></a>
### 32. How do you use a mock for an API client?

**Interview answer**

A mock substitutes a controllable implementation of an external dependency during a test. I use it to return synthetic pages, raise a timeout or simulate an error, then check the code's decisions and call arguments. When patching, I target the name used by the module being tested. I avoid mocks so permissive that they hide contract mistakes.

**Follow-up — Can a mock return a real network response by default?**

A configured mock does not need the network; tests must avoid accidentally invoking the real client.

*References:* P1 · Documentation-based · [unittest.mock](https://docs.python.org/3/library/unittest.mock.html) · [unittest](https://docs.python.org/3/library/unittest.html)

<a name="py220"></a>
### 33. When are threads, processes and asyncio appropriate?

**Interview answer**

Threads often help concurrent blocking I/O such as independent API reads. Processes can parallelize CPU-heavy work where beneficial. Asyncio coordinates tasks using nonblocking async operations. I limit concurrency, handle failures and avoid shared mutable state where possible. I choose based on measured workload, library support and runtime behavior rather than assuming concurrency always improves speed.

**Follow-up — Can asyncio make a blocking library nonblocking automatically?**

No. Use async-compatible I/O or explicitly delegate blocking work.

*References:* P1 · Documentation-based · [threading](https://docs.python.org/3/library/threading.html) · [concurrent.futures](https://docs.python.org/3/library/concurrent.futures.html) · [asyncio](https://docs.python.org/3/library/asyncio.html)

**Advanced**

<a name="py302"></a>
### 34. How do you handle an interrupted automation run safely?

**Interview answer**

I record operation identity and completed checkpoints, make individual actions safely repeatable where possible, and distinguish unknown outcomes from failures. After interruption, I inspect actual state before resuming rather than replaying everything. For changes with irreversible effects, coordinate recovery with the owning team, and use tests for partial progress and duplicate operations.

**Follow-up — Can exception cleanup undo every external operation?**

No. Remote side effects may already be committed.

*References:* P1 · Documentation-based · [rfc9110](https://www.rfc-editor.org/rfc/rfc9110.html) · [errors](https://docs.python.org/3/tutorial/errors.html) · [os](https://docs.python.org/3/library/os.html) · [unittest](https://docs.python.org/3/library/unittest.html)

<a name="py303"></a>
### 35. How do you handle concurrency and rate limits when checking many services?

**Interview answer**

I use a bounded worker pool for independent read operations, explicit timeouts and an overall work budget. I configure retries within service limits, collect errors per item, avoid unsafe shared client state, and maintain correlation IDs. I measure whether increasing workers improves throughput or amplifies throttling and adjust the limit.

**Follow-up — Does Future.result(timeout=...) terminate the running task?**

No. It limits waiting for the result; the worker may still run.

*References:* P1 · Documentation-based · [concurrent.futures](https://docs.python.org/3/library/concurrent.futures.html) · [threading](https://docs.python.org/3/library/threading.html) · [urllib3.util](https://urllib3.readthedocs.io/en/stable/reference/urllib3.util.html)

<a name="py306"></a>
### 36. How would you analyze slow or resource-heavy Python automation?

**Interview answer**

I reproduce with synthetic representative inputs, measure elapsed time and resource usage, then isolate whether file processing, network requests, child commands or CPU work dominates. I profile relevant pure code and compare improvements before adding concurrency. For large inputs I use streaming and bounded aggregation, and avoid optimizing away validation or error handling.

**Follow-up — Should you add threads to a CPU-bound script first?**

No; profile bottleneck and understand runtime behavior before choosing a concurrency model.

*References:* P1 · Documentation-based · [profile](https://docs.python.org/3/library/profile.html) · [concurrent.futures](https://docs.python.org/3/library/concurrent.futures.html) · [time](https://docs.python.org/3/library/time.html) · [inputoutput](https://docs.python.org/3/tutorial/inputoutput.html)

<a name="py307"></a>
### 37. What makes a production-quality automation script maintainable?

**Interview answer**

I define a narrow responsibility, validated inputs, predictable exit codes, bounded timeouts, safe retry decisions and clear logging. I structure logic into testable functions and use a documented environment with reviewed dependencies. For state changes I include dry-run or preview where feasible, required authorization, rollback and verification. I also document failures and ownership.

**Follow-up — Does a --dry-run option prove nothing changes?**

No; implement and test that all side-effecting paths are disabled or simulated.

*References:* P1 · Documentation-based · [argparse](https://docs.python.org/3/library/argparse.html) · [logging](https://docs.python.org/3/library/logging.html) · [unittest](https://docs.python.org/3/library/unittest.html) · [unittest.mock](https://docs.python.org/3/library/unittest.mock.html) · [venv](https://docs.python.org/3/library/venv.html)

## Quick revision

- [When would you move a Bash automation task to Python?](#py101) · [How do you parse a large log file without high memory usage?](#py203)
- [What are modules, packages and virtual environments?](#py108) · [How do you launch a subprocess safely?](#py201) · [What can go wrong with output capture?](#py301)
- [How do you parse an API response and validate its structure?](#py204) · [How would you decide whether to retry a non-idempotent write after timeout?](#py305)
- [What is an idempotent automation script?](#py215) · [How do you handle an interrupted automation run safely?](#py302)

## References

Official technical references reviewed in this chapter.

- [subprocess](https://docs.python.org/3/library/subprocess.html)
- [timeout.1](https://man7.org/linux/man-pages/man1/timeout.1.html)
- [stdtypes](https://docs.python.org/3/library/stdtypes.html)
- [datastructures](https://docs.python.org/3/tutorial/datastructures.html)
- [controlflow](https://docs.python.org/3/tutorial/controlflow.html)
- [errors](https://docs.python.org/3/tutorial/errors.html)
- [inputoutput](https://docs.python.org/3/tutorial/inputoutput.html)
- [pathlib](https://docs.python.org/3/library/pathlib.html)
- [json](https://docs.python.org/3/library/json.html)
- [PyYAMLDocumentation](https://pyyaml.org/wiki/PyYAMLDocumentation)
- [modules](https://docs.python.org/3/tutorial/modules.html)
- [venv](https://docs.python.org/3/library/venv.html)
- [repeatable installs](https://pip.pypa.io/en/stable/topics/repeatable-installs/)
- [argparse](https://docs.python.org/3/library/argparse.html)
- [logging](https://docs.python.org/3/library/logging.html)
- [os](https://docs.python.org/3/library/os.html)
- [sys](https://docs.python.org/3/library/sys.html)
- [datetime](https://docs.python.org/3/library/datetime.html)
- [time](https://docs.python.org/3/library/time.html)
- [quickstart](https://requests.readthedocs.io/en/latest/user/quickstart/)
- [advanced](https://requests.readthedocs.io/en/latest/user/advanced/)
- [urllib3.util](https://urllib3.readthedocs.io/en/stable/reference/urllib3.util.html)
- [rfc9110](https://www.rfc-editor.org/rfc/rfc9110.html)
- [paginators](https://boto3.amazonaws.com/v1/documentation/api/latest/guide/paginators.html)
- [retries](https://boto3.amazonaws.com/v1/documentation/api/latest/guide/retries.html)
- [unittest](https://docs.python.org/3/library/unittest.html)
- [unittest.mock](https://docs.python.org/3/library/unittest.mock.html)
- [threading](https://docs.python.org/3/library/threading.html)
- [concurrent.futures](https://docs.python.org/3/library/concurrent.futures.html)
- [asyncio](https://docs.python.org/3/library/asyncio.html)
- [tempfile](https://docs.python.org/3/library/tempfile.html)
- [re](https://docs.python.org/3/library/re.html)
- [csv](https://docs.python.org/3/library/csv.html)
- [collections](https://docs.python.org/3/library/collections.html)
- [hashlib](https://docs.python.org/3/library/hashlib.html)
- [shutil](https://docs.python.org/3/library/shutil.html)
- [profile](https://docs.python.org/3/library/profile.html)
- [traceback](https://docs.python.org/3/library/traceback.html)

[Home](../README.md) · [Concepts](python.md) · [Scenarios and tricky](python-scenarios-and-tricky.md) · [Debug](../cheatsheets/python.md)
