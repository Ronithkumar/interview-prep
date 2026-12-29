# Bash · Quick revision

[Home](../README.md) · [Bash](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Debugging cheatsheet](06-debugging-cheatsheet.md) · [Hands-on labs →](08-hands-on-labs.md)

Cover the cue below each P0 question. Give your answer, then follow the link for the example and follow-up.

- [B101 · Why might the same script behave differently under sh and Bash?](01-basic.md#b101)

  I check how the script was launched. Direct execution uses its interpreter line on Linux. Running `sh job.sh` explicitly selects sh, which may be a different shell.

- [B102 · Why do you quote variable expansions?](01-basic.md#b102)

  I quote an expansion when I want its value to remain one argument. Otherwise Bash can split it into words and then expand filename patterns.

- [B103 · How would you forward arguments without changing them?](01-basic.md#b103)

  Inside a wrapper I’d use `"$@"` because each positional parameter stays a separate argument, even an empty one. Quoted `"$*"` joins them using the first character of IFS under normal settings.

- [B104 · How should a deployment script handle exit status?](01-basic.md#b104)

  I treat an exit code as part of the command’s interface. Zero normally means success, but a nonzero value may describe an expected outcome.

- [B105 · How do stdout and stderr affect a CI pipeline?](01-basic.md#b105)

  Standard output usually carries results, while standard error carries diagnostics. A normal pipe connects stdout to the next command’s input.

- [B106 · What does $! tell you after starting a background job?](01-basic.md#b106)

  In Bash it gives the PID associated with the most recently backgrounded job. I save it immediately because another launch can replace it.

- [B201 · How do you prevent a failed build from looking green through tee?](02-intermediate.md#b201)

  By default Bash returns the last pipeline stage’s status. A successful logger can therefore hide a failed build.

- [B202 · Would you use set -e in every automation script?](02-intermediate.md#b202)

  I treat errexit as a guardrail with context-dependent exceptions. Commands used as conditions, some AND or OR list elements and most nonfinal pipeline elements can behave differently.

- [B203 · How would you read a file without damaging whitespace or backslashes?](02-intermediate.md#b203)

  For ordinary text I’d use a loop with `IFS= read -r line` and redirect the file into the loop. Empty IFS prevents trimming and -r keeps backslashes literal.

- [B401 · A backup works manually and fails under cron. Where do you start?](04-scenario-based.md#b401)

  If there is no start event I’d check schedule, timezone and daemon logs. If the run starts but a command is missing, I’d compare PATH, working directory and interpreter in a sanitized test. My interactive crontab may belong to a different user.

- [B402 · A failed build still promotes an artifact. How would you investigate?](04-scenario-based.md#b402)

  A clean Bash fixture prints zero then one. If the real wrapper pipes into a successful logger, I’d inspect stage statuses immediately. I’d also check CI rules that explicitly allow failure.

- [B403 · A script processes the wrong number of files only in CI. What would you check?](04-scenario-based.md#b403)

  With normal splitting the counts are two and one. If the count varies by directory I’d also suspect glob expansion. Printing one redacted argument per line on fixtures helps distinguish these cases.

- [B501 · Do `>out 2>&1` and `2>&1 >out` send errors to the same place?](05-tricky-questions.md#b501)

  No. Bash processes redirections left to right. In `cmd >out 2>&1` both streams use the file. In `cmd 2>&1 >out` stderr keeps stdout’s original destination.

- [B502 · Why might a script stop after the first counter increment?](05-tricky-questions.md#b502)

  An arithmetic command succeeds when its expression evaluates to a nonzero value. A post-increment starting at zero changes the counter to one but evaluates to the old value, zero.

---

[Home](../README.md) · [Bash](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Debugging cheatsheet](06-debugging-cheatsheet.md) · [Hands-on labs →](08-hands-on-labs.md)
