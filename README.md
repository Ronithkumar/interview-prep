# DevOps interview prep and troubleshooting

[STAR answers](practice/star.md) · [Rapid revision](practice/quick-revision.md) · [Incident finder](cheatsheets/INCIDENTS.md) · [Mock interviews](practice/mock-interviews.md) · [SadServers](practice/sadservers.md)

**Preparing for an interview?** Read [How to answer](SPEAKING.md), then pick a subject. Say the answer before looking at the visible explanation. Each expanded chapter follows a topic-first reading sequence, with Basic, Intermediate and Advanced questions inside related topics. For a scenario, name the impact, explain what would change your mind and describe how you would verify recovery.

**On call?** Start with [the first five minutes](cheatsheets/README.md). Check your target, permissions and rollback path before acting. The examples use fictional identifiers and include probes that can produce traffic or reveal data.

## Browse on mobile

[Question index](interview-questions/README.md) · [All debugging guides](cheatsheets/README.md) · [Practice](practice/quick-revision.md) · [Coverage and gaps](research/COVERAGE-MATRIX.md)

## Start here

### 1. Linux · 140 questions

[Read concepts](interview-questions/linux-concepts.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/linux-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/linux.md)

10 learning topics · 5 incident areas · [Six labs](interview-questions/linux-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/linux-concepts.md#quick-revision)

### 2. Bash · 145 questions

[Read concepts](interview-questions/bash-concepts.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/bash-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/bash.md)

9 learning topics · 6 incident areas · [Eight labs](interview-questions/bash-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/bash-concepts.md#quick-revision)

### 3. Networking · 165 questions

[Read concepts](interview-questions/networking-concepts.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/networking-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/networking.md)

11 learning topics · 7 incident areas · [Nine labs](interview-questions/networking-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/networking-concepts.md#quick-revision)

### 4. Git and GitHub · 114 questions

[Read concepts](interview-questions/git-concepts.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/git-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/git.md)

6 learning topics · 4 incident areas · [Eight labs](interview-questions/git-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/git-concepts.md#quick-revision).

### 5. DevOps and SDLC · 52 questions

[Read concepts](interview-questions/devops-fundamentals.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/devops-fundamentals-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/devops-fundamentals.md)

4 learning topics · 4 incident areas · [Three labs](interview-questions/devops-fundamentals-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/devops-fundamentals.md#quick-revision).

### 6. Builds and artifacts · 39 questions

[Read concepts](interview-questions/build-tools.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/build-tools-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/build-tools.md)

4 learning topics · 4 incident areas · [Three labs](interview-questions/build-tools-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/build-tools.md#quick-revision).

### 7. YAML and JSON · 32 questions

[Read concepts](interview-questions/build-tools-configuration.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/build-tools-configuration-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/build-tools-configuration.md)

3 learning topics · 3 incident areas · [Three labs](interview-questions/build-tools-configuration-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/build-tools-configuration.md#quick-revision).

### 8. CI/CD · 49 questions

[Read concepts](interview-questions/cicd.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/cicd-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/cicd.md)

3 learning topics · 3 incident areas · [Four labs](interview-questions/cicd-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/cicd.md#quick-revision).

### 9. Jenkins · 93 questions

[Read concepts](interview-questions/jenkins.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/jenkins-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/jenkins.md)

5 learning topics · 4 incident areas · [3 labs](interview-questions/jenkins-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/jenkins.md#quick-revision).

### 10. GitHub Actions · 42 questions

[Read concepts](interview-questions/github-actions.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/github-actions-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/github-actions.md)

3 learning topics · 3 incident areas · [3 labs](interview-questions/github-actions-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/github-actions.md#quick-revision).

### 11. Docker · 92 questions

[Read concepts](interview-questions/docker.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/docker-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/docker.md)

8 learning topics · 6 incident areas · [3 labs](interview-questions/docker-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/docker.md#quick-revision).

### 12. Kubernetes · 101 questions

[Read concepts](interview-questions/kubernetes.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/kubernetes-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/kubernetes.md)

6 learning topics · 4 incident areas · [3 labs](interview-questions/kubernetes-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/kubernetes.md#quick-revision).

### 13. AWS IAM · 84 questions

[Read concepts](interview-questions/aws-iam.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/aws-iam-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/aws-iam.md)

4 learning topics · 3 incident areas · [2 labs](interview-questions/aws-iam-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/aws-iam.md#quick-revision).

### 14. AWS VPC · 66 questions

[Read concepts](interview-questions/aws-vpc.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/aws-vpc-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/aws-vpc.md)

6 learning topics · 5 incident areas · [3 labs](interview-questions/aws-vpc-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/aws-vpc.md#quick-revision).

### 15. AWS EC2, EBS and AMIs · 83 questions

[Read concepts](interview-questions/aws-ec2.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/aws-ec2-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/aws-ec2.md)

6 learning topics · 4 incident areas · [3 labs](interview-questions/aws-ec2-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/aws-ec2.md#quick-revision).

### 16. AWS foundations · 61 questions

[Read concepts](interview-questions/aws-foundations.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/aws-foundations-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/aws-foundations.md)

5 learning topics · 3 incident areas · [1 labs](interview-questions/aws-foundations-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/aws-foundations.md#quick-revision).

### 17. AWS S3 · 70 questions

[Read concepts](interview-questions/aws-s3.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/aws-s3-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/aws-s3.md)

5 learning topics · 5 incident areas · [3 labs](interview-questions/aws-s3-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/aws-s3.md#quick-revision).

### 18. AWS load balancing and Auto Scaling · 61 questions

[Read concepts](interview-questions/aws-load-balancing.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/aws-load-balancing-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/aws-load-balancing.md)

4 learning topics · 3 incident areas · [3 labs](interview-questions/aws-load-balancing-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/aws-load-balancing.md#quick-revision).

### 19. Terraform · 74 questions

[Read concepts](interview-questions/terraform.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/terraform-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/terraform.md)

4 learning topics · 3 incident areas · [1 labs](interview-questions/terraform-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/terraform.md#quick-revision).

### 20. AWS Route 53 and CloudFront · 69 questions

[Read concepts](interview-questions/aws-dns-cdn.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/aws-dns-cdn-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/aws-dns-cdn.md)

5 learning topics · 3 incident areas · [3 labs](interview-questions/aws-dns-cdn-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/aws-dns-cdn.md#quick-revision).

### 21. Container internals · 37 questions

[Read concepts](interview-questions/docker-internals.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/docker-internals-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/docker-internals.md)

3 learning topics · 2 incident areas · [2 labs](interview-questions/docker-internals-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/docker-internals.md#quick-revision).

### 22. Helm · 65 questions

[Read concepts](interview-questions/helm.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/helm-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/helm.md)

4 learning topics · 3 incident areas · [1 labs](interview-questions/helm-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/helm.md#quick-revision).

### 23. AWS ECR, ECS and EKS · 67 questions

[Read concepts](interview-questions/aws-containers.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/aws-containers-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/aws-containers.md)

4 learning topics · 3 incident areas · [3 labs](interview-questions/aws-containers-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/aws-containers.md#quick-revision).

### 24. AWS RDS and Aurora · 69 questions

[Read concepts](interview-questions/aws-rds.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/aws-rds-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/aws-rds.md)

5 learning topics · 4 incident areas · [3 labs](interview-questions/aws-rds-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/aws-rds.md#quick-revision).

### 25. Ansible · 43 questions

[Read concepts](interview-questions/ansible.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/ansible-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/ansible.md)

3 learning topics · 2 incident areas · [2 labs](interview-questions/ansible-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/ansible.md#quick-revision).

### 26. GitOps and Argo CD · 39 questions

[Read concepts](interview-questions/gitops.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/gitops-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/gitops.md)

3 learning topics · 3 incident areas · [2 labs](interview-questions/gitops-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/gitops.md#quick-revision).

### 27. Prometheus · 41 questions

[Read concepts](interview-questions/prometheus.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/prometheus-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/prometheus.md)

3 learning topics · 2 incident areas · [2 labs](interview-questions/prometheus-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/prometheus.md#quick-revision).

### 28. AWS CloudWatch and CloudTrail · 66 questions

[Read concepts](interview-questions/aws-observability.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/aws-observability-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/aws-observability.md)

4 learning topics · 3 incident areas · [4 labs](interview-questions/aws-observability-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/aws-observability.md#quick-revision).

### 29. Grafana · 31 questions

[Read concepts](interview-questions/grafana.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/grafana-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/grafana.md)

3 learning topics · 2 incident areas · [2 labs](interview-questions/grafana-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/grafana.md#quick-revision).

### 30. AWS delivery services · 65 questions

[Read concepts](interview-questions/aws-delivery.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/aws-delivery-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/aws-delivery.md)

4 learning topics · 3 incident areas · [4 labs](interview-questions/aws-delivery-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/aws-delivery.md#quick-revision).

### 31. Log aggregation · 37 questions

[Read concepts](interview-questions/logging.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/logging-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/logging.md)

3 learning topics · 2 incident areas · [2 labs](interview-questions/logging-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/logging.md#quick-revision).

### 32. SRE · 56 questions

[Read concepts](interview-questions/sre.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/sre-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/sre.md)

4 learning topics · 2 incident areas · [4 labs](interview-questions/sre-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/sre.md#quick-revision).

### 33. DevSecOps · 45 questions

[Read concepts](interview-questions/devsecops.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/devsecops-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/devsecops.md)

3 learning topics · 2 incident areas · [1 labs](interview-questions/devsecops-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/devsecops.md#quick-revision).

### 34. OpenTelemetry · 57 questions

[Read concepts](interview-questions/observability.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/observability-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/observability.md)

4 learning topics · 2 incident areas · [4 labs](interview-questions/observability-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/observability.md#quick-revision).

### 35. Secrets and certificates · 45 questions

[Read concepts](interview-questions/devsecops-secrets.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/devsecops-secrets-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/devsecops-secrets.md)

2 learning topics · 2 incident areas · [1 labs](interview-questions/devsecops-secrets-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/devsecops-secrets.md#quick-revision).

### 36. Incident management and RCA · 55 questions

[Read concepts](interview-questions/sre-incidents.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/sre-incidents-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/sre-incidents.md)

3 learning topics · 2 incident areas · [4 labs](interview-questions/sre-incidents-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/sre-incidents.md#quick-revision).

### 37. Availability and scalability · 44 questions

[Read concepts](interview-questions/sre-availability.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/sre-availability-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/sre-availability.md)

3 learning topics · 2 incident areas · [1 labs](interview-questions/sre-availability-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/sre-availability.md#quick-revision).

### 38. Backups and disaster recovery · 42 questions

[Read concepts](interview-questions/sre-recovery.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/sre-recovery-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/sre-recovery.md)

4 learning topics · 3 incident areas · [4 labs](interview-questions/sre-recovery-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/sre-recovery.md#quick-revision).

### 39. Databases · 50 questions

[Read concepts](interview-questions/databases.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/databases-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/databases.md)

4 learning topics · 3 incident areas · [4 labs](interview-questions/databases-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/databases.md#quick-revision).

### 40. FinOps and cloud cost · 43 questions

[Read concepts](interview-questions/cloud-cost.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/cloud-cost-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/cloud-cost.md)

3 learning topics · 2 incident areas · [1 labs](interview-questions/cloud-cost-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/cloud-cost.md#quick-revision).

### 41. Python for DevOps · 62 questions

[Read concepts](interview-questions/python.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/python-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/python.md)

4 learning topics · 2 incident areas · [5 labs](interview-questions/python-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/python.md#quick-revision).

### 42. Nginx and reverse proxies · 32 questions

[Read concepts](interview-questions/nginx.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/nginx-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/nginx.md)

3 learning topics · 2 incident areas · [2 labs](interview-questions/nginx-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/nginx.md#quick-revision).

### 43. System design · 43 questions

[Read concepts](interview-questions/system-design.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/system-design-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/system-design.md)

3 learning topics · 2 incident areas · [1 labs](interview-questions/system-design-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/system-design.md#quick-revision).

### 44. Deployment strategies · 46 questions

[Read concepts](interview-questions/system-design-deployments.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/system-design-deployments-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/system-design-deployments.md)

3 learning topics · 2 incident areas · [4 labs](interview-questions/system-design-deployments-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/system-design-deployments.md#quick-revision).

### 45. Platform engineering · 40 questions

[Read concepts](interview-questions/platform-engineering.md#topic-guide) · [Practice scenarios and tricky questions](interview-questions/platform-engineering-scenarios-and-tricky.md#topic-guide) · [Debugging cheatsheet](cheatsheets/platform-engineering.md)

3 learning topics · 3 incident areas · [4 labs](interview-questions/platform-engineering-scenarios-and-tricky.md#labs) · [Rapid revision](interview-questions/platform-engineering.md#quick-revision).

## Delivery and cloud



- [AWS · 11 service rounds](interview-questions/aws.md)

## Operations and design

- [Prometheus and Grafana](interview-questions/monitoring.md)





## Production cheatsheets

- [Platform engineering](cheatsheets/platform-engineering.md)
- [Deployment strategies](cheatsheets/system-design-deployments.md)
- [System design](cheatsheets/system-design.md)
- [Nginx and reverse proxies](cheatsheets/nginx.md)
- [Python for DevOps](cheatsheets/python.md)
- [FinOps and cloud cost](cheatsheets/cloud-cost.md)
- [Databases](cheatsheets/databases.md)
- [Backups and disaster recovery](cheatsheets/sre-recovery.md)
- [Availability and scalability](cheatsheets/sre-availability.md)
- [Incident management and RCA](cheatsheets/sre-incidents.md)
- [Secrets and certificates](cheatsheets/devsecops-secrets.md)
- [OpenTelemetry](cheatsheets/observability.md)
- [DevSecOps](cheatsheets/devsecops.md)
- [SRE](cheatsheets/sre.md)
- [Log aggregation](cheatsheets/logging.md)
- [AWS delivery services](cheatsheets/aws-delivery.md)
- [Grafana](cheatsheets/grafana.md)
- [AWS CloudWatch and CloudTrail](cheatsheets/aws-observability.md)
- [Prometheus](cheatsheets/prometheus.md)
- [GitOps and Argo CD](cheatsheets/gitops.md)
- [Ansible](cheatsheets/ansible.md)
- [AWS RDS and Aurora](cheatsheets/aws-rds.md)
- [AWS ECR, ECS and EKS](cheatsheets/aws-containers.md)
- [Helm](cheatsheets/helm.md)
- [Container internals](cheatsheets/docker-internals.md)
- [AWS Route 53 and CloudFront](cheatsheets/aws-dns-cdn.md)
- [AWS load balancing and Auto Scaling](cheatsheets/aws-load-balancing.md)
- [AWS S3](cheatsheets/aws-s3.md)
- [AWS foundations](cheatsheets/aws-foundations.md)
- [AWS EC2, EBS and AMIs](cheatsheets/aws-ec2.md)
- [AWS VPC](cheatsheets/aws-vpc.md)
- [AWS IAM](cheatsheets/aws-iam.md)
- [GitHub Actions](cheatsheets/github-actions.md)
- [CI/CD](cheatsheets/cicd.md)
- [YAML and JSON](cheatsheets/build-tools-configuration.md)
- [Builds and artifacts](cheatsheets/build-tools.md)
- [DevOps and SDLC](cheatsheets/devops-fundamentals.md)
- [Linux](cheatsheets/linux.md)
- [Bash](cheatsheets/bash.md)
- [Networking](cheatsheets/networking.md)
- [Git](cheatsheets/git.md)
- [Docker](cheatsheets/docker.md)
- [Kubernetes](cheatsheets/kubernetes.md)
- [Jenkins](cheatsheets/jenkins.md)
- [AWS](cheatsheets/aws.md)
- [Terraform](cheatsheets/terraform.md)

## How to read the labels

P0 covers essentials, P1 practical depth and P2 specialised trade-offs. Priorities are editorial judgments. Reported themes and adapted questions link to candidate accounts. All scenarios are original practice cases. The answers are examples of reasoning, never a claim about the reader’s employment.

## Handbook maintenance

[Study order](ROADMAP.md) · [Coverage](research/COVERAGE-MATRIX.md) · [Progress](PROGRESS.md) · [Interview evidence](research/INTERVIEW-EXPERIENCES.md) · [Sources](research/SOURCES.md) · [Research log](research/RESEARCH-LOG.md) · [Technical audit](research/TECHNICAL-AUDIT.md) · [Limits](research/KNOWN-LIMITATIONS.md) · [Contributing](CONTRIBUTING.md) · [Master prompt](MASTER_PROMPT.md) · [Changes](CHANGELOG.md)
