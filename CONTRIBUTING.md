# Contributing

[Home](README.md)

1. Pick a gap in the [coverage matrix](research/COVERAGE-MATRIX.md). Keep established question IDs stable because mock rounds and incident cards link to them. Add new IDs instead of renumbering existing ones.
2. Look for candidate reports and label the evidence precisely. Use primary sources for behavior. Record the review date and applicable version. Do not infer popularity from a search result or quote a question bank.
3. Use the [speaking guide](SPEAKING.md). Give a direct opening, one mechanism, an applied example and a follow-up with its answer. A focused round should read like one conversation. A personal story needs a real event and a defensible result.
4. Every incident needs scope, competing causes, discriminating evidence, a reversible action, a rollback boundary, a recovery check and prevention. Apply the [risk labels](cheatsheets/README.md#risk-labels). Redact names, credentials, project data and logs.
5. Use two interview files per subject and a separate cheatsheet as described in the [maintenance prompt](MASTER_PROMPT.md). Keep topic sections short and use relative links. Use explicit lowercase question anchors to retain stable old links; the displayed question heading should contain the full prompt. Put each difficulty progression inside the relevant topic. Answers should be visible, with one compact topic index instead of a duplicate index of every question. Link related pages and update quick revision, the matrix, incident index, progress counts and changelog. If an incident appears in two locations, review both together.
6. Run `python3 tools/check_docs.py` and `git diff --check` from the root. The script uses the Python standard library and never executes embedded examples. It checks this repository’s link and heading conventions. Independently review references and test safe examples in an isolated environment. Record skipped tests.
7. Use a short-lived branch and pull request. Review the diff and latest target branch. Preserve unrelated edits and never force-push or include private data.

## Reviewer checklist

- Can the speaker answer without reading a command list?
- What evidence would change the recommendation?
- Does the source support the exact mechanism or only the interview theme?
- Can an on-call engineer tell what changes state, what to preserve and how to reverse the intervention?
- Does the page work on a narrow display with no dependency on a wide table?
