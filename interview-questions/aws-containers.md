# AWS ECR, ECS and EKS · 36 interview questions

<!-- expanded-subject: aws-containers -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/aws-containers.md) · [Scenarios and tricky](aws-containers-scenarios-and-tricky.md)

Understand who stores an image, who schedules it, who pulls it and who runs the application. Explain these service-specific differences in plain language, using hypothetical approaches rather than claiming live AWS experience you do not have.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](aws-containers-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/aws-containers.md).
- [1. Registry and immutable software supply chain](#topic-1) · 9 questions · [Basic](#ct101) / [Intermediate](#ct202) / [Advanced](#ct302)
- [2. ECS scheduling, deployment and operations](#topic-2) · 11 questions · [Basic](#ct102) / [Intermediate](#ct208)
- [3. Managed Kubernetes on AWS](#topic-3) · 9 questions · [Basic](#ct107) / [Intermediate](#ct217) / [Advanced](#ct303)
- [4. Identity, lifecycle and cost decisions](#topic-4) · 7 questions · [Intermediate](#ct201) / [Advanced](#ct301)

<a name="topic-1"></a>
## 1. Registry and immutable software supply chain

**Basic**

<a name="basic"></a>
<a name="ct101"></a>
### 1. How would you explain ECR, ECS and EKS?

**Interview answer**

ECR is where we store container images. ECS runs containers using AWS's own orchestration model, while EKS is AWS-managed Kubernetes. For example I can build a Docker image once, push it to ECR and deploy it to either ECS or EKS. I would choose the orchestrator based on the team's skills, application needs and the complexity we want to operate, not assume Kubernetes is required just because an application runs in containers.

**Follow-up — Do all three run containers?**

No. ECR stores and distributes container images; ECS and EKS schedule workloads.

*References:* P0 · Original on a reported topic · [what is ecr](https://docs.aws.amazon.com/AmazonECR/latest/userguide/what-is-ecr.html) · [Welcome](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html) · [what is eks](https://docs.aws.amazon.com/eks/latest/userguide/what-is-eks.html) · [E77](../research/INTERVIEW-EXPERIENCES.md#e77)

<a name="ct103"></a>
### 2. What does an ECR private repository store?

**Interview answer**

A private ECR repository holds versioned container images and related artifacts in a registry associated with an AWS account and Region. I publish images with meaningful version or commit tags and retain the content digest. A deployable image is not the running container, and ECR doesn't execute it. A private registry lets us control push and pull permissions, monitor vulnerabilities and manage retention centrally.

**Follow-up — Can an image be stored in multiple Regions?**

Yes; separate repositories or ECR replication can distribute images, subject to configuration and time.

*References:* P0 · Documentation-based · [what is ecr](https://docs.aws.amazon.com/AmazonECR/latest/userguide/what-is-ecr.html) · [docker push ecr image](https://docs.aws.amazon.com/AmazonECR/latest/userguide/docker-push-ecr-image.html) · [image tag mutability](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-tag-mutability.html)

<a name="ct104"></a>
### 3. How do CI systems authenticate and push images to ECR?

**Interview answer**

The CI job uses its approved AWS identity to request a registry login token and authenticates Docker to the correct ECR registry. It tags the built image with the account, Region and repository address, pushes it, then records the resulting digest for deployment. I prefer temporary role credentials supplied by workload identity, not static AWS keys in the pipeline. The push identity should have permission only to the necessary repositories.

**Follow-up — How long is the ECR authorization token valid?**

AWS documents 12 hours; token permissions reflect the requesting IAM principal. Never print it.

*References:* P0 · Original on a reported topic · [registry_auth](https://docs.aws.amazon.com/AmazonECR/latest/userguide/registry_auth.html) · [docker push ecr image](https://docs.aws.amazon.com/AmazonECR/latest/userguide/docker-push-ecr-image.html) · [image push iam](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-push-iam.html) · [E77](../research/INTERVIEW-EXPERIENCES.md#e77)

**Intermediate**

<a name="ct202"></a>
### 4. What makes a digest safer than a mutable image tag?

**Interview answer**

A tag is a human-readable reference that can change unless repository settings prevent it; a digest identifies specific image content. I would publish a commit or release tag, record the digest, and deploy that immutable content reference where supported. This makes it easier to know whether development, staging and production are using the same artifact and whether a rollback can restore the previous version.

**Follow-up — Does tag immutability stop deletion?**

No. Deletion and lifecycle policies are separate controls.

*References:* P1 · Documentation-based · [image tag mutability](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-tag-mutability.html) · [task_definitions](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_definitions.html) · [what is ecr](https://docs.aws.amazon.com/AmazonECR/latest/userguide/what-is-ecr.html)

<a name="ct203"></a>
### 5. How do you permit cross-account ECR pull?

**Interview answer**

I would start by identifying the consumer account and actual pull identity. Then I would scope permissions to the specific producer repository through its resource policy and the consuming identity's permissions, including registry token acquisition as required. I would test a new pull using the intended workload path, with no public repository access or broad wildcard permission. The registry, account and Region in the image URI must match.

**Follow-up — Can a repository policy alone give GetAuthorizationToken permission?**

The identity needs appropriate IAM authorization for token acquisition; that action is not repository-scoped.

*References:* P1 · Documentation-based · [repository policies](https://docs.aws.amazon.com/AmazonECR/latest/userguide/repository-policies.html) · [registry_auth](https://docs.aws.amazon.com/AmazonECR/latest/userguide/registry_auth.html) · [ECR_on_EKS](https://docs.aws.amazon.com/AmazonECR/latest/userguide/ECR_on_EKS.html) · [task_execution_IAM_role](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_execution_IAM_role.html)

<a name="ct204"></a>
### 6. How do ECR lifecycle policies and scanning reduce risk?

**Interview answer**

I use scan results to evaluate image vulnerabilities before promotion and update base images or dependencies when needed. ECR supports basic and enhanced scanning with different capabilities; enhanced scanning integrates with Inspector. Lifecycle policies expire selected images according to configured rules, reducing unused storage. I would preview lifecycle rules and retain deployed and rollback digests, because cleaning old images should not prevent recovery.

**Follow-up — Does scan success prove an image is safe?**

No; findings cover detectable vulnerabilities under that scanner's scope, not everything the application can do.

*References:* P1 · Documentation-based · [LifecyclePolicies](https://docs.aws.amazon.com/AmazonECR/latest/userguide/LifecyclePolicies.html) · [image scanning](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-scanning.html) · [image tag mutability](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-tag-mutability.html)

<a name="ct205"></a>
### 7. What is ECR replication used for?

**Interview answer**

Replication copies eligible images across configured Regions and/or accounts so workloads can pull from a nearer or separate registry. I would use it for an approved multi-Region or multi-account deployment plan, check permission and destination repository configuration, and verify the digest arrived before promoting. Replication is asynchronous and does not automatically backfill all pre-existing images when a rule is introduced.

**Follow-up — Does replication also copy the entire application environment?**

No. Runtime, identity, network, data and routing recovery need separate arrangements.

*References:* P1 · Documentation-based · [replication](https://docs.aws.amazon.com/AmazonECR/latest/userguide/replication.html) · [what is ecr](https://docs.aws.amazon.com/AmazonECR/latest/userguide/what-is-ecr.html)

<a name="ct206"></a>
### 8. How do private workloads pull ECR images without public internet access?

**Interview answer**

Workloads need network access to the ECR API and registry and to supporting storage for image layers. When using private connectivity, I check the required ECR interface endpoints and S3 gateway endpoint for the relevant runtime and platform version, plus private DNS and endpoint policies. Some paths, such as first pull-through cache behavior, have additional documented conditions. I would test a cold pull rather than assume an existing cached image proves connectivity.

**Follow-up — Can an ECR interface endpoint alone always retrieve layers?**

No; image layers depend on S3 connectivity as well, subject to documented platform requirements.

*References:* P1 · Documentation-based · [vpc endpoints](https://docs.aws.amazon.com/AmazonECR/latest/userguide/vpc-endpoints.html) · [private clusters](https://docs.aws.amazon.com/eks/latest/userguide/private-clusters.html) · [ECR_on_EKS](https://docs.aws.amazon.com/AmazonECR/latest/userguide/ECR_on_EKS.html) · [task_cannot_pull_image](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_cannot_pull_image.html)

**Advanced**

<a name="ct302"></a>
### 9. How would you design an immutable deployment from ECR to ECS or EKS?

**Interview answer**

I would build and test one image, scan it, push an approved immutable version and record the digest. For ECS I register a task definition revision and deploy the intended service; for EKS I update the approved workload manifest or GitOps source to reference that image and let the controller reconcile. I observe readiness and customer metrics, retaining the old artifact and compatible data recovery path. Pushing the image alone is not deployment.

**Follow-up — What should a rollback restore?**

Known-good artifact digest and compatible workload configuration and application/data state.

*References:* P1 · Original on a reported topic · [docker push ecr image](https://docs.aws.amazon.com/AmazonECR/latest/userguide/docker-push-ecr-image.html) · [image tag mutability](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-tag-mutability.html) · [task_definitions](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_definitions.html) · [deployment type ecs](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-type-ecs.html) · [ECR_on_EKS](https://docs.aws.amazon.com/AmazonECR/latest/userguide/ECR_on_EKS.html) · [E78](../research/INTERVIEW-EXPERIENCES.md#e78)

<a name="topic-2"></a>
## 2. ECS scheduling, deployment and operations

**Basic**

<a name="ct102"></a>
### 10. When would you choose ECS versus EKS?

**Interview answer**

For an AWS-only team running straightforward APIs, ECS is often easier to operate because it has fewer Kubernetes-specific components to maintain. EKS makes sense when Kubernetes APIs, operators, Helm charts or established Kubernetes platform skills are important. Either can run production workloads, and both have managed compute options. I would compare the actual deployment, networking, identity and operations requirements first, then estimate cost for the expected workload.

**Follow-up — Does EKS make an application automatically portable?**

No. AWS-specific storage, IAM, load balancing and other dependencies may still need changes.

*References:* P0 · Original on a reported topic · [Welcome](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html) · [what is eks](https://docs.aws.amazon.com/eks/latest/userguide/what-is-eks.html) · [capacity launch type comparison](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/capacity-launch-type-comparison.html) · [automode](https://docs.aws.amazon.com/eks/latest/userguide/automode.html) · [E74](../research/INTERVIEW-EXPERIENCES.md#e74)

<a name="ct105"></a>
### 11. What are ECS cluster, task definition, task and service?

**Interview answer**

A cluster is the logical place where ECS workloads run. A task definition is a versioned blueprint describing containers, image, CPU, memory, ports, logging and roles. A task is one running instance of that blueprint, and a service keeps the desired number of tasks running and manages deployments. For a web API I might use a service with three tasks; for a one-off migration I could run a standalone task under a controlled process.

**Follow-up — Can a task definition contain several containers?**

Yes; containers in one task can share resources and network characteristics depending on its configuration.

*References:* P0 · Documentation-based · [clusters](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/clusters.html) · [task_definitions](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_definitions.html) · [ecs_services](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs_services.html)

<a name="ct106"></a>
### 12. What is AWS Fargate and how does it compare with EC2 compute?

**Interview answer**

Fargate provides managed container compute, so I specify the task resource requirements and AWS operates the underlying infrastructure. With ECS on self-managed EC2 I also manage the instance fleet, AMIs, patching and capacity, but get more host control and possible packing efficiencies. ECS Managed Instances is another managed EC2-based option. I would choose based on workload features, host requirements, utilization, cost and operational effort.

**Follow-up — Can I SSH into the Fargate host?**

No; use supported application observability and authorized container troubleshooting methods.

*References:* P0 · Documentation-based · [AWS_Fargate](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html) · [capacity launch type comparison](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/capacity-launch-type-comparison.html) · [pricing](https://aws.amazon.com/fargate/pricing/)

**Intermediate**

<a name="ct208"></a>
### 13. How do ECS task networking modes affect routing?

**Interview answer**

With awsvpc networking each task receives its own network interface and IP, and task security groups apply. Fargate requires awsvpc. ECS on EC2 can use additional supported modes such as bridge or host, which change address and port mapping behavior. I would choose the mode deliberately and ensure target type, task port, security groups and subnet IP capacity match. For awsvpc tasks, ALB/NLB target groups should use IP targets.

**Follow-up — Can I use an instance target group for Fargate tasks?**

No. Fargate uses awsvpc; register the task ENI IP via the ECS integration.

*References:* P1 · Documentation-based · [task networking](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-networking.html) · [task networking awsvpc](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-networking-awsvpc.html) · [AWS_Fargate](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html) · [service load balancing](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-load-balancing.html)

<a name="ct209"></a>
### 14. How does an ECS service integrate with an ALB?

**Interview answer**

I define the task container and container port, configure the service to attach to the appropriate target group, and make the listener route requests to that group. ECS registers and deregisters tasks as the service changes, while the ALB checks target readiness. With awsvpc networking I use IP targets. I validate actual application requests after health turns green, and ensure a health endpoint tests the right service.

**Follow-up — Can two ECS services share an ALB?**

Yes, with separate target groups and well-designed listener rules; avoid sharing target groups unintentionally.

*References:* P1 · Documentation-based · [service load balancing](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-load-balancing.html) · [ecs_services](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs_services.html) · [task networking awsvpc](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-networking-awsvpc.html)

<a name="ct210"></a>
### 15. How do ECS capacity providers work?

**Interview answer**

Capacity providers tell ECS which compute infrastructure can run tasks and how a strategy allocates tasks among suitable providers. For Fargate I may choose FARGATE and FARGATE_SPOT; for EC2 I may connect an Auto Scaling group. A base can establish a minimum allocation for one provider and weights determine relative placement beyond it. I would check both service desired count and actual infrastructure capacity when tasks remain pending. Fargate Spot is interruptible, so I reserve suitable on-demand capacity when continuity matters.

**Follow-up — Does service scaling automatically mean EC2 capacity is sufficient?**

No. Task demand and the infrastructure providing places to run those tasks are separate layers.

*References:* P1 · Documentation-based · [capacity launch type comparison](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/capacity-launch-type-comparison.html) · [clusters](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/clusters.html) · [service_definition_parameters](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service_definition_parameters.html)

<a name="ct211"></a>
### 16. How does ECS rolling deployment replace tasks?

**Interview answer**

During a rolling deployment ECS starts tasks from the new task definition and replaces old tasks according to service deployment settings. Minimum healthy percentage and maximum percentage control how much serving capacity stays and how much temporary surge is allowed. I would choose settings that fit subnet and compute capacity, use useful checks and monitor the service events. If the deployment fails, an enabled deployment failure detection and rollback mechanism can help restore a previously completed deployment.

**Follow-up — Can an ECS service with no spare capacity roll out without interruption?**

It depends on supported configuration and resource availability; a combination requiring extra tasks can stall.

*References:* P1 · Documentation-based · [deployment type ecs](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-type-ecs.html) · [ecs_services](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs_services.html) · [service_definition_parameters](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service_definition_parameters.html) · [deployment circuit breaker](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-circuit-breaker.html)

<a name="ct212"></a>
### 17. What is ECS deployment circuit breaker and how does rollback work?

**Interview answer**

A circuit breaker detects repeated task startup or health failures in supported ECS rolling deployments and marks the deployment failed. With rollback enabled, ECS can return to the last completed deployment if one exists. CloudWatch alarm-based failure detection is another supported mechanism. I would also track application error and latency, since a task can be technically healthy while a release breaks some requests.

**Follow-up — Is rollback guaranteed if it is the first-ever deployment?**

No. It needs an eligible prior completed deployment; verify the actual mechanism and service status.

*References:* P1 · Documentation-based · [deployment circuit breaker](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-circuit-breaker.html) · [deployment type ecs](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-type-ecs.html) · [deployment alarm failure](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-alarm-failure.html)

<a name="ct213"></a>
### 18. How do you scale an ECS service and its underlying EC2 hosts?

**Interview answer**

Service Auto Scaling adjusts the desired number of service tasks based on metrics, such as CPU or requests per target where supported. With EC2 capacity providers, the instance fleet may also need to scale to make room for those tasks. With Fargate, AWS supplies compute but quotas, subnet IPs and runtime constraints can still limit placement. I would watch desired, running and pending counts and placement events together.

**Follow-up — Does increasing service desired count restart every existing task?**

No; it adjusts service capacity and scheduler reconciliation, rather than inherently replacing all existing tasks.

*References:* P1 · Documentation-based · [service auto scaling](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-auto-scaling.html) · [capacity launch type comparison](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/capacity-launch-type-comparison.html) · [clusters](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/clusters.html)

<a name="ct214"></a>
### 19. How are secrets and logs configured in ECS?

**Interview answer**

I would reference secrets using supported Secrets Manager or Parameter Store options in the task definition, grant the execution role the needed retrieval permission for injection and avoid embedding values in the image or Git. With the awslogs driver I send container output to a configured CloudWatch Logs group. I would retain only necessary logs, redact secrets and check delivery permissions. Injected secret environment values generally require task replacement to receive updates.

**Follow-up — Would I inspect an entire task environment dump during debugging?**

No; it can reveal injected secrets. Use narrowly scoped evidence and redact.

*References:* P1 · Documentation-based · [specifying sensitive data](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/specifying-sensitive-data.html) · [using_awslogs](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/using_awslogs.html) · [task_execution_IAM_role](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_execution_IAM_role.html) · [task_definitions](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_definitions.html)

<a name="ct221"></a>
### 20. How do you use ECS Exec safely for runtime debugging?

**Interview answer**

ECS Exec provides an authorized way to execute commands in a running container using AWS Systems Manager integration, without exposing an SSH port. It must be enabled for the workload with supported runtime, network and IAM configuration. I would normally use logs and task evidence first, then get scoped approval for an interactive session if needed. I would avoid changing a live container manually; a real fix belongs in the image or configuration.

**Follow-up — Does ECS Exec let me access the Fargate host?**

No. It accesses the supported running container, not the underlying managed host.

*References:* P1 · Documentation-based · [ecs exec](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs-exec.html) · [task iam roles](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-iam-roles.html) · [task_execution_IAM_role](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_execution_IAM_role.html)

<a name="topic-3"></a>
## 3. Managed Kubernetes on AWS

**Basic**

<a name="ct107"></a>
### 21. What does AWS manage in EKS?

**Interview answer**

EKS gives me a managed Kubernetes control plane, including its API and etcd infrastructure. The workloads still need execution capacity, which could be managed node groups, self-managed EC2, Fargate or other supported EKS options such as Auto Mode. AWS manages different parts depending on that choice. I still own application manifests, access configuration, capacity decisions, monitoring and compatible upgrades for the components under my responsibility.

**Follow-up — Is a managed node group the same as a fully managed Kubernetes workload?**

No; AWS handles node group lifecycle through supported mechanisms, but applications and their configuration remain our responsibility.

*References:* P0 · Original on a reported topic · [what is eks](https://docs.aws.amazon.com/eks/latest/userguide/what-is-eks.html) · [eks compute](https://docs.aws.amazon.com/eks/latest/userguide/eks-compute.html) · [managed node groups](https://docs.aws.amazon.com/eks/latest/userguide/managed-node-groups.html) · [automode](https://docs.aws.amazon.com/eks/latest/userguide/automode.html) · [E79](../research/INTERVIEW-EXPERIENCES.md#e79)

<a name="ct108"></a>
### 22. What is the purpose of EKS add-ons?

**Interview answer**

Add-ons provide cluster capabilities such as VPC networking, DNS and service routing, plus optional integrations such as storage drivers. EKS-managed add-ons let AWS manage packaging and compatible versions, while I manage choices and configuration within the service's model. I would check compatibility against both the control-plane version and node environments before updating. A cluster can be active even if a networking or DNS add-on is unhealthy.

**Follow-up — Name three common add-ons in conventional EKS clusters.**

Amazon VPC CNI, CoreDNS and kube-proxy. Auto Mode handles some components differently.

*References:* P0 · Documentation-based · [eks add ons](https://docs.aws.amazon.com/eks/latest/userguide/eks-add-ons.html) · [managing vpc cni](https://docs.aws.amazon.com/eks/latest/userguide/managing-vpc-cni.html) · [what is eks](https://docs.aws.amazon.com/eks/latest/userguide/what-is-eks.html)

**Intermediate**

<a name="ct217"></a>
### 23. How does EKS VPC CNI provide Pod networking?

**Interview answer**

In a conventional EKS cluster with Amazon VPC CNI, Pods get VPC network addresses through the CNI's management of ENIs and IP allocation. This provides native VPC routing, but subnet IP space and instance network limits matter for Pod density. I would monitor CNI errors, available addresses and allocation configuration, and plan enough IP capacity before increasing nodes or Pods. Other supported EKS modes may manage networking differently.

**Follow-up — Can a Pod be pending or stuck before the app starts even when CPU is free?**

Yes; IP allocation failure, scheduling constraints and other prerequisites can block it.

*References:* P1 · Documentation-based · [managing vpc cni](https://docs.aws.amazon.com/eks/latest/userguide/managing-vpc-cni.html) · [choosing instance type](https://docs.aws.amazon.com/eks/latest/userguide/choosing-instance-type.html) · [eks compute](https://docs.aws.amazon.com/eks/latest/userguide/eks-compute.html) · [private clusters](https://docs.aws.amazon.com/eks/latest/userguide/private-clusters.html)

<a name="ct218"></a>
### 24. How does EKS expose applications using AWS load balancers?

**Interview answer**

With a compatible AWS Load Balancer Controller setup, an Ingress can provision and configure an ALB for HTTP routing and a LoadBalancer Service can provision an NLB under supported configuration. EKS Auto Mode has its own managed handling and supported configuration surface. I would verify controller ownership, subnets, permissions, target mode, health checks and the actual Kubernetes Service endpoints instead of manually changing the cloud resources behind the controller.

**Follow-up — Does creating an Ingress without the appropriate controller always provision an ALB?**

No; a compatible installed/managed controller and matching configuration are required.

*References:* P1 · Documentation-based · [alb ingress](https://docs.aws.amazon.com/eks/latest/userguide/alb-ingress.html) · [network load balancing](https://docs.aws.amazon.com/eks/latest/userguide/network-load-balancing.html) · [eks add ons](https://docs.aws.amazon.com/eks/latest/userguide/eks-add-ons.html)

<a name="ct219"></a>
### 25. How would you choose EKS public/private API endpoint access?

**Interview answer**

The EKS Kubernetes API endpoint can allow public access, private access or a supported combination. I would restrict the public endpoint to authorized source ranges when it is required and enable private access when workloads or operators need the VPC path. For a private-only cluster, my automation must run from a reachable approved network with working DNS and authentication. Endpoint reachability doesn't mean the caller has Kubernetes permissions.

**Follow-up — Does private API access mean the applications cannot have a public ALB?**

No; the control-plane endpoint and application ingress are separate.

*References:* P1 · Documentation-based · [cluster endpoint](https://docs.aws.amazon.com/eks/latest/userguide/cluster-endpoint.html) · [private clusters](https://docs.aws.amazon.com/eks/latest/userguide/private-clusters.html) · [access entries](https://docs.aws.amazon.com/eks/latest/userguide/access-entries.html)

<a name="ct220"></a>
### 26. How do you troubleshoot EKS control-plane and workload logs?

**Interview answer**

I would distinguish control-plane failures from workload or node failures. EKS can deliver enabled API, audit, authenticator, controller-manager and scheduler logs to CloudWatch. Application logs normally come from workload logging, while node and add-on logs diagnose runtime, networking or DNS issues. I would decide which source can prove the hypothesis and inspect a bounded time range rather than turn on everything and expose sensitive output.

**Follow-up — Are control-plane logs enabled automatically in every cluster?**

No. Verify configuration, retention and associated CloudWatch charges.

*References:* P1 · Documentation-based · [control plane logs](https://docs.aws.amazon.com/eks/latest/userguide/control-plane-logs.html) · [troubleshooting](https://docs.aws.amazon.com/eks/latest/userguide/troubleshooting.html) · [eks add ons](https://docs.aws.amazon.com/eks/latest/userguide/eks-add-ons.html)

**Advanced**

<a name="ct303"></a>
### 27. How would you plan an EKS upgrade without breaking workloads?

**Interview answer**

I would inventory the Kubernetes version, deprecated APIs, add-ons, node versions and application compatibility. I would test changes in a nonproduction cluster or controlled environment, upgrade components in the documented compatible sequence and drain or replace nodes gradually while preserving capacity. EKS Kubernetes upgrades are not a simple downgrade operation, so I need tested recovery or migration options and checkpoints rather than rely on reverting the control-plane version.

**Follow-up — What if an add-on version is incompatible with the target release?**

Select and test a supported version and follow the relevant compatibility/upgrade sequencing.

*References:* P1 · Documentation-based · [update cluster](https://docs.aws.amazon.com/eks/latest/userguide/update-cluster.html) · [eks add ons](https://docs.aws.amazon.com/eks/latest/userguide/eks-add-ons.html) · [managed node groups](https://docs.aws.amazon.com/eks/latest/userguide/managed-node-groups.html) · [what is eks](https://docs.aws.amazon.com/eks/latest/userguide/what-is-eks.html)

<a name="ct304"></a>
### 28. How would you choose and manage EKS node scaling?

**Interview answer**

I separate Pod demand from node capacity. Workload autoscaling changes replicas; a cluster autoscaler or another supported capacity mechanism provisions nodes when scheduling requires them. I would select the capacity mechanism and compute mode that match constraints and avoid multiple controllers managing the same capacity unexpectedly. Pending Pods might be unschedulable for reasons other than CPU, so I would inspect scheduler events and node/CNI constraints before scaling blindly.

**Follow-up — Does HPA itself create EC2 nodes?**

No; it changes workload replicas, and node capacity comes from a separate mechanism.

*References:* P1 · Original on a reported topic · [autoscaling](https://docs.aws.amazon.com/eks/latest/userguide/autoscaling.html) · [eks compute](https://docs.aws.amazon.com/eks/latest/userguide/eks-compute.html) · [automode](https://docs.aws.amazon.com/eks/latest/userguide/automode.html) · [managed node groups](https://docs.aws.amazon.com/eks/latest/userguide/managed-node-groups.html) · [E79](../research/INTERVIEW-EXPERIENCES.md#e79)

<a name="ct307"></a>
### 29. How would you handle an outage affecting an EKS Region or ECS cluster?

**Interview answer**

I would avoid treating managed control-plane availability as a complete disaster recovery plan. If regional resilience is required, I would maintain compatible infrastructure definitions, images in the required registry locations, workload identity, secrets, data recovery and routing in a second approved Region. I would set recovery and data-loss objectives, test restoring real service traffic and keep capacity and cost realistic. Simply recreating the cluster doesn't recreate stateful services.

**Follow-up — Can ECR replication alone meet an application recovery objective?**

No. It distributes images, not databases, network configuration or application state.

*References:* P1 · Original on a reported topic · [what is eks](https://docs.aws.amazon.com/eks/latest/userguide/what-is-eks.html) · [clusters](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/clusters.html) · [replication](https://docs.aws.amazon.com/AmazonECR/latest/userguide/replication.html) · [private clusters](https://docs.aws.amazon.com/eks/latest/userguide/private-clusters.html) · [update cluster](https://docs.aws.amazon.com/eks/latest/userguide/update-cluster.html) · [E79](../research/INTERVIEW-EXPERIENCES.md#e79)

<a name="topic-4"></a>
## 4. Identity, lifecycle and cost decisions

**Intermediate**

<a name="intermediate"></a>
<a name="ct201"></a>
### 30. Which identity pulls an image?

**Interview answer**

It depends on the runtime. For ECS Fargate, the task execution role allows the platform to pull a private ECR image; for ECS on EC2 the container instance role is important, and execution-role features can apply in specific configurations. In EKS on EC2 the node IAM role normally pulls private ECR images, while on EKS Fargate the pod execution role does it. The application role serves a different purpose, so I would confirm the actual launch environment before changing IAM.

**Follow-up — Should AccessDenied on image pull automatically be fixed with an application role grant?**

No. Find the registry pull identity and exact denied action.

*References:* P1 · Documentation-based · [ECR_on_EKS](https://docs.aws.amazon.com/AmazonECR/latest/userguide/ECR_on_EKS.html) · [task_cannot_pull_image](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_cannot_pull_image.html) · [task_execution_IAM_role](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_execution_IAM_role.html) · [ecs iam role overview](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs-iam-role-overview.html) · [pod execution role](https://docs.aws.amazon.com/eks/latest/userguide/pod-execution-role.html)

<a name="ct207"></a>
### 31. What is the difference between ECS task role and execution role?

**Interview answer**

The execution role is for ECS platform actions during startup and operation, such as supported image pull, injecting referenced secrets and CloudWatch Logs delivery. The task role supplies temporary AWS credentials to the application inside the task, for example to read an application S3 bucket. Separating them limits what application code can access. On EC2 there is also a container instance role for host/agent operations.

**Follow-up — If Node.js calls S3 and gets AccessDenied, which role is first to inspect?**

The application task role, not the execution role, assuming it is using its intended SDK credential chain.

*References:* P1 · Documentation-based · [task_execution_IAM_role](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_execution_IAM_role.html) · [task iam roles](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-iam-roles.html) · [ecs iam role overview](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs-iam-role-overview.html)

<a name="ct215"></a>
### 32. How do EKS cluster access entries differ from workload AWS IAM identity?

**Interview answer**

Cluster access entries control mapping of supported IAM principals to Kubernetes API access. Kubernetes authorization then determines what that person or role can do in the cluster. IRSA and EKS Pod Identity instead give workloads temporary AWS credentials for calling services such as S3. I keep these separate: an application that accesses S3 should not automatically become a cluster administrator.

**Follow-up — Can a role that lists EKS clusters necessarily list Kubernetes Pods?**

No; AWS API authorization and Kubernetes API authorization are separate.

*References:* P1 · Documentation-based · [access entries](https://docs.aws.amazon.com/eks/latest/userguide/access-entries.html) · [iam roles for service accounts](https://docs.aws.amazon.com/eks/latest/userguide/iam-roles-for-service-accounts.html) · [pod identities](https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html) · [cluster endpoint](https://docs.aws.amazon.com/eks/latest/userguide/cluster-endpoint.html)

<a name="ct216"></a>
### 33. How do IRSA and EKS Pod Identity compare?

**Interview answer**

Both let a Kubernetes workload obtain scoped temporary AWS credentials using its service account. IRSA uses an IAM OIDC provider and STS web identity with a role trust policy. EKS Pod Identity uses associations and a supported Pod Identity Agent plus IAM trust for the EKS service; it avoids a separate OIDC provider per cluster. I would confirm compute support and SDK compatibility, especially because EKS Fargate uses IRSA for application permissions.

**Follow-up — Do Pod Identity or IRSA change the IAM role used to pull the workload image?**

Normally no; the node or Fargate execution environment performs the image pull before the app starts.

*References:* P1 · Documentation-based · [iam roles for service accounts](https://docs.aws.amazon.com/eks/latest/userguide/iam-roles-for-service-accounts.html) · [pod identities](https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html) · [service accounts](https://docs.aws.amazon.com/eks/latest/userguide/service-accounts.html) · [fargate](https://docs.aws.amazon.com/eks/latest/userguide/fargate.html)

**Advanced**

<a name="advanced"></a>
<a name="ct301"></a>
### 34. Why can two workloads using the same image behave differently?

**Interview answer**

An image only defines packaged content. The actual digest, CPU architecture, runtime configuration, secret versions, network path, IAM identity and available resources can differ. I would compare the resolved digest and the first lifecycle event, then check the environment configuration with sensitive values redacted. For example a container that starts in ECS but cannot access S3 in EKS might have an identity difference rather than an image defect.

**Follow-up — If tags match, do the image bytes necessarily match?**

No. Compare the actual digest; multi-architecture images may resolve a platform-specific child manifest.

*References:* P1 · Documentation-based · [task_definitions](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_definitions.html) · [what is ecr](https://docs.aws.amazon.com/AmazonECR/latest/userguide/what-is-ecr.html) · [ECR_on_EKS](https://docs.aws.amazon.com/AmazonECR/latest/userguide/ECR_on_EKS.html) · [task_cannot_pull_image](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_cannot_pull_image.html) · [fargate](https://docs.aws.amazon.com/eks/latest/userguide/fargate.html)

<a name="ct305"></a>
### 35. How do you compare ECS/EKS on Fargate and EC2 costs?

**Interview answer**

I estimate requested vCPU, memory, storage and running time for Fargate, including additional resources and actual task or Pod size rules. For self-managed EC2 I compare instance utilization, pricing options, EBS and operational effort. EKS also has cluster charges depending on support/version and usage; ECS has its own compute option pricing, including managed instance options. ECR storage, logs, load balancing and networking add cost in both designs. I would use current regional pricing instead of memorizing fixed rates.

**Follow-up — Which is always cheaper?**

Neither. Utilization, architecture, service charges and operational burden affect the answer.

*References:* P1 · Documentation-based · [pricing](https://aws.amazon.com/eks/pricing/) · [pricing](https://aws.amazon.com/ecs/pricing/) · [pricing](https://aws.amazon.com/fargate/pricing/) · [pricing](https://aws.amazon.com/ecr/pricing/) · [capacity launch type comparison](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/capacity-launch-type-comparison.html)

<a name="ct306"></a>
### 36. How would you isolate AWS container workload permissions without static keys?

**Interview answer**

For ECS I use a narrowly scoped task role, while EKS workloads use a supported service-account identity mechanism such as IRSA or Pod Identity. I keep deployment, infrastructure, image-pull and application roles separate, limit the trust relationship and configure the SDK to use temporary credentials. I also protect access to node-level credentials. I would verify both an intended allowed application operation and a harmless denied operation instead of exposing keys or granting administrator access.

**Follow-up — Do the same IAM role name and permissions guarantee both workloads can assume it?**

No. Trust and identity plumbing must match their respective platform.

*References:* P1 · Documentation-based · [task iam roles](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-iam-roles.html) · [iam roles for service accounts](https://docs.aws.amazon.com/eks/latest/userguide/iam-roles-for-service-accounts.html) · [pod identities](https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html) · [access entries](https://docs.aws.amazon.com/eks/latest/userguide/access-entries.html) · [ecs iam role overview](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs-iam-role-overview.html)

## Quick revision

- [How would you explain ECR, ECS and EKS?](#ct101) · [What makes a digest safer than a mutable image tag?](#ct202) · [How would you design an immutable deployment from ECR to ECS or EKS?](#ct302)
- [When would you choose ECS versus EKS?](#ct102) · [How do ECS task networking modes affect routing?](#ct208)
- [What does AWS manage in EKS?](#ct107) · [How does EKS VPC CNI provide Pod networking?](#ct217) · [How would you plan an EKS upgrade without breaking workloads?](#ct303)
- [Which identity pulls an image?](#ct201) · [Why can two workloads using the same image behave differently?](#ct301)

## References

Official technical references reviewed in this chapter.

- [what is ecr](https://docs.aws.amazon.com/AmazonECR/latest/userguide/what-is-ecr.html)
- [registry_auth](https://docs.aws.amazon.com/AmazonECR/latest/userguide/registry_auth.html)
- [docker push ecr image](https://docs.aws.amazon.com/AmazonECR/latest/userguide/docker-push-ecr-image.html)
- [docker pull ecr image](https://docs.aws.amazon.com/AmazonECR/latest/userguide/docker-pull-ecr-image.html)
- [repository policies](https://docs.aws.amazon.com/AmazonECR/latest/userguide/repository-policies.html)
- [image push iam](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-push-iam.html)
- [image tag mutability](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-tag-mutability.html)
- [image scanning](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-scanning.html)
- [LifecyclePolicies](https://docs.aws.amazon.com/AmazonECR/latest/userguide/LifecyclePolicies.html)
- [replication](https://docs.aws.amazon.com/AmazonECR/latest/userguide/replication.html)
- [vpc endpoints](https://docs.aws.amazon.com/AmazonECR/latest/userguide/vpc-endpoints.html)
- [ECR_on_EKS](https://docs.aws.amazon.com/AmazonECR/latest/userguide/ECR_on_EKS.html)
- [Welcome](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html)
- [clusters](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/clusters.html)
- [task_definitions](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_definitions.html)
- [ecs_services](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs_services.html)
- [AWS_Fargate](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html)
- [capacity launch type comparison](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/capacity-launch-type-comparison.html)
- [task_execution_IAM_role](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_execution_IAM_role.html)
- [task iam roles](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-iam-roles.html)
- [ecs iam role overview](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs-iam-role-overview.html)
- [task networking](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-networking.html)
- [task networking awsvpc](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-networking-awsvpc.html)
- [service load balancing](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-load-balancing.html)
- [deployment type ecs](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-type-ecs.html)
- [deployment circuit breaker](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-circuit-breaker.html)
- [deployment alarm failure](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-alarm-failure.html)
- [service auto scaling](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-auto-scaling.html)
- [using_awslogs](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/using_awslogs.html)
- [specifying sensitive data](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/specifying-sensitive-data.html)
- [task_cannot_pull_image](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_cannot_pull_image.html)
- [stopped task errors](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/stopped-task-errors.html)
- [service event messages](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-event-messages.html)
- [ecs exec](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs-exec.html)
- [what is eks](https://docs.aws.amazon.com/eks/latest/userguide/what-is-eks.html)
- [eks compute](https://docs.aws.amazon.com/eks/latest/userguide/eks-compute.html)
- [managed node groups](https://docs.aws.amazon.com/eks/latest/userguide/managed-node-groups.html)
- [fargate](https://docs.aws.amazon.com/eks/latest/userguide/fargate.html)
- [fargate profile](https://docs.aws.amazon.com/eks/latest/userguide/fargate-profile.html)
- [pod execution role](https://docs.aws.amazon.com/eks/latest/userguide/pod-execution-role.html)
- [create node role](https://docs.aws.amazon.com/eks/latest/userguide/create-node-role.html)
- [iam roles for service accounts](https://docs.aws.amazon.com/eks/latest/userguide/iam-roles-for-service-accounts.html)
- [pod identities](https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html)
- [service accounts](https://docs.aws.amazon.com/eks/latest/userguide/service-accounts.html)
- [eks add ons](https://docs.aws.amazon.com/eks/latest/userguide/eks-add-ons.html)
- [managing vpc cni](https://docs.aws.amazon.com/eks/latest/userguide/managing-vpc-cni.html)
- [choosing instance type](https://docs.aws.amazon.com/eks/latest/userguide/choosing-instance-type.html)
- [alb ingress](https://docs.aws.amazon.com/eks/latest/userguide/alb-ingress.html)
- [network load balancing](https://docs.aws.amazon.com/eks/latest/userguide/network-load-balancing.html)
- [access entries](https://docs.aws.amazon.com/eks/latest/userguide/access-entries.html)
- [cluster endpoint](https://docs.aws.amazon.com/eks/latest/userguide/cluster-endpoint.html)
- [private clusters](https://docs.aws.amazon.com/eks/latest/userguide/private-clusters.html)
- [control plane logs](https://docs.aws.amazon.com/eks/latest/userguide/control-plane-logs.html)
- [update cluster](https://docs.aws.amazon.com/eks/latest/userguide/update-cluster.html)
- [troubleshooting](https://docs.aws.amazon.com/eks/latest/userguide/troubleshooting.html)
- [autoscaling](https://docs.aws.amazon.com/eks/latest/userguide/autoscaling.html)
- [automode](https://docs.aws.amazon.com/eks/latest/userguide/automode.html)
- [pricing](https://aws.amazon.com/eks/pricing/)
- [pricing](https://aws.amazon.com/fargate/pricing/)
- [pricing](https://aws.amazon.com/ecr/pricing/)
- [describe images](https://docs.aws.amazon.com/cli/latest/reference/ecr/describe-images.html)
- [describe repositories](https://docs.aws.amazon.com/cli/latest/reference/ecr/describe-repositories.html)
- [describe image scan findings](https://docs.aws.amazon.com/cli/latest/reference/ecr/describe-image-scan-findings.html)
- [describe task definition](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-task-definition.html)
- [describe services](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-services.html)
- [describe tasks](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-tasks.html)
- [list tasks](https://docs.aws.amazon.com/cli/latest/reference/ecs/list-tasks.html)
- [describe clusters](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-clusters.html)
- [describe capacity providers](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-capacity-providers.html)
- [describe cluster](https://docs.aws.amazon.com/cli/latest/reference/eks/describe-cluster.html)
- [describe nodegroup](https://docs.aws.amazon.com/cli/latest/reference/eks/describe-nodegroup.html)
- [describe addon](https://docs.aws.amazon.com/cli/latest/reference/eks/describe-addon.html)
- [list access entries](https://docs.aws.amazon.com/cli/latest/reference/eks/list-access-entries.html)
- [list pod identity associations](https://docs.aws.amazon.com/cli/latest/reference/eks/list-pod-identity-associations.html)
- [filter log events](https://docs.aws.amazon.com/cli/latest/reference/logs/filter-log-events.html)
- [describe target health](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html)
- [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)
- [service_definition_parameters](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service_definition_parameters.html)
- [pricing](https://aws.amazon.com/ecs/pricing/)
- [kubectl_get](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_get/)
- [jsonpath](https://kubernetes.io/docs/reference/kubectl/jsonpath/)
- [field selectors](https://kubernetes.io/docs/concepts/overview/working-with-objects/field-selectors/)

[Home](../README.md) · [Concepts](aws-containers.md) · [Scenarios and tricky](aws-containers-scenarios-and-tricky.md) · [Debug](../cheatsheets/aws-containers.md)
