# AWS delivery services · 31 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/aws-delivery.md) · [Concepts](aws-delivery.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Source, build and artifact diagnosis](#topic-1) · 12 questions · [Scenarios](#ad402) / [Tricky questions](#ad501)
- [2. Deployment target and lifecycle failures](#topic-2) · 11 questions · [Scenarios](#ad401) / [Tricky questions](#ad505)
- [3. Execution control, cross-account/Region and recovery](#topic-3) · 8 questions · [Scenarios](#ad413) / [Tricky questions](#ad503)

<a name="topic-1"></a>
## 1. Source, build and artifact diagnosis

**Scenarios**

<a name="ad402"></a>
### 1. A push to GitHub does not start CodePipeline. How would you debug?

**Situation and task**

An approved commit lands on the expected repository, but pipeline execution is missing.

**Action**

I would confirm the repository, configured source branch, intended automatic change detection and any supported branch/path/tag filters. Then I check the AWS CodeConnections status and source configuration, compare recent execution triggers and verify the commit meets the filter. If authorization expired or a filter was wrong, I restore approved narrow access or correct the intended trigger under change control. I would avoid opening all branches or adding duplicate webhooks.

**Result to verify**

An approved test commit matching the trigger creates one expected execution with the correct source revision.

**Rollback boundary**

Revert the trigger configuration or connection permission change if it starts unwanted executions.

**Follow-up — Can a connection be available while the selected repository is inaccessible?**

Yes; repository authorization and correct configuration are separate.

**Prevent recurrence**

Trigger filter tests, connection health monitoring and one documented change-detection owner.

[Commands and interpretation](../cheatsheets/aws-delivery.md#case-ad402)

*References:* P0 · Original scenario · [action reference CodestarConnectionSource](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodestarConnectionSource.html) · [pipelines triggers](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-triggers.html) · [pipeline requirements](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipeline-requirements.html) · [execution modes](https://docs.aws.amazon.com/codepipeline/latest/userguide/execution-modes.html) · [executions view](https://docs.aws.amazon.com/codepipeline/latest/userguide/executions-view.html) · [get pipeline](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/get-pipeline.html) · [list pipeline executions](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/list-pipeline-executions.html) · [get connection](https://docs.aws.amazon.com/cli/latest/reference/codeconnections/get-connection.html)

<a name="ad403"></a>
### 2. A pipeline starts twice for the same commit. What do you check?

**Situation and task**

Two pipeline executions appear for one intended release; check whether both reference the same revision and source event.

**Action**

I would compare execution IDs, trigger metadata and source revisions, then inspect automatic source change detection and any additional EventBridge or manual trigger. Overlapping filters or multiple triggers may create two valid executions. I would identify the actual cause and correct the approved trigger configuration. If both could deploy to the same target, I first protect production from concurrent releases and verify the provider-side action states.

**Result to verify**

One expected execution starts for the next authorized matching event; deployment order remains correct.

**Rollback boundary**

Restore the prior trigger configuration if proper releases stop starting; retain approval gates while resolving conflict.

**Follow-up — Are two same-revision executions always duplicate bugs?**

No. An authorized manual rerun or separate source-trigger event may intentionally start another run.

**Prevent recurrence**

Versioned event/trigger rules and a deliberate execution mode for shared targets.

[Commands and interpretation](../cheatsheets/aws-delivery.md#case-ad403)

*References:* P0 · Original scenario · [pipelines triggers](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-triggers.html) · [concepts how it works](https://docs.aws.amazon.com/codepipeline/latest/userguide/concepts-how-it-works.html) · [pipeline requirements](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipeline-requirements.html) · [execution modes](https://docs.aws.amazon.com/codepipeline/latest/userguide/execution-modes.html) · [troubleshooting](https://docs.aws.amazon.com/codepipeline/latest/userguide/troubleshooting.html) · [list pipeline executions](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/list-pipeline-executions.html) · [get pipeline execution](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/get-pipeline-execution.html)

<a name="ad404"></a>
### 3. CodeBuild fails before running your first build command. What next?

**Situation and task**

A build fails in provisioning or source download; no compilation output appears.

**Action**

I would read the exact build ID and first failing phase. If provisioning fails, I check the build image, resource configuration, VPC and service-role setup; if source download fails, I check input artifact or repository connection access. I would compare the project configuration with the last successful execution and restore the specific known-good setting. I would not edit application code before the build environment even has it.

**Result to verify**

A newly authorized test build provisions, downloads the intended source and reaches normal build phases.

**Rollback boundary**

Restore prior supported image, compute or networking configuration if the infrastructure change is the cause.

**Follow-up — Would running the app tests locally prove this problem is fixed?**

No. It does not verify the managed build environment's role, image or artifact access.

**Prevent recurrence**

Versioned build projects and a minimal nonproduction provisioning/source test.

[Commands and interpretation](../cheatsheets/aws-delivery.md#case-ad404)

*References:* P0 · Original scenario · [troubleshooting](https://docs.aws.amazon.com/codebuild/latest/userguide/troubleshooting.html) · [build env ref](https://docs.aws.amazon.com/codebuild/latest/userguide/build-env-ref.html) · [setting up service role](https://docs.aws.amazon.com/codebuild/latest/userguide/setting-up-service-role.html) · [vpc support](https://docs.aws.amazon.com/codebuild/latest/userguide/vpc-support.html) · [action reference CodeBuild](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeBuild.html) · [batch get builds](https://docs.aws.amazon.com/cli/latest/reference/codebuild/batch-get-builds.html) · [batch get projects](https://docs.aws.amazon.com/cli/latest/reference/codebuild/batch-get-projects.html)

<a name="ad405"></a>
### 4. CodeBuild fails at npm install after working previously. What do you inspect?

**Situation and task**

A Node.js build begins, but dependency installation fails after an environment or package change.

**Action**

I would read the exact command error and compare source revision, lockfile, selected build image, actual runtime and npm version. I would check whether the package registry is reachable and whether a cache or private dependency authentication changed. If the issue is a dependency mismatch, I fix and test the lockfile/runtime in a new approved revision; if network access failed, fix the specific path. I would not disable certificate verification or ignore the failing command.

**Result to verify**

Clean and normal authorized builds use the intended dependency versions and tests pass; no leaked registry credentials.

**Rollback boundary**

Return to a compatible known-good build image or dependency version if validated; don't promote an untested package.

**Follow-up — Can a cache hide dependency drift?**

Yes. Compare clean and cached behavior under controlled conditions.

**Prevent recurrence**

Pin compatible runtime/dependencies, retain lockfiles and test registry access and cache behavior.

[Commands and interpretation](../cheatsheets/aws-delivery.md#case-ad405)

*References:* P0 · Original scenario · [build spec ref](https://docs.aws.amazon.com/codebuild/latest/userguide/build-spec-ref.html) · [runtime versions](https://docs.aws.amazon.com/codebuild/latest/userguide/runtime-versions.html) · [build env ref](https://docs.aws.amazon.com/codebuild/latest/userguide/build-env-ref.html) · [build caching](https://docs.aws.amazon.com/codebuild/latest/userguide/build-caching.html) · [troubleshooting](https://docs.aws.amazon.com/codebuild/latest/userguide/troubleshooting.html) · [batch get builds](https://docs.aws.amazon.com/cli/latest/reference/codebuild/batch-get-builds.html) · [batch get projects](https://docs.aws.amazon.com/cli/latest/reference/codebuild/batch-get-projects.html) · [filter log events](https://docs.aws.amazon.com/cli/latest/reference/logs/filter-log-events.html)

<a name="ad406"></a>
### 5. CodeBuild cannot push a Docker image to ECR. How do you diagnose it?

**Situation and task**

Build/test completed, but authentication or image upload failed.

**Action**

I would inspect the exact failed ECR/Docker operation and the build's configured service role, registry account/Region, repository and network path. A successful login is not proof of authorization to upload layers or publish the image. If Docker itself failed, I check the environment and whether the supported build method requires privileged mode. I correct only the denied action or verified configuration, never copy static personal credentials into the build.

**Result to verify**

Authorized build publishes the intended unique image/digest and downstream metadata references it, without exposing credentials.

**Rollback boundary**

Remove broad grants or unnecessary privileged settings; retain previously approved image version and stop promotion.

**Follow-up — Does turning on privileged mode fix ECR AccessDenied?**

No. Container privileges and AWS IAM permission are separate.

**Prevent recurrence**

Scoped ECR push role, controlled build environment and artifact digest verification.

[Commands and interpretation](../cheatsheets/aws-delivery.md#case-ad406)

*References:* P0 · Original scenario · [sample docker](https://docs.aws.amazon.com/codebuild/latest/userguide/sample-docker.html) · [setting up service role](https://docs.aws.amazon.com/codebuild/latest/userguide/setting-up-service-role.html) · [build spec ref](https://docs.aws.amazon.com/codebuild/latest/userguide/build-spec-ref.html) · [troubleshooting](https://docs.aws.amazon.com/codebuild/latest/userguide/troubleshooting.html) · [batch get builds](https://docs.aws.amazon.com/cli/latest/reference/codebuild/batch-get-builds.html) · [batch get projects](https://docs.aws.amazon.com/cli/latest/reference/codebuild/batch-get-projects.html) · [filter log events](https://docs.aws.amazon.com/cli/latest/reference/logs/filter-log-events.html)

<a name="ad407"></a>
### 6. CodeBuild says artifact upload failed. What would you check?

**Situation and task**

Tests completed but CodeBuild returns an UPLOAD_ARTIFACTS error or downstream deploy cannot find expected output.

**Action**

I would inspect the actual upload phase and buildspec artifact file patterns and base directory. Then I verify whether the pipeline action output name and project artifact type match, and check permitted S3/KMS access to the intended store. If the artifact exists, I check its layout and metadata privately. A successful compilation can still package nothing or the wrong directory; I fix the artifact contract in a new tested revision.

**Result to verify**

The expected output artifact exists with correct version/checksum and required files; the downstream action consumes it.

**Rollback boundary**

Restore the known-good buildspec or package output path; avoid deleting prior artifacts that may be needed for rollback.

**Follow-up — Does an S3 object ETag always equal the SHA256 of the release?**

No. ETag semantics vary. Use recorded digest or checksum appropriate to the artifact.

**Prevent recurrence**

Artifact-layout test and explicit required file list before upload.

[Commands and interpretation](../cheatsheets/aws-delivery.md#case-ad407)

*References:* P0 · Original scenario · [build spec ref](https://docs.aws.amazon.com/codebuild/latest/userguide/build-spec-ref.html) · [action reference CodeBuild](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeBuild.html) · [welcome introducing artifacts](https://docs.aws.amazon.com/codepipeline/latest/userguide/welcome-introducing-artifacts.html) · [create project](https://docs.aws.amazon.com/codebuild/latest/userguide/create-project.html) · [troubleshooting](https://docs.aws.amazon.com/codebuild/latest/userguide/troubleshooting.html) · [batch get builds](https://docs.aws.amazon.com/cli/latest/reference/codebuild/batch-get-builds.html) · [batch get projects](https://docs.aws.amazon.com/cli/latest/reference/codebuild/batch-get-projects.html) · [head object](https://docs.aws.amazon.com/cli/latest/reference/s3api/head-object.html)

**Tricky questions**

<a name="ad501"></a>
### 7. Does a retry always use the latest source?

**Interview answer**

No. A retry belongs to a specific failed execution, and the relevant source revision and artifacts may be the old ones. I would check the failed action and execution history before retrying. If fixing the issue required changing source code or buildspec, I start a new authorized execution for the reviewed revision instead of retrying and expecting the new commit to appear automatically.

**Follow-up — If the old execution was superseded, can you always retry it?**

No. Retry eligibility depends on execution status and documented restrictions.

*References:* P1 · Documentation-based · [stage retry](https://docs.aws.amazon.com/codepipeline/latest/userguide/stage-retry.html) · [concepts how it works](https://docs.aws.amazon.com/codepipeline/latest/userguide/concepts-how-it-works.html) · [concepts](https://docs.aws.amazon.com/codepipeline/latest/userguide/concepts.html) · [executions view](https://docs.aws.amazon.com/codepipeline/latest/userguide/executions-view.html)

<a name="ad502"></a>
### 8. If CodeBuild is marked Succeeded, is the application definitely ready to deploy?

**Interview answer**

No. Succeeded means CodeBuild completed the configured commands under its success semantics. It does not guarantee meaningful tests ran, artifacts have the right layout, or the app is compatible with production. I check test results, expected artifact files, digest/provenance and approval criteria before deployment. Then I verify actual runtime behavior after promotion.

**Follow-up — Can a script mask a test failure despite a green build?**

Yes. Ignoring exit status or using a failure-tolerant command can hide errors.

*References:* P1 · Documentation-based · [build spec ref](https://docs.aws.amazon.com/codebuild/latest/userguide/build-spec-ref.html) · [test reporting](https://docs.aws.amazon.com/codebuild/latest/userguide/test-reporting.html) · [welcome introducing artifacts](https://docs.aws.amazon.com/codepipeline/latest/userguide/welcome-introducing-artifacts.html) · [action reference CodeBuild](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeBuild.html)

<a name="ad504"></a>
### 9. Can CodeDeploy use any file layout as long as buildspec runs successfully?

**Interview answer**

No. Artifacts must obey the selected deployment provider's contract. For EC2 CodeDeploy an appropriate appspec.yml must be located at the revision root and its referenced files/hooks must exist. ECS and Lambda use their own formats. I validate the final archive or deployment metadata as a build artifact gate rather than only validate the checkout layout.

**Follow-up — Does locating appspec.yml somewhere inside a nested archive always work?**

No. EC2/on-premises expects AppSpec at the revision root.

*References:* P1 · Documentation-based · [build spec ref](https://docs.aws.amazon.com/codebuild/latest/userguide/build-spec-ref.html) · [reference appspec file](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file.html) · [reference appspec file structure files](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file-structure-files.html) · [action reference CodeDeploy](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeDeploy.html)

<a name="ad506"></a>
### 10. Can a build cache guarantee reproducible output?

**Interview answer**

No. Cache can speed downloads but can contain stale data or mismatched dependency versions. Reproducibility requires controlled source, lockfiles, tool/runtime versions and valid build instructions. I would compare clean and cached builds and use an immutable tested artifact for promotion. Caches aren't proof of what was deployed.

**Follow-up — If clearing a cache fixes the build, what do you investigate next?**

Cache key/contents and dependency/runtime consistency, not just permanently disable caching without evidence.

*References:* P1 · Documentation-based · [build caching](https://docs.aws.amazon.com/codebuild/latest/userguide/build-caching.html) · [build spec ref](https://docs.aws.amazon.com/codebuild/latest/userguide/build-spec-ref.html)

<a name="ad511"></a>
### 11. Will CodePipeline automatically start for every new ECR image?

**Interview answer**

Only if the configured ECR source action and its supported change-detection settings match the image update, such as repository and configured tag. An unrelated push may not affect that pipeline. I would verify the actual ECR event and source output metadata and avoid using a mutable tag as proof of the deployed version.

**Follow-up — Does pushing ECR image automatically update ECS tasks without the deployment action?**

No. A supported workload update or deployment mechanism must run.

*References:* P1 · Documentation-based · [action reference ECR](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-ECR.html) · [pipelines triggers](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-triggers.html) · [pipeline requirements](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipeline-requirements.html)

<a name="ad513"></a>
### 12. Does CodeBuild VPC support automatically provide private AWS service or internet connectivity?

**Interview answer**

No. The configured subnets, security groups, routes, DNS and endpoints determine reachability. CodeBuild-created interfaces generally have no public IP, so merely using a public subnet does not supply an approved internet path. I would diagnose reachability to the exact required service and avoid adding uncontrolled public network access.

**Follow-up — Will changing a build role fix a network timeout?**

Not if the timeout is caused by network path; distinguish authorization and connectivity.

*References:* P1 · Documentation-based · [vpc support](https://docs.aws.amazon.com/codebuild/latest/userguide/vpc-support.html) · [troubleshooting](https://docs.aws.amazon.com/codebuild/latest/userguide/troubleshooting.html)

<a name="topic-2"></a>
## 2. Deployment target and lifecycle failures

**Scenarios**

<a name="ad401"></a>
### 13. The build succeeds but deployment fails. What next?

**Situation and task**

The build action is green, but a subsequent CodeDeploy action failed. Confirm the deployment platform and whether customers are affected.

**Action**

I would open the exact pipeline execution, identify the deployment ID, and check its first failing target and lifecycle event. Then I compare the build artifact contents and deploy metadata with the platform-specific AppSpec contract, target eligibility, agent state where applicable and relevant permissions. If a change produced a bad package or hook, I fix it in a new tested revision. I would preserve healthy targets and restore the last compatible release if risk grows.

**Result to verify**

Deployment and all intended target states stabilize, the expected artifact/version is present, and real user transactions pass.

**Rollback boundary**

Redeploy the known-good compatible artifact through the approved procedure if the failed revision remains unsafe; consider data and side effects before rollback.

**Follow-up — Why not rerun CodeBuild immediately?**

Build success and deploy failure indicate different boundaries. First inspect the deployment-specific reason.

**Prevent recurrence**

Add final archive-layout, hook and runtime verification tests to pipeline gates.

[Commands and interpretation](../cheatsheets/aws-delivery.md#case-ad401)

*References:* P0 · Original scenario · [troubleshooting](https://docs.aws.amazon.com/codepipeline/latest/userguide/troubleshooting.html) · [troubleshooting](https://docs.aws.amazon.com/codebuild/latest/userguide/troubleshooting.html) · [troubleshooting deployments](https://docs.aws.amazon.com/codedeploy/latest/userguide/troubleshooting-deployments.html) · [reference appspec file](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file.html) · [reference appspec file structure hooks](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file-structure-hooks.html) · [list action executions](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/list-action-executions.html) · [get deployment](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment.html) · [get deployment target](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment-target.html)

<a name="ad408"></a>
### 14. CodeDeploy reports no matching instances in a deployment group. What next?

**Situation and task**

An EC2/on-premises deployment starts but finds no eligible targets or reports target selection failure.

**Action**

I would confirm deployment application and group, account, Region, platform and the configured instance tags or Auto Scaling group references. Then I compare actual intended instances, relevant eligibility and agent readiness. If tags differ or a group points to obsolete resources, I correct the declarative deployment group or expected tagging scope after approval. I would not broaden the targeting rule to include every instance.

**Result to verify**

Target list matches intended environment; all intended targets and actual traffic verified after controlled deployment.

**Rollback boundary**

Restore the previous known-good target selector if the corrected group risks unintended deployment.

**Follow-up — If the group discovers instances, does that prove CodeDeploy agent is healthy?**

No. Selection and agent communication are separate.

**Prevent recurrence**

Environment-specific tagging and group validation, explicit audit of deployment targets.

[Commands and interpretation](../cheatsheets/aws-delivery.md#case-ad408)

*References:* P0 · Original scenario · [deployment groups](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployment-groups.html) · [getting started create iam instance profile](https://docs.aws.amazon.com/codedeploy/latest/userguide/getting-started-create-iam-instance-profile.html) · [codedeploy agent](https://docs.aws.amazon.com/codedeploy/latest/userguide/codedeploy-agent.html) · [troubleshooting deployments](https://docs.aws.amazon.com/codedeploy/latest/userguide/troubleshooting-deployments.html) · [get deployment group](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment-group.html) · [get deployment](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment.html) · [list deployment targets](https://docs.aws.amazon.com/cli/latest/reference/deploy/list-deployment-targets.html)

<a name="ad409"></a>
### 15. CodeDeploy agent is not responding on some EC2 instances. How do you debug?

**Situation and task**

Some deployment targets time out or never receive lifecycle events; others succeed.

**Action**

I would inspect deployment target status and then, on the authorized affected EC2 host, verify the agent service and its recent error logs. I would compare instance identity, connectivity to required regional endpoints and artifact S3/KMS permissions against a working instance. If the agent installation or configuration is faulty, I fix that verified issue in a controlled host rollout. I preserve healthy service capacity rather than restart all agents blindly.

**Result to verify**

Agent communicates, an approved deployment reaches lifecycle events on affected instances, and customer path remains healthy.

**Rollback boundary**

Stop the rollout if target availability worsens; restore working host/role/network configuration or use compatible replacement targets.

**Follow-up — Does an EC2 instance being running prove CodeDeploy can contact its agent?**

No; agent/service communication and artifact access are separate.

**Prevent recurrence**

Agent readiness in base image, endpoint reachability and agent health checks before deployment.

[Commands and interpretation](../cheatsheets/aws-delivery.md#case-ad409)

*References:* P0 · Original scenario · [codedeploy agent](https://docs.aws.amazon.com/codedeploy/latest/userguide/codedeploy-agent.html) · [codedeploy agent operations](https://docs.aws.amazon.com/codedeploy/latest/userguide/codedeploy-agent-operations.html) · [getting started create iam instance profile](https://docs.aws.amazon.com/codedeploy/latest/userguide/getting-started-create-iam-instance-profile.html) · [troubleshooting deployments](https://docs.aws.amazon.com/codedeploy/latest/userguide/troubleshooting-deployments.html) · [get deployment](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment.html) · [get deployment target](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment-target.html)

<a name="ad410"></a>
### 16. CodeDeploy fails on ApplicationStop even though the new code is fine. What do you check?

**Situation and task**

A new EC2 deployment fails early on stopping the old application.

**Action**

I would inspect the failed target's lifecycle event and identify which revision supplied the stop hook. CodeDeploy uses the previous successful application's ApplicationStop script, so fixing the newly uploaded version's script may not address the current failure. I would assess the old process, hook exit status and remaining server state, then follow the approved recovery runbook. I would consider a documented override only if the old process is confirmed safe and the recovery owner explicitly approves.

**Result to verify**

Old application state is controlled, deployment proceeds with correct hooks, intended service returns and no unintended processes remain.

**Rollback boundary**

Recover the known-good application state before trying another update. Do not ignore a stop failure while the old process still serves or conflicts with the new process.

**Follow-up — Will ApplicationStop run on first deployment?**

No; it needs a previous successful revision on that instance.

**Prevent recurrence**

Idempotent lifecycle hooks, hook validation and a tested recovery plan for partial old-revision state.

[Commands and interpretation](../cheatsheets/aws-delivery.md#case-ad410)

*References:* P0 · Original scenario · [reference appspec file structure hooks](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file-structure-hooks.html) · [troubleshooting deployments](https://docs.aws.amazon.com/codedeploy/latest/userguide/troubleshooting-deployments.html) · [deployments rollback and redeploy](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployments-rollback-and-redeploy.html) · [get deployment](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment.html) · [get deployment target](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment-target.html)

<a name="ad411"></a>
### 17. A deployment hook fails after files were copied. How would you safely retry or rollback?

**Situation and task**

EC2 deployment fails in AfterInstall or ApplicationStart after files have changed.

**Action**

I would inspect the first failing hook, the exact deployed revision and affected host state. I would check whether any script completed side effects, such as changed files, config or a database migration, before repeating it. If failure is a reversible config issue, I restore a compatible known-good revision or correct the hook in a tested new release. I would verify migration records and avoid deleting files or rerunning unsafe commands blindly.

**Result to verify**

New or restored version reaches ValidateService and real requests; affected host state matches documented desired release.

**Rollback boundary**

Follow the approved rollback plan, restore compatible config and persistent state if needed; keep good targets serving.

**Follow-up — Does a retry guarantee hooks will only run once?**

No; verify effects and actual deployment behavior before retrying.

**Prevent recurrence**

Idempotent hook design, durable migration records and controlled rollback drills.

[Commands and interpretation](../cheatsheets/aws-delivery.md#case-ad411)

*References:* P0 · Original scenario · [reference appspec file structure hooks](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file-structure-hooks.html) · [reference appspec file structure files](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file-structure-files.html) · [deployments rollback and redeploy](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployments-rollback-and-redeploy.html) · [stage retry](https://docs.aws.amazon.com/codepipeline/latest/userguide/stage-retry.html) · [troubleshooting deployments](https://docs.aws.amazon.com/codedeploy/latest/userguide/troubleshooting-deployments.html) · [get deployment](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment.html) · [get deployment target](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment-target.html)

<a name="ad412"></a>
### 18. ECS blue-green deployment fails to shift traffic. What next?

**Situation and task**

Replacement ECS task set starts or partially starts, but production traffic shift fails or times out.

**Action**

I would check deployment status and lifecycle stage, then inspect the action metadata, AppSpec task definition/container and port, target-group health and listener integration. I would verify whether the green tasks pulled the intended image and were ready, and whether a validation Lambda hook reported success. If green cannot serve traffic, I retain blue and stop or roll back through the supported deployment controller rather than manually flip unrelated listener rules.

**Result to verify**

Expected task set serves traffic, real request checks pass, and old task set remains available according to rollout policy.

**Rollback boundary**

Return to the compatible known-good task set/deployment through the authorized rollback path; verify actual listener and target health.

**Follow-up — Is ECS standard deploy action metadata enough for CodeDeploy blue-green?**

No; the blue-green integration expects its documented file inputs.

**Prevent recurrence**

Validate image digest, task definition/AppSpec contract, target readiness and alarm gates before promotion.

[Commands and interpretation](../cheatsheets/aws-delivery.md#case-ad412)

*References:* P0 · Original scenario · [deployment steps ecs](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployment-steps-ecs.html) · [action reference ECSbluegreen](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-ECSbluegreen.html) · [reference appspec file](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file.html) · [reference appspec file structure hooks](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file-structure-hooks.html) · [deployment configurations](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployment-configurations.html) · [get deployment](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment.html) · [get deployment group](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment-group.html) · [get deployment target](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment-target.html)

<a name="ad417"></a>
### 19. A green pipeline released a version that breaks user requests. How do you recover?

**Situation and task**

All delivery stages show success, but application error rate or latency worsens after production release.

**Action**

I would treat user impact as a real incident, confirm the deployed version and affected routes, and inspect service telemetry and changes. I would stop further promotion if necessary, then use the approved provider rollback or stage rollback only if it is supported and the prior revision is compatible with current state. I would verify actual target/alias/workload version and end-user requests, not just pipeline status. Then improve the release gate that missed the regression.

**Result to verify**

Representative requests succeed, errors/latency return to targets and actual release identity agrees with recorded deployment.

**Rollback boundary**

Restore the known-good compatible artifact or choose an approved forward fix when data compatibility prevents rollback. Preserve incident evidence.

**Follow-up — Does a new green rollback pipeline guarantee all effects were undone?**

No. Verify app/config/data state and customer behavior separately.

**Prevent recurrence**

Post-deploy smoke checks, meaningful alarm gates, version correlation and tested data compatibility.

[Commands and interpretation](../cheatsheets/aws-delivery.md#case-ad417)

*References:* P0 · Original scenario · [deployments rollback and redeploy](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployments-rollback-and-redeploy.html) · [monitoring create alarms](https://docs.aws.amazon.com/codedeploy/latest/userguide/monitoring-create-alarms.html) · [stage rollback](https://docs.aws.amazon.com/codepipeline/latest/userguide/stage-rollback.html) · [stage conditions](https://docs.aws.amazon.com/codepipeline/latest/userguide/stage-conditions.html) · [detect state changes cloudwatch events](https://docs.aws.amazon.com/codepipeline/latest/userguide/detect-state-changes-cloudwatch-events.html) · [get pipeline execution](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/get-pipeline-execution.html) · [get deployment](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment.html) · [list action executions](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/list-action-executions.html) · [E84](../research/INTERVIEW-EXPERIENCES.md#e84)

**Tricky questions**

<a name="ad505"></a>
### 20. CodeDeploy ApplicationStop fails on a new release. Should you fix the new revision's ApplicationStop script first?

**Interview answer**

Not necessarily. On EC2/on-premises CodeDeploy, ApplicationStop is taken from the previous successfully deployed revision, not the newly uploaded revision. The first deployment has no prior stop hook. I inspect the failing target's prior deployment information and hook evidence before changing the source. A supported override for stop failures is an exceptional operational choice, not a default fix.

**Follow-up — What is the risk of ignoring the stop failure?**

The old process may continue listening or conflict with installation/startup; verify safe state first.

*References:* P1 · Documentation-based · [reference appspec file structure hooks](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file-structure-hooks.html) · [troubleshooting deployments](https://docs.aws.amazon.com/codedeploy/latest/userguide/troubleshooting-deployments.html)

<a name="ad508"></a>
### 21. Does deleting a failed deployment group roll back the running application?

**Interview answer**

No. The deployment group is configuration for targeting and managing deployment behavior; deleting it is not a supported artifact rollback strategy. The application may remain in its changed or partially deployed state. I would inspect deployment evidence, actual targets and last compatible revision, and perform the authorized recovery without deleting useful metadata.

**Follow-up — Can a failed deployment leave some targets updated and some old?**

Yes, depending on platform and deployment failure state; check each target and traffic.

*References:* P1 · Documentation-based · [deployments rollback and redeploy](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployments-rollback-and-redeploy.html) · [deployment groups](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployment-groups.html) · [deployments](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployments.html)

<a name="ad509"></a>
### 22. Does a CodeDeploy automatic rollback necessarily run the old database migration backwards?

**Interview answer**

No. CodeDeploy rollback performs a supported deployment of a previous revision if configured. It does not know how to undo every side effect of lifecycle scripts or database migrations. I design backward-compatible schemas and explicit data recovery steps, and verify the application can safely run the old artifact with the current data state.

**Follow-up — What if the latest schema cannot support the previous code?**

Use the agreed recovery or forward-fix plan rather than automatically redeploy incompatible code.

*References:* P1 · Documentation-based · [deployments rollback and redeploy](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployments-rollback-and-redeploy.html) · [reference appspec file structure hooks](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file-structure-hooks.html)

<a name="ad512"></a>
### 23. Do all ECS deployments through CodePipeline use CodeDeploy?

**Interview answer**

No. The ECS standard deploy action updates an ECS service using its documented image-definition input, while the CodeDeploy-powered ECS blue-green action uses a distinct contract and deployment configuration. Other supported orchestration options may also exist. I would identify the selected provider and deployment controller first rather than mix their file formats or logs.

**Follow-up — Is imagedefinitions.json the same as imageDetail.json?**

No. The ECS standard and blue-green integration use different documented image metadata contracts.

*References:* P1 · Documentation-based · [action reference ECS](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-ECS.html) · [action reference ECSbluegreen](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-ECSbluegreen.html) · [action reference CodeBuild](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeBuild.html) · [file reference](https://docs.aws.amazon.com/codepipeline/latest/userguide/file-reference.html)

<a name="topic-3"></a>
## 3. Execution control, cross-account/Region and recovery

**Scenarios**

<a name="ad413"></a>
### 24. Cross-account deployment gets S3 or KMS AccessDenied. How do you fix it?

**Situation and task**

A central pipeline builds in one account but deployment in another fails while accessing artifacts.

**Action**

I would confirm actual caller/account and target role trust, and identify whether the denied API is role assumption, S3 read/write or KMS use. Then I check the intended artifact store and encryption key policy, destination identity permissions and any boundaries. Cross-account flow has documented constraints; I fix only the required relationship, not public bucket access or wildcard KMS grants.

**Result to verify**

The intended target execution can read/decrypt only its authorized artifact and deploy the expected version; unrelated access stays blocked.

**Rollback boundary**

Remove unintended temporary permissions and restore previous proven account/artifact routing if deployment is unsafe.

**Follow-up — Does a successful head-object with your local diagnostic identity prove provider access?**

No. Provider role permissions may differ.

**Prevent recurrence**

Cross-account nonproduction tests, scoped role trust and KMS/bucket policy review.

[Commands and interpretation](../cheatsheets/aws-delivery.md#case-ad413)

*References:* P0 · Original scenario · [pipelines create cross account](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-create-cross-account.html) · [pipelines create service role](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-create-service-role.html) · [action requirements](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-requirements.html) · [get pipeline](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/get-pipeline.html) · [list action executions](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/list-action-executions.html) · [get deployment](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment.html) · [head object](https://docs.aws.amazon.com/cli/latest/reference/s3api/head-object.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)

<a name="ad414"></a>
### 25. A regional deployment fails even though the same pipeline works in the primary Region. What do you check?

**Situation and task**

Primary Region release succeeds; a configured cross-Region deployment action fails.

**Action**

I would compare action Region, regional artifact store and key, target application/deployment group and provider-specific permissions. The destination resource and required artifact store must be in the appropriate Region according to the action contract. I also verify whether that action type supports cross-Region settings. I would correct the precise mismatch and validate a nonproduction regional release before promotion.

**Result to verify**

Target Region consumes the right artifact and real regional traffic succeeds, while existing service remains available.

**Rollback boundary**

Restore previous working primary/secondary traffic policy or artifact configuration; avoid deploying into an unintended Region.

**Follow-up — Will editing a destination role alone fix an artifact bucket in the wrong Region?**

No. IAM and Region placement must both meet the documented contract.

**Prevent recurrence**

Regional artifact/key configuration tests and explicit Region/account labels for every action.

[Commands and interpretation](../cheatsheets/aws-delivery.md#case-ad414)

*References:* P0 · Original scenario · [actions create cross region](https://docs.aws.amazon.com/codepipeline/latest/userguide/actions-create-cross-region.html) · [pipelines create cross account](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-create-cross-account.html) · [pipeline requirements](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipeline-requirements.html) · [action requirements](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-requirements.html) · [get pipeline](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/get-pipeline.html) · [list action executions](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/list-action-executions.html) · [get deployment](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment.html)

<a name="ad415"></a>
### 26. Pipeline is stuck at a manual approval or disabled transition. What next?

**Situation and task**

A release has passed build/test but hasn't entered the deployment stage.

**Action**

I would distinguish a pending manual approval from a disabled transition, queued/superseded execution or actual failed provider action. Then I inspect the exact revision, approval evidence, stage state and change window. If a gate is intentional, I keep it in place until the authorized approver decides. If an unintended disabled transition is confirmed, I request approval to restore it with the correct execution. I never approve my own unreviewed production release.

**Result to verify**

Only the explicitly approved revision progresses and deployment/user health verifies afterward.

**Rollback boundary**

Restore hold if a wrong artifact or outdated execution is queued for production; verify target stays stable.

**Follow-up — Does enabling a disabled transition always send the newest expected version?**

Check execution mode and inbound IDs first; queued or superseded behavior can differ.

**Prevent recurrence**

Approval ownership, time-bounded change windows and clear revision evidence.

[Commands and interpretation](../cheatsheets/aws-delivery.md#case-ad415)

*References:* P0 · Original scenario · [approvals](https://docs.aws.amazon.com/codepipeline/latest/userguide/approvals.html) · [concepts how it works](https://docs.aws.amazon.com/codepipeline/latest/userguide/concepts-how-it-works.html) · [executions view](https://docs.aws.amazon.com/codepipeline/latest/userguide/executions-view.html) · [execution modes](https://docs.aws.amazon.com/codepipeline/latest/userguide/execution-modes.html) · [get pipeline state](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/get-pipeline-state.html) · [get pipeline execution](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/get-pipeline-execution.html)

<a name="ad416"></a>
### 27. A new source fix was merged but retry still fails using old code. What do you do?

**Situation and task**

A failed execution was retried after a commit; the same error occurs.

**Action**

I would compare the execution's source revision with the new approved commit and follow the exact output artifact used by the failing action. If retry refers to the old source or previous artifact, I would start a new authorized execution with the intended revision rather than repeating the old failure. I also verify partial provider-side actions and whether older executions are still running before beginning a replacement.

**Result to verify**

New execution records the intended revision, build/test artifact and deployment ID; the failure is fixed and real traffic is verified.

**Rollback boundary**

Preserve current known-good service; avoid overlap with unfinished deployment actions.

**Follow-up — What if the fix was to a build dependency outside Git?**

A retry may be appropriate if the same immutable source is intended and dependency changes are approved and validated.

**Prevent recurrence**

Immutable versioning, a clear retry-versus-new-run policy and execution-specific evidence.

[Commands and interpretation](../cheatsheets/aws-delivery.md#case-ad416)

*References:* P0 · Original scenario · [stage retry](https://docs.aws.amazon.com/codepipeline/latest/userguide/stage-retry.html) · [concepts how it works](https://docs.aws.amazon.com/codepipeline/latest/userguide/concepts-how-it-works.html) · [execution modes](https://docs.aws.amazon.com/codepipeline/latest/userguide/execution-modes.html) · [executions view](https://docs.aws.amazon.com/codepipeline/latest/userguide/executions-view.html) · [get pipeline execution](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/get-pipeline-execution.html) · [list action executions](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/list-action-executions.html)

**Tricky questions**

<a name="ad503"></a>
### 28. Does CodePipeline use the same role for every step?

**Interview answer**

No. The pipeline has an orchestration service role, actions can use supported action roles, and provider services use their own execution roles. A successful source read does not prove CodeBuild can push to ECR or a deployment target can fetch an artifact. Diagnose the first denied operation with actual caller identity and requested resource.

**Follow-up — Should you attach AdministratorAccess to all pipeline roles to fix AccessDenied?**

No. Identify exact identity, action, resource, trust and relevant policy scope.

*References:* P1 · Documentation-based · [pipelines create service role](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-create-service-role.html) · [action reference CodeBuild](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeBuild.html) · [setting up service role](https://docs.aws.amazon.com/codebuild/latest/userguide/setting-up-service-role.html) · [pipelines create cross account](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-create-cross-account.html)

<a name="ad507"></a>
### 29. Does stopping a CodePipeline execution immediately stop provider-side changes?

**Interview answer**

No. A stop-and-wait versus stop-and-abandon mode has different behavior; provider actions may continue or finish even after CodePipeline stops tracking them. I would verify the underlying build, deployment or AWS service state before starting another execution or rolling back. Otherwise two operations can conflict or leave partial changes.

**Follow-up — Can stopping a pipeline restore previous infrastructure automatically?**

No. Recovery depends on what actions already did and the selected provider's rollback plan.

*References:* P1 · Documentation-based · [pipelines stop](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-stop.html) · [concepts how it works](https://docs.aws.amazon.com/codepipeline/latest/userguide/concepts-how-it-works.html)

<a name="ad510"></a>
### 30. Can a cross-Region artifact bucket make another account's roles trusted automatically?

**Interview answer**

No. Region placement and account trust solve different problems. I need the supported artifact store and key in the required Region/account, plus explicit cross-account role trust, bucket/key authorization and provider-side access. I would test both boundaries with the actual execution identity before deployment.

**Follow-up — Does S3 read permission imply the encrypted artifact can be decrypted?**

No. KMS and relevant key policy authorization are separate.

*References:* P1 · Documentation-based · [pipelines create cross account](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-create-cross-account.html) · [actions create cross region](https://docs.aws.amazon.com/codepipeline/latest/userguide/actions-create-cross-region.html) · [pipeline requirements](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipeline-requirements.html)

<a name="ad514"></a>
### 31. Can a pipeline stage rollback target any historical successful execution?

**Interview answer**

No. Stage rollback has documented eligibility rules, including current pipeline structure version and restrictions for PARALLEL mode. I would inspect the eligible target execution and actual prior source/artifacts before choosing it. If unsupported, I follow the approved provider-level or new known-good release procedure. A successful historical build may still have an incompatible deployment contract today.

**Follow-up — Is a stage rollback identical to CodeDeploy rollback?**

No. They operate at different orchestration layers and can have distinct impacts and preconditions.

*References:* P1 · Documentation-based · [stage rollback](https://docs.aws.amazon.com/codepipeline/latest/userguide/stage-rollback.html) · [execution modes](https://docs.aws.amazon.com/codepipeline/latest/userguide/execution-modes.html) · [concepts how it works](https://docs.aws.amazon.com/codepipeline/latest/userguide/concepts-how-it-works.html)

## Labs

Run locally with Python 3: `python3 tools/check_aws_delivery_fixtures.py`. No AWS account, credentials, network or resources needed. These simplified checks use synthetic fixtures and cannot validate a live AWS service.

### Lab 1 — Inspect an EC2 deployment artifact
Identify a nested AppSpec and a missing lifecycle-hook script. Predict which package passes the path check before running the script.

**Acceptance criteria**
Find that the valid archive contains its appspec.yml at root and the exact referenced script paths. Incorrect nested paths or missing scripts fail. Output: PASS (3 assertions). This does not parse actual YAML or execute hooks.


### Lab 2 — Compare ECS deployment providers
Differentiate standard ECS image definitions from the ECS-to-CodeDeploy blue-green default templates. Predict what fails if the image-detail file is missing.

**Acceptance criteria**
Standard layout accepts imagedefinitions.json; blue-green layout needs the example taskdef.json, appspec.yaml and imageDetail.json. Output: PASS (4 assertions). Actual action settings can customize names.


### Lab 3 — Decide whether retry is safe
For a previous attempt that may have partially updated data, decide whether replay is appropriate. Check identity, idempotency, side effects and data compatibility first.

**Acceptance criteria**
Only the synthetic combination with matching revision, idempotency, understood side effects, compatible data and no irreversible changes passes. Output: PASS (6 assertions). Real retries require human change control.


### Lab 4 — Find the real failure boundary
Predict where to investigate source failure, build failure, deployment failure and user smoke failure after a green pipeline.

**Acceptance criteria**
Five synthetic cases classify source, build, deploy, smoke and healthy boundaries correctly. Output: PASS (5 assertions). For a real parallel pipeline, inspect the exact action and external execution rather than relying on this simplified ordering model.


Optional future practice: in an explicitly authorized isolated AWS account, build a sample release, inspect stage and provider action records, create a controlled nonproduction failure and test recovery. Review costs and clean up only the approved disposable resources. Not performed for this chapter.

[Home](../README.md) · [Concepts](aws-delivery.md) · [Scenarios and tricky](aws-delivery-scenarios-and-tricky.md) · [Debug](../cheatsheets/aws-delivery.md)
