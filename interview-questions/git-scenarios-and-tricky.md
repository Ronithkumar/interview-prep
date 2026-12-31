# Git and GitHub · 45 scenario and tricky questions

[Home](../README.md) · [Concepts](../interview-questions/git-concepts.md) · [Debug](../cheatsheets/git.md) · [Speaking guide](../SPEAKING.md)

Give the impact, your first check, a competing explanation and a recovery test before reading the answer. [Risk labels](../cheatsheets/README.md#risk-labels)

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
Each topic starts with **Scenarios** and then **Tricky questions**, where available. Cover the answer and speak first. [Practice labs](#labs)

- [1. Working copy, history and recovery](#topic-1) · 15 questions · [Scenarios](#g403) / [Tricky](#g502)
- [2. Collaborative integration and push safety](#topic-2) · 13 questions · [Scenarios](#g401) / [Tricky](#g501)
- [3. Release provenance and secret exposure](#topic-3) · 12 questions · [Scenarios](#g405) / [Tricky](#g503)
- [4. Remote recovery, trust and repository integrity](#topic-4) · 5 questions · [Scenarios](#g415) / [Tricky](#g520)

<a name="topic-1"></a>
## 1. Working copy, history and recovery

**Scenarios**

<a name="g403"></a>
### 1. You switched away from a detached commit. Is the work gone?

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

*References:* P0 · Original scenario · [G10](https://git-scm.com/docs/git-reflog) · [G22](https://git-scm.com/docs/git-switch) · [G29](https://git-scm.com/docs/git-branch)

<a name="g404"></a>
### 2. A merged release broke production. How do you undo it?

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

*References:* P0 · Original scenario · [G8](https://git-scm.com/docs/git-revert) · [G5](https://git-scm.com/docs/git-merge) · [G31](https://git-scm.com/docs/gitrevisions)

<a name="g406"></a>
### 3. A change from Windows marks every line modified. What would you do?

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

*References:* P1 · Original scenario · [G20](https://git-scm.com/docs/gitattributes) · [G2](https://git-scm.com/docs/git-status) · [G3](https://git-scm.com/docs/git-diff)

<a name="g408"></a>
### 4. A checkout fails because local changes would be overwritten. How do you recover safely?

**Situation and task**

I’d confirm the checkout path, current branch and whether the affected edits are tracked, staged or untracked. The task is to change branches without losing uncommitted work.

**Action**

I’d determine whether the edits are intentionally uncommitted, staged or untracked. I’d preserve them by committing to a private WIP branch or using a deliberate stash that includes the necessary paths. Then change branches and apply the work to the correct base only after review.

**Result to verify**

I’d compare the recovered staged and unstaged diffs with the saved version and run the relevant tests.

**Rollback boundary**

If the new checkout is wrong, return to the original branch and recover from the named WIP or preserved stash without resetting existing history.

**Follow-up — Would --force be safe here?**

No. It may discard conflicting local changes.

**Prevent recurrence**

I’d use worktrees for urgent separate work; avoid implicit force checkout.

[Commands and interpretation](../cheatsheets/git.md#case-g408)

*References:* P0 · Original scenario · [git-stash](https://git-scm.com/docs/git-stash)

<a name="g409"></a>
### 5. A newly added file is absent from the commit even after git add. What do you inspect?

**Situation and task**

I’d confirm the intended file path, ignore rule and whether the content is safe to version. A missing staging entry is not proof that the file never existed.

**Action**

An ignore pattern or staging scope may explain the missing file. I’d confirm the file is intended for version control and has no real secret. I’d adjust the precise ignore rule or stage the approved safe file explicitly; do not blanket-force-add configuration.

**Result to verify**

I’d check the staged file list and diff before commit; confirm unrelated ignored files remain ignored.

**Rollback boundary**

Restore the previous ignore rule if the new pattern exposes generated or sensitive files.

**Follow-up — Does ignore remove an already tracked file?**

No. It affects untracked path discovery.

**Prevent recurrence**

Track safe templates and use secret injection for runtime values.

[Commands and interpretation](../cheatsheets/git.md#case-g409)

*References:* P0 · Original scenario · [git-check-ignore](https://git-scm.com/docs/git-check-ignore)

<a name="g414"></a>
### 6. A developer reports file mode changes after moving between Windows and Linux. What do you check?

**Situation and task**

I’d identify the affected checkout platform, committed executable bit and working-tree changes before treating all mode changes as noise.

**Action**

I’d determine whether the index has executable bit 100755 or 100644 and whether the filesystem reports modes reliably. I’d keep intended executable changes separate from accidental noise; if the filesystem is unreliable consider repository-local configuration rather than hiding real changes globally.

**Result to verify**

I’d check the committed mode and run the script directly in the target Linux runner.

**Rollback boundary**

I’d return to the known mode using a reviewed change and preserve intentional executable bits.

**Follow-up — Does setting core.filemode false change a committed executable bit?**

No. It affects working-tree mode detection.

**Prevent recurrence**

Enforce executable script expectations in CI and document workstation limitations.

[Commands and interpretation](../cheatsheets/git.md#case-g414)

*References:* P1 · Original scenario · [git-config](https://git-scm.com/docs/git-config)

<a name="g416"></a>
### 7. An accidental commit exists on the wrong local branch. What do you do?

**Situation and task**

I’d check whether the accidentally committed change is unique and whether the original branch is shared. I’d avoid rewriting shared history.

**Action**

I’d establish whether the commit has already been shared. First preserve it at a rescue ref and transfer only the intended patch to the correct branch. For an unpublished wrong branch use an agreed history adjustment after securing all edits; if shared, make a reviewed revert instead of rewriting.

**Result to verify**

I’d check both target and original branch trees and commit ancestry, then run tests.

**Rollback boundary**

If transfer fails abort the cherry-pick and keep original and recovery refs intact.

**Follow-up — Does cherry-pick keep the original SHA?**

Normally no; it creates a commit with different parentage and metadata.

**Prevent recurrence**

I’d check the branch before committing and use distinct worktrees for unrelated tasks.

[Commands and interpretation](../cheatsheets/git.md#case-g416)

*References:* P0 · Original scenario · [git-cherry-pick](https://git-scm.com/docs/git-cherry-pick)

<a name="g418"></a>
### 8. A build is using a stale Git worktree on a reused runner. How do you prove it?

**Situation and task**

I’d identify workspace, exact checkout SHA, staged and ignored state, and which artifacts actually ran. Reused runner content can be stale.

**Action**

I’d compare checkout directory, SHA, staged and ignored state with the pipeline’s expected revision. A reused workspace can contain generated files, modified sources or cache state. I’d run the same build from a fresh isolated workspace with declared inputs to validate the hypothesis.

**Result to verify**

I’d verify revision, artifact digest and behavior on a clean runner.

**Rollback boundary**

Retain evidence and stop use of the stale runner without deleting unrelated jobs’ data.

**Follow-up — Does git status with no changes certify the absence of ignored build artifacts?**

No.

**Prevent recurrence**

I’d use disposable workspaces and explicit caches keyed by dependency/build inputs.

[Commands and interpretation](../cheatsheets/git.md#case-g418)

*References:* P0 · Original scenario · [git-status](https://git-scm.com/docs/git-status)

<a name="g423"></a>
### 9. A linked worktree refuses a branch checkout because it is already checked out. What do you do?

**Situation and task**

I’d identify the existing linked worktree and its owner before modifying anything. A branch already checked out is a safety boundary.

**Action**

I’d identify the existing checkout and its owner. I’d avoid forcing the same branch into a second working copy. I’d use the existing clean checkout if it is yours, or create a separate branch/detached review checkout at the intended SHA. I’d protect work in stale directories before administrative cleanup.

**Result to verify**

I’d verify the correct branch and revision in each worktree, then run tests in the intended directory.

**Rollback boundary**

If the alternate checkout is wrong, leave the original worktree unchanged and remove only the clean confirmed disposable checkout.

**Follow-up — Can linking multiple worktrees isolate untrusted code from each other?**

No.

**Prevent recurrence**

I’d use unique branch names and remove finished worktrees through Git rather than filesystem deletion.

[Commands and interpretation](../cheatsheets/git.md#case-g423)

*References:* P1 · Original scenario · [git-worktree](https://git-scm.com/docs/git-worktree)

**Tricky questions**

<a name="g502"></a>
### 10. Can reflog recover everything after a hard reset?

**Interview answer**

No. Reflogs record local reference movements, so they can often help recover a previously committed tip that still exists. They do not record every edit in a working directory, and entries expire. Unreachable objects can eventually be pruned.

I’d protect the repository from cleanup, inspect candidate commits and create a recovery reference first. For uncommitted data I’d also check editor history and authorized backups.

**Follow-up — Would a teammate have my reflog?**

Normally no. Their local references may independently contain a shared commit.

*References:* P0 · Documentation-based · [G10](https://git-scm.com/docs/git-reflog) · [G7](https://git-scm.com/docs/git-reset)

<a name="g506"></a>
### 11. If all files appear committed, why might git diff show nothing but git status show untracked files?

**Interview answer**

Default diff compares tracked/index-visible content. Untracked files are not part of that comparison. Status enumerates them separately, so no diff does not mean every file is in the repository.

**Follow-up — How do you inspect what would be added?**

Review status and file content before explicitly staging.

*References:* P0 · Documentation-based · [git-diff](https://git-scm.com/docs/git-diff)

<a name="g507"></a>
### 12. Does git add . stage files outside the current directory?

**Interview answer**

The dot pathspec restricts scope to that directory and descendants. Running it from a nested directory does not stage unrelated edits elsewhere. I check the repository root and status before committing rather than assuming all files were selected.

**Follow-up — What does git add -A without a pathspec do in modern Git?**

It normally updates the entire working tree index.

*References:* P1 · Documentation-based · [git-add](https://git-scm.com/docs/git-add)

<a name="g508"></a>
### 13. Does git stash pop remove a stash when it conflicts?

**Interview answer**

A successful pop applies and removes the stash; a conflict generally leaves it for manual resolution and later removal. I verify the list and inspect the working state before deciding what to do. Never assume a conflicted stash was lost.

**Follow-up — What is safer when testing recovery?**

Use apply and preserve the entry until validation.

*References:* P0 · Documentation-based · [git-stash](https://git-scm.com/docs/git-stash)

<a name="g511"></a>
### 14. What happens to an ignored file after you use git clean -fd?

**Interview answer**

By default clean excludes ignored files, while -d permits untracked directory removal and -f authorizes removal. Adding -x changes the effect to include ignored files. I never run destructive clean against an unverified working directory and use the matching dry-run to see candidates.

**Follow-up — Which flag makes clean show what it would remove without deleting?**

-n.

*References:* P0 · Documentation-based · [git-clean](https://git-scm.com/docs/git-clean)

<a name="g517"></a>
### 15. Can Git reconstruct an unstaged file from a remote branch?

**Interview answer**

Only if the desired content exists in reachable history or another recoverable copy. A remote cannot infer bytes that were never stored or transferred. I look in editor backups and authorized snapshots rather than performing destructive recovery attempts.

**Follow-up — Does git add create a commit?**

No, though it may write an indexed blob object.

*References:* P0 · Documentation-based · [git-reflog](https://git-scm.com/docs/git-reflog)

<a name="topic-2"></a>
## 2. Collaborative integration and push safety

**Scenarios**

<a name="g401"></a>
### 16. Two branches conflict in deployment configuration. How do you resolve it?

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

*References:* P0 · Original scenario · [G5](https://git-scm.com/docs/git-merge) · [G6](https://git-scm.com/docs/git-rebase) · [G30](https://git-scm.com/docs/git-ls-files) · [G3](https://git-scm.com/docs/git-diff) · [E40](../research/INTERVIEW-EXPERIENCES.md#e40)

<a name="g402"></a>
### 17. Your push was rejected. How do you avoid losing someone else’s work?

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

*References:* P0 · Original scenario · [G15](https://git-scm.com/docs/git-push) · [G13](https://git-scm.com/docs/git-fetch) · [G21](https://git-scm.com/docs/git-rev-list) · [G26](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)

<a name="g410"></a>
### 18. A PR has unexpected commits from another feature. What would you do?

**Situation and task**

I’d confirm the expected PR base, feature dependencies and whether the branch is shared. Separate a wrong base from accidental commits.

**Action**

I’d confirm the PR's intended base and refresh the known upstream before making decisions. A stacked branch may intentionally include its parent. If the base is wrong, change the PR base if policy allows; otherwise build a clean branch from the right base and cherry-pick only reviewed commits.

**Result to verify**

I’d compare the new PR diff, commit set and tests to the intended scope.

**Rollback boundary**

I’d keep the original tip until the replacement PR has been confirmed. I would not force-update a shared branch without coordination.

**Follow-up — Can changing the PR base affect its review history?**

Yes. Reassess existing reviews and diff after changing it.

**Prevent recurrence**

Agree on stacked PR workflow and check the actual base when opening.

[Commands and interpretation](../cheatsheets/git.md#case-g410)

*References:* P0 · Original scenario · [git-merge-base](https://git-scm.com/docs/git-merge-base)

<a name="g420"></a>
### 19. A merge resolution was accepted but a staging deployment now fails. How do you trace it?

**Situation and task**

I’d identify the exact two-parent merge, failing deployment contract and known-good compatible artifact. A text-level merge can be logically wrong.

**Action**

For a verified two-parent merge compare the final tree to each parent and check the rendered deployment plan. A syntactically clean resolution may combine incompatible units, credentials or resource names. I’d fix the specific incompatibility on an approved branch and validate against the actual environment.

**Result to verify**

I’d confirm deploy plan, service health and the resolved diff; verify both feature requirements.

**Rollback boundary**

If a release was promoted, use the known-good artifact only after checking external data/schema compatibility.

**Follow-up — Do matching line endings prove a correct merge resolution?**

No.

**Prevent recurrence**

I’d review semantic invariants after merge, not just conflict markers.

[Commands and interpretation](../cheatsheets/git.md#case-g420)

*References:* P0 · Original scenario · [git-diff](https://git-scm.com/docs/git-diff)

**Tricky questions**

<a name="g501"></a>
### 20. Why can ours and theirs look reversed during a rebase?

**Interview answer**

During an ordinary merge, ours generally represents the current branch. During a rebase, Git is replaying commits onto another history, so ours is the rebased result so far and theirs is the commit being replayed. I check the operation and inspect each side before resolving.

For a port change on the upstream branch and a feature change to the same line, picking one full side could discard a valid requirement. I’d reconstruct and test the combined setting.

**Follow-up — Is stage 1 always present?**

No. An add/add conflict may lack a common file version.

*References:* P0 · Documentation-based · [G6](https://git-scm.com/docs/git-rebase) · [G5](https://git-scm.com/docs/git-merge)

<a name="g504"></a>
### 21. If I revert a merge, can I merge the same branch again to restore everything?

**Interview answer**

Usually that will not restore the reverted tree changes by itself. The original merge still belongs to the ancestry, even though a later commit reversed its effect. Git may therefore consider the previous commits already integrated.

I’d inspect the history and decide whether to revert the revert or introduce a new corrected change. I’d test the intended final tree and later merges before release.

**Follow-up — What if the branch gained new commits?**

A later merge can bring in new changes while still omitting the previously reverted effects.

*References:* P1 · Documentation-based · [G8](https://git-scm.com/docs/git-revert) · [G5](https://git-scm.com/docs/git-merge)

<a name="g505"></a>
### 22. Is origin/main always the current state of GitHub’s main branch?

**Interview answer**

No. It is a local remote-tracking reference reflecting what Git last learned under the fetch configuration. It can become stale immediately. I’d check which remote and upstream the branch actually uses, refresh the intended remote and compare again.

If two developers both fetched a minute ago, another push can still make their views outdated. The server’s acceptance rules matter at update time.

**Follow-up — Does origin have a special identity?**

No. It is a conventional remote name and can point to different repositories across clones.

*References:* P1 · Documentation-based · [G13](https://git-scm.com/docs/git-fetch) · [G39](https://git-scm.com/docs/git-remote) · [G29](https://git-scm.com/docs/git-branch)

<a name="g509"></a>
### 23. Does git branch --contains tell you whether a squash-merged patch is present?

**Interview answer**

It reports ancestry containing the queried commit object. A squash creates a different commit with a combined patch, so equivalent changes may be present without containing the original object. I review the actual tree or patch evidence before declaring work absent.

**Follow-up — Can cherry-pick produce the same situation?**

Yes.

*References:* P0 · Documentation-based · [git-branch](https://git-scm.com/docs/git-branch)

<a name="g510"></a>
### 24. Why might git log A..B and git diff A..B not mean the same thing?

**Interview answer**

Log uses the two-dot syntax as a reachability set: commits reachable from B but not A. Diff compares two endpoints, and two-dot is another way to express an endpoint comparison. I choose the command based on whether I need commit ancestry or content changes.

**Follow-up — What does git diff A...B compare?**

The merge base of A and B against B, in the ordinary two-commit case.

*References:* P1 · Documentation-based · [gitrevisions](https://git-scm.com/docs/gitrevisions)

<a name="g512"></a>
### 25. Does a git fetch update your working directory to main?

**Interview answer**

Not in the normal remote-tracking fetch configuration. It transfers objects and updates selected refs; integration is separate. Custom refspecs can target different refs, so I inspect configuration instead of assuming every fetch behaves identically.

**Follow-up — What command combines fetch and integration?**

git pull, using its configured or specified strategy.

*References:* P0 · Documentation-based · [git-fetch](https://git-scm.com/docs/git-fetch)

<a name="g515"></a>
### 26. Does git pull --ff-only merge divergent histories?

**Interview answer**

No. Under fast-forward-only policy, an integration requiring movement across divergent history is rejected rather than making a merge commit. Fetching may have already updated remote-tracking refs. I inspect the graph before choosing a deliberate integration strategy.

**Follow-up — What if the local branch already contains the upstream?**

There may be nothing to integrate.

*References:* P0 · Documentation-based · [git-pull](https://git-scm.com/docs/git-pull)

<a name="g516"></a>
### 27. Does git bisect always identify a single causal change?

**Interview answer**

It locates a boundary according to the caller’s test and ancestry assumptions. Flaky tests, interaction effects and skipped revisions can give misleading or ambiguous results. I confirm the selected commit by reproducing against its relevant parent and investigating the code path.

**Follow-up — How should an untestable revision be classified?**

Skip it rather than inventing good/bad evidence.

*References:* P1 · Documentation-based · [git-bisect](https://git-scm.com/docs/git-bisect)

<a name="g518"></a>
### 28. Does a successful push mean the PR was merged?

**Interview answer**

No. It confirms the server accepted requested ref updates, within the reported outcome. PR review, checks and merge are separate server operations. I check the PR merged status and resulting base SHA before reporting a release.

**Follow-up — Does pushing a feature branch automatically deploy main?**

Only if the configured pipeline intentionally does that.

*References:* P0 · Documentation-based · [git-push](https://git-scm.com/docs/git-push)

<a name="topic-3"></a>
## 3. Release provenance and secret exposure

**Scenarios**

<a name="g405"></a>
### 29. A credential was committed and pushed. Is deleting the file enough?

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

*References:* P0 · Original scenario · [G25](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository) · [X34](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

<a name="g407"></a>
### 30. CI builds the wrong version from a tag. What evidence do you collect?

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

*References:* P1 · Original scenario · [G23](https://git-scm.com/docs/git-clone) · [G28](https://git-scm.com/docs/git-rev-parse) · [G34](https://git-scm.com/docs/git-ls-remote) · [G17](https://git-scm.com/docs/git-tag)

<a name="g411"></a>
### 31. A required GitHub check remains pending despite a successful CI job. Where do you look?

**Situation and task**

I’d identify the exact PR or merge-group SHA, the required check name and check source. Local success is not the same as satisfying branch policy.

**Action**

I’d compare the PR head or merge-group SHA with the status SHA, expected status name and app. A renamed job, skipped workflow or missing merge_group trigger may never publish the expected check. I’d fix the correct workflow or approved ruleset configuration rather than disabling governance.

**Result to verify**

I’d verify the expected check is reported by the approved source on the exact revision and passes before merge.

**Rollback boundary**

I’d revert the workflow change if validation shows it reported against the wrong revision; keep the protected branch blocked until safe.

**Follow-up — Should you bypass branch protection for a green local test?**

No. Resolve the discrepancy using the team process.

**Prevent recurrence**

I’d keep required check names unique and test the merge-group workflow when using a queue.

[Commands and interpretation](../cheatsheets/git.md#case-g411)

*References:* P0 · Original scenario · [GitHub Docs · Troubleshooting required status checks](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks)

<a name="g412"></a>
### 32. A Git checkout in CI cannot authenticate to a private submodule. How do you troubleshoot?

**Situation and task**

I’d identify the missing submodule path, pinned gitlink, URL and exact authentication or missing-object error. I’d keep all URL and auth output private.

**Action**

I’d inspect submodule URL and pinned gitlink without exposing credential-bearing URLs. If the path is missing or inaccessible, distinguish authentication, permission and missing object errors. I’d configure an authorized scoped read credential for that repository and fetch the pinned revision.

**Result to verify**

I’d verify the submodule commit equals the recorded gitlink and the build runs on a clean CI checkout.

**Rollback boundary**

I’d revert any URL or credential configuration that expands access beyond the required repository; hold release if the revision remains unavailable.

**Follow-up — Does submodule update --remote fix a missing pinned commit?**

It changes selection to a remote-tracking branch and can undermine reproducibility.

**Prevent recurrence**

I’d use pinned submodule revisions and narrow CI credentials; rotate secrets as necessary.

[Commands and interpretation](../cheatsheets/git.md#case-g412)

*References:* P0 · Original scenario · [git-submodule](https://git-scm.com/docs/git-submodule)

<a name="g413"></a>
### 33. A release pipeline cannot generate version from git describe. What would you investigate?

**Situation and task**

I’d identify the build SHA, local tag availability, checkout depth and versioning policy. A describe error can reflect missing ancestry or an unsuitable tag set.

**Action**

The pipeline may have a shallow checkout, missing tags, no reachable tag or use of lightweight tags without --tags. I’d determine the versioning policy first, then fetch the needed history and tags using approved remote access. I’d avoid inventing a release version when provenance is incomplete.

**Result to verify**

I’d confirm the tag or fallback version maps to the exact build commit and artifact digest.

**Rollback boundary**

I’d block publication while source/version mapping is uncertain; retain last known compatible release.

**Follow-up — Does git describe search every tag in the remote?**

No. It uses available local objects and tag references.

**Prevent recurrence**

Make checkout depth and version derivation explicit in the pipeline.

[Commands and interpretation](../cheatsheets/git.md#case-g413)

*References:* P0 · Original scenario · [git-describe](https://git-scm.com/docs/git-describe)

<a name="g419"></a>
### 34. A large file is rejected during push. How do you address it without losing history?

**Situation and task**

I’d find the oversized blob and all commits carrying it, and distinguish unpublished history from already shared commits.

**Action**

I’d identify whether the rejected object is in an unpublished commit or was already shared elsewhere. A delete in a later commit does not remove a blob from prior history. For unpublished work, preserve a copy and recreate only the necessary commits excluding the generated file, or use approved LFS if the source artifact belongs there.

**Result to verify**

I’d inspect the new commit history and confirm a clean server acceptance without excessive or sensitive objects.

**Rollback boundary**

I’d keep rescue material until all intended work is available; coordinate separately before rewriting shared history.

**Follow-up — Can gitignore alone fix an oversized blob in past commits?**

No.

**Prevent recurrence**

Store generated packages in artifact repositories and enforce size checks early.

[Commands and interpretation](../cheatsheets/git.md#case-g419)

*References:* P0 · Original scenario · [GitHub Docs · About large files on github](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)

<a name="g421"></a>
### 35. A security scan flags a dependency that is no longer in the latest source. What do you inspect?

**Situation and task**

Match the scanner subject to the actual artifact digest, source SHA, SBOM and effective dependency graph. The latest repository source may not be the scanned source.

**Action**

First compare the scanner subject digest or commit against the pipeline output; a stale artifact or SBOM can contain a dependency absent from current source. I’d inspect the effective lockfile and build inputs for the recorded revision. Build fresh with the approved corrected dependency and regenerate the SBOM rather than dismissing the result.

**Result to verify**

I’d confirm scanner results for the exact new digest and dependency graph; monitor deployment health.

**Rollback boundary**

I’d hold promotion or return to a verified safe artifact if the new build is not validated.

**Follow-up — Does deleting a package from the manifest necessarily remove transitive dependencies?**

No; resolve and verify the actual dependency graph.

**Prevent recurrence**

Bind scan evidence and SBOM to immutable artifacts and protect cache keys.

[Commands and interpretation](../cheatsheets/git.md#case-g421)

*References:* P0 · Original scenario · [git-log](https://git-scm.com/docs/git-log)

<a name="g422"></a>
### 36. A sparse checkout omits a build script, but the commit contains it. What now?

**Situation and task**

I’d verify that the path exists in the exact commit and whether sparse checkout suppresses it. Distinguish an absent source from a materialization choice.

**Action**

I’d confirm it is tracked at the revision and excluded by the sparse definition, not absent from the repository. Update the approved sparse paths to include its directory or use a full checkout if tooling requires it. I would not add the missing file as a duplicate.

**Result to verify**

I’d verify the expected path and build output on a fresh pipeline run.

**Rollback boundary**

Restore the prior sparse configuration if the expanded paths cause unacceptable runner cost, then use an approved alternative checkout.

**Follow-up — Does sparse checkout delete excluded files from commits?**

No.

**Prevent recurrence**

I’d test sparse patterns against complete build inputs.

[Commands and interpretation](../cheatsheets/git.md#case-g422)

*References:* P1 · Original scenario · [git-sparse-checkout](https://git-scm.com/docs/git-sparse-checkout)

**Tricky questions**

<a name="g503"></a>
### 37. Does a clean git status prove that a build is reproducible?

**Interview answer**

No. It describes tracked changes and visible untracked files relative to local state. Ignored files, tool versions, environment variables and external dependencies can still differ. I’d compare the exact revision and build inputs in a clean isolated checkout.

If a local build reads an ignored configuration file absent from CI, git status can look clean in both places. I’d declare the input explicitly and supply sensitive values through the authorized secret mechanism.

**Follow-up — What would you record for a release?**

Commit, dependency locks, builder version, parameters and artifact digest.

*References:* P1 · Documentation-based · [G12](https://git-scm.com/docs/git-stash) · [G2](https://git-scm.com/docs/git-status)

<a name="g513"></a>
### 38. Does the same file content imply the same commit SHA?

**Interview answer**

A blob ID may match for identical bytes under one object format, yet commits also encode trees, parents, author/committer metadata and message. Rebase can therefore change commit identity while preserving a patch. I record both commit and artifact digest in release evidence.

**Follow-up — Could two commits refer to the same tree?**

Yes.

*References:* P1 · Documentation-based · [git-cat-file](https://git-scm.com/docs/git-cat-file)

<a name="g514"></a>
### 39. Does an annotated tag SHA necessarily equal the deployed commit SHA?

**Interview answer**

No. The tag ref may point to a tag object rather than directly to a commit. Resolve a verified release tag to its commit target, for example with the ^{commit} suffix, then compare with the build metadata.

**Follow-up — Can a tag point to a non-commit object?**

Yes; resolving to a commit would then fail if no commit target can be found.

*References:* P0 · Documentation-based · [git-rev-parse](https://git-scm.com/docs/git-rev-parse)

<a name="g519"></a>
### 40. Can a commit be referenced by a short hash across every clone forever?

**Interview answer**

An abbreviation is only usable when unique among the available objects. A larger repository can make an abbreviation ambiguous, and a clone may lack that object. Deployment provenance should use the full resolved ID.

**Follow-up — Can git rev-parse --verify resolve a candidate ref?**

Yes; add an object-type suffix where type matters.

*References:* P1 · Documentation-based · [git-rev-parse](https://git-scm.com/docs/git-rev-parse)

<a name="topic-4"></a>
## 4. Remote recovery, trust and repository integrity

**Scenarios**

<a name="g415"></a>
### 41. A deployment branch was deleted remotely. Can you recover its last revision?

**Situation and task**

I’d identify the deleted branch, whether deletion was intentional, the exact last valid revision and sources holding unique commits.

**Action**

I’d find the last known release SHA in build records, clones or refs. I’d inspect a candidate’s object and ancestry; create a uniquely named local rescue branch without disturbing existing branches. Restore the remote ref only through approved review and after checking whether deletion was intentional.

**Result to verify**

I’d check restored reference and expected artifact provenance; do not assume branch existence validates the release.

**Rollback boundary**

If the candidate is wrong keep the current deployment branch unchanged and choose another verified source.

**Follow-up — What if every clone pruned the object?**

Check authorized backups, bundles and release records; Git cannot reconstruct a missing object from its hash.

**Prevent recurrence**

I’d use protected release refs and immutable artifact records.

[Commands and interpretation](../cheatsheets/git.md#case-g415)

*References:* P0 · Original scenario · [git-reflog](https://git-scm.com/docs/git-reflog)

<a name="g417"></a>
### 42. A git push is unexpectedly rejected by a signed-commit rule. What is the right response?

**Situation and task**

I’d confirm the exact offending commit and signature rule. I’d treat Git author metadata and signature verification as different checks.

**Action**

I’d identify the exact violating commits and the server rule. I’d check locally which signer and trust mechanism the project uses; verify the deployment identity rather than turning the policy off. If private history must be recreated with signatures, protect the earlier tip and follow approval for rewritten commits.

**Result to verify**

I’d verify signatures under team policy and successful checks on the final pushed revision.

**Rollback boundary**

Abort any history rewrite if key identity is uncertain; keep reviewed work available under its backup ref.

**Follow-up — Does amending an old signature preserve it?**

No; changing the commit object changes the signed content.

**Prevent recurrence**

I’d configure signing and access during onboarding, and distinguish unsigned from unverified.

[Commands and interpretation](../cheatsheets/git.md#case-g417)

*References:* P0 · Original scenario · [GitHub Docs · About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)

<a name="g424"></a>
### 43. A repository fetch is failing with missing objects or corrupt pack errors. What is your first move?

**Situation and task**

I’d collect Git error type, affected objects and storage health. Distinguish informational dangling objects from missing or malformed required objects.

**Action**

I’d treat connectivity or hash errors differently from informational dangling objects. I’d preserve local uniqueness and check disk reliability before modifying objects. I’d compare against a fresh authorized clone and known backup; transfer recoverable commits or use the clean clone rather than experimenting on the only copy.

**Result to verify**

I’d verify fsck, refs and known local changes in the rebuilt repository; run tests.

**Rollback boundary**

If migration fails preserve the original repository and avoid pruning or destructive repairs.

**Follow-up — Does dangling commit prove corruption?**

No; unreachable objects can be valid.

**Prevent recurrence**

Maintain tested backups, monitor storage, and avoid unsupported manual object edits.

[Commands and interpretation](../cheatsheets/git.md#case-g424)

*References:* P1 · Original scenario · [git-fsck](https://git-scm.com/docs/git-fsck)

**Tricky questions**

<a name="g520"></a>
### 44. If push protection blocks a secret, does that prove it was never exposed?

**Interview answer**

No. A blocked update protects that particular destination, but the value could already exist in a local commit, another remote, a fork or build logs. I identify the affected unpublished commits, remove the value from them and evaluate prior exposure with the security owner. I rotate a real credential if it may already have escaped, rather than bypassing the scanner.

**Follow-up — Is adding a later deletion commit enough to unblock the push?**

No. Remove the value from every offending commit included in the blocked update, using an approved history-recovery procedure.

*References:* P0 · Documentation-based · [GitHub Docs · Push protection on the command line](https://docs.github.com/en/code-security/how-tos/secure-your-secrets/work-with-leak-prevention/push-protection-on-the-command-line)

<a name="g521"></a>
### 45. Can you treat GitHub's Verified badge as a code quality approval?

**Interview answer**

No. It indicates a signature verification outcome under the host’s policy, not a review, test or deploy approval. I still check the trusted signer, exact revision, required checks and artifact provenance.

**Follow-up — Does a valid signing key guarantee an uncompromised workstation?**

No.

*References:* P1 · Documentation-based · [git-verify-commit](https://git-scm.com/docs/git-verify-commit)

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


## D · Three snapshots

In a new disposable repository, commit a baseline file. Edit it and stage that version, then make one more unstaged edit. Use status and inspect the staged and unstaged diffs separately.

**Pass** if you see both index and working-tree modifications, can explain which content a normal commit would include, and can unstage without discarding the second edit.

## E · Squash ancestry

In a disposable repository, create one branch from a baseline, make one commit there, then squash its change onto main and commit it. Record both the original and squash commit IDs.

**Pass** if the main tree contains the desired content but the original branch commit is not an ancestor of main. Explain why a branch ancestry check is not evidence of patch equivalence.

## F · Tags and checkout depth

Create an annotated tag in a disposable repository. Compare the tag object identity with its peeled commit. Create a local shallow clone using a file URL and inspect its visible history.

**Pass** if the annotated tag has a different object ID from its commit and the shallow clone reports limited history. Explain why a release version tool may need additional tags or ancestry.

## G · Worktree isolation

Add a disposable linked worktree on a newly named branch at a verified commit. Inspect worktree state. Attempt to add the already occupied branch in a separate disposable path without forcing.

**Pass** if the ordinary second checkout is refused, both original branches still have their expected content, and you can distinguish a worktree from a security boundary. Remove only the clean lab worktree.

## H · Stash conflict

In a disposable repository, stash an edit to one line, commit a competing edit to that line, and attempt to pop the stash. Inspect status and stash list before doing any recovery.

**Pass** if you see a conflict and the stash entry still exists. Explain why applying from a saved stash reference is safer than dropping the entry before verification.


[Home](../README.md) · [Concepts](../interview-questions/git-concepts.md) · [Scenarios and tricky](../interview-questions/git-scenarios-and-tricky.md) · [Debug](../cheatsheets/git.md) · [Speaking guide](../SPEAKING.md)
