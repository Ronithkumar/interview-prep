# Jenkins · production checks

[Interview round](../interview-questions/jenkins.md) · [Home](../README.md) · [Safety and rollback](README.md)

[Queue](#queue) · [Build](#build) · [Deployment](#deployment)

## Queue

**R** Start with job, build number, triggering event, branch and commit. If there is no build, compare the webhook delivery status with the trigger filter. A successful webhook response alone may not schedule the expected branch. For queued builds read the queue cause, requested label, online agents and executor capacity. A stage timeout can include provisioning.

**C** Restore the last approved trigger or compatible label on a test job, never an arbitrary privileged runner. Restore the previous rule if duplicate runs appear. Verify one event creates one intended build and queue time recovers.

## Build

**R** Locate the first failing stage and earliest meaningful error. Compare the agent toolchain, workspace, artifact repository and active Maven profile. Avoid printing environment variables. Separate dependency download failure, compilation, unit test failure and missing integration reports.

**P** On a trusted disposable runner with no deploy credentials, `./mvnw -v` identifies the wrapper-selected toolchain. A wrapper can download and execute code. Review the source first. Inspect archived Surefire and Failsafe results and expected test counts.

**C** Revert a confirmed toolchain regression on one agent. Keep publication closed if results are incomplete. Verify a passing build and a deliberately failing test. Avoid repeated retries of deterministic failures.

## Deployment

**R** Trace source SHA → immutable artifact digest → target → deployment event → live version. If authentication fails, inspect credential binding names and scope privately. If the deployment succeeded but users see old behavior, compare actual running digests and routing weights.

**C** Stop further promotion on an identity mismatch or partial migration. Revert through a known-compatible release path and reconcile external writes. Verify application behavior from the intended client and confirm that failed builds cannot promote. [Bash failure propagation](../interview-questions/bash-scenarios-and-tricky.md#b402)

## Technical reading

- [Pipeline](https://www.jenkins.io/doc/book/pipeline/)
- [Pipeline Syntax](https://www.jenkins.io/doc/book/pipeline/syntax/)
- [Using credentials](https://www.jenkins.io/doc/book/using/using-credentials/)
- [Using a Jenkinsfile](https://www.jenkins.io/doc/book/pipeline/jenkinsfile/)
- [Managing Nodes](https://www.jenkins.io/doc/book/managing/nodes/)
- [Introduction to the Build Lifecycle – Maven](https://maven.apache.org/guides/introduction/introduction-to-the-lifecycle.html)
- [Introduction – Maven Failsafe Plugin](https://maven.apache.org/surefire/maven-failsafe-plugin/)
