# Git and GitHub · Scenario-based

[Home](../README.md) · [Git and GitHub](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Advanced](03-advanced.md) · [Tricky questions →](05-tricky-questions.md)

## Questions

- [G401 · Two branches conflict in deployment configuration. How do you resolve it?](#g401)
- [G402 · Your push was rejected. How do you avoid losing someone else’s work?](#g402)
- [G403 · You switched away from a detached commit. Is the work gone?](#g403)
- [G404 · A merged release broke production. How do you undo it?](#g404)
- [G405 · A credential was committed and pushed. Is deleting the file enough?](#g405)
- [G406 · A change from Windows marks every line modified. What would you do?](#g406)
- [G407 · CI builds the wrong version from a tag. What evidence do you collect?](#g407)

## G401

**Two branches conflict in deployment configuration. How do you resolve it?**

P0 · Original scenario · [G5](https://git-scm.com/docs/git-merge) · [G6](https://git-scm.com/docs/git-rebase) · [G30](https://git-scm.com/docs/git-ls-files) · [G3](https://git-scm.com/docs/git-diff)

**Situation and task**

I’d identify the active operation and protect unrelated edits. The task is to preserve the intent of both changes, especially ports, image versions and environment settings.

**What I’d do**

I’d inspect the base and both sides, then compare with the deployment contract. A staging conflict can affect several related files. During a rebase the meaning of ours and theirs can be counterintuitive. I’d resolve the intended values, stage only reviewed files, validate the rendered configuration, run tests and continue the correct operation.

**Result I’d verify**

I’d confirm no unmerged entries remain and review the actual staged or committed diff and a deployment dry run.

**Follow-up — When would you back out?**

If intent is unclear I’d preserve a copy and use the matching abort procedure. A dirty starting tree may prevent perfect recovery.

**Prevent recurrence**

Keep configuration changes small and validate cross-file invariants in CI.

**Checks behind the answer**

**R**

```bash
git status
git diff --name-only --diff-filter=U
git ls-files -u
git diff --cached --check
```

[Questions ↑](#questions)

## G402

**Your push was rejected. How do you avoid losing someone else’s work?**

P0 · Original scenario · [G15](https://git-scm.com/docs/git-push) · [G13](https://git-scm.com/docs/git-fetch) · [G21](https://git-scm.com/docs/git-rev-list) · [G26](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)

**Situation and task**

I’d read the exact rejection and verify the destination branch. A non-fast-forward, missing permission and a required review need different remedies.

**What I’d do**

For divergence I’d fetch the approved remote and repeat the count against the actual upstream. If policy rejected a direct push, integrating newer commits alone cannot solve it. I’d keep a local safety branch, integrate reviewed changes according to team policy, run tests and submit through the allowed review path.

**Result I’d verify**

I’d compare the reviewed head with the remote and confirm the expected checks and teammate commits remain.

**Follow-up — When would you back out?**

I’d abort a conflicted integration and return to the saved tip if the combined change is unsafe. I’d never override protection to resolve a rejection.

**Prevent recurrence**

Publish short-lived branches and make required checks visible before release.

**Checks behind the answer**

**R**

```bash
git status -sb
git branch -vv
git rev-list --left-right --count HEAD...origin/main
```

**P**

```bash
git fetch origin
```

[Questions ↑](#questions)

## G403

**You switched away from a detached commit. Is the work gone?**

P0 · Original scenario · [G10](https://git-scm.com/docs/git-reflog) · [G22](https://git-scm.com/docs/git-switch) · [G29](https://git-scm.com/docs/git-branch)

**Situation and task**

I’d stop cleanup operations and determine whether the work was committed. My first priority is to give the correct object a durable name while it still exists.

**What I’d do**

I’d find the candidate in the local reflog and inspect its actual ID and diff. HEAD may now be unrelated. A reflog cannot promise recovery of ordinary unstaged edits. I’d create a new uniquely named recovery branch at the verified commit, then review it separately before any integration.

**Result I’d verify**

I’d verify the recovery branch points to the expected commit and contains the intended files and tests.

**Follow-up — When would you back out?**

If the candidate is wrong I’d leave existing branches unchanged and inspect another entry. I’d keep the recovery references until validation is complete.

**Prevent recurrence**

Create named branches before exploratory edits and share durable work through approved remotes.

**Checks behind the answer**

**R**

```bash
git reflog -n 20 --date=iso
git log --all --oneline -n 20
git show --stat HEAD
```

[Questions ↑](#questions)

## G404

**A merged release broke production. How do you undo it?**

P0 · Original scenario · [G8](https://git-scm.com/docs/git-revert) · [G5](https://git-scm.com/docs/git-merge) · [G31](https://git-scm.com/docs/gitrevisions)

**Situation and task**

I’d identify the deployed artifact, scope of impact, migration compatibility and last healthy release. I’d separate immediate service recovery from correcting repository history.

**What I’d do**

I’d inspect the actual release commit and its parents. A true merge needs a deliberate mainline selection. A squash merge is usually a single-parent commit. A source revert cannot reverse external writes. If compatible I’d shift to a known-good artifact, then prepare a reviewed revert on a separate branch and test it against current data.

**Result I’d verify**

I’d verify the deployed digest, critical transactions, latency and data consistency, then check the correction reached the release branch.

**Follow-up — When would you back out?**

If the old build cannot read the new schema I’d stop the rollback, isolate risky writes and coordinate a forward fix with the data owner.

**Prevent recurrence**

Use backward-compatible migrations, recorded artifact provenance and rehearsed recovery procedures.

**Checks behind the answer**

**R**

```bash
git log --first-parent --oneline -n 15
git show --no-patch --format='%H %P' HEAD
git diff --stat HEAD^1 HEAD
```

[Questions ↑](#questions)

## G405

**A credential was committed and pushed. Is deleting the file enough?**

P0 · Original scenario · [G25](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository) · [X34](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

**Situation and task**

I’d treat the credential as compromised and notify the security owner. The first priority is ending its usefulness without spreading the value further.

**What I’d do**

I’d establish the affected refs, exposure window, CI logs and consumers from restricted evidence. A clean latest commit leaves earlier objects, clones and caches possible. I’d revoke or rotate immediately, replace dependent credentials safely and remove the current exposure. I’d coordinate any necessary history cleanup separately with administrators.

**Result I’d verify**

I’d confirm revocation using provider controls, review use history, validate consumers and check that new scans are clean.

**Follow-up — When would you back out?**

If a consumer fails I’d use a new scoped replacement. Restoring the compromised credential is never the fallback.

**Prevent recurrence**

Use a secret manager, short-lived credentials and push protection. Do not paste sensitive diffs into tickets.

**Checks behind the answer**

**R**

```bash
git log -n 8 --format='%h %ad' --date=short -- config.env
git ls-files -- config.env
```

[Questions ↑](#questions)

## G406

**A change from Windows marks every line modified. What would you do?**

P1 · Original scenario · [G20](https://git-scm.com/docs/gitattributes) · [G2](https://git-scm.com/docs/git-status) · [G3](https://git-scm.com/docs/git-diff)

**Situation and task**

I’d pause the review and distinguish intended edits from line-ending conversion or file-mode changes. I’d preserve the working copy before normalization.

**What I’d do**

If the index is LF and the working tree is CRLF, I’d check attributes and checkout settings. Ignoring end-of-line whitespace is only a clue because it can conceal real edits. I’d agree on repository attributes, isolate normalization in a reviewed change and reapply the functional edit separately.

**Result I’d verify**

I’d verify a fresh checkout on supported platforms and run the script through the real CI interpreter.

**Follow-up — When would you back out?**

If tools break I’d revert the isolated normalization change and recover the original edit from the saved copy.

**Prevent recurrence**

Enforce consistent endings for executable scripts and keep generated content out of unrelated reviews.

**Checks behind the answer**

**R**

```bash
git ls-files --eol -- job.sh
git diff --stat
git diff --ignore-space-at-eol -- job.sh
git diff --summary
```

[Questions ↑](#questions)

## G407

**CI builds the wrong version from a tag. What evidence do you collect?**

P1 · Original scenario · [G23](https://git-scm.com/docs/git-clone) · [G28](https://git-scm.com/docs/git-rev-parse) · [G34](https://git-scm.com/docs/git-ls-remote) · [G17](https://git-scm.com/docs/git-tag)

**Situation and task**

I’d compare the requested tag, checked-out commit and artifact provenance before allowing promotion. I’d check whether the trigger built a merge result or used a shallow clone.

**What I’d do**

An annotated tag can have its own object ID and a peeled commit. I’d compare the resolved commit with the build SHA. If those agree I’d investigate stale caches and artifact selection. I’d fix checkout or artifact selection, then rebuild from the verified immutable revision and record the new digest.

**Result I’d verify**

I’d trace the selected tag through the commit and build record to the exact deployed digest.

**Follow-up — When would you back out?**

I’d hold promotion and use the last verified compatible artifact if the comparison remains ambiguous.

**Prevent recurrence**

Protect release tags and reject builds missing required provenance.

**Checks behind the answer**

**R**

```bash
git rev-parse HEAD
git rev-parse --is-shallow-repository
git tag --points-at HEAD
```

**P**

```bash
git ls-remote --tags origin refs/tags/v1.2.3 'refs/tags/v1.2.3^{}'
```

[Questions ↑](#questions)

---

[Home](../README.md) · [Git and GitHub](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Advanced](03-advanced.md) · [Tricky questions →](05-tricky-questions.md)
