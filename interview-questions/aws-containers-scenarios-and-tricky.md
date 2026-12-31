# AWS ECR, ECS and EKS · 31 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/aws-containers.md) · [Concepts](aws-containers.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. ECR publishing, pulling and retention](#topic-1) · 11 questions · [Scenarios](#ct401) / [Tricky questions](#ct501)
- [2. ECS deployment, capacity and application runtime](#topic-2) · 10 questions · [Scenarios](#ct405) / [Tricky questions](#ct504)
- [3. EKS identity, scheduling and operations](#topic-3) · 10 questions · [Scenarios](#ct412) / [Tricky questions](#ct505)

<a name="topic-1"></a>
## 1. ECR publishing, pulling and retention

**Scenarios**

<a name="ct401"></a>
### 1. An ECS deployment reports CannotPullContainerError. What next?

**Situation and task**

A new ECS service revision fails to start; older tasks may still be serving. Confirm account, Region, launch environment and whether the error affects all tasks.

**Action**

I would inspect the stopped task reason, exact image reference and task definition. I would verify the expected image digest exists in the correct ECR account and Region. Depending on the actual error, I check the execution or container instance role, repository access and network path including ECR and S3 access. If the image is missing or misreferenced, I restore the approved existing digest rather than broaden IAM permissions.

**Result to verify**

New cold-start tasks pull the intended digest and become healthy, including real traffic and deployment stabilization.

**Rollback boundary**

Revert to the last verified task definition if new tasks cannot start; retain working tasks and avoid changing application roles as a shortcut.

**Follow-up — What distinguishes missing manifest from timeout or AccessDenied?**

Registry/image absence, permission denial and unreachable endpoint suggest different evidence and fixes.

**Prevent recurrence**

Immutable image references, scoped pull permissions and cold-start checks in the release gate.

[Commands and interpretation](../cheatsheets/aws-containers.md#case-ct401)

*References:* P0 · Original scenario · [task_cannot_pull_image](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_cannot_pull_image.html) · [registry_auth](https://docs.aws.amazon.com/AmazonECR/latest/userguide/registry_auth.html) · [task_execution_IAM_role](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_execution_IAM_role.html) · [ECR_on_EKS](https://docs.aws.amazon.com/AmazonECR/latest/userguide/ECR_on_EKS.html) · [vpc endpoints](https://docs.aws.amazon.com/AmazonECR/latest/userguide/vpc-endpoints.html) · [describe tasks](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-tasks.html) · [describe task definition](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-task-definition.html) · [describe images](https://docs.aws.amazon.com/cli/latest/reference/ecr/describe-images.html)

<a name="ct402"></a>
### 2. The CI pipeline receives ECR push AccessDenied although Docker login succeeded. What do you check?

**Situation and task**

A build completes and authenticates but cannot publish to the intended repository.

**Action**

I would confirm the pipeline's actual AWS role and target account/Region, then examine the exact denied ECR operation and intended repository. The login token and push authorization are different checks. I would compare identity and repository policies and the build's tagging target, then request or apply the approved narrowly scoped correction. I would avoid logging tokens or substituting personal credentials.

**Result to verify**

The authorized role can push the approved repository and the recorded digest matches the build; deployment identity stays separate.

**Rollback boundary**

Remove any inappropriate temporary permission and revert to the last approved deployment if publishing remains blocked.

**Follow-up — Would granting ecr:GetAuthorizationToken alone allow a push?**

No. Token authentication doesn't grant layer upload or image publication actions.

**Prevent recurrence**

Temporary workload credentials, least-privilege pipeline roles and explicit regional repository targets.

[Commands and interpretation](../cheatsheets/aws-containers.md#case-ct402)

*References:* P0 · Original scenario · [image push iam](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-push-iam.html) · [registry_auth](https://docs.aws.amazon.com/AmazonECR/latest/userguide/registry_auth.html) · [repository policies](https://docs.aws.amazon.com/AmazonECR/latest/userguide/repository-policies.html) · [docker push ecr image](https://docs.aws.amazon.com/AmazonECR/latest/userguide/docker-push-ecr-image.html) · [describe repositories](https://docs.aws.amazon.com/cli/latest/reference/ecr/describe-repositories.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)

<a name="ct403"></a>
### 3. A release tag already exists in ECR and the pipeline cannot overwrite it. What next?

**Situation and task**

An image publish fails with a tag conflict in an immutable repository.

**Action**

I would confirm whether that release already exists, compare its digest with the candidate artifact and check the repository's immutability setting. If it is the same content, the pipeline may reuse the validated digest according to release policy. If it is different content, I would publish under a new approved unique version rather than disable immutability. I would confirm why the release identifier was reused.

**Result to verify**

Release record maps uniquely to an approved digest and downstream deployment references it.

**Rollback boundary**

Leave the existing tag and deployed content intact; revert the bad release metadata if necessary.

**Follow-up — Could deleting the old tag solve it?**

It could break running fleet replacements or rollback, and it is not a safe default.

**Prevent recurrence**

Unique build identifiers and verified digest promotion; no mutable production tags.

[Commands and interpretation](../cheatsheets/aws-containers.md#case-ct403)

*References:* P0 · Original scenario · [image tag mutability](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-tag-mutability.html) · [docker push ecr image](https://docs.aws.amazon.com/AmazonECR/latest/userguide/docker-push-ecr-image.html) · [describe images](https://docs.aws.amazon.com/cli/latest/reference/ecr/describe-images.html)

<a name="ct404"></a>
### 4. ECS tasks cannot pull images in private subnets but public test tasks succeed. How do you investigate?

**Situation and task**

Image pulls fail or time out only on a private network path.

**Action**

I would first distinguish connection and authorization errors using the stopped reasons. Then I would check whether the failing runtime reaches required ECR endpoints and image-layer S3 access, including private DNS, endpoint policy, security controls and any required egress. I would compare the failing subnet/role with the working setup instead of making tasks public. If the private path was recently changed I would restore the verified scoped route.

**Result to verify**

Fresh tasks in affected subnets can retrieve the intended digest and start successfully without exposing service ports.

**Rollback boundary**

Rollback the specific network configuration change, preserve private placement, and keep healthy capacity serving.

**Follow-up — Why can a previously cached image hide the fault?**

It may avoid some new layer retrieval, so successful existing tasks are not proof of a cold pull.

**Prevent recurrence**

Private cold-pull tests, endpoint policy checks and subnet capacity review.

[Commands and interpretation](../cheatsheets/aws-containers.md#case-ct404)

*References:* P0 · Original scenario · [vpc endpoints](https://docs.aws.amazon.com/AmazonECR/latest/userguide/vpc-endpoints.html) · [task_cannot_pull_image](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_cannot_pull_image.html) · [task networking awsvpc](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-networking-awsvpc.html) · [task_execution_IAM_role](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_execution_IAM_role.html) · [describe tasks](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-tasks.html) · [describe task definition](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-task-definition.html)

<a name="ct411"></a>
### 5. EKS Pod shows ImagePullBackOff although the image exists in ECR. What next?

**Situation and task**

EKS workload is stuck pulling an image. Identify the actual compute mode and exact image reference.

**Action**

I would inspect the Pod status/events, verify registry and digest, and identify whether the node role or Fargate pod execution role is responsible. I would check repository permissions and network reachability for ECR and supporting image-layer access. If a new image reference is invalid, I would restore the approved last working manifest through GitOps or deployment workflow. I would not assign a Pod Identity role just to fix platform image pulls.

**Result to verify**

A newly scheduled Pod pulls the intended digest, reaches Ready and serves actual requests.

**Rollback boundary**

Restore the last known compatible image reference and keep prior ready replicas where available.

**Follow-up — Does checking ECR with a local admin role prove the node can pull?**

No; it confirms the artifact to that caller only.

**Prevent recurrence**

Immutable image references, cold-pull checks and isolated workload vs platform permissions.

[Commands and interpretation](../cheatsheets/aws-containers.md#case-ct411)

*References:* P0 · Original scenario · [ECR_on_EKS](https://docs.aws.amazon.com/AmazonECR/latest/userguide/ECR_on_EKS.html) · [pod execution role](https://docs.aws.amazon.com/eks/latest/userguide/pod-execution-role.html) · [create node role](https://docs.aws.amazon.com/eks/latest/userguide/create-node-role.html) · [vpc endpoints](https://docs.aws.amazon.com/AmazonECR/latest/userguide/vpc-endpoints.html) · [troubleshooting](https://docs.aws.amazon.com/eks/latest/userguide/troubleshooting.html) · [describe images](https://docs.aws.amazon.com/cli/latest/reference/ecr/describe-images.html) · [kubectl_get](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_get/) · [field selectors](https://kubernetes.io/docs/concepts/overview/working-with-objects/field-selectors/) · [jsonpath](https://kubernetes.io/docs/reference/kubectl/jsonpath/)

<a name="ct417"></a>
### 6. A deployment rollback fails because the previous image disappeared from ECR. How do you recover?

**Situation and task**

The prior service revision or manifest references an image that can no longer be pulled.

**Action**

I would verify the prior digest and whether an approved identical artifact exists in another retained repository or Region. If it does, I would verify the content identity and follow approved artifact restoration. If not, rebuilding from the previous exact source with recorded dependencies and provenance may produce a new digest and needs revalidation; it is not the same artifact by assumption. I would keep any healthy existing replicas running until a tested recovery is available.

**Result to verify**

A fresh replacement pulls an approved recovered digest and passes real traffic and data compatibility checks.

**Rollback boundary**

Do not repeatedly replace healthy tasks that still have usable cached content. Restore a tested compatible artifact through the authorized process.

**Follow-up — Would a running old task prove recovery is complete?**

No; it might be using cached content; verify fresh replacements.

**Prevent recurrence**

Lifecycle previews, inventory of deployed and rollback digests, retention window and tested regional artifact recovery.

[Commands and interpretation](../cheatsheets/aws-containers.md#case-ct417)

*References:* P0 · Original scenario · [LifecyclePolicies](https://docs.aws.amazon.com/AmazonECR/latest/userguide/LifecyclePolicies.html) · [replication](https://docs.aws.amazon.com/AmazonECR/latest/userguide/replication.html) · [image tag mutability](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-tag-mutability.html) · [deployment type ecs](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-type-ecs.html) · [describe images](https://docs.aws.amazon.com/cli/latest/reference/ecr/describe-images.html)

**Tricky questions**

<a name="ct501"></a>
### 7. Does pushing a new tag automatically refresh running tasks?

**Interview answer**

No. Existing ECS tasks and Kubernetes Pods do not automatically get replaced just because ECR now contains a different image at the same tag. The appropriate deployment or workload replacement is needed, and pull policy or cached content can affect which artifact is selected. I prefer a new immutable image reference and an explicit service or GitOps update so I can verify the actual deployed digest.

**Follow-up — What about ECS force new deployment?**

It can replace tasks using current configured references; prefer immutable references for predictable deployments.

*References:* P1 · Documentation-based · [image tag mutability](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-tag-mutability.html) · [deployment type ecs](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-type-ecs.html) · [ecs_services](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs_services.html) · [ECR_on_EKS](https://docs.aws.amazon.com/AmazonECR/latest/userguide/ECR_on_EKS.html)

<a name="ct502"></a>
### 8. If ECR login works, does it prove the workload can pull the image?

**Interview answer**

No. A developer or build role may authenticate successfully while the ECS execution or EKS node role lacks permission. The workload subnet may also lack connectivity, or the specified tag may not exist. I would test the same authorized runtime path and its actual identity rather than use my own powerful CLI role as proof.

**Follow-up — Does an ECR token bypass repository policy?**

No. Authorization follows IAM and repository permissions.

*References:* P1 · Documentation-based · [registry_auth](https://docs.aws.amazon.com/AmazonECR/latest/userguide/registry_auth.html) · [repository policies](https://docs.aws.amazon.com/AmazonECR/latest/userguide/repository-policies.html) · [task_cannot_pull_image](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_cannot_pull_image.html) · [ECR_on_EKS](https://docs.aws.amazon.com/AmazonECR/latest/userguide/ECR_on_EKS.html)

<a name="ct503"></a>
### 9. Can an ECR image scan replace CI dependency and application testing?

**Interview answer**

No. Vulnerability scanning covers the scanner's supported findings; it does not prove an application is functionally correct, free of exposed secrets or configured securely. I would combine dependency and image scanning with tests and policy gates, review findings in context and deploy only an approved digest. Scanner coverage and vulnerability databases can change.

**Follow-up — Should you ignore a finding because the image starts successfully?**

No; runtime success is unrelated to the security risk of the finding.

*References:* P1 · Documentation-based · [image scanning](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-scanning.html) · [image tag mutability](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-tag-mutability.html)

<a name="ct506"></a>
### 10. Will assigning an EKS Pod Identity role resolve ImagePullBackOff?

**Interview answer**

Normally no. Image pull is performed by the execution environment before the application starts. EKS on EC2 uses the node role for normal ECR pull, and Fargate uses the pod execution role. Pod Identity or IRSA is intended for AWS API requests by the running workload. I would inspect the Pod event and actual image pull identity first.

**Follow-up — When would Pod Identity matter?**

When the application starts but fails to obtain credentials or call an AWS service.

*References:* P1 · Documentation-based · [pod identities](https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html) · [ECR_on_EKS](https://docs.aws.amazon.com/AmazonECR/latest/userguide/ECR_on_EKS.html) · [pod execution role](https://docs.aws.amazon.com/eks/latest/userguide/pod-execution-role.html)

<a name="ct512"></a>
### 11. Can ECR lifecycle deletion always wait until no ECS task or EKS Pod uses an image?

**Interview answer**

No. Lifecycle policy selection is based on registry rules, not necessarily on all deployed workload references. A running container may continue using cached content, yet later replacements or rollback fail because the needed image was removed. I would inventory release digests and rollback requirements, preview expiration rules and preserve those artifacts for the agreed recovery window.

**Follow-up — Does tag immutability protect a digest from lifecycle expiration?**

No. Immutability controls tag updates, while retention is a different control.

*References:* P1 · Documentation-based · [LifecyclePolicies](https://docs.aws.amazon.com/AmazonECR/latest/userguide/LifecyclePolicies.html) · [what is ecr](https://docs.aws.amazon.com/AmazonECR/latest/userguide/what-is-ecr.html)

<a name="topic-2"></a>
## 2. ECS deployment, capacity and application runtime

**Scenarios**

<a name="ct405"></a>
### 12. An ECS service deployment remains pending and desired count is not met. What do you inspect?

**Situation and task**

The service requested more tasks but running count stays below desired; understand whether EC2 or Fargate capacity is used.

**Action**

I would inspect service events for unsuccessful placement, then compare requested resources, capacity provider strategy, cluster capacity, subnet IP availability and quotas. A pending task may not even have started the container, so changing the image is premature. I would resolve the actual constraint, for example use a compatible capacity plan or restore a known-good task definition, while protecting running tasks.

**Result to verify**

Desired, running and healthy counts converge, and placement events no longer report the original constraint.

**Rollback boundary**

Revert the unvalidated service capacity or task resource change if it caused placement failure; do not indiscriminately terminate tasks.

**Follow-up — If the existing tasks are healthy, should I stop them to make room?**

Only under an approved rollout plan with availability protections; normally retain healthy capacity.

**Prevent recurrence**

Capacity and subnet alarms, validated task resource combinations and rollout headroom.

[Commands and interpretation](../cheatsheets/aws-containers.md#case-ct405)

*References:* P0 · Original scenario · [ecs_services](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs_services.html) · [service event messages](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-event-messages.html) · [capacity launch type comparison](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/capacity-launch-type-comparison.html) · [service auto scaling](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-auto-scaling.html) · [task networking awsvpc](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-networking-awsvpc.html) · [describe services](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-services.html) · [describe clusters](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-clusters.html) · [describe capacity providers](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-capacity-providers.html)

<a name="ct406"></a>
### 13. An ECS service starts its tasks then replaces them repeatedly. How do you isolate failure?

**Situation and task**

Tasks reach RUNNING, later stop, then replacements start. User error rate rises.

**Action**

I would inspect the stopped reason and per-container exit codes, service events and load balancer target health. If container exits are causing it, I focus on the startup or application logs and resource configuration. If targets fail health checks but containers stay running, I check the exact health port, path and permitted connection. I would halt unsafe rollout and restore a verified revision if failures follow a new deployment.

**Result to verify**

Fresh tasks stay running and become healthy for a sufficient observation window and representative requests succeed.

**Rollback boundary**

Return to a compatible last healthy deployment under the agreed procedure; don't disable checks just to appear healthy.

**Follow-up — Does task stop code alone show why the app failed?**

No. Use stopped reason, container exit, log and health evidence together.

**Prevent recurrence**

Useful liveness/readiness behavior, startup time budgets and deployment detection with rollback tests.

[Commands and interpretation](../cheatsheets/aws-containers.md#case-ct406)

*References:* P0 · Original scenario · [stopped task errors](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/stopped-task-errors.html) · [service event messages](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-event-messages.html) · [service load balancing](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-load-balancing.html) · [deployment circuit breaker](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-circuit-breaker.html) · [describe services](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-services.html) · [describe tasks](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-tasks.html) · [describe target health](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html) · [filter log events](https://docs.aws.amazon.com/cli/latest/reference/logs/filter-log-events.html)

<a name="ct407"></a>
### 14. ECS application gets AccessDenied on S3 but image pulls successfully. What next?

**Situation and task**

Container starts normally, but business requests that access S3 fail.

**Action**

I would identify the failing API action and actual AWS caller in the running application using safe approved diagnostic evidence. Then I would inspect the task role and target resource policy, checking relevant conditions, permissions boundaries and role trust. The execution role was able to pull the image, but that does not grant application permissions. I would correct only the intended application role or resource policy after approval.

**Result to verify**

A representative intended S3 operation succeeds and a harmless out-of-scope check remains denied.

**Rollback boundary**

Remove any broader emergency privilege, restore known-good role configuration if the release regressed identity.

**Follow-up — Should you dump environment credentials into logs?**

No. Use identity metadata or caller identity in the approved application context without displaying credentials.

**Prevent recurrence**

Separate runtime and execution roles, scoped policy tests and credential-chain verification.

[Commands and interpretation](../cheatsheets/aws-containers.md#case-ct407)

*References:* P0 · Original scenario · [task iam roles](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-iam-roles.html) · [task_execution_IAM_role](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_execution_IAM_role.html) · [ecs iam role overview](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs-iam-role-overview.html) · [describe task definition](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-task-definition.html) · [describe tasks](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-tasks.html)

<a name="ct408"></a>
### 15. The ECS rollout is blocked after a new task definition with higher CPU and memory. What do you do?

**Situation and task**

The service deploys a larger revision, old tasks still run, new tasks fail placement or configuration.

**Action**

I would compare the old and new resource requests, valid Fargate CPU/memory combinations or available EC2 capacity, deployment percentages and service events. If the new task cannot fit the allowed rollout surge or runtime constraints, I would not stop old tasks blindly. I would restore the known-good definition or arrange an approved capacity change, then canary the corrected revision under realistic load.

**Result to verify**

New tasks place, pass checks, sustain the intended workload and the rollout completes.

**Rollback boundary**

Return to the prior compatible task definition and preserve healthy targets; confirm persistent state compatibility.

**Follow-up — Does increasing maximum deployment percentage overcome lack of actual capacity?**

No. It permits more concurrent tasks but cannot create unavailable compute or IPs.

**Prevent recurrence**

Test resource configurations and deployment capacity before changing task size.

[Commands and interpretation](../cheatsheets/aws-containers.md#case-ct408)

*References:* P0 · Original scenario · [deployment type ecs](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-type-ecs.html) · [service_definition_parameters](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service_definition_parameters.html) · [capacity launch type comparison](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/capacity-launch-type-comparison.html) · [AWS_Fargate](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html) · [deployment circuit breaker](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-circuit-breaker.html) · [describe services](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-services.html) · [describe task definition](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-task-definition.html)

<a name="ct409"></a>
### 16. ECS tasks are running but ALB returns errors. How do you investigate?

**Situation and task**

A service has running tasks but the client path fails; establish which target group and route are affected.

**Action**

I would check the ECS-to-target-group attachment, actual container port, awsvpc target type, security group path and target health. Then I would compare the application response to its health endpoint and inspect real client traffic. If the ALB is targeting the wrong port or group after deployment, I would restore the intended service integration declaratively and validate before full rollout.

**Result to verify**

Targets healthy, expected backend responds on real routes, and error count and latency recover.

**Rollback boundary**

Restore previous working service/routing configuration, retaining verified tasks.

**Follow-up — Why not register Fargate task IPs manually?**

ECS manages registration and replacement; manual changes can be overwritten or drift.

**Prevent recurrence**

Deployment checks verify ports, target type, health path and route ownership.

[Commands and interpretation](../cheatsheets/aws-containers.md#case-ct409)

*References:* P0 · Original scenario · [service load balancing](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-load-balancing.html) · [task networking awsvpc](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-networking-awsvpc.html) · [ecs_services](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs_services.html) · [describe services](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-services.html) · [describe task definition](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-task-definition.html) · [describe target health](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html)

<a name="ct410"></a>
### 17. A new ECS task cannot initialize logging or a referenced secret. What do you inspect?

**Situation and task**

Tasks fail before business code starts, with a resource initialization error involving logs or secrets.

**Action**

I would inspect the task stopped reason and named dependency in the error, then confirm log group, Region and secret reference, execution role permissions and network access to the relevant AWS services. I would not display secret values. If a config change used the wrong resource reference, I would restore the verified configuration and ensure startup can retrieve the required resource.

**Result to verify**

Fresh tasks initialize, sanitized logs reach correct group and business functions pass without exposing secret data.

**Rollback boundary**

Restore the approved secret reference and logging config, without granting wildcard access or suppressing error visibility.

**Follow-up — Why might the application task role be irrelevant?**

Platform retrieval/injection and log driver initialization usually use execution environment permissions.

**Prevent recurrence**

Validate references and execution-role policy in the deployment pipeline.

[Commands and interpretation](../cheatsheets/aws-containers.md#case-ct410)

*References:* P0 · Original scenario · [using_awslogs](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/using_awslogs.html) · [specifying sensitive data](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/specifying-sensitive-data.html) · [task_execution_IAM_role](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_execution_IAM_role.html) · [stopped task errors](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/stopped-task-errors.html) · [describe tasks](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-tasks.html) · [describe task definition](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-task-definition.html)

**Tricky questions**

<a name="ct504"></a>
### 18. Is ECS Fargate equivalent to EKS Fargate at the API level?

**Interview answer**

No. Fargate is a managed compute option for both, but ECS schedules tasks and services using ECS APIs, whereas EKS schedules Pods with Kubernetes semantics and matching Fargate profiles. Their resource sizing, network integrations and supported features differ. I would evaluate documented limits for each service rather than assume the features of one carry over.

**Follow-up — Can a Fargate profile schedule any arbitrary Pod configuration?**

No. Selection and supported workload requirements must match EKS Fargate restrictions.

*References:* P1 · Documentation-based · [AWS_Fargate](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html) · [fargate](https://docs.aws.amazon.com/eks/latest/userguide/fargate.html) · [fargate profile](https://docs.aws.amazon.com/eks/latest/userguide/fargate-profile.html)

<a name="ct507"></a>
### 19. Does an ECS task in RUNNING state mean it is receiving traffic?

**Interview answer**

No. RUNNING describes task lifecycle, while health checks, target registration and listener rules decide whether the application is available through the load balancer. A task can be running but unhealthy, or not yet registered. I would check both ECS service health and the actual request path to avoid assuming the deployment is complete.

**Follow-up — Will service desired count necessarily equal healthy target count?**

Not always; startup, draining, placement and misconfiguration can temporarily or persistently separate them.

*References:* P1 · Documentation-based · [ecs_services](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs_services.html) · [service load balancing](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-load-balancing.html) · [deployment type ecs](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-type-ecs.html)

<a name="ct508"></a>
### 20. If an ECS container reads a secret injected at startup, will rotating the secret instantly change its value?

**Interview answer**

Normally an injected secret value is retrieved when the container starts. Rotating the underlying secret does not rewrite the running environment variable automatically. I would plan a controlled replacement or let the application retrieve current values using its own approved role and refresh behavior. I would avoid printing the secret to prove rotation.

**Follow-up — How would you verify rotation without exposing it?**

Use a safe application behavior check and version metadata where permitted.

*References:* P1 · Documentation-based · [specifying sensitive data](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/specifying-sensitive-data.html) · [task_execution_IAM_role](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_execution_IAM_role.html)

<a name="ct510"></a>
### 21. Will ECS deployment circuit breaker detect every business-level regression?

**Interview answer**

No. It detects supported startup and health failures, and alarm-based deployment detection can help with selected metrics. A release could still pass readiness checks while producing incorrect business results. I would include representative application checks and user-impact metrics as promotion gates, and maintain a rollback plan that accounts for database compatibility.

**Follow-up — Should you broaden health check success codes to force a rollback to stop?**

No. Fix readiness or deploy a known-good compatible version.

*References:* P1 · Documentation-based · [deployment circuit breaker](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-circuit-breaker.html) · [deployment alarm failure](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-alarm-failure.html) · [deployment type ecs](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-type-ecs.html)

<a name="topic-3"></a>
## 3. EKS identity, scheduling and operations

**Scenarios**

<a name="ct412"></a>
### 22. An EKS workload starts but receives AWS AccessDenied. How do you check IRSA or Pod Identity?

**Situation and task**

Pods are Ready, but an intended AWS API operation fails.

**Action**

I would first identify the actual AWS caller and failed service action using safe logs or an approved runtime identity check. Then I would confirm the Pod's service account and configured identity mechanism. With IRSA I inspect the OIDC provider and role trust conditions; with Pod Identity I inspect the association and supported agent/SDK. I would fix the least-privilege mapping, not grant the node all application privileges.

**Result to verify**

The intended application operation succeeds with the expected role; out-of-scope operation remains denied.

**Rollback boundary**

Remove broad grants and restore verified service account/association configuration if needed.

**Follow-up — What if the Pod uses EKS Fargate?**

Use the supported workload mechanism, typically IRSA for application AWS permissions.

**Prevent recurrence**

Explicit workload role ownership and safe caller-identity tests before deployment.

[Commands and interpretation](../cheatsheets/aws-containers.md#case-ct412)

*References:* P0 · Original scenario · [iam roles for service accounts](https://docs.aws.amazon.com/eks/latest/userguide/iam-roles-for-service-accounts.html) · [pod identities](https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html) · [service accounts](https://docs.aws.amazon.com/eks/latest/userguide/service-accounts.html) · [access entries](https://docs.aws.amazon.com/eks/latest/userguide/access-entries.html) · [list pod identity associations](https://docs.aws.amazon.com/cli/latest/reference/eks/list-pod-identity-associations.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html) · [kubectl_get](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_get/) · [field selectors](https://kubernetes.io/docs/concepts/overview/working-with-objects/field-selectors/) · [jsonpath](https://kubernetes.io/docs/reference/kubectl/jsonpath/)

<a name="ct413"></a>
### 23. EKS Pods remain pending after scaling replicas during a traffic spike. How do you narrow it down?

**Situation and task**

Desired Pods rise but several remain Pending; determine whether scheduler or CNI allocation is failing.

**Action**

I would inspect Pod events for insufficient CPU/memory, affinity, taints, topology or networking setup. Then I would inspect available nodes and the relevant capacity provider or managed node group state. If the VPC CNI cannot allocate IPs, adding nodes blindly may make it worse. I would correct the verified capacity or placement issue, preserve available replicas and validate a newly scheduled Pod.

**Result to verify**

Pending reasons clear, new Pods schedule and become Ready, and user traffic stabilizes.

**Rollback boundary**

Return the emergency scaling or placement change if it creates extra failure; avoid removing existing healthy Pods.

**Follow-up — Does a cluster autoscaler resolve every Pending Pod?**

No; scheduling constraints, incompatible node choices or subnet limits can prevent a viable solution.

**Prevent recurrence**

Capacity/IP headroom, scaling alerts and realistic resource requests.

[Commands and interpretation](../cheatsheets/aws-containers.md#case-ct413)

*References:* P0 · Original scenario · [autoscaling](https://docs.aws.amazon.com/eks/latest/userguide/autoscaling.html) · [managing vpc cni](https://docs.aws.amazon.com/eks/latest/userguide/managing-vpc-cni.html) · [choosing instance type](https://docs.aws.amazon.com/eks/latest/userguide/choosing-instance-type.html) · [eks compute](https://docs.aws.amazon.com/eks/latest/userguide/eks-compute.html) · [troubleshooting](https://docs.aws.amazon.com/eks/latest/userguide/troubleshooting.html) · [describe nodegroup](https://docs.aws.amazon.com/cli/latest/reference/eks/describe-nodegroup.html) · [kubectl_get](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_get/) · [field selectors](https://kubernetes.io/docs/concepts/overview/working-with-objects/field-selectors/) · [E79](../research/INTERVIEW-EXPERIENCES.md#e79)

<a name="ct414"></a>
### 24. A new EKS managed node group does not join the cluster. What do you inspect?

**Situation and task**

The control plane exists, but replacement nodes do not become Ready or register.

**Action**

I would inspect node group status and health issues, actual EC2/node identity and reachability to the EKS API and required services. I would verify the documented node authorization method, compatible AMI and bootstrap configuration, network path and private endpoint/DNS behavior. If the new group is misconfigured, I would preserve the old capacity and restore an approved compatible configuration rather than increase the new group repeatedly.

**Result to verify**

New nodes become Ready, core add-ons and workload scheduling function, and older capacity can be retired through an approved process.

**Rollback boundary**

Keep the previous working node group and pause workload migration until the new one registers and is validated.

**Follow-up — Does EKS cluster ACTIVE prove nodes registered?**

No; node group health and Kubernetes node status are separate.

**Prevent recurrence**

Test node boot and registration, node role access and version compatibility before replacing groups.

[Commands and interpretation](../cheatsheets/aws-containers.md#case-ct414)

*References:* P0 · Original scenario · [managed node groups](https://docs.aws.amazon.com/eks/latest/userguide/managed-node-groups.html) · [create node role](https://docs.aws.amazon.com/eks/latest/userguide/create-node-role.html) · [troubleshooting](https://docs.aws.amazon.com/eks/latest/userguide/troubleshooting.html) · [private clusters](https://docs.aws.amazon.com/eks/latest/userguide/private-clusters.html) · [cluster endpoint](https://docs.aws.amazon.com/eks/latest/userguide/cluster-endpoint.html) · [describe cluster](https://docs.aws.amazon.com/cli/latest/reference/eks/describe-cluster.html) · [describe nodegroup](https://docs.aws.amazon.com/cli/latest/reference/eks/describe-nodegroup.html) · [kubectl_get](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_get/) · [field selectors](https://kubernetes.io/docs/concepts/overview/working-with-objects/field-selectors/)

<a name="ct415"></a>
### 25. EKS Ingress never receives an ALB address. How would you debug?

**Situation and task**

An Ingress was applied, but address remains empty or routing never appears.

**Action**

I would first check the Ingress class and controller ownership, then inspect events and the compatible controller's status or managed Auto Mode conditions. I would check controller IAM identity, subnet discovery/selection and expected load balancer type. If it was created but targets are unhealthy, I would inspect the Service endpoints and ELB target health instead. I would restore the intended manifest or permission scope, not manually create an unrelated load balancer as a shortcut.

**Result to verify**

Ingress receives expected address, healthy targets are registered, and intended routes/TLS succeed.

**Rollback boundary**

Revert the incorrect GitOps/manifest change and keep traffic on the known-good ingress where possible.

**Follow-up — Does an empty Ingress address prove IAM is wrong?**

No; missing controller, class mismatch, subnet configuration and provisioning time can also explain it.

**Prevent recurrence**

Validate ingress class, controller credentials, subnets and health path in deployment checks.

[Commands and interpretation](../cheatsheets/aws-containers.md#case-ct415)

*References:* P0 · Original scenario · [alb ingress](https://docs.aws.amazon.com/eks/latest/userguide/alb-ingress.html) · [eks add ons](https://docs.aws.amazon.com/eks/latest/userguide/eks-add-ons.html) · [access entries](https://docs.aws.amazon.com/eks/latest/userguide/access-entries.html) · [troubleshooting](https://docs.aws.amazon.com/eks/latest/userguide/troubleshooting.html) · [kubectl_get](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_get/) · [field selectors](https://kubernetes.io/docs/concepts/overview/working-with-objects/field-selectors/)

<a name="ct416"></a>
### 26. An EKS add-on update causes DNS or Pod networking failures. What next?

**Situation and task**

After an add-on change, previously working Pods cannot resolve names or new Pods fail network setup.

**Action**

I would identify the changed add-on, check its service status and relevant system Pod events/logs, and compare its version/configuration against the cluster and nodes. I would distinguish DNS resolution issues from CNI IP allocation or node failures before mitigation. If the update caused a regression I would use an approved documented compatible recovery version or configuration and preserve current workloads as far as possible.

**Result to verify**

Core system components healthy, fresh Pods obtain connectivity, DNS works and representative application traffic succeeds.

**Rollback boundary**

Restore a supported known-good add-on configuration if supported; avoid improvising control-plane downgrades.

**Follow-up — If CoreDNS is Ready, does that prove every Pod can resolve service names?**

No; network reachability, resolver config or service routing can still differ.

**Prevent recurrence**

Compatibility checks, nonproduction testing, staged add-on updates and recovery documentation.

[Commands and interpretation](../cheatsheets/aws-containers.md#case-ct416)

*References:* P0 · Original scenario · [eks add ons](https://docs.aws.amazon.com/eks/latest/userguide/eks-add-ons.html) · [managing vpc cni](https://docs.aws.amazon.com/eks/latest/userguide/managing-vpc-cni.html) · [update cluster](https://docs.aws.amazon.com/eks/latest/userguide/update-cluster.html) · [troubleshooting](https://docs.aws.amazon.com/eks/latest/userguide/troubleshooting.html) · [describe addon](https://docs.aws.amazon.com/cli/latest/reference/eks/describe-addon.html) · [kubectl_get](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_get/) · [field selectors](https://kubernetes.io/docs/concepts/overview/working-with-objects/field-selectors/)

**Tricky questions**

<a name="ct505"></a>
### 27. Does an EKS managed node group automatically patch my application containers?

**Interview answer**

No. Managed node groups help handle node provisioning and replacement through their supported lifecycle. Container image contents and application version updates remain a workload delivery responsibility. I would track node image updates and application image releases separately, with compatible staged changes. Replacing a node can recreate Pods but it doesn't automatically update their declared image version.

**Follow-up — Does an active managed node group guarantee all Pods are healthy?**

No. Workload readiness and add-on health still need checks.

*References:* P1 · Documentation-based · [managed node groups](https://docs.aws.amazon.com/eks/latest/userguide/managed-node-groups.html) · [update cluster](https://docs.aws.amazon.com/eks/latest/userguide/update-cluster.html) · [eks add ons](https://docs.aws.amazon.com/eks/latest/userguide/eks-add-ons.html)

<a name="ct509"></a>
### 28. Do EKS access entries give the app permission to call S3?

**Interview answer**

No. EKS access entries relate to IAM principal access to the Kubernetes API. Application access to AWS service APIs is configured separately through IAM roles for the workload. A service account can have Kubernetes permissions and an AWS role, but these are separate boundaries. I would diagnose Kubernetes Forbidden and AWS S3 AccessDenied differently.

**Follow-up — Which evidence distinguishes them?**

The failing API endpoint/action, actual caller, request ID and relevant authorization result.

*References:* P1 · Documentation-based · [access entries](https://docs.aws.amazon.com/eks/latest/userguide/access-entries.html) · [iam roles for service accounts](https://docs.aws.amazon.com/eks/latest/userguide/iam-roles-for-service-accounts.html) · [pod identities](https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html)

<a name="ct511"></a>
### 29. If EKS shows ACTIVE, why can kubectl be unable to connect?

**Interview answer**

ACTIVE is the service's cluster lifecycle status, not evidence that my local machine can reach or access the Kubernetes API. I would verify the exact kubeconfig context, approved IAM caller, cluster endpoint reachability, DNS and access authorization. A private endpoint may require an approved private network path; a Kubernetes Forbidden response means it reached the API but lacks authorization.

**Follow-up — Does adding administrator access fix DNS failures?**

No. Diagnose networking and identity separately.

*References:* P1 · Documentation-based · [cluster endpoint](https://docs.aws.amazon.com/eks/latest/userguide/cluster-endpoint.html) · [access entries](https://docs.aws.amazon.com/eks/latest/userguide/access-entries.html) · [troubleshooting](https://docs.aws.amazon.com/eks/latest/userguide/troubleshooting.html)

<a name="ct513"></a>
### 30. Do two EKS Pods on the same node automatically have the same AWS permissions?

**Interview answer**

No. Proper workload identity can give them different IAM roles through their service accounts. Their node role is a separate platform identity. However, I must control whether Pods can reach node credentials; a workload with unintended node-role access can undermine the isolation. I would use supported protections and verify the actual workload identity without exposing credentials.

**Follow-up — Would I grant every permission to the node role for convenience?**

No; keep node permissions minimal and grant application permissions through workload-specific roles.

*References:* P1 · Documentation-based · [iam roles for service accounts](https://docs.aws.amazon.com/eks/latest/userguide/iam-roles-for-service-accounts.html) · [pod identities](https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html) · [create node role](https://docs.aws.amazon.com/eks/latest/userguide/create-node-role.html)

<a name="ct514"></a>
### 31. If an EKS subnet is large enough for EC2 nodes, is it also large enough for all Pods?

**Interview answer**

Not necessarily. Conventional VPC CNI allocates VPC addresses for Pods, and each instance has network limits as well as the subnet's address pool. A subnet may allow more nodes yet lack enough usable addresses for the intended Pod density. I would examine actual address allocation, CNI data and workload plans before changing capacity.

**Follow-up — Does adding more nodes always solve subnet IP exhaustion?**

No; extra nodes can consume more addresses. Fix the capacity/network design based on evidence.

*References:* P1 · Documentation-based · [managing vpc cni](https://docs.aws.amazon.com/eks/latest/userguide/managing-vpc-cni.html) · [choosing instance type](https://docs.aws.amazon.com/eks/latest/userguide/choosing-instance-type.html) · [private clusters](https://docs.aws.amazon.com/eks/latest/userguide/private-clusters.html)

## Labs

The offline Python fixture requires Python 3 only and makes no cloud calls. Run from the repository root:

```bash
python3 tools/check_aws_containers_fixtures.py
```

### Lab 1 · Identify the pull identity

For ECS Fargate, conventional ECS EC2, EKS EC2 and EKS Fargate, name the appropriate image-pull identity. Explain why the running application's role is separate. Treat an unrecognized compute mode as a prompt to consult current documentation.

**Hints and checks**

Run `python3 tools/check_aws_containers_fixtures.py` from the repository root. The first fixture checks five simple cases; actual policy evaluation and runtime features are not emulated.



### Lab 2 · Distinguish failure phases

Compare six fictional cases: pull missing manifest, pull denied, pull timeout, pending placement, running AWS API denial and running but unhealthy through a load balancer. State the first diagnostic step and a condition under which you would change your leading hypothesis.

**Hints and checks**

Fixture 2 checks the six evidence decisions. In production, review the complete stopped reason or Pod event and corroborating logs, permissions and network path.



### Lab 3 · Prove a release and rollback plan

A proposed rollout should deploy the expected immutable digest, have ready workloads, pass real traffic tests, preserve compatible persistent state and retain a recoverable previous artifact. Compare six synthetic pass/fail cases.

**Hints and checks**

Fixture 3 verifies six gates. This models your reasoning, not a real ECS circuit breaker or Kubernetes deployment controller.



### Optional practical rehearsal (not executed)

In a separately authorized disposable environment with a budget, push one tested image into an ECR repository using an approved temporary role. Deploy it as an ECS service or EKS workload using a narrowly scoped identity and an immutable digest. Verify a fresh pull, real readiness and the resolved artifact. Use a deliberately missing image reference only in the isolated lab, collect the relevant stopped reason or Pod event, then restore the retained digest. Real cloud resources and supporting storage, logs, load balancing and networking can incur costs; clean up only lab-owned resources with explicit authority.

[Home](../README.md) · [Concepts](aws-containers.md) · [Scenarios and tricky](aws-containers-scenarios-and-tricky.md) · [Debug](../cheatsheets/aws-containers.md)
