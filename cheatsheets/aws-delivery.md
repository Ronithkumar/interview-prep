# AWS delivery services · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/aws-delivery.md) · [Scenarios](../interview-questions/aws-delivery-scenarios-and-tricky.md) · [Safety guide](README.md)

Run read-only inspection only against explicitly authorized account, AWS profile, Region, pipeline, execution, build and deployment identities. Confirm account and Region before investigation. Outputs may contain internal resource names, build logs, revision metadata or sensitive details; do not publish them. Redact credentials and personal data; avoid dumping secrets or full environments. Bound log retrieval. Listing a previously approved local ZIP does not download or extract it. Host commands apply only to authorized targets. Do not retry, start, stop, roll back, create, deploy or spend without authorization; review database compatibility and side effects first. Offline fixture checks do not emulate AWS.

## Find the symptom

- [The build succeeds but deployment fails. What next?](#case-ad401)
- [A push to GitHub does not start CodePipeline. How would you debug?](#case-ad402)
- [A pipeline starts twice for the same commit. What do you check?](#case-ad403)
- [CodeBuild fails before running your first build command. What next?](#case-ad404)
- [CodeBuild fails at npm install after working previously. What do you inspect?](#case-ad405)
- [CodeBuild cannot push a Docker image to ECR. How do you diagnose it?](#case-ad406)
- [CodeBuild says artifact upload failed. What would you check?](#case-ad407)
- [CodeDeploy reports no matching instances in a deployment group. What next?](#case-ad408)
- [CodeDeploy agent is not responding on some EC2 instances. How do you debug?](#case-ad409)
- [CodeDeploy fails on ApplicationStop even though the new code is fine. What do you check?](#case-ad410)
- [A deployment hook fails after files were copied. How would you safely retry or rollback?](#case-ad411)
- [ECS blue-green deployment fails to shift traffic. What next?](#case-ad412)
- [Cross-account deployment gets S3 or KMS AccessDenied. How do you fix it?](#case-ad413)
- [A regional deployment fails even though the same pipeline works in the primary Region. What do you check?](#case-ad414)
- [Pipeline is stuck at a manual approval or disabled transition. What next?](#case-ad415)
- [A new source fix was merged but retry still fails using old code. What do you do?](#case-ad416)
- [A green pipeline released a version that breaks user requests. How do you recover?](#case-ad417)

## Case AD401

[AD401 · The build succeeds but deployment fails. What next?](../interview-questions/aws-delivery-scenarios-and-tricky.md#ad401)

**Scope** — The build action is green, but a subsequent CodeDeploy action failed. Confirm the deployment platform and whether customers are affected.

**R/P · Evidence and commands** —

```bash
aws codepipeline list-action-executions --pipeline-name "${PIPELINE_NAME:?set approved PIPELINE_NAME}" --filter pipelineExecutionId="${EXECUTION_ID:?set approved EXECUTION_ID}" --max-items 25 --query 'actionExecutionDetails[].{Stage:stageName,Action:actionName,Status:status,External:output.executionResult.externalExecutionId,Summary:output.executionResult.externalExecutionSummary,Error:output.executionResult.errorDetails}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws deploy get-deployment --deployment-id "${DEPLOYMENT_ID:?set approved DEPLOYMENT_ID}" --query 'deploymentInfo.{Status:status,Application:applicationName,Group:deploymentGroupName,Config:deploymentConfigName,Platform:computePlatform,Revision:revision,Error:errorInformation,Rollback:rollbackInfo}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws deploy list-deployment-targets --deployment-id "${DEPLOYMENT_ID:?set approved DEPLOYMENT_ID}" --max-items 25 --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws deploy get-deployment-target --deployment-id "${DEPLOYMENT_ID:?set approved DEPLOYMENT_ID}" --target-id "${TARGET_ID:?set approved TARGET_ID}" --query 'deploymentTarget' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Use the provider's external execution ID; for CodeDeploy the target ID reveals platform-specific lifecycle evidence. Privately inspect necessary error details only.

**Mitigate · C** — I would open the exact pipeline execution, identify the deployment ID, and check its first failing target and lifecycle event. Then I compare the build artifact contents and deploy metadata with the platform-specific AppSpec contract, target eligibility, agent state where applicable and relevant permissions. If a change produced a bad package or hook, I fix it in a new tested revision. I would preserve healthy targets and restore the last compatible release if risk grows.

**Rollback** — Redeploy the known-good compatible artifact through the approved procedure if the failed revision remains unsafe; consider data and side effects before rollback.

**Verify** — Deployment and all intended target states stabilize, the expected artifact/version is present, and real user transactions pass.

**Prevent** — Add final archive-layout, hook and runtime verification tests to pipeline gates.

[troubleshooting](https://docs.aws.amazon.com/codepipeline/latest/userguide/troubleshooting.html) · [troubleshooting](https://docs.aws.amazon.com/codebuild/latest/userguide/troubleshooting.html) · [troubleshooting deployments](https://docs.aws.amazon.com/codedeploy/latest/userguide/troubleshooting-deployments.html) · [reference appspec file](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file.html) · [reference appspec file structure hooks](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file-structure-hooks.html) · [list action executions](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/list-action-executions.html) · [get deployment](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment.html) · [get deployment target](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment-target.html)

## Case AD402

[AD402 · A push to GitHub does not start CodePipeline. How would you debug?](../interview-questions/aws-delivery-scenarios-and-tricky.md#ad402)

**Scope** — An approved commit lands on the expected repository, but pipeline execution is missing.

**R/P · Evidence and commands** —

```bash
aws codepipeline get-pipeline --name "${PIPELINE_NAME:?set approved PIPELINE_NAME}" --query 'pipeline.{Role:roleArn,Type:pipelineType,Mode:executionMode,Stages:stages[].{Stage:name,Actions:actions[].{Name:name,Provider:actionTypeId.provider,Role:roleArn,Region:region,Inputs:inputArtifacts[].name,Outputs:outputArtifacts[].name}}}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws codepipeline list-pipeline-executions --pipeline-name "${PIPELINE_NAME:?set approved PIPELINE_NAME}" --max-items 10 --query 'pipelineExecutionSummaries[].{ID:pipelineExecutionId,Status:status,Trigger:trigger,Revisions:sourceRevisions}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws codeconnections get-connection --connection-arn "${CONNECTION_ARN:?set approved CONNECTION_ARN}" --query 'Connection.{Status:ConnectionStatus,Provider:ProviderType,Name:ConnectionName}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — The pipeline summary omits provider configuration deliberately; inspect exact authorized branch and connection details in the source action UI. No source/repository modifications.

**Mitigate · C** — I would confirm the repository, configured source branch, intended automatic change detection and any supported branch/path/tag filters. Then I check the AWS CodeConnections status and source configuration, compare recent execution triggers and verify the commit meets the filter. If authorization expired or a filter was wrong, I restore approved narrow access or correct the intended trigger under change control. I would avoid opening all branches or adding duplicate webhooks.

**Rollback** — Revert the trigger configuration or connection permission change if it starts unwanted executions.

**Verify** — An approved test commit matching the trigger creates one expected execution with the correct source revision.

**Prevent** — Trigger filter tests, connection health monitoring and one documented change-detection owner.

[action reference CodestarConnectionSource](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodestarConnectionSource.html) · [pipelines triggers](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-triggers.html) · [pipeline requirements](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipeline-requirements.html) · [execution modes](https://docs.aws.amazon.com/codepipeline/latest/userguide/execution-modes.html) · [executions view](https://docs.aws.amazon.com/codepipeline/latest/userguide/executions-view.html) · [get pipeline](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/get-pipeline.html) · [list pipeline executions](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/list-pipeline-executions.html) · [get connection](https://docs.aws.amazon.com/cli/latest/reference/codeconnections/get-connection.html)

## Case AD403

[AD403 · A pipeline starts twice for the same commit. What do you check?](../interview-questions/aws-delivery-scenarios-and-tricky.md#ad403)

**Scope** — Two pipeline executions appear for one intended release; check whether both reference the same revision and source event.

**R/P · Evidence and commands** —

```bash
aws codepipeline list-pipeline-executions --pipeline-name "${PIPELINE_NAME:?set approved PIPELINE_NAME}" --max-items 10 --query 'pipelineExecutionSummaries[].{ID:pipelineExecutionId,Trigger:trigger,Status:status,Revisions:sourceRevisions}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws codepipeline get-pipeline-execution --pipeline-name "${PIPELINE_NAME:?set approved PIPELINE_NAME}" --pipeline-execution-id "${EXECUTION_ID:?set approved EXECUTION_ID}" --query 'pipelineExecution.{ID:pipelineExecutionId,Status:status,Version:pipelineVersion,Artifacts:artifactRevisions,Mode:executionMode}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Compare actual trigger reasons and revisions; do not infer duplicates solely from nearby timestamps.

**Mitigate · C** — I would compare execution IDs, trigger metadata and source revisions, then inspect automatic source change detection and any additional EventBridge or manual trigger. Overlapping filters or multiple triggers may create two valid executions. I would identify the actual cause and correct the approved trigger configuration. If both could deploy to the same target, I first protect production from concurrent releases and verify the provider-side action states.

**Rollback** — Restore the prior trigger configuration if proper releases stop starting; retain approval gates while resolving conflict.

**Verify** — One expected execution starts for the next authorized matching event; deployment order remains correct.

**Prevent** — Versioned event/trigger rules and a deliberate execution mode for shared targets.

[pipelines triggers](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-triggers.html) · [concepts how it works](https://docs.aws.amazon.com/codepipeline/latest/userguide/concepts-how-it-works.html) · [pipeline requirements](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipeline-requirements.html) · [execution modes](https://docs.aws.amazon.com/codepipeline/latest/userguide/execution-modes.html) · [troubleshooting](https://docs.aws.amazon.com/codepipeline/latest/userguide/troubleshooting.html) · [list pipeline executions](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/list-pipeline-executions.html) · [get pipeline execution](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/get-pipeline-execution.html)

## Case AD404

[AD404 · CodeBuild fails before running your first build command. What next?](../interview-questions/aws-delivery-scenarios-and-tricky.md#ad404)

**Scope** — A build fails in provisioning or source download; no compilation output appears.

**R/P · Evidence and commands** —

```bash
aws codebuild batch-get-builds --ids "${BUILD_ID:?set approved BUILD_ID}" --query 'builds[].{Status:buildStatus,Phase:currentPhase,Phases:phases[].{Type:phaseType,Status:phaseStatus,Contexts:contexts},Source:resolvedSourceVersion,Artifact:artifacts.location,LogGroup:logs.groupName,LogStream:logs.streamName,Role:serviceRole}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws codebuild batch-get-projects --names "${BUILD_PROJECT:?set approved BUILD_PROJECT}" --query 'projects[].{Name:name,Role:serviceRole,SourceType:source.type,ArtifactType:artifacts.type,Image:environment.image,Compute:environment.computeType,Vpc:vpcConfig,Privileged:environment.privilegedMode}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — The first failed phase (for example PROVISIONING or DOWNLOAD_SOURCE) points to infrastructure or source access, not application test failure.

**Mitigate · C** — I would read the exact build ID and first failing phase. If provisioning fails, I check the build image, resource configuration, VPC and service-role setup; if source download fails, I check input artifact or repository connection access. I would compare the project configuration with the last successful execution and restore the specific known-good setting. I would not edit application code before the build environment even has it.

**Rollback** — Restore prior supported image, compute or networking configuration if the infrastructure change is the cause.

**Verify** — A newly authorized test build provisions, downloads the intended source and reaches normal build phases.

**Prevent** — Versioned build projects and a minimal nonproduction provisioning/source test.

[troubleshooting](https://docs.aws.amazon.com/codebuild/latest/userguide/troubleshooting.html) · [build env ref](https://docs.aws.amazon.com/codebuild/latest/userguide/build-env-ref.html) · [setting up service role](https://docs.aws.amazon.com/codebuild/latest/userguide/setting-up-service-role.html) · [vpc support](https://docs.aws.amazon.com/codebuild/latest/userguide/vpc-support.html) · [action reference CodeBuild](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeBuild.html) · [batch get builds](https://docs.aws.amazon.com/cli/latest/reference/codebuild/batch-get-builds.html) · [batch get projects](https://docs.aws.amazon.com/cli/latest/reference/codebuild/batch-get-projects.html)

## Case AD405

[AD405 · CodeBuild fails at npm install after working previously. What do you inspect?](../interview-questions/aws-delivery-scenarios-and-tricky.md#ad405)

**Scope** — A Node.js build begins, but dependency installation fails after an environment or package change.

**R/P · Evidence and commands** —

```bash
aws codebuild batch-get-builds --ids "${BUILD_ID:?set approved BUILD_ID}" --query 'builds[].{Status:buildStatus,Phase:currentPhase,Phases:phases[].{Type:phaseType,Status:phaseStatus,Contexts:contexts},Source:resolvedSourceVersion,Artifact:artifacts.location,LogGroup:logs.groupName,LogStream:logs.streamName,Role:serviceRole}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws codebuild batch-get-projects --names "${BUILD_PROJECT:?set approved BUILD_PROJECT}" --query 'projects[].{Name:name,Role:serviceRole,SourceType:source.type,ArtifactType:artifacts.type,Image:environment.image,Compute:environment.computeType,Vpc:vpcConfig,Privileged:environment.privilegedMode}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws logs filter-log-events --log-group-name "${LOG_GROUP:?set approved LOG_GROUP}" --log-stream-names "${LOG_STREAM:?set approved LOG_STREAM}" --start-time "${START_EPOCH_MS:?set approved START_EPOCH_MS}" --end-time "${END_EPOCH_MS:?set approved END_EPOCH_MS}" --max-items 25 --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Build logs may expose package URLs or secrets; inspect a bounded authorized range. A DNS/TLS/registry denial and incompatible dependency version require separate fixes.

**Mitigate · C** — I would read the exact command error and compare source revision, lockfile, selected build image, actual runtime and npm version. I would check whether the package registry is reachable and whether a cache or private dependency authentication changed. If the issue is a dependency mismatch, I fix and test the lockfile/runtime in a new approved revision; if network access failed, fix the specific path. I would not disable certificate verification or ignore the failing command.

**Rollback** — Return to a compatible known-good build image or dependency version if validated; don't promote an untested package.

**Verify** — Clean and normal authorized builds use the intended dependency versions and tests pass; no leaked registry credentials.

**Prevent** — Pin compatible runtime/dependencies, retain lockfiles and test registry access and cache behavior.

[build spec ref](https://docs.aws.amazon.com/codebuild/latest/userguide/build-spec-ref.html) · [runtime versions](https://docs.aws.amazon.com/codebuild/latest/userguide/runtime-versions.html) · [build env ref](https://docs.aws.amazon.com/codebuild/latest/userguide/build-env-ref.html) · [build caching](https://docs.aws.amazon.com/codebuild/latest/userguide/build-caching.html) · [troubleshooting](https://docs.aws.amazon.com/codebuild/latest/userguide/troubleshooting.html) · [batch get builds](https://docs.aws.amazon.com/cli/latest/reference/codebuild/batch-get-builds.html) · [batch get projects](https://docs.aws.amazon.com/cli/latest/reference/codebuild/batch-get-projects.html) · [filter log events](https://docs.aws.amazon.com/cli/latest/reference/logs/filter-log-events.html)

## Case AD406

[AD406 · CodeBuild cannot push a Docker image to ECR. How do you diagnose it?](../interview-questions/aws-delivery-scenarios-and-tricky.md#ad406)

**Scope** — Build/test completed, but authentication or image upload failed.

**R/P · Evidence and commands** —

```bash
aws codebuild batch-get-builds --ids "${BUILD_ID:?set approved BUILD_ID}" --query 'builds[].{Status:buildStatus,Phase:currentPhase,Phases:phases[].{Type:phaseType,Status:phaseStatus,Contexts:contexts},Source:resolvedSourceVersion,Artifact:artifacts.location,LogGroup:logs.groupName,LogStream:logs.streamName,Role:serviceRole}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws codebuild batch-get-projects --names "${BUILD_PROJECT:?set approved BUILD_PROJECT}" --query 'projects[].{Name:name,Role:serviceRole,SourceType:source.type,ArtifactType:artifacts.type,Image:environment.image,Compute:environment.computeType,Vpc:vpcConfig,Privileged:environment.privilegedMode}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws logs filter-log-events --log-group-name "${LOG_GROUP:?set approved LOG_GROUP}" --log-stream-names "${LOG_STREAM:?set approved LOG_STREAM}" --start-time "${START_EPOCH_MS:?set approved START_EPOCH_MS}" --end-time "${END_EPOCH_MS:?set approved END_EPOCH_MS}" --max-items 25 --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Error stage and exact operation clarify whether local Docker, registry auth, repository permission or network failed.

**Mitigate · C** — I would inspect the exact failed ECR/Docker operation and the build's configured service role, registry account/Region, repository and network path. A successful login is not proof of authorization to upload layers or publish the image. If Docker itself failed, I check the environment and whether the supported build method requires privileged mode. I correct only the denied action or verified configuration, never copy static personal credentials into the build.

**Rollback** — Remove broad grants or unnecessary privileged settings; retain previously approved image version and stop promotion.

**Verify** — Authorized build publishes the intended unique image/digest and downstream metadata references it, without exposing credentials.

**Prevent** — Scoped ECR push role, controlled build environment and artifact digest verification.

[sample docker](https://docs.aws.amazon.com/codebuild/latest/userguide/sample-docker.html) · [setting up service role](https://docs.aws.amazon.com/codebuild/latest/userguide/setting-up-service-role.html) · [build spec ref](https://docs.aws.amazon.com/codebuild/latest/userguide/build-spec-ref.html) · [troubleshooting](https://docs.aws.amazon.com/codebuild/latest/userguide/troubleshooting.html) · [batch get builds](https://docs.aws.amazon.com/cli/latest/reference/codebuild/batch-get-builds.html) · [batch get projects](https://docs.aws.amazon.com/cli/latest/reference/codebuild/batch-get-projects.html) · [filter log events](https://docs.aws.amazon.com/cli/latest/reference/logs/filter-log-events.html)

## Case AD407

[AD407 · CodeBuild says artifact upload failed. What would you check?](../interview-questions/aws-delivery-scenarios-and-tricky.md#ad407)

**Scope** — Tests completed but CodeBuild returns an UPLOAD_ARTIFACTS error or downstream deploy cannot find expected output.

**R/P · Evidence and commands** —

```bash
aws codebuild batch-get-builds --ids "${BUILD_ID:?set approved BUILD_ID}" --query 'builds[].{Status:buildStatus,Phase:currentPhase,Phases:phases[].{Type:phaseType,Status:phaseStatus,Contexts:contexts},Source:resolvedSourceVersion,Artifact:artifacts.location,LogGroup:logs.groupName,LogStream:logs.streamName,Role:serviceRole}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws codebuild batch-get-projects --names "${BUILD_PROJECT:?set approved BUILD_PROJECT}" --query 'projects[].{Name:name,Role:serviceRole,SourceType:source.type,ArtifactType:artifacts.type,Image:environment.image,Compute:environment.computeType,Vpc:vpcConfig,Privileged:environment.privilegedMode}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws s3api head-object --bucket "${ARTIFACT_BUCKET:?set approved ARTIFACT_BUCKET}" --key "${ARTIFACT_KEY:?set approved ARTIFACT_KEY}" --query '{Length:ContentLength,Version:VersionId,ETag:ETag,Encryption:ServerSideEncryption,Kms:SSEKMSKeyId}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
python3 -m zipfile -l "${APPROVED_LOCAL_ZIP:?set approved APPROVED_LOCAL_ZIP}"
```

**Interpret** — HeadObject is a read check on approved existing key; local listing is only for an already available approved ZIP, not downloading or extracting cloud data.

**Mitigate · C** — I would inspect the actual upload phase and buildspec artifact file patterns and base directory. Then I verify whether the pipeline action output name and project artifact type match, and check permitted S3/KMS access to the intended store. If the artifact exists, I check its layout and metadata privately. A successful compilation can still package nothing or the wrong directory; I fix the artifact contract in a new tested revision.

**Rollback** — Restore the known-good buildspec or package output path; avoid deleting prior artifacts that may be needed for rollback.

**Verify** — The expected output artifact exists with correct version/checksum and required files; the downstream action consumes it.

**Prevent** — Artifact-layout test and explicit required file list before upload.

[build spec ref](https://docs.aws.amazon.com/codebuild/latest/userguide/build-spec-ref.html) · [action reference CodeBuild](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeBuild.html) · [welcome introducing artifacts](https://docs.aws.amazon.com/codepipeline/latest/userguide/welcome-introducing-artifacts.html) · [create project](https://docs.aws.amazon.com/codebuild/latest/userguide/create-project.html) · [troubleshooting](https://docs.aws.amazon.com/codebuild/latest/userguide/troubleshooting.html) · [batch get builds](https://docs.aws.amazon.com/cli/latest/reference/codebuild/batch-get-builds.html) · [batch get projects](https://docs.aws.amazon.com/cli/latest/reference/codebuild/batch-get-projects.html) · [head object](https://docs.aws.amazon.com/cli/latest/reference/s3api/head-object.html)

## Case AD408

[AD408 · CodeDeploy reports no matching instances in a deployment group. What next?](../interview-questions/aws-delivery-scenarios-and-tricky.md#ad408)

**Scope** — An EC2/on-premises deployment starts but finds no eligible targets or reports target selection failure.

**R/P · Evidence and commands** —

```bash
aws deploy get-deployment --deployment-id "${DEPLOYMENT_ID:?set approved DEPLOYMENT_ID}" --query 'deploymentInfo.{Status:status,Application:applicationName,Group:deploymentGroupName,Config:deploymentConfigName,Platform:computePlatform,Revision:revision,Error:errorInformation,Rollback:rollbackInfo}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws deploy get-deployment-group --application-name "${DEPLOY_APP:?set approved DEPLOY_APP}" --deployment-group-name "${DEPLOY_GROUP:?set approved DEPLOY_GROUP}" --query 'deploymentGroupInfo.{Role:serviceRoleArn,Platform:computePlatform,Config:deploymentConfigName,Style:deploymentStyle,Asgs:autoScalingGroups,EC2Tags:ec2TagFilters,EC2TagSet:ec2TagSet,ECS:ecsServices,Alarm:alarmConfiguration,Rollback:autoRollbackConfiguration}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws deploy list-deployment-targets --deployment-id "${DEPLOYMENT_ID:?set approved DEPLOYMENT_ID}" --max-items 25 --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Empty target list and mismatched selectors suggest selection issue. Verify actual inventory separately before changing group tags.

**Mitigate · C** — I would confirm deployment application and group, account, Region, platform and the configured instance tags or Auto Scaling group references. Then I compare actual intended instances, relevant eligibility and agent readiness. If tags differ or a group points to obsolete resources, I correct the declarative deployment group or expected tagging scope after approval. I would not broaden the targeting rule to include every instance.

**Rollback** — Restore the previous known-good target selector if the corrected group risks unintended deployment.

**Verify** — Target list matches intended environment; all intended targets and actual traffic verified after controlled deployment.

**Prevent** — Environment-specific tagging and group validation, explicit audit of deployment targets.

[deployment groups](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployment-groups.html) · [getting started create iam instance profile](https://docs.aws.amazon.com/codedeploy/latest/userguide/getting-started-create-iam-instance-profile.html) · [codedeploy agent](https://docs.aws.amazon.com/codedeploy/latest/userguide/codedeploy-agent.html) · [troubleshooting deployments](https://docs.aws.amazon.com/codedeploy/latest/userguide/troubleshooting-deployments.html) · [get deployment group](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment-group.html) · [get deployment](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment.html) · [list deployment targets](https://docs.aws.amazon.com/cli/latest/reference/deploy/list-deployment-targets.html)

## Case AD409

[AD409 · CodeDeploy agent is not responding on some EC2 instances. How do you debug?](../interview-questions/aws-delivery-scenarios-and-tricky.md#ad409)

**Scope** — Some deployment targets time out or never receive lifecycle events; others succeed.

**R/P · Evidence and commands** —

```bash
aws deploy get-deployment --deployment-id "${DEPLOYMENT_ID:?set approved DEPLOYMENT_ID}" --query 'deploymentInfo.{Status:status,Application:applicationName,Group:deploymentGroupName,Config:deploymentConfigName,Platform:computePlatform,Revision:revision,Error:errorInformation,Rollback:rollbackInfo}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws deploy get-deployment-target --deployment-id "${DEPLOYMENT_ID:?set approved DEPLOYMENT_ID}" --target-id "${TARGET_ID:?set approved TARGET_ID}" --query 'deploymentTarget' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
systemctl status codedeploy-agent --no-pager
journalctl -u codedeploy-agent -n 50 --no-pager
```

**Interpret** — Linux examples require an authorized systemd host with the CodeDeploy agent service; logs may be in service-specific files instead. Read only; no start/restart.

**Mitigate · C** — I would inspect deployment target status and then, on the authorized affected EC2 host, verify the agent service and its recent error logs. I would compare instance identity, connectivity to required regional endpoints and artifact S3/KMS permissions against a working instance. If the agent installation or configuration is faulty, I fix that verified issue in a controlled host rollout. I preserve healthy service capacity rather than restart all agents blindly.

**Rollback** — Stop the rollout if target availability worsens; restore working host/role/network configuration or use compatible replacement targets.

**Verify** — Agent communicates, an approved deployment reaches lifecycle events on affected instances, and customer path remains healthy.

**Prevent** — Agent readiness in base image, endpoint reachability and agent health checks before deployment.

[codedeploy agent](https://docs.aws.amazon.com/codedeploy/latest/userguide/codedeploy-agent.html) · [codedeploy agent operations](https://docs.aws.amazon.com/codedeploy/latest/userguide/codedeploy-agent-operations.html) · [getting started create iam instance profile](https://docs.aws.amazon.com/codedeploy/latest/userguide/getting-started-create-iam-instance-profile.html) · [troubleshooting deployments](https://docs.aws.amazon.com/codedeploy/latest/userguide/troubleshooting-deployments.html) · [get deployment](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment.html) · [get deployment target](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment-target.html)

## Case AD410

[AD410 · CodeDeploy fails on ApplicationStop even though the new code is fine. What do you check?](../interview-questions/aws-delivery-scenarios-and-tricky.md#ad410)

**Scope** — A new EC2 deployment fails early on stopping the old application.

**R/P · Evidence and commands** —

```bash
aws deploy get-deployment --deployment-id "${DEPLOYMENT_ID:?set approved DEPLOYMENT_ID}" --query 'deploymentInfo.{Status:status,Application:applicationName,Group:deploymentGroupName,Config:deploymentConfigName,Platform:computePlatform,Revision:revision,Error:errorInformation,Rollback:rollbackInfo}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws deploy get-deployment-target --deployment-id "${DEPLOYMENT_ID:?set approved DEPLOYMENT_ID}" --target-id "${TARGET_ID:?set approved TARGET_ID}" --query 'deploymentTarget' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
ss -lnt
```

**Interpret** — Target lifecycle record identifies failed event; local socket listing can help verify a conflicting listener but doesn't identify the hook root cause by itself.

**Mitigate · C** — I would inspect the failed target's lifecycle event and identify which revision supplied the stop hook. CodeDeploy uses the previous successful application's ApplicationStop script, so fixing the newly uploaded version's script may not address the current failure. I would assess the old process, hook exit status and remaining server state, then follow the approved recovery runbook. I would consider a documented override only if the old process is confirmed safe and the recovery owner explicitly approves.

**Rollback** — Recover the known-good application state before trying another update. Do not ignore a stop failure while the old process still serves or conflicts with the new process.

**Verify** — Old application state is controlled, deployment proceeds with correct hooks, intended service returns and no unintended processes remain.

**Prevent** — Idempotent lifecycle hooks, hook validation and a tested recovery plan for partial old-revision state.

[reference appspec file structure hooks](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file-structure-hooks.html) · [troubleshooting deployments](https://docs.aws.amazon.com/codedeploy/latest/userguide/troubleshooting-deployments.html) · [deployments rollback and redeploy](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployments-rollback-and-redeploy.html) · [get deployment](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment.html) · [get deployment target](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment-target.html)

## Case AD411

[AD411 · A deployment hook fails after files were copied. How would you safely retry or rollback?](../interview-questions/aws-delivery-scenarios-and-tricky.md#ad411)

**Scope** — EC2 deployment fails in AfterInstall or ApplicationStart after files have changed.

**R/P · Evidence and commands** —

```bash
aws deploy get-deployment --deployment-id "${DEPLOYMENT_ID:?set approved DEPLOYMENT_ID}" --query 'deploymentInfo.{Status:status,Application:applicationName,Group:deploymentGroupName,Config:deploymentConfigName,Platform:computePlatform,Revision:revision,Error:errorInformation,Rollback:rollbackInfo}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws deploy get-deployment-target --deployment-id "${DEPLOYMENT_ID:?set approved DEPLOYMENT_ID}" --target-id "${TARGET_ID:?set approved TARGET_ID}" --query 'deploymentTarget' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws codepipeline get-pipeline-execution --pipeline-name "${PIPELINE_NAME:?set approved PIPELINE_NAME}" --pipeline-execution-id "${EXECUTION_ID:?set approved EXECUTION_ID}" --query 'pipelineExecution.{ID:pipelineExecutionId,Status:status,Version:pipelineVersion,Artifacts:artifactRevisions,Mode:executionMode}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Hook event and revision establish first failing operation; compare real host/application/migration state to identify partial effects.

**Mitigate · C** — I would inspect the first failing hook, the exact deployed revision and affected host state. I would check whether any script completed side effects, such as changed files, config or a database migration, before repeating it. If failure is a reversible config issue, I restore a compatible known-good revision or correct the hook in a tested new release. I would verify migration records and avoid deleting files or rerunning unsafe commands blindly.

**Rollback** — Follow the approved rollback plan, restore compatible config and persistent state if needed; keep good targets serving.

**Verify** — New or restored version reaches ValidateService and real requests; affected host state matches documented desired release.

**Prevent** — Idempotent hook design, durable migration records and controlled rollback drills.

[reference appspec file structure hooks](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file-structure-hooks.html) · [reference appspec file structure files](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file-structure-files.html) · [deployments rollback and redeploy](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployments-rollback-and-redeploy.html) · [stage retry](https://docs.aws.amazon.com/codepipeline/latest/userguide/stage-retry.html) · [troubleshooting deployments](https://docs.aws.amazon.com/codedeploy/latest/userguide/troubleshooting-deployments.html) · [get deployment](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment.html) · [get deployment target](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment-target.html)

## Case AD412

[AD412 · ECS blue-green deployment fails to shift traffic. What next?](../interview-questions/aws-delivery-scenarios-and-tricky.md#ad412)

**Scope** — Replacement ECS task set starts or partially starts, but production traffic shift fails or times out.

**R/P · Evidence and commands** —

```bash
aws deploy get-deployment --deployment-id "${DEPLOYMENT_ID:?set approved DEPLOYMENT_ID}" --query 'deploymentInfo.{Status:status,Application:applicationName,Group:deploymentGroupName,Config:deploymentConfigName,Platform:computePlatform,Revision:revision,Error:errorInformation,Rollback:rollbackInfo}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws deploy get-deployment-group --application-name "${DEPLOY_APP:?set approved DEPLOY_APP}" --deployment-group-name "${DEPLOY_GROUP:?set approved DEPLOY_GROUP}" --query 'deploymentGroupInfo.{Role:serviceRoleArn,Platform:computePlatform,Config:deploymentConfigName,Style:deploymentStyle,Asgs:autoScalingGroups,EC2Tags:ec2TagFilters,EC2TagSet:ec2TagSet,ECS:ecsServices,Alarm:alarmConfiguration,Rollback:autoRollbackConfiguration}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws deploy list-deployment-targets --deployment-id "${DEPLOYMENT_ID:?set approved DEPLOYMENT_ID}" --max-items 25 --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws deploy get-deployment-target --deployment-id "${DEPLOYMENT_ID:?set approved DEPLOYMENT_ID}" --target-id "${TARGET_ID:?set approved TARGET_ID}" --query 'deploymentTarget' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — ECS target lifecycle and rollback state indicate where deployment stopped. Inspect actual ECS task and target health in corresponding authorized services before changing anything.

**Mitigate · C** — I would check deployment status and lifecycle stage, then inspect the action metadata, AppSpec task definition/container and port, target-group health and listener integration. I would verify whether the green tasks pulled the intended image and were ready, and whether a validation Lambda hook reported success. If green cannot serve traffic, I retain blue and stop or roll back through the supported deployment controller rather than manually flip unrelated listener rules.

**Rollback** — Return to the compatible known-good task set/deployment through the authorized rollback path; verify actual listener and target health.

**Verify** — Expected task set serves traffic, real request checks pass, and old task set remains available according to rollout policy.

**Prevent** — Validate image digest, task definition/AppSpec contract, target readiness and alarm gates before promotion.

[deployment steps ecs](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployment-steps-ecs.html) · [action reference ECSbluegreen](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-ECSbluegreen.html) · [reference appspec file](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file.html) · [reference appspec file structure hooks](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file-structure-hooks.html) · [deployment configurations](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployment-configurations.html) · [get deployment](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment.html) · [get deployment group](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment-group.html) · [get deployment target](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment-target.html)

## Case AD413

[AD413 · Cross-account deployment gets S3 or KMS AccessDenied. How do you fix it?](../interview-questions/aws-delivery-scenarios-and-tricky.md#ad413)

**Scope** — A central pipeline builds in one account but deployment in another fails while accessing artifacts.

**R/P · Evidence and commands** —

```bash
aws sts get-caller-identity  --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws codepipeline get-pipeline --name "${PIPELINE_NAME:?set approved PIPELINE_NAME}" --query 'pipeline.{Role:roleArn,Type:pipelineType,Mode:executionMode,Stages:stages[].{Stage:name,Actions:actions[].{Name:name,Provider:actionTypeId.provider,Role:roleArn,Region:region,Inputs:inputArtifacts[].name,Outputs:outputArtifacts[].name}}}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws codepipeline list-action-executions --pipeline-name "${PIPELINE_NAME:?set approved PIPELINE_NAME}" --filter pipelineExecutionId="${EXECUTION_ID:?set approved EXECUTION_ID}" --max-items 25 --query 'actionExecutionDetails[].{Stage:stageName,Action:actionName,Status:status,External:output.executionResult.externalExecutionId,Summary:output.executionResult.externalExecutionSummary,Error:output.executionResult.errorDetails}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws s3api head-object --bucket "${ARTIFACT_BUCKET:?set approved ARTIFACT_BUCKET}" --key "${ARTIFACT_KEY:?set approved ARTIFACT_KEY}" --query '{Length:ContentLength,Version:VersionId,ETag:ETag,Encryption:ServerSideEncryption,Kms:SSEKMSKeyId}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Use provider action's recorded error to identify the real principal. HeadObject CLI output only proves current diagnostic caller metadata access.

**Mitigate · C** — I would confirm actual caller/account and target role trust, and identify whether the denied API is role assumption, S3 read/write or KMS use. Then I check the intended artifact store and encryption key policy, destination identity permissions and any boundaries. Cross-account flow has documented constraints; I fix only the required relationship, not public bucket access or wildcard KMS grants.

**Rollback** — Remove unintended temporary permissions and restore previous proven account/artifact routing if deployment is unsafe.

**Verify** — The intended target execution can read/decrypt only its authorized artifact and deploy the expected version; unrelated access stays blocked.

**Prevent** — Cross-account nonproduction tests, scoped role trust and KMS/bucket policy review.

[pipelines create cross account](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-create-cross-account.html) · [pipelines create service role](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-create-service-role.html) · [action requirements](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-requirements.html) · [get pipeline](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/get-pipeline.html) · [list action executions](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/list-action-executions.html) · [get deployment](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment.html) · [head object](https://docs.aws.amazon.com/cli/latest/reference/s3api/head-object.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)

## Case AD414

[AD414 · A regional deployment fails even though the same pipeline works in the primary Region. What do you check?](../interview-questions/aws-delivery-scenarios-and-tricky.md#ad414)

**Scope** — Primary Region release succeeds; a configured cross-Region deployment action fails.

**R/P · Evidence and commands** —

```bash
aws codepipeline get-pipeline --name "${PIPELINE_NAME:?set approved PIPELINE_NAME}" --query 'pipeline.{Role:roleArn,Type:pipelineType,Mode:executionMode,Stages:stages[].{Stage:name,Actions:actions[].{Name:name,Provider:actionTypeId.provider,Role:roleArn,Region:region,Inputs:inputArtifacts[].name,Outputs:outputArtifacts[].name}}}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws codepipeline list-action-executions --pipeline-name "${PIPELINE_NAME:?set approved PIPELINE_NAME}" --filter pipelineExecutionId="${EXECUTION_ID:?set approved EXECUTION_ID}" --max-items 25 --query 'actionExecutionDetails[].{Stage:stageName,Action:actionName,Status:status,External:output.executionResult.externalExecutionId,Summary:output.executionResult.externalExecutionSummary,Error:output.executionResult.errorDetails}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws deploy get-deployment --deployment-id "${DEPLOYMENT_ID:?set approved DEPLOYMENT_ID}" --query 'deploymentInfo.{Status:status,Application:applicationName,Group:deploymentGroupName,Config:deploymentConfigName,Platform:computePlatform,Revision:revision,Error:errorInformation,Rollback:rollbackInfo}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Check pipeline action Region and inspect deployment with correct approved destination AWS_REGION/role. The top-level pipeline region can differ; verify scope before each API read.

**Mitigate · C** — I would compare action Region, regional artifact store and key, target application/deployment group and provider-specific permissions. The destination resource and required artifact store must be in the appropriate Region according to the action contract. I also verify whether that action type supports cross-Region settings. I would correct the precise mismatch and validate a nonproduction regional release before promotion.

**Rollback** — Restore previous working primary/secondary traffic policy or artifact configuration; avoid deploying into an unintended Region.

**Verify** — Target Region consumes the right artifact and real regional traffic succeeds, while existing service remains available.

**Prevent** — Regional artifact/key configuration tests and explicit Region/account labels for every action.

[actions create cross region](https://docs.aws.amazon.com/codepipeline/latest/userguide/actions-create-cross-region.html) · [pipelines create cross account](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-create-cross-account.html) · [pipeline requirements](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipeline-requirements.html) · [action requirements](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-requirements.html) · [get pipeline](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/get-pipeline.html) · [list action executions](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/list-action-executions.html) · [get deployment](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment.html)

## Case AD415

[AD415 · Pipeline is stuck at a manual approval or disabled transition. What next?](../interview-questions/aws-delivery-scenarios-and-tricky.md#ad415)

**Scope** — A release has passed build/test but hasn't entered the deployment stage.

**R/P · Evidence and commands** —

```bash
aws codepipeline get-pipeline-state --name "${PIPELINE_NAME:?set approved PIPELINE_NAME}" --query 'stageStates[].{Stage:stageName,Inbound:inboundExecution,Transition:inboundTransitionState,Latest:latestExecution,Actions:actionStates[].{Name:actionName,Latest:latestExecution.status}}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws codepipeline get-pipeline-execution --pipeline-name "${PIPELINE_NAME:?set approved PIPELINE_NAME}" --pipeline-execution-id "${EXECUTION_ID:?set approved EXECUTION_ID}" --query 'pipelineExecution.{ID:pipelineExecutionId,Status:status,Version:pipelineVersion,Artifacts:artifactRevisions,Mode:executionMode}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Pipeline state reveals inbound transition and action status. Approval token or submission is not needed for diagnostics; do not invoke approval actions here.

**Mitigate · C** — I would distinguish a pending manual approval from a disabled transition, queued/superseded execution or actual failed provider action. Then I inspect the exact revision, approval evidence, stage state and change window. If a gate is intentional, I keep it in place until the authorized approver decides. If an unintended disabled transition is confirmed, I request approval to restore it with the correct execution. I never approve my own unreviewed production release.

**Rollback** — Restore hold if a wrong artifact or outdated execution is queued for production; verify target stays stable.

**Verify** — Only the explicitly approved revision progresses and deployment/user health verifies afterward.

**Prevent** — Approval ownership, time-bounded change windows and clear revision evidence.

[approvals](https://docs.aws.amazon.com/codepipeline/latest/userguide/approvals.html) · [concepts how it works](https://docs.aws.amazon.com/codepipeline/latest/userguide/concepts-how-it-works.html) · [executions view](https://docs.aws.amazon.com/codepipeline/latest/userguide/executions-view.html) · [execution modes](https://docs.aws.amazon.com/codepipeline/latest/userguide/execution-modes.html) · [get pipeline state](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/get-pipeline-state.html) · [get pipeline execution](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/get-pipeline-execution.html)

## Case AD416

[AD416 · A new source fix was merged but retry still fails using old code. What do you do?](../interview-questions/aws-delivery-scenarios-and-tricky.md#ad416)

**Scope** — A failed execution was retried after a commit; the same error occurs.

**R/P · Evidence and commands** —

```bash
aws codepipeline get-pipeline-execution --pipeline-name "${PIPELINE_NAME:?set approved PIPELINE_NAME}" --pipeline-execution-id "${EXECUTION_ID:?set approved EXECUTION_ID}" --query 'pipelineExecution.{ID:pipelineExecutionId,Status:status,Version:pipelineVersion,Artifacts:artifactRevisions,Mode:executionMode}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws codepipeline list-action-executions --pipeline-name "${PIPELINE_NAME:?set approved PIPELINE_NAME}" --filter pipelineExecutionId="${EXECUTION_ID:?set approved EXECUTION_ID}" --max-items 25 --query 'actionExecutionDetails[].{Stage:stageName,Action:actionName,Status:status,External:output.executionResult.externalExecutionId,Summary:output.executionResult.externalExecutionSummary,Error:output.executionResult.errorDetails}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws codepipeline list-pipeline-executions --pipeline-name "${PIPELINE_NAME:?set approved PIPELINE_NAME}" --max-items 10 --query 'pipelineExecutionSummaries[].{ID:pipelineExecutionId,Status:status,Revisions:sourceRevisions}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Do not assume latest repository commit corresponds to this execution: compare explicit revision fields and provider artifacts.

**Mitigate · C** — I would compare the execution's source revision with the new approved commit and follow the exact output artifact used by the failing action. If retry refers to the old source or previous artifact, I would start a new authorized execution with the intended revision rather than repeating the old failure. I also verify partial provider-side actions and whether older executions are still running before beginning a replacement.

**Rollback** — Preserve current known-good service; avoid overlap with unfinished deployment actions.

**Verify** — New execution records the intended revision, build/test artifact and deployment ID; the failure is fixed and real traffic is verified.

**Prevent** — Immutable versioning, a clear retry-versus-new-run policy and execution-specific evidence.

[stage retry](https://docs.aws.amazon.com/codepipeline/latest/userguide/stage-retry.html) · [concepts how it works](https://docs.aws.amazon.com/codepipeline/latest/userguide/concepts-how-it-works.html) · [execution modes](https://docs.aws.amazon.com/codepipeline/latest/userguide/execution-modes.html) · [executions view](https://docs.aws.amazon.com/codepipeline/latest/userguide/executions-view.html) · [get pipeline execution](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/get-pipeline-execution.html) · [list action executions](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/list-action-executions.html)

## Case AD417

[AD417 · A green pipeline released a version that breaks user requests. How do you recover?](../interview-questions/aws-delivery-scenarios-and-tricky.md#ad417)

**Scope** — All delivery stages show success, but application error rate or latency worsens after production release.

**R/P · Evidence and commands** —

```bash
aws codepipeline get-pipeline-execution --pipeline-name "${PIPELINE_NAME:?set approved PIPELINE_NAME}" --pipeline-execution-id "${EXECUTION_ID:?set approved EXECUTION_ID}" --query 'pipelineExecution.{ID:pipelineExecutionId,Status:status,Version:pipelineVersion,Artifacts:artifactRevisions,Mode:executionMode}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws codepipeline list-action-executions --pipeline-name "${PIPELINE_NAME:?set approved PIPELINE_NAME}" --filter pipelineExecutionId="${EXECUTION_ID:?set approved EXECUTION_ID}" --max-items 25 --query 'actionExecutionDetails[].{Stage:stageName,Action:actionName,Status:status,External:output.executionResult.externalExecutionId,Summary:output.executionResult.externalExecutionSummary,Error:output.executionResult.errorDetails}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws deploy get-deployment --deployment-id "${DEPLOYMENT_ID:?set approved DEPLOYMENT_ID}" --query 'deploymentInfo.{Status:status,Application:applicationName,Group:deploymentGroupName,Config:deploymentConfigName,Platform:computePlatform,Revision:revision,Error:errorInformation,Rollback:rollbackInfo}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Confirm actual platform first; CodeDeploy inspection applies where used. Pipeline/provider success is not a business-transaction assertion.

**Mitigate · C** — I would treat user impact as a real incident, confirm the deployed version and affected routes, and inspect service telemetry and changes. I would stop further promotion if necessary, then use the approved provider rollback or stage rollback only if it is supported and the prior revision is compatible with current state. I would verify actual target/alias/workload version and end-user requests, not just pipeline status. Then improve the release gate that missed the regression.

**Rollback** — Restore the known-good compatible artifact or choose an approved forward fix when data compatibility prevents rollback. Preserve incident evidence.

**Verify** — Representative requests succeed, errors/latency return to targets and actual release identity agrees with recorded deployment.

**Prevent** — Post-deploy smoke checks, meaningful alarm gates, version correlation and tested data compatibility.

[deployments rollback and redeploy](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployments-rollback-and-redeploy.html) · [monitoring create alarms](https://docs.aws.amazon.com/codedeploy/latest/userguide/monitoring-create-alarms.html) · [stage rollback](https://docs.aws.amazon.com/codepipeline/latest/userguide/stage-rollback.html) · [stage conditions](https://docs.aws.amazon.com/codepipeline/latest/userguide/stage-conditions.html) · [detect state changes cloudwatch events](https://docs.aws.amazon.com/codepipeline/latest/userguide/detect-state-changes-cloudwatch-events.html) · [get pipeline execution](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/get-pipeline-execution.html) · [get deployment](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment.html) · [list action executions](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/list-action-executions.html)
