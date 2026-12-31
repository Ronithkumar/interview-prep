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

## Expanded interview incident cards

[Concepts](../interview-questions/jenkins.md) · [Scenario practice](../interview-questions/jenkins-scenarios-and-tricky.md)

The earlier production checks above are retained unchanged. The cards below add incident-specific diagnosis and bounded recovery.

Inspect queue reasons, job logs and agent state first. Commands and configuration are diagnostic examples for trusted authorized environments; no live Jenkins controller was used. Avoid executing untrusted Jenkinsfiles or wrappers with secrets and never reveal secret values.

## Find the symptom

- [Jenkins times out before running Maven. What do you do?](#case-jk401)
- [A push succeeds, but Jenkins never starts a build. What would you check?](#case-jk402)
- [A pipeline suddenly builds the wrong Git commit. How do you isolate it?](#case-jk403)
- [An agent is offline but the server itself looks up. What next?](#case-jk404)
- [Several jobs wait for next available executor while active builds finish slowly. How do you respond?](#case-jk405)
- [A queued Kubernetes pod agent never becomes ready. Where do you look?](#case-jk406)
- [A Jenkins build fails during dependency downloads. What is your investigation?](#case-jk407)
- [Build and test appear green, but no test results are archived. What should you do?](#case-jk408)
- [A build fails with an unexpected Java or Maven version. What next?](#case-jk409)
- [An artifact is present in Build but missing in Deploy running on another agent. How do you fix it?](#case-jk410)
- [A deployment runs successfully but production still serves the old version. What do you inspect?](#case-jk411)
- [Two jobs try to deploy to the same environment. What do you do?](#case-jk412)
- [The pipeline leaked a credential in logs. How do you respond?](#case-jk413)
- [A GitHub PR job unexpectedly gets access to release credentials. How do you contain it?](#case-jk414)
- [After a plugin update, several Jenkins jobs stop parsing their Jenkinsfiles. How do you recover?](#case-jk415)
- [The Jenkins controller is slow and builds remain queued. How do you separate causes?](#case-jk416)
- [A controller restarts halfway through a deployment, and the pipeline resumes. Is rerunning safe?](#case-jk417)
- [A build gets stuck waiting for manual approval and uses an executor. How do you improve it?](#case-jk418)
- [A long-running Pipeline was aborted, but the remote deployment is still active. What do you do?](#case-jk419)
- [The controller storage fills up and jobs begin failing. How do you recover safely?](#case-jk420)
- [JCasC reload rejects a controller configuration change. What do you check?](#case-jk421)
- [A Shared Library update breaks several teams' pipelines. How do you limit impact?](#case-jk422)

## Case JK401

[JK401 · Jenkins times out before running Maven. What do you do?](../interview-questions/jenkins-scenarios-and-tricky.md#jk401)

**Scope** — Establish the build cause, requested label, when the timer started and whether Maven was actually invoked. Compare a healthy recent run.

**R/P · Evidence and commands** — Read Queue reason, requested label, nodes and executor state; inspect elapsed time before the first sh log.

**Interpret** — No stage start indicates scheduling/provisioning, not Maven compilation. A busy eligible node suggests capacity; offline suggests launch/monitor investigation.

**Mitigate · C** — I’d check queue reasons, agent labels, executor availability and provisioning logs. If the label changed, I’d restore the intended compatible pool before rerunning a safe stage. Differentiate queue exhaustion, launch errors and a deliberately offline node. A stage timeout may include provisioning time.

**Rollback** — I’d revert the scheduling change if jobs land on an untrusted or incompatible agent.

**Verify** — I’d verify queue time, actual stage start, test reports and artifact identity. I’d alert separately on queue and execution time.

**Prevent** — Monitor pool capacity, labels and time spent waiting separately from Maven execution.

[syntax](https://www.jenkins.io/doc/book/pipeline/syntax/) · [nodes](https://www.jenkins.io/doc/book/managing/nodes/) · [executor starvation](https://www.jenkins.io/doc/book/using/executor-starvation/)

## Case JK402

[JK402 · A push succeeds, but Jenkins never starts a build. What would you check?](../interview-questions/jenkins-scenarios-and-tricky.md#jk402)

**Scope** — Record the commit SHA, repository, branch and push time. Check whether any matching run or indexing event already exists.

**R/P · Evidence and commands** — Compare GitHub delivery request ID and timestamp to Jenkins branch indexing or run cause.

**Interpret** — No matching delivery indicates source configuration or network; accepted event but no job suggests filters, discovery or job policy.

**Mitigate · C** — Open GitHub webhook delivery history and Jenkins job or multibranch events. Compare endpoint, HTTP result, event type, repository mapping, branch discovery and disabled jobs. Check indexing logs if the branch is new. Repair only the confirmed trigger or reachability problem on test scope and replay one authorized event.

**Rollback** — Restore previous trigger configuration if unplanned duplicate builds appear.

**Verify** — One authorized event schedules the intended branch and exact revision; verify subsequent status and timer.

**Prevent** — Keep webhook configuration reviewed, record delivery IDs, and monitor failed events and expected scheduling.

[github](https://plugins.jenkins.io/github/) · [multibranch](https://www.jenkins.io/doc/book/pipeline/multibranch/) · [pipeline as code](https://www.jenkins.io/doc/book/pipeline/pipeline-as-code/)

## Case JK403

[JK403 · A pipeline suddenly builds the wrong Git commit. How do you isolate it?](../interview-questions/jenkins-scenarios-and-tricky.md#jk403)

**Scope** — Pause promotion; record source SHA expected from the event and the output digest actually attached to the build.

**R/P · Evidence and commands** — In workspace run git rev-parse HEAD and git show -s --format=%H HEAD; compare SCM run metadata.

**Interpret** — Mismatch isolates checkout or revision-selection logic; matching SHA shifts attention to generated or stale workspace inputs.

**Mitigate · C** — Check checkout logs and build environment, manual git checkout commands, refspec and PR merge behavior. Compare git rev-parse HEAD after checkout with build metadata. Correct explicit branch checkout or moving-ref use; rebuild only the intended revision and issue fresh artifact evidence.

**Rollback** — Reject wrong artifacts and restore known-good source selection.

**Verify** — Confirm actual checkout SHA, tests and artifact digest match approved source, then promote only if normal gates pass.

**Prevent** — Use checkout scm where appropriate, record immutable source identity and pin artifact references.

[pipeline as code](https://www.jenkins.io/doc/book/pipeline/pipeline-as-code/) · [jenkinsfile](https://www.jenkins.io/doc/book/pipeline/jenkinsfile/) · [multibranch](https://www.jenkins.io/doc/book/pipeline/multibranch/)

## Case JK404

[JK404 · An agent is offline but the server itself looks up. What next?](../interview-questions/jenkins-scenarios-and-tricky.md#jk404)

**Scope** — Find affected jobs and whether other agents remain healthy. Record agent offline reason and launch method.

**R/P · Evidence and commands** — Node log/Offline Cause, df -h and java -version on affected agent via authorized console.

**Interpret** — A reachable host with offline monitor indicates local resource or configuration; connection refusal/auth failure requires protocol-layer evidence.

**Mitigate · C** — Read node offline cause, remoting/log output, controller reachability and Java compatibility. If node monitor reports disk or temp space, identify capacity constraints using bounded read-only checks. If network or authentication failed, verify intended hostname, identity and service logs. Restore the approved connection on a test or isolated node first.

**Rollback** — Leave node offline or drain it if reconnection is unstable or its trust boundary is unclear.

**Verify** — Agent is connected, expected label matches, one smoke job finishes and no unhealthy monitor status persists.

**Prevent** — Alert on delayed/failed provisioning, resource capacity and supported Java/remoting versions.

[using agents](https://www.jenkins.io/doc/book/using/using-agents/) · [nodes](https://www.jenkins.io/doc/book/managing/nodes/) · [viewing logs](https://www.jenkins.io/doc/book/system-administration/viewing-logs/)

## Case JK405

[JK405 · Several jobs wait for next available executor while active builds finish slowly. How do you respond?](../interview-questions/jenkins-scenarios-and-tricky.md#jk405)

**Scope** — Determine affected pool, queue delay, utilization and whether jobs are blocked on human approval or external resource locks.

**R/P · Evidence and commands** — Queue why, busy executors, node labels, latest successful run time, and blocked pipeline stage.

**Interpret** — If every eligible executor is busy, evaluate capacity; if items wait on a lock or nonexistent label, more nodes do not solve root cause.

**Mitigate · C** — Check label eligibility and executor occupancy. Look for long-running agent allocation across input waits, serial bottlenecks and constrained cloud quotas. Use a dedicated compatible pool or move approval outside executor allocation after testing. Increase concurrency only with CPU/memory/I/O and quota headroom.

**Rollback** — Revert new executor count if resource contention worsens run latency or overloads target systems.

**Verify** — Queue delay declines without increased failures, OOM or degraded job duration.

**Prevent** — Track queue p95, provisioning errors and service-side limits; do not hold nodes while waiting for approval.

[nodes](https://www.jenkins.io/doc/book/managing/nodes/) · [executor starvation](https://www.jenkins.io/doc/book/using/executor-starvation/) · [scaling pipeline](https://www.jenkins.io/doc/book/pipeline/scaling-pipeline/)

## Case JK406

[JK406 · A queued Kubernetes pod agent never becomes ready. Where do you look?](../interview-questions/jenkins-scenarios-and-tricky.md#jk406)

**Scope** — Record Jenkins cloud template, pod namespace, expected service account and provisioning timeout; identify whether a pod exists.

**R/P · Evidence and commands** — kubectl get pod -n ci and kubectl describe pod -n ci <agent-pod> (authorized read); Jenkins cloud provision log.

**Interpret** — Pending with FailedScheduling differs from ImagePullBackOff; Running but no remoting handshake isolates controller connection.

**Mitigate · C** — Check Jenkins provisioning log, then authorized kubectl get/describe pod and events. Separate unschedulable resource requests, image pull or admission failures, container startup failures and JNLP/remoting connection. Correct the approved template or quota at the identified boundary, run a safe smoke job.

**Rollback** — Revert template or image and keep workloads on trusted known-good pool.

**Verify** — Pod schedules, containers ready, agent connects, job completes and pod cleanup matches policy.

**Prevent** — Version templates, preflight image accessibility and resource quota, and alert provisioning delay separately.

[kubernetes](https://plugins.jenkins.io/kubernetes/) · [using agents](https://www.jenkins.io/doc/book/using/using-agents/) · [syntax](https://www.jenkins.io/doc/book/pipeline/syntax/)

## Case JK407

[JK407 · A Jenkins build fails during dependency downloads. What is your investigation?](../interview-questions/jenkins-scenarios-and-tricky.md#jk407)

**Scope** — Find first failed Maven artifact coordinate/repository and whether compilation began; record agent identity and recent build input changes.

**R/P · Evidence and commands** — Check first meaningful Maven transfer error and repo endpoint; authorized ./mvnw -v; check DNS and TLS without credentials.

**Interpret** — 401/403 suggests permissions or auth; TLS error suggests trust/routing; timeout may indicate network/repo saturation.

**Mitigate · C** — Compare network/DNS/TLS, Maven mirror/settings and exact dependency with known-good run. Use an authorized disposable agent to confirm toolchain and bounded repository access; do not print secret settings. If one mirror is confirmed unhealthy, use the approved alternative or wait under limited retry policy, not disable checksum verification.

**Rollback** — Restore former mirror configuration if dependency origin or verification changes unexpectedly.

**Verify** — Run Maven verify on exact source, confirm expected reports and artifact digest, and compare download failure rates.

**Prevent** — Pin dependencies where feasible, monitor repository performance and enforce TLS/verification.

[introduction to the lifecycle](https://maven.apache.org/guides/introduction/introduction-to-the-lifecycle.html) · [jenkinsfile](https://www.jenkins.io/doc/book/pipeline/jenkinsfile/) · [workflow durable task step](https://www.jenkins.io/doc/pipeline/steps/workflow-durable-task-step/)

## Case JK408

[JK408 · Build and test appear green, but no test results are archived. What should you do?](../interview-questions/jenkins-scenarios-and-tricky.md#jk408)

**Scope** — Pause promotion and establish expected reports, counts and required unit/integration suites.

**R/P · Evidence and commands** — Inspect target/surefire-reports and target/failsafe-reports on the correct workspace, plus junit configuration and Maven log.

**Interpret** — Missing file may indicate skipped tests, wrong workspace or wrong report glob; empty accepted reports do not prove tests passed.

**Mitigate · C** — Inspect console command and active Maven profiles, Surefire/Failsafe execution and output paths. Verify whether test skipping or allowEmptyResults concealed missing evidence. Correct pipeline or plugin configuration, then force a deliberately failing test in a disposable run to verify the gate.

**Rollback** — Do not promote until required evidence is restored; revert faulty configuration if needed.

**Verify** — Expected XML reports exist, counts make sense, and deliberate failure blocks promotion.

**Prevent** — Set minimum expected evidence and avoid silently allowing missing test reports.

[junit](https://www.jenkins.io/doc/pipeline/steps/junit/) · [jenkinsfile](https://www.jenkins.io/doc/book/pipeline/jenkinsfile/) · [introduction to the lifecycle](https://maven.apache.org/guides/introduction/introduction-to-the-lifecycle.html) · [maven failsafe plugin](https://maven.apache.org/surefire/maven-failsafe-plugin/)

## Case JK409

[JK409 · A build fails with an unexpected Java or Maven version. What next?](../interview-questions/jenkins-scenarios-and-tricky.md#jk409)

**Scope** — Identify exact commit, agent, expected and actual toolchain versions, and scope affected by recent agent image changes.

**R/P · Evidence and commands** — java -version and ./mvnw -v on disposable trusted runner; compare console node and agent image.

**Interpret** — Unexpected JVM or wrapper version identifies incompatible environment; matching versions shifts to dependency or source differences.

**Mitigate · C** — Compare approved node label, agent/container digest, wrapper version and configured JDK and Maven tools. Inspect version output on a disposable trusted workspace, then restore pinned toolchain or compatible label on one test job. Avoid changing global environment before proving regression.

**Rollback** — Revert toolchain or agent configuration if other jobs regress.

**Verify** — Build and required tests pass with expected versions, artifact identity tracked and no incompatible pool chosen.

**Prevent** — Version agent images and build wrappers, run preflight version checks and canary image changes.

[using agents](https://www.jenkins.io/doc/book/using/using-agents/) · [introduction to the lifecycle](https://maven.apache.org/guides/introduction/introduction-to-the-lifecycle.html) · [jenkinsfile](https://www.jenkins.io/doc/book/pipeline/jenkinsfile/)

## Case JK410

[JK410 · An artifact is present in Build but missing in Deploy running on another agent. How do you fix it?](../interview-questions/jenkins-scenarios-and-tricky.md#jk410)

**Scope** — Identify producing run, actual artifact name/digest, stage agent/workspace and whether any transfer was configured.

**R/P · Evidence and commands** — Compare stage node name, pwd, artifact/archive record and sha256sum of the expected local file.

**Interpret** — Different workspaces with no transfer indicate missing handoff; wrong hash indicates wrong artifact or altered bytes.

**Mitigate · C** — Inspect archive or stash steps and their globs. Verify artifact was present before transfer, if stash name exists in this run, and whether stage workspace is different. Use explicit stash/unstash for bounded small output or fetch recorded artifact by immutable reference for larger outputs. Fail before deploying a guessed file.

**Rollback** — Stop promotion if identity or digest differs; restore previous transfer method only if proven correct.

**Verify** — Deploy stage retrieves exactly recorded artifact and verifies digest on destination, then health checks pass in disposable flow.

**Prevent** — Design build/promotion contract with immutable artifact URI/digest and retention separate from ephemeral workspaces.

[workflow basic steps](https://www.jenkins.io/doc/pipeline/steps/workflow-basic-steps/) · [core](https://www.jenkins.io/doc/pipeline/steps/core/) · [jenkinsfile](https://www.jenkins.io/doc/book/pipeline/jenkinsfile/)

## Case JK411

[JK411 · A deployment runs successfully but production still serves the old version. What do you inspect?](../interview-questions/jenkins-scenarios-and-tricky.md#jk411)

**Scope** — Stop further promotion; record expected artifact digest, target, request routing and last deployment event.

**R/P · Evidence and commands** — Compare CI artifact digest, target host/version endpoint and approved systemctl status service data.

**Interpret** — Correct artifact but old process suggests activation; correct process but old client response suggests routing or caching.

**Mitigate · C** — Check that the correct digest reached the intended host/service, which instance and process currently serves, and routing weights or cached content. Compare deployment log with service start time and actual runtime version. Correct the identified service or route using approved procedure, not a blind restart.

**Rollback** — Restore known compatible version or previous routing if health worsens; consider external state and migrations.

**Verify** — Verify every intended replica's version or digest and representative client transaction; monitor errors and latency.

**Prevent** — Record deployment state transitions and live version checks; use immutable artifact identity.

[fingerprints](https://www.jenkins.io/doc/book/using/fingerprints/) · [jenkinsfile](https://www.jenkins.io/doc/book/pipeline/jenkinsfile/) · [core](https://www.jenkins.io/doc/pipeline/steps/core/)

## Case JK412

[JK412 · Two jobs try to deploy to the same environment. What do you do?](../interview-questions/jenkins-scenarios-and-tricky.md#jk412)

**Scope** — Pause new promotion and determine whether either deployment made external changes. Identify jobs and artifact versions.

**R/P · Evidence and commands** — Read lock owners/waiters and deployment IDs; compare target's actual deployed version.

**Interpret** — Overlapping locks or lack of shared keys identifies serialization gap; verify no older queued release overwrites newer.

**Mitigate · C** — Read queue/stage logs and target state. Use an approved Lockable Resources lock on shared environment and disable same-job concurrency where suitable. Recheck intended current release after waiting; don't just rerun older artifact. If conflicting partial changes occurred, reconcile with deployment owner before starting another run.

**Rollback** — Do not force-unlock until active owner and target are known; restore compatible state if needed.

**Verify** — Exactly one authorized rollout changes the target at a time, and final identity follows approved order.

**Prevent** — Use environment-specific locks, idempotent deployment operations and stale-release checks.

[syntax](https://www.jenkins.io/doc/book/pipeline/syntax/) · [lockable resources](https://plugins.jenkins.io/lockable-resources/)

## Case JK413

[JK413 · The pipeline leaked a credential in logs. How do you respond?](../interview-questions/jenkins-scenarios-and-tricky.md#jk413)

**Scope** — Assume exposure until scope is established. Stop affected job and contact security owner; identify credential and authorized users of logs without copying the value.

**R/P · Evidence and commands** — Inspect affected run ID, binding scope, agent trust and audit logs with values redacted.

**Interpret** — Masking gaps or interpolation can expose secrets; confirm exposure scope and reset affected identity before continuing.

**Mitigate · C** — Revoke or rotate the affected secret, inspect log access and downstream credential use via authorized records, preserve necessary restricted evidence and remove unsafe tracing/interpolation. Review credential scope and trust of agents or PR code before restoring release workflow.

**Rollback** — Do not restore compromised credentials. Disable job until safe replacement and controls are verified.

**Verify** — Old credential rejected, replacement works only for intended scope, exposure path fixed, and evidence handled under incident policy.

**Prevent** — Restrict untrusted builds, use short-lived scoped credentials, avoid shell tracing and archive of secret files.

[credentials binding](https://www.jenkins.io/doc/pipeline/steps/credentials-binding/) · [jenkinsfile](https://www.jenkins.io/doc/book/pipeline/jenkinsfile/) · [securing org folders and multibranch pipelines](https://www.jenkins.io/doc/book/security/securing-org-folders-and-multibranch-pipelines/)

## Case JK414

[JK414 · A GitHub PR job unexpectedly gets access to release credentials. How do you contain it?](../interview-questions/jenkins-scenarios-and-tricky.md#jk414)

**Scope** — Disable risky release access for the affected untrusted job and record PR/revision, job type and credentials scope.

**R/P · Evidence and commands** — Inspect job branch source config, credential scope and agent labels; use dummy credentials in controlled test.

**Interpret** — A trusted secret bound during user-controlled code execution is unsafe independently of logs.

**Mitigate · C** — Review branch-source trust policy and whether PR code can control Jenkinsfile or test scripts. Look for shared global credentials, SCM identity misuse and shared agents. Rotate anything potentially accessible and isolate PR build credentials and agent pools. Validate behavior in synthetic fork or test repository with dummy identities.

**Rollback** — Do not re-enable risky credential visibility pending security review.

**Verify** — Untrusted PR jobs cannot obtain release credentials, while reviewed release pipeline uses only needed permissions.

**Prevent** — Separate trust zones and credential scopes; review trusted libraries and job configuration permissions.

[securing org folders and multibranch pipelines](https://www.jenkins.io/doc/book/security/securing-org-folders-and-multibranch-pipelines/) · [credentials binding](https://www.jenkins.io/doc/pipeline/steps/credentials-binding/) · [controller isolation](https://www.jenkins.io/doc/book/security/controller-isolation/)

## Case JK415

[JK415 · After a plugin update, several Jenkins jobs stop parsing their Jenkinsfiles. How do you recover?](../interview-questions/jenkins-scenarios-and-tricky.md#jk415)

**Scope** — Record affected jobs, first parse error and exact Jenkins core/plugin changes. Keep production promotion paused.

**R/P · Evidence and commands** — Inspect Manage Jenkins installed-plugin versions/dependency errors; controller log and first Jenkinsfile error.

**Interpret** — Multiple jobs failing same unknown step after update suggests plugin/dependency issue; a single branch failure may be source syntax.

**Mitigate · C** — Compare plugin dependencies and compatibility notes, check node and controller logs, and reproduce failure with same plugin versions in a disposable controller. Use supported rollback or forward-compatible fix after confirming backup restoration path. Avoid downloading arbitrary versions from untrusted locations.

**Rollback** — Return to the last known compatible set using documented procedure if approved and validated.

**Verify** — Representative Declarative and Scripted pipelines parse and run safely with expected stages and reports.

**Prevent** — Pin plugin sets, rehearse upgrades with realistic test jobs and inventory dependencies.

[plugins](https://www.jenkins.io/doc/book/managing/plugins/) · [development](https://www.jenkins.io/doc/book/pipeline/development/) · [backing up](https://www.jenkins.io/doc/book/system-administration/backing-up/)

## Case JK416

[JK416 · The Jenkins controller is slow and builds remain queued. How do you separate causes?](../interview-questions/jenkins-scenarios-and-tricky.md#jk416)

**Scope** — Measure whether UI/API latency coincides with queue wait or agent run failures; identify healthy vs affected pools.

**R/P · Evidence and commands** — Read queue reason/executor state and controller health metrics/logs; compare stash sizes/retention patterns.

**Interpret** — Controller-wide API delay with available agents suggests controller bottleneck; one pool only suggests eligibility/provisioning.

**Mitigate · C** — Inspect controller memory, CPU, disk and logs, queue reasons, agent pool state and recent artifact/stash or Groovy changes. Determine whether pressure is controller-side orchestration or a specific agent pool. Reduce nonessential work or shift large artifacts outside Jenkins with reviewed configuration; add capacity only once measured.

**Rollback** — Revert capacity/tuning changes if errors or loss of recovery guarantees worsen.

**Verify** — Controller latency, queue delay and representative pipeline health return within thresholds; no new failed releases.

**Prevent** — Alert on queue and controller resource trends and enforce retention/stash strategy.

[scaling pipeline](https://www.jenkins.io/doc/book/pipeline/scaling-pipeline/) · [nodes](https://www.jenkins.io/doc/book/managing/nodes/) · [viewing logs](https://www.jenkins.io/doc/book/system-administration/viewing-logs/) · [executor starvation](https://www.jenkins.io/doc/book/using/executor-starvation/)

## Case JK417

[JK417 · A controller restarts halfway through a deployment, and the pipeline resumes. Is rerunning safe?](../interview-questions/jenkins-scenarios-and-tricky.md#jk417)

**Scope** — Freeze further promotion and determine whether the external target operation finished, partially completed or did not start.

**R/P · Evidence and commands** — Read run/stage history and trusted target deployment status/identity from independent source.

**Interpret** — Completed external effect plus incomplete Jenkins metadata requires reconciliation rather than duplicate apply.

**Mitigate · C** — Inspect deployment ID, external service current state and pipeline resumed step. Use the release system's idempotency and reconciliation mechanism, not automatic retries. If target reached approved digest with checks, continue verification; otherwise recover or roll forward under release policy.

**Rollback** — Return to last compatible artifact only if migration/state supports it; stop if unclear.

**Verify** — Exactly the approved deployment exists once, current artifact and service behavior match, no duplicate or partial actions.

**Prevent** — Use idempotent operations, durable deployment IDs, explicit recovery and restart failure tests.

[pipeline](https://www.jenkins.io/doc/book/pipeline/) · [scaling pipeline](https://www.jenkins.io/doc/book/pipeline/scaling-pipeline/) · [workflow basic steps](https://www.jenkins.io/doc/pipeline/steps/workflow-basic-steps/) · [aborting a build](https://www.jenkins.io/doc/book/using/aborting-a-build/)

## Case JK418

[JK418 · A build gets stuck waiting for manual approval and uses an executor. How do you improve it?](../interview-questions/jenkins-scenarios-and-tricky.md#jk418)

**Scope** — Confirm run is awaiting input and whether an executor/workspace is still allocated; identify blocked jobs and approval policy.

**R/P · Evidence and commands** — Inspect stage waiting state and node executor list; test known approval/abort paths in disposable run.

**Interpret** — Waiting state with busy executor indicates node context held across approval; no allocation after refactor demonstrates improvement.

**Mitigate · C** — Move the approval boundary outside a node allocation or use the Declarative input directive before stage agent allocation. Show artifact digest and environment to authorized approvers, set timeout, and revalidate deployment identity afterwards. Implement in a disposable Pipeline and test both approval and abort.

**Rollback** — Restore prior gate if new placement skips required steps or weakens authorization.

**Verify** — Awaiting approval consumes no build executor; authorized approval continues correct stage and stale/aborted run cannot deploy.

**Prevent** — Design approvals independent of resource ownership and monitor waiting versus execution time.

[pipeline input step](https://www.jenkins.io/doc/pipeline/steps/pipeline-input-step/) · [syntax](https://www.jenkins.io/doc/book/pipeline/syntax/) · [workflow durable task step](https://www.jenkins.io/doc/pipeline/steps/workflow-durable-task-step/)

## Case JK419

[JK419 · A long-running Pipeline was aborted, but the remote deployment is still active. What do you do?](../interview-questions/jenkins-scenarios-and-tricky.md#jk419)

**Scope** — Determine whether the remote process, queued request or rollout continues; prevent next promotion.

**R/P · Evidence and commands** — Compare build abort timestamp with target job ID, active operations and live service identity.

**Interpret** — Abort status proves Jenkins stopped waiting, not that every remote side effect stopped.

**Mitigate · C** — Inspect Jenkins abort status and target deployment operation separately. Use target owner's documented cancellation or safe completion procedure if necessary; never assume interrupt forwarded to all remote descendants. Reconcile partial changes, release lock only once no conflicting work remains, and verify external state.

**Rollback** — Choose known compatible rollback or forward recovery based on target's actual state.

**Verify** — No unintended remote operation remains; live identity and service checks match agreed recovery target.

**Prevent** — Use bounded operations with IDs, independent cancellation semantics and recovery checks.

[aborting a build](https://www.jenkins.io/doc/book/using/aborting-a-build/) · [workflow durable task step](https://www.jenkins.io/doc/pipeline/steps/workflow-durable-task-step/) · [workflow basic steps](https://www.jenkins.io/doc/pipeline/steps/workflow-basic-steps/)

## Case JK420

[JK420 · The controller storage fills up and jobs begin failing. How do you recover safely?](../interview-questions/jenkins-scenarios-and-tricky.md#jk420)

**Scope** — Identify affected filesystem and whether blocks or inodes are exhausted. Pause nonessential builds to reduce pressure.

**R/P · Evidence and commands** — df -h; df -i; scoped du -xhd 1 on verified path (costly scan only when safe), lsof +L1 with policy approval.

**Interpret** — Block versus inode pressure dictates investigation; large retained archives call for reviewed retention, not arbitrary deletions.

**Mitigate · C** — Read df -h / df -i, bounded directory usage and Jenkins retention/artifact metrics. Compare workspace and build archive growth; investigate open deleted files if relevant. Preserve build metadata and required release artifacts. Use approved retention cleanup or expand capacity with owner and backup checks, not rm -rf on unknown paths.

**Rollback** — Stop cleanup if audit or release recovery data would be lost; use capacity expansion where safer.

**Verify** — Free capacity and inodes recover; representative jobs and archive retrieval succeed.

**Prevent** — Define build and artifact retention, external artifact storage and capacity alerts.

[backing up](https://www.jenkins.io/doc/book/system-administration/backing-up/) · [core](https://www.jenkins.io/doc/pipeline/steps/core/) · [scaling pipeline](https://www.jenkins.io/doc/book/pipeline/scaling-pipeline/) · [viewing logs](https://www.jenkins.io/doc/book/system-administration/viewing-logs/)

## Case JK421

[JK421 · JCasC reload rejects a controller configuration change. What do you check?](../interview-questions/jenkins-scenarios-and-tricky.md#jk421)

**Scope** — Record exact configuration revision and reload error; determine whether any partial configuration changed.

**R/P · Evidence and commands** — Compare config diff and redacted reload/validation output on test controller with installed versions.

**Interpret** — Parsing errors differ from schema/plugin errors or missing secret sources; validate correct layer.

**Mitigate · C** — Validate YAML and JCasC schema against matching core and plugins in isolated controller. Look for missing environment variables or secrets without logging values, renamed plugin attributes and merge conflicts. If live state is affected, restore approved previous config and verify representative jobs before reopening deployments.

**Rollback** — Do not proceed with unreviewed partially applied config; use documented restore path.

**Verify** — Configuration validation passes, intended settings are effective, authentication/permissions and smoke builds behave correctly.

**Prevent** — Version and test JCasC changes, protect secrets and review compatibility before reload.

[configuration as code](https://plugins.jenkins.io/configuration-as-code/) · [plugins](https://www.jenkins.io/doc/book/managing/plugins/) · [backing up](https://www.jenkins.io/doc/book/system-administration/backing-up/)

## Case JK422

[JK422 · A Shared Library update breaks several teams' pipelines. How do you limit impact?](../interview-questions/jenkins-scenarios-and-tricky.md#jk422)

**Scope** — Find library version each run loaded, affected project scope and whether deployment was involved.

**R/P · Evidence and commands** — Check console library loading revision and first stack trace; compare shared library ref with dependency history.

**Interpret** — Shared failure pattern with same loaded library SHA supports regression; branch-specific error may be caller misuse.

**Mitigate · C** — Compare last healthy library API with failing version; reproduce one representative pipeline in safe context. Pin affected projects to prior known compatible library revision where approved, or revert library change through reviewed branch. Avoid editing individual jobs indiscriminately. Test new version against representative consumers.

**Rollback** — Revert pin/change if resolution alters unintended trust or compatibility.

**Verify** — Affected representative pipelines pass with recorded library version; unrelated teams unaffected and releases gated.

**Prevent** — Publish versioned library releases with compatibility tests, changelog and ownership.

[shared libraries](https://www.jenkins.io/doc/book/pipeline/shared-libraries/) · [development](https://www.jenkins.io/doc/book/pipeline/development/) · [script approval](https://www.jenkins.io/doc/book/managing/script-approval/)
