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

- [A checkout fails because local changes would be overwritten. How do you recover safely?](#case-g408)
- [A newly added file is absent from the commit even after git add. What do you inspect?](#case-g409)
- [A PR has unexpected commits from another feature. What would you do?](#case-g410)
- [A required GitHub check remains pending despite a successful CI job. Where do you look?](#case-g411)
- [A Git checkout in CI cannot authenticate to a private submodule. How do you troubleshoot?](#case-g412)
- [A release pipeline cannot generate version from git describe. What would you investigate?](#case-g413)
- [A developer reports file mode changes after moving between Windows and Linux. What do you check?](#case-g414)
- [A deployment branch was deleted remotely. Can you recover its last revision?](#case-g415)
- [An accidental commit exists on the wrong local branch. What do you do?](#case-g416)
- [A git push is unexpectedly rejected by a signed-commit rule. What is the right response?](#case-g417)
- [A build is using a stale Git worktree on a reused runner. How do you prove it?](#case-g418)
- [A large file is rejected during push. How do you address it without losing history?](#case-g419)
- [A merge resolution was accepted but a staging deployment now fails. How do you trace it?](#case-g420)
- [A security scan flags a dependency that is no longer in the latest source. What do you inspect?](#case-g421)
- [A sparse checkout omits a build script, but the commit contains it. What now?](#case-g422)
- [A linked worktree refuses a branch checkout because it is already checked out. What do you do?](#case-g423)
- [A repository fetch is failing with missing objects or corrupt pack errors. What is your first move?](#case-g424)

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


## Case G408

[G408 · A checkout fails because local changes would be overwritten. How do you recover safely?](../interview-questions/git-scenarios-and-tricky.md#g408)

**Scope** — Confirm the checkout path, current branch and whether the affected edits are tracked, staged or untracked. The task is to change branches without losing uncommitted work.

**R** — Run in the identified checkout. Inspect paths, URLs and identity privately; never copy credentials or sensitive output to logs.

```bash
git status --short
git diff --stat
git diff --cached --stat
```

**Interpret** — A status entry marked M or MM indicates changes; ?? shows untracked paths. Preserve those before attempting another checkout.

**Mitigate · C** — Preserve the verified edits in a private WIP commit or a deliberately scoped stash; use a separate worktree when immediate checkout would disrupt current work.

**Rollback** — If the new checkout is wrong, return to the original branch and recover from the named WIP or preserved stash without resetting existing history.

**Verify** — Compare the recovered staged and unstaged diffs with the saved version and run the relevant tests.

**Prevent** — Use worktrees for urgent separate work; avoid implicit force checkout.

[git-stash](https://git-scm.com/docs/git-stash)

## Case G409

[G409 · A newly added file is absent from the commit even after git add. What do you inspect?](../interview-questions/git-scenarios-and-tricky.md#g409)

**Scope** — Confirm the intended file path, ignore rule and whether the content is safe to version. A missing staging entry is not proof that the file never existed.

**R** — Run in the identified checkout. Inspect paths, URLs and identity privately; never copy credentials or sensitive output to logs.

```bash
git status --short --ignored
git check-ignore -v -- config.example
git ls-files -- config.example
```

**Interpret** — A check-ignore -v match names the responsible rule. An empty ls-files result means the path is not tracked.

**Mitigate · C** — Adjust only the intended ignore rule or stage an approved non-secret file deliberately. Keep runtime credentials out of the repository.

**Rollback** — Restore the previous ignore rule if the new pattern exposes generated or sensitive files.

**Verify** — Check the staged file list and diff before commit; confirm unrelated ignored files remain ignored.

**Prevent** — Track safe templates and use secret injection for runtime values.

[git-check-ignore](https://git-scm.com/docs/git-check-ignore)

## Case G410

[G410 · A PR has unexpected commits from another feature. What would you do?](../interview-questions/git-scenarios-and-tricky.md#g410)

**Scope** — Confirm the expected PR base, feature dependencies and whether the branch is shared. Separate a wrong base from accidental commits.

**R** — Run in the identified checkout. Inspect paths, URLs and identity privately; never copy credentials or sensitive output to logs.

```bash
git log --oneline --left-right HEAD...origin/main
git rev-list --left-right --count HEAD...origin/main
git merge-base HEAD origin/main
git diff --stat origin/main...HEAD
```

**Interpret** — Left/right counts and the merge base expose divergence; the three-dot diff describes changes from the common base rather than a direct tip-to-tip comparison.

**Mitigate · C** — Change the PR base if the intended workflow supports it, or create a new clean branch and apply the reviewed patch set. Preserve the old branch.

**Rollback** — Keep the original tip until the replacement PR has been confirmed. Do not force-update a shared branch without coordination.

**Verify** — Compare the new PR diff, commit set and tests to the intended scope.

**Prevent** — Agree on stacked PR workflow and check the actual base when opening.

[git-merge-base](https://git-scm.com/docs/git-merge-base)

## Case G411

[G411 · A required GitHub check remains pending despite a successful CI job. Where do you look?](../interview-questions/git-scenarios-and-tricky.md#g411)

**Scope** — Identify the exact PR or merge-group SHA, the required check name and check source. Local success is not the same as satisfying branch policy.

**R** — Run in the identified checkout. Inspect paths, URLs and identity privately; never copy credentials or sensitive output to logs.

```bash
git rev-parse HEAD
git show --no-patch --format=%H HEAD
```

**Interpret** — The expected check may be absent even when a similarly named job succeeded. Compare check name, provider and commit identity in GitHub, including merge-group SHA when used.

**Mitigate · C** — Fix the workflow trigger or required-check configuration through normal review; never bypass branch protection as a shortcut.

**Rollback** — Revert the workflow change if validation shows it reported against the wrong revision; keep the protected branch blocked until safe.

**Verify** — Verify the expected check is reported by the approved source on the exact revision and passes before merge.

**Prevent** — Keep required check names unique and test the merge-group workflow when using a queue.

[GitHub Docs · Troubleshooting required status checks](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks)

## Case G412

[G412 · A Git checkout in CI cannot authenticate to a private submodule. How do you troubleshoot?](../interview-questions/git-scenarios-and-tricky.md#g412)

**Scope** — Identify the missing submodule path, pinned gitlink, URL and exact authentication or missing-object error. Keep all URL and auth output private.

**R** — Run in the identified checkout. Inspect paths, URLs and identity privately; never copy credentials or sensitive output to logs.

```bash
git submodule status --recursive
git ls-files --stage -- deps/library
git config --file .gitmodules --get-regexp '^submodule\..*\.url$'
```

**Interpret** — A gitlink appears as mode 160000. A leading minus in submodule status indicates it is uninitialized; an authentication failure or missing object should be read from restricted checkout logs.

**Mitigate · C** — Use a narrowly scoped authorized read credential and initialize/update the expected pinned repository content; hold release if the referenced object cannot be retrieved.

**Rollback** — Revert any URL or credential configuration that expands access beyond the required repository; hold release if the revision remains unavailable.

**Verify** — Verify the submodule commit equals the recorded gitlink and the build runs on a clean CI checkout.

**Prevent** — Use pinned submodule revisions and narrow CI credentials; rotate secrets as necessary.

[git-submodule](https://git-scm.com/docs/git-submodule)

## Case G413

[G413 · A release pipeline cannot generate version from git describe. What would you investigate?](../interview-questions/git-scenarios-and-tricky.md#g413)

**Scope** — Identify the build SHA, local tag availability, checkout depth and versioning policy. A describe error can reflect missing ancestry or an unsuitable tag set.

**R** — Run in the identified checkout. Inspect paths, URLs and identity privately; never copy credentials or sensitive output to logs.

```bash
git rev-parse --is-shallow-repository
git tag --points-at HEAD
git describe --tags --always
```

**Interpret** — A true shallow-repository value or missing reachable tag points to incomplete local history. A tag exactly at HEAD is not guaranteed unless the expected release commit actually carries the tag.

**Mitigate · C** — Fetch the required approved refs or sufficient history and resolve the release version deliberately; block promotion until the commit and artifact digest agree.

**Rollback** — Block publication while source/version mapping is uncertain; retain last known compatible release.

**Verify** — Confirm the tag or fallback version maps to the exact build commit and artifact digest.

**Prevent** — Make checkout depth and version derivation explicit in the pipeline.

[git-describe](https://git-scm.com/docs/git-describe)

## Case G414

[G414 · A developer reports file mode changes after moving between Windows and Linux. What do you check?](../interview-questions/git-scenarios-and-tricky.md#g414)

**Scope** — Identify the affected checkout platform, committed executable bit and working-tree changes before treating all mode changes as noise.

**R** — Run in the identified checkout. Inspect paths, URLs and identity privately; never copy credentials or sensitive output to logs.

```bash
git diff --summary
git ls-files --stage -- deploy.sh
git config --show-origin --get core.filemode
```

**Interpret** — A mode-only summary and 100644/100755 index values distinguish executable-bit edits from content or line-ending changes.

**Mitigate · C** — Keep intentional mode updates separate; use repository-local core.filemode settings only if the filesystem truly cannot preserve executable bits. Verify in Linux.

**Rollback** — Return to the known mode using a reviewed change and preserve intentional executable bits.

**Verify** — Check the committed mode and run the script directly in the target Linux runner.

**Prevent** — Enforce executable script expectations in CI and document workstation limitations.

[git-config](https://git-scm.com/docs/git-config)

## Case G415

[G415 · A deployment branch was deleted remotely. Can you recover its last revision?](../interview-questions/git-scenarios-and-tricky.md#g415)

**Scope** — Identify the deleted branch, whether deletion was intentional, the exact last valid revision and sources holding unique commits.

**R** — Run in the identified checkout. Inspect paths, URLs and identity privately; never copy credentials or sensitive output to logs.

```bash
git branch -a
git reflog --all -n 25
git log --all --oneline -n 25
```

**Interpret** — An independently recorded commit ID found through a local reference or reflog remains usable if the underlying object exists. Do not infer the tip from date alone.

**Mitigate · C** — Name the verified commit on a local recovery branch; restore a remote ref only through authorized review after proving the deletion should be reversed.

**Rollback** — If the candidate is wrong keep the current deployment branch unchanged and choose another verified source.

**Verify** — Check restored reference and expected artifact provenance; do not assume branch existence validates the release.

**Prevent** — Use protected release refs and immutable artifact records.

[git-reflog](https://git-scm.com/docs/git-reflog)

## Case G416

[G416 · An accidental commit exists on the wrong local branch. What do you do?](../interview-questions/git-scenarios-and-tricky.md#g416)

**Scope** — Check whether the accidentally committed change is unique and whether the original branch is shared. Avoid rewriting shared history.

**R** — Run in the identified checkout. Inspect paths, URLs and identity privately; never copy credentials or sensitive output to logs.

```bash
git status -sb
git log --oneline -5
git branch --contains HEAD
```

**Interpret** — The branch list identifies which local references contain the commit; a named safety reference protects it before transfer or undo.

**Mitigate · C** — Preserve a recovery reference and transfer only the intended patch. For shared branches use a reviewed revert, rather than silently moving their history.

**Rollback** — If transfer fails abort the cherry-pick and keep original and recovery refs intact.

**Verify** — Check both target and original branch trees and commit ancestry, then run tests.

**Prevent** — Check the branch before committing and use distinct worktrees for unrelated tasks.

[git-cherry-pick](https://git-scm.com/docs/git-cherry-pick)

## Case G417

[G417 · A git push is unexpectedly rejected by a signed-commit rule. What is the right response?](../interview-questions/git-scenarios-and-tricky.md#g417)

**Scope** — Confirm the exact offending commit and signature rule. Treat Git author metadata and signature verification as different checks.

**R** — Run in the identified checkout. Inspect paths, URLs and identity privately; never copy credentials or sensitive output to logs.

```bash
git log --show-signature -n 5
git status -sb
```

**Interpret** — Signature logs show local verification output under local key configuration, not necessarily the server's trust decision. Compare the rejected IDs with exact rules.

**Mitigate · C** — Use approved signing identity, preserve existing work, and recreate only necessary unpublished commits if the policy requires it; leave protection intact.

**Rollback** — Abort any history rewrite if key identity is uncertain; keep reviewed work available under its backup ref.

**Verify** — Verify signatures under team policy and successful checks on the final pushed revision.

**Prevent** — Configure signing and access during onboarding, and distinguish unsigned from unverified.

[GitHub Docs · About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)

## Case G418

[G418 · A build is using a stale Git worktree on a reused runner. How do you prove it?](../interview-questions/git-scenarios-and-tricky.md#g418)

**Scope** — Identify workspace, exact checkout SHA, staged and ignored state, and which artifacts actually ran. Reused runner content can be stale.

**R** — Run in the identified checkout. Inspect paths, URLs and identity privately; never copy credentials or sensitive output to logs.

```bash
git rev-parse --show-toplevel
git rev-parse HEAD
git status --short --ignored
```

**Interpret** — A wrong revision, unexpected checkout path or ignored/generated files can explain the discrepancy. The clean-build comparison distinguishes workspace drift from source issues.

**Mitigate · C** — Use a fresh authorized isolated workspace, rebuild the same declared inputs, and compare results. Retain evidence before taking stale workspace out of service.

**Rollback** — Retain evidence and stop use of the stale runner without deleting unrelated jobs’ data.

**Verify** — Verify revision, artifact digest and behavior on a clean runner.

**Prevent** — Use disposable workspaces and explicit caches keyed by dependency/build inputs.

[git-status](https://git-scm.com/docs/git-status)

## Case G419

[G419 · A large file is rejected during push. How do you address it without losing history?](../interview-questions/git-scenarios-and-tricky.md#g419)

**Scope** — Find the oversized blob and all commits carrying it, and distinguish unpublished history from already shared commits.

**R** — Run in the identified checkout. Inspect paths, URLs and identity privately; never copy credentials or sensitive output to logs.

```bash
git log --oneline -- artifact.zip
git ls-files -- artifact.zip
git status --short
```

**Interpret** — A recorded large file in an ancestor commit remains part of history even if deleted now. Confirm whether the affected commits were already shared.

**Mitigate · C** — Preserve a safe copy of intended work and recreate unpublished commits excluding generated artifacts, or use approved LFS. Do not rewrite shared history without coordination.

**Rollback** — Keep rescue material until all intended work is available; coordinate separately before rewriting shared history.

**Verify** — Inspect the new commit history and confirm a clean server acceptance without excessive or sensitive objects.

**Prevent** — Store generated packages in artifact repositories and enforce size checks early.

[GitHub Docs · About large files on github](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)

## Case G420

[G420 · A merge resolution was accepted but a staging deployment now fails. How do you trace it?](../interview-questions/git-scenarios-and-tricky.md#g420)

**Scope** — Identify the exact two-parent merge, failing deployment contract and known-good compatible artifact. A text-level merge can be logically wrong.

**R** — Run in the identified checkout. Inspect paths, URLs and identity privately; never copy credentials or sensitive output to logs.

```bash
git show --no-patch --format='%H %P' HEAD
git diff HEAD^1 HEAD -- deploy/
git diff HEAD^2 HEAD -- deploy/
```

**Interpret** — The first-parent and second-parent comparisons can reveal the specific combined change; only run these after confirming a two-parent merge.

**Mitigate · C** — Repair the specific incompatible combined configuration and validate rendered output; roll back a deployment only when external state is compatible.

**Rollback** — If a release was promoted, use the known-good artifact only after checking external data/schema compatibility.

**Verify** — Confirm deploy plan, service health and the resolved diff; verify both feature requirements.

**Prevent** — Review semantic invariants after merge, not just conflict markers.

[git-diff](https://git-scm.com/docs/git-diff)

## Case G421

[G421 · A security scan flags a dependency that is no longer in the latest source. What do you inspect?](../interview-questions/git-scenarios-and-tricky.md#g421)

**Scope** — Match the scanner subject to the actual artifact digest, source SHA, SBOM and effective dependency graph. The latest repository source may not be the scanned source.

**R** — Run in the identified checkout. Inspect paths, URLs and identity privately; never copy credentials or sensitive output to logs.

```bash
git rev-parse HEAD
git log --oneline -n 12 -- package-lock.json
git show --stat HEAD
```

**Interpret** — The lockfile history, deployed SHA and scanner digest may differ even if the current manifest is corrected. Inspect effective transitive dependencies.

**Mitigate · C** — Rebuild corrected dependencies from approved inputs, generate a new SBOM and scan that exact digest; hold promotion until validated.

**Rollback** — Hold promotion or return to a verified safe artifact if the new build is not validated.

**Verify** — Confirm scanner results for the exact new digest and dependency graph; monitor deployment health.

**Prevent** — Bind scan evidence and SBOM to immutable artifacts and protect cache keys.

[git-log](https://git-scm.com/docs/git-log)

## Case G422

[G422 · A sparse checkout omits a build script, but the commit contains it. What now?](../interview-questions/git-scenarios-and-tricky.md#g422)

**Scope** — Verify that the path exists in the exact commit and whether sparse checkout suppresses it. Distinguish an absent source from a materialization choice.

**R** — Run in the identified checkout. Inspect paths, URLs and identity privately; never copy credentials or sensitive output to logs.

```bash
git sparse-checkout list
git ls-tree HEAD -- ci/build.sh
git status --short
```

**Interpret** — If ls-tree shows the exact path but it is absent from the working tree and sparse configuration excludes it, the missing materialization rather than commit content is the likely cause.

**Mitigate · C** — Adjust the configured sparse set deliberately or use a full isolated checkout if required. Do not add a duplicate copy of the tracked path.

**Rollback** — Restore the prior sparse configuration if the expanded paths cause unacceptable runner cost, then use an approved alternative checkout.

**Verify** — Verify the expected path and build output on a fresh pipeline run.

**Prevent** — Test sparse patterns against complete build inputs.

[git-sparse-checkout](https://git-scm.com/docs/git-sparse-checkout)

## Case G423

[G423 · A linked worktree refuses a branch checkout because it is already checked out. What do you do?](../interview-questions/git-scenarios-and-tricky.md#g423)

**Scope** — Identify the existing linked worktree and its owner before modifying anything. A branch already checked out is a safety boundary.

**R** — Run in the identified checkout. Inspect paths, URLs and identity privately; never copy credentials or sensitive output to logs.

```bash
git worktree list --porcelain
git status -sb
git branch -vv
```

**Interpret** — The worktree list reports occupied branch names and checkout paths. A second checkout of an occupied branch is normally refused.

**Mitigate · C** — Use the existing permitted clean checkout, a new branch, or a detached review worktree at the verified SHA; preserve any unique work before cleanup.

**Rollback** — If the alternate checkout is wrong, leave the original worktree unchanged and remove only the clean confirmed disposable checkout.

**Verify** — Verify the correct branch and revision in each worktree, then run tests in the intended directory.

**Prevent** — Use unique branch names and remove finished worktrees through Git rather than filesystem deletion.

[git-worktree](https://git-scm.com/docs/git-worktree)

## Case G424

[G424 · A repository fetch is failing with missing objects or corrupt pack errors. What is your first move?](../interview-questions/git-scenarios-and-tricky.md#g424)

**Scope** — Collect Git error type, affected objects and storage health. Distinguish informational dangling objects from missing or malformed required objects.

**R** — Run in the identified checkout. Inspect paths, URLs and identity privately; never copy credentials or sensitive output to logs.

```bash
git fsck --full
git rev-parse --git-dir
git status --short
```

**Interpret** — Dangling objects can be valid. Missing required objects or malformed hashes indicate a different integrity problem; fsck may be I/O-heavy, so run against a preserved copy when practical.

**Mitigate · C** — Preserve unique local work and obtain a verified good clone or backup. Avoid pruning, manual object deletion or expensive cleanup against the only copy.

**Rollback** — If migration fails preserve the original repository and avoid pruning or destructive repairs.

**Verify** — Verify fsck, refs and known local changes in the rebuilt repository; run tests.

**Prevent** — Maintain tested backups, monitor storage, and avoid unsupported manual object edits.

[git-fsck](https://git-scm.com/docs/git-fsck)

[Home](../README.md) · [Concepts](../interview-questions/git-concepts.md) · [Scenarios and tricky](../interview-questions/git-scenarios-and-tricky.md) · [Debug](../cheatsheets/git.md) · [Speaking guide](../SPEAKING.md)
