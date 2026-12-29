# Git and GitHub · Tricky questions

[Home](../README.md) · [Git and GitHub](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Scenario-based](04-scenario-based.md) · [Debugging cheatsheet →](06-debugging-cheatsheet.md)

## Questions

- [G501 · Why can ours and theirs look reversed during a rebase?](#g501)
- [G502 · Can reflog recover everything after a hard reset?](#g502)
- [G503 · Does a clean git status prove that a build is reproducible?](#g503)
- [G504 · If I revert a merge, can I merge the same branch again to restore everything?](#g504)
- [G505 · Is origin/main always the current state of GitHub’s main branch?](#g505)

## G501

**Why can ours and theirs look reversed during a rebase?**

P0 · Documentation-based · [G6](https://git-scm.com/docs/git-rebase) · [G5](https://git-scm.com/docs/git-merge)

**Say it aloud**

During an ordinary merge, ours generally represents the current branch. During a rebase, Git is replaying commits onto another history, so ours is the rebased result so far and theirs is the commit being replayed. I check the operation and inspect each side before resolving.

For a port change on the upstream branch and a feature change to the same line, picking one full side could discard a valid requirement. I’d reconstruct and test the combined setting.

**Follow-up — Is stage 1 always present?**

No. An add/add conflict may lack a common file version.

[Questions ↑](#questions)

## G502

**Can reflog recover everything after a hard reset?**

P0 · Documentation-based · [G10](https://git-scm.com/docs/git-reflog) · [G7](https://git-scm.com/docs/git-reset)

**Say it aloud**

No. Reflogs record local reference movements, so they can often help recover a previously committed tip that still exists. They do not record every edit in a working directory, and entries expire. Unreachable objects can eventually be pruned.

I’d protect the repository from cleanup, inspect candidate commits and create a recovery reference first. For uncommitted data I’d also check editor history and authorized backups.

**Follow-up — Would a teammate have my reflog?**

Normally no. Their local references may independently contain a shared commit.

[Questions ↑](#questions)

## G503

**Does a clean git status prove that a build is reproducible?**

P1 · Documentation-based · [G12](https://git-scm.com/docs/git-stash) · [G2](https://git-scm.com/docs/git-status)

**Say it aloud**

No. It describes tracked changes and visible untracked files relative to local state. Ignored files, tool versions, environment variables and external dependencies can still differ. I’d compare the exact revision and build inputs in a clean isolated checkout.

If a local build reads an ignored configuration file absent from CI, git status can look clean in both places. I’d declare the input explicitly and supply sensitive values through the authorized secret mechanism.

**Follow-up — What would you record for a release?**

Commit, dependency locks, builder version, parameters and artifact digest.

[Questions ↑](#questions)

## G504

**If I revert a merge, can I merge the same branch again to restore everything?**

P1 · Documentation-based · [G8](https://git-scm.com/docs/git-revert) · [G5](https://git-scm.com/docs/git-merge)

**Say it aloud**

Usually that will not restore the reverted tree changes by itself. The original merge still belongs to the ancestry, even though a later commit reversed its effect. Git may therefore consider the previous commits already integrated.

I’d inspect the history and decide whether to revert the revert or introduce a new corrected change. I’d test the intended final tree and later merges before release.

**Follow-up — What if the branch gained new commits?**

A later merge can bring in new changes while still omitting the previously reverted effects.

[Questions ↑](#questions)

## G505

**Is origin/main always the current state of GitHub’s main branch?**

P1 · Documentation-based · [G13](https://git-scm.com/docs/git-fetch) · [G39](https://git-scm.com/docs/git-remote) · [G29](https://git-scm.com/docs/git-branch)

**Say it aloud**

No. It is a local remote-tracking reference reflecting what Git last learned under the fetch configuration. It can become stale immediately. I’d check which remote and upstream the branch actually uses, refresh the intended remote and compare again.

If two developers both fetched a minute ago, another push can still make their views outdated. The server’s acceptance rules matter at update time.

**Follow-up — Does origin have a special identity?**

No. It is a conventional remote name and can point to different repositories across clones.

[Questions ↑](#questions)

---

[Home](../README.md) · [Git and GitHub](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Scenario-based](04-scenario-based.md) · [Debugging cheatsheet →](06-debugging-cheatsheet.md)
