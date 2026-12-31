# Bash · 85 interview questions

[Home](../README.md) · [Scenarios and tricky](../interview-questions/bash-scenarios-and-tricky.md) · [Debug](../cheatsheets/bash.md) · [Speaking guide](../SPEAKING.md)


Predict each result before looking at the explanation. Then explain the smallest test that would prove your answer. Examples target Bash 5 on GNU/Linux. Cron implementations and CI runner shells vary.

**Practise aloud.** State the rule, show what it changes in a job and finish with the check you’d perform. Then read the answer and try its follow-up. For a timed technical screen, start with [passing arguments](#b103), [pipeline status](#b201), [processing filenames](#b204) and [the large-log question](#b304).

**P0** essentials · **P1** practical depth · **P2** specialist trade-offs. E links identify candidate accounts or listings. Code is for controlled fixtures. [Read the safety notes](../cheatsheets/bash.md#probe-safety).

## Topic guide

<a name="basic"></a><a name="intermediate"></a><a name="advanced"></a>
Each topic moves from **Basic** to **Intermediate** to **Advanced**, where available. Read the visible answer first; use the follow-up for depth. [Quick revision](#quick-revision) · [References](#references)

- [1. Shell invocation and execution environment](#topic-1) · 10 questions · [Basic](#b101) / [Intermediate](#b225) / [Advanced](#b317)
- [2. Quoting, expansions and argument handling](#topic-2) · 12 questions · [Basic](#b102) / [Intermediate](#b207) / [Advanced](#b308)
- [3. Conditions, loops and functions](#topic-3) · 6 questions · [Basic](#b112)
- [4. Exit status, streams and pipeline failure handling](#topic-4) · 10 questions · [Basic](#b104) / [Intermediate](#b201) / [Advanced](#b301)
- [5. Text processing, input files and large datasets](#topic-5) · 18 questions · [Basic](#b108) / [Intermediate](#b203) / [Advanced](#b304)
- [6. Filesystem safety, locking and script testing](#topic-6) · 9 questions · [Basic](#b130) / [Intermediate](#b206) / [Advanced](#b302)
- [7. Background jobs, concurrency, deadlines and retry](#topic-7) · 9 questions · [Basic](#b106) / [Intermediate](#b220) / [Advanced](#b303)
- [8. Health checks and release gates](#topic-8) · 4 questions · [Intermediate](#b223)
- [9. CI integration, security and provenance](#topic-9) · 7 questions · [Advanced](#b307)

<a name="topic-1"></a>
## 1. Shell invocation and execution environment

**Basic**

<a name="b101"></a>
### 1. Why might the same script behave differently under sh and Bash?

**Interview answer**

I check how the script was launched. Direct execution uses its interpreter line on Linux. Running `sh job.sh` explicitly selects sh, which may be a different shell. That matters for arrays, double brackets and Bash-specific variables.

If a CI job works locally but rejects an array, I’d check the runner’s invocation and Bash version. I’d either declare Bash as a dependency or rewrite for the required portable shell.

**Follow-up — Does a Bash shebang fix an explicit sh invocation?**

No. The chosen interpreter already has control.

*P0 · References:* Documentation-based · [Bash · BASH_ENV](https://man7.org/linux/man-pages/man1/bash.1.html) · [execve(2)](https://man7.org/linux/man-pages/man2/execve.2.html)

<a name="b109"></a>
### 2. What does a shebang actually do on a Jenkins agent?

**Interview answer**

If I execute a script directly on Linux, the kernel uses its first line to choose the interpreter. A shell selected by the runner can change that behavior. For a Jenkins sh step I’d put the interpreter selector at the very beginning of the script and check Bash is present. A leading blank line can make an apparently correct shebang ineffective.

**Follow-up — What does /usr/bin/env bash trade off?**

It finds Bash on PATH. That helps across installations but makes PATH selection part of the trust boundary.

*P0 · References:* Documentation-based · [Bash · invocation](https://man7.org/linux/man-pages/man1/bash.1.html) · [Bash 5.2 on Debian](https://manpages.debian.org/bookworm/bash/bash.1.en.html) · [Jenkins sh](https://www.jenkins.io/doc/pipeline/steps/workflow-durable-task-step/) · [execve(2)](https://man7.org/linux/man-pages/man2/execve.2.html)

<a name="b119"></a>
### 3. When would you source a file instead of running it?

**Interview answer**

I’d source a trusted library when I need its functions or settings in my current shell. Running a separate script gives it its own shell environment. Sourcing also allows the file to change my options, directory and traps, so I keep libraries free of top-level actions and use an explicit trusted path. I parse data files as data.

**Follow-up — Can you safely source a file supplied by a build request?**

No. Sourcing executes shell code with the caller’s permissions.

*P0 · References:* Documentation-based · [Bash · source](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b107"></a>
### 4. Why does a variable vanish when I run another script?

**Interview answer**

A regular shell variable stays in its shell. Exporting it includes it in the environment of programs started afterward, and a child cannot directly change its parent’s variables. I decide which values are inputs and which need to be returned.

For a release identifier I’d pass an explicit argument or a scoped environment value. To return a result I’d capture a clean output stream. I avoid exporting sensitive values broadly.

**Follow-up — Would sourcing the script change that?**

Yes. It runs in the caller and can change its variables, options and working directory.

*P1 · References:* Documentation-based · [Bash · BASH_ENV](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b120"></a>
### 5. How do you change one setting for a single command?

**Interview answer**

For a normal external process I’d put the assignment immediately before it, for example `LC_ALL=C sort names.txt`. That lets the command see a specific environment while leaving later commands in the caller’s locale. I’d choose this when reproducibility depends on one tool’s settings. An export is more suitable when a controlled group of child processes needs the same setting.

**Follow-up — What about expansion on the same line?**

The shell expands command arguments before applying that command’s temporary assignment.

*P1 · References:* Documentation-based · [Bash · export](https://man7.org/linux/man-pages/man1/bash.1.html) · [env(1)](https://man7.org/linux/man-pages/man1/env.1.html)

<a name="b124"></a>
### 6. How do you find out which command the shell will actually run?

**Interview answer**

I’d inspect `type -a tool` for aliases, functions, builtins and matching executables. Then I’d compare `command -v tool` in the actual runner and my terminal. PATH order and cached lookups can explain a version mismatch. When the exact binary matters I’d select a trusted path and verify its version instead of relying on an interactive alias.

**Follow-up — Why can an external which be misleading?**

An external lookup may not know the shell’s functions, aliases or builtins.

*P1 · References:* Original on a reported topic · [Bash · command -v](https://man7.org/linux/man-pages/man1/bash.1.html) · [E6](../research/INTERVIEW-EXPERIENCES.md#e6)

**Intermediate**

<a name="b225"></a>
### 7. How would you find configuration relative to a script when the caller changes directories?

**Interview answer**

In Bash I’d start from `${BASH_SOURCE[0]}`, derive its directory, check that resolution succeeded and use explicit paths from there. I’d resolve it before changing directories and decide whether a symlink points to the release or the caller-facing location. For an installed application I might prefer a configured absolute directory with a documented override.

**Follow-up — Why not always use $0?**

In a sourced library it can identify the caller instead of the library file.

*P1 · References:* Documentation-based · [dirname(1)](https://man7.org/linux/man-pages/man1/dirname.1.html) · [Bash · BASH_SOURCE](https://man7.org/linux/man-pages/man1/bash.1.html) · [readlink(1)](https://man7.org/linux/man-pages/man1/readlink.1.html)

<a name="b217"></a>
### 8. When should commands run in braces versus parentheses?

**Interview answer**

Braces group commands in the current shell. Parentheses run a group in a subshell environment. I’d use braces when I want to redirect several outputs together and keep state changes. For a build in one subdirectory I’d prefer a subshell so a changed directory does not leak into the next stage. I’d still check the group’s status.

**Follow-up — Does a subshell undo file edits?**

No. Shell state is isolated, while filesystem and external side effects remain.

*P1 · References:* Documentation-based · [Bash · grouping](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b218"></a>
### 9. What is exec useful for in an operations script?

**Interview answer**

With a command, exec replaces the current shell process. A simple entrypoint can hand control to the real service so signals reach it directly. With redirections alone, exec changes the current shell’s descriptors for following commands. I’d choose that only when the lifetime is intentional, because later messages may otherwise disappear into an unexpected file.

**Follow-up — Can a successful exec run my shell cleanup afterward?**

No. The old shell has been replaced. Transfer cleanup responsibility first.

*P1 · References:* Documentation-based · [Bash · exec](https://man7.org/linux/man-pages/man1/bash.1.html)

**Advanced**

<a name="b317"></a>
### 10. How would you isolate startup-file effects in an automated build?

**Interview answer**

I’d compare the exact invocation, login and interactive modes and the presence of startup hooks. Noninteractive Bash can read a file named by BASH_ENV. Disabling profile and rc loading alone may leave that hook active. For a clean test I’d start a trusted interpreter with an allowlisted environment in a disposable directory, then reintroduce approved settings individually.

**Follow-up — Could a clean environment change other behavior?**

Yes. Locale, HOME, tool paths and proxy settings may change, so I’d compare deliberately.

*P1 · References:* Documentation-based · [Bash · BASH_ENV](https://man7.org/linux/man-pages/man1/bash.1.html) · [env(1)](https://man7.org/linux/man-pages/man1/env.1.html)

<a name="topic-2"></a>
## 2. Quoting, expansions and argument handling

**Basic**

<a name="b102"></a>
### 11. Why do you quote variable expansions?

**Interview answer**

I quote an expansion when I want its value to remain one argument. Otherwise Bash can split it into words and then expand filename patterns. That can silently change which files a command receives.

For a path like `build results/log` I’d pass `"$path"`. For several paths I’d store each as an array element. That preserves boundaries without escaping a command string manually.

**Follow-up — Does quoting stop option interpretation?**

No. Use an option terminator where supported or an unambiguous path.

*P0 · References:* Documentation-based · [Bash · word splitting](https://man7.org/linux/man-pages/man1/bash.1.html) · [SC2086](https://www.shellcheck.net/wiki/SC2086)

<a name="b110"></a>
### 12. How do single quotes, double quotes and a backslash differ?

**Interview answer**

Single quotes keep the enclosed text literal. Double quotes let me expand variables and commands while keeping a value such as `"release $tag"` together. A backslash can protect an individual character depending on context. I’d single-quote an awk program so the shell leaves its field references alone, then pass dynamic values separately. That makes it clear which language interprets each part.

**Follow-up — How do you print the literal text $HOME?**

I’d use `printf '%s\n' '$HOME'` with a fixed format.

*P0 · References:* Documentation-based · [Bash · quoting](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b103"></a>
### 13. How would you forward arguments without changing them?

**Interview answer**

Inside a wrapper I’d use `"$@"` because each positional parameter stays a separate argument, even an empty one. Quoted `"$*"` joins them using the first character of IFS under normal settings. That distinction is visible when callers supply spaces.

For example, forwarding a two-word release label and an empty optional field should still pass two arguments. I’d test the count and print each harmless fixture argument separately.

**Follow-up — What happens with no arguments?**

Quoted `"$@"` expands to zero arguments when used alone.

*P0 · References:* Documentation-based · [Bash · positional parameters](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b123"></a>
### 14. How do command substitution and arithmetic expansion differ?

**Interview answer**

`$(command)` captures standard output as text, removing trailing newline characters. `$((expression))` evaluates integer arithmetic. For example I’d capture an approved tool’s version using command substitution and increment a retry count with arithmetic expansion. I’d check the command’s status and validate external numeric input before using it in a calculation.

**Follow-up — Why is this distinction important for percentages?**

Integer division truncates. To get fractional results I’d use a suitable numeric tool and define rounding.

*P0 · References:* Documentation-based · [Bash · command substitution](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b111"></a>
### 15. How would you validate a script that expects an environment and a release tag?

**Interview answer**

I’d check `$#` before reading `$1` and `$2`. Then I’d reject empty or unknown environments and check the tag against our release rules before any change. If I pass remaining options to another command, I’d remove the two consumed arguments with `shift 2` and forward the rest intact. A clear usage error should go to stderr and return nonzero.

**Follow-up — Why validate count and values separately?**

Two arguments can include an empty string. Count alone doesn’t establish a valid target.

*P0 · References:* Documentation-based · [Bash · positional parameters](https://man7.org/linux/man-pages/man1/bash.1.html)

**Intermediate**

<a name="b207"></a>
### 16. When is a Bash array better than a string of options?

**Interview answer**

I use an array when constructing a command with optional flags and values. Each element stays one argument when expanded as `"${args[@]}"`. A plain string cannot reliably represent nested quoting, empty values and arbitrary whitespace.

For a deployment wrapper I’d append a flag and its validated value as separate elements and pass them directly. I’d avoid eval because it would interpret data as shell syntax.

**Follow-up — Can every sh run this?**

No. Require Bash or use a portable positional-parameter approach.

*P1 · References:* Documentation-based · [Bash · associative](https://man7.org/linux/man-pages/man1/bash.1.html) · [SC2086](https://www.shellcheck.net/wiki/SC2086)

<a name="b208"></a>
### 17. How would you design a command-line interface with options and filenames?

**Interview answer**

I’d use getopts for short flags, validate required option values and handle a missing value differently from an unknown flag. After parsing, `shift "$((OPTIND - 1))"` leaves the operands. I’d validate their number and preserve their boundaries. If I parse more than once in a function I’d initialize a local OPTIND to one for each pass.

**Follow-up — What if the interface needs long options?**

Builtin getopts handles short options. I’d use a deliberate case parser or an appropriate CLI library.

*P0 · References:* Documentation-based · [Bash · getopts](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b209"></a>
### 18. How would you enforce a required environment without silently choosing production?

**Interview answer**

I’d use a required-value check such as `${TARGET:?target required}` in a standalone noninteractive script before doing work, then validate the value against an explicit allowlist. An empty or misspelled target must fail before credential lookup or deployment. In a sourced function I’d prefer an explicit conditional and return so the caller controls recovery.

**Follow-up — Does nounset catch an empty value?**

No. A variable can be set to an empty string.

*P0 · References:* Documentation-based · [Bash · parameter expansion](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b210"></a>
### 19. How do you extract a filename or remove an extension in Bash?

**Interview answer**

For a known path I can use `${path##*/}` to remove the longest leading pattern ending in a slash. Then `${name%.*}` removes the shortest matching suffix starting at a dot. That preserves earlier dots in a release name. I’d define what trailing slashes, dotfiles and compound extensions mean before using this to name artifacts.

**Follow-up — How does the double percent form differ?**

It removes the longest matching suffix. For a.tar.gz it can remove both extensions.

*P1 · References:* Documentation-based · [Bash · parameter expansion](https://man7.org/linux/man-pages/man1/bash.1.html) · [basename(1)](https://man7.org/linux/man-pages/man1/basename.1.html) · [dirname(1)](https://man7.org/linux/man-pages/man1/dirname.1.html)

<a name="b213"></a>
### 20. How would you validate and extract parts of a release tag?

**Interview answer**

For a tag shaped like v12.34 I’d store `^v([0-9]+)\.([0-9]+)$` in a regex variable and use `[[ $tag =~ $re ]]`. I’d copy the captures from BASH_REMATCH immediately after success. Anchoring both ends rejects extra text. For full semantic version rules I’d use a proper version library and test pre-release cases.

**Follow-up — Why leave the regex expansion unquoted there?**

Quoting the whole right-hand value makes it literal in modern Bash.

*P0 · References:* Documentation-based · [Bash · regular expression](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b215"></a>
### 21. When would you quote the delimiter of a here-document?

**Interview answer**

I’d quote the delimiter when generating literal configuration or a script for another interpreter. That prevents the current shell from expanding variables and command substitutions in the body. An unquoted delimiter is useful for intentional local expansion of trusted values. I’d verify which stage owns each substitution and use a real serializer when the destination requires escaping.

**Follow-up — How does a here-string differ?**

It supplies one expanded string with a newline appended.

*P1 · References:* Documentation-based · [Bash · here documents](https://man7.org/linux/man-pages/man1/bash.1.html)

**Advanced**

<a name="b308"></a>
### 22. How can two functions accidentally change the same variable despite local declarations?

**Interview answer**

Bash functions use dynamic scoping. A helper can see the caller’s local variable if the helper has no closer binding of that name. A helper that assigns result might silently replace its caller’s result. I’d declare scratch state in each function and use explicit data interfaces. For a nameref I’d control which variable names are allowed and avoid collisions.

**Follow-up — Would a subshell protect the variable?**

It isolates that state change, but it also prevents intended changes from reaching the caller.

*P2 · References:* Documentation-based · [Bash · local](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="topic-3"></a>
## 3. Conditions, loops and functions

**Basic**

<a name="b112"></a>
### 23. Why choose case over a chain of if statements for a deployment target?

**Interview answer**

When I’m matching one value against a small set of alternatives, case gives me a clear allowlist. I’d have explicit arms for test and staging, put production behind its own approval path and reject everything else. Pattern order matters because an ordinary arm ending in two semicolons stops after the first match. A broad wildcard belongs last.

**Follow-up — Could you use it for an arbitrary range of numbers?**

I’d use an arithmetic comparison after validating numeric input.

*P0 · References:* Documentation-based · [Bash · case](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b113"></a>
### 24. When do you use single brackets, double brackets or arithmetic parentheses?

**Interview answer**

Single brackets invoke a test command, so each operator and operand must be a separate argument. Double brackets are a Bash conditional construct with pattern and regex support and safer handling of unquoted operands. For integer comparisons I’d use arithmetic syntax after validating the input. In a script that must run under sh, I’d stick to portable test forms.

**Follow-up — Why does `[ "$x"="yes" ]` misbehave?**

The middle is one nonempty string. Spaces around the comparison operator matter.

*P0 · References:* Documentation-based · [Bash · test](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b115"></a>
### 25. How do you choose between for, while and until?

**Interview answer**

I use for when I already have a list, such as an array of approved services. I use while to consume a stream or continue while a check succeeds. Until expresses waiting for a success. For a deployment readiness check I’d give every attempt a timeout and stop at an overall deadline so a broken dependency can’t hold an executor forever.

**Follow-up — What if the check fails because the credentials are invalid?**

Stop and report that permanent failure instead of waiting for readiness.

*P0 · References:* Documentation-based · [Bash · for name](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b116"></a>
### 26. When would you use break or continue in a batch job?

**Interview answer**

I use continue to skip a record I can account for, such as an already processed build ID. I use break when the rest of the work is unsafe, for example if the destination has changed. I’d keep a record of processed, skipped and failed items. Leaving a loop is a control decision, so I still set the final job status explicitly.

**Follow-up — Does break exit the whole script?**

By default it exits the innermost enclosing loop. Execution then continues after it.

*P1 · References:* Documentation-based · [Bash · while](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b117"></a>
### 27. What belongs in a Bash function, and how do you get a result back?

**Interview answer**

I’d give a function one responsibility such as validating a manifest. Its arguments are positional parameters while it runs. I use local variables for scratch state, return a status for success or failure and reserve stdout for the value a caller needs. For example a version reader should emit just the version, with any explanation on stderr.

**Follow-up — Why not return a version number directly?**

A shell return status is a small integer. It cannot represent arbitrary text or a full application result.

*P0 · References:* Documentation-based · [Bash · shell functions](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b118"></a>
### 28. What’s the difference between return and exit in a shared script?

**Interview answer**

Return ends the current function or a sourced file and hands a status to its caller. Exit ends the current shell environment. In a library I’d return an error so the deployment wrapper can close resources, report context and decide whether to stop. An exit inside a sourced helper could terminate the caller unexpectedly.

**Follow-up — What happens in a subshell?**

An exit there ends that subshell. Its parent can inspect the status and continue.

*P0 · References:* Documentation-based · [Bash · return](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="topic-4"></a>
## 4. Exit status, streams and pipeline failure handling

**Basic**

<a name="b104"></a>
### 29. How should a deployment script handle exit status?

**Interview answer**

I treat an exit code as part of the command’s interface. Zero normally means success, but a nonzero value may describe an expected outcome. I test the command directly or capture its status immediately before another command overwrites it.

For grep, a missing match returns one and a normal execution error returns two in GNU grep. I’d allow a missing optional marker, while a read error should fail the step.

**Follow-up — What can quiet grep hide?**

GNU grep with -q can return success after finding a match even if an error occurred.

*P0 · References:* Documentation-based · [Bash · pipefail](https://man7.org/linux/man-pages/man1/bash.1.html) · [grep(1)](https://man7.org/linux/man-pages/man1/grep.1.html)

<a name="b105"></a>
### 30. How do stdout and stderr affect a CI pipeline?

**Interview answer**

Standard output usually carries results, while standard error carries diagnostics. A normal pipe connects stdout to the next command’s input. If I mix diagnostics into structured data I can break the consumer even though the producer succeeded.

For a script returning JSON I’d send progress messages to stderr, validate the result separately and preserve both streams with appropriate redaction in CI.

**Follow-up — What does 2>&1 mean?**

Duplicate the current destination of descriptor 1 onto descriptor 2 at this point in the redirections.

*P0 · References:* Documentation-based · [Bash · redirections](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b122"></a>
### 31. What’s the difference between overwrite, append and tee?

**Interview answer**

A normal `>` opens the destination for writing and usually truncates it. `>>` appends. Tee can copy the stream to a file while also forwarding it. For a job log I might choose append with a run identifier. For an artifact I’d stage a fresh file and validate it before publication. I’d check write failures in either case.

**Follow-up — Does tee automatically capture stderr?**

No. By default it receives only the stream connected to its stdin.

*P0 · References:* Documentation-based · [Bash · redirections](https://man7.org/linux/man-pages/man1/bash.1.html) · [tee(1)](https://man7.org/linux/man-pages/man1/tee.1.html)

**Intermediate**

<a name="b201"></a>
### 32. How do you prevent a failed build from looking green through tee?

**Interview answer**

By default Bash returns the last pipeline stage’s status. A successful logger can therefore hide a failed build. I’d use pipefail where appropriate and capture PIPESTATUS immediately when I need to distinguish producer and logger failures.

A failing build and a full log disk require different fixes. I’d keep both statuses, preserve the first useful error and stop promotion if either mandatory step failed.

**Follow-up — Which failure does pipefail return?**

The rightmost nonzero status by pipeline position, or zero when all stages succeed.

*P0 · References:* Documentation-based · [Bash · pipefail](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b202"></a>
### 33. Would you use set -e in every automation script?

**Interview answer**

I treat errexit as a guardrail with context-dependent exceptions. Commands used as conditions, some AND or OR list elements and most nonfinal pipeline elements can behave differently. I still handle critical failures explicitly and define which outcomes are acceptable.

If a migration fails, I’d stop promotion in an explicit branch and record the migration state. An automatic shell exit cannot decide whether partial changes are safe to retry.

**Follow-up — Does an ERR trap catch everything?**

No. Many of the same conditional exceptions apply.

*P0 · References:* Documentation-based · [Bash · errexit](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b205"></a>
### 34. How do you capture output and still notice failure?

**Interview answer**

I separate declaring a local variable from assigning a command substitution. An assignment-only command takes the status of its last substitution, while a declaration builtin can mask it. I test the assignment and handle failure immediately.

In a release lookup I’d stop if the command fails and separately validate that a successful lookup returned a nonempty version. A zero exit code alone is insufficient for that contract.

**Follow-up — Does command substitution preserve trailing newlines?**

It removes trailing newlines. Internal newlines survive in the value.

*P1 · References:* Documentation-based · [Bash · command substitution](https://man7.org/linux/man-pages/man1/bash.1.html) · [SC2155](https://www.shellcheck.net/wiki/SC2155)

<a name="b219"></a>
### 35. Why does the quoting of a trap handler matter?

**Interview answer**

Double quotes can expand a value when I register the handler. A single-quoted action defers expansion until it runs. I often register a named cleanup function so the timing is explicit. I’d check that the resource variable is still in scope and refers to the original owned path at exit. A late expansion of a reused variable can be just as dangerous.

**Follow-up — What if the variable was local to a function that has returned?**

An EXIT handler running later cannot depend on that local still existing.

*P1 · References:* Documentation-based · [Bash · trap](https://man7.org/linux/man-pages/man1/bash.1.html) · [SC2064](https://www.shellcheck.net/wiki/SC2064)

**Advanced**

<a name="b301"></a>
### 36. Why is a counter zero after a pipeline reads ten records?

**Interview answer**

By default, Bash normally runs pipeline stages in subshell environments. A loop in the last stage can update a copy of my variable and then exit. I’d redirect a file directly into the loop if the loop needs to update the current shell.

For a generated stream, process substitution can keep the consumer local. I’d handle producer failure separately because the loop’s return status alone cannot establish that the producer finished successfully.

**Follow-up — What about lastpipe?**

With that option enabled and job control off, Bash can run the last pipeline stage in the current shell.

*P1 · References:* Documentation-based · [Bash · lastpipe](https://man7.org/linux/man-pages/man1/bash.1.html) · [SC2030](https://www.shellcheck.net/wiki/SC2030)

<a name="b305"></a>
### 37. How do shell options affect command substitutions?

**Interview answer**

I check the actual interpreter and options. In ordinary non-POSIX Bash, a command substitution normally clears errexit unless inherit_errexit is enabled. A failed command followed by a successful print inside the substitution can therefore leave a successful outer assignment.

I’d make the producer return failure explicitly and then validate its output. For release metadata I’d test both a failed lookup and a misleading fallback string under the runner’s exact shell.

**Follow-up — Will pipefail fix this case?**

It changes pipeline status. It cannot automatically handle an unrelated sequence of commands.

*P2 · References:* Documentation-based · [Bash · command substitution](https://man7.org/linux/man-pages/man1/bash.1.html) · [Bash 5.2 on Debian](https://manpages.debian.org/bookworm/bash/bash.1.en.html)

<a name="b306"></a>
### 38. Why can a helper function change behavior when you put it inside an if?

**Interview answer**

Bash suppresses errexit in conditional tests. Calling a function in one of those contexts can suppress it throughout that function’s body. An unsuccessful check followed by a successful print can therefore return success to the if. I’d make critical steps propagate their failures explicitly, then test the helper both directly and as a condition. That keeps its contract independent of the caller.

**Follow-up — Does enabling set -e again inside the helper fix this?**

It cannot force the ignored context to honor errexit for those commands.

*P1 · References:* Documentation-based · [Bash · ERR](https://man7.org/linux/man-pages/man1/bash.1.html) · [SC2310](https://www.shellcheck.net/wiki/SC2310)

<a name="topic-5"></a>
## 5. Text processing, input files and large datasets

**Basic**

<a name="b108"></a>
### 39. When would you choose grep, sed or awk?

**Interview answer**

I choose by the shape of the task. Grep selects matching records, sed applies stream edits and awk handles fields and aggregation. I’d first confirm whether the input is a simple line format or structured data requiring a parser.

For whitespace-separated service and status fields, I’d use awk to count failures by service. I wouldn’t split arbitrary JSON or quoted CSV on punctuation because valid values can contain it.

**Follow-up — What do you test first?**

A small fixture with malformed, empty and representative successful records.

*P1 · References:* Original on a reported topic · [awk(1p)](https://man7.org/linux/man-pages/man1/awk.1p.html) · [grep(1)](https://man7.org/linux/man-pages/man1/grep.1.html) · [sed(1)](https://man7.org/linux/man-pages/man1/sed.1.html) · [E8](../research/INTERVIEW-EXPERIENCES.md#e8)

<a name="b121"></a>
### 40. Why do you often use printf in automation instead of echo?

**Interview answer**

I want the format and the data to be separate. With `printf '%s\n' "$message"` a leading dash, percent sign or backslash in the value won’t become a formatting instruction. Echo options and escape behavior vary across shells. For a report I’d use a fixed format for fields and a format-aware encoder if the destination is JSON.

**Follow-up — What’s wrong with using a variable as the format?**

Its percent sequences and escapes may change the output unexpectedly.

*P0 · References:* Documentation-based · [Bash · printf](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b125"></a>
### 41. How would you search for a literal build ID in a set of log files?

**Interview answer**

I’d restrict the directory and time window, then use a fixed-string search like `grep -F -- "$build" sample.log`. The fixed-string flag matters for IDs containing dots or brackets. For nested directories I’d select candidate files with find and pass paths as arguments. I’d distinguish a genuine no-match from an unreadable input before reporting the deployment absent.

**Follow-up — Why quote a find pattern like '*.log'?**

The pattern should reach find unchanged so it is applied during traversal.

*P0 · References:* Original on a reported topic · [Bash · pathname expansion](https://man7.org/linux/man-pages/man1/bash.1.html) · [grep(1)](https://man7.org/linux/man-pages/man1/grep.1.html) · [find(1)](https://man7.org/linux/man-pages/man1/find.1.html) · [E23](../research/INTERVIEW-EXPERIENCES.md#e23)

<a name="b126"></a>
### 42. When should you use grep -F or grep -E?

**Interview answer**

I’d use fixed strings for a literal request ID. I’d use extended regular expressions when I need structure, for instance a three-digit server error in a known field. I’d test a valid match, a near miss and a malformed line. If fields matter I’d parse them explicitly because a status-like number in a URL can create a false positive.

**Follow-up — What does grep -c count?**

It counts selected lines per input file. Multiple matches on one line still count once.

*P1 · References:* Documentation-based · [grep(1)](https://man7.org/linux/man-pages/man1/grep.1.html) · [Bash · regular expression](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b127"></a>
### 43. How would you explain different line, character and byte counts for the same input?

**Interview answer**

I’d clarify the unit before writing the command. GNU wc -l counts newline characters, -c counts bytes and -m counts characters under the active locale. A last record without a newline can be missed by the line count. In UTF-8 a visible letter can occupy several bytes. I’d test a non-ASCII sample and an unterminated last record.

**Follow-up — Can you apply this directly to a word processor document?**

First extract actual text with an approved parser for that document format.

*P1 · References:* Original on a reported topic · [wc(1)](https://man7.org/linux/man-pages/man1/wc.1.html) · [Bash · printf](https://man7.org/linux/man-pages/man1/bash.1.html) · [E24](../research/INTERVIEW-EXPERIENCES.md#e24)

<a name="b128"></a>
### 44. When is cut enough and when would you switch to awk or a parser?

**Interview answer**

For consistently delimited plain records I’d use cut to select fields. For aligned text with changing runs of whitespace I’d use awk’s default field handling. An exported CSV containing quoted commas or embedded newlines needs a real CSV parser. I’d test a missing field and a quoted delimiter before trusting an operational report.

**Follow-up — What can go wrong with cut on a line with no delimiter?**

Without its suppression option the whole line can pass through.

*P1 · References:* Documentation-based · [cut(1)](https://man7.org/linux/man-pages/man1/cut.1.html) · [awk(1p)](https://man7.org/linux/man-pages/man1/awk.1p.html)

<a name="b129"></a>
### 45. How would you use sed to inspect a configuration without editing it?

**Interview answer**

I’d start with a trusted sample and restrict what I print. For example `sed -n '2,5p' sample.conf` prints a known range without the default output of every line. For a proposed change I’d produce a separate candidate, review the diff privately and validate it with the application. I’d keep sensitive lines out of CI logs.

**Follow-up — Why might sed print a matching line twice?**

An explicit print plus the default print can both emit it.

*P1 · References:* Documentation-based · [sed(1)](https://man7.org/linux/man-pages/man1/sed.1.html) · [awk(1p)](https://man7.org/linux/man-pages/man1/awk.1p.html)

**Intermediate**

<a name="b203"></a>
### 46. How would you read a file without damaging whitespace or backslashes?

**Interview answer**

For ordinary text I’d use a loop with `IFS= read -r line` and redirect the file into the loop. Empty IFS prevents trimming and -r keeps backslashes literal. I also decide whether to accept a final record without a newline.

For configuration imports I’d test a leading space, a blank line, a backslash and an unterminated final line. If the format allows the last one I’d explicitly handle the remaining nonempty value.

**Follow-up — Can this preserve arbitrary binary data?**

No. Shell variables cannot store embedded NUL bytes.

*P0 · References:* Documentation-based · [SC2162](https://www.shellcheck.net/wiki/SC2162) · [Bash · word splitting](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b204"></a>
### 47. How would you process filenames containing spaces and newlines?

**Interview answer**

I’d preserve filename boundaries end to end. When possible I’d ask find to pass names directly to a command using its exec action. For a pipeline between compatible tools I’d use a NUL-delimited producer and consumer. Newlines can be part of a valid filename.

I’d test the workflow with a leading dash, spaces and a newline in a disposable directory. The receiving program still needs to handle options safely.

**Follow-up — Why avoid parsing ls?**

Its display is meant for people and cannot reliably preserve arbitrary filename boundaries.

*P1 · References:* Documentation-based · [find(1)](https://man7.org/linux/man-pages/man1/find.1.html) · [xargs(1)](https://man7.org/linux/man-pages/man1/xargs.1.html) · [Bash · associative](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b211"></a>
### 48. How would you group failed requests by service with an associative array?

**Interview answer**

For a small, known set of service names I’d use `declare -A counts` and update the count for the validated key. I’d treat missing counts as zero and define an output order separately. If distinct keys can grow with every request I’d move aggregation to a bounded tool. I’d also keep malformed records out of the totals and report them.

**Follow-up — Can you rely on insertion order?**

No. Produce a sorted report explicitly when reproducible output matters.

*P1 · References:* Documentation-based · [Bash · associative](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b212"></a>
### 49. How do you choose between mapfile and a read loop?

**Interview answer**

For a small release manifest, `mapfile -t rows < manifest` gives one array element per line without the newline. That’s convenient for indexed checks and repeated passes. For a large stream I’d use a read loop or a streaming parser to bound memory. Either way I’d define how blank records and a missing final newline should be handled.

**Follow-up — Does a successful mapfile prove the upstream producer succeeded?**

No. A separately running producer needs its own status check.

*P1 · References:* Documentation-based · [Bash · mapfile](https://man7.org/linux/man-pages/man1/bash.1.html) · [SC2162](https://www.shellcheck.net/wiki/SC2162)

<a name="b214"></a>
### 50. How would you make an empty input directory safe for a batch job?

**Interview answer**

With default Bash globbing, an unmatched pattern may survive as literal text. I’d enable nullglob in a confined scope, collect matches into an array and check its length before invoking a tool. I’d decide whether zero inputs is a valid no-op or a failed prerequisite. Some tools switch to stdin when given no paths, which can hang an unattended job.

**Follow-up — When is failglob more suitable?**

When any unmatched required pattern should stop expansion with an error.

*P1 · References:* Documentation-based · [Bash · nullglob](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b216"></a>
### 51. How would you keep a command inside a read loop from consuming the rest of the input?

**Interview answer**

I’d give the loop its own descriptor, for example reading with `read -r -u 3` while descriptor 3 points at the manifest. The child can then use standard input independently. If a command such as ssh needs no input I can also disable its stdin. I’d test three records and verify the last one actually ran.

**Follow-up — When would redirecting stdin away be wrong?**

When the child legitimately needs a payload. Separate channels instead.

*P0 · References:* Documentation-based · [Bash · file descriptors](https://man7.org/linux/man-pages/man1/bash.1.html) · [SSH client](https://man.openbsd.org/ssh) · [SC2095](https://www.shellcheck.net/wiki/SC2095)

<a name="b228"></a>
### 52. How would you make a text report reproducible across build agents?

**Interview answer**

I’d fix the input schema, time zone and locale for every stage that depends on them. For a bytewise report I’d use a C locale for sorting and grouping and define tie-breaking for equal counts. I’d validate a small fixture with duplicates, mixed case and numbers. Setting a variable on only the first command of a pipeline may leave later stages unchanged.

**Follow-up — When would you avoid bytewise sorting?**

When the user needs a particular language’s collation rules.

*P1 · References:* Documentation-based · [grep(1)](https://man7.org/linux/man-pages/man1/grep.1.html) · [sort(1)](https://man7.org/linux/man-pages/man1/sort.1.html) · [uniq(1)](https://man7.org/linux/man-pages/man1/uniq.1.html) · [env(1)](https://man7.org/linux/man-pages/man1/env.1.html)

<a name="b229"></a>
### 53. How would you rank the largest files while handling unusual names?

**Interview answer**

I’d ask whether the interviewer wants allocated space or logical length. For logical bytes GNU find can emit size and filename as one NUL-terminated record. I’d sort those records numerically in descending order with GNU sort -z and display names through a safe renderer. I’d bound the scan to the intended filesystem and report traversal errors before claiming the list is complete.

**Follow-up — Why avoid parsing ls -l?**

Display formatting, locale and embedded newlines make it unreliable as a machine interface.

*P1 · References:* Original on a reported topic · [find(1)](https://man7.org/linux/man-pages/man1/find.1.html) · [stat(1)](https://man7.org/linux/man-pages/man1/stat.1.html) · [sort(1)](https://man7.org/linux/man-pages/man1/sort.1.html) · [E24](../research/INTERVIEW-EXPERIENCES.md#e24)

**Advanced**

<a name="b304"></a>
### 54. How would you find the most active clients in a 100 GB access log?

**Interview answer**

First I’d verify the client field, proxy behavior, rotation boundary and whether the count must be exact. The memory requirement depends on the number of unique clients. With bounded cardinality I’d stream counts in awk. If distinct keys could exhaust memory I’d external-sort extracted keys, group adjacent duplicates, then rank by numeric count.

I’d run against a protected copy with a scratch quota and compare totals with a small known fixture. Sorting the live log on a busy node could make the incident worse.

**Follow-up — Why sort before uniq?**

It groups only adjacent equal records.

*P2 · References:* Adapted report · [awk(1p)](https://man7.org/linux/man-pages/man1/awk.1p.html) · [sort(1)](https://man7.org/linux/man-pages/man1/sort.1.html) · [uniq(1)](https://man7.org/linux/man-pages/man1/uniq.1.html) · [E5](../research/INTERVIEW-EXPERIENCES.md#e5) · [env(1)](https://man7.org/linux/man-pages/man1/env.1.html)

<a name="b318"></a>
### 55. How would you handle a directory tree too large for a single command line?

**Interview answer**

Expanding all paths in the shell risks excessive memory and a launch failure at the system argument limit. I’d use find with a batched exec action, or a NUL-delimited stream into a compatible xargs, and bound concurrency. I’d verify behavior for no matches and account for every batch’s failures. If individual outcomes matter, I’d record a per-item manifest.

**Follow-up — Do you get each child’s exact exit code from xargs?**

Generally no. Its aggregate status has its own meaning. Capture per-item details separately.

*P1 · References:* Documentation-based · [find(1)](https://man7.org/linux/man-pages/man1/find.1.html) · [xargs(1)](https://man7.org/linux/man-pages/man1/xargs.1.html) · [execve(2)](https://man7.org/linux/man-pages/man2/execve.2.html)

<a name="b323"></a>
### 56. How would you reconcile two very large sorted manifests without loading them into memory?

**Interview answer**

I’d agree on a stable unique key, normalize both inputs under the same locale and verify sort order. For newline-safe identifiers I can use comm to stream left-only, right-only and shared records. I’d check for duplicates separately if multiplicity matters. I’d preserve both original files and compare counts before treating missing entries as evidence of lost data.

**Follow-up — Does comm exit nonzero just because the lists differ?**

Normally no. Inspect its output and treat operational failure separately.

*P1 · References:* Documentation-based · [sort(1)](https://man7.org/linux/man-pages/man1/sort.1.html) · [comm(1)](https://man7.org/linux/man-pages/man1/comm.1.html) · [env(1)](https://man7.org/linux/man-pages/man1/env.1.html)

<a name="topic-6"></a>
## 6. Filesystem safety, locking and script testing

**Basic**

<a name="b130"></a>
### 57. How would you protect a temporary report created by a script?

**Interview answer**

I’d choose a private working directory, set a restrictive creation mask for the job and use mktemp to create an unpredictable file or directory. I’d check creation succeeded before writing and restrict cleanup to resources the job actually owns. For a report containing customer data I’d also set a retention limit and avoid exposing it as a public CI artifact.

**Follow-up — Does changing umask fix an existing report?**

No. The mask affects creation. Existing permissions need separate review.

*P0 · References:* Documentation-based · [Bash · umask](https://man7.org/linux/man-pages/man1/bash.1.html) · [mktemp(1)](https://man7.org/linux/man-pages/man1/mktemp.1.html)

<a name="b114"></a>
### 58. How would you check a configuration file before a release?

**Interview answer**

I’d check the expected path, use `[[ -f $config && -r $config ]]` for an ordinary readable file and add a nonempty check if an empty config is invalid. Those are helpful diagnostics. I’d still handle failure when the application opens it and validate the content with the actual parser. A nonempty file can hold an error page or stale data.

**Follow-up — What about symlinks?**

Most file tests follow the target. Use `-L` to test the link itself.

*P0 · References:* Documentation-based · [Bash · conditional expressions](https://man7.org/linux/man-pages/man1/bash.1.html)

**Intermediate**

<a name="b206"></a>
### 59. How do you stop two scheduled jobs from overlapping?

**Interview answer**

For a single host I’d use a lock held for the full critical section. With flock I can choose a bounded wait or a nonblocking attempt and report contention separately. I’d also make the operation repeatable in case the first run finishes only part of its work.

For a backup I’d record whether a run succeeded, failed or skipped because another copy was active. I’d alert if repeated skips threaten the recovery objective.

**Follow-up — Is a local lock enough for replicas on different machines?**

No. Use a coordinated lease or a scheduler with the required scope.

*P1 · References:* Documentation-based · [flock(1)](https://man7.org/linux/man-pages/man1/flock.1.html) · [crontab(5)](https://man7.org/linux/man-pages/man5/crontab.5.html)

<a name="b222"></a>
### 60. How do you publish a generated report without exposing a half-written file?

**Interview answer**

I’d create a private temporary file in the destination directory, check the writer’s status, validate the content and permissions, then rename it over the target on the same filesystem. Readers opening the name see a complete version. I’d retain a known-good copy and clean up the candidate on failure. For crash durability I’d require stronger storage guarantees.

**Follow-up — Why avoid a generic temporary directory for the last move?**

A cross-filesystem move can turn into a copy and removal.

*P1 · References:* Documentation-based · [mktemp(1)](https://man7.org/linux/man-pages/man1/mktemp.1.html) · [mv(1)](https://man7.org/linux/man-pages/man1/mv.1.html) · [rename(2)](https://man7.org/linux/man-pages/man2/rename.2.html)

<a name="b230"></a>
### 61. What checks would you require before merging a Bash deployment change?

**Interview answer**

I’d parse it with the intended shell, run ShellCheck in the right dialect and test the observable contract in isolation. My fixtures would include a valid run, no input, unusual names, a failed dependency and a failed output write. I’d verify side effects as well as exit status. A test job should have no production credentials or live deployment target.

**Follow-up — What does bash -n miss?**

Runtime command lookup, data-dependent failures and most side effects need actual tests.

*P1 · References:* Documentation-based · [ShellCheck](https://github.com/koalaman/shellcheck) · [Bash 5.2 on Debian](https://manpages.debian.org/bookworm/bash/bash.1.en.html) · [Bats tests](https://bats-core.readthedocs.io/en/stable/writing-tests.html)

**Advanced**

<a name="b302"></a>
### 62. How would you make cleanup safe after a failed script?

**Interview answer**

I’d create a private temporary resource, verify creation and register cleanup for the exact resource I own. I’d preserve the original exit status so a cleanup error cannot disguise the main failure. I’d make cleanup safe to repeat and handle termination deliberately.

For a report export, the previous good report stays visible until a complete replacement is validated. A failed run leaves the prior output intact and records any cleanup problem.

**Follow-up — Will an EXIT trap always run?**

No. A forced kill or machine failure can prevent cleanup. Plan stale-resource recovery.

*P1 · References:* Documentation-based · [Bash · trap](https://man7.org/linux/man-pages/man1/bash.1.html) · [mktemp(1)](https://man7.org/linux/man-pages/man1/mktemp.1.html) · [SC2064](https://www.shellcheck.net/wiki/SC2064)

<a name="b313"></a>
### 63. A wrapper exited. How could a child keep its lock alive?

**Interview answer**

A lock taken through flock can remain associated with the same open file description inherited by descendants. A background helper that keeps that descriptor can extend the lock beyond the intended critical section. I’d inspect the descriptor lifetime and decide whether the helper belongs inside the protected work. I’d close the inherited copy only for helpers that must operate outside it.

**Follow-up — Why not unlink the lock path?**

A replacement path can refer to another inode and admit a second writer.

*P2 · References:* Documentation-based · [flock(1)](https://man7.org/linux/man-pages/man1/flock.1.html) · [flock(2)](https://man7.org/linux/man-pages/man2/flock.2.html) · [Bash · file descriptors](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b319"></a>
### 64. Why is a successful path check insufficient before a sensitive file operation?

**Interview answer**

The object named by a path can change after I check it. A shared writable directory introduces a race even if my variable is perfectly quoted. I’d prefer private directories with trusted ownership, controlled temporary creation and operations tied to an already opened object. For adversarial path handling I’d switch to a helper with appropriate filesystem APIs instead of chaining shell tests.

**Follow-up — Does resolving a symlink once close the race?**

No. Another lookup can observe changed directory entries.

*P2 · References:* Documentation-based · [find(1)](https://man7.org/linux/man-pages/man1/find.1.html) · [rename(2)](https://man7.org/linux/man-pages/man2/rename.2.html) · [stat(1)](https://man7.org/linux/man-pages/man1/stat.1.html)

<a name="b321"></a>
### 65. How would you test a destructive wrapper without giving it a real target?

**Interview answer**

I’d isolate it in a temporary directory with no production credentials or network dependency. I’d substitute an approved fake executable that records exact argument boundaries and returns controlled statuses. In Bats I’d use run and assert status, output and recorded calls separately. I’d prove invalid input never reaches the fake and failed work never produces a success marker.

**Follow-up — What if the script uses an absolute production path?**

PATH substitution cannot intercept it. Refactor the dependency boundary or use an isolated image.

*P1 · References:* Documentation-based · [Bats tests](https://bats-core.readthedocs.io/en/stable/writing-tests.html) · [ShellCheck](https://github.com/koalaman/shellcheck) · [Bash · command -v](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="topic-7"></a>
## 7. Background jobs, concurrency, deadlines and retry

**Basic**

<a name="b106"></a>
### 66. What does $! tell you after starting a background job?

**Interview answer**

In Bash it gives the PID associated with the most recently backgrounded job. I save it immediately because another launch can replace it. Starting successfully tells me very little about whether the work completed.

For two independent package checks, I’d save each PID, wait for each explicitly and report the status for each package. That keeps a failed background check from being hidden by a successful foreground step.

**Follow-up — Is $? the same value?**

No. It records the most recent foreground pipeline status.

*P0 · References:* Adapted report · [Bash · positional parameters](https://man7.org/linux/man-pages/man1/bash.1.html) · [E5](../research/INTERVIEW-EXPERIENCES.md#e5)

**Intermediate**

<a name="b220"></a>
### 67. How do you implement a deadline without calling every failure a timeout?

**Interview answer**

For a bounded external check I’d use GNU timeout with a documented limit and capture its status immediately. A normal deadline expiry commonly returns 124. I’d also record elapsed time and whether the wrapper could launch the program. I’d keep a separate budget for the entire job, including cleanup, and preserve evidence if work could still be running elsewhere.

**Follow-up — Does a timeout undo work already submitted?**

No. Query the destination before retrying any change.

*P0 · References:* Documentation-based · [timeout(1)](https://man7.org/linux/man-pages/man1/timeout.1.html) · [Bash · exit status](https://man7.org/linux/man-pages/man1/bash.1.html) · [signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html)

<a name="b221"></a>
### 68. What makes a retry loop safe enough for deployment automation?

**Interview answer**

I’d classify failures, cap attempts and total time, and back off with jitter to avoid synchronized retries. For an operation that creates a resource I need an idempotency key or a way to confirm the previous result. A lost response can mean the operation already succeeded. Invalid input or an authorization error generally deserves immediate action instead of another attempt.

**Follow-up — What would you log?**

The operation ID, attempt, elapsed time and sanitized error class, without tokens or sensitive payloads.

*P1 · References:* Documentation-based · [Bash · until](https://man7.org/linux/man-pages/man1/bash.1.html) · [sleep(1)](https://man7.org/linux/man-pages/man1/sleep.1.html) · [HTTP idempotence](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2)

**Advanced**

<a name="b303"></a>
### 69. How would you run checks concurrently without losing failures?

**Interview answer**

I’d bound concurrency to protect the dependency, set deadlines and keep a mapping from each background PID to its target. I’d collect individual statuses with wait and handle timeout separately. I’d also account for cancellation so work does not continue after a job is abandoned.

For a set of approved health checks I’d report per-target failures and an overall status. I’d retry only transient, safe requests with a cap and delay.

**Follow-up — Why not a bare wait?**

In Bash a no-argument wait can return zero after all jobs complete, hiding individual failures.

*P1 · References:* Original on a reported topic · [Bash · wait](https://man7.org/linux/man-pages/man1/bash.1.html) · [timeout(1)](https://man7.org/linux/man-pages/man1/timeout.1.html) · [E2](../research/INTERVIEW-EXPERIENCES.md#e2)

<a name="b309"></a>
### 70. How do you prove that a process substitution finished successfully?

**Interview answer**

The consumer’s status describes its own work. It can happily read partial output from a producer that later fails. For a release manifest I’d first generate a private staged file and check the producer status, then validate and consume it. If streaming is essential I’d explicitly track the producer, close unused descriptors and wait for it before accepting results.

**Follow-up — Does pipefail cover the producer in a process substitution?**

No. It is separate from the foreground pipeline’s list of stages.

*P1 · References:* Documentation-based · [Bash · process substitution](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b310"></a>
### 71. When would you use a Bash coprocess, and when would you avoid one?

**Interview answer**

A coprocess gives the shell an asynchronous command with input and output descriptors. It can be useful for a small line-based exchange with a trusted tool. I’d define framing, flush behavior, cancellation and when each end closes. If both sides write more than their peer reads, buffering can stall both. For a complex protocol I’d use a language with stronger I/O abstractions.

**Follow-up — Why save its PID promptly?**

I need a stable handle for waiting even if the coprocess finishes and Bash unsets its variables.

*P2 · References:* Documentation-based · [Bash · coproc](https://man7.org/linux/man-pages/man1/bash.1.html) · [pipe(7)](https://man7.org/linux/man-pages/man7/pipe.7.html)

<a name="b311"></a>
### 72. How would you build a bounded worker pool on a Bash 5.2 runner?

**Interview answer**

I’d maintain a map of owned PIDs to task IDs, launch only up to a fixed limit, then use `wait -n -p finished` with the relevant children to free a slot. I’d handle nonzero status explicitly and check that a completion ID was assigned before reading it. Finally I’d drain the remaining workers and fail the job if required work failed.

**Follow-up — What if an older runner lacks that wait option?**

Require a compatible version or wait on recorded PIDs individually and accept less efficient scheduling.

*P1 · References:* Documentation-based · [Bash · wait -n](https://man7.org/linux/man-pages/man1/bash.1.html) · [Bash 5.2 on Debian](https://manpages.debian.org/bookworm/bash/bash.1.en.html)

<a name="b312"></a>
### 73. How would you handle cancellation while waiting for several child processes?

**Interview answer**

I’d stop launching new work, mark cancellation, request orderly termination of only the children I own, then collect their statuses within a deadline. A trapped signal can interrupt the wait builtin before a child has exited. I’d keep cancellation distinct from a failed task. If descendants can detach I’d rely on supervisor-level containment and reconcile external work separately.

**Follow-up — Why avoid signalling the entire process group blindly?**

It may include the invoking shell or unrelated jobs sharing that group.

*P2 · References:* Documentation-based · [Bash · signals](https://man7.org/linux/man-pages/man1/bash.1.html) · [signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html)

<a name="b322"></a>
### 74. How would you allocate time across a deployment pipeline that has a strict deadline?

**Interview answer**

I’d reserve time for cancellation and verification, then give each call a limit within the remaining overall budget. A timeout per attempt can still exceed the service window once queuing and retries are included. I’d use an outer runner deadline as a final guard, record the last acknowledged action and check the destination before deciding whether a timed-out change is safe to repeat.

**Follow-up — Should a cancellation look like a normal transient failure?**

No. It needs separate reporting and must stop automatic retries.

*P2 · References:* Documentation-based · [Bash · SECONDS](https://man7.org/linux/man-pages/man1/bash.1.html) · [timeout(1)](https://man7.org/linux/man-pages/man1/timeout.1.html) · [Jenkins timeout](https://www.jenkins.io/doc/pipeline/steps/workflow-basic-steps/) · [HTTP idempotence](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2)

<a name="topic-8"></a>
## 8. Health checks and release gates

**Intermediate**

<a name="b223"></a>
### 75. How would you check a JSON response in a release gate?

**Interview answer**

I’d use a JSON parser. For one expected response I might use `jq -e '.ready == true'` so false readiness gives a failing status. I’d handle transport errors, malformed JSON, absent fields and a valid negative response separately. If the endpoint can return multiple documents I’d enforce cardinality too. A text match can succeed inside a message or unrelated field.

**Follow-up — How do you inject a plain string into a jq filter?**

Use --arg and refer to the resulting jq variable instead of assembling filter code.

*P0 · References:* Documentation-based · [jq 1.7](https://jqlang.org/manual/v1.7/) · [Bash · exit status](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b224"></a>
### 76. What does a successful curl exit tell a health-check script?

**Interview answer**

By default a completed HTTP exchange can produce exit zero even for a server error. I’d set connection and total timeouts, record the response code and validate the response contract. For supported curl versions --fail-with-body helps surface HTTP errors while retaining diagnostic content, which I’d keep private. A successful HTTP status still needs a semantic check.

**Follow-up — Can a redirect count as success?**

Only if the health contract permits that exact behavior. A login redirect is often a failed check.

*P0 · References:* Documentation-based · [curl](https://curl.se/docs/manpage.html) · [timeout(1)](https://man7.org/linux/man-pages/man1/timeout.1.html)

<a name="b226"></a>
### 77. How would you write a reliable disk-usage alert for one path?

**Interview answer**

I’d identify the actual write path and query that filesystem with a predictable format such as GNU `df --output=pcent /srv/data`. I’d pin the locale, check df succeeded and validate the numeric result before comparing it. I’d treat a missing mount or malformed response as unknown. I’d monitor inodes separately because block space is only one failure dimension.

**Follow-up — Why avoid parsing df -h as a number?**

Human-readable sizes use varying units and rounding. I want a stable numeric field.

*P1 · References:* Documentation-based · [df(1)](https://man7.org/linux/man-pages/man1/df.1.html) · [awk(1p)](https://man7.org/linux/man-pages/man1/awk.1p.html) · [env(1)](https://man7.org/linux/man-pages/man1/env.1.html)

<a name="b227"></a>
### 78. How would you build a small host-health report in Bash?

**Interview answer**

I’d timestamp the sample, use available memory rather than just free bytes and measure CPU over an interval. For large processes I’d request explicit columns such as `ps -eo pid=,rss=,comm=`, label RSS in KiB and filter numerically. I’d report missing metrics as unknown. A container’s resource budget may differ from the host view.

**Follow-up — How would you filter at 512 MiB?**

Compare the RSS column against 524288 KiB. Shared pages make summed RSS an imperfect total.

*P1 · References:* Original on a reported topic · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html) · [free(1)](https://man7.org/linux/man-pages/man1/free.1.html) · [vmstat(8)](https://man7.org/linux/man-pages/man8/vmstat.8.html) · [E22](../research/INTERVIEW-EXPERIENCES.md#e22) · [E26](../research/INTERVIEW-EXPERIENCES.md#e26)

<a name="topic-9"></a>
## 9. CI integration, security and provenance

**Advanced**

<a name="b307"></a>
### 79. How would you design error diagnostics without printing sensitive commands?

**Interview answer**

I’d log the job ID, phase, status and a safe source location. An ERR trap with errtrace can help inside functions and subshells, but conditional exceptions still apply. I’d capture the status before the logger runs and avoid recording expanded command strings, arguments or full environments. Explicit reporting at the deployment boundary still matters when an expected error bypasses the trap.

**Follow-up — Why might I see two reports?**

A failure can propagate through several monitored contexts. Correlate them by run and phase.

*P2 · References:* Documentation-based · [Bash · trap](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b314"></a>
### 80. How would you prevent user-controlled CI metadata from becoming shell code?

**Interview answer**

I’d keep the script source constant and pass untrusted metadata as data, for example through an intermediate environment variable referenced with proper quoting. I’d validate target names and use an argument array for optional values. I’d avoid eval and direct expression insertion into a run block. The tool receiving the value still needs its own validation and option handling.

**Follow-up — Is quoting enough for a user-selected deployment target?**

It preserves the argument. Authorization and an allowlist still determine whether the target is permitted.

*P1 · References:* Documentation-based · [Bash · eval](https://man7.org/linux/man-pages/man1/bash.1.html) · [GitHub script injection](https://docs.github.com/en/actions/concepts/security/script-injections)

<a name="b315"></a>
### 81. Where can credentials leak in a Jenkins Pipeline even if masking is enabled?

**Interview answer**

A secret can be expanded by Groovy before the shell runs, passed as a command argument, exposed in xtrace or left in workspace artifacts. I’d scope credentials narrowly, use trusted agents and a literal Pipeline script string, and prefer a tool interface that avoids secrets on the command line. Masking is a best-effort layer. I’d test with synthetic markers.

**Follow-up — Why care about the agent’s other jobs?**

Concurrent processes with sufficient access may read environment or workspace data.

*P1 · References:* Documentation-based · [Jenkins credentials](https://www.jenkins.io/doc/pipeline/steps/credentials-binding/) · [Jenkins Pipeline](https://www.jenkins.io/doc/book/pipeline/jenkinsfile/) · [Bash · set -x](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b316"></a>
### 82. How do you make the same script behave consistently in Jenkins and GitHub Actions?

**Interview answer**

I’d define which Bash version and flags are required, invoke the checked-in script consistently and make status handling explicit. Jenkins sh can use the agent’s default shell and flags. GitHub Actions distinguishes an unspecified shell from an explicit bash shell on Linux. I’d test an early pipeline failure on both and inspect how each wrapper treats the exit code.

**Follow-up — What about returnStatus in Jenkins?**

It makes the result available as a value. The caller must decide whether that value blocks progression.

*P1 · References:* Documentation-based · [GitHub Actions shell](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) · [Jenkins sh](https://www.jenkins.io/doc/pipeline/steps/workflow-durable-task-step/) · [Bash · errexit](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b320"></a>
### 83. How would you pass multiline structured output between CI steps reliably?

**Interview answer**

I’d choose an interface that preserves the data boundary. For a small typed result I’d serialize compact JSON and validate it before publishing. GitHub Actions supports multiline values in environment files, but an arbitrary payload can contain a chosen delimiter. For unconstrained or large content I’d use a protected file and pass its location or artifact identity separately.

**Follow-up — Is an output variable a safe secret store?**

No. I’d keep sensitive material within the approved credential mechanism.

*P2 · References:* Documentation-based · [jq 1.7](https://jqlang.org/manual/v1.7/) · [GitHub workflow commands](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands) · [Bash · printf](https://man7.org/linux/man-pages/man1/bash.1.html)

<a name="b324"></a>
### 84. How would you ensure the artifact you deploy is exactly what passed CI?

**Interview answer**

I’d bind the immutable artifact identity and expected digest to a trusted build record, fetch that version into a private directory and compare the bytes before activation. A checksum stored beside an untrusted download cannot establish its origin. I’d record the promoted digest and compare it with the running version. Mutable names such as latest are inadequate for that decision.

**Follow-up — What if a different build publishes during deployment?**

Keep the target pinned to the approved identifier and refuse a mismatch.

*P1 · References:* Documentation-based · [sha256sum(1)](https://man7.org/linux/man-pages/man1/sha256sum.1.html) · [mv(1)](https://man7.org/linux/man-pages/man1/mv.1.html) · [rename(2)](https://man7.org/linux/man-pages/man2/rename.2.html)

<a name="b325"></a>
### 85. When should a Bash automation project move to another language?

**Interview answer**

I’d keep Bash for short orchestration where external tools already perform the hard work and the failure paths stay easy to test. I’d move complex parsing, durable state, coordinated concurrency or complicated retries into a language with typed data and suitable libraries. I’d preserve the CLI contract and existing failure fixtures so the migration can be compared on real requirements.

**Follow-up — How would you migrate incrementally?**

Extract the most error-prone parser or state transition first and compare both implementations on sanitized fixtures.

*P1 · References:* Documentation-based · [awk(1p)](https://man7.org/linux/man-pages/man1/awk.1p.html) · [jq 1.7](https://jqlang.org/manual/v1.7/) · [Bats tests](https://bats-core.readthedocs.io/en/stable/writing-tests.html)

## Quick revision

Rehearse these 52 P0 prompts before an interview. Cover the cue, answer, then compare with the full explanation.

- [B101 · Why might the same script behave differently under sh and Bash?](#b101)

  I check how the script was launched. Direct execution uses its interpreter line on Linux.

- [B102 · Why do you quote variable expansions?](#b102)

  I quote an expansion when I want its value to remain one argument.

- [B103 · How would you forward arguments without changing them?](#b103)

  Inside a wrapper I’d use `"$@"` because each positional parameter stays a separate argument, even an empty one.

- [B104 · How should a deployment script handle exit status?](#b104)

  I treat an exit code as part of the command’s interface.

- [B105 · How do stdout and stderr affect a CI pipeline?](#b105)

  Standard output usually carries results, while standard error carries diagnostics.

- [B106 · What does $! tell you after starting a background job?](#b106)

  In Bash it gives the PID associated with the most recently backgrounded job.

- [B109 · What does a shebang actually do on a Jenkins agent?](#b109)

  If I execute a script directly on Linux, the kernel uses its first line to choose the interpreter.

- [B110 · How do single quotes, double quotes and a backslash differ?](#b110)

  Single quotes keep the enclosed text literal. Double quotes let me expand variables and commands while keeping a value such as `"release $tag"` together.

- [B111 · How would you validate a script that expects an environment and a release tag?](#b111)

  I’d check `$#` before reading `$1` and `$2`.

- [B112 · Why choose case over a chain of if statements for a deployment target?](#b112)

  When I’m matching one value against a small set of alternatives, case gives me a clear allowlist.

- [B113 · When do you use single brackets, double brackets or arithmetic parentheses?](#b113)

  Single brackets invoke a test command, so each operator and operand must be a separate argument.

- [B114 · How would you check a configuration file before a release?](#b114)

  I’d check the expected path, use `[[ -f $config && -r $config ]]` for an ordinary readable file and add a nonempty check if an empty config is invalid.

- [B115 · How do you choose between for, while and until?](#b115)

  I use for when I already have a list, such as an array of approved services.

- [B117 · What belongs in a Bash function, and how do you get a result back?](#b117)

  I’d give a function one responsibility such as validating a manifest.

- [B118 · What’s the difference between return and exit in a shared script?](#b118)

  Return ends the current function or a sourced file and hands a status to its caller.

- [B119 · When would you source a file instead of running it?](#b119)

  I’d source a trusted library when I need its functions or settings in my current shell.

- [B121 · Why do you often use printf in automation instead of echo?](#b121)

  I want the format and the data to be separate.

- [B122 · What’s the difference between overwrite, append and tee?](#b122)

  A normal `>` opens the destination for writing and usually truncates it.

- [B123 · How do command substitution and arithmetic expansion differ?](#b123)

  `$(command)` captures standard output as text, removing trailing newline characters.

- [B125 · How would you search for a literal build ID in a set of log files?](#b125)

  I’d restrict the directory and time window, then use a fixed-string search like `grep -F -- "$build" sample.log`.

- [B130 · How would you protect a temporary report created by a script?](#b130)

  I’d choose a private working directory, set a restrictive creation mask for the job and use mktemp to create an unpredictable file or directory.

- [B201 · How do you prevent a failed build from looking green through tee?](#b201)

  By default Bash returns the last pipeline stage’s status.

- [B202 · Would you use set -e in every automation script?](#b202)

  I treat errexit as a guardrail with context-dependent exceptions.

- [B203 · How would you read a file without damaging whitespace or backslashes?](#b203)

  For ordinary text I’d use a loop with `IFS= read -r line` and redirect the file into the loop.

- [B208 · How would you design a command-line interface with options and filenames?](#b208)

  I’d use getopts for short flags, validate required option values and handle a missing value differently from an unknown flag.

- [B209 · How would you enforce a required environment without silently choosing production?](#b209)

  I’d use a required-value check such as `${TARGET:?target required}` in a standalone noninteractive script before doing work, then validate the value against an explicit allowlist.

- [B213 · How would you validate and extract parts of a release tag?](#b213)

  For a tag shaped like v12.34 I’d store `^v([0-9]+)\.([0-9]+)$` in a regex variable and use `[[ $tag =~ $re ]]`.

- [B216 · How would you keep a command inside a read loop from consuming the rest of the input?](#b216)

  I’d give the loop its own descriptor, for example reading with `read -r -u 3` while descriptor 3 points at the manifest.

- [B220 · How do you implement a deadline without calling every failure a timeout?](#b220)

  For a bounded external check I’d use GNU timeout with a documented limit and capture its status immediately.

- [B223 · How would you check a JSON response in a release gate?](#b223)

  I’d use a JSON parser. For one expected response I might use `jq -e '.ready == true'` so false readiness gives a failing status.

- [B224 · What does a successful curl exit tell a health-check script?](#b224)

  By default a completed HTTP exchange can produce exit zero even for a server error.

- [B401 · A backup works manually and fails under cron. Where do you start?](bash-scenarios-and-tricky.md#b401)

  If there is no start event I’d check schedule, timezone and daemon logs. If the run starts but a command is missing, I’d compare PATH, working directory and interpreter in a sanitized test. My interactive crontab may belong to a different user.

- [B402 · A failed build still promotes an artifact. How would you investigate?](bash-scenarios-and-tricky.md#b402)

  A clean Bash fixture prints zero then one. If the real wrapper pipes into a successful logger, I’d inspect stage statuses immediately. I’d also check CI rules that explicitly allow failure.

- [B403 · A script processes the wrong number of files only in CI. What would you check?](bash-scenarios-and-tricky.md#b403)

  With normal splitting the counts are two and one. If the count varies by directory I’d also suspect glob expansion. Printing one redacted argument per line on fixtures helps distinguish these cases.

- [B407 · A log scan fails the release whenever there are zero errors. How do you fix it?](bash-scenarios-and-tricky.md#b407)

  With GNU grep a status of one means no selected line. Two indicates an error. I’d also check the producer and verify the log belongs to this build.

- [B408 · A deployment reports success when preflight returns an error inside a function. What changed?](bash-scenarios-and-tricky.md#b408)

  The conditional context suppresses errexit in the function. Its final print succeeds. If the check already returns failure explicitly I’d inspect the outer pipeline or CI policy.

- [B409 · A release publishes an empty version even though the version command failed. Where was the failure lost?](bash-scenarios-and-tricky.md#b409)

  The local builtin’s success hides the substitution failure. A plain assignment exposes it. I’d distinguish that from a successful tool returning empty output.

- [B410 · A server inventory has 100 records but the job processes only 99. How do you isolate the missing one?](bash-scenarios-and-tricky.md#b410)

  The last read receives b but returns failure at EOF without a delimiter. If missing records are in the middle I’d investigate filtering or a child consuming stdin.

- [B413 · On an empty export day the uploader tries to send a file called *.csv. How would you prevent it?](bash-scenarios-and-tricky.md#b413)

  An unmatched pattern survives by default. If a required input is absent because the mount failed, a successful empty batch would conceal the original outage.

- [B414 · A script intended to remove duplicate lines leaves the source completely empty. What happened?](bash-scenarios-and-tricky.md#b414)

  The shell normally truncates an output path before launching the command. Sorting or filtering into its own input can destroy the source even if the command then fails.

- [B418 · The readiness endpoint returns 200 but traffic fails after rollout. Why did the Bash gate pass?](bash-scenarios-and-tricky.md#b418)

  Transport success and HTTP 200 don’t guarantee readiness. Merely printing false with jq can still return success without exit-status mode. I’d inspect schema and endpoint identity too.

- [B422 · Jenkins shows a green stage even though its sh step returned 8. Where do you look?](bash-scenarios-and-tricky.md#b422)

  The probe distinguishes a captured failure from a successful later command. In Jenkins, returnStatus can hand the value to Groovy instead of failing the step. I’d check which layer made the decision.

- [B501 · Do `>out 2>&1` and `2>&1 >out` send errors to the same place?](bash-scenarios-and-tricky.md#b501)

  No. Bash processes redirections left to right.

- [B502 · Why might a script stop after the first counter increment?](bash-scenarios-and-tricky.md#b502)

  An arithmetic command succeeds when its expression evaluates to a nonzero value.

- [B506 · How many arguments reach each call when one value is empty?](bash-scenarios-and-tricky.md#b506)

  The first call preserves all three values. The second joins them into one string.

- [B507 · Why did bash -c lose the first argument?](bash-scenarios-and-tricky.md#b507)

  The first argument after the command string supplies the inner shell’s name.

- [B508 · Does $10 refer to the tenth parameter?](bash-scenarios-and-tricky.md#b508)

  Without braces Bash takes the first positional parameter and appends a literal zero.

- [B509 · Which status survives a successful log line?](bash-scenarios-and-tricky.md#b509)

  The assignment captured the failure immediately. The later print completed successfully, so the current status became zero.

- [B510 · Is an AND-OR command list equivalent to if and else?](bash-scenarios-and-tricky.md#b510)

  Both branches print. The first condition succeeds, then the selected group finishes with failure.

- [B514 · Does quoting command substitution preserve all trailing newlines?](bash-scenarios-and-tricky.md#b514)

  Bash removes trailing newlines as part of command substitution.

- [B520 · Is a string containing false actually false in a Bash test?](bash-scenarios-and-tricky.md#b520)

  A single string is tested for nonzero length.

- [B525 · Can a loop that processes no records succeed?](bash-scenarios-and-tricky.md#b525)

  A while loop returns zero if its body never runs.

## References

Reviewed 2026-12-29. The Bash manual is linked by search term. The same manual supports several entries. The examples assume Bash 5.2 on GNU/Linux unless a platform is specified. Confirm the target runner’s interpreter, options and utility versions. [Research notes](../research/RESEARCH-LOG.md) · [Candidate reports](../research/INTERVIEW-EXPERIENCES.md).

- [B1 · Bash · pipefail](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B2 · Bash · word splitting](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B3 · Bash · errexit](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B4 · Bash · PIPESTATUS](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B5 · Bash · lastpipe](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B6 · Bash · redirections](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B7 · Bash · positional parameters](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B8 · Bash · BASH_ENV](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B9 · Bash · wait](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B10 · grep(1)](https://man7.org/linux/man-pages/man1/grep.1.html) — find `exit status`
- [B11 · find(1)](https://man7.org/linux/man-pages/man1/find.1.html) — find `print0`
- [B12 · crontab(5)](https://man7.org/linux/man-pages/man5/crontab.5.html) — find `SHELL`
- [B13 · flock(1)](https://man7.org/linux/man-pages/man1/flock.1.html) — find `nonblock`
- [B14 · mktemp(1)](https://man7.org/linux/man-pages/man1/mktemp.1.html) — find `template`
- [B15 · awk(1p)](https://man7.org/linux/man-pages/man1/awk.1p.html) — find `fields`
- [B16 · Bash · command substitution](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B17 · Bash · associative](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B18 · timeout(1)](https://man7.org/linux/man-pages/man1/timeout.1.html) — find `124`
- [B19 · Bash · trap](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B20 · Bash · conditional expressions](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B21 · SC2086](https://www.shellcheck.net/wiki/SC2086) — find `globbing`
- [B22 · SC2155](https://www.shellcheck.net/wiki/SC2155) — find `masking`
- [B23 · SC2030](https://www.shellcheck.net/wiki/SC2030) — find `subshell`
- [B24 · SC2162](https://www.shellcheck.net/wiki/SC2162) — find `backslashes`
- [B25 · sort(1)](https://man7.org/linux/man-pages/man1/sort.1.html) — find `numeric`
- [B26 · uniq(1)](https://man7.org/linux/man-pages/man1/uniq.1.html) — find `adjacent`
- [B27 · sed(1)](https://man7.org/linux/man-pages/man1/sed.1.html) — find `print`
- [B28 · xargs(1)](https://man7.org/linux/man-pages/man1/xargs.1.html) — find `null`
- [B29 · Bash · quoting](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B30 · Bash · case](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B31 · Bash · while](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B32 · Bash · until](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B33 · Bash · for name](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B34 · Bash · shell functions](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B35 · Bash · local](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B36 · Bash · return](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B37 · Bash · exit status](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B38 · Bash · export](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B39 · Bash · source](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B40 · Bash · command -v](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B41 · Bash · hash](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B42 · Bash · printf](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B43 · Bash · getopts](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B44 · Bash · shift](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B45 · Bash · shell arithmetic](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B46 · Bash · parameter expansion](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B47 · Bash · brace expansion](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B48 · Bash · pathname expansion](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B49 · Bash · nullglob](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B52 · Bash · regular expression](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B53 · Bash · BASH_REMATCH](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B54 · Bash · process substitution](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B55 · Bash · here documents](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B56 · Bash · here strings](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B57 · Bash · file descriptors](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B58 · Bash · eval](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B59 · Bash · exec](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B60 · Bash · umask](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B61 · Bash · jobs](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B62 · Bash · signals](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B63 · Bash · coproc](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B64 · Bash · BASHPID](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B65 · Bash · BASH_SOURCE](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B67 · Bash · mapfile](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B68 · Bash · OPTIND](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B69 · Bash · nounset](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B70 · Bash · IFS](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B72 · Bash · shopt](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B73 · Bash · wait -n](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B74 · Bash · wait -p](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B75 · Bash · command execution environment](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B77 · Bash · set -x](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B79 · Bash · SECONDS](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B81 · Bash · BASH_VERSINFO](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B83 · Bash · ERR](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B84 · Bash · grouping](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B85 · Bash · nameref](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B91 · Bash · BASH_COMMAND](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B93 · Bash · test](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B94 · Bash · declare](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B95 · Bash · read -u](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B97 · Bash · type](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B98 · Bash · $0](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B99 · Bash · $#](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B100 · Bash · $?](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B101 · Bash · FUNCNAME](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B102 · Bash · arithmetic evaluation](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B107 · Bash · invocation](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B108 · Bash · kill](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B109 · Bash · substring expansion](https://man7.org/linux/man-pages/man1/bash.1.html)
- [B110 · wc(1)](https://man7.org/linux/man-pages/man1/wc.1.html)
- [B111 · cut(1)](https://man7.org/linux/man-pages/man1/cut.1.html)
- [B115 · tee(1)](https://man7.org/linux/man-pages/man1/tee.1.html)
- [B116 · env(1)](https://man7.org/linux/man-pages/man1/env.1.html)
- [B117 · dirname(1)](https://man7.org/linux/man-pages/man1/dirname.1.html)
- [B118 · basename(1)](https://man7.org/linux/man-pages/man1/basename.1.html)
- [B119 · mv(1)](https://man7.org/linux/man-pages/man1/mv.1.html)
- [B120 · rename(2)](https://man7.org/linux/man-pages/man2/rename.2.html)
- [B121 · execve(2)](https://man7.org/linux/man-pages/man2/execve.2.html)
- [B122 · xargs(1)](https://man7.org/linux/man-pages/man1/xargs.1.html)
- [B123 · ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html)
- [B124 · free(1)](https://man7.org/linux/man-pages/man1/free.1.html)
- [B125 · vmstat(8)](https://man7.org/linux/man-pages/man8/vmstat.8.html)
- [B127 · df(1)](https://man7.org/linux/man-pages/man1/df.1.html)
- [B128 · stat(1)](https://man7.org/linux/man-pages/man1/stat.1.html)
- [B129 · date(1)](https://man7.org/linux/man-pages/man1/date.1.html)
- [B130 · sort(1)](https://man7.org/linux/man-pages/man1/sort.1.html)
- [B132 · sha256sum(1)](https://man7.org/linux/man-pages/man1/sha256sum.1.html)
- [B133 · sleep(1)](https://man7.org/linux/man-pages/man1/sleep.1.html)
- [B135 · signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html)
- [B136 · pipe(7)](https://man7.org/linux/man-pages/man7/pipe.7.html)
- [B137 · readlink(1)](https://man7.org/linux/man-pages/man1/readlink.1.html)
- [B138 · od(1)](https://man7.org/linux/man-pages/man1/od.1.html)
- [B143 · comm(1)](https://man7.org/linux/man-pages/man1/comm.1.html)
- [B147 · flock(2)](https://man7.org/linux/man-pages/man2/flock.2.html)
- [B150 · Bats tests](https://bats-core.readthedocs.io/en/stable/writing-tests.html)
- [B151 · jq 1.7](https://jqlang.org/manual/v1.7/)
- [B152 · curl](https://curl.se/docs/manpage.html)
- [B153 · GitHub Actions shell](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
- [B154 · Jenkins sh](https://www.jenkins.io/doc/pipeline/steps/workflow-durable-task-step/)
- [B155 · Jenkins credentials](https://www.jenkins.io/doc/pipeline/steps/credentials-binding/)
- [B156 · GitHub script injection](https://docs.github.com/en/actions/concepts/security/script-injections)
- [B158 · ShellCheck](https://github.com/koalaman/shellcheck)
- [B159 · GitHub workflow commands](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands)
- [B160 · HTTP idempotence](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2)
- [B161 · Jenkins Pipeline](https://www.jenkins.io/doc/book/pipeline/jenkinsfile/)
- [B162 · SSH client](https://man.openbsd.org/ssh)
- [B166 · Bash 5.2 on Debian](https://manpages.debian.org/bookworm/bash/bash.1.en.html)
- [B168 · Jenkins timeout](https://www.jenkins.io/doc/pipeline/steps/workflow-basic-steps/)
- [B170 · SC2095](https://www.shellcheck.net/wiki/SC2095)
- [B171 · SC2310](https://www.shellcheck.net/wiki/SC2310)
- [B172 · SC2064](https://www.shellcheck.net/wiki/SC2064)
- [B173 · SC2015](https://www.shellcheck.net/wiki/SC2015)
- [E2](../research/INTERVIEW-EXPERIENCES.md#e2) · Interview theme
- [E5](../research/INTERVIEW-EXPERIENCES.md#e5) · Interview theme
- [E6](../research/INTERVIEW-EXPERIENCES.md#e6) · Interview theme
- [E8](../research/INTERVIEW-EXPERIENCES.md#e8) · Interview theme
- [E22](../research/INTERVIEW-EXPERIENCES.md#e22) · Interview theme
- [E23](../research/INTERVIEW-EXPERIENCES.md#e23) · Interview theme
- [E24](../research/INTERVIEW-EXPERIENCES.md#e24) · Interview theme
- [E26](../research/INTERVIEW-EXPERIENCES.md#e26) · Interview theme
- [G20 · Git attributes](https://git-scm.com/docs/gitattributes) — find `eol`
- [G25 · GitHub secret removal](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository) — find `rotate`
- [L20 · execve(2)](https://man7.org/linux/man-pages/man2/execve.2.html) — find `interpreter`
- [X34 · OWASP secrets](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) — find `rotation`

[Home](../README.md) · [Concepts](../interview-questions/bash-concepts.md) · [Scenarios and tricky](../interview-questions/bash-scenarios-and-tricky.md) · [Debug](../cheatsheets/bash.md) · [Speaking guide](../SPEAKING.md)
