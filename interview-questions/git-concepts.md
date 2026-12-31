# Git and GitHub · 69 interview questions

[Home](../README.md) · [Scenarios and tricky](../interview-questions/git-scenarios-and-tricky.md) · [Debug](../cheatsheets/git.md) · [Speaking guide](../SPEAKING.md)

Assume a trusted project with a named upstream. State whether the branch is shared, whether work is committed and which operation is in progress before suggesting a recovery. Use disposable repos for history exercises.

## Topic guide

<a name="basic"></a><a name="intermediate"></a><a name="advanced"></a>
Each topic moves from **Basic** to **Intermediate** to **Advanced**, where available. Start with the visible answer and then use its follow-up. [Quick revision](#quick-revision) · [References](#references)

- [1. Repository, working tree and objects](#topic-1) · 13 questions · [Basic](#g101) / [Intermediate](#g220) / [Advanced](#g301)
- [2. Branches, tags and synchronization](#topic-2) · 14 questions · [Basic](#g103) / [Intermediate](#g206) / [Advanced](#g308)
- [3. Integration, history and recovery](#topic-3) · 22 questions · [Basic](#g114) / [Intermediate](#g201) / [Advanced](#g302)
- [4. GitHub review, CI and collaboration safety](#topic-4) · 9 questions · [Basic](#g108) / [Intermediate](#g224) / [Advanced](#g303)
- [5. Large repositories, dependencies and repeatable CI](#topic-5) · 8 questions · [Intermediate](#g211) / [Advanced](#g305)
- [6. Backups, object retention and integrity](#topic-6) · 3 questions · [Intermediate](#g219) / [Advanced](#g315)

<a name="topic-1"></a>
## 1. Repository, working tree and objects

**Basic**

<a name="g101"></a>
### 1. How would you explain Git and GitHub to a teammate?

**Interview answer**

Git records project snapshots and their history in a repository. GitHub hosts repositories and adds collaboration features such as pull requests, checks and branch protection. That distinction helps me decide whether an issue is local or remote.

If I can commit locally but a push is rejected, I’d check the remote, permissions, branch policy and history. My local commit does not disappear because the hosting service rejected a push.

**Follow-up — Can I work offline?**

Yes, for the history and objects available locally. Sharing new commits requires communication with a remote.

*References:* P0 · Documentation-based · [G1](https://git-scm.com/docs/gitglossary) · [G40](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/about-pull-requests)

<a name="g109"></a>
### 2. How do you distinguish clone from init?

**Interview answer**

A clone creates a repository from an existing source, configures a remote and normally checks out its default branch. Init creates the repository metadata without importing a remote history. For a new application I'd initialize and make an intentional first commit; for an existing project I clone the approved URL. Before changing anything I inspect the branch and remote.

**Follow-up — Does clone fetch every branch into a local branch?**

Usually only the checked-out branch is created locally; other fetched branches can have remote-tracking references.

*References:* P0 · Original on a reported topic · [git-clone](https://git-scm.com/docs/git-clone) · [E22](../research/INTERVIEW-EXPERIENCES.md#e22)

<a name="g102"></a>
### 3. What happens between editing a file and committing it?

**Interview answer**

I think in three snapshots. HEAD usually represents the current commit, the index holds what I’m preparing to commit, and the working tree holds the files I’m editing. Git add records a file’s content at that moment. Later edits can remain unstaged.

Before committing I’d use `git diff --cached` to review the proposed change and `git diff` to see what I’m leaving behind. That lets me separate a release fix from unrelated work.

**Follow-up — Can the same file be staged and unstaged?**

Yes. Stage it and then edit it again.

*References:* P0 · Documentation-based · [G1](https://git-scm.com/docs/gitglossary) · [G3](https://git-scm.com/docs/git-diff) · [G4](https://git-scm.com/docs/git-add)

<a name="g110"></a>
### 4. What does git status tell you and how do you read its two columns?

**Interview answer**

Short status shows how each path differs between HEAD, index and working tree. The left column represents the index and the right column the working tree in ordinary entries. For example an M in both columns means there is a staged change and a newer unstaged edit. I inspect both diffs before making a release commit.

For example, `MM app.yml` is a warning that the next commit will not include the newest working-tree edit.

**Follow-up — What does ?? mean?**

A visible untracked path; it is not yet in the index.

*References:* P0 · Documentation-based · [git-status](https://git-scm.com/docs/git-status)

<a name="g111"></a>
### 5. How do you compare staged and unstaged code before committing?

**Interview answer**

I use git diff for index-to-working-tree differences and git diff --cached for HEAD-to-index differences. If both are empty, ordinary tracked content is unchanged. I also check status for untracked or ignored inputs as appropriate. The cached diff is the exact useful review boundary for a normal commit.

For deployment changes, that helps me avoid including an unrelated experiment just because it is open in the same checkout.

**Follow-up — Does git diff HEAD include untracked files?**

No. It compares tracked/index-visible state to HEAD, not arbitrary untracked content.

*References:* P0 · Documentation-based · [git-diff](https://git-scm.com/docs/git-diff)

<a name="g115"></a>
### 6. What is a pathspec and why use -- before a file name?

**Interview answer**

Many Git commands accept pathspecs to restrict an operation to selected paths. The double dash separates revision or option arguments from paths, reducing ambiguity. I use it for targeted diffs and staging, especially if a file name matches a branch. Shell expansion happens first unless patterns are quoted.

For example, `git diff -- release` explicitly treats release as a path even if there is also a branch called release.

**Follow-up — Does a pathspec always mean a literal file?**

No. It can contain Git pathspec magic and glob patterns.

*References:* P0 · Documentation-based · [git-diff](https://git-scm.com/docs/git-diff)

<a name="g107"></a>
### 7. What does gitignore actually protect you from?

**Interview answer**

Ignore rules help keep matching untracked files out of ordinary staging. They do not remove content that is already tracked or erase earlier commits. I’d use them for build output and local environment files alongside independent checks for sensitive material.

If an ignored file still appears in a diff, I’d check whether it was already tracked and locate the matching rule. If it contained a real credential I’d start incident response immediately.

**Follow-up — Can ignored content still be added deliberately?**

Yes. An ignore rule is not an access control.

*References:* P1 · Documentation-based · [G19](https://git-scm.com/docs/gitignore) · [G33](https://git-scm.com/docs/git-check-ignore)

<a name="g116"></a>
### 8. What is the difference between a tracked and ignored file?

**Interview answer**

Tracked files have index entries; Git can compare them with commits. Ignore rules mainly suppress discovery of files that are not tracked, such as build output. A tracked file remains tracked even if added to gitignore. I check the index and ignore rule before deciding why a file is excluded.

For an accidentally tracked environment file, I would first assess any secret exposure; adding an ignore rule alone is not remediation.

**Follow-up — How can you inspect an ignore match?**

Use git check-ignore -v -- path; --no-index can diagnose rules for tracked paths.

*References:* P0 · Documentation-based · [git-ls-files](https://git-scm.com/docs/git-ls-files)

<a name="g119"></a>
### 9. What does git commit -m capture?

**Interview answer**

A normal commit records the staged snapshot plus metadata, a message and parent relationships. The message describes intent; unstaged changes and unrelated untracked files are not included by default. I review and stage deliberate changes first, and use a clear message that helps future operators identify the release.

If a build fails later, a clear commit message and the recorded source revision make it easier to identify the related change.

**Follow-up — Does changing the message change the object ID?**

Yes, even with identical file content.

*References:* P0 · Documentation-based · [git-commit](https://git-scm.com/docs/git-commit)

<a name="g122"></a>
### 10. How can a developer undo staging without losing the edit?

**Interview answer**

I distinguish unstaging from discarding. With an existing HEAD, git restore --staged -- path normally resets the index entry to HEAD and leaves the working file unchanged. I inspect the staged and unstaged diffs afterward. On an unborn branch the HEAD default is absent and I use an appropriate explicit removal from the index instead.

This is useful when reviewing an accidental file selection: I remove it from the proposed commit without throwing away the underlying edits.

**Follow-up — What does restore without --staged normally do?**

It replaces the working-tree path from the index; that can discard unstaged edits.

*References:* P0 · Documentation-based · [git-restore](https://git-scm.com/docs/git-restore)

**Intermediate**

<a name="g220"></a>
### 11. How do you configure project-specific identity without changing other repositories?

**Interview answer**

Git configuration has system, user and repository scopes, with additional worktree or command-level overrides. I inspect the effective value and its source, then set project-only identity in the repository if needed. Name and email are author metadata; authentication is a different concern.

For example, I might use one verified corporate identity on a work repo and a separate personal author identity on a practice project.

**Follow-up — Does changing user.email grant permission to push?**

No; remote credentials and policies grant access.

*References:* P1 · Documentation-based · [git-config](https://git-scm.com/docs/git-config)

**Advanced**

<a name="g301"></a>
### 12. What does Git store behind a commit?

**Interview answer**

A commit refers to a tree, parent commits and metadata. A tree associates names and modes with blobs or other trees. A blob stores content independently of its filename. That lets identical content be reused across snapshots and lets a merge have multiple parents.

When a rollout differs from expectations, I’d inspect the tree of the exact build commit and compare it with the artifact. The current branch name may have moved since the build.

**Follow-up — Is a rename always stored as a rename operation?**

No. Git can infer a rename by comparing snapshots.

*References:* P1 · Documentation-based · [G37](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects) · [G1](https://git-scm.com/docs/gitglossary) · [G31](https://git-scm.com/docs/gitrevisions)

<a name="g307"></a>
### 13. How do object IDs and packfiles relate?

**Interview answer**

Git stores content-addressed objects, but the on-disk representation can pack many objects and delta-compress similar data. Pack representation can change without changing object identity. If a repository is slow or corrupt I distinguish the logical object graph from storage maintenance and validate objects first.

For example, compressing the same object differently does not mean the content moved; I first check its type and expected identity.

**Follow-up — What does git cat-file -t identify?**

The type of a resolved object, such as commit, tree, blob or tag.

*References:* P2 · Documentation-based · [git-cat-file](https://git-scm.com/docs/git-cat-file)

<a name="topic-2"></a>
## 2. Branches, tags and synchronization

**Basic**

<a name="g103"></a>
### 14. What is a branch and what does HEAD point to?

**Interview answer**

A branch is a movable reference to a commit. HEAD usually points to the current branch, so a new commit advances that branch. In detached mode HEAD points directly to a commit. New work can still be committed but needs a durable name if I intend to keep it.

When I inspect a release tag and discover a needed fix, I’d create a named branch before leaving that checkout.

**Follow-up — Does creating a branch duplicate every file?**

No. It creates a reference to an existing commit.

*References:* P0 · Original on a reported topic · [G1](https://git-scm.com/docs/gitglossary) · [G22](https://git-scm.com/docs/git-switch) · [G29](https://git-scm.com/docs/git-branch) · [E1](../research/INTERVIEW-EXPERIENCES.md#e1)

<a name="g112"></a>
### 15. What is a remote URL and why may a push URL differ from a fetch URL?

**Interview answer**

A remote is a named configuration for communicating with another repository. It stores one or more URLs and mappings for refs. A team can fetch from a mirror but publish to the authoritative server using a distinct push URL. I verify both endpoints and the targeted repository before sharing work.

`git remote -v` is my starting check, but I inspect the results privately because URLs can contain sensitive details.

**Follow-up — Is a remote name a permission grant?**

No. Server authentication and authorization decide access.

*References:* P0 · Documentation-based · [git-remote](https://git-scm.com/docs/git-remote)

<a name="g113"></a>
### 16. What is an upstream tracking branch?

**Interview answer**

A local branch can have a configured upstream, typically a remote-tracking branch. Commands like status and pull use that relationship to report divergence and select integration input. It is metadata rather than an enforced remote copy. I use an explicit upstream on a feature branch and check its target before pushing.

I would check `git branch -vv` to see that a feature tracks its intended branch before comparing ahead and behind counts.

**Follow-up — Does changing upstream move HEAD?**

No. It changes branch configuration, not the commit.

*References:* P0 · Documentation-based · [git-branch](https://git-scm.com/docs/git-branch)

<a name="g104"></a>
### 17. When would you fetch instead of pull?

**Interview answer**

I fetch when I want to update my view of the remote before changing the current branch. Pull fetches and then integrates according to the selected strategy and configuration. That integration step can fast-forward, merge, rebase or refuse to proceed.

On a shared release branch I’d inspect divergence first and use fast-forward-only integration when that is the agreed policy. I don’t want a surprise local merge during a release.

**Follow-up — Does fetch change anything?**

Yes. It downloads objects and can update remote-tracking refs and metadata.

*References:* P0 · Documentation-based · [G13](https://git-scm.com/docs/git-fetch) · [G14](https://git-scm.com/docs/git-pull) · [G39](https://git-scm.com/docs/git-remote) · [E41](../research/INTERVIEW-EXPERIENCES.md#e41)

<a name="g105"></a>
### 18. How do you explain merging and a fast-forward?

**Interview answer**

A merge integrates another line of history. If my current tip is already an ancestor of the incoming tip, a fast-forward can just advance the branch reference. When histories diverge, a normal merge combines changes from the common base and records both parents.

I’d use a merge commit when preserving the integration boundary matters. I’d choose fast-forward-only when divergence should stop the operation for review.

**Follow-up — Can a clean merge still introduce a bug?**

Yes. Text can combine cleanly while two changes disagree on behavior.

*References:* P0 · Original on a reported topic · [G5](https://git-scm.com/docs/git-merge) · [G36](https://git-scm.com/docs/git-merge-base) · [E1](../research/INTERVIEW-EXPERIENCES.md#e1)

<a name="g106"></a>
### 19. When is a tag better than a branch?

**Interview answer**

I use a branch for ongoing work and a tag to name a particular release point. An annotated tag has its own object with metadata and can be signed. Tags are intended to remain stable, but immutability needs repository policy.

For a production release I’d record the tag, resolved commit and artifact digest. Rebuilding from a movable branch name would make an incident harder to reconstruct.

**Follow-up — Does a signature prove a release is safe?**

No. It supports provenance when verified against a trusted key. Tests and reviews still matter.

*References:* P1 · Documentation-based · [G17](https://git-scm.com/docs/git-tag) · [G1](https://git-scm.com/docs/gitglossary)

<a name="g120"></a>
### 20. Why is a commit SHA preferable to a branch name in deployment evidence?

**Interview answer**

A branch reference can advance and a tag may be moved by someone with permission. A resolved full commit object ID identifies a particular repository snapshot under that hash scheme. I record the full revision along with dependencies and artifact digest, so rollout evidence relates to what actually ran.

For instance, main may already contain a second fix while production is still running an artifact built from its previous tip.

**Follow-up — Is a commit ID itself an artifact checksum?**

No. The same revision can produce different builds if the inputs differ.

*References:* P0 · Documentation-based · [git-rev-parse](https://git-scm.com/docs/git-rev-parse)

<a name="g121"></a>
### 21. What is an annotated tag?

**Interview answer**

An annotated tag has its own object with a target, tagger and message, and it can carry a signature. A lightweight tag is a reference directly to an object. For a release I prefer the team’s protected annotated-tag practice, but the pipeline should still resolve and record the target SHA.

That makes traceability stronger when a pipeline turns a release tag into the exact build revision and stores the artifact checksum.

**Follow-up — Does a signed tag guarantee the build is safe?**

No; it authenticates an object under a trust policy, not the build’s behavior.

*References:* P1 · Documentation-based · [git-tag](https://git-scm.com/docs/git-tag)

**Intermediate**

<a name="g206"></a>
### 22. What do ahead and behind actually mean?

**Interview answer**

They describe commits reachable from one tip but not the other, usually compared with a configured upstream. My local remote-tracking ref can be stale. I’d refresh the intended remote and use a symmetric difference with left-right counts to see both directions.

If `git rev-list --left-right --count HEAD...origin/main` prints 2 and 3, two commits are unique to HEAD and three to origin/main. I’d inspect both sets before integrating.

**Follow-up — Can histories differ yet files match?**

Yes. Different commits can produce the same tree.

*References:* P1 · Documentation-based · [G2](https://git-scm.com/docs/git-status) · [G29](https://git-scm.com/docs/git-branch) · [G21](https://git-scm.com/docs/git-rev-list)

<a name="g208"></a>
### 23. How do you isolate a hotfix with a worktree?

**Interview answer**

A linked worktree shares repository objects and most refs while having its own checkout and index. It is useful when I need a clean hotfix checkout without stashing a feature. I add a worktree at the approved release base on a distinct branch, review and test there, and remove it after confirming no unique work is left.

I can also keep the original branch open for diagnosis while the isolated worktree handles only the emergency change.

**Follow-up — Can the same branch normally be checked out in two worktrees?**

No, Git normally refuses that to protect the branch and working copies.

*References:* P1 · Documentation-based · [git-worktree](https://git-scm.com/docs/git-worktree)

<a name="g225"></a>
### 24. What should you verify before deleting a local branch?

**Interview answer**

I check which worktree uses the branch and whether its unique commits are already represented in the intended integration. A squash merge may contain equivalent changes without preserving ancestry, so a graph alone may not settle it. I keep a durable reference to unmerged work before cleanup, and do not force-delete shared references.

For an abandoned experiment, a separately named rescue reference gives me a rollback point if I later discover a unique commit.

**Follow-up — What does git branch -d protect?**

It normally rejects deletion when the branch is not fully merged into its upstream or HEAD if no upstream.

*References:* P1 · Documentation-based · [git-branch](https://git-scm.com/docs/git-branch)

**Advanced**

<a name="g308"></a>
### 25. What is a refspec and how can it unexpectedly overwrite local metadata?

**Interview answer**

A refspec maps source refs to destination refs, with explicit patterns and optional force behavior. Standard fetch maps remote heads to remote-tracking branches, but custom mappings can target unusual refs. I inspect the mapping and prune rules before changing it, especially if release tags or mirrors share the destination namespace.

A mirror fetch might deliberately update many refs, whereas I would restrict a release pipeline to its required refs and trusted source.

**Follow-up — Does git fetch --prune always remove tags?**

No. Pruning follows the configured or supplied refspec; tag pruning has specific behavior.

*References:* P1 · Documentation-based · [git-fetch](https://git-scm.com/docs/git-fetch)

<a name="g309"></a>
### 26. What is a merge base and how is it used in a three-way merge?

**Interview answer**

A merge base is a best common ancestor used to relate two histories. Three-way integration compares both sides against a base, allowing Git to retain independent changes. Complex histories can have multiple best merge bases; I avoid manually choosing a base just because it is the newest by date.

I would inspect the graph and actual integration base before interpreting a three-dot diff as the proposed feature change.

**Follow-up — How do you test an ancestor relationship?**

git merge-base --is-ancestor A B reports whether A is reachable from B.

*References:* P1 · Documentation-based · [git-merge-base](https://git-scm.com/docs/git-merge-base)

<a name="g316"></a>
### 27. What is the difference between an atomic push and a single branch push?

**Interview answer**

A push may update several refs. With atomic push, a server supporting the option accepts all requested ref updates or none, reducing inconsistent multi-ref release publication. If it does not support atomic pushes the command fails. I still verify server rules, object availability and release artifact provenance.

For a release needing several Git refs, this avoids a partial reference update when the server rejects one under its policy.

**Follow-up — Does atomic push deploy artifacts atomically?**

No; that transaction covers Git ref updates only.

*References:* P2 · Documentation-based · [git-push](https://git-scm.com/docs/git-push)

<a name="topic-3"></a>
## 3. Integration, history and recovery

**Basic**

<a name="g114"></a>
### 28. How do you use log and show differently?

**Interview answer**

Log is a history walk: I can limit it by count, reachability or path. Show inspects a specific object, commonly a commit and its patch. When investigating a deployment, I first establish the deployed revision and then inspect that exact commit rather than browsing only recent main commits.

For example, I can use `git log --oneline -10` for a bounded history view, then `git show <sha>` to understand a candidate change.

**Follow-up — How do you display a commit without a patch?**

Use git show --no-patch with the verified SHA.

*References:* P0 · Documentation-based · [git-show](https://git-scm.com/docs/git-show)

<a name="g118"></a>
### 29. What is a merge conflict actually reporting?

**Interview answer**

A conflict means Git cannot select a consistent combined result automatically. It can occur on overlapping edits, paths added on both sides or delete/modify cases, not just conflict markers in source. I inspect the operation, base and intended outcome, then stage the resolved result and test it.

After resolving paths I check that no unresolved index entries remain and validate the combined configuration, not just its syntax.

**Follow-up — Can a merge complete with no textual conflict but break a system?**

Yes. Logical incompatibility still needs integration tests.

*References:* P0 · Documentation-based · [git-merge](https://git-scm.com/docs/git-merge)

<a name="g123"></a>
### 30. What is a squash merge?

**Interview answer**

A squash merge records the combined change from a pull request as one commit on the base branch, rather than preserving the feature’s individual commit ancestry. It keeps main history concise but changes how later history comparisons work. I avoid relying on the feature branch SHAs as released commit IDs.

If main still does not contain the original feature commit as an ancestor, I inspect the combined change rather than assuming nothing was merged.

**Follow-up — Is git merge --squash itself a commit?**

No. It prepares index and working tree changes; a separate commit records them.

*References:* P1 · Documentation-based · [GitHub Docs · About pull request merges](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/incorporating-changes-from-a-pull-request/about-pull-request-merges)

**Intermediate**

<a name="g201"></a>
### 31. When would you merge and when would you rebase?

**Interview answer**

I’d merge when preserving a shared history matters. Rebase replays selected commits on a new base and usually creates new commit IDs, so I prefer it for unpublished work or an explicitly coordinated branch. The trade-off is preserving topology versus a linear review sequence.

On a personal feature I might rebase onto current main, rerun tests and review the resulting diff. On a shared release branch I’d avoid making teammates reconcile rewritten history.

**Follow-up — Can rebase raise multiple conflicts?**

Yes. Each replayed commit can conflict separately.

*References:* P0 · Original on a reported topic · [G5](https://git-scm.com/docs/git-merge) · [G6](https://git-scm.com/docs/git-rebase) · [E1](../research/INTERVIEW-EXPERIENCES.md#e1) · [E42](../research/INTERVIEW-EXPERIENCES.md#e42)

<a name="g202"></a>
### 32. How do you choose reset, restore or revert?

**Interview answer**

I ask what I want to change. Restore can replace selected working or staged content. Commit-mode reset moves the current tip and may update the index and worktree. Revert records a compensating change. On a shared branch I’d normally revert because other people already depend on the existing history.

If I merely staged a file too early, I’d unstage that path and keep my edits. If a deployed commit is faulty I’d review a revert and check any external side effects.

**Follow-up — Why is hard reset risky?**

It can discard tracked work and remove obstructing untracked paths.

*References:* P0 · Documentation-based · [G7](https://git-scm.com/docs/git-reset) · [G8](https://git-scm.com/docs/git-revert) · [G9](https://git-scm.com/docs/git-restore)

<a name="g203"></a>
### 33. How do soft, mixed and hard reset differ?

**Interview answer**

For a commit-level reset, all three move the current tip. Soft leaves the index and working tree alone. Mixed also resets the index. Hard additionally resets the working tree to the target for tracked paths. I’d choose according to which local state needs to survive.

If I want to reorganize my own unpublished commit and keep the staged snapshot, soft fits. If I want to restage pieces, mixed may fit. I’d first protect any work I need.

**Follow-up — Does a path-only reset move the branch?**

No. That form updates selected index entries.

*References:* P1 · Documentation-based · [G7](https://git-scm.com/docs/git-reset) · [G9](https://git-scm.com/docs/git-restore)

<a name="g204"></a>
### 34. How do you handle an urgent fix with unfinished work on your laptop?

**Interview answer**

If I need to work in parallel, I’d create a separate worktree on a named fix branch from the approved base. That keeps the current worktree and its index intact. For a short interruption I might stash locally after checking whether untracked files need inclusion.

I’d restore with apply first, verify the result and retain the entry until I’m satisfied. A stash is local and should not be treated as an off-machine backup.

**Follow-up — Does a default stash capture new untracked files?**

No. The untracked option includes them, while ignored files require separate handling.

*References:* P1 · Documentation-based · [G12](https://git-scm.com/docs/git-stash) · [G18](https://git-scm.com/docs/git-worktree)

<a name="g207"></a>
### 35. What happens when you amend a commit?

**Interview answer**

Amend creates a replacement commit using the staged snapshot and selected metadata. Even a message-only change normally gives it a different ID. That matters for reviews, builds and anyone who already based work on the previous ID.

I’d use it for a small correction before sharing. Once others depend on the commit, I usually prefer a follow-up commit that preserves the history they reviewed.

**Follow-up — Does it automatically include every unstaged edit?**

No. The ordinary amend operation uses the index.

*References:* P1 · Documentation-based · [G32](https://git-scm.com/docs/git-commit) · [G1](https://git-scm.com/docs/gitglossary)

<a name="g209"></a>
### 36. How do you use an interactive rebase responsibly?

**Interview answer**

Interactive rebase lets me reorder, reword, combine or edit commits before integration. Replayed commits receive new identities, so I normally use it on a private feature with a verified safety reference. I compare the old and new patch series and run tests; on shared history I coordinate before rewriting or choose a non-rewriting approach.

If the feature has already been published for review, I check whether the team permits rebasing and refresh stale review evidence afterward.

**Follow-up — What is a fixup instruction for?**

It folds a commit into another while normally discarding the fixup message.

*References:* P0 · Documentation-based · [git-rebase](https://git-scm.com/docs/git-rebase)

<a name="g210"></a>
### 37. What is rerere and when can it help?

**Interview answer**

Reuse recorded resolution stores conflict shapes and prior resolutions locally. Repeated integration conflicts can then be resolved with fewer manual steps. I still inspect its result because a previously correct resolution may no longer satisfy a changed deployment contract. I check status and test the combined configuration.

For example, a repeated configuration conflict might be resolved automatically, but a newly changed port must still be reviewed against the consumer contract.

**Follow-up — Is a reused resolution proof of correctness?**

No; it is an applied historical resolution, not a semantic test.

*References:* P1 · Documentation-based · [git-rerere](https://git-scm.com/docs/git-rerere)

<a name="g214"></a>
### 38. How do you investigate where a particular line came from?

**Interview answer**

Blame associates current lines with commits that introduced their last recorded changes. I use it as a starting point, then read the relevant commit, discussion and adjacent code before drawing conclusions. Refactoring can distort apparent authorship; movement detection and path history can help.

For a recently changed setting, `git blame -- path` gives a candidate commit, then its diff and history reveal why the value changed.

**Follow-up — Does blame establish who caused a production incident?**

No. It identifies attributed line history, not operational causality.

*References:* P1 · Documentation-based · [git-blame](https://git-scm.com/docs/git-blame)

<a name="g215"></a>
### 39. How do you find when a configuration value changed?

**Interview answer**

I inspect history on the affected path and use pickaxe options to reduce it: -S looks for changes in occurrences of a string, while -G looks for changed lines matching a regular expression. Then I compare the candidate with its parent and actual deployed revision. This avoids guessing from commit messages alone.

For example, I can use `git log -S 'timeout=30' -- deploy.yml` to narrow when that specific value was introduced or removed.

**Follow-up — Does --follow track all rename cases perfectly?**

No; it is a single-path history aid with limitations.

*References:* P1 · Documentation-based · [git-log](https://git-scm.com/docs/git-log)

<a name="g216"></a>
### 40. How do you validate a patch before applying it?

**Interview answer**

I confirm the patch source, target base and intended paths, inspect its content and statistics, then use git apply --check on a clean disposable checkout. Applicability proves the context matches, not that the change is safe. I run tests and review the actual result before committing.

For a production configuration change, even a patch that applies cleanly must go through the team's normal review and validation gates.

**Follow-up — Does git apply automatically create a commit?**

No. A mailbox series is a different workflow usually handled with git am.

*References:* P1 · Documentation-based · [git-apply](https://git-scm.com/docs/git-apply)

<a name="g217"></a>
### 41. How do you safely handle a stash conflict?

**Interview answer**

I identify which stash entry contains the work, inspect its patch securely and apply it to an appropriate clean branch. Apply preserves the stash entry; a successful pop removes it. If there is a conflict I review the staged/working changes and keep the original stash reference until the recovered work is tested.

If I am rescuing work during an incident, I prefer `git stash apply` on a disposable branch rather than assuming pop will be clean.

**Follow-up — Does a normal stash include untracked files?**

Not by default. Use include-untracked deliberately; ignored files need a different option.

*References:* P0 · Documentation-based · [git-stash](https://git-scm.com/docs/git-stash)

<a name="g218"></a>
### 42. What is a rebase --onto useful for?

**Interview answer**

It allows moving a selected part of history onto a different base. In a stacked branch workflow I can replay only the commits after the old parent onto main, instead of accidentally including another feature. I draw the graph, preserve a reference and compare the intended commit set before and after.

For example, if two features are stacked, I can move the second feature independently when the first has not yet been merged.

**Follow-up — What is risky about selecting the wrong old base?**

You may omit intended changes or replay unrelated commits.

*References:* P1 · Documentation-based · [git-rebase](https://git-scm.com/docs/git-rebase)

<a name="g205"></a>
### 43. When is cherry-pick appropriate?

**Interview answer**

I’d cherry-pick a focused change when I need its effect on another branch without integrating the whole feature. It usually records a new commit on the target. I’d inspect dependencies and the destination’s behavior because the same patch can mean something different there.

For a release backport I’d review the original fix, include prerequisite changes if needed, record its source and run the regression test on the release version.

**Follow-up — What if it conflicts?**

Resolve in context and continue, or abort the cherry-pick if the dependency assumptions are wrong.

*References:* P1 · Documentation-based · [G16](https://git-scm.com/docs/git-cherry-pick) · [G5](https://git-scm.com/docs/git-merge)

<a name="g221"></a>
### 44. How do you handle consecutive commit fixes using cherry-pick?

**Interview answer**

I confirm the exact source range is appropriate for the target release and check prerequisites. Cherry-pick creates new commits representing selected patches; it does not merge the entire branch. I test each relevant combined change and retain traceability to source commits where the team requires it.

For a release hotfix, I also check whether the target branch already contains an equivalent patch under a different commit ID.

**Follow-up — What if the patch depends on an unselected change?**

Include or adapt prerequisites deliberately; do not assume cherry-pick proves compatibility.

*References:* P1 · Documentation-based · [git-cherry-pick](https://git-scm.com/docs/git-cherry-pick)

**Advanced**

<a name="g302"></a>
### 45. How would you find a regression across weeks of commits?

**Interview answer**

I’d start with a reproducible test, one known-good revision and one known-bad revision. Git bisect chooses intermediate revisions so each result narrows the suspect history. I’d use an isolated worktree because checkout changes files. I’d pin dependencies and skip genuinely untestable revisions.

When a suspect emerges I’d repeat the test on the commit and relevant parent. A flaky dependency can make a precise-looking result misleading.

**Follow-up — What does a skip cost?**

Several adjacent untestable commits can leave multiple possible causes.

*References:* P1 · Documentation-based · [G11](https://git-scm.com/docs/git-bisect)

<a name="g306"></a>
### 46. How does Git model multiple parents and first-parent history?

**Interview answer**

A merge commit usually has multiple parents and a tree representing the chosen combined state. First-parent history follows the integration line so it can be useful for tracing releases without every feature commit. When identifying what a merge introduced, I inspect its first-parent diff as well as other parents to understand the result.

This matters when diagnosing a regression after a merge: I compare the release line and then inspect the selected integration change itself.

**Follow-up — What does HEAD^2 mean on an ordinary two-parent merge?**

Its second parent, not the grandparent; HEAD~2 follows the first-parent chain twice.

*References:* P1 · Documentation-based · [git-log](https://git-scm.com/docs/git-log)

<a name="g314"></a>
### 47. How do you compare patch series after rebasing?

**Interview answer**

A tree diff compares final states, while range-diff pairs and compares commits across two series. I preserve the old reference before rewriting and compare old-base..old-tip against new-base..new-tip, then review final tests and dependency changes. Similar patches are paired heuristically, so the report is a review aid rather than proof.

For example, after updating a PR base, I can distinguish a deliberate patch change from commits that were merely replayed onto newer ancestry.

**Follow-up — Does range-diff replace tests?**

No; it summarizes patch correspondence, not behavior.

*References:* P1 · Documentation-based · [git-range-diff](https://git-scm.com/docs/git-range-diff)

<a name="g318"></a>
### 48. What does reflog record for HEAD versus a branch?

**Interview answer**

A reflog records local updates to a reference, when reflogs are enabled. HEAD includes local checkout movements as well as commits; branch reflogs track changes to that branch reference. For recovery I inspect the right local history, not just HEAD, and create a new ref instead of resetting a current branch blindly.

A discarded feature tip might be recoverable from its local branch log even when recent HEAD activity is crowded with unrelated operations.

**Follow-up — Does a fresh clone inherit someone else’s reflog?**

Normally no.

*References:* P2 · Documentation-based · [git-reflog](https://git-scm.com/docs/git-reflog)

<a name="g319"></a>
### 49. How does a merge commit differ from a rebase-and-merge on GitHub?

**Interview answer**

A merge commit preserves the feature ancestry and records an integration node. Rebase-and-merge reapplies individual changes onto the base branch, making a linear history with new commit identities. I select the method according to team policy and ensure release tracking identifies the resulting base commits, not just feature SHAs.

This also changes incident analysis: I record the actual integrated commit instead of assuming the source PR's SHA is a deployed release.

**Follow-up — Does a linear history eliminate integration problems?**

No. Semantic conflicts and failing integration tests still occur.

*References:* P1 · Documentation-based · [GitHub Docs · About pull request merges](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/incorporating-changes-from-a-pull-request/about-pull-request-merges)

<a name="topic-4"></a>
## 4. GitHub review, CI and collaboration safety

**Basic**

<a name="g108"></a>
### 50. What belongs in a pull request for an infrastructure change?

**Interview answer**

I’d make the change small enough to explain its impact, include the intended behavior and show how I validated it. For infrastructure I’d add the affected account and environment, a sanitized change summary and concrete rollback conditions. Required checks and review should match the risk.

For a subnet policy change, I’d include the expected forward and return traffic and a negative test for unintended access. I’d keep sensitive deployment output private.

**Follow-up — Does an approval prove the latest commit was checked?**

It depends on review rules and whether approvals or checks became stale.

*References:* P1 · Documentation-based · [G26](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) · [G40](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/about-pull-requests)

<a name="g117"></a>
### 51. When do you use a draft pull request?

**Interview answer**

A draft signals that a proposed branch is available for an early discussion but is not ready for merge. It lets reviewers discuss architecture, CI output and risky configuration while development continues. When the tests and acceptance evidence are ready, I mark the PR ready and ask for reviewers.

For an infrastructure PR I might share an early rendered plan, without committing sensitive values or requesting a production approval before review.

**Follow-up — Does draft mean no one can see the diff?**

No. Access follows the repository and pull request visibility.

*References:* P1 · Documentation-based · [GitHub Docs · About pull requests](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/about-pull-requests)

**Intermediate**

<a name="g224"></a>
### 52. How do Git hooks fit into quality gates?

**Interview answer**

Hooks let Git invoke programs at selected lifecycle events. Local hooks can catch formatting and mistakes early but they are not a reliable enforcement boundary across every contributor. I use server policy and CI for shared requirements, and only install trusted hooks or generators in a known repository.

A contributor can receive quick feedback from a local formatting hook, while the remote merge rule remains the enforceable collaboration contract.

**Follow-up — Can many client hooks be bypassed by --no-verify?**

Yes, depending on the operation; server checks must remain authoritative.

*References:* P1 · Documentation-based · [githooks](https://git-scm.com/docs/githooks)

<a name="g226"></a>
### 53. How do you review a GitHub pull request beyond the files tab?

**Interview answer**

I identify full head and base SHAs, read the intent, examine the actual diff and review CI evidence for the proposed integration. For infrastructure work I inspect the plan, environment, rollback and changed privileges. New commits require revisiting any stale assumptions; a green check on a different SHA is not the same evidence.

For example, a passing deployment plan from yesterday is not sufficient if the head changed and the new plan has never been checked.

**Follow-up — Can a check status be required from a particular app?**

Yes; configure the protected branch or ruleset accordingly.

*References:* P0 · Documentation-based · [GitHub Docs · Pull requests](https://docs.github.com/en/pull-requests)

**Advanced**

<a name="g303"></a>
### 54. What protection does force-with-lease provide and where can it fail?

**Interview answer**

A lease conditions a non-fast-forward update on an expected remote value. If the server has moved beyond that expectation, the update should fail. With an implicit expectation, background fetches can advance the local tracking reference without me reviewing those changes.

I’d avoid rewriting shared branches. For an approved rewrite of a private review branch I’d record the exact reviewed tip, coordinate with collaborators and stop if it changes.

**Follow-up — Does a matching lease prove the replacement contains everyone’s work?**

No. It checks the reference value, not semantic preservation.

*References:* P2 · Documentation-based · [G15](https://git-scm.com/docs/git-push) · [G13](https://git-scm.com/docs/git-fetch)

<a name="g304"></a>
### 55. Why can a pull request diff differ from comparing two tips?

**Interview answer**

With git diff, a three-dot comparison shows changes from the merge base to the right-hand tip. A two-tip diff compares the two final trees directly. The distinction matters when main advanced independently after the feature branched.

I’d use the merge-base comparison to explain what the feature introduces and a direct comparison to investigate deployment differences. I’d still test the integrated result.

**Follow-up — Do three dots mean the same in git log?**

No. For revision sets they describe commits reachable from either side but not both.

*References:* P1 · Documentation-based · [G3](https://git-scm.com/docs/git-diff) · [G21](https://git-scm.com/docs/git-rev-list) · [G36](https://git-scm.com/docs/git-merge-base)

<a name="g310"></a>
### 56. How does a GitHub merge queue reduce integration races?

**Interview answer**

A queue tests the proposed change in combination with the current target branch and preceding queued changes. That catches failures that do not appear when PRs are tested individually. CI must report required checks for the merge-group revision; otherwise queued changes can wait indefinitely. Availability and exact settings depend on the repository plan.

For example, two PRs might each pass alone but conflict logically when a shared configuration or dependency is changed by both.

**Follow-up — Does green on the PR head guarantee green in the queue?**

No; the combined revision may include different changes.

*References:* P1 · Documentation-based · [GitHub Docs · Managing a merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue)

<a name="g311"></a>
### 57. When should a CI workflow choose pull_request versus pull_request_target?

**Interview answer**

The normal pull_request event tests proposed changes in a pull request context; fork runs commonly have restricted permissions. Pull_request_target runs in the base repository context and is suitable for carefully bounded metadata operations. Running untrusted PR code in that privileged context can expose secrets or write access. I separate trusted deployment from untrusted testing.

For example, a fork test should not receive production tokens only because the target repository's own automation has that access.

**Follow-up — Can a label alone make arbitrary fork code trusted?**

No. Verify the intended trust boundary and never rely on a label alone as code isolation.

*References:* P1 · Documentation-based · [GitHub Docs · Events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)

<a name="g312"></a>
### 58. What does signed commit verification actually establish?

**Interview answer**

A valid signature links the signed commit object to a key under a chosen trust model. I verify the signature and signer identity against team policy, but still review the code, permission and build evidence. A signature alone does not make mutable dependencies or deployment actions trustworthy.

For deployment decisions, I still require independently verified tests and a traceable artifact even if every source commit is validly signed.

**Follow-up — Does changing a signed commit preserve its original signature?**

No. Its signed payload changes; recreated commits need their own valid signatures.

*References:* P1 · Documentation-based · [git-verify-commit](https://git-scm.com/docs/git-verify-commit)

<a name="topic-5"></a>
## 5. Large repositories, dependencies and repeatable CI

**Intermediate**

<a name="g211"></a>
### 59. What is a submodule and why can CI fail when using one?

**Interview answer**

A submodule is a separate repository referenced by a gitlink in its parent tree, typically at a precise commit. A plain checkout may not populate it. CI needs access to the declared URL and referenced object, and its dependency should be pinned rather than updated to whichever branch is newest.

I verify the exact submodule revision in build evidence, just as I would verify the version of an external dependency.

**Follow-up — What does a leading minus in submodule status indicate?**

The submodule has not been initialized.

*References:* P0 · Documentation-based · [git-submodule](https://git-scm.com/docs/git-submodule)

<a name="g212"></a>
### 60. How would you choose shallow clone versus partial clone?

**Interview answer**

A shallow clone limits commit history, making ancestry and tags unavailable in some pipelines. Partial clone filters object transfer, for example delaying blob download, and may fetch objects on demand. I use the least costly strategy that preserves the history, objects and offline behavior required by the build, and test on the same runner network.

For release versioning, a shallow history can be a real problem if the pipeline depends on locating a reachable release tag.

**Follow-up — Can sparse checkout replace shallow clone?**

No. Sparse checkout limits the working tree, not necessarily history transfer.

*References:* P0 · Documentation-based · [git-clone](https://git-scm.com/docs/git-clone)

<a name="g213"></a>
### 61. How do attributes help teams using Windows and Linux?

**Interview answer**

Repository attributes can specify text normalization, end-of-line handling and other path-specific behavior. That is more consistent than relying entirely on individual workstation settings. I make normalization an isolated review and check executable scripts in the real runner so unrelated source changes are not hidden in a noisy diff.

For example, a shell script checked out with carriage returns can fail on a Linux runner even though it worked in a Windows editor.

**Follow-up — Can attributes force line endings for a script?**

Yes; a text path can specify eol=lf.

*References:* P1 · Documentation-based · [gitattributes](https://git-scm.com/docs/gitattributes)

<a name="g222"></a>
### 62. What is Git LFS and why are raw pointers sometimes checked out?

**Interview answer**

Git LFS keeps a small pointer in Git and stores the content in a separate service. A runner missing LFS support, credentials or access can see the pointer instead of the actual file. I check the pointer and approved LFS configuration, recover the expected content and verify its digest before building.

I would fail a build if an expected binary asset is still a short pointer rather than accepting a corrupt artifact.

**Follow-up — Does a normal Git object backup always include LFS payloads?**

No. Include the separate LFS object storage in the backup plan.

*References:* P0 · Documentation-based · [GitHub Docs · About git large file storage](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-git-large-file-storage)

<a name="g223"></a>
### 63. How do a clone and worktree differ for isolated build jobs?

**Interview answer**

A separate clone normally has its own repository objects and configuration, while a worktree shares repository storage and many refs. Worktrees can make local practice efficient, but sharing mutable refs and config is not always suitable between untrusted CI jobs. I choose isolation based on trust and simultaneous access.

For example, two clean worktrees may run independent tests, but they can still share references and object storage through the original clone.

**Follow-up — Are worktrees security boundaries?**

No. A linked worktree shares the underlying repository.

*References:* P1 · Documentation-based · [git-worktree](https://git-scm.com/docs/git-worktree)

**Advanced**

<a name="g305"></a>
### 64. A build works locally but lacks Git history or a dependency in CI. Why?

**Interview answer**

I’d inspect the checkout depth, fetched refs, tags and any submodule configuration. A shallow checkout can omit ancestors required by version generation. A submodule records a particular repository commit that also has to be available. I’d identify exactly which input the build expected before expanding access.

If a release script needs a tag outside the shallow boundary, I’d fetch the required history through the runner configuration. For a submodule I’d verify its pinned commit and scoped permission.

**Follow-up — Why avoid fetching every dependency at its latest branch?**

That changes the inputs and undermines reproducibility.

*References:* P2 · Documentation-based · [G23](https://git-scm.com/docs/git-clone) · [G28](https://git-scm.com/docs/git-rev-parse) · [G27](https://git-scm.com/docs/git-submodule)

<a name="g313"></a>
### 65. How do partial clone and sparse checkout differ internally?

**Interview answer**

Partial clone can omit objects until needed, while sparse checkout controls what tracked paths appear in a working tree. They can work together for large repositories. Some commands materialize paths or demand missing objects, so I test tool compatibility and offline access instead of assuming every command sees the full tree.

A monorepo runner can selectively materialize the needed build directories, but I test whether generators require paths outside those selections.

**Follow-up — What happens when a conflict concerns an outside-cone path?**

Git may materialize the path for resolution.

*References:* P2 · Documentation-based · [git-sparse-checkout](https://git-scm.com/docs/git-sparse-checkout)

<a name="g317"></a>
### 66. How do Git alternates and reference clones affect portability?

**Interview answer**

A reference clone can borrow objects from another object store, reducing transfer and disk use. That introduces dependency on the source retaining those objects. For durable or isolated delivery I prefer a self-contained clone, for example using dissociation where appropriate, and verify it without access to the alternate.

For example, a temporary build on my machine can share objects, while an offline archive must remain usable after that machine is removed.

**Follow-up — Can deleting an alternate break an otherwise valid clone?**

Yes, if needed objects were only referenced there.

*References:* P2 · Documentation-based · [git-clone](https://git-scm.com/docs/git-clone)

<a name="topic-6"></a>
## 6. Backups, object retention and integrity

**Intermediate**

<a name="g219"></a>
### 67. When would you use a Git bundle?

**Interview answer**

A bundle packages Git objects and refs for transfer without live network access. It can help with controlled offline handoffs or backups, but I verify its prerequisites and refs before trusting it. It does not package ordinary uncommitted files, configuration or every external dependency.

For an offline maintenance window I would document the included branches, verify the bundle and restore it into a disposable checkout first.

**Follow-up — Can a bundle be incremental?**

Yes. The receiving repository needs the prerequisite objects.

*References:* P1 · Documentation-based · [git-bundle](https://git-scm.com/docs/git-bundle)

**Advanced**

<a name="g315"></a>
### 68. What is the difference between reachability and retention?

**Interview answer**

An object is reachable if referenced through a retained graph root. Unreachable objects may still exist for a period because of reflogs, expiration policy and maintenance schedules. I avoid garbage collection during recovery, create a durable ref for verified commits and use backups for files that were never committed.

If a developer loses a committed change, I name any verified object before normal maintenance can remove the only remaining reference.

**Follow-up — Can you rely on a particular reflog expiry in every repo?**

No; expiration is configurable and object pruning is separate.

*References:* P2 · Documentation-based · [git-gc](https://git-scm.com/docs/git-gc)

<a name="g320"></a>
### 69. What does a repository integrity check prove?

**Interview answer**

Git fsck validates object connectivity and object data under its options. A dangling object is not automatically corruption; missing or malformed required objects are different. I collect non-mutating diagnostics and verify a trusted backup before repairs, rather than deleting object files or running aggressive cleanup.

For example, if fetching fails because the local object store is broken, I preserve unique refs and compare against a trusted fresh clone.

**Follow-up — Does successful fsck prove application correctness?**

No. It tests Git storage integrity, not application behavior.

*References:* P1 · Documentation-based · [git-fsck](https://git-scm.com/docs/git-fsck)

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


### Additional priority review

- [What does git status tell you and how do you read its two columns?](#g110)
- [What is a remote URL and why may a push URL differ from a fetch URL?](#g112)
- [What is a merge conflict actually reporting?](#g118)
- [How can a developer undo staging without losing the edit?](#g122)
- [How do you use an interactive rebase responsibly?](#g209)
- [What is a submodule and why can CI fail when using one?](#g211)
- [How do you safely handle a stash conflict?](#g217)
- [How does a GitHub merge queue reduce integration races?](#g310)
- [When should a CI workflow choose pull_request versus pull_request_target?](#g311)
- [A required GitHub check remains pending despite a successful CI job. Where do you look?](git-scenarios-and-tricky.md#g411)
- [A release pipeline cannot generate version from git describe. What would you investigate?](git-scenarios-and-tricky.md#g413)
- [If push protection blocks a secret, does that prove it was never exposed?](git-scenarios-and-tricky.md#g520)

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


### Additional technical references · 2026-12-31

- [GitHub Docs · Events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)
- [GitHub Docs · Push protection on the command line](https://docs.github.com/en/code-security/how-tos/secure-your-secrets/work-with-leak-prevention/push-protection-on-the-command-line)
- [GitHub Docs · Pull requests](https://docs.github.com/en/pull-requests)
- [GitHub Docs · About pull request merges](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/incorporating-changes-from-a-pull-request/about-pull-request-merges)
- [GitHub Docs · Troubleshooting required status checks](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks)
- [GitHub Docs · Managing a merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue)
- [GitHub Docs · About git large file storage](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-git-large-file-storage)
- [GitHub Docs · About large files on github](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)
- [git-apply](https://git-scm.com/docs/git-apply)
- [git-blame](https://git-scm.com/docs/git-blame)
- [git-bundle](https://git-scm.com/docs/git-bundle)
- [git-cat-file](https://git-scm.com/docs/git-cat-file)
- [git-clean](https://git-scm.com/docs/git-clean)
- [git-config](https://git-scm.com/docs/git-config)
- [git-describe](https://git-scm.com/docs/git-describe)
- [git-fsck](https://git-scm.com/docs/git-fsck)
- [git-gc](https://git-scm.com/docs/git-gc)
- [git-log](https://git-scm.com/docs/git-log)
- [git-range-diff](https://git-scm.com/docs/git-range-diff)
- [git-rerere](https://git-scm.com/docs/git-rerere)
- [git-show](https://git-scm.com/docs/git-show)
- [git-sparse-checkout](https://git-scm.com/docs/git-sparse-checkout)
- [git-verify-commit](https://git-scm.com/docs/git-verify-commit)
- [githooks](https://git-scm.com/docs/githooks)

[Home](../README.md) · [Concepts](../interview-questions/git-concepts.md) · [Scenarios and tricky](../interview-questions/git-scenarios-and-tricky.md) · [Debug](../cheatsheets/git.md) · [Speaking guide](../SPEAKING.md)
