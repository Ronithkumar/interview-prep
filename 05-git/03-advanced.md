# Git and GitHub · Advanced

[Home](../README.md) · [Git and GitHub](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Intermediate](02-intermediate.md) · [Scenario-based →](04-scenario-based.md)

## Questions

- [G301 · What does Git store behind a commit?](#g301)
- [G302 · How would you find a regression across weeks of commits?](#g302)
- [G303 · What protection does force-with-lease provide and where can it fail?](#g303)
- [G304 · Why can a pull request diff differ from comparing two tips?](#g304)
- [G305 · A build works locally but lacks Git history or a dependency in CI. Why?](#g305)

## G301

**What does Git store behind a commit?**

P1 · Documentation-based · [G37](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects) · [G1](https://git-scm.com/docs/gitglossary) · [G31](https://git-scm.com/docs/gitrevisions)

**Say it aloud**

A commit refers to a tree, parent commits and metadata. A tree associates names and modes with blobs or other trees. A blob stores content independently of its filename. That lets identical content be reused across snapshots and lets a merge have multiple parents.

When a rollout differs from expectations, I’d inspect the tree of the exact build commit and compare it with the artifact. The current branch name may have moved since the build.

**Follow-up — Is a rename always stored as a rename operation?**

No. Git can infer a rename by comparing snapshots.

[Questions ↑](#questions)

## G302

**How would you find a regression across weeks of commits?**

P1 · Documentation-based · [G11](https://git-scm.com/docs/git-bisect)

**Say it aloud**

I’d start with a reproducible test, one known-good revision and one known-bad revision. Git bisect chooses intermediate revisions so each result narrows the suspect history. I’d use an isolated worktree because checkout changes files. I’d pin dependencies and skip genuinely untestable revisions.

When a suspect emerges I’d repeat the test on the commit and relevant parent. A flaky dependency can make a precise-looking result misleading.

**Follow-up — What does a skip cost?**

Several adjacent untestable commits can leave multiple possible causes.

[Questions ↑](#questions)

## G303

**What protection does force-with-lease provide and where can it fail?**

P2 · Documentation-based · [G15](https://git-scm.com/docs/git-push) · [G13](https://git-scm.com/docs/git-fetch)

**Say it aloud**

A lease conditions a non-fast-forward update on an expected remote value. If the server has moved beyond that expectation, the update should fail. With an implicit expectation, background fetches can advance the local tracking reference without me reviewing those changes.

I’d avoid rewriting shared branches. For an approved rewrite of a private review branch I’d record the exact reviewed tip, coordinate with collaborators and stop if it changes.

**Follow-up — Does a matching lease prove the replacement contains everyone’s work?**

No. It checks the reference value, not semantic preservation.

[Questions ↑](#questions)

## G304

**Why can a pull request diff differ from comparing two tips?**

P1 · Documentation-based · [G3](https://git-scm.com/docs/git-diff) · [G21](https://git-scm.com/docs/git-rev-list) · [G36](https://git-scm.com/docs/git-merge-base)

**Say it aloud**

With git diff, a three-dot comparison shows changes from the merge base to the right-hand tip. A two-tip diff compares the two final trees directly. The distinction matters when main advanced independently after the feature branched.

I’d use the merge-base comparison to explain what the feature introduces and a direct comparison to investigate deployment differences. I’d still test the integrated result.

**Follow-up — Do three dots mean the same in git log?**

No. For revision sets they describe commits reachable from either side but not both.

[Questions ↑](#questions)

## G305

**A build works locally but lacks Git history or a dependency in CI. Why?**

P2 · Documentation-based · [G23](https://git-scm.com/docs/git-clone) · [G28](https://git-scm.com/docs/git-rev-parse) · [G27](https://git-scm.com/docs/git-submodule)

**Say it aloud**

I’d inspect the checkout depth, fetched refs, tags and any submodule configuration. A shallow checkout can omit ancestors required by version generation. A submodule records a particular repository commit that also has to be available. I’d identify exactly which input the build expected before expanding access.

If a release script needs a tag outside the shallow boundary, I’d fetch the required history through the runner configuration. For a submodule I’d verify its pinned commit and scoped permission.

**Follow-up — Why avoid fetching every dependency at its latest branch?**

That changes the inputs and undermines reproducibility.

[Questions ↑](#questions)

---

[Home](../README.md) · [Git and GitHub](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Intermediate](02-intermediate.md) · [Scenario-based →](04-scenario-based.md)
