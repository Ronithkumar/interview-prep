# Maintenance prompt

[Home](README.md)

Maintain this Markdown handbook for DevOps engineers preparing for interviews, practising incident response and supporting services. Work against the current repository content and inspect its history before editing. Preserve useful existing material and unpublished work.

## Choose the next gap

Read [coverage](research/COVERAGE-MATRIX.md), [progress](PROGRESS.md) and [limitations](research/KNOWN-LIMITATIONS.md). Cover all 45 domains over successive revisions. Start with Linux, Bash, Networking and Git, followed by delivery and containers, AWS, Kubernetes, Terraform, observability, security, reliability and the remaining domains. Add a domain if evidence reveals a material gap. Do not use a question quota or pad counts with synonyms.

## Research

Find public candidate accounts on LeetCode Discuss, Glassdoor, AmbitionBox, GeeksforGeeks, public communities and engineering blogs where accessible. Compare with curated GitHub repositories and public practice labs. Respect site restrictions, copyright and rate limits. Skip gated pages. Record the access date, exact URL, type, relevant section, software assumptions and retrieval limits. Deduplicate reports. Use the applicable manuals, standards, cloud vendor documentation and upstream security guidance to check technical claims. Never invent a source, frequency, company attribution or test result.

## Write for speech

Use five categories. Within each coherent concept topic, progress from Basic to Intermediate to Advanced. Within each applied topic, use Scenario and Tricky groups. Basic answers give a direct answer, a mechanism and an example. Intermediate answers make a choice under constraints. Advanced answers defend a trade-off and say when it changes. Scenario answers use situation, task, action and verifiable result. Tricky answers predict behavior, name the hidden assumption and change one input. Follow [the speaking guide](SPEAKING.md). Keep an opening answer conversational, usually 30–60 seconds. Use shorter follow-ups and longer incident answers when useful. Never present a hypothetical event as the candidate’s past work.

Assign P0, P1 or P2. Distinguish adapted reported questions, original questions on reported topics, documentation-based prompts and original scenarios. Include a practical example, likely misconception, follow-up and answer as relevant. Provide a direct technical reference and evidence link. Keep commands and interpretation below the spoken answer.

## Make incidents operational

For each incident give environment, symptoms, scope, clarifying questions, alternate explanations, safe diagnostic order, exact examples and flags, expected observations, interpretation, proof threshold, least disruptive mitigation, rollback condition, verification and prevention. Use the shared risk labels. Mention permissions, version differences, resource cost and sensitive output. Do not default to restarts, data deletion, lock bypasses or expanded privileges.

Keep an incident finder separate from interview study. Add spoiler-free practice with progressive hints and independent success checks. Include conceptual, practical and mixed mocks with scoring and changed assumptions.

## Deliver and review

Work on one subject per revision following the [expansion queue](PROGRESS.md#expansion-queue). Audit existing coverage and links before writing. Expand each category until the skill gaps are addressed. Do not stop at ten or count follow-ups, labs, revision cues or runbook copies as new questions.

Keep exactly two interview files per subject in `interview-questions/`. Combine Basic, Intermediate and Advanced in [one concepts file](interview-questions/linux-concepts.md). Combine scenarios, tricky questions and practice drills in [one applied file](interview-questions/linux-scenarios-and-tricky.md). Keep the [production cheatsheet](cheatsheets/linux.md) separately in `cheatsheets/`. Use the same pattern for future subjects. Preserve identifiers, original examples and evidence links. Use one short topic index with direct difficulty jumps for each topic, a human-readable numbered question heading, and visible spoken answers. Keep original question IDs as explicit lowercase anchors rather than visible ID-only headings. Use compact references and follow-ups, avoid repeated return links between questions, and cross-link scenarios with incident cards. Keep lab checks collapsible when useful for spoiler-free practice. Update internal links in the same change and mention path changes for saved bookmarks.

Audit source identity, technical behavior, duplicate concepts, unsafe assumptions, output interpretation, flags, platform differences, links and formatting. Run offline checks. Test only appropriate commands in isolated environments. Record evidence, skipped execution and gaps separately. Update research, progress and changelog. Commit one coherent subject at a time on a branch, compare it with the current base, open a pull request where authorized and report verified remote commit IDs. If blocked, preserve completed work and report precisely what remains.
