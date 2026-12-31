# Builds and artifacts · 15 scenario and tricky questions

[Home](../README.md) · [Concepts](build-tools.md) · [Debug](../cheatsheets/build-tools.md) · [Speaking guide](../SPEAKING.md)

Practice these hypothetical incidents as first-person reasoning. Do not claim the incidents as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Lifecycle, tests and reactor](#topic-1) · 5 questions · [Scenarios](#bt401) / [Tricky questions](#bt501)
- [2. Resolution, dependencies and package locks](#topic-2) · 4 questions · [Scenarios](#bt402) / [Tricky questions](#bt505)
- [3. Artifact identity and publication](#topic-3) · 5 questions · [Scenarios](#bt404) / [Tricky questions](#bt504)
- [4. Build performance and caching](#topic-4) · 1 questions · [Scenarios](#bt406)

<a name="topic-1"></a>
## 1. Lifecycle, tests and reactor

**Scenarios**

<a name="bt401"></a>
### 1. The build is green but no integration tests ran. What next?

**Situation and task**

I would stop publication and compare the intended integration-test inventory with the reports from this run.

**Action**

Inspect active profiles, test includes, Failsafe executions and CI command. Require explicit expected test counts. Confirm discovery by introducing a deliberately failing fixture in a disposable branch, then remove it and rerun.

**Result to verify**

A known failing integration fixture blocks the build; a passing run records expected tests and archives its reports.

**Rollback boundary**

Revert the plugin or profile change, keeping publication paused if tests remain undiscovered.

**Follow-up — Is exit zero enough?**

No; zero discovered tests can still produce success.

**Prevent recurrence**

Require positive execution evidence for critical suites.

[Commands and interpretation](../cheatsheets/build-tools.md#case-bt401)

*References:* P0 · Original scenario · [maven failsafe plugin](https://maven.apache.org/surefire/maven-failsafe-plugin/) · [maven help plugin](https://maven.apache.org/plugins/maven-help-plugin/)

<a name="bt409"></a>
### 2. A module passes locally but fails in a clean reactor build. What next?

**Situation and task**

Capture the failed module, dependency coordinate and selected reactor project set.

**Action**

Inspect whether a library was implicitly supplied by an old local install. Run the selected module with required reactor dependencies in a disposable clean cache; verify explicit dependencies, module declarations and reactor ordering. Fix the build graph rather than relying on developer state.

**Result to verify**

The full reactor builds in a clean workspace and targeted build follows its documented module dependency selection.

**Rollback boundary**

Revert the incorrect dependency or project selection change, not unrelated cache contents.

**Follow-up — What does -am do?**

Also make required reactor projects for selected modules.

**Prevent recurrence**

Add clean multi-module verification and explicit direct dependencies.

[Commands and interpretation](../cheatsheets/build-tools.md#case-bt409)

*References:* P0 · Original scenario · [guide multiple modules](https://maven.apache.org/guides/mini/guide-multiple-modules.html) · [introduction to dependency mechanism](https://maven.apache.org/guides/introduction/introduction-to-dependency-mechanism.html)

**Tricky questions**

<a name="bt501"></a>
### 3. Does package imply every test ran?

**Interview answer**

No. Packaging runs goals bound through that lifecycle phase. Integration tests can be bound to later phases, or tests may be skipped, unmatched or not configured. A successful packaging job is not enough to assert test coverage. I inspect reports from the expected suites and run a deliberate failing fixture when verifying that a quality gate actually blocks publication.

**Follow-up — Does verify guarantee every test?**

No; it also depends on actual plugin bindings and discovery.

*References:* P1 · Documentation-based · [introduction to the lifecycle](https://maven.apache.org/guides/introduction/introduction-to-the-lifecycle.html) · [maven failsafe plugin](https://maven.apache.org/surefire/maven-failsafe-plugin/) · [skipping tests](https://maven.apache.org/surefire/maven-surefire-plugin/examples/skipping-tests.html)

<a name="bt502"></a>
### 4. Is Maven install the same as application deployment?

**Interview answer**

No. Maven install copies the project's artifact to the local Maven repository for other local builds. Maven deploy publishes Maven artifacts to a configured remote repository. Neither automatically runs an application in production. A separate deployment workflow selects the approved artifact and handles environment configuration, rollout and functional verification.

**Follow-up — What should a normal validation job run?**

Typically verify, depending on the project and pipeline contract.

*References:* P1 · Documentation-based · [introduction to the lifecycle](https://maven.apache.org/guides/introduction/introduction-to-the-lifecycle.html) · [maven deploy plugin](https://maven.apache.org/plugins/maven-deploy-plugin/)

<a name="bt503"></a>
### 5. Does -DskipTests mean tests are not compiled?

**Interview answer**

Generally skipTests skips executing tests while compiling them still occurs; maven.test.skip is honored by common compiler, Surefire and Failsafe plugins to skip test compilation/execution. Exact behavior depends on plugin versions and configuration. I prefer to verify actual logs and reports and never use either flag merely to turn an unexpected test failure green.

**Follow-up — Can Failsafe be skipped separately?**

It supports its own skipITs option.

*References:* P1 · Documentation-based · [skipping tests](https://maven.apache.org/surefire/maven-surefire-plugin/examples/skipping-tests.html) · [maven surefire plugin](https://maven.apache.org/surefire/maven-surefire-plugin/)

<a name="topic-2"></a>
## 2. Resolution, dependencies and package locks

**Scenarios**

<a name="bt402"></a>
### 6. Maven cannot download dependencies in CI but works locally. What do you check?

**Situation and task**

Identify the artifact coordinate, repository URL, failing stage and whether the local machine only succeeds on a cache hit.

**Action**

Check the first resolution error, mirror mappings, proxy, TLS trust and permissions from the actual agent. Compare effective settings without revealing credentials. If the approved mirror is missing an artifact, ask the repository owner to restore access rather than bypass its policy.

**Result to verify**

The same coordinate resolves from the approved repository in a fresh isolated agent cache.

**Rollback boundary**

Revert only the proven bad repository setting and retain the approved mirror.

**Follow-up — What if HTTP 401 appears?**

Check authentication, ID matching and token validity; do not paste tokens into logs.

**Prevent recurrence**

Monitor mirror availability and validate clean-agent builds.

[Commands and interpretation](../cheatsheets/build-tools.md#case-bt402)

*References:* P0 · Original scenario · [guide multiple repositories](https://maven.apache.org/guides/mini/guide-multiple-repositories.html) · [settings](https://maven.apache.org/settings.html) · [guide mirror settings](https://maven.apache.org/guides/mini/guide-mirror-settings.html)

<a name="bt403"></a>
### 7. A new dependency upgrade causes NoSuchMethodError at runtime. How do you respond?

**Situation and task**

Contain the bad release and capture the missing class and method plus actual runtime artifact identity.

**Action**

Compare runtime classpath and dependency:tree against good build; look for conflicting library versions. Inspect packaged JAR contents and align versions through management or explicit compatible dependencies. Exercise the failing code path before promotion.

**Result to verify**

Reproduce the original request with the candidate and verify no linkage error and expected behavior.

**Rollback boundary**

Re-promote the last compatible verified artifact if runtime/data contracts permit.

**Follow-up — Would mvn clean fix it?**

Only if stale outputs were the cause; version conflict needs a dependency fix.

**Prevent recurrence**

Run dependency alignment checks and representative integration tests.

[Commands and interpretation](../cheatsheets/build-tools.md#case-bt403)

*References:* P0 · Original scenario · [introduction to dependency mechanism](https://maven.apache.org/guides/introduction/introduction-to-dependency-mechanism.html) · [tree mojo](https://maven.apache.org/plugins/maven-dependency-plugin/tree-mojo.html)

<a name="bt407"></a>
### 8. npm ci fails after a developer changes package.json. What next?

**Situation and task**

Keep release blocked and check the precise manifest or lock inconsistency before changing the runner.

**Action**

Compare package.json, package-lock.json and project .npmrc. Match Node/npm versions and lock-generation flags. Regenerate and review the lockfile in a trusted development workflow and commit both files together when intended. Rerun normal npm ci on a clean agent.

**Result to verify**

npm ci passes from a clean isolated workspace using committed lockfile without modifying it.

**Rollback boundary**

Revert the dependency change if it cannot be safely resolved.

**Follow-up — Should CI run npm install to fix it automatically?**

No; that would hide unreviewed resolution changes.

**Prevent recurrence**

Review lockfile changes and pin runner versions.

[Commands and interpretation](../cheatsheets/build-tools.md#case-bt407)

*References:* P0 · Original scenario · [npm ci](https://docs.npmjs.com/cli/commands/npm-ci/) · [package lock json](https://docs.npmjs.com/cli/configuring-npm/package-lock-json/)

**Tricky questions**

<a name="bt505"></a>
### 9. Can Maven dependencyManagement silently add a library to a project?

**Interview answer**

Dependency management supplies managed information when a dependency is actually declared or encountered; it is not the same as the dependencies section. Importing a BOM aligns versions but does not make all of its managed artifacts direct dependencies. I review effective POM and the graph if the resulting runtime classpath is unexpected.

**Follow-up — Where do you add the actual library?**

Declare it in dependencies as required by the consuming code.

*References:* P1 · Documentation-based · [introduction to dependency mechanism](https://maven.apache.org/guides/introduction/introduction-to-dependency-mechanism.html) · [pom](https://maven.apache.org/pom.html)

<a name="topic-3"></a>
## 3. Artifact identity and publication

**Scenarios**

<a name="bt404"></a>
### 10. The same Git commit produces different JAR checksums on two agents. What next?

**Situation and task**

Hold promotion of the unverified rebuild and compare the original and candidate outputs in isolated workspaces.

**Action**

Verify JDK, Maven, plugin versions and resolved dependencies, then compare archive content and metadata. Check generated timestamps, locale and environment-specific inputs. Reproduce using a pinned toolchain and deterministic timestamp configuration where supported.

**Result to verify**

Two independent clean rebuilds with controlled inputs produce the same digest or any remaining difference is explicitly explained.

**Rollback boundary**

Use the original known artifact for promotion if it remains trusted, rather than arbitrary replacement.

**Follow-up — Is a matching commit enough?**

No; commit identity doesn't cover external inputs or build tooling.

**Prevent recurrence**

Record build environment and check deterministic output.

[Commands and interpretation](../cheatsheets/build-tools.md#case-bt404)

*References:* P0 · Original scenario · [guide reproducible builds](https://maven.apache.org/guides/mini/guide-reproducible-builds.html) · [wrapper](https://maven.apache.org/tools/wrapper/)

<a name="bt405"></a>
### 11. An artifact publish receives HTTP 409 or 403. What would you do?

**Situation and task**

Stop retrying and identify whether a release coordinate already exists, the destination is wrong, or the identity lacks permission.

**Action**

Read the server's response body and publishing metadata; status codes depend on the repository. Validate distributionManagement and matching server ID. If a release already exists, compare digest and reuse it only if it is the approved artifact. Make changed output a new authorized version.

**Result to verify**

The expected artifact is present with a verified digest and release metadata, with no unexpected coordinate overwritten.

**Rollback boundary**

Correct an invalid configuration; never overwrite existing releases or weaken repository permissions.

**Follow-up — Is 409 always duplicate release?**

No; use the repository's error details to identify the conflict.

**Prevent recurrence**

Enforce unique versions, immutable releases and least-privilege publish identity.

[Commands and interpretation](../cheatsheets/build-tools.md#case-bt405)

*References:* P0 · Original scenario · [maven deploy plugin](https://maven.apache.org/plugins/maven-deploy-plugin/) · [settings](https://maven.apache.org/settings.html)

<a name="bt408"></a>
### 12. The promoted binary digest differs from the tested binary digest. What next?

**Situation and task**

Pause release immediately and establish expected tested digest, selected release identifier and source of the discrepancy.

**Action**

Trace artifact upload, repository version and deployment fetch. Validate provenance and digest against authenticated expected metadata. Determine whether rebuild, wrong selection or tampering occurred, and escalate an unexplained integrity mismatch as a security issue. Promote only the approved artifact.

**Result to verify**

The candidate fetched by the deployment stage has the identical expected digest and trusted provenance.

**Rollback boundary**

Keep or restore the previously authorized digest; do not declare an unexplained different binary equivalent.

**Follow-up — Can we rerun tests on the new one?**

Only after integrity and origin are understood and the new artifact enters the approved release process.

**Prevent recurrence**

Bind promotion and approvals to immutable digest rather than name alone.

[Commands and interpretation](../cheatsheets/build-tools.md#case-bt408)

*References:* P0 · Original scenario · [provenance](https://slsa.dev/spec/v1.1/provenance) · [guide reproducible builds](https://maven.apache.org/guides/mini/guide-reproducible-builds.html)

**Tricky questions**

<a name="bt504"></a>
### 13. Does a lockfile guarantee a secure and reproducible build?

**Interview answer**

No. A lockfile constrains dependency resolution, while reproducibility also depends on toolchain, execution environment, timestamps and other build inputs. The locked dependency could also contain a vulnerability. I require integrity checks, review of dependency changes and trusted build execution, then compare artifact digests for independent controlled builds where reproducibility is required.

**Follow-up — Do locks help?**

Yes, they reduce uncontrolled version changes and make the dependency set reviewable.

*References:* P1 · Documentation-based · [package lock json](https://docs.npmjs.com/cli/configuring-npm/package-lock-json/) · [dependency_locking](https://docs.gradle.org/current/userguide/dependency_locking.html) · [guide reproducible builds](https://maven.apache.org/guides/mini/guide-reproducible-builds.html)

<a name="bt506"></a>
### 14. Can a trusted digest be replaced by a matching artifact filename?

**Interview answer**

No. File names and semantic versions are logical identifiers and can be reused accidentally or maliciously. A verified digest ties approval to exact bytes. I verify against authenticated expected metadata and verify provenance as required. A digest calculated only from the downloaded untrusted file without trusted comparison is not useful for deciding whether it is the approved output.

**Follow-up — Can two identical files use different names?**

Yes; their bytes can still have the same digest.

*References:* P1 · Documentation-based · [provenance](https://slsa.dev/spec/v1.1/provenance) · [guide reproducible builds](https://maven.apache.org/guides/mini/guide-reproducible-builds.html)

<a name="topic-4"></a>
## 4. Build performance and caching

**Scenarios**

<a name="bt406"></a>
### 15. The pipeline became much slower after cache eviction. How do you troubleshoot?

**Situation and task**

Measure how much time is spent downloading dependencies versus executing build tasks.

**Action**

Compare cold and warm runs for the same inputs. Check cache keys, restore hit/miss and repository latency. Reintroduce caching only with appropriate trusted keys and correct invalidation; don't skip tests to repair performance.

**Result to verify**

Cold build passes, warm build restores expected entries and outputs remain valid.

**Rollback boundary**

Remove the new cache configuration if it produces inconsistent output or mixes trust boundaries.

**Follow-up — What if cache hit is fast but tests missing?**

Correctness wins; verify expected test execution or trusted test-cache semantics.

**Prevent recurrence**

Track cold and warm time and protect trusted cache writers.

[Commands and interpretation](../cheatsheets/build-tools.md#case-bt406)

*References:* P0 · Original scenario · [build_cache](https://docs.gradle.org/current/userguide/build_cache.html) · [guide multiple repositories](https://maven.apache.org/guides/mini/guide-multiple-repositories.html)

## Labs

All labs use synthetic data or a disposable local project; do not publish artifacts or run unfamiliar project scripts with credentials.

### Lab 1. Artifact digest and archive metadata

From the repository root run the fixture below. It constructs archives with fixed contents and timestamps, then changes metadata and contents separately. Compare checksums and explain why the checksum may change even if the extracted payload is identical. The fixture uses Python ZIP archives as a model of archive structure, not Maven-built JARs.

```bash
python3 tools/check_build_artifacts.py
```

### Lab 2. Strict npm lockfile contract

The same fixture uses npm if installed, in an isolated workspace with an empty dependency graph, install scripts disabled and offline mode. It generates a lockfile, runs npm ci, then changes the manifest and checks that installation fails without changing the lockfile. An uncached dependency may fail resolution before npm emits a lock mismatch; do not infer a particular error code.

### Lab 3. Unit and integration gate (not run in this environment)

In a disposable Maven project with reviewed Surefire and Failsafe plugin bindings, create a passing unit test and an integration test that initially fails. Compare package and verify outcomes and actual test reports. Confirm teardown occurs before verification where the workflow configures teardown. Correct the fixture and rerun verify. This requires a JDK, Maven and vetted build dependencies; never use production credentials or publish the test artifact.

[Home](../README.md) · [Concepts](build-tools.md) · [Scenarios and tricky](build-tools-scenarios-and-tricky.md) · [Debug](../cheatsheets/build-tools.md)
