# First five minutes

[Home](../README.md) · [Method](../research/INTERVIEW-EXPERIENCES.md#e11)

**During an outage** use your incident procedure, alert the owner and establish a timeline. Confirm the account, cluster, host and namespace before any action. If data loss or compromise is plausible, preserve evidence and involve the responsible team immediately.

[Find by symptom](INCIDENTS.md)

## By subject

- [Platform engineering](platform-engineering.md)
- [Deployment strategies](system-design-deployments.md)
- [System design](system-design.md)
- [Nginx and reverse proxies](nginx.md)
- [Python for DevOps](python.md)
- [FinOps and cloud cost](cloud-cost.md)
- [Databases](databases.md)
- [Backups and disaster recovery](sre-recovery.md)
- [Availability and scalability](sre-availability.md)
- [Incident management and RCA](sre-incidents.md)
- [Secrets and certificates](devsecops-secrets.md)
- [OpenTelemetry](observability.md)
- [DevSecOps](devsecops.md)
- [SRE](sre.md)
- [Log aggregation](logging.md)
- [AWS delivery services](aws-delivery.md)
- [Grafana](grafana.md)
- [AWS CloudWatch and CloudTrail](aws-observability.md)
- [Prometheus](prometheus.md)
- [GitOps and Argo CD](gitops.md)
- [Ansible](ansible.md)
- [AWS RDS and Aurora](aws-rds.md)
- [AWS ECR, ECS and EKS](aws-containers.md)
- [Helm](helm.md)
- [Container internals](docker-internals.md)
- [AWS Route 53 and CloudFront](aws-dns-cdn.md)
- [AWS load balancing and Auto Scaling](aws-load-balancing.md)
- [AWS S3](aws-s3.md)
- [AWS foundations](aws-foundations.md)
- [AWS EC2, EBS and AMIs](aws-ec2.md)
- [AWS VPC](aws-vpc.md)
- [AWS IAM](aws-iam.md)
- [GitHub Actions](github-actions.md)
- [CI/CD](cicd.md)
- [YAML and JSON](build-tools-configuration.md)
- [Builds and artifacts](build-tools.md)
- [DevOps and SDLC](devops-fundamentals.md)
- [AWS](aws.md)
- [Bash](bash.md)
- [Docker](docker.md)
- [Git and GitHub](git.md)
- [Jenkins](jenkins.md)
- [Kubernetes](kubernetes.md)
- [Linux](linux.md)
- [Networking](networking.md)
- [Terraform](terraform.md)

## Risk labels

- **R · Read-only** inspects state. Queries can expose secrets, trigger audit logs or use significant resources. Restrict time and scope.
- **P · Low-risk probe** sends traffic, runs a bounded diagnostic or writes local scratch data. Check permission and capacity first.
- **C · Disruptive change** can interrupt work or affect access. Record prior state, approval, owner, canary and abort threshold before proceeding.
- **X · Destructive** can lose data or history. Stop for a reviewed recovery procedure and tested backup. No routine step here requires this class.

Risk depends on context. Treat an uncertain action as higher risk. Command examples use fictional paths, documentation addresses, sample PIDs and service names. Substitute confirmed values. Read one line at a time. A probe must target an approved endpoint with safe semantics.

## Decision path

1. **One user or everyone?** Compare a known-good client with a failing one using the same operation. Check region, version and account.
2. **No response?** Separate DNS, route, TCP and TLS. If the request has an HTTP status, identify the component that produced it.
3. **Only one host?** Compare queue, pressure, memory limits, space, service status and logs against a healthy peer.
4. **Only scheduled runs?** Check effective identity, working directory, interpreter, input and exit codes. Preserve the first error.
5. **Only the new release?** Match build SHA and deployed artifact, configuration, migration state and rollout time. A rollback can be unsafe after a schema change.

## Before changing anything

Record UTC time, impact, evidence and a falsifiable hypothesis. Prefer an approved reversible mitigation when delay causes harm. Avoid concurrent speculative fixes. Compare a canary against an unaffected control. Abort on a new error, worsening latency, integrity risk or exhausted capacity.

## Close the incident

Repeat the failing transaction from the affected path. Verify error rate, p95 latency, saturation, backlog and data integrity for a representative window. Record mitigation separately from proven cause.

    Impact / start and end UTC
    Observed evidence / missing evidence
    Hypothesis / observation that disproved it
    Approved change / prior state / rollback trigger
    User-visible check / metrics / remaining risk
    Prevention owner / due date / test

## Open a cheatsheet

- [Platform engineering](platform-engineering.md)
- [Deployment strategies](system-design-deployments.md)
- [System design](system-design.md)
- [Nginx and reverse proxies](nginx.md)
- [Python for DevOps](python.md)
- [FinOps and cloud cost](cloud-cost.md)
- [Databases](databases.md)
- [Backups and disaster recovery](sre-recovery.md)
- [Availability and scalability](sre-availability.md)
- [Incident management and RCA](sre-incidents.md)
- [Secrets and certificates](devsecops-secrets.md)
- [OpenTelemetry](observability.md)
- [DevSecOps](devsecops.md)
- [SRE](sre.md)
- [Log aggregation](logging.md)
- [AWS delivery services](aws-delivery.md)
- [Grafana](grafana.md)
- [AWS CloudWatch and CloudTrail](aws-observability.md)
- [Prometheus](prometheus.md)
- [GitOps and Argo CD](gitops.md)
- [Ansible](ansible.md)
- [AWS RDS and Aurora](aws-rds.md)
- [AWS ECR, ECS and EKS](aws-containers.md)
- [Helm](helm.md)
- [Container internals](docker-internals.md)
- [AWS Route 53 and CloudFront](aws-dns-cdn.md)
- [AWS load balancing and Auto Scaling](aws-load-balancing.md)
- [AWS S3](aws-s3.md)
- [AWS foundations](aws-foundations.md)
- [AWS EC2, EBS and AMIs](aws-ec2.md)
- [AWS VPC](aws-vpc.md)
- [AWS IAM](aws-iam.md)
- [GitHub Actions](github-actions.md)
- [CI/CD](cicd.md)
- [YAML and JSON](build-tools-configuration.md)
- [Builds and artifacts](build-tools.md)
- [DevOps and SDLC](devops-fundamentals.md)
- [Linux](linux.md)
- [Bash](bash.md)
- [Networking](networking.md)
- [Git](git.md)
- [Docker](docker.md)
- [Kubernetes](kubernetes.md)
- [Jenkins](jenkins.md)
- [AWS](aws.md)
- [Terraform](terraform.md)

[Find an incident by symptom](INCIDENTS.md)
