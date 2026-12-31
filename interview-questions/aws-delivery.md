# AWS delivery services · 34 interview questions

<!-- expanded-subject: aws-delivery -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/aws-delivery.md) · [Scenarios and tricky](aws-delivery-scenarios-and-tricky.md)

Study pipeline execution and source identity first, then build projects and artifacts, then deployment contracts and recovery. Interview answers explain the AWS service boundaries in plain language, with practical failure examples. These are practice scenarios, not claims of having operated production AWS delivery systems.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](aws-delivery-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/aws-delivery.md).
- [1. AWS pipeline architecture, source and execution](#topic-1) · 8 questions · [Basic](#ad101) / [Intermediate](#ad202)
- [2. Build projects, artifacts, runtime and security](#topic-2) · 12 questions · [Basic](#ad103) / [Intermediate](#ad205) / [Advanced](#ad302)
- [3. Deployment contracts, strategies and recovery](#topic-3) · 10 questions · [Basic](#ad105) / [Intermediate](#ad201) / [Advanced](#ad301)
- [4. Cross-account and Region delivery, telemetry and costs](#topic-4) · 4 questions · [Advanced](#ad303)

<a name="topic-1"></a>
## 1. AWS pipeline architecture, source and execution

**Basic**

<a name="basic"></a>
<a name="ad101"></a>
### 1. How do CodePipeline, CodeBuild and CodeDeploy divide the work?

**Interview answer**

CodePipeline coordinates the release workflow. CodeBuild runs the build, tests and packaging, and CodeDeploy performs supported deployments to compute platforms such as EC2, ECS or Lambda. For example I can take a commit from GitHub, build a validated revision, store the artifact and deploy it to an EC2 group. I would track the source commit, build ID, output artifact and deployment ID so a failure or rollback can be traced to the exact version.

**Follow-up — Does CodePipeline compile an application by itself?**

No. It coordinates actions; a build provider performs compilation and testing.

*References:* P0 · Original on a reported topic · [welcome](https://docs.aws.amazon.com/codepipeline/latest/userguide/welcome.html) · [welcome](https://docs.aws.amazon.com/codebuild/latest/userguide/welcome.html) · [welcome](https://docs.aws.amazon.com/codedeploy/latest/userguide/welcome.html) · [action reference CodeBuild](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeBuild.html) · [action reference CodeDeploy](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeDeploy.html) · [E87](../research/INTERVIEW-EXPERIENCES.md#e87)

<a name="ad102"></a>
### 2. What is a stage, action, artifact and execution in CodePipeline?

**Interview answer**

A stage is a logical checkpoint like Build or Deploy, and actions within it do specific work. Artifacts are named inputs and outputs passed between compatible actions, usually through an S3 artifact store. An execution is one attempt to move a set of revisions through the pipeline. I would inspect both the execution ID and the individual action result rather than use the latest pipeline screen as evidence of what a specific release deployed.

**Follow-up — Can two actions in a stage run in parallel?**

Yes, when configured with the same run order and compatible dependencies.

*References:* P0 · Documentation-based · [concepts](https://docs.aws.amazon.com/codepipeline/latest/userguide/concepts.html) · [action requirements](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-requirements.html) · [pipeline requirements](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipeline-requirements.html) · [welcome introducing artifacts](https://docs.aws.amazon.com/codepipeline/latest/userguide/welcome-introducing-artifacts.html)

<a name="ad107"></a>
### 3. What source providers and delivery targets can CodePipeline integrate with?

**Interview answer**

CodePipeline supports several built-in source and deployment actions, including external Git sources through AWS CodeConnections, S3 and ECR sources, plus AWS deploy integrations. I choose the provider that matches the repository and runtime, then configure permissions, triggering and artifacts deliberately. For an ECS rolling deployment I'd use ECS deployment integration; for CodeDeploy blue-green I'd configure that supported action. I would not assume every runtime uses CodeDeploy.

**Follow-up — Does CodeDeploy directly deploy arbitrary Kubernetes manifests to EKS?**

No; EKS uses supported EKS pipeline actions or a deliberately configured Kubernetes/GitOps deployment mechanism, not a CodeDeploy compute platform.

*References:* P0 · Original on a reported topic · [action reference CodestarConnectionSource](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodestarConnectionSource.html) · [action reference S3](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-S3.html) · [action reference ECR](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-ECR.html) · [action reference CodeDeploy](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeDeploy.html) · [action reference ECS](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-ECS.html) · [action reference ECSbluegreen](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-ECSbluegreen.html) · [connections](https://docs.aws.amazon.com/dtconsole/latest/userguide/connections.html) · [action reference EKS](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-EKS.html) · [E74](../research/INTERVIEW-EXPERIENCES.md#e74)

<a name="ad108"></a>
### 4. How do you track a release through AWS delivery services?

**Interview answer**

I connect the pipeline execution ID with its source revision, the CodeBuild build ID, the output artifact or container digest and the CodeDeploy deployment ID when used. That lets me answer which version was built, tested and promoted. I keep the revision identifiers or checksums in the release evidence and check actual workload state after deployment. A pipeline's latest displayed status may belong to a different execution.

**Follow-up — What should you keep for rollback?**

The known-good artifact and compatible configuration, deployment metadata and any required state recovery evidence.

*References:* P0 · Documentation-based · [concepts](https://docs.aws.amazon.com/codepipeline/latest/userguide/concepts.html) · [executions view](https://docs.aws.amazon.com/codepipeline/latest/userguide/executions-view.html) · [action reference CodeBuild](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeBuild.html) · [action reference CodeDeploy](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeDeploy.html)

**Intermediate**

<a name="ad202"></a>
### 5. How do CodePipeline source triggers work?

**Interview answer**

For supported Git connections I can configure the source branch and automatic change detection, and with supported V2 trigger settings filter pushes, tags, files or pull request events. S3, CodeCommit or ECR source actions use their documented change-detection mechanisms and settings. I would decide whether every commit or only approved release changes should start the pipeline, then verify actual trigger event and revision in execution history. I avoid duplicate trigger mechanisms.

**Follow-up — Does a GitHub connection automatically authorize every repository in an organization?**

No. The installed connection/application authorization and AWS role scope must allow the intended repository.

*References:* P1 · Documentation-based · [pipelines triggers](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-triggers.html) · [action reference CodestarConnectionSource](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodestarConnectionSource.html) · [pipeline requirements](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipeline-requirements.html) · [detect state changes cloudwatch events](https://docs.aws.amazon.com/codepipeline/latest/userguide/detect-state-changes-cloudwatch-events.html) · [action reference CodeCommit](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeCommit.html)

<a name="ad203"></a>
### 6. What is the difference between CodePipeline V1 and V2?

**Interview answer**

V1 is the simpler pipeline type for supported basic stage and action workflows. V2 supports additional configurable capabilities such as advanced trigger filters, pipeline-level variables, other execution modes and stage conditions where documented. Their pricing models differ, so I choose the type based on actual delivery requirements and cost. I would verify feature support for the action provider before relying on it.

**Follow-up — Can choosing V2 make an invalid deployment artifact work?**

No. The artifact and provider-specific deployment contract still must be correct.

*References:* P1 · Documentation-based · [pipeline types](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipeline-types.html) · [pipelines triggers](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-triggers.html) · [execution modes](https://docs.aws.amazon.com/codepipeline/latest/userguide/execution-modes.html) · [stage conditions](https://docs.aws.amazon.com/codepipeline/latest/userguide/stage-conditions.html) · [pricing](https://aws.amazon.com/codepipeline/pricing/)

<a name="ad204"></a>
### 7. How do SUPERSEDED, QUEUED and PARALLEL pipeline execution modes differ?

**Interview answer**

SUPERSEDED can let newer revisions replace older waiting executions at stage boundaries. QUEUED lets executions progress in order at stage entry, while PARALLEL allows separate executions to run independently. I choose based on release requirements and whether targets can safely handle concurrency. For a single production environment I avoid overlapping deployments and check documented rollback restrictions, because parallel executions can race even when each build is healthy.

**Follow-up — Is CodePipeline stage rollback available in PARALLEL mode?**

No, AWS documents that limitation.

*References:* P1 · Documentation-based · [execution modes](https://docs.aws.amazon.com/codepipeline/latest/userguide/execution-modes.html) · [concepts how it works](https://docs.aws.amazon.com/codepipeline/latest/userguide/concepts-how-it-works.html) · [concepts](https://docs.aws.amazon.com/codepipeline/latest/userguide/concepts.html)

<a name="ad214"></a>
### 8. How do manual approvals and stage conditions control promotion?

**Interview answer**

A manual approval action pauses a pipeline at a designated stage until an authorized reviewer approves or rejects it. Supported stage conditions can evaluate additional criteria before or after configured stage execution. I use them for production release decisions tied to a specific artifact, test evidence and change window. I would not approve a queued execution without checking the revision and the health of the target environment.

**Follow-up — Does approving a manual gate guarantee that deployment succeeds?**

No. It authorizes progression; deployment and user-facing verification still matter.

*References:* P1 · Documentation-based · [approvals](https://docs.aws.amazon.com/codepipeline/latest/userguide/approvals.html) · [stage conditions](https://docs.aws.amazon.com/codepipeline/latest/userguide/stage-conditions.html) · [pipeline types](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipeline-types.html) · [concepts](https://docs.aws.amazon.com/codepipeline/latest/userguide/concepts.html)

<a name="topic-2"></a>
## 2. Build projects, artifacts, runtime and security

**Basic**

<a name="ad103"></a>
### 9. What is CodeBuild and what is a build project?

**Interview answer**

CodeBuild is managed build compute. A build project defines the source, environment image, compute settings, build commands, artifact output, logs and service role. Each build runs those instructions in its configured environment. For example I could build a Node.js API using a known runtime, run npm tests and package deployable files. I would version and test the build instructions and ensure the role has only the access the build needs.

**Follow-up — Does CodeBuild require a permanent Jenkins-style controller?**

No. It supplies managed build execution environments; you still configure the build.

*References:* P0 · Documentation-based · [welcome](https://docs.aws.amazon.com/codebuild/latest/userguide/welcome.html) · [create project](https://docs.aws.amazon.com/codebuild/latest/userguide/create-project.html) · [build env ref](https://docs.aws.amazon.com/codebuild/latest/userguide/build-env-ref.html) · [build spec ref](https://docs.aws.amazon.com/codebuild/latest/userguide/build-spec-ref.html)

<a name="ad104"></a>
### 10. What is buildspec.yml?

**Interview answer**

A buildspec is CodeBuild's build instruction file, commonly buildspec.yml at the source root unless another supported location or override is configured. It contains phases such as install, pre_build, build and post_build, along with environment settings, artifacts, reports and caching. I would use version 0.2 syntax, run tests as real gates and package only the files needed for deployment. The buildspec should not contain secrets or unreviewed production changes.

**Follow-up — Does every CodeBuild project use a repository file called buildspec.yml?**

No; the project or build/action configuration can specify another supported buildspec.

*References:* P0 · Original on a reported topic · [build spec ref](https://docs.aws.amazon.com/codebuild/latest/userguide/build-spec-ref.html) · [runtime versions](https://docs.aws.amazon.com/codebuild/latest/userguide/runtime-versions.html) · [E87](../research/INTERVIEW-EXPERIENCES.md#e87)

**Intermediate**

<a name="ad205"></a>
### 11. How do artifacts flow between CodeBuild and CodeDeploy?

**Interview answer**

The source action outputs a named artifact to the pipeline's store. CodeBuild receives the configured input, executes its buildspec and publishes the declared output artifact. The CodeDeploy action consumes the named artifact containing the correct deployment files and AppSpec contract. I would verify artifact naming, package root and contents, as a build can pass while packaging the wrong folder or leaving out deployment metadata.

**Follow-up — Are CodePipeline's S3 artifacts the same as the source Git repository?**

No. They are execution-specific payloads; some source modes can reference a Git clone and require special permissions.

*References:* P1 · Documentation-based · [welcome introducing artifacts](https://docs.aws.amazon.com/codepipeline/latest/userguide/welcome-introducing-artifacts.html) · [action reference CodeBuild](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeBuild.html) · [action reference CodeDeploy](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeDeploy.html) · [build spec ref](https://docs.aws.amazon.com/codebuild/latest/userguide/build-spec-ref.html) · [reference appspec file](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file.html)

<a name="ad206"></a>
### 12. How would you package an EC2 release compared with an ECS release?

**Interview answer**

For EC2 CodeDeploy I usually package the application files with the appspec.yml and hook scripts at the expected paths. For ECS I build an immutable image, publish the digest or approved tag in ECR, and generate the deployment metadata expected by the selected action. ECS standard deploy and CodeDeploy blue-green use distinct file contracts. I would make the package format a build test rather than discover missing files in production.

**Follow-up — Is Docker image publication itself sufficient to deploy an ECS service?**

No. The service's chosen deployment integration must update the running workload reference.

*References:* P1 · Original on a reported topic · [reference appspec file](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file.html) · [reference appspec file example](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file-example.html) · [action reference ECS](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-ECS.html) · [action reference ECSbluegreen](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-ECSbluegreen.html) · [action reference CodeBuild](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeBuild.html) · [file reference](https://docs.aws.amazon.com/codepipeline/latest/userguide/file-reference.html) · [E78](../research/INTERVIEW-EXPERIENCES.md#e78)

<a name="ad207"></a>
### 13. What is the CodeBuild service role and how is it different from the pipeline role?

**Interview answer**

The pipeline role lets CodePipeline orchestrate its actions and access artifacts as authorized. CodeBuild assumes its own service role to read input, write outputs, access logs and other services needed by build commands. CodeDeploy has its service role for deployment orchestration, and EC2 agents use instance identity to retrieve the revision as required. I would troubleshoot the identity that performs the denied operation rather than attach admin access to all roles.

**Follow-up — Which role usually pushes an ECR image during a CodeBuild command?**

The CodeBuild execution identity, typically its service role or a deliberately configured assumed role.

*References:* P1 · Documentation-based · [pipelines create service role](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-create-service-role.html) · [setting up service role](https://docs.aws.amazon.com/codebuild/latest/userguide/setting-up-service-role.html) · [action reference CodeBuild](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeBuild.html) · [getting started create service role](https://docs.aws.amazon.com/codedeploy/latest/userguide/getting-started-create-service-role.html) · [getting started create iam instance profile](https://docs.aws.amazon.com/codedeploy/latest/userguide/getting-started-create-iam-instance-profile.html)

<a name="ad208"></a>
### 14. How do you handle secrets securely in a CodeBuild pipeline?

**Interview answer**

I would keep secrets out of the source and artifact, and use supported Parameter Store or Secrets Manager references in the build configuration with a narrowly scoped identity. I avoid printing environment values, credentials or token responses, and separate build-time credentials from runtime application secrets. I would test that the build role can retrieve only needed values and that log outputs do not expose them. Encryption and masking are not substitutes for scoped access.

**Follow-up — Does an environment variable declared as PLAINTEXT count as a secure secret store?**

No. Use supported secret references and consider whether the build really needs the secret.

*References:* P1 · Documentation-based · [build spec ref](https://docs.aws.amazon.com/codebuild/latest/userguide/build-spec-ref.html) · [build env ref env vars](https://docs.aws.amazon.com/codebuild/latest/userguide/build-env-ref-env-vars.html) · [setting up service role](https://docs.aws.amazon.com/codebuild/latest/userguide/setting-up-service-role.html)

<a name="ad209"></a>
### 15. How would you configure build environments and runtime versions?

**Interview answer**

I choose an approved build image and known compatible runtime versions, such as Node.js for a JavaScript app or a JDK/Maven image for a Java app. For supported managed images I can select runtime-versions in the install phase. I pin dependencies with lockfiles and use consistent builds across environments, so failures don't come from changing tooling. I verify the actual build image and runtime logs rather than assume the project defaults match the developer laptop.

**Follow-up — Can every custom image use runtime-versions in exactly the same way?**

No. Support depends on the selected image and its configuration; consult the documented runtime behavior.

*References:* P1 · Documentation-based · [build env ref](https://docs.aws.amazon.com/codebuild/latest/userguide/build-env-ref.html) · [runtime versions](https://docs.aws.amazon.com/codebuild/latest/userguide/runtime-versions.html) · [build spec ref](https://docs.aws.amazon.com/codebuild/latest/userguide/build-spec-ref.html)

<a name="ad210"></a>
### 16. How do CodeBuild caches help and what risks do they introduce?

**Interview answer**

A cache saves reusable content, such as dependency downloads, between compatible builds, which can reduce repeated work. It is not the approved release artifact or a replacement for dependency lockfiles. I would choose an appropriate cache strategy, scope it to trusted inputs and invalidate it when dependencies change. If a build behaves differently with a cache, I would reproduce the issue with a clean build under an approved process.

**Follow-up — Should an old cached application package be promoted as the new release artifact?**

No. Promote the build output tied to the verified revision and tests.

*References:* P1 · Documentation-based · [build caching](https://docs.aws.amazon.com/codebuild/latest/userguide/build-caching.html) · [build spec ref](https://docs.aws.amazon.com/codebuild/latest/userguide/build-spec-ref.html) · [welcome](https://docs.aws.amazon.com/codebuild/latest/userguide/welcome.html)

<a name="ad211"></a>
### 17. Why would a CodeBuild build run inside a VPC?

**Interview answer**

A VPC-enabled build can reach private resources such as internal repositories or test services when the network configuration allows it. The build environment needs suitable subnets, security groups, DNS, routes and appropriate IAM permissions for network access. If it also needs public package repositories, I provide an approved outbound path rather than expose internal services. I would test the exact private endpoint and package access before enabling it for production pipelines.

**Follow-up — Can a VPC-enabled CodeBuild environment simply use a public subnet and receive direct internet access?**

No. CodeBuild-created interfaces do not receive public IPs; follow the documented outbound networking design.

*References:* P1 · Documentation-based · [vpc support](https://docs.aws.amazon.com/codebuild/latest/userguide/vpc-support.html) · [troubleshooting](https://docs.aws.amazon.com/codebuild/latest/userguide/troubleshooting.html) · [setting up service role](https://docs.aws.amazon.com/codebuild/latest/userguide/setting-up-service-role.html)

<a name="ad212"></a>
### 18. How do you build and push a Docker image in CodeBuild?

**Interview answer**

I use a compatible build environment and Docker build method, authenticate to the approved ECR registry using temporary role credentials, run tests and package the image. I publish an explicit version and record the digest as the deployment reference. Privileged mode may be required for conventional Docker daemon builds depending on environment, which increases security exposure; I would use it only when needed and keep the build isolated.

**Follow-up — Does privileged mode mean CodeBuild's IAM role becomes administrator?**

No; container privileges and AWS API permissions are separate, and both require careful scope.

*References:* P1 · Documentation-based · [sample docker](https://docs.aws.amazon.com/codebuild/latest/userguide/sample-docker.html) · [build spec ref](https://docs.aws.amazon.com/codebuild/latest/userguide/build-spec-ref.html) · [build env ref env vars](https://docs.aws.amazon.com/codebuild/latest/userguide/build-env-ref-env-vars.html) · [setting up service role](https://docs.aws.amazon.com/codebuild/latest/userguide/setting-up-service-role.html)

<a name="ad213"></a>
### 19. What are CodeBuild test reports and how are they used?

**Interview answer**

CodeBuild can collect supported test or coverage report files through buildspec report settings and associate them with report groups. I use them to understand which tests failed, coverage trends and whether build outputs are trustworthy. I would still ensure the actual test process fails the required build stage when tests fail; producing a report file without a failing command or proper gate does not necessarily block delivery.

**Follow-up — Do CodeBuild reports replace raw build logs?**

No. They summarize supported results; the phase and command logs remain useful diagnostics.

*References:* P1 · Documentation-based · [test reporting](https://docs.aws.amazon.com/codebuild/latest/userguide/test-reporting.html) · [build spec ref](https://docs.aws.amazon.com/codebuild/latest/userguide/build-spec-ref.html) · [action reference CodeBuild](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeBuild.html)

**Advanced**

<a name="ad302"></a>
### 20. How would you promote the same approved artifact to test and production?

**Interview answer**

I build and test once, produce an immutable package or ECR image digest, and pass the same approved identity through the testing and production stages. Environment-specific configuration comes from approved deployment settings and secret stores, not by rebuilding arbitrary code. Before approval I attach the source revision, test results and artifact digest. After release I verify actual version and real requests. This keeps rollback and investigation predictable.

**Follow-up — What if the deployment requires environment-specific manifest settings?**

Version/validate those separately and render in a controlled process without changing the tested application artifact.

*References:* P1 · Original on a reported topic · [welcome introducing artifacts](https://docs.aws.amazon.com/codepipeline/latest/userguide/welcome-introducing-artifacts.html) · [action reference CodeBuild](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeBuild.html) · [approvals](https://docs.aws.amazon.com/codepipeline/latest/userguide/approvals.html) · [action reference CodeDeploy](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeDeploy.html) · [stage conditions](https://docs.aws.amazon.com/codepipeline/latest/userguide/stage-conditions.html) · [E78](../research/INTERVIEW-EXPERIENCES.md#e78)

<a name="topic-3"></a>
## 3. Deployment contracts, strategies and recovery

**Basic**

<a name="ad105"></a>
### 21. What are a CodeDeploy application and deployment group?

**Interview answer**

A CodeDeploy application identifies the deployment compute platform and organizes deployment groups. A deployment group defines the targets and deployment settings, such as EC2 instance tags or Auto Scaling groups, ECS service and load balancer integration, or a Lambda target. I would separate staging and production groups and explicitly check that the deployment is targeting the intended environment before promoting a revision.

**Follow-up — If I register an application, will it automatically deploy everywhere?**

No. The deployment group and deployment request determine targets and settings.

*References:* P0 · Documentation-based · [applications](https://docs.aws.amazon.com/codedeploy/latest/userguide/applications.html) · [deployment groups](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployment-groups.html) · [welcome](https://docs.aws.amazon.com/codedeploy/latest/userguide/welcome.html)

<a name="ad106"></a>
### 22. What is an AppSpec file?

**Interview answer**

AppSpec tells CodeDeploy how to deploy a revision. For EC2/on-premises it normally uses appspec.yml at the revision root, mapping files and lifecycle hook scripts. For ECS it describes the task definition and container/port, with optional Lambda hooks, and Lambda uses its own supported format and hooks. I would validate the AppSpec for the actual compute platform rather than reuse the same file blindly.

**Follow-up — Is AppSpec the same as buildspec?**

No. Buildspec controls build actions; AppSpec controls CodeDeploy deployment behavior.

*References:* P0 · Documentation-based · [reference appspec file](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file.html) · [reference appspec file structure hooks](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file-structure-hooks.html) · [reference appspec file structure files](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file-structure-files.html)

**Intermediate**

<a name="intermediate"></a>
<a name="ad201"></a>
### 23. A stage failed. Which log comes first?

**Interview answer**

I would start with the failed action in the exact CodePipeline execution and follow its provider-specific execution identifier. If the source couldn't fetch, I check the connection and permissions. If CodeBuild failed, I open the build phase and logs; if CodeDeploy failed, I inspect deployment status, targets and lifecycle hook details. This helps me identify the first failing boundary rather than changing an application that never reached deployment.

**Follow-up — What is the advantage of checking the execution ID first?**

It prevents investigating a different or newer build while the reported failure belongs to an older revision.

*References:* P1 · Documentation-based · [troubleshooting](https://docs.aws.amazon.com/codepipeline/latest/userguide/troubleshooting.html) · [troubleshooting](https://docs.aws.amazon.com/codebuild/latest/userguide/troubleshooting.html) · [troubleshooting deployments](https://docs.aws.amazon.com/codedeploy/latest/userguide/troubleshooting-deployments.html) · [executions view](https://docs.aws.amazon.com/codepipeline/latest/userguide/executions-view.html)

<a name="ad215"></a>
### 24. What does the CodeDeploy agent do for EC2/on-premises targets?

**Interview answer**

The CodeDeploy agent on supported EC2 or on-premises instances communicates with the CodeDeploy service, retrieves the revision and runs deployment lifecycle operations and scripts. I would verify it is installed, running, supported and able to reach required AWS services using authorized identity. If it does not respond, the service can report a target deployment failure even if the application server is otherwise running.

**Follow-up — Is the same agent installed for Lambda or ECS CodeDeploy?**

No. Those use their platform-specific service integrations and can invoke Lambda validation hooks.

*References:* P1 · Documentation-based · [codedeploy agent](https://docs.aws.amazon.com/codedeploy/latest/userguide/codedeploy-agent.html) · [codedeploy agent operations](https://docs.aws.amazon.com/codedeploy/latest/userguide/codedeploy-agent-operations.html) · [getting started create iam instance profile](https://docs.aws.amazon.com/codedeploy/latest/userguide/getting-started-create-iam-instance-profile.html) · [deployment steps](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployment-steps.html)

<a name="ad216"></a>
### 25. What are common lifecycle hooks in an EC2 CodeDeploy deployment?

**Interview answer**

CodeDeploy EC2 in-place deployments have events around stopping the old application, installing files, starting the new application and validating it. Common scriptable hooks include ApplicationStop, BeforeInstall, AfterInstall, ApplicationStart and ValidateService. Load-balancer traffic hooks are available for applicable configurations. I would make scripts idempotent, scoped and time-bounded, with meaningful failure status and sanitized logs. Some hooks are service-managed, not arbitrary commands.

**Follow-up — Which revision supplies ApplicationStop?**

The previous successfully deployed revision; it is not run on the first deployment.

*References:* P1 · Documentation-based · [reference appspec file structure hooks](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file-structure-hooks.html) · [reference appspec file](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file.html) · [reference appspec file structure files](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file-structure-files.html)

<a name="ad217"></a>
### 26. How do EC2 deployment strategies differ in CodeDeploy?

**Interview answer**

In-place updates existing targets during deployment, so I configure batch size or minimum healthy host behavior and optional load balancer handling to preserve service. EC2 blue-green uses a replacement environment and shifts traffic under supported configuration. Deployment configuration controls rollout speed and acceptable healthy capacity. I would choose based on cost, availability, compatibility and ability to restore the prior version.

**Follow-up — Does OneAtATime mean no user downtime in a one-instance environment?**

No; capacity and load balancer design determine actual availability.

*References:* P1 · Documentation-based · [deployments](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployments.html) · [deployment configurations](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployment-configurations.html) · [monitoring create alarms](https://docs.aws.amazon.com/codedeploy/latest/userguide/monitoring-create-alarms.html) · [deployments rollback and redeploy](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployments-rollback-and-redeploy.html)

<a name="ad218"></a>
### 27. How does CodeDeploy ECS blue-green deployment work?

**Interview answer**

CodeDeploy works with the ECS service to create a replacement task set, integrates with two target groups, validates the new workload and shifts production traffic according to the configured strategy. The ECS AppSpec describes task definition, container name and port, plus optional Lambda validation hooks. I would keep the old task set available during the configured rollback window and verify actual application requests before completing promotion.

**Follow-up — Do all ECS blue-green actions require the exact same artifact files?**

No. The CodePipeline ECS blue-green CodeDeploy action has its documented task definition, AppSpec and image metadata contracts; verify the selected integration.

*References:* P1 · Documentation-based · [deployment steps ecs](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployment-steps-ecs.html) · [action reference ECSbluegreen](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-ECSbluegreen.html) · [reference appspec file structure hooks](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file-structure-hooks.html) · [reference appspec file](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file.html) · [deployment configurations](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployment-configurations.html)

<a name="ad219"></a>
### 28. How does CodeDeploy shift Lambda traffic?

**Interview answer**

For Lambda, CodeDeploy can shift an alias from an existing published function version to a new published version according to configured traffic strategy. It supports applicable all-at-once, linear or canary configurations and optional validation hooks. I would track the alias state and error/latency metrics, and configure rollback to previous compatible behavior. This is different from copying application files to an EC2 host.

**Follow-up — Does shifting an alias revert new database writes?**

No. Application data compatibility and data recovery are separate.

*References:* P1 · Documentation-based · [deployment steps lambda](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployment-steps-lambda.html) · [reference appspec file](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file.html) · [deployment configurations](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployment-configurations.html) · [reference appspec file structure hooks](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file-structure-hooks.html)

**Advanced**

<a name="advanced"></a>
<a name="ad301"></a>
### 29. How do you make a retry safe?

**Interview answer**

First I identify the exact execution, artifact and what previous actions already did. Retrying a failed action may use the same revision and artifacts; if a deployment hook ran partly, it might repeat side effects. I would verify idempotence, inspect a durable migration record or resource state and only use the approved retry once the cause is fixed. When the source itself needs changes, I trigger a new validated revision rather than assume retry obtains it.

**Follow-up — If a migration failed halfway, should you rerun blindly?**

No. Inspect migration history, database state and compatibility, then follow the tested recovery procedure.

*References:* P1 · Documentation-based · [stage retry](https://docs.aws.amazon.com/codepipeline/latest/userguide/stage-retry.html) · [concepts how it works](https://docs.aws.amazon.com/codepipeline/latest/userguide/concepts-how-it-works.html) · [deployments rollback and redeploy](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployments-rollback-and-redeploy.html) · [reference appspec file structure hooks](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file-structure-hooks.html)

<a name="ad305"></a>
### 30. How do you handle rollout failure and automatic rollback?

**Interview answer**

I configure the supported deployment mechanism to detect failures through lifecycle checks and meaningful CloudWatch alarms. For CodeDeploy, auto rollback can create a new deployment of the last known-good revision when configured conditions occur. CodePipeline stage rollback has its own eligibility rules and is not identical to CodeDeploy rollback. I verify actual workload version, health and user requests afterward, and ensure irreversible data changes have a separate recovery plan.

**Follow-up — Does rollback turn production back to an exact point in time?**

No. Application artifact/version can be restored but database writes, external effects and config changes need their own plan.

*References:* P1 · Original on a reported topic · [deployments rollback and redeploy](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployments-rollback-and-redeploy.html) · [monitoring create alarms](https://docs.aws.amazon.com/codedeploy/latest/userguide/monitoring-create-alarms.html) · [stage rollback](https://docs.aws.amazon.com/codepipeline/latest/userguide/stage-rollback.html) · [stage conditions](https://docs.aws.amazon.com/codepipeline/latest/userguide/stage-conditions.html) · [reference appspec file](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file.html) · [E84](../research/INTERVIEW-EXPERIENCES.md#e84)

<a name="topic-4"></a>
## 4. Cross-account and Region delivery, telemetry and costs

**Advanced**

<a name="ad303"></a>
### 31. How would you build a cross-account CI/CD pipeline?

**Interview answer**

I would put the central pipeline and artifact store in their selected account, use scoped roles in target accounts with explicit trust, and grant only necessary artifact S3 access and customer-managed KMS key permissions. Cross-account artifact flow is subject to documented limitations, so I verify that each previous action can produce and each destination can consume the artifact. I would validate one nonproduction account before a production promotion and audit both caller identity and deployment result.

**Follow-up — Can the destination account automatically decrypt an AWS-managed S3 artifact KMS key?**

Don't assume so. Use the supported customer-managed key and explicit cross-account policies required for the design.

*References:* P1 · Documentation-based · [pipelines create cross account](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-create-cross-account.html) · [pipelines create service role](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-create-service-role.html) · [pipeline requirements](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipeline-requirements.html) · [action requirements](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-requirements.html)

<a name="ad304"></a>
### 32. How would you deploy to another Region using CodePipeline?

**Interview answer**

I would configure a supported cross-Region action in the target Region and the required artifact stores for pipeline and action Regions. The artifact bucket and encryption key for the cross-Region action are in the same Region as that action and same pipeline account. CodePipeline handles artifact replication for supported cross-Region actions. I also configure regional target resources and service roles, then verify the intended account and Region before deployment.

**Follow-up — Can every action provider be cross-Region?**

No. Refer to the documented action/provider limitations; source actions do not support cross-Region configuration.

*References:* P1 · Documentation-based · [actions create cross region](https://docs.aws.amazon.com/codepipeline/latest/userguide/actions-create-cross-region.html) · [pipeline requirements](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipeline-requirements.html) · [action requirements](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-requirements.html)

<a name="ad306"></a>
### 33. How do you monitor and audit AWS delivery pipelines?

**Interview answer**

I look at CodePipeline stage/action execution history, CodeBuild phase logs and test reports, and CodeDeploy per-target lifecycle events. I can route supported state-change events through EventBridge or configured CodeDeploy notifications to the responsible team. CloudTrail can capture supported AWS management API actions, while application metrics and logs prove actual release health. I keep the correlation identifiers and use scoped notification rules instead of paging for every success.

**Follow-up — Is pipeline execution history the same as application monitoring?**

No. It explains delivery workflow; customer-facing health requires independent telemetry.

*References:* P1 · Documentation-based · [detect state changes cloudwatch events](https://docs.aws.amazon.com/codepipeline/latest/userguide/detect-state-changes-cloudwatch-events.html) · [monitoring sns event notifications](https://docs.aws.amazon.com/codedeploy/latest/userguide/monitoring-sns-event-notifications.html) · [executions view](https://docs.aws.amazon.com/codepipeline/latest/userguide/executions-view.html) · [troubleshooting](https://docs.aws.amazon.com/codebuild/latest/userguide/troubleshooting.html) · [troubleshooting deployments](https://docs.aws.amazon.com/codedeploy/latest/userguide/troubleshooting-deployments.html)

<a name="ad307"></a>
### 34. How do pipeline execution and build choices affect cost?

**Interview answer**

CodePipeline pricing depends on pipeline type and documented execution or pipeline charges, while CodeBuild charges depend on build environment, compute and usage duration. CodeDeploy pricing depends on supported compute platform and related resources; S3 artifacts, KMS, logs, EC2 and load balancing can also incur charges. I would choose right-sized build compute, appropriate triggers, safe caching and retention, then verify actual billing. I avoid saving time by skipping tests that protect production.

**Follow-up — Can many tiny commits trigger unnecessary builds?**

Yes. Use meaningful supported trigger filters and pipeline design without skipping required checks.

*References:* P1 · Documentation-based · [pricing](https://aws.amazon.com/codepipeline/pricing/) · [pricing](https://aws.amazon.com/codebuild/pricing/) · [pricing](https://aws.amazon.com/codedeploy/pricing/) · [pipeline types](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipeline-types.html) · [build caching](https://docs.aws.amazon.com/codebuild/latest/userguide/build-caching.html)

## Quick revision

- [How do CodePipeline, CodeBuild and CodeDeploy divide the work?](#ad101) · [How do CodePipeline source triggers work?](#ad202)
- [What is CodeBuild and what is a build project?](#ad103) · [How do artifacts flow between CodeBuild and CodeDeploy?](#ad205) · [How would you promote the same approved artifact to test and production?](#ad302)
- [What are a CodeDeploy application and deployment group?](#ad105) · [A stage failed. Which log comes first?](#ad201) · [How do you make a retry safe?](#ad301)
- [How would you build a cross-account CI/CD pipeline?](#ad303)

## References

Official technical references reviewed in this chapter.

- [welcome](https://docs.aws.amazon.com/codepipeline/latest/userguide/welcome.html)
- [concepts](https://docs.aws.amazon.com/codepipeline/latest/userguide/concepts.html)
- [pipeline requirements](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipeline-requirements.html)
- [action requirements](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-requirements.html)
- [pipeline types](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipeline-types.html)
- [execution modes](https://docs.aws.amazon.com/codepipeline/latest/userguide/execution-modes.html)
- [pipelines triggers](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-triggers.html)
- [action reference CodestarConnectionSource](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodestarConnectionSource.html)
- [action reference S3](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-S3.html)
- [action reference ECR](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-ECR.html)
- [action reference CodeBuild](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeBuild.html)
- [action reference CodeDeploy](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeDeploy.html)
- [action reference ECS](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-ECS.html)
- [action reference ECSbluegreen](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-ECSbluegreen.html)
- [approvals](https://docs.aws.amazon.com/codepipeline/latest/userguide/approvals.html)
- [welcome introducing artifacts](https://docs.aws.amazon.com/codepipeline/latest/userguide/welcome-introducing-artifacts.html)
- [pipelines create cross account](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-create-cross-account.html)
- [actions create cross region](https://docs.aws.amazon.com/codepipeline/latest/userguide/actions-create-cross-region.html)
- [pipelines create service role](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-create-service-role.html)
- [stage retry](https://docs.aws.amazon.com/codepipeline/latest/userguide/stage-retry.html)
- [stage rollback](https://docs.aws.amazon.com/codepipeline/latest/userguide/stage-rollback.html)
- [pipelines stop](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-stop.html)
- [troubleshooting](https://docs.aws.amazon.com/codepipeline/latest/userguide/troubleshooting.html)
- [detect state changes cloudwatch events](https://docs.aws.amazon.com/codepipeline/latest/userguide/detect-state-changes-cloudwatch-events.html)
- [reference variables](https://docs.aws.amazon.com/codepipeline/latest/userguide/reference-variables.html)
- [welcome](https://docs.aws.amazon.com/codebuild/latest/userguide/welcome.html)
- [build spec ref](https://docs.aws.amazon.com/codebuild/latest/userguide/build-spec-ref.html)
- [view build details](https://docs.aws.amazon.com/codebuild/latest/userguide/view-build-details.html)
- [build env ref env vars](https://docs.aws.amazon.com/codebuild/latest/userguide/build-env-ref-env-vars.html)
- [build env ref](https://docs.aws.amazon.com/codebuild/latest/userguide/build-env-ref.html)
- [runtime versions](https://docs.aws.amazon.com/codebuild/latest/userguide/runtime-versions.html)
- [setting up service role](https://docs.aws.amazon.com/codebuild/latest/userguide/setting-up-service-role.html)
- [vpc support](https://docs.aws.amazon.com/codebuild/latest/userguide/vpc-support.html)
- [build caching](https://docs.aws.amazon.com/codebuild/latest/userguide/build-caching.html)
- [test reporting](https://docs.aws.amazon.com/codebuild/latest/userguide/test-reporting.html)
- [troubleshooting](https://docs.aws.amazon.com/codebuild/latest/userguide/troubleshooting.html)
- [sample docker](https://docs.aws.amazon.com/codebuild/latest/userguide/sample-docker.html)
- [create project](https://docs.aws.amazon.com/codebuild/latest/userguide/create-project.html)
- [welcome](https://docs.aws.amazon.com/codedeploy/latest/userguide/welcome.html)
- [deployment groups](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployment-groups.html)
- [applications](https://docs.aws.amazon.com/codedeploy/latest/userguide/applications.html)
- [deployment steps](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployment-steps.html)
- [reference appspec file](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file.html)
- [reference appspec file structure hooks](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file-structure-hooks.html)
- [reference appspec file structure files](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file-structure-files.html)
- [reference appspec file example](https://docs.aws.amazon.com/codedeploy/latest/userguide/reference-appspec-file-example.html)
- [getting started create service role](https://docs.aws.amazon.com/codedeploy/latest/userguide/getting-started-create-service-role.html)
- [getting started create iam instance profile](https://docs.aws.amazon.com/codedeploy/latest/userguide/getting-started-create-iam-instance-profile.html)
- [codedeploy agent](https://docs.aws.amazon.com/codedeploy/latest/userguide/codedeploy-agent.html)
- [codedeploy agent operations](https://docs.aws.amazon.com/codedeploy/latest/userguide/codedeploy-agent-operations.html)
- [deployments](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployments.html)
- [deployment configurations](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployment-configurations.html)
- [deployments rollback and redeploy](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployments-rollback-and-redeploy.html)
- [troubleshooting deployments](https://docs.aws.amazon.com/codedeploy/latest/userguide/troubleshooting-deployments.html)
- [deployments view logs](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployments-view-logs.html)
- [monitoring create alarms](https://docs.aws.amazon.com/codedeploy/latest/userguide/monitoring-create-alarms.html)
- [monitoring sns event notifications](https://docs.aws.amazon.com/codedeploy/latest/userguide/monitoring-sns-event-notifications.html)
- [deployment steps ecs](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployment-steps-ecs.html)
- [deployment steps lambda](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployment-steps-lambda.html)
- [pricing](https://aws.amazon.com/codepipeline/pricing/)
- [pricing](https://aws.amazon.com/codebuild/pricing/)
- [pricing](https://aws.amazon.com/codedeploy/pricing/)
- [get pipeline](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/get-pipeline.html)
- [get pipeline state](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/get-pipeline-state.html)
- [get pipeline execution](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/get-pipeline-execution.html)
- [list action executions](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/list-action-executions.html)
- [list pipeline executions](https://docs.aws.amazon.com/cli/latest/reference/codepipeline/list-pipeline-executions.html)
- [batch get builds](https://docs.aws.amazon.com/cli/latest/reference/codebuild/batch-get-builds.html)
- [batch get projects](https://docs.aws.amazon.com/cli/latest/reference/codebuild/batch-get-projects.html)
- [get deployment](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment.html)
- [get deployment group](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment-group.html)
- [list deployment targets](https://docs.aws.amazon.com/cli/latest/reference/deploy/list-deployment-targets.html)
- [get deployment target](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment-target.html)
- [filter log events](https://docs.aws.amazon.com/cli/latest/reference/logs/filter-log-events.html)
- [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)
- [concepts how it works](https://docs.aws.amazon.com/codepipeline/latest/userguide/concepts-how-it-works.html)
- [executions view](https://docs.aws.amazon.com/codepipeline/latest/userguide/executions-view.html)
- [stage conditions](https://docs.aws.amazon.com/codepipeline/latest/userguide/stage-conditions.html)
- [connections](https://docs.aws.amazon.com/dtconsole/latest/userguide/connections.html)
- [action reference EKS](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-EKS.html)
- [file reference](https://docs.aws.amazon.com/codepipeline/latest/userguide/file-reference.html)
- [action reference CodeCommit](https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeCommit.html)
- [get connection](https://docs.aws.amazon.com/cli/latest/reference/codeconnections/get-connection.html)
- [batch get reports](https://docs.aws.amazon.com/cli/latest/reference/codebuild/batch-get-reports.html)
- [get deployment instance](https://docs.aws.amazon.com/cli/latest/reference/deploy/get-deployment-instance.html)
- [head object](https://docs.aws.amazon.com/cli/latest/reference/s3api/head-object.html)

[Home](../README.md) · [Concepts](aws-delivery.md) · [Scenarios and tricky](aws-delivery-scenarios-and-tricky.md) · [Debug](../cheatsheets/aws-delivery.md)
