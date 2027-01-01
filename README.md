# DevOps Interview Questions & Answers | AWS, Linux, Kubernetes and CI/CD

**Learn the concepts. Explain your reasoning. Troubleshoot safely.**

A DevOps interview preparation and troubleshooting handbook for students and engineers. Study Linux, Bash, networking, Git, AWS, Docker, Kubernetes, Jenkins, Terraform, CI/CD, Ansible, SRE and monitoring through topic-wise explanations, scenario-based questions, original practical labs and operational cheat sheets.

45 DevOps subjects · 2,852 primary questions · 633 incident scenarios · AWS-focused cloud coverage

| Learn | Practise | Troubleshoot |
| --- | --- | --- |
| [Start here](learning/START-HERE.md) | [Mock interviews](practice/mock-interviews.md) | [Incident finder](cheatsheets/INCIDENTS.md) |
| [Study order](ROADMAP.md) | [Labs & project](learning/PRACTICE.md) | [Operational guides](cheatsheets/README.md) |
| [Glossary](learning/GLOSSARY.md) | [Rapid revision](practice/quick-revision.md) | [Lab safety](learning/LAB-SAFETY.md) |

[STAR answers](practice/star.md) · [SadServers practice](practice/sadservers.md) · [Official learning resources](learning/RESOURCES.md)

**Preparing for an interview?** Read [How to answer](SPEAKING.md), then pick a subject. Say the answer before looking at the visible explanation. Each expanded chapter follows a topic-first reading sequence, with Basic, Intermediate and Advanced questions inside related topics. For a scenario, name the impact, explain what would change your mind and describe how you would verify recovery.

**On call?** Start with [the first five minutes](cheatsheets/README.md). Check your target, permissions and rollback path before acting. The examples use fictional identifiers and include probes that can produce traffic or reveal data.

## Browse on mobile

[Question index](interview-questions/README.md) · [All debugging guides](cheatsheets/README.md) · [Practice](practice/quick-revision.md) · [Coverage and gaps](research/COVERAGE-MATRIX.md)

### Learning roadmap

```mermaid
flowchart TD
  A["Foundations: Linux, networking, Git"] --> B["Delivery: CI/CD and artifacts"]
  B --> C["Containers: Docker and Kubernetes"]
  C --> D["AWS and infrastructure automation"]
  D --> E["Monitoring, reliability and security"]
  E --> F["Practice, incidents and recovery"]
```

**Text path:** Foundations → delivery → containers → AWS and infrastructure automation → operations → practice. New students can follow this sequence; experienced engineers can skip to a weak topic.

## Start here

### Foundations

<a name="5-devops-and-sdlc--52-questions"></a>

**DevOps and SDLC · 52 questions**

[Concepts](interview-questions/devops-fundamentals.md#topic-guide) · [Practice](interview-questions/devops-fundamentals-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/devops-fundamentals.md) · [Labs](interview-questions/devops-fundamentals-scenarios-and-tricky.md#labs) · [Revision](interview-questions/devops-fundamentals.md#quick-revision)

<a name="1-linux--140-questions"></a>

**Linux · 140 questions**

[Concepts](interview-questions/linux-concepts.md#topic-guide) · [Practice](interview-questions/linux-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/linux.md) · [Labs](interview-questions/linux-scenarios-and-tricky.md#labs) · [Revision](interview-questions/linux-concepts.md#quick-revision)

<a name="2-bash--145-questions"></a>

**Bash · 145 questions**

[Concepts](interview-questions/bash-concepts.md#topic-guide) · [Practice](interview-questions/bash-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/bash.md) · [Labs](interview-questions/bash-scenarios-and-tricky.md#labs) · [Revision](interview-questions/bash-concepts.md#quick-revision)

<a name="3-networking--165-questions"></a>

**Networking · 165 questions**

[Concepts](interview-questions/networking-concepts.md#topic-guide) · [Practice](interview-questions/networking-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/networking.md) · [Labs](interview-questions/networking-scenarios-and-tricky.md#labs) · [Revision](interview-questions/networking-concepts.md#quick-revision)

<a name="4-git-and-github--114-questions"></a>

**Git and GitHub · 114 questions**

[Concepts](interview-questions/git-concepts.md#topic-guide) · [Practice](interview-questions/git-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/git.md) · [Labs](interview-questions/git-scenarios-and-tricky.md#labs) · [Revision](interview-questions/git-concepts.md#quick-revision)

<a name="6-builds-and-artifacts--39-questions"></a>

**Builds and artifacts · 39 questions**

[Concepts](interview-questions/build-tools.md#topic-guide) · [Practice](interview-questions/build-tools-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/build-tools.md) · [Labs](interview-questions/build-tools-scenarios-and-tricky.md#labs) · [Revision](interview-questions/build-tools.md#quick-revision)

<a name="7-yaml-and-json--32-questions"></a>

**YAML and JSON · 32 questions**

[Concepts](interview-questions/build-tools-configuration.md#topic-guide) · [Practice](interview-questions/build-tools-configuration-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/build-tools-configuration.md) · [Labs](interview-questions/build-tools-configuration-scenarios-and-tricky.md#labs) · [Revision](interview-questions/build-tools-configuration.md#quick-revision)

## Delivery and cloud

### CI/CD

<a name="8-cicd--49-questions"></a>

**CI/CD · 49 questions**

[Concepts](interview-questions/cicd.md#topic-guide) · [Practice](interview-questions/cicd-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/cicd.md) · [Labs](interview-questions/cicd-scenarios-and-tricky.md#labs) · [Revision](interview-questions/cicd.md#quick-revision)

<a name="9-jenkins--93-questions"></a>

**Jenkins · 93 questions**

[Concepts](interview-questions/jenkins.md#topic-guide) · [Practice](interview-questions/jenkins-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/jenkins.md) · [Labs](interview-questions/jenkins-scenarios-and-tricky.md#labs) · [Revision](interview-questions/jenkins.md#quick-revision)

<a name="10-github-actions--42-questions"></a>

**GitHub Actions · 42 questions**

[Concepts](interview-questions/github-actions.md#topic-guide) · [Practice](interview-questions/github-actions-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/github-actions.md) · [Labs](interview-questions/github-actions-scenarios-and-tricky.md#labs) · [Revision](interview-questions/github-actions.md#quick-revision)

### Containers

<a name="11-docker--92-questions"></a>

**Docker · 92 questions**

[Concepts](interview-questions/docker.md#topic-guide) · [Practice](interview-questions/docker-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/docker.md) · [Labs](interview-questions/docker-scenarios-and-tricky.md#labs) · [Revision](interview-questions/docker.md#quick-revision)

<a name="21-container-internals--37-questions"></a>

**Container internals · 37 questions**

[Concepts](interview-questions/docker-internals.md#topic-guide) · [Practice](interview-questions/docker-internals-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/docker-internals.md) · [Labs](interview-questions/docker-internals-scenarios-and-tricky.md#labs) · [Revision](interview-questions/docker-internals.md#quick-revision)

<a name="12-kubernetes--101-questions"></a>

**Kubernetes · 101 questions**

[Concepts](interview-questions/kubernetes.md#topic-guide) · [Practice](interview-questions/kubernetes-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/kubernetes.md) · [Labs](interview-questions/kubernetes-scenarios-and-tricky.md#labs) · [Revision](interview-questions/kubernetes.md#quick-revision)

<a name="22-helm--65-questions"></a>

**Helm · 65 questions**

[Concepts](interview-questions/helm.md#topic-guide) · [Practice](interview-questions/helm-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/helm.md) · [Labs](interview-questions/helm-scenarios-and-tricky.md#labs) · [Revision](interview-questions/helm.md#quick-revision)

### AWS

<a name="16-aws-foundations--61-questions"></a>

**AWS foundations · 61 questions**

[Concepts](interview-questions/aws-foundations.md#topic-guide) · [Practice](interview-questions/aws-foundations-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/aws-foundations.md) · [Labs](interview-questions/aws-foundations-scenarios-and-tricky.md#labs) · [Revision](interview-questions/aws-foundations.md#quick-revision)

<a name="13-aws-iam--84-questions"></a>

**AWS IAM · 84 questions**

[Concepts](interview-questions/aws-iam.md#topic-guide) · [Practice](interview-questions/aws-iam-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/aws-iam.md) · [Labs](interview-questions/aws-iam-scenarios-and-tricky.md#labs) · [Revision](interview-questions/aws-iam.md#quick-revision)

<a name="14-aws-vpc--66-questions"></a>

**AWS VPC · 66 questions**

[Concepts](interview-questions/aws-vpc.md#topic-guide) · [Practice](interview-questions/aws-vpc-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/aws-vpc.md) · [Labs](interview-questions/aws-vpc-scenarios-and-tricky.md#labs) · [Revision](interview-questions/aws-vpc.md#quick-revision)

<a name="15-aws-ec2-ebs-and-amis--83-questions"></a>

**AWS EC2, EBS and AMIs · 83 questions**

[Concepts](interview-questions/aws-ec2.md#topic-guide) · [Practice](interview-questions/aws-ec2-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/aws-ec2.md) · [Labs](interview-questions/aws-ec2-scenarios-and-tricky.md#labs) · [Revision](interview-questions/aws-ec2.md#quick-revision)

<a name="17-aws-s3--70-questions"></a>

**AWS S3 · 70 questions**

[Concepts](interview-questions/aws-s3.md#topic-guide) · [Practice](interview-questions/aws-s3-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/aws-s3.md) · [Labs](interview-questions/aws-s3-scenarios-and-tricky.md#labs) · [Revision](interview-questions/aws-s3.md#quick-revision)

<a name="18-aws-load-balancing-and-auto-scaling--61-questions"></a>

**AWS load balancing and Auto Scaling · 61 questions**

[Concepts](interview-questions/aws-load-balancing.md#topic-guide) · [Practice](interview-questions/aws-load-balancing-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/aws-load-balancing.md) · [Labs](interview-questions/aws-load-balancing-scenarios-and-tricky.md#labs) · [Revision](interview-questions/aws-load-balancing.md#quick-revision)

<a name="20-aws-route-53-and-cloudfront--69-questions"></a>

**AWS Route 53 and CloudFront · 69 questions**

[Concepts](interview-questions/aws-dns-cdn.md#topic-guide) · [Practice](interview-questions/aws-dns-cdn-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/aws-dns-cdn.md) · [Labs](interview-questions/aws-dns-cdn-scenarios-and-tricky.md#labs) · [Revision](interview-questions/aws-dns-cdn.md#quick-revision)

<a name="24-aws-rds-and-aurora--69-questions"></a>

**AWS RDS and Aurora · 69 questions**

[Concepts](interview-questions/aws-rds.md#topic-guide) · [Practice](interview-questions/aws-rds-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/aws-rds.md) · [Labs](interview-questions/aws-rds-scenarios-and-tricky.md#labs) · [Revision](interview-questions/aws-rds.md#quick-revision)

<a name="23-aws-ecr-ecs-and-eks--67-questions"></a>

**AWS ECR, ECS and EKS · 67 questions**

[Concepts](interview-questions/aws-containers.md#topic-guide) · [Practice](interview-questions/aws-containers-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/aws-containers.md) · [Labs](interview-questions/aws-containers-scenarios-and-tricky.md#labs) · [Revision](interview-questions/aws-containers.md#quick-revision)

<a name="28-aws-cloudwatch-and-cloudtrail--66-questions"></a>

**AWS CloudWatch and CloudTrail · 66 questions**

[Concepts](interview-questions/aws-observability.md#topic-guide) · [Practice](interview-questions/aws-observability-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/aws-observability.md) · [Labs](interview-questions/aws-observability-scenarios-and-tricky.md#labs) · [Revision](interview-questions/aws-observability.md#quick-revision)

<a name="30-aws-delivery-services--65-questions"></a>

**AWS delivery services · 65 questions**

[Concepts](interview-questions/aws-delivery.md#topic-guide) · [Practice](interview-questions/aws-delivery-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/aws-delivery.md) · [Labs](interview-questions/aws-delivery-scenarios-and-tricky.md#labs) · [Revision](interview-questions/aws-delivery.md#quick-revision)

[AWS service index](interview-questions/aws.md) · [Shared AWS guide](cheatsheets/aws.md)

### Infrastructure automation

<a name="19-terraform--74-questions"></a>

**Terraform · 74 questions**

[Concepts](interview-questions/terraform.md#topic-guide) · [Practice](interview-questions/terraform-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/terraform.md) · [Labs](interview-questions/terraform-scenarios-and-tricky.md#labs) · [Revision](interview-questions/terraform.md#quick-revision)

<a name="25-ansible--43-questions"></a>

**Ansible · 43 questions**

[Concepts](interview-questions/ansible.md#topic-guide) · [Practice](interview-questions/ansible-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/ansible.md) · [Labs](interview-questions/ansible-scenarios-and-tricky.md#labs) · [Revision](interview-questions/ansible.md#quick-revision)

<a name="26-gitops-and-argo-cd--39-questions"></a>

**GitOps and Argo CD · 39 questions**

[Concepts](interview-questions/gitops.md#topic-guide) · [Practice](interview-questions/gitops-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/gitops.md) · [Labs](interview-questions/gitops-scenarios-and-tricky.md#labs) · [Revision](interview-questions/gitops.md#quick-revision)

## Operations and design

### Observability

<a name="27-prometheus--41-questions"></a>

**Prometheus · 41 questions**

[Concepts](interview-questions/prometheus.md#topic-guide) · [Practice](interview-questions/prometheus-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/prometheus.md) · [Labs](interview-questions/prometheus-scenarios-and-tricky.md#labs) · [Revision](interview-questions/prometheus.md#quick-revision)

<a name="29-grafana--31-questions"></a>

**Grafana · 31 questions**

[Concepts](interview-questions/grafana.md#topic-guide) · [Practice](interview-questions/grafana-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/grafana.md) · [Labs](interview-questions/grafana-scenarios-and-tricky.md#labs) · [Revision](interview-questions/grafana.md#quick-revision)

<a name="31-log-aggregation--37-questions"></a>

**Log aggregation · 37 questions**

[Concepts](interview-questions/logging.md#topic-guide) · [Practice](interview-questions/logging-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/logging.md) · [Labs](interview-questions/logging-scenarios-and-tricky.md#labs) · [Revision](interview-questions/logging.md#quick-revision)

<a name="34-opentelemetry--57-questions"></a>

**OpenTelemetry · 57 questions**

[Concepts](interview-questions/observability.md#topic-guide) · [Practice](interview-questions/observability-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/observability.md) · [Labs](interview-questions/observability-scenarios-and-tricky.md#labs) · [Revision](interview-questions/observability.md#quick-revision)

[Monitoring index](interview-questions/monitoring.md)

### Reliability and security

<a name="32-sre--56-questions"></a>

**SRE · 56 questions**

[Concepts](interview-questions/sre.md#topic-guide) · [Practice](interview-questions/sre-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/sre.md) · [Labs](interview-questions/sre-scenarios-and-tricky.md#labs) · [Revision](interview-questions/sre.md#quick-revision)

<a name="36-incident-management-and-rca--55-questions"></a>

**Incident management and RCA · 55 questions**

[Concepts](interview-questions/sre-incidents.md#topic-guide) · [Practice](interview-questions/sre-incidents-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/sre-incidents.md) · [Labs](interview-questions/sre-incidents-scenarios-and-tricky.md#labs) · [Revision](interview-questions/sre-incidents.md#quick-revision)

<a name="38-backups-and-disaster-recovery--42-questions"></a>

**Backups and disaster recovery · 42 questions**

[Concepts](interview-questions/sre-recovery.md#topic-guide) · [Practice](interview-questions/sre-recovery-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/sre-recovery.md) · [Labs](interview-questions/sre-recovery-scenarios-and-tricky.md#labs) · [Revision](interview-questions/sre-recovery.md#quick-revision)

<a name="37-availability-and-scalability--44-questions"></a>

**Availability and scalability · 44 questions**

[Concepts](interview-questions/sre-availability.md#topic-guide) · [Practice](interview-questions/sre-availability-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/sre-availability.md) · [Labs](interview-questions/sre-availability-scenarios-and-tricky.md#labs) · [Revision](interview-questions/sre-availability.md#quick-revision)

<a name="33-devsecops--45-questions"></a>

**DevSecOps · 45 questions**

[Concepts](interview-questions/devsecops.md#topic-guide) · [Practice](interview-questions/devsecops-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/devsecops.md) · [Labs](interview-questions/devsecops-scenarios-and-tricky.md#labs) · [Revision](interview-questions/devsecops.md#quick-revision)

<a name="35-secrets-and-certificates--45-questions"></a>

**Secrets and certificates · 45 questions**

[Concepts](interview-questions/devsecops-secrets.md#topic-guide) · [Practice](interview-questions/devsecops-secrets-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/devsecops-secrets.md) · [Labs](interview-questions/devsecops-secrets-scenarios-and-tricky.md#labs) · [Revision](interview-questions/devsecops-secrets.md#quick-revision)

### Supporting DevOps operations

<a name="39-databases--50-questions"></a>

**Database operations · 50 questions**

[Concepts](interview-questions/databases.md#topic-guide) · [Practice](interview-questions/databases-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/databases.md) · [Labs](interview-questions/databases-scenarios-and-tricky.md#labs) · [Revision](interview-questions/databases.md#quick-revision)

<a name="42-nginx-and-reverse-proxies--32-questions"></a>

**Nginx and reverse proxies · 32 questions**

[Concepts](interview-questions/nginx.md#topic-guide) · [Practice](interview-questions/nginx-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/nginx.md) · [Labs](interview-questions/nginx-scenarios-and-tricky.md#labs) · [Revision](interview-questions/nginx.md#quick-revision)

<a name="40-finops-and-cloud-cost--43-questions"></a>

**FinOps and cloud cost · 43 questions**

[Concepts](interview-questions/cloud-cost.md#topic-guide) · [Practice](interview-questions/cloud-cost-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/cloud-cost.md) · [Labs](interview-questions/cloud-cost-scenarios-and-tricky.md#labs) · [Revision](interview-questions/cloud-cost.md#quick-revision)

<a name="41-python-for-devops--62-questions"></a>

**Python for DevOps automation · 62 questions**

[Concepts](interview-questions/python.md#topic-guide) · [Practice](interview-questions/python-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/python.md) · [Labs](interview-questions/python-scenarios-and-tricky.md#labs) · [Revision](interview-questions/python.md#quick-revision)

<a name="43-system-design--43-questions"></a>

**Operational system architecture · 43 questions**

[Concepts](interview-questions/system-design.md#topic-guide) · [Practice](interview-questions/system-design-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/system-design.md) · [Labs](interview-questions/system-design-scenarios-and-tricky.md#labs) · [Revision](interview-questions/system-design.md#quick-revision)

<a name="44-deployment-strategies--46-questions"></a>

**Deployment strategies and recovery · 46 questions**

[Concepts](interview-questions/system-design-deployments.md#topic-guide) · [Practice](interview-questions/system-design-deployments-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/system-design-deployments.md) · [Labs](interview-questions/system-design-deployments-scenarios-and-tricky.md#labs) · [Revision](interview-questions/system-design-deployments.md#quick-revision)

<a name="45-platform-engineering--40-questions"></a>

**DevOps platform engineering · 40 questions**

[Concepts](interview-questions/platform-engineering.md#topic-guide) · [Practice](interview-questions/platform-engineering-scenarios-and-tricky.md#topic-guide) · [Debug](cheatsheets/platform-engineering.md) · [Labs](interview-questions/platform-engineering-scenarios-and-tricky.md#labs) · [Revision](interview-questions/platform-engineering.md#quick-revision)

## Production cheatsheets

[All 46 operational guides](cheatsheets/README.md#by-subject) · [Find by symptom](cheatsheets/INCIDENTS.md)

## How to read the labels

P0 covers essentials, P1 practical depth and P2 specialised trade-offs. Priorities are editorial judgments, independent of question difficulty; Quick revision is a curated starting shortlist, not an exhaustive list of all P0 questions. Reported themes and adapted questions link to candidate accounts. All scenarios are original practice cases. The answers are examples of reasoning, never a claim about the reader’s employment.

## Handbook maintenance

[Study order](ROADMAP.md) · [Coverage](research/COVERAGE-MATRIX.md) · [Progress](PROGRESS.md) · [Interview evidence](research/INTERVIEW-EXPERIENCES.md) · [Sources](research/SOURCES.md) · [Research log](research/RESEARCH-LOG.md) · [Technical audit](research/TECHNICAL-AUDIT.md) · [Student-readiness audit](research/STUDENT-READINESS-AUDIT.md) · [Limits](research/KNOWN-LIMITATIONS.md) · [Contributing](CONTRIBUTING.md) · [Master prompt](MASTER_PROMPT.md) · [Changes](CHANGELOG.md)
