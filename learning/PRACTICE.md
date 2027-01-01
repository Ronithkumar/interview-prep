# Practical DevOps study projects

[Home](../README.md) · [Start here](START-HERE.md) · [Lab safety](LAB-SAFETY.md)

The subject scenario pages contain lab sections. Choose one local exercise from each phase, then combine what you learned in a small end-to-end project. These are project proposals, not claims that the full project has been run.

## A local delivery and operations capstone

Use a small existing sample service or static web endpoint. Focus on packaging, delivery, operating it and responding to failures; writing a large application is not the goal.

| Phase | Goal | Evidence to keep |
| --- | --- | --- |
| Git and build | Version the configuration; build a repeatable artifact | Commit SHA, artifact identifier, repeat build result |
| CI/CD | Validate and test before publishing | Pipeline result, intentionally failing test blocked a release |
| Container | Run with a small, disposable configuration | Image identifier, health check, expected port and logs |
| Kubernetes | Roll out in a local cluster and compare desired vs ready replicas | Deployment status, Service endpoints, rollout verification |
| Infrastructure | Review desired-state change in an isolated environment | Sanitised plan/diff and explicitly approved target |
| Observability | Observe request success and latency, simulate a broken deployment | Before/after evidence, incident timeline, one alert or threshold |
| Recovery | Restore the known-good artifact or configuration | Verification from the affected path and cleaned-up resources |

Read the related chapters from the [subject index](../interview-questions/README.md). Keep all secrets out of any public proof of work. Record what you actually did; avoid promising real production deployment if it was a local exercise.

## A troubleshooting exercise

Introduce one reversible fault in your own isolated environment, such as a wrong port mapping, failing health check or nonmatching Service selector. Predict the symptom. Inspect evidence before changing the configuration. Explain why you reject one alternative cause. Restore only the changed configuration and verify from the original client path.

Use the [SadServers-style drills](../practice/sadservers.md) or the [incident finder](../cheatsheets/INCIDENTS.md) when you want a different scenario.

## Lab library

### Foundations

- [DevOps and SDLC labs](../interview-questions/devops-fundamentals-scenarios-and-tricky.md#labs)
- [Linux labs](../interview-questions/linux-scenarios-and-tricky.md#labs)
- [Bash labs](../interview-questions/bash-scenarios-and-tricky.md#labs)
- [Networking labs](../interview-questions/networking-scenarios-and-tricky.md#labs)
- [Git and GitHub labs](../interview-questions/git-scenarios-and-tricky.md#labs)
- [Builds and artifacts labs](../interview-questions/build-tools-scenarios-and-tricky.md#labs)
- [YAML and JSON labs](../interview-questions/build-tools-configuration-scenarios-and-tricky.md#labs)

### CI/CD

- [CI/CD labs](../interview-questions/cicd-scenarios-and-tricky.md#labs)
- [Jenkins labs](../interview-questions/jenkins-scenarios-and-tricky.md#labs)
- [GitHub Actions labs](../interview-questions/github-actions-scenarios-and-tricky.md#labs)

### Containers

- [Docker labs](../interview-questions/docker-scenarios-and-tricky.md#labs)
- [Container internals labs](../interview-questions/docker-internals-scenarios-and-tricky.md#labs)
- [Kubernetes labs](../interview-questions/kubernetes-scenarios-and-tricky.md#labs)
- [Helm labs](../interview-questions/helm-scenarios-and-tricky.md#labs)

### AWS

- [AWS foundations labs](../interview-questions/aws-foundations-scenarios-and-tricky.md#labs)
- [AWS IAM labs](../interview-questions/aws-iam-scenarios-and-tricky.md#labs)
- [AWS VPC labs](../interview-questions/aws-vpc-scenarios-and-tricky.md#labs)
- [AWS EC2, EBS and AMIs labs](../interview-questions/aws-ec2-scenarios-and-tricky.md#labs)
- [AWS S3 labs](../interview-questions/aws-s3-scenarios-and-tricky.md#labs)
- [AWS load balancing and Auto Scaling labs](../interview-questions/aws-load-balancing-scenarios-and-tricky.md#labs)
- [AWS Route 53 and CloudFront labs](../interview-questions/aws-dns-cdn-scenarios-and-tricky.md#labs)
- [AWS RDS and Aurora labs](../interview-questions/aws-rds-scenarios-and-tricky.md#labs)
- [AWS ECR, ECS and EKS labs](../interview-questions/aws-containers-scenarios-and-tricky.md#labs)
- [AWS CloudWatch and CloudTrail labs](../interview-questions/aws-observability-scenarios-and-tricky.md#labs)
- [AWS delivery services labs](../interview-questions/aws-delivery-scenarios-and-tricky.md#labs)

### Infrastructure automation

- [Terraform labs](../interview-questions/terraform-scenarios-and-tricky.md#labs)
- [Ansible labs](../interview-questions/ansible-scenarios-and-tricky.md#labs)
- [GitOps and Argo CD labs](../interview-questions/gitops-scenarios-and-tricky.md#labs)

### Observability

- [Prometheus labs](../interview-questions/prometheus-scenarios-and-tricky.md#labs)
- [Grafana labs](../interview-questions/grafana-scenarios-and-tricky.md#labs)
- [Log aggregation labs](../interview-questions/logging-scenarios-and-tricky.md#labs)
- [OpenTelemetry labs](../interview-questions/observability-scenarios-and-tricky.md#labs)

### Reliability and security

- [SRE labs](../interview-questions/sre-scenarios-and-tricky.md#labs)
- [Incident management and RCA labs](../interview-questions/sre-incidents-scenarios-and-tricky.md#labs)
- [Backups and disaster recovery labs](../interview-questions/sre-recovery-scenarios-and-tricky.md#labs)
- [Availability and scalability labs](../interview-questions/sre-availability-scenarios-and-tricky.md#labs)
- [DevSecOps labs](../interview-questions/devsecops-scenarios-and-tricky.md#labs)
- [Secrets and certificates labs](../interview-questions/devsecops-secrets-scenarios-and-tricky.md#labs)

### Supporting DevOps operations

- [Database operations labs](../interview-questions/databases-scenarios-and-tricky.md#labs)
- [Nginx and reverse proxies labs](../interview-questions/nginx-scenarios-and-tricky.md#labs)
- [FinOps and cloud cost labs](../interview-questions/cloud-cost-scenarios-and-tricky.md#labs)
- [Python for DevOps automation labs](../interview-questions/python-scenarios-and-tricky.md#labs)
- [Operational system architecture labs](../interview-questions/system-design-scenarios-and-tricky.md#labs)
- [Deployment strategies and recovery labs](../interview-questions/system-design-deployments-scenarios-and-tricky.md#labs)
- [DevOps platform engineering labs](../interview-questions/platform-engineering-scenarios-and-tricky.md#labs)
