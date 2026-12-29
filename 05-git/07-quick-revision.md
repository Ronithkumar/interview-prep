# Git and GitHub · Quick revision

[Home](../README.md) · [Git and GitHub](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Debugging cheatsheet](06-debugging-cheatsheet.md) · [Hands-on labs →](08-hands-on-labs.md)

Cover the cue below each P0 question. Give your answer, then follow the link for the example and follow-up.

- [G101 · How would you explain Git and GitHub to a teammate?](01-basic.md#g101)

  Git records project snapshots and their history in a repository. GitHub hosts repositories and adds collaboration features such as pull requests, checks and branch protection.

- [G102 · What happens between editing a file and committing it?](01-basic.md#g102)

  I think in three snapshots. HEAD usually represents the current commit, the index holds what I’m preparing to commit, and the working tree holds the files I’m editing.

- [G103 · What is a branch and what does HEAD point to?](01-basic.md#g103)

  A branch is a movable reference to a commit. HEAD usually points to the current branch, so a new commit advances that branch.

- [G104 · When would you fetch instead of pull?](01-basic.md#g104)

  I fetch when I want to update my view of the remote before changing the current branch. Pull fetches and then integrates according to the selected strategy and configuration.

- [G105 · How do you explain merging and a fast-forward?](01-basic.md#g105)

  A merge integrates another line of history. If my current tip is already an ancestor of the incoming tip, a fast-forward can just advance the branch reference.

- [G201 · When would you merge and when would you rebase?](02-intermediate.md#g201)

  I’d merge when preserving a shared history matters. Rebase replays selected commits on a new base and usually creates new commit IDs, so I prefer it for unpublished work or an explicitly coordinated branch.

- [G202 · How do you choose reset, restore or revert?](02-intermediate.md#g202)

  I ask what I want to change. Restore can replace selected working or staged content. Commit-mode reset moves the current tip and may update the index and worktree. Revert records a compensating change.

- [G401 · Two branches conflict in deployment configuration. How do you resolve it?](04-scenario-based.md#g401)

  I’d inspect the base and both sides, then compare with the deployment contract. A staging conflict can affect several related files. During a rebase the meaning of ours and theirs can be counterintuitive.

- [G402 · Your push was rejected. How do you avoid losing someone else’s work?](04-scenario-based.md#g402)

  For divergence I’d fetch the approved remote and repeat the count against the actual upstream. If policy rejected a direct push, integrating newer commits alone cannot solve it.

- [G403 · You switched away from a detached commit. Is the work gone?](04-scenario-based.md#g403)

  I’d find the candidate in the local reflog and inspect its actual ID and diff. HEAD may now be unrelated. A reflog cannot promise recovery of ordinary unstaged edits.

- [G404 · A merged release broke production. How do you undo it?](04-scenario-based.md#g404)

  I’d inspect the actual release commit and its parents. A true merge needs a deliberate mainline selection. A squash merge is usually a single-parent commit. A source revert cannot reverse external writes.

- [G405 · A credential was committed and pushed. Is deleting the file enough?](04-scenario-based.md#g405)

  I’d establish the affected refs, exposure window, CI logs and consumers from restricted evidence. A clean latest commit leaves earlier objects, clones and caches possible.

- [G501 · Why can ours and theirs look reversed during a rebase?](05-tricky-questions.md#g501)

  During an ordinary merge, ours generally represents the current branch. During a rebase, Git is replaying commits onto another history, so ours is the rebased result so far and theirs is the commit being replayed.

- [G502 · Can reflog recover everything after a hard reset?](05-tricky-questions.md#g502)

  No. Reflogs record local reference movements, so they can often help recover a previously committed tip that still exists.

---

[Home](../README.md) · [Git and GitHub](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Debugging cheatsheet](06-debugging-cheatsheet.md) · [Hands-on labs →](08-hands-on-labs.md)
