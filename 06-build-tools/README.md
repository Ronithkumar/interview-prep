# Builds and artifacts

[Home](../README.md) · [Answer strategy](../SPEAKING.md) · [Safety](../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**Why does a pipeline use Maven verify?**

I’d use verify when I need the lifecycle through package, integration-test handling and verification. The actual checks depend on which plugins and goals the project binds. I’d inspect reports before claiming coverage.

## Intermediate

P1 · Decision follow-up

**When do you publish an artifact?**

I’d promote an immutable artifact after checks pass. Rebuilding per environment can introduce new dependency or toolchain differences.

## Advanced

P2 · Trade-off follow-up

**Why separate integration-test and verify?**

Failsafe can record failures during integration tests and let teardown run before verify reports the failure. Calling just the integration-test phase can miss cleanup and verification.

## Scenario

P0 · Original practice incident

**The build is green but no integration tests ran. What next?**

I’d compare the active profile, test names and bound goals against a known run. I’d correct discovery and require evidence of expected tests.

**Rollback** — I’d revert the plugin change and keep publication paused if tests remain undiscovered.

**Result I’d verify** — I’d inject a failing fixture, confirm the build blocks, then verify a passing run and archive its reports.

## Tricky

P1 · Challenge the assumption

**Does package imply every test ran?**

No. Later phases and disabled or unmatched tests can make that assumption false.

## Debugging

**R** — Inspect the POM, activated profiles, target/surefire-reports and target/failsafe-reports. Distinguish zero tests from successful tests.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X6](https://maven.apache.org/guides/introduction/introduction-to-the-lifecycle.html) · [Y26](https://maven.apache.org/surefire/maven-failsafe-plugin/)

- [Introduction to the Build Lifecycle – Maven](https://maven.apache.org/guides/introduction/introduction-to-the-lifecycle.html)
- [Introduction – Maven Failsafe Plugin](https://maven.apache.org/surefire/maven-failsafe-plugin/)

- [Related round · YAML and JSON](../06-build-tools/configuration/README.md)

---

[YAML and JSON](../06-build-tools/configuration/README.md)
