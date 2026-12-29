# Git and GitHub · Interview questions

[Home](../README.md) · [Concepts](../interview-questions/git-concepts.md) · [Scenarios and tricky](../interview-questions/git-scenarios-and-tricky.md) · [Debug](../cheatsheets/git.md) · [Speaking guide](../SPEAKING.md)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Quick revision](#quick-revision) · [References](#references)

Assume a trusted project with a named upstream. State whether the branch is shared, whether work is committed and which operation is in progress before suggesting a recovery. Use disposable repos for history exercises.

## Basic

- [G101 · How would you explain Git and GitHub to a teammate?](#g101)
- [G102 · What happens between editing a file and committing it?](#g102)
- [G103 · What is a branch and what does HEAD point to?](#g103)
- [G104 · When would you fetch instead of pull?](#g104)
- [G105 · How do you explain merging and a fast-forward?](#g105)
- [G106 · When is a tag better than a branch?](#g106)
- [G107 · What does gitignore actually protect you from?](#g107)
- [G108 · What belongs in a pull request for an infrastructure change?](#g108)

## G101

**How would you explain Git and GitHub to a teammate?**

<details><summary>Answer and follow-up</summary>

P0 · Documentation-based · [G1](https://git-scm.com/docs/gitglossary) · [G40](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/about-pull-requests)

**Say it aloud**

Git records project snapshots and their history in a repository. GitHub hosts repositories and adds collaboration features such as pull requests, checks and branch protection. That distinction helps me decide whether an issue is local or remote.

If I can commit locally but a push is rejected, I’d check the remote, permissions, branch policy and history. My local commit does not disappear because the hosting service rejected a push.

**Follow-up — Can I work offline?**

Yes, for the history and objects available locally. Sharing new commits requires communication with a remote.

</details>

[Basic ↑](#basic)

## G102

**What happens between editing a file and committing it?**

<details><summary>Answer and follow-up</summary>

P0 · Documentation-based · [G1](https://git-scm.com/docs/gitglossary) · [G3](https://git-scm.com/docs/git-diff) · [G4](https://git-scm.com/docs/git-add)

**Say it aloud**

I think in three snapshots. HEAD usually represents the current commit, the index holds what I’m preparing to commit, and the working tree holds the files I’m editing. Git add records a file’s content at that moment. Later edits can remain unstaged.

Before committing I’d use `git diff --cached` to review the proposed change and `git diff` to see what I’m leaving behind. That lets me separate a release fix from unrelated work.

**Follow-up — Can the same file be staged and unstaged?**

Yes. Stage it and then edit it again.

</details>

[Basic ↑](#basic)

## G103

**What is a branch and what does HEAD point to?**

<details><summary>Answer and follow-up</summary>

P0 · Original on a reported topic · [G1](https://git-scm.com/docs/gitglossary) · [G22](https://git-scm.com/docs/git-switch) · [G29](https://git-scm.com/docs/git-branch) · [E1](../research/INTERVIEW-EXPERIENCES.md#e1)

**Say it aloud**

A branch is a movable reference to a commit. HEAD usually points to the current branch, so a new commit advances that branch. In detached mode HEAD points directly to a commit. New work can still be committed but needs a durable name if I intend to keep it.

When I inspect a release tag and discover a needed fix, I’d create a named branch before leaving that checkout.

**Follow-up — Does creating a branch duplicate every file?**

No. It creates a reference to an existing commit.

</details>

[Basic ↑](#basic)

## G104

**When would you fetch instead of pull?**

<details><summary>Answer and follow-up</summary>

P0 · Documentation-based · [G13](https://git-scm.com/docs/git-fetch) · [G14](https://git-scm.com/docs/git-pull) · [G39](https://git-scm.com/docs/git-remote)

**Say it aloud**

I fetch when I want to update my view of the remote before changing the current branch. Pull fetches and then integrates according to the selected strategy and configuration. That integration step can fast-forward, merge, rebase or refuse to proceed.

On a shared release branch I’d inspect divergence first and use fast-forward-only integration when that is the agreed policy. I don’t want a surprise local merge during a release.

**Follow-up — Does fetch change anything?**

Yes. It downloads objects and can update remote-tracking refs and metadata.

</details>

[Basic ↑](#basic)

## G105

**How do you explain merging and a fast-forward?**

<details><summary>Answer and follow-up</summary>

P0 · Original on a reported topic · [G5](https://git-scm.com/docs/git-merge) · [G36](https://git-scm.com/docs/git-merge-base) · [E1](../research/INTERVIEW-EXPERIENCES.md#e1)

**Say it aloud**

A merge integrates another line of history. If my current tip is already an ancestor of the incoming tip, a fast-forward can just advance the branch reference. When histories diverge, a normal merge combines changes from the common base and records both parents.

I’d use a merge commit when preserving the integration boundary matters. I’d choose fast-forward-only when divergence should stop the operation for review.

**Follow-up — Can a clean merge still introduce a bug?**

Yes. Text can combine cleanly while two changes disagree on behavior.

</details>

[Basic ↑](#basic)

## G106

**When is a tag better than a branch?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [G17](https://git-scm.com/docs/git-tag) · [G1](https://git-scm.com/docs/gitglossary)

**Say it aloud**

I use a branch for ongoing work and a tag to name a particular release point. An annotated tag has its own object with metadata and can be signed. Tags are intended to remain stable, but immutability needs repository policy.

For a production release I’d record the tag, resolved commit and artifact digest. Rebuilding from a movable branch name would make an incident harder to reconstruct.

**Follow-up — Does a signature prove a release is safe?**

No. It supports provenance when verified against a trusted key. Tests and reviews still matter.

</details>

[Basic ↑](#basic)

## G107

**What does gitignore actually protect you from?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [G19](https://git-scm.com/docs/gitignore) · [G33](https://git-scm.com/docs/git-check-ignore)

**Say it aloud**

Ignore rules help keep matching untracked files out of ordinary staging. They do not remove content that is already tracked or erase earlier commits. I’d use them for build output and local environment files alongside independent checks for sensitive material.

If an ignored file still appears in a diff, I’d check whether it was already tracked and locate the matching rule. If it contained a real credential I’d start incident response immediately.

**Follow-up — Can ignored content still be added deliberately?**

Yes. An ignore rule is not an access control.

</details>

[Basic ↑](#basic)

## G108

**What belongs in a pull request for an infrastructure change?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [G26](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) · [G40](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/about-pull-requests)

**Say it aloud**

I’d make the change small enough to explain its impact, include the intended behavior and show how I validated it. For infrastructure I’d add the affected account and environment, a sanitized change summary and concrete rollback conditions. Required checks and review should match the risk.

For a subnet policy change, I’d include the expected forward and return traffic and a negative test for unintended access. I’d keep sensitive deployment output private.

**Follow-up — Does an approval prove the latest commit was checked?**

It depends on review rules and whether approvals or checks became stale.

</details>

[Basic ↑](#basic)

## Intermediate

- [G201 · When would you merge and when would you rebase?](#g201)
- [G202 · How do you choose reset, restore or revert?](#g202)
- [G203 · How do soft, mixed and hard reset differ?](#g203)
- [G204 · How do you handle an urgent fix with unfinished work on your laptop?](#g204)
- [G205 · When is cherry-pick appropriate?](#g205)
- [G206 · What do ahead and behind actually mean?](#g206)
- [G207 · What happens when you amend a commit?](#g207)

## G201

**When would you merge and when would you rebase?**

<details><summary>Answer and follow-up</summary>

P0 · Original on a reported topic · [G5](https://git-scm.com/docs/git-merge) · [G6](https://git-scm.com/docs/git-rebase) · [E1](../research/INTERVIEW-EXPERIENCES.md#e1)

**Say it aloud**

I’d merge when preserving a shared history matters. Rebase replays selected commits on a new base and usually creates new commit IDs, so I prefer it for unpublished work or an explicitly coordinated branch. The trade-off is preserving topology versus a linear review sequence.

On a personal feature I might rebase onto current main, rerun tests and review the resulting diff. On a shared release branch I’d avoid making teammates reconcile rewritten history.

**Follow-up — Can rebase raise multiple conflicts?**

Yes. Each replayed commit can conflict separately.

</details>

[Intermediate ↑](#intermediate)

## G202

**How do you choose reset, restore or revert?**

<details><summary>Answer and follow-up</summary>

P0 · Documentation-based · [G7](https://git-scm.com/docs/git-reset) · [G8](https://git-scm.com/docs/git-revert) · [G9](https://git-scm.com/docs/git-restore)

**Say it aloud**

I ask what I want to change. Restore can replace selected working or staged content. Commit-mode reset moves the current tip and may update the index and worktree. Revert records a compensating change. On a shared branch I’d normally revert because other people already depend on the existing history.

If I merely staged a file too early, I’d unstage that path and keep my edits. If a deployed commit is faulty I’d review a revert and check any external side effects.

**Follow-up — Why is hard reset risky?**

It can discard tracked work and remove obstructing untracked paths.

</details>

[Intermediate ↑](#intermediate)

## G203

**How do soft, mixed and hard reset differ?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [G7](https://git-scm.com/docs/git-reset) · [G9](https://git-scm.com/docs/git-restore)

**Say it aloud**

For a commit-level reset, all three move the current tip. Soft leaves the index and working tree alone. Mixed also resets the index. Hard additionally resets the working tree to the target for tracked paths. I’d choose according to which local state needs to survive.

If I want to reorganize my own unpublished commit and keep the staged snapshot, soft fits. If I want to restage pieces, mixed may fit. I’d first protect any work I need.

**Follow-up — Does a path-only reset move the branch?**

No. That form updates selected index entries.

</details>

[Intermediate ↑](#intermediate)

## G204

**How do you handle an urgent fix with unfinished work on your laptop?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [G12](https://git-scm.com/docs/git-stash) · [G18](https://git-scm.com/docs/git-worktree)

**Say it aloud**

If I need to work in parallel, I’d create a separate worktree on a named fix branch from the approved base. That keeps the current worktree and its index intact. For a short interruption I might stash locally after checking whether untracked files need inclusion.

I’d restore with apply first, verify the result and retain the entry until I’m satisfied. A stash is local and should not be treated as an off-machine backup.

**Follow-up — Does a default stash capture new untracked files?**

No. The untracked option includes them, while ignored files require separate handling.

</details>

[Intermediate ↑](#intermediate)

## G205

**When is cherry-pick appropriate?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [G16](https://git-scm.com/docs/git-cherry-pick) · [G5](https://git-scm.com/docs/git-merge)

**Say it aloud**

I’d cherry-pick a focused change when I need its effect on another branch without integrating the whole feature. It usually records a new commit on the target. I’d inspect dependencies and the destination’s behavior because the same patch can mean something different there.

For a release backport I’d review the original fix, include prerequisite changes if needed, record its source and run the regression test on the release version.

**Follow-up — What if it conflicts?**

Resolve in context and continue, or abort the cherry-pick if the dependency assumptions are wrong.

</details>

[Intermediate ↑](#intermediate)

## G206

**What do ahead and behind actually mean?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [G2](https://git-scm.com/docs/git-status) · [G29](https://git-scm.com/docs/git-branch) · [G21](https://git-scm.com/docs/git-rev-list)

**Say it aloud**

They describe commits reachable from one tip but not the other, usually compared with a configured upstream. My local remote-tracking ref can be stale. I’d refresh the intended remote and use a symmetric difference with left-right counts to see both directions.

If `git rev-list --left-right --count HEAD...origin/main` prints 2 and 3, two commits are unique to HEAD and three to origin/main. I’d inspect both sets before integrating.

**Follow-up — Can histories differ yet files match?**

Yes. Different commits can produce the same tree.

</details>

[Intermediate ↑](#intermediate)

## G207

**What happens when you amend a commit?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [G32](https://git-scm.com/docs/git-commit) · [G1](https://git-scm.com/docs/gitglossary)

**Say it aloud**

Amend creates a replacement commit using the staged snapshot and selected metadata. Even a message-only change normally gives it a different ID. That matters for reviews, builds and anyone who already based work on the previous ID.

I’d use it for a small correction before sharing. Once others depend on the commit, I usually prefer a follow-up commit that preserves the history they reviewed.

**Follow-up — Does it automatically include every unstaged edit?**

No. The ordinary amend operation uses the index.

</details>

[Intermediate ↑](#intermediate)

## Advanced

- [G301 · What does Git store behind a commit?](#g301)
- [G302 · How would you find a regression across weeks of commits?](#g302)
- [G303 · What protection does force-with-lease provide and where can it fail?](#g303)
- [G304 · Why can a pull request diff differ from comparing two tips?](#g304)
- [G305 · A build works locally but lacks Git history or a dependency in CI. Why?](#g305)

## G301

**What does Git store behind a commit?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [G37](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects) · [G1](https://git-scm.com/docs/gitglossary) · [G31](https://git-scm.com/docs/gitrevisions)

**Say it aloud**

A commit refers to a tree, parent commits and metadata. A tree associates names and modes with blobs or other trees. A blob stores content independently of its filename. That lets identical content be reused across snapshots and lets a merge have multiple parents.

When a rollout differs from expectations, I’d inspect the tree of the exact build commit and compare it with the artifact. The current branch name may have moved since the build.

**Follow-up — Is a rename always stored as a rename operation?**

No. Git can infer a rename by comparing snapshots.

</details>

[Advanced ↑](#advanced)

## G302

**How would you find a regression across weeks of commits?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [G11](https://git-scm.com/docs/git-bisect)

**Say it aloud**

I’d start with a reproducible test, one known-good revision and one known-bad revision. Git bisect chooses intermediate revisions so each result narrows the suspect history. I’d use an isolated worktree because checkout changes files. I’d pin dependencies and skip genuinely untestable revisions.

When a suspect emerges I’d repeat the test on the commit and relevant parent. A flaky dependency can make a precise-looking result misleading.

**Follow-up — What does a skip cost?**

Several adjacent untestable commits can leave multiple possible causes.

</details>

[Advanced ↑](#advanced)

## G303

**What protection does force-with-lease provide and where can it fail?**

<details><summary>Answer and follow-up</summary>

P2 · Documentation-based · [G15](https://git-scm.com/docs/git-push) · [G13](https://git-scm.com/docs/git-fetch)

**Say it aloud**

A lease conditions a non-fast-forward update on an expected remote value. If the server has moved beyond that expectation, the update should fail. With an implicit expectation, background fetches can advance the local tracking reference without me reviewing those changes.

I’d avoid rewriting shared branches. For an approved rewrite of a private review branch I’d record the exact reviewed tip, coordinate with collaborators and stop if it changes.

**Follow-up — Does a matching lease prove the replacement contains everyone’s work?**

No. It checks the reference value, not semantic preservation.

</details>

[Advanced ↑](#advanced)

## G304

**Why can a pull request diff differ from comparing two tips?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [G3](https://git-scm.com/docs/git-diff) · [G21](https://git-scm.com/docs/git-rev-list) · [G36](https://git-scm.com/docs/git-merge-base)

**Say it aloud**

With git diff, a three-dot comparison shows changes from the merge base to the right-hand tip. A two-tip diff compares the two final trees directly. The distinction matters when main advanced independently after the feature branched.

I’d use the merge-base comparison to explain what the feature introduces and a direct comparison to investigate deployment differences. I’d still test the integrated result.

**Follow-up — Do three dots mean the same in git log?**

No. For revision sets they describe commits reachable from either side but not both.

</details>

[Advanced ↑](#advanced)

## G305

**A build works locally but lacks Git history or a dependency in CI. Why?**

<details><summary>Answer and follow-up</summary>

P2 · Documentation-based · [G23](https://git-scm.com/docs/git-clone) · [G28](https://git-scm.com/docs/git-rev-parse) · [G27](https://git-scm.com/docs/git-submodule)

**Say it aloud**

I’d inspect the checkout depth, fetched refs, tags and any submodule configuration. A shallow checkout can omit ancestors required by version generation. A submodule records a particular repository commit that also has to be available. I’d identify exactly which input the build expected before expanding access.

If a release script needs a tag outside the shallow boundary, I’d fetch the required history through the runner configuration. For a submodule I’d verify its pinned commit and scoped permission.

**Follow-up — Why avoid fetching every dependency at its latest branch?**

That changes the inputs and undermines reproducibility.

</details>

[Advanced ↑](#advanced)

## Quick revision

Cover the cue below each P0 question. Give your answer, then follow the link for the example and follow-up.

- [G101 · How would you explain Git and GitHub to a teammate?](#g101)

  Git records project snapshots and their history in a repository. GitHub hosts repositories and adds collaboration features such as pull requests, checks and branch protection.

- [G102 · What happens between editing a file and committing it?](#g102)

  I think in three snapshots. HEAD usually represents the current commit, the index holds what I’m preparing to commit, and the working tree holds the files I’m editing.

- [G103 · What is a branch and what does HEAD point to?](#g103)

  A branch is a movable reference to a commit. HEAD usually points to the current branch, so a new commit advances that branch.

- [G104 · When would you fetch instead of pull?](#g104)

  I fetch when I want to update my view of the remote before changing the current branch. Pull fetches and then integrates according to the selected strategy and configuration.

- [G105 · How do you explain merging and a fast-forward?](#g105)

  A merge integrates another line of history. If my current tip is already an ancestor of the incoming tip, a fast-forward can just advance the branch reference.

- [G201 · When would you merge and when would you rebase?](#g201)

  I’d merge when preserving a shared history matters. Rebase replays selected commits on a new base and usually creates new commit IDs, so I prefer it for unpublished work or an explicitly coordinated branch.

- [G202 · How do you choose reset, restore or revert?](#g202)

  I ask what I want to change. Restore can replace selected working or staged content. Commit-mode reset moves the current tip and may update the index and worktree. Revert records a compensating change.

- [G401 · Two branches conflict in deployment configuration. How do you resolve it?](git-scenarios-and-tricky.md#g401)

  I’d inspect the base and both sides, then compare with the deployment contract. A staging conflict can affect several related files. During a rebase the meaning of ours and theirs can be counterintuitive.

- [G402 · Your push was rejected. How do you avoid losing someone else’s work?](git-scenarios-and-tricky.md#g402)

  For divergence I’d fetch the approved remote and repeat the count against the actual upstream. If policy rejected a direct push, integrating newer commits alone cannot solve it.

- [G403 · You switched away from a detached commit. Is the work gone?](git-scenarios-and-tricky.md#g403)

  I’d find the candidate in the local reflog and inspect its actual ID and diff. HEAD may now be unrelated. A reflog cannot promise recovery of ordinary unstaged edits.

- [G404 · A merged release broke production. How do you undo it?](git-scenarios-and-tricky.md#g404)

  I’d inspect the actual release commit and its parents. A true merge needs a deliberate mainline selection. A squash merge is usually a single-parent commit. A source revert cannot reverse external writes.

- [G405 · A credential was committed and pushed. Is deleting the file enough?](git-scenarios-and-tricky.md#g405)

  I’d establish the affected refs, exposure window, CI logs and consumers from restricted evidence. A clean latest commit leaves earlier objects, clones and caches possible.

- [G501 · Why can ours and theirs look reversed during a rebase?](git-scenarios-and-tricky.md#g501)

  During an ordinary merge, ours generally represents the current branch. During a rebase, Git is replaying commits onto another history, so ours is the rebased result so far and theirs is the commit being replayed.

- [G502 · Can reflog recover everything after a hard reset?](git-scenarios-and-tricky.md#g502)

  No. Reflogs record local reference movements, so they can often help recover a previously committed tip that still exists.

## References

Reviewed 2026-12-29. Reference IDs point to a manual or standard and a search term. Different sections of the same manual may share a URL. Check the version on the target machine.

- [E1](../research/INTERVIEW-EXPERIENCES.md#e1) · Candidate report
- [G1 · Git - gitglossary Documentation](https://git-scm.com/docs/gitglossary) — find `index`
- [G2 · Git - git-status Documentation](https://git-scm.com/docs/git-status) — find `short`
- [G3 · Git - git-diff Documentation](https://git-scm.com/docs/git-diff) — find `--cached`
- [G4 · Git - git-add Documentation](https://git-scm.com/docs/git-add) — find `staging`
- [G5 · Git - git-merge Documentation](https://git-scm.com/docs/git-merge) — find `abort`
- [G6 · Git - git-rebase Documentation](https://git-scm.com/docs/git-rebase) — find `ours`
- [G7 · Git - git-reset Documentation](https://git-scm.com/docs/git-reset) — find `mixed`
- [G8 · Git - git-revert Documentation](https://git-scm.com/docs/git-revert) — find `mainline`
- [G9 · Git - git-restore Documentation](https://git-scm.com/docs/git-restore) — find `staged`
- [G10 · Git - git-reflog Documentation](https://git-scm.com/docs/git-reflog) — find `expire`
- [G11 · Git - git-bisect Documentation](https://git-scm.com/docs/git-bisect) — find `skip`
- [G12 · Git - git-stash Documentation](https://git-scm.com/docs/git-stash) — find `untracked`
- [G13 · Git - git-fetch Documentation](https://git-scm.com/docs/git-fetch) — find `remote-tracking`
- [G14 · Git - git-pull Documentation](https://git-scm.com/docs/git-pull) — find `ff-only`
- [G15 · Git - git-push Documentation](https://git-scm.com/docs/git-push) — find `force-with-lease`
- [G16 · Git - git-cherry-pick Documentation](https://git-scm.com/docs/git-cherry-pick) — find `conflicts`
- [G17 · Git - git-tag Documentation](https://git-scm.com/docs/git-tag) — find `annotated`
- [G18 · Git - git-worktree Documentation](https://git-scm.com/docs/git-worktree) — find `add`
- [G19 · Git - gitignore Documentation](https://git-scm.com/docs/gitignore) — find `tracked`
- [G20 · Git - gitattributes Documentation](https://git-scm.com/docs/gitattributes) — find `eol`
- [G21 · Git - git-rev-list Documentation](https://git-scm.com/docs/git-rev-list) — find `left-right`
- [G22 · Git - git-switch Documentation](https://git-scm.com/docs/git-switch) — find `detach`
- [G23 · Git - git-clone Documentation](https://git-scm.com/docs/git-clone) — find `depth`
- [G25 · Removing sensitive data from a repository - GitHub Docs](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository) — find `rotate`
- [G26 · About protected branches - GitHub Docs](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) — find `required`
- [G27 · Git - git-submodule Documentation](https://git-scm.com/docs/git-submodule) — find `update`
- [G28 · Git - git-rev-parse Documentation](https://git-scm.com/docs/git-rev-parse) — find `shallow`
- [G29 · Git - git-branch Documentation](https://git-scm.com/docs/git-branch) — find `upstream`
- [G30 · Git - git-ls-files Documentation](https://git-scm.com/docs/git-ls-files) — find `unmerged`
- [G31 · Git - gitrevisions Documentation](https://git-scm.com/docs/gitrevisions) — find `parents`
- [G32 · Git - git-commit Documentation](https://git-scm.com/docs/git-commit) — find `amend`
- [G33 · Git - git-check-ignore Documentation](https://git-scm.com/docs/git-check-ignore) — find `verbose`
- [G34 · Git - git-ls-remote Documentation](https://git-scm.com/docs/git-ls-remote) — find `refs`
- [G36 · Git - git-merge-base Documentation](https://git-scm.com/docs/git-merge-base) — find `ancestor`
- [G37 · Git - Git Objects](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects) — find `tree`
- [G39 · Git - git-remote Documentation](https://git-scm.com/docs/git-remote) — find `tracking`
- [G40 · Pull requests - GitHub Docs](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/about-pull-requests) — find `merge`
- [X34 · Secrets Management - OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) — find `rotation`

[Home](../README.md) · [Concepts](../interview-questions/git-concepts.md) · [Scenarios and tricky](../interview-questions/git-scenarios-and-tricky.md) · [Debug](../cheatsheets/git.md) · [Speaking guide](../SPEAKING.md)
