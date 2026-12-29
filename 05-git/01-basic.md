# Git and GitHub · Basic

[Home](../README.md) · [Git and GitHub](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[Intermediate →](02-intermediate.md)

## Questions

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

P0 · Documentation-based · [G1](https://git-scm.com/docs/gitglossary) · [G40](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/about-pull-requests)

**Say it aloud**

Git records project snapshots and their history in a repository. GitHub hosts repositories and adds collaboration features such as pull requests, checks and branch protection. That distinction helps me decide whether an issue is local or remote.

If I can commit locally but a push is rejected, I’d check the remote, permissions, branch policy and history. My local commit does not disappear because the hosting service rejected a push.

**Follow-up — Can I work offline?**

Yes, for the history and objects available locally. Sharing new commits requires communication with a remote.

[Questions ↑](#questions)

## G102

**What happens between editing a file and committing it?**

P0 · Documentation-based · [G1](https://git-scm.com/docs/gitglossary) · [G3](https://git-scm.com/docs/git-diff) · [G4](https://git-scm.com/docs/git-add)

**Say it aloud**

I think in three snapshots. HEAD usually represents the current commit, the index holds what I’m preparing to commit, and the working tree holds the files I’m editing. Git add records a file’s content at that moment. Later edits can remain unstaged.

Before committing I’d use `git diff --cached` to review the proposed change and `git diff` to see what I’m leaving behind. That lets me separate a release fix from unrelated work.

**Follow-up — Can the same file be staged and unstaged?**

Yes. Stage it and then edit it again.

[Questions ↑](#questions)

## G103

**What is a branch and what does HEAD point to?**

P0 · Original on a reported topic · [G1](https://git-scm.com/docs/gitglossary) · [G22](https://git-scm.com/docs/git-switch) · [G29](https://git-scm.com/docs/git-branch) · [E1](../research/INTERVIEW-EXPERIENCES.md#e1)

**Say it aloud**

A branch is a movable reference to a commit. HEAD usually points to the current branch, so a new commit advances that branch. In detached mode HEAD points directly to a commit. New work can still be committed but needs a durable name if I intend to keep it.

When I inspect a release tag and discover a needed fix, I’d create a named branch before leaving that checkout.

**Follow-up — Does creating a branch duplicate every file?**

No. It creates a reference to an existing commit.

[Questions ↑](#questions)

## G104

**When would you fetch instead of pull?**

P0 · Documentation-based · [G13](https://git-scm.com/docs/git-fetch) · [G14](https://git-scm.com/docs/git-pull) · [G39](https://git-scm.com/docs/git-remote)

**Say it aloud**

I fetch when I want to update my view of the remote before changing the current branch. Pull fetches and then integrates according to the selected strategy and configuration. That integration step can fast-forward, merge, rebase or refuse to proceed.

On a shared release branch I’d inspect divergence first and use fast-forward-only integration when that is the agreed policy. I don’t want a surprise local merge during a release.

**Follow-up — Does fetch change anything?**

Yes. It downloads objects and can update remote-tracking refs and metadata.

[Questions ↑](#questions)

## G105

**How do you explain merging and a fast-forward?**

P0 · Original on a reported topic · [G5](https://git-scm.com/docs/git-merge) · [G36](https://git-scm.com/docs/git-merge-base) · [E1](../research/INTERVIEW-EXPERIENCES.md#e1)

**Say it aloud**

A merge integrates another line of history. If my current tip is already an ancestor of the incoming tip, a fast-forward can just advance the branch reference. When histories diverge, a normal merge combines changes from the common base and records both parents.

I’d use a merge commit when preserving the integration boundary matters. I’d choose fast-forward-only when divergence should stop the operation for review.

**Follow-up — Can a clean merge still introduce a bug?**

Yes. Text can combine cleanly while two changes disagree on behavior.

[Questions ↑](#questions)

## G106

**When is a tag better than a branch?**

P1 · Documentation-based · [G17](https://git-scm.com/docs/git-tag) · [G1](https://git-scm.com/docs/gitglossary)

**Say it aloud**

I use a branch for ongoing work and a tag to name a particular release point. An annotated tag has its own object with metadata and can be signed. Tags are intended to remain stable, but immutability needs repository policy.

For a production release I’d record the tag, resolved commit and artifact digest. Rebuilding from a movable branch name would make an incident harder to reconstruct.

**Follow-up — Does a signature prove a release is safe?**

No. It supports provenance when verified against a trusted key. Tests and reviews still matter.

[Questions ↑](#questions)

## G107

**What does gitignore actually protect you from?**

P1 · Documentation-based · [G19](https://git-scm.com/docs/gitignore) · [G33](https://git-scm.com/docs/git-check-ignore)

**Say it aloud**

Ignore rules help keep matching untracked files out of ordinary staging. They do not remove content that is already tracked or erase earlier commits. I’d use them for build output and local environment files alongside independent checks for sensitive material.

If an ignored file still appears in a diff, I’d check whether it was already tracked and locate the matching rule. If it contained a real credential I’d start incident response immediately.

**Follow-up — Can ignored content still be added deliberately?**

Yes. An ignore rule is not an access control.

[Questions ↑](#questions)

## G108

**What belongs in a pull request for an infrastructure change?**

P1 · Documentation-based · [G26](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) · [G40](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/about-pull-requests)

**Say it aloud**

I’d make the change small enough to explain its impact, include the intended behavior and show how I validated it. For infrastructure I’d add the affected account and environment, a sanitized change summary and concrete rollback conditions. Required checks and review should match the risk.

For a subnet policy change, I’d include the expected forward and return traffic and a negative test for unintended access. I’d keep sensitive deployment output private.

**Follow-up — Does an approval prove the latest commit was checked?**

It depends on review rules and whether approvals or checks became stale.

[Questions ↑](#questions)

---

[Home](../README.md) · [Git and GitHub](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[Intermediate →](02-intermediate.md)
