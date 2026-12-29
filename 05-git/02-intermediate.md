# Git and GitHub · Intermediate

[Home](../README.md) · [Git and GitHub](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Basic](01-basic.md) · [Advanced →](03-advanced.md)

## Questions

- [G201 · When would you merge and when would you rebase?](#g201)
- [G202 · How do you choose reset, restore or revert?](#g202)
- [G203 · How do soft, mixed and hard reset differ?](#g203)
- [G204 · How do you handle an urgent fix with unfinished work on your laptop?](#g204)
- [G205 · When is cherry-pick appropriate?](#g205)
- [G206 · What do ahead and behind actually mean?](#g206)
- [G207 · What happens when you amend a commit?](#g207)

## G201

**When would you merge and when would you rebase?**

P0 · Original on a reported topic · [G5](https://git-scm.com/docs/git-merge) · [G6](https://git-scm.com/docs/git-rebase) · [E1](../research/INTERVIEW-EXPERIENCES.md#e1)

**Say it aloud**

I’d merge when preserving a shared history matters. Rebase replays selected commits on a new base and usually creates new commit IDs, so I prefer it for unpublished work or an explicitly coordinated branch. The trade-off is preserving topology versus a linear review sequence.

On a personal feature I might rebase onto current main, rerun tests and review the resulting diff. On a shared release branch I’d avoid making teammates reconcile rewritten history.

**Follow-up — Can rebase raise multiple conflicts?**

Yes. Each replayed commit can conflict separately.

[Questions ↑](#questions)

## G202

**How do you choose reset, restore or revert?**

P0 · Documentation-based · [G7](https://git-scm.com/docs/git-reset) · [G8](https://git-scm.com/docs/git-revert) · [G9](https://git-scm.com/docs/git-restore)

**Say it aloud**

I ask what I want to change. Restore can replace selected working or staged content. Commit-mode reset moves the current tip and may update the index and worktree. Revert records a compensating change. On a shared branch I’d normally revert because other people already depend on the existing history.

If I merely staged a file too early, I’d unstage that path and keep my edits. If a deployed commit is faulty I’d review a revert and check any external side effects.

**Follow-up — Why is hard reset risky?**

It can discard tracked work and remove obstructing untracked paths.

[Questions ↑](#questions)

## G203

**How do soft, mixed and hard reset differ?**

P1 · Documentation-based · [G7](https://git-scm.com/docs/git-reset) · [G9](https://git-scm.com/docs/git-restore)

**Say it aloud**

For a commit-level reset, all three move the current tip. Soft leaves the index and working tree alone. Mixed also resets the index. Hard additionally resets the working tree to the target for tracked paths. I’d choose according to which local state needs to survive.

If I want to reorganize my own unpublished commit and keep the staged snapshot, soft fits. If I want to restage pieces, mixed may fit. I’d first protect any work I need.

**Follow-up — Does a path-only reset move the branch?**

No. That form updates selected index entries.

[Questions ↑](#questions)

## G204

**How do you handle an urgent fix with unfinished work on your laptop?**

P1 · Documentation-based · [G12](https://git-scm.com/docs/git-stash) · [G18](https://git-scm.com/docs/git-worktree)

**Say it aloud**

If I need to work in parallel, I’d create a separate worktree on a named fix branch from the approved base. That keeps the current worktree and its index intact. For a short interruption I might stash locally after checking whether untracked files need inclusion.

I’d restore with apply first, verify the result and retain the entry until I’m satisfied. A stash is local and should not be treated as an off-machine backup.

**Follow-up — Does a default stash capture new untracked files?**

No. The untracked option includes them, while ignored files require separate handling.

[Questions ↑](#questions)

## G205

**When is cherry-pick appropriate?**

P1 · Documentation-based · [G16](https://git-scm.com/docs/git-cherry-pick) · [G5](https://git-scm.com/docs/git-merge)

**Say it aloud**

I’d cherry-pick a focused change when I need its effect on another branch without integrating the whole feature. It usually records a new commit on the target. I’d inspect dependencies and the destination’s behavior because the same patch can mean something different there.

For a release backport I’d review the original fix, include prerequisite changes if needed, record its source and run the regression test on the release version.

**Follow-up — What if it conflicts?**

Resolve in context and continue, or abort the cherry-pick if the dependency assumptions are wrong.

[Questions ↑](#questions)

## G206

**What do ahead and behind actually mean?**

P1 · Documentation-based · [G2](https://git-scm.com/docs/git-status) · [G29](https://git-scm.com/docs/git-branch) · [G21](https://git-scm.com/docs/git-rev-list)

**Say it aloud**

They describe commits reachable from one tip but not the other, usually compared with a configured upstream. My local remote-tracking ref can be stale. I’d refresh the intended remote and use a symmetric difference with left-right counts to see both directions.

If `git rev-list --left-right --count HEAD...origin/main` prints 2 and 3, two commits are unique to HEAD and three to origin/main. I’d inspect both sets before integrating.

**Follow-up — Can histories differ yet files match?**

Yes. Different commits can produce the same tree.

[Questions ↑](#questions)

## G207

**What happens when you amend a commit?**

P1 · Documentation-based · [G32](https://git-scm.com/docs/git-commit) · [G1](https://git-scm.com/docs/gitglossary)

**Say it aloud**

Amend creates a replacement commit using the staged snapshot and selected metadata. Even a message-only change normally gives it a different ID. That matters for reviews, builds and anyone who already based work on the previous ID.

I’d use it for a small correction before sharing. Once others depend on the commit, I usually prefer a follow-up commit that preserves the history they reviewed.

**Follow-up — Does it automatically include every unstaged edit?**

No. The ordinary amend operation uses the index.

[Questions ↑](#questions)

---

[Home](../README.md) · [Git and GitHub](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Basic](01-basic.md) · [Advanced →](03-advanced.md)
