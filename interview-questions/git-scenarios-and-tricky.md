# Git and GitHub · Scenarios and tricky questions

[Home](../README.md) · [Concepts](../interview-questions/git-concepts.md) · [Scenarios and tricky](../interview-questions/git-scenarios-and-tricky.md) · [Debug](../cheatsheets/git.md) · [Speaking guide](../SPEAKING.md)

[Scenarios](#scenarios) · [Tricky](#tricky) · [Labs](#labs)

Give the impact, your first check, a competing explanation and a recovery test before revealing the answer. [Risk labels](../cheatsheets/README.md#risk-labels)

## Scenarios

- [G401 · Two branches conflict in deployment configuration. How do you resolve it?](#g401)
- [G402 · Your push was rejected. How do you avoid losing someone else’s work?](#g402)
- [G403 · You switched away from a detached commit. Is the work gone?](#g403)
- [G404 · A merged release broke production. How do you undo it?](#g404)
- [G405 · A credential was committed and pushed. Is deleting the file enough?](#g405)
- [G406 · A change from Windows marks every line modified. What would you do?](#g406)
- [G407 · CI builds the wrong version from a tag. What evidence do you collect?](#g407)

## G401

**Two branches conflict in deployment configuration. How do you resolve it?**

<details><summary>Answer and follow-up</summary>

P0 · Original scenario · [G5](https://git-scm.com/docs/git-merge) · [G6](https://git-scm.com/docs/git-rebase) · [G30](https://git-scm.com/docs/git-ls-files) · [G3](https://git-scm.com/docs/git-diff)

**Situation and task**

I’d identify the active operation and protect unrelated edits. The task is to preserve the intent of both changes, especially ports, image versions and environment settings.

**Action**

I’d inspect the base and both sides, then compare with the deployment contract. A staging conflict can affect several related files. During a rebase the meaning of ours and theirs can be counterintuitive. I’d resolve the intended values, stage only reviewed files, validate the rendered configuration, run tests and continue the correct operation.

**Result to verify**

I’d confirm no unmerged entries remain and review the actual staged or committed diff and a deployment dry run.

**Rollback boundary**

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

[Open the incident card](../cheatsheets/git.md#case-g401)

</details>

[Scenarios ↑](#scenarios)

## G402

**Your push was rejected. How do you avoid losing someone else’s work?**

<details><summary>Answer and follow-up</summary>

P0 · Original scenario · [G15](https://git-scm.com/docs/git-push) · [G13](https://git-scm.com/docs/git-fetch) · [G21](https://git-scm.com/docs/git-rev-list) · [G26](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)

**Situation and task**

I’d read the exact rejection and verify the destination branch. A non-fast-forward, missing permission and a required review need different remedies.

**Action**

For divergence I’d fetch the approved remote and repeat the count against the actual upstream. If policy rejected a direct push, integrating newer commits alone cannot solve it. I’d keep a local safety branch, integrate reviewed changes according to team policy, run tests and submit through the allowed review path.

**Result to verify**

I’d compare the reviewed head with the remote and confirm the expected checks and teammate commits remain.

**Rollback boundary**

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

[Open the incident card](../cheatsheets/git.md#case-g402)

</details>

[Scenarios ↑](#scenarios)

## G403

**You switched away from a detached commit. Is the work gone?**

<details><summary>Answer and follow-up</summary>

P0 · Original scenario · [G10](https://git-scm.com/docs/git-reflog) · [G22](https://git-scm.com/docs/git-switch) · [G29](https://git-scm.com/docs/git-branch)

**Situation and task**

I’d stop cleanup operations and determine whether the work was committed. My first priority is to give the correct object a durable name while it still exists.

**Action**

I’d find the candidate in the local reflog and inspect its actual ID and diff. HEAD may now be unrelated. A reflog cannot promise recovery of ordinary unstaged edits. I’d create a new uniquely named recovery branch at the verified commit, then review it separately before any integration.

**Result to verify**

I’d verify the recovery branch points to the expected commit and contains the intended files and tests.

**Rollback boundary**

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

[Open the incident card](../cheatsheets/git.md#case-g403)

</details>

[Scenarios ↑](#scenarios)

## G404

**A merged release broke production. How do you undo it?**

<details><summary>Answer and follow-up</summary>

P0 · Original scenario · [G8](https://git-scm.com/docs/git-revert) · [G5](https://git-scm.com/docs/git-merge) · [G31](https://git-scm.com/docs/gitrevisions)

**Situation and task**

I’d identify the deployed artifact, scope of impact, migration compatibility and last healthy release. I’d separate immediate service recovery from correcting repository history.

**Action**

I’d inspect the actual release commit and its parents. A true merge needs a deliberate mainline selection. A squash merge is usually a single-parent commit. A source revert cannot reverse external writes. If compatible I’d shift to a known-good artifact, then prepare a reviewed revert on a separate branch and test it against current data.

**Result to verify**

I’d verify the deployed digest, critical transactions, latency and data consistency, then check the correction reached the release branch.

**Rollback boundary**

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

[Open the incident card](../cheatsheets/git.md#case-g404)

</details>

[Scenarios ↑](#scenarios)

## G405

**A credential was committed and pushed. Is deleting the file enough?**

<details><summary>Answer and follow-up</summary>

P0 · Original scenario · [G25](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository) · [X34](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

**Situation and task**

I’d treat the credential as compromised and notify the security owner. The first priority is ending its usefulness without spreading the value further.

**Action**

I’d establish the affected refs, exposure window, CI logs and consumers from restricted evidence. A clean latest commit leaves earlier objects, clones and caches possible. I’d revoke or rotate immediately, replace dependent credentials safely and remove the current exposure. I’d coordinate any necessary history cleanup separately with administrators.

**Result to verify**

I’d confirm revocation using provider controls, review use history, validate consumers and check that new scans are clean.

**Rollback boundary**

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

[Open the incident card](../cheatsheets/git.md#case-g405)

</details>

[Scenarios ↑](#scenarios)

## G406

**A change from Windows marks every line modified. What would you do?**

<details><summary>Answer and follow-up</summary>

P1 · Original scenario · [G20](https://git-scm.com/docs/gitattributes) · [G2](https://git-scm.com/docs/git-status) · [G3](https://git-scm.com/docs/git-diff)

**Situation and task**

I’d pause the review and distinguish intended edits from line-ending conversion or file-mode changes. I’d preserve the working copy before normalization.

**Action**

If the index is LF and the working tree is CRLF, I’d check attributes and checkout settings. Ignoring end-of-line whitespace is only a clue because it can conceal real edits. I’d agree on repository attributes, isolate normalization in a reviewed change and reapply the functional edit separately.

**Result to verify**

I’d verify a fresh checkout on supported platforms and run the script through the real CI interpreter.

**Rollback boundary**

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

[Open the incident card](../cheatsheets/git.md#case-g406)

</details>

[Scenarios ↑](#scenarios)

## G407

**CI builds the wrong version from a tag. What evidence do you collect?**

<details><summary>Answer and follow-up</summary>

P1 · Original scenario · [G23](https://git-scm.com/docs/git-clone) · [G28](https://git-scm.com/docs/git-rev-parse) · [G34](https://git-scm.com/docs/git-ls-remote) · [G17](https://git-scm.com/docs/git-tag)

**Situation and task**

I’d compare the requested tag, checked-out commit and artifact provenance before allowing promotion. I’d check whether the trigger built a merge result or used a shallow clone.

**Action**

An annotated tag can have its own object ID and a peeled commit. I’d compare the resolved commit with the build SHA. If those agree I’d investigate stale caches and artifact selection. I’d fix checkout or artifact selection, then rebuild from the verified immutable revision and record the new digest.

**Result to verify**

I’d trace the selected tag through the commit and build record to the exact deployed digest.

**Rollback boundary**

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

[Open the incident card](../cheatsheets/git.md#case-g407)

</details>

[Scenarios ↑](#scenarios)

## Tricky

- [G501 · Why can ours and theirs look reversed during a rebase?](#g501)
- [G502 · Can reflog recover everything after a hard reset?](#g502)
- [G503 · Does a clean git status prove that a build is reproducible?](#g503)
- [G504 · If I revert a merge, can I merge the same branch again to restore everything?](#g504)
- [G505 · Is origin/main always the current state of GitHub’s main branch?](#g505)

## G501

**Why can ours and theirs look reversed during a rebase?**

<details><summary>Answer and follow-up</summary>

P0 · Documentation-based · [G6](https://git-scm.com/docs/git-rebase) · [G5](https://git-scm.com/docs/git-merge)

**Say it aloud**

During an ordinary merge, ours generally represents the current branch. During a rebase, Git is replaying commits onto another history, so ours is the rebased result so far and theirs is the commit being replayed. I check the operation and inspect each side before resolving.

For a port change on the upstream branch and a feature change to the same line, picking one full side could discard a valid requirement. I’d reconstruct and test the combined setting.

**Follow-up — Is stage 1 always present?**

No. An add/add conflict may lack a common file version.

</details>

[Tricky ↑](#tricky)

## G502

**Can reflog recover everything after a hard reset?**

<details><summary>Answer and follow-up</summary>

P0 · Documentation-based · [G10](https://git-scm.com/docs/git-reflog) · [G7](https://git-scm.com/docs/git-reset)

**Say it aloud**

No. Reflogs record local reference movements, so they can often help recover a previously committed tip that still exists. They do not record every edit in a working directory, and entries expire. Unreachable objects can eventually be pruned.

I’d protect the repository from cleanup, inspect candidate commits and create a recovery reference first. For uncommitted data I’d also check editor history and authorized backups.

**Follow-up — Would a teammate have my reflog?**

Normally no. Their local references may independently contain a shared commit.

</details>

[Tricky ↑](#tricky)

## G503

**Does a clean git status prove that a build is reproducible?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [G12](https://git-scm.com/docs/git-stash) · [G2](https://git-scm.com/docs/git-status)

**Say it aloud**

No. It describes tracked changes and visible untracked files relative to local state. Ignored files, tool versions, environment variables and external dependencies can still differ. I’d compare the exact revision and build inputs in a clean isolated checkout.

If a local build reads an ignored configuration file absent from CI, git status can look clean in both places. I’d declare the input explicitly and supply sensitive values through the authorized secret mechanism.

**Follow-up — What would you record for a release?**

Commit, dependency locks, builder version, parameters and artifact digest.

</details>

[Tricky ↑](#tricky)

## G504

**If I revert a merge, can I merge the same branch again to restore everything?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [G8](https://git-scm.com/docs/git-revert) · [G5](https://git-scm.com/docs/git-merge)

**Say it aloud**

Usually that will not restore the reverted tree changes by itself. The original merge still belongs to the ancestry, even though a later commit reversed its effect. Git may therefore consider the previous commits already integrated.

I’d inspect the history and decide whether to revert the revert or introduce a new corrected change. I’d test the intended final tree and later merges before release.

**Follow-up — What if the branch gained new commits?**

A later merge can bring in new changes while still omitting the previously reverted effects.

</details>

[Tricky ↑](#tricky)

## G505

**Is origin/main always the current state of GitHub’s main branch?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [G13](https://git-scm.com/docs/git-fetch) · [G39](https://git-scm.com/docs/git-remote) · [G29](https://git-scm.com/docs/git-branch)

**Say it aloud**

No. It is a local remote-tracking reference reflecting what Git last learned under the fetch configuration. It can become stale immediately. I’d check which remote and upstream the branch actually uses, refresh the intended remote and compare again.

If two developers both fetched a minute ago, another push can still make their views outdated. The server’s acceptance rules matter at update time.

**Follow-up — Does origin have a special identity?**

No. It is a conventional remote name and can point to different repositories across clones.

</details>

[Tricky ↑](#tricky)

## Labs

## A · Controlled conflict

In a **new disposable repository** make a baseline file containing blue. Branch from it. Change the same line to green on the feature and red on main, committing each. Start a normal merge of the feature into main.

**Pass** if you predict the left-right counts, explain the index stages and recover the clean pre-merge state. These are local **C** operations in a lab only.

<details><summary>Check</summary>

Before integration the unique counts are 1 and 1. The conflict is UU. Stages 1, 2 and 3 contain blue, red and green respectively. A merge abort from this clean baseline restores red.

</details>

## B · Rescue a detached change

Use a separate disposable checkout. Check out a commit without a branch and create a harmless draft commit. Give it a new branch name before leaving. Switch to main and inspect the draft through the branch.

**Pass** if you can recover the exact draft content without moving main. Explain what the local reflog could do if you had forgotten to name the commit.

## C · Undo without hiding history

On a clean disposable branch create one ordinary change. Record the previous file content. Revert that single change.

**Pass** if the file matches its previous state, the original change and its inverse both remain in history, and you can explain why a database migration would need separate treatment.

[Home](../README.md) · [Concepts](../interview-questions/git-concepts.md) · [Scenarios and tricky](../interview-questions/git-scenarios-and-tricky.md) · [Debug](../cheatsheets/git.md) · [Speaking guide](../SPEAKING.md)
