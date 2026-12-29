# ECR, ECS and EKS

[Home](../../README.md) · [Answer strategy](../../SPEAKING.md) · [Safety](../../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**How would you explain ECR, ECS and EKS?**

ECR stores container images. ECS schedules tasks using AWS’s orchestration model. EKS provides managed Kubernetes. I’d choose the orchestrator around the team’s operating skills, workload requirements and existing APIs.

## Intermediate

P1 · Decision follow-up

**Which identity pulls an image?**

In ECS I’d check the launch type and, where applicable, the task execution role. The application task role serves a different purpose. In EKS I’d check the node or configured pull identity.

## Advanced

P2 · Trade-off follow-up

**Why can two workloads using the same image behave differently?**

Identity, subnet access, architecture, digest resolution and runtime settings can differ. I’d compare the actual digest and first lifecycle event before changing the image.

## Scenario

P0 · Original practice incident

**An ECS deployment reports CannotPullContainerError. What next?**

I’d compare the full image reference, registry Region, authorization and egress or endpoints. I’d restore the approved digest or correct the specific pull permission.

**Rollback** — I’d return to the last healthy task definition if tasks still fail to start. I’d avoid changing the application role as a shortcut.

**Result I’d verify** — I’d verify new tasks pull the intended digest and become healthy. I’d test cold starts so node caches cannot conceal the issue.

## Tricky

P1 · Challenge the assumption

**Does pushing a new tag automatically refresh running tasks?**

No. Running workloads need the appropriate deployment or replacement path.

## Debugging

**R** — Read the ECS stopped reason or EKS Pod events. Distinguish missing manifest, denied pull and connection timeout.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X23](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_cannot_pull_image.html) · [X49](https://docs.aws.amazon.com/eks/latest/userguide/troubleshooting.html) · [X53](https://docs.aws.amazon.com/AmazonECR/latest/userguide/registry_auth.html) · [X65](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs_services.html) · [Y19](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_execution_IAM_role.html)

- [CannotPullContainer task errors in Amazon ECS - Amazon Elastic Container Service](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_cannot_pull_image.html)
- [Troubleshoot problems with Amazon EKS clusters and nodes - Amazon EKS](https://docs.aws.amazon.com/eks/latest/userguide/troubleshooting.html)
- [Private registry authentication in Amazon ECR - Amazon ECR](https://docs.aws.amazon.com/AmazonECR/latest/userguide/registry_auth.html)
- [Amazon ECS services - Amazon Elastic Container Service](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs_services.html)
- [Amazon ECS task execution IAM role - Amazon Elastic Container Service](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_execution_IAM_role.html)


---

[RDS](../../13-aws/rds/README.md) · [CloudWatch and CloudTrail](../../13-aws/observability/README.md)
