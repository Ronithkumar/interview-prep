# AWS ECR, ECS and EKS · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/aws-containers.md) · [Scenarios](../interview-questions/aws-containers-scenarios-and-tricky.md) · [Safety guide](README.md)

**P** Use a verified approved account, AWS profile/Region, resource IDs and explicitly authorized Kubernetes context/namespace. Read-only API calls and Kubernetes object/event reads still expose private metadata; review and redact outputs. Bounded logs can contain application secrets or customer data: never publish raw output. Avoid credentials dumps or token-printing. **C** Updates to ECR tags/lifecycle, IAM roles, ECS service or capacity, EKS manifests/node groups/add-ons, certificates, networking or routing require approval, change control, capacity checks and rollback. Do not provision or mutate cloud resources without explicit authorization and cost guardrails.

## Find the symptom

- [An ECS deployment reports CannotPullContainerError. What next?](#case-ct401)
- [The CI pipeline receives ECR push AccessDenied although Docker login succeeded. What do you check?](#case-ct402)
- [A release tag already exists in ECR and the pipeline cannot overwrite it. What next?](#case-ct403)
- [ECS tasks cannot pull images in private subnets but public test tasks succeed. How do you investigate?](#case-ct404)
- [An ECS service deployment remains pending and desired count is not met. What do you inspect?](#case-ct405)
- [An ECS service starts its tasks then replaces them repeatedly. How do you isolate failure?](#case-ct406)
- [ECS application gets AccessDenied on S3 but image pulls successfully. What next?](#case-ct407)
- [The ECS rollout is blocked after a new task definition with higher CPU and memory. What do you do?](#case-ct408)
- [ECS tasks are running but ALB returns errors. How do you investigate?](#case-ct409)
- [A new ECS task cannot initialize logging or a referenced secret. What do you inspect?](#case-ct410)
- [EKS Pod shows ImagePullBackOff although the image exists in ECR. What next?](#case-ct411)
- [An EKS workload starts but receives AWS AccessDenied. How do you check IRSA or Pod Identity?](#case-ct412)
- [EKS Pods remain pending after scaling replicas during a traffic spike. How do you narrow it down?](#case-ct413)
- [A new EKS managed node group does not join the cluster. What do you inspect?](#case-ct414)
- [EKS Ingress never receives an ALB address. How would you debug?](#case-ct415)
- [An EKS add-on update causes DNS or Pod networking failures. What next?](#case-ct416)
- [A deployment rollback fails because the previous image disappeared from ECR. How do you recover?](#case-ct417)

## Case CT401

[CT401 · An ECS deployment reports CannotPullContainerError. What next?](../interview-questions/aws-containers-scenarios-and-tricky.md#ct401)

**Scope** — A new ECS service revision fails to start; older tasks may still be serving. Confirm account, Region, launch environment and whether the error affects all tasks.

**R/P · Evidence and commands** —

```bash
aws ecs describe-tasks --cluster "${ECS_CLUSTER:?set approved ECS_CLUSTER}" --tasks "${TASK_ARN:?set approved TASK_ARN}" --query 'tasks[].{TaskDefinition:taskDefinition,Status:lastStatus,StoppedReason:stoppedReason,Containers:containers[].{Name:name,Status:lastStatus,Exit:exitCode,Reason:reason,Image:image,ImageDigest:imageDigest}}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws ecs describe-task-definition --task-definition "${TASK_DEFINITION:?set approved TASK_DEFINITION}" --query 'taskDefinition.{Cpu:cpu,Memory:memory,TaskRole:taskRoleArn,ExecutionRole:executionRoleArn,Network:networkMode,Runtime:runtimePlatform,Containers:containerDefinitions[].{Name:name,Image:image,Ports:portMappings,LogDriver:logConfiguration.logDriver}}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws ecr describe-images --registry-id "${REGISTRY_ACCOUNT:?set approved REGISTRY_ACCOUNT}" --repository-name "${ECR_REPO:?set approved ECR_REPO}" --image-ids imageTag="${IMAGE_TAG:?set approved image tag}" --query 'imageDetails[].{Digest:imageDigest,Tags:imageTags,Pushed:imagePushedAt}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Task stopped reason and container reason guide next check. A successful describe-images call proves availability to the CLI caller, not the workload's pull permission.

**Mitigate · C** — I would inspect the stopped task reason, exact image reference and task definition. I would verify the expected image digest exists in the correct ECR account and Region. Depending on the actual error, I check the execution or container instance role, repository access and network path including ECR and S3 access. If the image is missing or misreferenced, I restore the approved existing digest rather than broaden IAM permissions.

**Rollback** — Revert to the last verified task definition if new tasks cannot start; retain working tasks and avoid changing application roles as a shortcut.

**Verify** — New cold-start tasks pull the intended digest and become healthy, including real traffic and deployment stabilization.

**Prevent** — Immutable image references, scoped pull permissions and cold-start checks in the release gate.

[task_cannot_pull_image](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_cannot_pull_image.html) · [registry_auth](https://docs.aws.amazon.com/AmazonECR/latest/userguide/registry_auth.html) · [task_execution_IAM_role](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_execution_IAM_role.html) · [ECR_on_EKS](https://docs.aws.amazon.com/AmazonECR/latest/userguide/ECR_on_EKS.html) · [vpc endpoints](https://docs.aws.amazon.com/AmazonECR/latest/userguide/vpc-endpoints.html) · [describe tasks](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-tasks.html) · [describe task definition](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-task-definition.html) · [describe images](https://docs.aws.amazon.com/cli/latest/reference/ecr/describe-images.html)

## Case CT402

[CT402 · The CI pipeline receives ECR push AccessDenied although Docker login succeeded. What do you check?](../interview-questions/aws-containers-scenarios-and-tricky.md#ct402)

**Scope** — A build completes and authenticates but cannot publish to the intended repository.

**R/P · Evidence and commands** —

```bash
aws sts get-caller-identity  --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws ecr describe-repositories --registry-id "${REGISTRY_ACCOUNT:?set approved REGISTRY_ACCOUNT}" --repository-names "${ECR_REPO:?set approved ECR_REPO}" --query 'repositories[].{Uri:repositoryUri,Mutability:imageTagMutability}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — The caller identity shows which role is being audited. Permission to describe a repository isn't proof of push authorization.

**Mitigate · C** — I would confirm the pipeline's actual AWS role and target account/Region, then examine the exact denied ECR operation and intended repository. The login token and push authorization are different checks. I would compare identity and repository policies and the build's tagging target, then request or apply the approved narrowly scoped correction. I would avoid logging tokens or substituting personal credentials.

**Rollback** — Remove any inappropriate temporary permission and revert to the last approved deployment if publishing remains blocked.

**Verify** — The authorized role can push the approved repository and the recorded digest matches the build; deployment identity stays separate.

**Prevent** — Temporary workload credentials, least-privilege pipeline roles and explicit regional repository targets.

[image push iam](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-push-iam.html) · [registry_auth](https://docs.aws.amazon.com/AmazonECR/latest/userguide/registry_auth.html) · [repository policies](https://docs.aws.amazon.com/AmazonECR/latest/userguide/repository-policies.html) · [docker push ecr image](https://docs.aws.amazon.com/AmazonECR/latest/userguide/docker-push-ecr-image.html) · [describe repositories](https://docs.aws.amazon.com/cli/latest/reference/ecr/describe-repositories.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)

## Case CT403

[CT403 · A release tag already exists in ECR and the pipeline cannot overwrite it. What next?](../interview-questions/aws-containers-scenarios-and-tricky.md#ct403)

**Scope** — An image publish fails with a tag conflict in an immutable repository.

**R/P · Evidence and commands** —

```bash
aws ecr describe-images --registry-id "${REGISTRY_ACCOUNT:?set approved REGISTRY_ACCOUNT}" --repository-name "${ECR_REPO:?set approved ECR_REPO}" --image-ids imageTag="${IMAGE_TAG:?set approved image tag}" --query 'imageDetails[].{Digest:imageDigest,Tags:imageTags,Pushed:imagePushedAt}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws ecr describe-repositories --registry-id "${REGISTRY_ACCOUNT:?set approved REGISTRY_ACCOUNT}" --repository-names "${ECR_REPO:?set approved ECR_REPO}" --query 'repositories[].imageTagMutability' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Existing digest plus immutable settings support the collision hypothesis. Verify CI attempted the same tag and different content.

**Mitigate · C** — I would confirm whether that release already exists, compare its digest with the candidate artifact and check the repository's immutability setting. If it is the same content, the pipeline may reuse the validated digest according to release policy. If it is different content, I would publish under a new approved unique version rather than disable immutability. I would confirm why the release identifier was reused.

**Rollback** — Leave the existing tag and deployed content intact; revert the bad release metadata if necessary.

**Verify** — Release record maps uniquely to an approved digest and downstream deployment references it.

**Prevent** — Unique build identifiers and verified digest promotion; no mutable production tags.

[image tag mutability](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-tag-mutability.html) · [docker push ecr image](https://docs.aws.amazon.com/AmazonECR/latest/userguide/docker-push-ecr-image.html) · [describe images](https://docs.aws.amazon.com/cli/latest/reference/ecr/describe-images.html)

## Case CT404

[CT404 · ECS tasks cannot pull images in private subnets but public test tasks succeed. How do you investigate?](../interview-questions/aws-containers-scenarios-and-tricky.md#ct404)

**Scope** — Image pulls fail or time out only on a private network path.

**R/P · Evidence and commands** —

```bash
aws ecs describe-tasks --cluster "${ECS_CLUSTER:?set approved ECS_CLUSTER}" --tasks "${TASK_ARN:?set approved TASK_ARN}" --query 'tasks[].{TaskDefinition:taskDefinition,Status:lastStatus,StoppedReason:stoppedReason,Containers:containers[].{Name:name,Status:lastStatus,Exit:exitCode,Reason:reason,Image:image,ImageDigest:imageDigest}}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws ecs describe-task-definition --task-definition "${TASK_DEFINITION:?set approved TASK_DEFINITION}" --query 'taskDefinition.{Cpu:cpu,Memory:memory,TaskRole:taskRoleArn,ExecutionRole:executionRoleArn,Network:networkMode,Runtime:runtimePlatform,Containers:containerDefinitions[].{Name:name,Image:image,Ports:portMappings,LogDriver:logConfiguration.logDriver}}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws ecr describe-images --registry-id "${REGISTRY_ACCOUNT:?set approved REGISTRY_ACCOUNT}" --repository-name "${ECR_REPO:?set approved ECR_REPO}" --image-ids imageTag="${IMAGE_TAG:?set approved image tag}" --query 'imageDetails[].{Digest:imageDigest,Tags:imageTags,Pushed:imagePushedAt}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Timed-out ECR endpoints or layer requests suggest network path investigation; AccessDenied points to policy/identity. Verify endpoints/subnets in the scoped account rather than changing access.

**Mitigate · C** — I would first distinguish connection and authorization errors using the stopped reasons. Then I would check whether the failing runtime reaches required ECR endpoints and image-layer S3 access, including private DNS, endpoint policy, security controls and any required egress. I would compare the failing subnet/role with the working setup instead of making tasks public. If the private path was recently changed I would restore the verified scoped route.

**Rollback** — Rollback the specific network configuration change, preserve private placement, and keep healthy capacity serving.

**Verify** — Fresh tasks in affected subnets can retrieve the intended digest and start successfully without exposing service ports.

**Prevent** — Private cold-pull tests, endpoint policy checks and subnet capacity review.

[vpc endpoints](https://docs.aws.amazon.com/AmazonECR/latest/userguide/vpc-endpoints.html) · [task_cannot_pull_image](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_cannot_pull_image.html) · [task networking awsvpc](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-networking-awsvpc.html) · [task_execution_IAM_role](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_execution_IAM_role.html) · [describe tasks](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-tasks.html) · [describe task definition](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-task-definition.html)

## Case CT405

[CT405 · An ECS service deployment remains pending and desired count is not met. What do you inspect?](../interview-questions/aws-containers-scenarios-and-tricky.md#ct405)

**Scope** — The service requested more tasks but running count stays below desired; understand whether EC2 or Fargate capacity is used.

**R/P · Evidence and commands** —

```bash
aws ecs describe-services --cluster "${ECS_CLUSTER:?set approved ECS_CLUSTER}" --services "${ECS_SERVICE:?set approved ECS_SERVICE}" --query 'services[].{TaskDefinition:taskDefinition,Desired:desiredCount,Running:runningCount,Pending:pendingCount,Deployments:deployments,Events:events[0:5].message}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws ecs describe-clusters --clusters "${ECS_CLUSTER:?set approved ECS_CLUSTER}" --query 'clusters[].{Status:status,Running:runningTasksCount,Pending:pendingTasksCount,ContainerInstances:registeredContainerInstancesCount,Providers:capacityProviders}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Events often name insufficient CPU/memory, incompatible constraints or infrastructure issues. Cluster aggregate count alone doesn't identify Fargate quota or IP problems.

**Mitigate · C** — I would inspect service events for unsuccessful placement, then compare requested resources, capacity provider strategy, cluster capacity, subnet IP availability and quotas. A pending task may not even have started the container, so changing the image is premature. I would resolve the actual constraint, for example use a compatible capacity plan or restore a known-good task definition, while protecting running tasks.

**Rollback** — Revert the unvalidated service capacity or task resource change if it caused placement failure; do not indiscriminately terminate tasks.

**Verify** — Desired, running and healthy counts converge, and placement events no longer report the original constraint.

**Prevent** — Capacity and subnet alarms, validated task resource combinations and rollout headroom.

[ecs_services](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs_services.html) · [service event messages](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-event-messages.html) · [capacity launch type comparison](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/capacity-launch-type-comparison.html) · [service auto scaling](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-auto-scaling.html) · [task networking awsvpc](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-networking-awsvpc.html) · [describe services](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-services.html) · [describe clusters](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-clusters.html) · [describe capacity providers](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-capacity-providers.html)

## Case CT406

[CT406 · An ECS service starts its tasks then replaces them repeatedly. How do you isolate failure?](../interview-questions/aws-containers-scenarios-and-tricky.md#ct406)

**Scope** — Tasks reach RUNNING, later stop, then replacements start. User error rate rises.

**R/P · Evidence and commands** —

```bash
aws ecs describe-services --cluster "${ECS_CLUSTER:?set approved ECS_CLUSTER}" --services "${ECS_SERVICE:?set approved ECS_SERVICE}" --query 'services[].{TaskDefinition:taskDefinition,Desired:desiredCount,Running:runningCount,Pending:pendingCount,Deployments:deployments,Events:events[0:5].message}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws ecs describe-tasks --cluster "${ECS_CLUSTER:?set approved ECS_CLUSTER}" --tasks "${TASK_ARN:?set approved TASK_ARN}" --query 'tasks[].{TaskDefinition:taskDefinition,Status:lastStatus,StoppedReason:stoppedReason,Containers:containers[].{Name:name,Status:lastStatus,Exit:exitCode,Reason:reason,Image:image,ImageDigest:imageDigest}}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws elbv2 describe-target-health --target-group-arn "${TG_ARN:?set approved TG_ARN}" --query 'TargetHealthDescriptions[].{Target:Target.Id,Port:Target.Port,State:TargetHealth.State,Reason:TargetHealth.Reason}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws logs filter-log-events --log-group-name "${LOG_GROUP:?set approved log group}" --start-time "${START_EPOCH_MS:?set approved start ms}" --end-time "${END_EPOCH_MS:?set approved end ms}" --max-items 25 --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — A nonzero exit plus app evidence differs from a running target that fails ELB health. Review actual reason, not only lifecycle status. Review only the authorized bounded log range, avoiding private data and secrets.

**Mitigate · C** — I would inspect the stopped reason and per-container exit codes, service events and load balancer target health. If container exits are causing it, I focus on the startup or application logs and resource configuration. If targets fail health checks but containers stay running, I check the exact health port, path and permitted connection. I would halt unsafe rollout and restore a verified revision if failures follow a new deployment.

**Rollback** — Return to a compatible last healthy deployment under the agreed procedure; don't disable checks just to appear healthy.

**Verify** — Fresh tasks stay running and become healthy for a sufficient observation window and representative requests succeed.

**Prevent** — Useful liveness/readiness behavior, startup time budgets and deployment detection with rollback tests.

[stopped task errors](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/stopped-task-errors.html) · [service event messages](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-event-messages.html) · [service load balancing](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-load-balancing.html) · [deployment circuit breaker](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-circuit-breaker.html) · [describe services](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-services.html) · [describe tasks](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-tasks.html) · [describe target health](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html) · [filter log events](https://docs.aws.amazon.com/cli/latest/reference/logs/filter-log-events.html)

## Case CT407

[CT407 · ECS application gets AccessDenied on S3 but image pulls successfully. What next?](../interview-questions/aws-containers-scenarios-and-tricky.md#ct407)

**Scope** — Container starts normally, but business requests that access S3 fail.

**R/P · Evidence and commands** —

```bash
aws ecs describe-task-definition --task-definition "${TASK_DEFINITION:?set approved TASK_DEFINITION}" --query 'taskDefinition.{Cpu:cpu,Memory:memory,TaskRole:taskRoleArn,ExecutionRole:executionRoleArn,Network:networkMode,Runtime:runtimePlatform,Containers:containerDefinitions[].{Name:name,Image:image,Ports:portMappings,LogDriver:logConfiguration.logDriver}}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws ecs describe-tasks --cluster "${ECS_CLUSTER:?set approved ECS_CLUSTER}" --tasks "${TASK_ARN:?set approved TASK_ARN}" --query 'tasks[].{TaskDefinition:taskDefinition,Status:lastStatus,StoppedReason:stoppedReason,Containers:containers[].{Name:name,Status:lastStatus,Exit:exitCode,Reason:reason,Image:image,ImageDigest:imageDigest}}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — The task definition lists its configured role; actual application caller evidence is still needed to validate the SDK is using it.

**Mitigate · C** — I would identify the failing API action and actual AWS caller in the running application using safe approved diagnostic evidence. Then I would inspect the task role and target resource policy, checking relevant conditions, permissions boundaries and role trust. The execution role was able to pull the image, but that does not grant application permissions. I would correct only the intended application role or resource policy after approval.

**Rollback** — Remove any broader emergency privilege, restore known-good role configuration if the release regressed identity.

**Verify** — A representative intended S3 operation succeeds and a harmless out-of-scope check remains denied.

**Prevent** — Separate runtime and execution roles, scoped policy tests and credential-chain verification.

[task iam roles](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-iam-roles.html) · [task_execution_IAM_role](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_execution_IAM_role.html) · [ecs iam role overview](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs-iam-role-overview.html) · [describe task definition](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-task-definition.html) · [describe tasks](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-tasks.html)

## Case CT408

[CT408 · The ECS rollout is blocked after a new task definition with higher CPU and memory. What do you do?](../interview-questions/aws-containers-scenarios-and-tricky.md#ct408)

**Scope** — The service deploys a larger revision, old tasks still run, new tasks fail placement or configuration.

**R/P · Evidence and commands** —

```bash
aws ecs describe-services --cluster "${ECS_CLUSTER:?set approved ECS_CLUSTER}" --services "${ECS_SERVICE:?set approved ECS_SERVICE}" --query 'services[].{TaskDefinition:taskDefinition,Desired:desiredCount,Running:runningCount,Pending:pendingCount,Deployments:deployments,Events:events[0:5].message}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws ecs describe-task-definition --task-definition "${TASK_DEFINITION:?set approved TASK_DEFINITION}" --query 'taskDefinition.{Cpu:cpu,Memory:memory,TaskRole:taskRoleArn,ExecutionRole:executionRoleArn,Network:networkMode,Runtime:runtimePlatform,Containers:containerDefinitions[].{Name:name,Image:image,Ports:portMappings,LogDriver:logConfiguration.logDriver}}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Compare task CPU/memory separately using permitted task definition summary, plus service placement or invalid configuration events.

**Mitigate · C** — I would compare the old and new resource requests, valid Fargate CPU/memory combinations or available EC2 capacity, deployment percentages and service events. If the new task cannot fit the allowed rollout surge or runtime constraints, I would not stop old tasks blindly. I would restore the known-good definition or arrange an approved capacity change, then canary the corrected revision under realistic load.

**Rollback** — Return to the prior compatible task definition and preserve healthy targets; confirm persistent state compatibility.

**Verify** — New tasks place, pass checks, sustain the intended workload and the rollout completes.

**Prevent** — Test resource configurations and deployment capacity before changing task size.

[deployment type ecs](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-type-ecs.html) · [service_definition_parameters](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service_definition_parameters.html) · [capacity launch type comparison](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/capacity-launch-type-comparison.html) · [AWS_Fargate](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html) · [deployment circuit breaker](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-circuit-breaker.html) · [describe services](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-services.html) · [describe task definition](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-task-definition.html)

## Case CT409

[CT409 · ECS tasks are running but ALB returns errors. How do you investigate?](../interview-questions/aws-containers-scenarios-and-tricky.md#ct409)

**Scope** — A service has running tasks but the client path fails; establish which target group and route are affected.

**R/P · Evidence and commands** —

```bash
aws ecs describe-services --cluster "${ECS_CLUSTER:?set approved ECS_CLUSTER}" --services "${ECS_SERVICE:?set approved ECS_SERVICE}" --query 'services[].{TaskDefinition:taskDefinition,Desired:desiredCount,Running:runningCount,Pending:pendingCount,Deployments:deployments,Events:events[0:5].message}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws ecs describe-task-definition --task-definition "${TASK_DEFINITION:?set approved TASK_DEFINITION}" --query 'taskDefinition.{Cpu:cpu,Memory:memory,TaskRole:taskRoleArn,ExecutionRole:executionRoleArn,Network:networkMode,Runtime:runtimePlatform,Containers:containerDefinitions[].{Name:name,Image:image,Ports:portMappings,LogDriver:logConfiguration.logDriver}}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws elbv2 describe-target-health --target-group-arn "${TG_ARN:?set approved TG_ARN}" --query 'TargetHealthDescriptions[].{Target:Target.Id,Port:Target.Port,State:TargetHealth.State,Reason:TargetHealth.Reason}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Target.NotInUse or mismatch suggests ELB configuration; timeout might indicate network or application behavior; running count isn't readiness.

**Mitigate · C** — I would check the ECS-to-target-group attachment, actual container port, awsvpc target type, security group path and target health. Then I would compare the application response to its health endpoint and inspect real client traffic. If the ALB is targeting the wrong port or group after deployment, I would restore the intended service integration declaratively and validate before full rollout.

**Rollback** — Restore previous working service/routing configuration, retaining verified tasks.

**Verify** — Targets healthy, expected backend responds on real routes, and error count and latency recover.

**Prevent** — Deployment checks verify ports, target type, health path and route ownership.

[service load balancing](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-load-balancing.html) · [task networking awsvpc](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-networking-awsvpc.html) · [ecs_services](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs_services.html) · [describe services](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-services.html) · [describe task definition](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-task-definition.html) · [describe target health](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html)

## Case CT410

[CT410 · A new ECS task cannot initialize logging or a referenced secret. What do you inspect?](../interview-questions/aws-containers-scenarios-and-tricky.md#ct410)

**Scope** — Tasks fail before business code starts, with a resource initialization error involving logs or secrets.

**R/P · Evidence and commands** —

```bash
aws ecs describe-tasks --cluster "${ECS_CLUSTER:?set approved ECS_CLUSTER}" --tasks "${TASK_ARN:?set approved TASK_ARN}" --query 'tasks[].{TaskDefinition:taskDefinition,Status:lastStatus,StoppedReason:stoppedReason,Containers:containers[].{Name:name,Status:lastStatus,Exit:exitCode,Reason:reason,Image:image,ImageDigest:imageDigest}}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws ecs describe-task-definition --task-definition "${TASK_DEFINITION:?set approved TASK_DEFINITION}" --query 'taskDefinition.{Cpu:cpu,Memory:memory,TaskRole:taskRoleArn,ExecutionRole:executionRoleArn,Network:networkMode,Runtime:runtimePlatform,Containers:containerDefinitions[].{Name:name,Image:image,Ports:portMappings,LogDriver:logConfiguration.logDriver}}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Read resource-initialization error text; verify only approved resource metadata and relevant permissions. Avoid outputting secret config.

**Mitigate · C** — I would inspect the task stopped reason and named dependency in the error, then confirm log group, Region and secret reference, execution role permissions and network access to the relevant AWS services. I would not display secret values. If a config change used the wrong resource reference, I would restore the verified configuration and ensure startup can retrieve the required resource.

**Rollback** — Restore the approved secret reference and logging config, without granting wildcard access or suppressing error visibility.

**Verify** — Fresh tasks initialize, sanitized logs reach correct group and business functions pass without exposing secret data.

**Prevent** — Validate references and execution-role policy in the deployment pipeline.

[using_awslogs](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/using_awslogs.html) · [specifying sensitive data](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/specifying-sensitive-data.html) · [task_execution_IAM_role](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_execution_IAM_role.html) · [stopped task errors](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/stopped-task-errors.html) · [describe tasks](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-tasks.html) · [describe task definition](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-task-definition.html)

## Case CT411

[CT411 · EKS Pod shows ImagePullBackOff although the image exists in ECR. What next?](../interview-questions/aws-containers-scenarios-and-tricky.md#ct411)

**Scope** — EKS workload is stuck pulling an image. Identify the actual compute mode and exact image reference.

**R/P · Evidence and commands** —

```bash
kubectl --context "${KUBE_CONTEXT:?set approved KUBE_CONTEXT}" --namespace "${KUBE_NAMESPACE:?set approved KUBE_NAMESPACE}" get pod "${POD:?set approved POD}" -o jsonpath='{.spec.serviceAccountName}{"\n"}{range .status.containerStatuses[*]}{.name}{" "}{.imageID}{" "}{.state.waiting.reason}{" "}{.state.terminated.reason}{"\n"}{end}'
kubectl --context "${KUBE_CONTEXT:?set approved KUBE_CONTEXT}" --namespace "${KUBE_NAMESPACE:?set approved KUBE_NAMESPACE}" get events --field-selector involvedObject.kind=Pod,involvedObject.name="${POD:?set approved POD}" --sort-by=.lastTimestamp
aws ecr describe-images --registry-id "${REGISTRY_ACCOUNT:?set approved REGISTRY_ACCOUNT}" --repository-name "${ECR_REPO:?set approved ECR_REPO}" --image-ids imageTag="${IMAGE_TAG:?set approved image tag}" --query 'imageDetails[].{Digest:imageDigest,Tags:imageTags,Pushed:imagePushedAt}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Event text distinguishes missing tag/manifest, unauthorized or network timeout; actual node or Fargate execution environment determines role.

**Mitigate · C** — I would inspect the Pod status/events, verify registry and digest, and identify whether the node role or Fargate pod execution role is responsible. I would check repository permissions and network reachability for ECR and supporting image-layer access. If a new image reference is invalid, I would restore the approved last working manifest through GitOps or deployment workflow. I would not assign a Pod Identity role just to fix platform image pulls.

**Rollback** — Restore the last known compatible image reference and keep prior ready replicas where available.

**Verify** — A newly scheduled Pod pulls the intended digest, reaches Ready and serves actual requests.

**Prevent** — Immutable image references, cold-pull checks and isolated workload vs platform permissions.

[ECR_on_EKS](https://docs.aws.amazon.com/AmazonECR/latest/userguide/ECR_on_EKS.html) · [pod execution role](https://docs.aws.amazon.com/eks/latest/userguide/pod-execution-role.html) · [create node role](https://docs.aws.amazon.com/eks/latest/userguide/create-node-role.html) · [vpc endpoints](https://docs.aws.amazon.com/AmazonECR/latest/userguide/vpc-endpoints.html) · [troubleshooting](https://docs.aws.amazon.com/eks/latest/userguide/troubleshooting.html) · [describe images](https://docs.aws.amazon.com/cli/latest/reference/ecr/describe-images.html) · [kubectl_get](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_get/) · [field selectors](https://kubernetes.io/docs/concepts/overview/working-with-objects/field-selectors/) · [jsonpath](https://kubernetes.io/docs/reference/kubectl/jsonpath/)

## Case CT412

[CT412 · An EKS workload starts but receives AWS AccessDenied. How do you check IRSA or Pod Identity?](../interview-questions/aws-containers-scenarios-and-tricky.md#ct412)

**Scope** — Pods are Ready, but an intended AWS API operation fails.

**R/P · Evidence and commands** —

```bash
kubectl --context "${KUBE_CONTEXT:?set approved KUBE_CONTEXT}" --namespace "${KUBE_NAMESPACE:?set approved KUBE_NAMESPACE}" get pod "${POD:?set approved POD}" -o jsonpath='{.spec.serviceAccountName}{"\n"}{range .status.containerStatuses[*]}{.name}{" "}{.imageID}{" "}{.state.waiting.reason}{" "}{.state.terminated.reason}{"\n"}{end}'
aws eks list-pod-identity-associations --cluster-name "${EKS_CLUSTER:?set approved EKS_CLUSTER}" --namespace "${KUBE_NAMESPACE:?set approved KUBE_NAMESPACE}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
kubectl --context "${KUBE_CONTEXT:?set approved KUBE_CONTEXT}" --namespace "${KUBE_NAMESPACE:?set approved KUBE_NAMESPACE}" get serviceaccount "${SERVICE_ACCOUNT:?set approved SERVICE_ACCOUNT}" -o jsonpath='{.metadata.annotations.eks\.amazonaws\.com/role-arn}{"\n"}'
```

**Interpret** — Association/annotation indicates intended configuration, not actual credential use. Test permitted caller identity from the workload context without exposing tokens.

**Mitigate · C** — I would first identify the actual AWS caller and failed service action using safe logs or an approved runtime identity check. Then I would confirm the Pod's service account and configured identity mechanism. With IRSA I inspect the OIDC provider and role trust conditions; with Pod Identity I inspect the association and supported agent/SDK. I would fix the least-privilege mapping, not grant the node all application privileges.

**Rollback** — Remove broad grants and restore verified service account/association configuration if needed.

**Verify** — The intended application operation succeeds with the expected role; out-of-scope operation remains denied.

**Prevent** — Explicit workload role ownership and safe caller-identity tests before deployment.

[iam roles for service accounts](https://docs.aws.amazon.com/eks/latest/userguide/iam-roles-for-service-accounts.html) · [pod identities](https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html) · [service accounts](https://docs.aws.amazon.com/eks/latest/userguide/service-accounts.html) · [access entries](https://docs.aws.amazon.com/eks/latest/userguide/access-entries.html) · [list pod identity associations](https://docs.aws.amazon.com/cli/latest/reference/eks/list-pod-identity-associations.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html) · [kubectl_get](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_get/) · [field selectors](https://kubernetes.io/docs/concepts/overview/working-with-objects/field-selectors/) · [jsonpath](https://kubernetes.io/docs/reference/kubectl/jsonpath/)

## Case CT413

[CT413 · EKS Pods remain pending after scaling replicas during a traffic spike. How do you narrow it down?](../interview-questions/aws-containers-scenarios-and-tricky.md#ct413)

**Scope** — Desired Pods rise but several remain Pending; determine whether scheduler or CNI allocation is failing.

**R/P · Evidence and commands** —

```bash
kubectl --context "${KUBE_CONTEXT:?set approved KUBE_CONTEXT}" --namespace "${KUBE_NAMESPACE:?set approved KUBE_NAMESPACE}" get pods -o wide
kubectl --context "${KUBE_CONTEXT:?set approved KUBE_CONTEXT}" --namespace "${KUBE_NAMESPACE:?set approved KUBE_NAMESPACE}" get events --field-selector involvedObject.kind=Pod,involvedObject.name="${POD:?set approved POD}" --sort-by=.lastTimestamp
kubectl --context "${KUBE_CONTEXT:?set approved KUBE_CONTEXT}" get nodes -o wide
aws eks describe-nodegroup --cluster-name "${EKS_CLUSTER:?set approved EKS_CLUSTER}" --nodegroup-name "${NODE_GROUP:?set approved NODE_GROUP}" --query 'nodegroup.{Status:status,Scaling:scalingConfig,Health:health,Subnets:subnets}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Unschedulable events and CNI errors are different phases; managed node group read applies only if that compute type is used.

**Mitigate · C** — I would inspect Pod events for insufficient CPU/memory, affinity, taints, topology or networking setup. Then I would inspect available nodes and the relevant capacity provider or managed node group state. If the VPC CNI cannot allocate IPs, adding nodes blindly may make it worse. I would correct the verified capacity or placement issue, preserve available replicas and validate a newly scheduled Pod.

**Rollback** — Return the emergency scaling or placement change if it creates extra failure; avoid removing existing healthy Pods.

**Verify** — Pending reasons clear, new Pods schedule and become Ready, and user traffic stabilizes.

**Prevent** — Capacity/IP headroom, scaling alerts and realistic resource requests.

[autoscaling](https://docs.aws.amazon.com/eks/latest/userguide/autoscaling.html) · [managing vpc cni](https://docs.aws.amazon.com/eks/latest/userguide/managing-vpc-cni.html) · [choosing instance type](https://docs.aws.amazon.com/eks/latest/userguide/choosing-instance-type.html) · [eks compute](https://docs.aws.amazon.com/eks/latest/userguide/eks-compute.html) · [troubleshooting](https://docs.aws.amazon.com/eks/latest/userguide/troubleshooting.html) · [describe nodegroup](https://docs.aws.amazon.com/cli/latest/reference/eks/describe-nodegroup.html) · [kubectl_get](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_get/) · [field selectors](https://kubernetes.io/docs/concepts/overview/working-with-objects/field-selectors/)

## Case CT414

[CT414 · A new EKS managed node group does not join the cluster. What do you inspect?](../interview-questions/aws-containers-scenarios-and-tricky.md#ct414)

**Scope** — The control plane exists, but replacement nodes do not become Ready or register.

**R/P · Evidence and commands** —

```bash
aws eks describe-cluster --name "${EKS_CLUSTER:?set approved EKS_CLUSTER}" --query 'cluster.{Status:status,Version:version,Endpoint:endpoint,Access:accessConfig,Vpc:resourcesVpcConfig,Logging:logging}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws eks describe-nodegroup --cluster-name "${EKS_CLUSTER:?set approved EKS_CLUSTER}" --nodegroup-name "${NODE_GROUP:?set approved NODE_GROUP}" --query 'nodegroup.{Status:status,Health:health,Role:nodeRole,Version:version,Release:releaseVersion}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
kubectl --context "${KUBE_CONTEXT:?set approved KUBE_CONTEXT}" get nodes -o wide
```

**Interpret** — Managed node group health issue plus absence/NotReady Kubernetes state narrows failure; verify exact node boot/network evidence.

**Mitigate · C** — I would inspect node group status and health issues, actual EC2/node identity and reachability to the EKS API and required services. I would verify the documented node authorization method, compatible AMI and bootstrap configuration, network path and private endpoint/DNS behavior. If the new group is misconfigured, I would preserve the old capacity and restore an approved compatible configuration rather than increase the new group repeatedly.

**Rollback** — Keep the previous working node group and pause workload migration until the new one registers and is validated.

**Verify** — New nodes become Ready, core add-ons and workload scheduling function, and older capacity can be retired through an approved process.

**Prevent** — Test node boot and registration, node role access and version compatibility before replacing groups.

[managed node groups](https://docs.aws.amazon.com/eks/latest/userguide/managed-node-groups.html) · [create node role](https://docs.aws.amazon.com/eks/latest/userguide/create-node-role.html) · [troubleshooting](https://docs.aws.amazon.com/eks/latest/userguide/troubleshooting.html) · [private clusters](https://docs.aws.amazon.com/eks/latest/userguide/private-clusters.html) · [cluster endpoint](https://docs.aws.amazon.com/eks/latest/userguide/cluster-endpoint.html) · [describe cluster](https://docs.aws.amazon.com/cli/latest/reference/eks/describe-cluster.html) · [describe nodegroup](https://docs.aws.amazon.com/cli/latest/reference/eks/describe-nodegroup.html) · [kubectl_get](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_get/) · [field selectors](https://kubernetes.io/docs/concepts/overview/working-with-objects/field-selectors/)

## Case CT415

[CT415 · EKS Ingress never receives an ALB address. How would you debug?](../interview-questions/aws-containers-scenarios-and-tricky.md#ct415)

**Scope** — An Ingress was applied, but address remains empty or routing never appears.

**R/P · Evidence and commands** —

```bash
kubectl --context "${KUBE_CONTEXT:?set approved KUBE_CONTEXT}" --namespace "${KUBE_NAMESPACE:?set approved KUBE_NAMESPACE}" get ingress -o wide
kubectl --context "${KUBE_CONTEXT:?set approved KUBE_CONTEXT}" --namespace "${KUBE_NAMESPACE:?set approved KUBE_NAMESPACE}" get events --field-selector involvedObject.kind=Ingress --sort-by=.lastTimestamp
kubectl --context "${KUBE_CONTEXT:?set approved KUBE_CONTEXT}" --namespace "${KUBE_NAMESPACE:?set approved KUBE_NAMESPACE}" get service -o wide
```

**Interpret** — Review controller events for reconciliation errors; address presence still requires real route verification.

**Mitigate · C** — I would first check the Ingress class and controller ownership, then inspect events and the compatible controller's status or managed Auto Mode conditions. I would check controller IAM identity, subnet discovery/selection and expected load balancer type. If it was created but targets are unhealthy, I would inspect the Service endpoints and ELB target health instead. I would restore the intended manifest or permission scope, not manually create an unrelated load balancer as a shortcut.

**Rollback** — Revert the incorrect GitOps/manifest change and keep traffic on the known-good ingress where possible.

**Verify** — Ingress receives expected address, healthy targets are registered, and intended routes/TLS succeed.

**Prevent** — Validate ingress class, controller credentials, subnets and health path in deployment checks.

[alb ingress](https://docs.aws.amazon.com/eks/latest/userguide/alb-ingress.html) · [eks add ons](https://docs.aws.amazon.com/eks/latest/userguide/eks-add-ons.html) · [access entries](https://docs.aws.amazon.com/eks/latest/userguide/access-entries.html) · [troubleshooting](https://docs.aws.amazon.com/eks/latest/userguide/troubleshooting.html) · [kubectl_get](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_get/) · [field selectors](https://kubernetes.io/docs/concepts/overview/working-with-objects/field-selectors/)

## Case CT416

[CT416 · An EKS add-on update causes DNS or Pod networking failures. What next?](../interview-questions/aws-containers-scenarios-and-tricky.md#ct416)

**Scope** — After an add-on change, previously working Pods cannot resolve names or new Pods fail network setup.

**R/P · Evidence and commands** —

```bash
aws eks describe-addon --cluster-name "${EKS_CLUSTER:?set approved EKS_CLUSTER}" --addon-name "${ADDON_NAME:?set approved ADDON_NAME}" --query 'addon.{Status:status,Version:addonVersion,Health:health}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
kubectl --context "${KUBE_CONTEXT:?set approved KUBE_CONTEXT}" --namespace kube-system get pods -o wide
kubectl --context "${KUBE_CONTEXT:?set approved KUBE_CONTEXT}" --namespace "${KUBE_NAMESPACE:?set approved KUBE_NAMESPACE}" get events --field-selector involvedObject.kind=Pod,involvedObject.name="${POD:?set approved POD}" --sort-by=.lastTimestamp
```

**Interpret** — Managed add-on status identifies controller update/health; system Pod conditions and affected workload events indicate actual failure.

**Mitigate · C** — I would identify the changed add-on, check its service status and relevant system Pod events/logs, and compare its version/configuration against the cluster and nodes. I would distinguish DNS resolution issues from CNI IP allocation or node failures before mitigation. If the update caused a regression I would use an approved documented compatible recovery version or configuration and preserve current workloads as far as possible.

**Rollback** — Restore a supported known-good add-on configuration if supported; avoid improvising control-plane downgrades.

**Verify** — Core system components healthy, fresh Pods obtain connectivity, DNS works and representative application traffic succeeds.

**Prevent** — Compatibility checks, nonproduction testing, staged add-on updates and recovery documentation.

[eks add ons](https://docs.aws.amazon.com/eks/latest/userguide/eks-add-ons.html) · [managing vpc cni](https://docs.aws.amazon.com/eks/latest/userguide/managing-vpc-cni.html) · [update cluster](https://docs.aws.amazon.com/eks/latest/userguide/update-cluster.html) · [troubleshooting](https://docs.aws.amazon.com/eks/latest/userguide/troubleshooting.html) · [describe addon](https://docs.aws.amazon.com/cli/latest/reference/eks/describe-addon.html) · [kubectl_get](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_get/) · [field selectors](https://kubernetes.io/docs/concepts/overview/working-with-objects/field-selectors/)

## Case CT417

[CT417 · A deployment rollback fails because the previous image disappeared from ECR. How do you recover?](../interview-questions/aws-containers-scenarios-and-tricky.md#ct417)

**Scope** — The prior service revision or manifest references an image that can no longer be pulled.

**R/P · Evidence and commands** —

```bash
aws ecr describe-images --registry-id "${REGISTRY_ACCOUNT:?set approved REGISTRY_ACCOUNT}" --repository-name "${ECR_REPO:?set approved ECR_REPO}" --image-ids imageDigest="${IMAGE_DIGEST:?set verified digest}" --query 'imageDetails[].{Digest:imageDigest,Tags:imageTags}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws ecs describe-services --cluster "${ECS_CLUSTER:?set approved ECS_CLUSTER}" --services "${ECS_SERVICE:?set approved ECS_SERVICE}" --query 'services[].{TaskDefinition:taskDefinition,Desired:desiredCount,Running:runningCount,Pending:pendingCount,Deployments:deployments,Events:events[0:5].message}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Missing image detail indicates inaccessible or missing artifact for CLI caller; compare actual prior digest and authorized replica registry.

**Mitigate · C** — I would verify the prior digest and whether an approved identical artifact exists in another retained repository or Region. If it does, I would verify the content identity and follow approved artifact restoration. If not, rebuilding from the previous exact source with recorded dependencies and provenance may produce a new digest and needs revalidation; it is not the same artifact by assumption. I would keep any healthy existing replicas running until a tested recovery is available.

**Rollback** — Do not repeatedly replace healthy tasks that still have usable cached content. Restore a tested compatible artifact through the authorized process.

**Verify** — A fresh replacement pulls an approved recovered digest and passes real traffic and data compatibility checks.

**Prevent** — Lifecycle previews, inventory of deployed and rollback digests, retention window and tested regional artifact recovery.

[LifecyclePolicies](https://docs.aws.amazon.com/AmazonECR/latest/userguide/LifecyclePolicies.html) · [replication](https://docs.aws.amazon.com/AmazonECR/latest/userguide/replication.html) · [image tag mutability](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-tag-mutability.html) · [deployment type ecs](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-type-ecs.html) · [describe images](https://docs.aws.amazon.com/cli/latest/reference/ecr/describe-images.html)
