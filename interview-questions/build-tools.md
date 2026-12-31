# Builds and artifacts · 24 interview questions

<!-- expanded-subject: build-tools -->

[Home](../README.md) · [Scenarios and tricky](build-tools-scenarios-and-tricky.md) · [Debug](../cheatsheets/build-tools.md) · [Speaking guide](../SPEAKING.md)

Start with Maven lifecycle and dependencies. Then trace the exact artifact from the build through testing and publication. The Gradle and npm section introduces related CI build contracts without assuming they work identically.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](build-tools-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/build-tools.md).
- [1. Maven fundamentals and lifecycle](#topic-1) · 7 questions · [Basic](#bt102) / [Intermediate](#bt206) / [Advanced](#bt301)
- [2. Dependencies, repositories and build graphs](#topic-2) · 10 questions · [Basic](#bt106) / [Intermediate](#bt202) / [Advanced](#bt307)
- [3. Artifacts, reproducibility and supply chain](#topic-3) · 5 questions · [Intermediate](#bt201) / [Advanced](#bt302)
- [4. Node and Gradle build contracts](#topic-4) · 2 questions · [Intermediate](#bt209) / [Advanced](#bt306)

<a name="topic-1"></a>
## 1. Maven fundamentals and lifecycle

**Basic**

<a name="bt102"></a>
### 1. What is Maven and what does a POM contain?

**Interview answer**

Maven is a Java-oriented build and dependency management tool. The POM describes project coordinates, packaging, dependencies, plugins and related configuration. Maven resolves dependencies and invokes plugin goals across lifecycle phases. I can use one version-controlled POM and wrapper to establish a predictable build contract for developer machines and build agents rather than maintaining a different collection of shell commands for each environment.

**Follow-up — What does POM mean?**

Project Object Model.

*References:* P0 · Documentation-based · [pom](https://maven.apache.org/pom.html) · [introduction to the lifecycle](https://maven.apache.org/guides/introduction/introduction-to-the-lifecycle.html)

<a name="bt103"></a>
### 2. Explain the default, clean and site lifecycles.

**Interview answer**

The default lifecycle produces and distributes artifacts, the clean lifecycle removes outputs from previous builds, and site generates project documentation. Each is a separate sequence of phases. Running package advances the default lifecycle through package, while clean package runs the clean lifecycle first. I normally select the phase that matches the pipeline's intended output rather than automatically running install or deploy.

**Follow-up — Do all lifecycle phases run when one goal is invoked?**

Not necessarily; invoking a plugin goal directly is different from requesting a lifecycle phase.

*References:* P0 · Original on a reported topic · [introduction to the lifecycle](https://maven.apache.org/guides/introduction/introduction-to-the-lifecycle.html) · [E47](../research/INTERVIEW-EXPERIENCES.md#e47)

<a name="bt104"></a>
### 3. What is a plugin goal versus a lifecycle phase?

**Interview answer**

A phase is a named build milestone, such as compile or test. A goal is an operation supplied by a plugin. Maven binds goals to phases through packaging and configured plugin executions. For example, the compiler plugin compiles sources and Surefire executes unit tests. I inspect bindings when a build looks successful but a step never ran, because the phase name alone does not guarantee a particular goal's execution.

**Follow-up — What does dependency:tree run?**

A specific goal of the dependency plugin.

*References:* P0 · Original on a reported topic · [introduction to the lifecycle](https://maven.apache.org/guides/introduction/introduction-to-the-lifecycle.html) · [pom](https://maven.apache.org/pom.html) · [E47](../research/INTERVIEW-EXPERIENCES.md#e47)

<a name="bt105"></a>
### 4. Differentiate compile, test, package, install and deploy.

**Interview answer**

Compile turns source into compiled output. Test normally runs unit tests, package produces the distributable artifact, install places it in the local Maven repository and deploy publishes it to a configured remote Maven repository. Requesting a phase normally executes earlier phases in that lifecycle. In CI I stop at verify until quality gates pass; publishing is an explicit stage to an approved destination.

**Follow-up — Does Maven deploy start an application server?**

No; it distributes Maven artifacts.

*References:* P0 · Original on a reported topic · [introduction to the lifecycle](https://maven.apache.org/guides/introduction/introduction-to-the-lifecycle.html) · [maven deploy plugin](https://maven.apache.org/plugins/maven-deploy-plugin/) · [E47](../research/INTERVIEW-EXPERIENCES.md#e47)

<a name="basic"></a>
<a name="bt101"></a>
### 5. Why does a pipeline use Maven verify?

**Interview answer**

I use verify when a pipeline needs the build lifecycle through packaging, integration-test handling and final verification. Maven runs the preceding default lifecycle phases when I request verify, but checks are determined by packaging and plugin configuration. For a Spring Boot service I would inspect unit and integration reports and block artifact promotion when expected tests are missing. Verify is a useful goal, not proof that every test ran.

**Follow-up — What about clean?**

It belongs to a separate lifecycle; use clean verify for a clean build when appropriate.

*References:* P0 · Original on a reported topic · [introduction to the lifecycle](https://maven.apache.org/guides/introduction/introduction-to-the-lifecycle.html) · [maven failsafe plugin](https://maven.apache.org/surefire/maven-failsafe-plugin/) · [E47](../research/INTERVIEW-EXPERIENCES.md#e47)

**Intermediate**

<a name="bt206"></a>
### 6. How do Surefire and Failsafe differ?

**Interview answer**

Surefire commonly executes unit tests in the test phase. Failsafe is designed for integration testing, normally bound to integration-test and verify. Its separation lets teardown run before test failures are reported as a failed verification. I check the project's configured bindings and naming patterns rather than assuming every class runs. Both reports should be collected and checked by CI.

**Follow-up — Can they run other test types?**

Yes; actual providers, includes and phase bindings are configurable.

*References:* P0 · Documentation-based · [maven surefire plugin](https://maven.apache.org/surefire/maven-surefire-plugin/) · [maven failsafe plugin](https://maven.apache.org/surefire/maven-failsafe-plugin/)

**Advanced**

<a name="advanced"></a>
<a name="bt301"></a>
### 7. Why separate integration-test and verify?

**Interview answer**

Failsafe can record integration-test failures instead of failing immediately so post-integration-test cleanup can run before verify reports failures. I invoke verify for the full configured workflow, not integration-test alone. The distinction matters when starting test databases or service fixtures, because skipping cleanup can leave resources behind and skipping verification can falsely allow an artifact through a pipeline.

**Follow-up — What if cleanup fails?**

Treat it as a build failure and ensure the test environment has bounded teardown.

*References:* P0 · Documentation-based · [maven failsafe plugin](https://maven.apache.org/surefire/maven-failsafe-plugin/) · [introduction to the lifecycle](https://maven.apache.org/guides/introduction/introduction-to-the-lifecycle.html)

<a name="topic-2"></a>
## 2. Dependencies, repositories and build graphs

**Basic**

<a name="bt106"></a>
### 8. What is an artifact and how is it identified?

**Interview answer**

An artifact is a build output used by another stage or consumer, such as a JAR or WAR. Maven identifies it by group ID, artifact ID, version and artifact type, optionally classifier. For deployment I retain metadata relating its exact bytes to commit and build identifiers. A readable version helps humans but the digest verifies the bytes actually selected for promotion.

**Follow-up — What is a classifier?**

It distinguishes variants, for example sources or tests.

*References:* P0 · Documentation-based · [pom](https://maven.apache.org/pom.html) · [introduction to dependency mechanism](https://maven.apache.org/guides/introduction/introduction-to-dependency-mechanism.html)

<a name="bt107"></a>
### 9. What are Maven local, remote and central repositories?

**Interview answer**

The local repository caches resolved artifacts and stores artifacts installed by local builds. Remote repositories serve dependencies and plugins over configured connections; Central is Maven's default public remote repository. Companies often direct resolution through an internal manager to enforce access and reduce repeated downloads. I distinguish dependency-resolution repositories from the publication destination and avoid adding ad-hoc public repositories to fix a restricted build.

**Follow-up — Does deleting the local repository fix every resolution failure?**

No; inspect the effective route, artifact version, credentials and upstream first.

*References:* P0 · Documentation-based · [introduction to dependency mechanism](https://maven.apache.org/guides/introduction/introduction-to-dependency-mechanism.html) · [guide multiple repositories](https://maven.apache.org/guides/mini/guide-multiple-repositories.html) · [settings](https://maven.apache.org/settings.html)

<a name="bt108"></a>
### 10. What is a SNAPSHOT versus a release version?

**Interview answer**

A snapshot denotes an evolving development version; remote snapshots may resolve to timestamped builds changed over time. A release version is intended to be stable, and repository policy should prohibit replacement. For production I promote an approved release artifact and retain its checksum. I avoid using mutable snapshots as production dependencies unless an explicit exceptional process captures exactly what was resolved.

**Follow-up — Does a release label guarantee bytes never change?**

Only when enforced by repository policy and verified by digest.

*References:* P0 · Documentation-based · [pom](https://maven.apache.org/pom.html) · [introduction to dependency mechanism](https://maven.apache.org/guides/introduction/introduction-to-dependency-mechanism.html)

**Intermediate**

<a name="bt202"></a>
### 11. What do Maven dependency scopes mean?

**Interview answer**

Scopes control how dependencies appear in compile, runtime and test contexts, and whether they propagate. Compile is the usual default; provided expects another environment to supply the dependency, runtime is needed when running but not compiling, and test is limited to testing. I verify the actual packaged runtime classpath; a scope mistake can produce a build that compiles but fails inside the deployed artifact.

**Follow-up — What about import?**

It applies to a dependency of type pom in dependencyManagement.

*References:* P1 · Documentation-based · [introduction to dependency mechanism](https://maven.apache.org/guides/introduction/introduction-to-dependency-mechanism.html)

<a name="bt203"></a>
### 12. How does Maven resolve conflicting transitive dependencies?

**Interview answer**

Maven generally chooses the version nearest the project in the dependency graph when competing transitive versions occur, with declaration order deciding ties at the same depth. Explicit dependency management can control versions. I inspect the dependency tree, establish which library needs the incompatible version and fix management or exclusions based on compatibility tests. Randomly adding an exclusion may remove a dependency required at runtime.

**Follow-up — Which command helps?**

mvn dependency:tree; filter with includes if needed.

*References:* P1 · Documentation-based · [introduction to dependency mechanism](https://maven.apache.org/guides/introduction/introduction-to-dependency-mechanism.html) · [tree mojo](https://maven.apache.org/plugins/maven-dependency-plugin/tree-mojo.html)

<a name="bt204"></a>
### 13. How do dependencyManagement, parent POM and BOM differ?

**Interview answer**

A parent POM can supply inherited project configuration. Dependency management declares version or scope defaults for dependencies without automatically including ordinary dependencies in every child. A BOM is a POM typically imported into dependency management to align related versions. I use a centrally maintained BOM to keep related libraries compatible and still explicitly declare what each service directly uses.

**Follow-up — Does importing a BOM import its build plugins?**

No; an imported dependency-management BOM is not equivalent to inheriting a parent POM.

*References:* P1 · Documentation-based · [introduction to dependency mechanism](https://maven.apache.org/guides/introduction/introduction-to-dependency-mechanism.html) · [pom](https://maven.apache.org/pom.html)

<a name="bt205"></a>
### 14. How do you diagnose a Maven profile issue?

**Interview answer**

Profiles can alter the effective project, and activation may depend on properties, settings, OS or explicit selection. When CI differs from my local build I compare the active profiles, effective POM and actual command-line properties. I check whether plugin executions or dependencies changed and avoid committing secrets to the profile configuration. I then reproduce with the intended profile on an isolated build.

**Follow-up — Which commands?**

mvn help:active-profiles and mvn help:effective-pom.

*References:* P1 · Documentation-based · [maven help plugin](https://maven.apache.org/plugins/maven-help-plugin/) · [settings](https://maven.apache.org/settings.html)

<a name="bt207"></a>
### 15. How do you configure Maven on a CI agent without exposing credentials?

**Interview answer**

I use the project wrapper, a pinned JDK and controlled repository settings, then inject scoped credentials using the CI secret system. Maven associates server credentials with repository or mirror IDs. I avoid printing full settings, command-line secrets or debug logs containing authorization headers. The job should resolve dependencies using approved HTTPS endpoints and publish only from a trusted release workflow.

**Follow-up — What if the mirror changed?**

Inspect effective settings and approved repository policy without making credential values public.

*References:* P0 · Documentation-based · [settings](https://maven.apache.org/settings.html) · [guide mirror settings](https://maven.apache.org/guides/mini/guide-mirror-settings.html) · [wrapper](https://maven.apache.org/tools/wrapper/)

<a name="bt208"></a>
### 16. What is Maven reactor build order?

**Interview answer**

The reactor collects selected modules, orders them based on their relationships and builds them. In a multi-module repository an upstream library may have to be built before a service that uses it. For a targeted build I can use project selection with also-make for required reactor dependencies. I verify the resulting dependency tree and don't rely on old artifacts installed locally to simulate a complete build.

**Follow-up — Does module listing determine every dependency ordering?**

No; reactor relationships drive order, with listed order only relevant where other constraints do not decide.

*References:* P1 · Documentation-based · [guide multiple modules](https://maven.apache.org/guides/mini/guide-multiple-modules.html) · [pom](https://maven.apache.org/pom.html)

**Advanced**

<a name="bt307"></a>
### 17. How do you avoid partially published multi-module releases?

**Interview answer**

A multi-module build may publish artifacts before a later module fails if deployment happens individually. I prefer a staging repository or publication workflow that requires all modules and checks to pass before the release set is promoted. Maven Deploy Plugin can defer deployment with deployAtEnd depending on configuration and version, but remote atomicity requires repository support. I verify the complete module set and its metadata before making it consumable.

**Follow-up — Is deployAtEnd an atomic remote transaction?**

No; publication can still fail while uploading.

*References:* P1 · Documentation-based · [maven deploy plugin](https://maven.apache.org/plugins/maven-deploy-plugin/) · [guide multiple modules](https://maven.apache.org/guides/mini/guide-multiple-modules.html)

<a name="topic-3"></a>
## 3. Artifacts, reproducibility and supply chain

**Intermediate**

<a name="intermediate"></a>
<a name="bt201"></a>
### 18. When do you publish an artifact?

**Interview answer**

I publish an immutable artifact after the required quality and security checks pass. I associate it with the commit, dependency information and build provenance, then consume that same digest as it moves through environments. Rebuilding per environment can change dependencies, toolchain or generated content, making testing less meaningful. Publishing to a controlled staging repository can happen earlier if promotion remains gated.

**Follow-up — How do you roll back?**

Select a previously verified compatible artifact; handle data and configuration separately.

*References:* P0 · Documentation-based · [introduction to the lifecycle](https://maven.apache.org/guides/introduction/introduction-to-the-lifecycle.html) · [provenance](https://slsa.dev/spec/v1.1/provenance)

**Advanced**

<a name="bt302"></a>
### 19. What makes a build reproducible?

**Interview answer**

A reproducible build is one where independent builds from the specified source and build inputs can yield identical artifact bytes. I pin toolchains and plugins, resolve controlled dependencies and remove nondeterministic timestamps and environment-dependent output. In a clean isolated rebuild I compare the digest with the approved reference. Build reproducibility and repeatedly installing the same dependency graph are related but are not identical guarantees.

**Follow-up — Can a nondeterministic build still be promoted safely?**

Promote the original verified immutable bytes; separately improve reproducibility.

*References:* P1 · Documentation-based · [guide reproducible builds](https://maven.apache.org/guides/mini/guide-reproducible-builds.html) · [wrapper](https://maven.apache.org/tools/wrapper/) · [dependency_locking](https://docs.gradle.org/current/userguide/dependency_locking.html) · [package lock json](https://docs.npmjs.com/cli/configuring-npm/package-lock-json/)

<a name="bt303"></a>
### 20. How do build caching and artifact repositories differ?

**Interview answer**

A build cache reuses outputs or downloaded dependencies to speed up work; an artifact repository retains published deliverables with metadata and access policy. A cache can be evicted without breaking a correct pipeline. I key cached outputs by relevant inputs, isolate untrusted jobs and ensure a cache miss still produces a valid build. For deployment I retrieve the promoted artifact, not an arbitrary matching cache entry.

**Follow-up — What if tests are cached?**

Make sure the cache contract covers test inputs and risk policy; verify required test evidence.

*References:* P1 · Documentation-based · [build_cache](https://docs.gradle.org/current/userguide/build_cache.html) · [guide multiple repositories](https://maven.apache.org/guides/mini/guide-multiple-repositories.html) · [maven deploy plugin](https://maven.apache.org/plugins/maven-deploy-plugin/)

<a name="bt304"></a>
### 21. What are SBOM, provenance and a checksum?

**Interview answer**

A checksum identifies artifact bytes and detects modifications against a trusted expected value. An SBOM describes components in the software, while build provenance records information about its origin and build procedure. These are complementary evidence. In a release process I link all three to the artifact digest and validate their source or signature under the organization's trust policy before promotion.

**Follow-up — Does a checksum prove who built it?**

No; an authenticated expected digest or signed provenance is needed to establish trust.

*References:* P1 · Documentation-based · [provenance](https://slsa.dev/spec/v1.1/provenance) · [overview](https://cyclonedx.org/specification/overview/)

<a name="bt305"></a>
### 22. How do you manage mutable dependencies and supply-chain risk?

**Interview answer**

I resolve dependencies from approved repositories, lock versions where supported and avoid dynamic ranges or uncontrolled snapshots in release builds. I also review lockfile changes, verify integrity and scan known vulnerabilities with context. For build plugins and scripts I enforce least privilege because they execute on agents. I preserve the resolved graph and artifact provenance to support incident investigation.

**Follow-up — Will locking eliminate vulnerabilities?**

No; locked versions can still be compromised or vulnerable and need monitored updates.

*References:* P1 · Documentation-based · [introduction to dependency mechanism](https://maven.apache.org/guides/introduction/introduction-to-dependency-mechanism.html) · [dependency_locking](https://docs.gradle.org/current/userguide/dependency_locking.html) · [package lock json](https://docs.npmjs.com/cli/configuring-npm/package-lock-json/) · [provenance](https://slsa.dev/spec/v1.1/provenance)

<a name="topic-4"></a>
## 4. Node and Gradle build contracts

**Intermediate**

<a name="bt209"></a>
### 23. How is npm ci different from npm install in CI?

**Interview answer**

npm ci requires a compatible existing lockfile, removes an existing node_modules directory and fails rather than updating an inconsistent lockfile. This gives CI a strict dependency installation contract. I pin compatible Node and npm versions, preserve the lockfile and ensure options used to generate it are repeated. Any necessary lifecycle scripts must come from reviewed packages and run in a restricted build environment.

**Follow-up — Does it guarantee identical outputs?**

No; toolchains, scripts, platform-specific packages and external inputs still matter.

*References:* P0 · Documentation-based · [npm ci](https://docs.npmjs.com/cli/commands/npm-ci/) · [package lock json](https://docs.npmjs.com/cli/configuring-npm/package-lock-json/)

**Advanced**

<a name="bt306"></a>
### 24. How would Gradle dependency locking help a pipeline?

**Interview answer**

Gradle dependency locking records resolved versions for configurations where locking is enabled. Later builds can enforce that state rather than changing versions as remote metadata evolves. I treat lockfile updates as reviewed changes and distinguish pinned dependency resolution from Gradle's task output cache. A reproducible build also requires controlled toolchains, settings and deterministic tasks, not just locking.

**Follow-up — How do you update locks?**

Use the project's supported lock update workflow, reviewing the result rather than silently changing it in CI.

*References:* P1 · Documentation-based · [dependency_locking](https://docs.gradle.org/current/userguide/dependency_locking.html) · [build_cache](https://docs.gradle.org/current/userguide/build_cache.html)

## Quick revision

- [Maven verify](#bt101), [phase vs goal](#bt104), [install vs deploy](#bt105)
- [Repository routing](#bt107), [dependency conflict](#bt203), [BOM](#bt204)
- [Surefire vs Failsafe](#bt206), [publish immutable bytes](#bt201), [reproducible build](#bt302)
- [npm ci](#bt209), [dependency locking](#bt306)

## References

Official technical sources retrieved 2026-12-31. [E47](../research/INTERVIEW-EXPERIENCES.md#e47) is a published candidate account; all answers are original.

- [introduction to the lifecycle](https://maven.apache.org/guides/introduction/introduction-to-the-lifecycle.html)
- [introduction to dependency mechanism](https://maven.apache.org/guides/introduction/introduction-to-dependency-mechanism.html)
- [pom](https://maven.apache.org/pom.html)
- [maven failsafe plugin](https://maven.apache.org/surefire/maven-failsafe-plugin/)
- [maven surefire plugin](https://maven.apache.org/surefire/maven-surefire-plugin/)
- [guide reproducible builds](https://maven.apache.org/guides/mini/guide-reproducible-builds.html)
- [wrapper](https://maven.apache.org/tools/wrapper/)
- [guide multiple repositories](https://maven.apache.org/guides/mini/guide-multiple-repositories.html)
- [maven help plugin](https://maven.apache.org/plugins/maven-help-plugin/)
- [tree mojo](https://maven.apache.org/plugins/maven-dependency-plugin/tree-mojo.html)
- [guide configuring maven](https://maven.apache.org/guides/mini/guide-configuring-maven.html)
- [settings](https://maven.apache.org/settings.html)
- [guide multiple modules](https://maven.apache.org/guides/mini/guide-multiple-modules.html)
- [npm ci](https://docs.npmjs.com/cli/commands/npm-ci/)
- [package lock json](https://docs.npmjs.com/cli/configuring-npm/package-lock-json/)
- [dependency_locking](https://docs.gradle.org/current/userguide/dependency_locking.html)
- [build_cache](https://docs.gradle.org/current/userguide/build_cache.html)
- [guide mirror settings](https://maven.apache.org/guides/mini/guide-mirror-settings.html)
- [maven deploy plugin](https://maven.apache.org/plugins/maven-deploy-plugin/)
- [provenance](https://slsa.dev/spec/v1.1/provenance)
- [overview](https://cyclonedx.org/specification/overview/)
- [skipping tests](https://maven.apache.org/surefire/maven-surefire-plugin/examples/skipping-tests.html)

Next: [YAML and JSON](build-tools-configuration.md).

[Home](../README.md) · [Concepts](build-tools.md) · [Scenarios and tricky](build-tools-scenarios-and-tricky.md) · [Debug](../cheatsheets/build-tools.md)
