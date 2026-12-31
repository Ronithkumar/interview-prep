# Builds and artifacts · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/build-tools.md) · [Scenarios](../interview-questions/build-tools-scenarios-and-tricky.md) · [Safety guide](README.md)

Inspect logs and existing files first. Maven diagnostic goals may resolve plugins, write cache entries and run project-related build logic; use only approved trusted projects and isolated build environments. Never dump effective settings or tokens into shared logs. Publishing, cache removal and configuration changes require appropriate authorization.

## Find the symptom

- [The build is green but no integration tests ran. What next?](#case-bt401)
- [Maven cannot download dependencies in CI but works locally. What do you check?](#case-bt402)
- [A new dependency upgrade causes NoSuchMethodError at runtime. How do you respond?](#case-bt403)
- [The same Git commit produces different JAR checksums on two agents. What next?](#case-bt404)
- [An artifact publish receives HTTP 409 or 403. What would you do?](#case-bt405)
- [The pipeline became much slower after cache eviction. How do you troubleshoot?](#case-bt406)
- [npm ci fails after a developer changes package.json. What next?](#case-bt407)
- [The promoted binary digest differs from the tested binary digest. What next?](#case-bt408)
- [A module passes locally but fails in a clean reactor build. What next?](#case-bt409)

## Case BT401

[BT401 · The build is green but no integration tests ran. What next?](../interview-questions/build-tools-scenarios-and-tricky.md#bt401)

**Scope** — I would stop publication and compare the intended integration-test inventory with the reports from this run.

**R/C · Evidence and commands** — Read archived build log, POM and target/failsafe-reports; compare mvn help:active-profiles and effective POM in a clean workspace.

**Interpret** — Missing reports or zero tests identifies a discovery or binding issue; inspect the first changed input.

**Mitigate · C** — Inspect active profiles, test includes, Failsafe executions and CI command. Require explicit expected test counts. Confirm discovery by introducing a deliberately failing fixture in a disposable branch, then remove it and rerun.

**Rollback** — Revert the plugin or profile change, keeping publication paused if tests remain undiscovered.

**Verify** — A known failing integration fixture blocks the build; a passing run records expected tests and archives its reports.

**Prevent** — Require positive execution evidence for critical suites.

[maven failsafe plugin](https://maven.apache.org/surefire/maven-failsafe-plugin/) · [maven help plugin](https://maven.apache.org/plugins/maven-help-plugin/)

## Case BT402

[BT402 · Maven cannot download dependencies in CI but works locally. What do you check?](../interview-questions/build-tools-scenarios-and-tricky.md#bt402)

**Scope** — Identify the artifact coordinate, repository URL, failing stage and whether the local machine only succeeds on a cache hit.

**R/C · Evidence and commands** — Review build log, effective-settings locally with secrets redacted, and repository health; use authorized connectivity probes.

**Interpret** — Resolution error may be authentication, missing artifact, TLS, proxy, offline cache or repository policy; distinguish them.

**Mitigate · C** — Check the first resolution error, mirror mappings, proxy, TLS trust and permissions from the actual agent. Compare effective settings without revealing credentials. If the approved mirror is missing an artifact, ask the repository owner to restore access rather than bypass its policy.

**Rollback** — Revert only the proven bad repository setting and retain the approved mirror.

**Verify** — The same coordinate resolves from the approved repository in a fresh isolated agent cache.

**Prevent** — Monitor mirror availability and validate clean-agent builds.

[guide multiple repositories](https://maven.apache.org/guides/mini/guide-multiple-repositories.html) · [settings](https://maven.apache.org/settings.html) · [guide mirror settings](https://maven.apache.org/guides/mini/guide-mirror-settings.html)

## Case BT403

[BT403 · A new dependency upgrade causes NoSuchMethodError at runtime. How do you respond?](../interview-questions/build-tools-scenarios-and-tricky.md#bt403)

**Scope** — Contain the bad release and capture the missing class and method plus actual runtime artifact identity.

**R/C · Evidence and commands** — mvn dependency:tree; jar tf artifact.jar; compare archived dependency graphs.

**Interpret** — Compilation may have used different classes from runtime due to scopes, packaging or loading order.

**Mitigate · C** — Compare runtime classpath and dependency:tree against good build; look for conflicting library versions. Inspect packaged JAR contents and align versions through management or explicit compatible dependencies. Exercise the failing code path before promotion.

**Rollback** — Re-promote the last compatible verified artifact if runtime/data contracts permit.

**Verify** — Reproduce the original request with the candidate and verify no linkage error and expected behavior.

**Prevent** — Run dependency alignment checks and representative integration tests.

[introduction to dependency mechanism](https://maven.apache.org/guides/introduction/introduction-to-dependency-mechanism.html) · [tree mojo](https://maven.apache.org/plugins/maven-dependency-plugin/tree-mojo.html)

## Case BT404

[BT404 · The same Git commit produces different JAR checksums on two agents. What next?](../interview-questions/build-tools-scenarios-and-tricky.md#bt404)

**Scope** — Hold promotion of the unverified rebuild and compare the original and candidate outputs in isolated workspaces.

**R/C · Evidence and commands** — java -version; mvn -version; sha256sum artifact.jar; jar tf artifact.jar; compare manifests and entry metadata.

**Interpret** — Archive timestamps can differ even if entry data matches; compare bytes and metadata separately.

**Mitigate · C** — Verify JDK, Maven, plugin versions and resolved dependencies, then compare archive content and metadata. Check generated timestamps, locale and environment-specific inputs. Reproduce using a pinned toolchain and deterministic timestamp configuration where supported.

**Rollback** — Use the original known artifact for promotion if it remains trusted, rather than arbitrary replacement.

**Verify** — Two independent clean rebuilds with controlled inputs produce the same digest or any remaining difference is explicitly explained.

**Prevent** — Record build environment and check deterministic output.

[guide reproducible builds](https://maven.apache.org/guides/mini/guide-reproducible-builds.html) · [wrapper](https://maven.apache.org/tools/wrapper/)

## Case BT405

[BT405 · An artifact publish receives HTTP 409 or 403. What would you do?](../interview-questions/build-tools-scenarios-and-tricky.md#bt405)

**Scope** — Stop retrying and identify whether a release coordinate already exists, the destination is wrong, or the identity lacks permission.

**R/C · Evidence and commands** — Review sanitized publisher log and repository metadata; compare expected version and digest via authorized artifact API.

**Interpret** — A generic status is not a diagnosis; verify whether the requested release coordinate and policy match.

**Mitigate · C** — Read the server's response body and publishing metadata; status codes depend on the repository. Validate distributionManagement and matching server ID. If a release already exists, compare digest and reuse it only if it is the approved artifact. Make changed output a new authorized version.

**Rollback** — Correct an invalid configuration; never overwrite existing releases or weaken repository permissions.

**Verify** — The expected artifact is present with a verified digest and release metadata, with no unexpected coordinate overwritten.

**Prevent** — Enforce unique versions, immutable releases and least-privilege publish identity.

[maven deploy plugin](https://maven.apache.org/plugins/maven-deploy-plugin/) · [settings](https://maven.apache.org/settings.html)

## Case BT406

[BT406 · The pipeline became much slower after cache eviction. How do you troubleshoot?](../interview-questions/build-tools-scenarios-and-tricky.md#bt406)

**Scope** — Measure how much time is spent downloading dependencies versus executing build tasks.

**R/C · Evidence and commands** — Compare CI timestamps, dependency download and task execution logs, cache key/input changes.

**Interpret** — Separate slow resolution from compute bottleneck and avoid blanket cache deletion.

**Mitigate · C** — Compare cold and warm runs for the same inputs. Check cache keys, restore hit/miss and repository latency. Reintroduce caching only with appropriate trusted keys and correct invalidation; don't skip tests to repair performance.

**Rollback** — Remove the new cache configuration if it produces inconsistent output or mixes trust boundaries.

**Verify** — Cold build passes, warm build restores expected entries and outputs remain valid.

**Prevent** — Track cold and warm time and protect trusted cache writers.

[build_cache](https://docs.gradle.org/current/userguide/build_cache.html) · [guide multiple repositories](https://maven.apache.org/guides/mini/guide-multiple-repositories.html)

## Case BT407

[BT407 · npm ci fails after a developer changes package.json. What next?](../interview-questions/build-tools-scenarios-and-tricky.md#bt407)

**Scope** — Keep release blocked and check the precise manifest or lock inconsistency before changing the runner.

**R/C · Evidence and commands** — git diff -- package.json package-lock.json .npmrc; node --version; npm --version; inspect npm ci error.

**Interpret** — Lock mismatch and incompatible install flags are different problems from registry access.

**Mitigate · C** — Compare package.json, package-lock.json and project .npmrc. Match Node/npm versions and lock-generation flags. Regenerate and review the lockfile in a trusted development workflow and commit both files together when intended. Rerun normal npm ci on a clean agent.

**Rollback** — Revert the dependency change if it cannot be safely resolved.

**Verify** — npm ci passes from a clean isolated workspace using committed lockfile without modifying it.

**Prevent** — Review lockfile changes and pin runner versions.

[npm ci](https://docs.npmjs.com/cli/commands/npm-ci/) · [package lock json](https://docs.npmjs.com/cli/configuring-npm/package-lock-json/)

## Case BT408

[BT408 · The promoted binary digest differs from the tested binary digest. What next?](../interview-questions/build-tools-scenarios-and-tricky.md#bt408)

**Scope** — Pause release immediately and establish expected tested digest, selected release identifier and source of the discrepancy.

**R/C · Evidence and commands** — sha256sum artifact.jar; compare authenticated manifest, build ID and repository digest.

**Interpret** — Equal version strings do not imply equal bytes; unexpected mismatch requires investigation.

**Mitigate · C** — Trace artifact upload, repository version and deployment fetch. Validate provenance and digest against authenticated expected metadata. Determine whether rebuild, wrong selection or tampering occurred, and escalate an unexplained integrity mismatch as a security issue. Promote only the approved artifact.

**Rollback** — Keep or restore the previously authorized digest; do not declare an unexplained different binary equivalent.

**Verify** — The candidate fetched by the deployment stage has the identical expected digest and trusted provenance.

**Prevent** — Bind promotion and approvals to immutable digest rather than name alone.

[provenance](https://slsa.dev/spec/v1.1/provenance) · [guide reproducible builds](https://maven.apache.org/guides/mini/guide-reproducible-builds.html)

## Case BT409

[BT409 · A module passes locally but fails in a clean reactor build. What next?](../interview-questions/build-tools-scenarios-and-tricky.md#bt409)

**Scope** — Capture the failed module, dependency coordinate and selected reactor project set.

**R/C · Evidence and commands** — mvn -pl service -am verify in a disposable workspace; review dependency tree.

**Interpret** — If clean reactor fails but a warmed cache succeeds, investigate hidden local artifacts or inconsistent versions.

**Mitigate · C** — Inspect whether a library was implicitly supplied by an old local install. Run the selected module with required reactor dependencies in a disposable clean cache; verify explicit dependencies, module declarations and reactor ordering. Fix the build graph rather than relying on developer state.

**Rollback** — Revert the incorrect dependency or project selection change, not unrelated cache contents.

**Verify** — The full reactor builds in a clean workspace and targeted build follows its documented module dependency selection.

**Prevent** — Add clean multi-module verification and explicit direct dependencies.

[guide multiple modules](https://maven.apache.org/guides/mini/guide-multiple-modules.html) · [introduction to dependency mechanism](https://maven.apache.org/guides/introduction/introduction-to-dependency-mechanism.html)
