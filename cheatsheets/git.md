# Git and GitHub · Debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/git-concepts.md) · [Scenarios and tricky](../interview-questions/git-scenarios-and-tricky.md) · [Debug](../cheatsheets/git.md) · [Speaking guide](../SPEAKING.md)

Use the first matching symptom. Read the [safety guide](README.md) first. Examples assume the affected environment. All changes below are **C** unless labelled otherwise. Stop if the owner, scope or rollback is unclear.

- [Two branches conflict in deployment configuration. How do you resolve it?](#case-g401)
- [Your push was rejected. How do you avoid losing someone else’s work?](#case-g402)
- [You switched away from a detached commit. Is the work gone?](#case-g403)
- [A merged release broke production. How do you undo it?](#case-g404)
- [A credential was committed and pushed. Is deleting the file enough?](#case-g405)
- [A change from Windows marks every line modified. What would you do?](#case-g406)
- [CI builds the wrong version from a tag. What evidence do you collect?](#case-g407)

## Protect the working copy

- **R** `git status -sb` gives short status plus branch. In ordinary entries the first column describes the index and the second describes the working tree. `MM` means both changed. `UU` is an unresolved both-modified conflict.
- **R** `git diff` checks unstaged changes. `git diff --cached` checks staged ones. `--stat` summarizes, `--check` flags certain whitespace problems and conflict markers. Inspect the actual diff privately.
- **R** `git log --oneline --graph --decorate -n 15` bounds history. `git reflog -n 20` shows recent local ref movement. Do not share sensitive messages.
- **R** `git branch -vv` includes upstream relationships. `git rev-list --left-right --count HEAD...origin/main` returns local-only then remote-tracking-only counts. Substitute the intended upstream.
- **P** `git fetch origin` contacts a remote and updates local metadata. Inspect configured prune behavior, remotes and credentials first. Avoid exposing embedded credentials in logs.
- **C** Before any integration save uncommitted work securely, including untracked content. A branch protects a commit only. `git branch rescue/review HEAD` names the current commit if that name is free. For detached recovery select the verified candidate instead.
- **C** Use `git merge --abort`, `git rebase --abort` or `git cherry-pick --abort` only for the indicated operation after protecting work. Abort can discard resolution work.
- **X** Hard reset, forced branch movement, worktree cleanup and history rewriting can remove data or disrupt collaborators. Stop and agree on a recovery plan.

## Read a conflict

    UU setting
    100644  …  1  setting
    100644  …  2  setting
    100644  …  3  setting

These abbreviated `git ls-files -u` rows indicate the base and two sides. In an ordinary merge inspect `git show :2:setting` and `git show :3:setting` privately. Stage numbers do not replace understanding the operation. Verify no unmerged paths remain after resolution.

## Case G401

[G401 · Two branches conflict in deployment configuration. How do you resolve it?](../interview-questions/git-scenarios-and-tricky.md#g401)

**R**

```bash
git status
git diff --name-only --diff-filter=U
git ls-files -u
git diff --cached --check
```

**Interpret** — I’d inspect the base and both sides, then compare with the deployment contract. A staging conflict can affect several related files. During a rebase the meaning of ours and theirs can be counterintuitive.

**Mitigate · C** — I’d resolve the intended values, stage only reviewed files, validate the rendered configuration, run tests and continue the correct operation.

**Rollback** — If intent is unclear I’d preserve a copy and use the matching abort procedure. A dirty starting tree may prevent perfect recovery.

**Verify** — I’d confirm no unmerged entries remain and review the actual staged or committed diff and a deployment dry run.

**Prevent** — Keep configuration changes small and validate cross-file invariants in CI.

[G5](https://git-scm.com/docs/git-merge) · [G6](https://git-scm.com/docs/git-rebase) · [G30](https://git-scm.com/docs/git-ls-files) · [G3](https://git-scm.com/docs/git-diff)

## Case G402

[G402 · Your push was rejected. How do you avoid losing someone else’s work?](../interview-questions/git-scenarios-and-tricky.md#g402)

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

**Interpret** — For divergence I’d fetch the approved remote and repeat the count against the actual upstream. If policy rejected a direct push, integrating newer commits alone cannot solve it.

**Mitigate · C** — I’d keep a local safety branch, integrate reviewed changes according to team policy, run tests and submit through the allowed review path.

**Rollback** — I’d abort a conflicted integration and return to the saved tip if the combined change is unsafe. I’d never override protection to resolve a rejection.

**Verify** — I’d compare the reviewed head with the remote and confirm the expected checks and teammate commits remain.

**Prevent** — Publish short-lived branches and make required checks visible before release.

[G15](https://git-scm.com/docs/git-push) · [G13](https://git-scm.com/docs/git-fetch) · [G21](https://git-scm.com/docs/git-rev-list) · [G26](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)

## Case G403

[G403 · You switched away from a detached commit. Is the work gone?](../interview-questions/git-scenarios-and-tricky.md#g403)

**R**

```bash
git reflog -n 20 --date=iso
git log --all --oneline -n 20
git show --stat HEAD
```

**Interpret** — I’d find the candidate in the local reflog and inspect its actual ID and diff. HEAD may now be unrelated. A reflog cannot promise recovery of ordinary unstaged edits.

**Mitigate · C** — I’d create a new uniquely named recovery branch at the verified commit, then review it separately before any integration.

**Rollback** — If the candidate is wrong I’d leave existing branches unchanged and inspect another entry. I’d keep the recovery references until validation is complete.

**Verify** — I’d verify the recovery branch points to the expected commit and contains the intended files and tests.

**Prevent** — Create named branches before exploratory edits and share durable work through approved remotes.

[G10](https://git-scm.com/docs/git-reflog) · [G22](https://git-scm.com/docs/git-switch) · [G29](https://git-scm.com/docs/git-branch)

## Case G404

[G404 · A merged release broke production. How do you undo it?](../interview-questions/git-scenarios-and-tricky.md#g404)

**R**

```bash
git log --first-parent --oneline -n 15
git show --no-patch --format='%H %P' HEAD
git diff --stat HEAD^1 HEAD
```

**Interpret** — I’d inspect the actual release commit and its parents. A true merge needs a deliberate mainline selection. A squash merge is usually a single-parent commit. A source revert cannot reverse external writes.

**Mitigate · C** — If compatible I’d shift to a known-good artifact, then prepare a reviewed revert on a separate branch and test it against current data.

**Rollback** — If the old build cannot read the new schema I’d stop the rollback, isolate risky writes and coordinate a forward fix with the data owner.

**Verify** — I’d verify the deployed digest, critical transactions, latency and data consistency, then check the correction reached the release branch.

**Prevent** — Use backward-compatible migrations, recorded artifact provenance and rehearsed recovery procedures.

[G8](https://git-scm.com/docs/git-revert) · [G5](https://git-scm.com/docs/git-merge) · [G31](https://git-scm.com/docs/gitrevisions)

## Case G405

[G405 · A credential was committed and pushed. Is deleting the file enough?](../interview-questions/git-scenarios-and-tricky.md#g405)

**R**

```bash
git log -n 8 --format='%h %ad' --date=short -- config.env
git ls-files -- config.env
```

**Interpret** — I’d establish the affected refs, exposure window, CI logs and consumers from restricted evidence. A clean latest commit leaves earlier objects, clones and caches possible.

**Mitigate · C** — I’d revoke or rotate immediately, replace dependent credentials safely and remove the current exposure. I’d coordinate any necessary history cleanup separately with administrators.

**Rollback** — If a consumer fails I’d use a new scoped replacement. Restoring the compromised credential is never the fallback.

**Verify** — I’d confirm revocation using provider controls, review use history, validate consumers and check that new scans are clean.

**Prevent** — Use a secret manager, short-lived credentials and push protection. Do not paste sensitive diffs into tickets.

[G25](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository) · [X34](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

## Case G406

[G406 · A change from Windows marks every line modified. What would you do?](../interview-questions/git-scenarios-and-tricky.md#g406)

**R**

```bash
git ls-files --eol -- job.sh
git diff --stat
git diff --ignore-space-at-eol -- job.sh
git diff --summary
```

**Interpret** — If the index is LF and the working tree is CRLF, I’d check attributes and checkout settings. Ignoring end-of-line whitespace is only a clue because it can conceal real edits.

**Mitigate · C** — I’d agree on repository attributes, isolate normalization in a reviewed change and reapply the functional edit separately.

**Rollback** — If tools break I’d revert the isolated normalization change and recover the original edit from the saved copy.

**Verify** — I’d verify a fresh checkout on supported platforms and run the script through the real CI interpreter.

**Prevent** — Enforce consistent endings for executable scripts and keep generated content out of unrelated reviews.

[G20](https://git-scm.com/docs/gitattributes) · [G2](https://git-scm.com/docs/git-status) · [G3](https://git-scm.com/docs/git-diff)

## Case G407

[G407 · CI builds the wrong version from a tag. What evidence do you collect?](../interview-questions/git-scenarios-and-tricky.md#g407)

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

**Interpret** — An annotated tag can have its own object ID and a peeled commit. I’d compare the resolved commit with the build SHA. If those agree I’d investigate stale caches and artifact selection.

**Mitigate · C** — I’d fix checkout or artifact selection, then rebuild from the verified immutable revision and record the new digest.

**Rollback** — I’d hold promotion and use the last verified compatible artifact if the comparison remains ambiguous.

**Verify** — I’d trace the selected tag through the commit and build record to the exact deployed digest.

**Prevent** — Protect release tags and reject builds missing required provenance.

[G23](https://git-scm.com/docs/git-clone) · [G28](https://git-scm.com/docs/git-rev-parse) · [G34](https://git-scm.com/docs/git-ls-remote) · [G17](https://git-scm.com/docs/git-tag)

[Home](../README.md) · [Concepts](../interview-questions/git-concepts.md) · [Scenarios and tricky](../interview-questions/git-scenarios-and-tricky.md) · [Debug](../cheatsheets/git.md) · [Speaking guide](../SPEAKING.md)
