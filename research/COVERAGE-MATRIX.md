# Coverage matrix

[Home](../README.md) · [Progress](../PROGRESS.md) · [Evidence](INTERVIEW-EXPERIENCES.md)

**Expanded** chapters cover all three difficulty levels, tricky questions, incident cards, P0 revision, labs and references. **Focused** rounds each contain an opening answer, two deeper follow-ups, an incident, a misconception and a debugging check. Focused rounds need further case variety, dedicated labs and subject-level review before they reach expanded depth.

[Core](#core) · [Delivery](#delivery) · [AWS](#aws) · [Infrastructure](#infrastructure) · [Operations](#operations)

## Core

### 1. [DevOps and SDLC](../01-devops-fundamentals/README.md)

Focused round · [Opening question](../01-devops-fundamentals/README.md#basic) · [Incident](../01-devops-fundamentals/README.md#scenario)

Releases are faster but more incidents occur. What would you do?

### 2. [Linux](../interview-questions/linux-concepts.md)

Expanded · **140 primary questions** including 30 scenarios. Two interview files and [one debugging cheatsheet](../cheatsheets/linux.md). [Six labs](../interview-questions/linux-scenarios-and-tricky.md#labs) · [P0 revision](../interview-questions/linux-concepts.md#quick-revision).

| Study area | Questions |
| --- | --- |
| [Basic](../interview-questions/linux-concepts.md#basic) | 30 |
| [Intermediate](../interview-questions/linux-concepts.md#intermediate) | 30 |
| [Advanced](../interview-questions/linux-concepts.md#advanced) | 25 |
| [Scenarios](../interview-questions/linux-scenarios-and-tricky.md#scenarios) | 30 |
| [Tricky](../interview-questions/linux-scenarios-and-tricky.md#tricky) | 25 |

#### Linux coverage by skill

| Skill | Explain | Investigate |
| --- | --- | --- |
| Processes and signals | [PID 1](../interview-questions/linux-concepts.md#l209) | [Respawns](../interview-questions/linux-scenarios-and-tricky.md#l409) |
| Accounts and access | [ACLs](../interview-questions/linux-concepts.md#l210) | [SSH denial](../interview-questions/linux-scenarios-and-tricky.md#l412) |
| Boot and units | [Ordering](../interview-questions/linux-concepts.md#l222) | [fstab](../interview-questions/linux-scenarios-and-tricky.md#l413) |
| Logs and files | [Rotation](../interview-questions/linux-concepts.md#l217) | [Writer](../interview-questions/linux-scenarios-and-tricky.md#l408) |
| Storage | [LVM and RAID](../interview-questions/linux-concepts.md#l219) | [Read-only](../interview-questions/linux-scenarios-and-tricky.md#l414) |
| CPU | [Quotas](../interview-questions/linux-concepts.md#l314) | [Steal](../interview-questions/linux-scenarios-and-tricky.md#l424) |
| Memory | [PSS](../interview-questions/linux-concepts.md#l310) | [RSS growth](../interview-questions/linux-scenarios-and-tricky.md#l423) |
| cgroups and namespaces | [Hierarchy](../interview-questions/linux-concepts.md#l313) | [Mounts](../interview-questions/linux-scenarios-and-tricky.md#l422) |
| Schedulers | [Timers](../interview-questions/linux-concepts.md#l125) | [Missed jobs](../interview-questions/linux-scenarios-and-tricky.md#l411) |
| Networking on a host | [Listeners](../interview-questions/linux-concepts.md#l130) | [Activation](../interview-questions/linux-scenarios-and-tricky.md#l418) |
| Deployment | [Patching](../interview-questions/linux-concepts.md#l109) | [ELF loader](../interview-questions/linux-scenarios-and-tricky.md#l427) |
| Recovery | [Core files](../interview-questions/linux-concepts.md#l323) | [Reboot](../interview-questions/linux-scenarios-and-tricky.md#l430) |

Remaining Linux validation includes controlled boot and storage recovery, enforcement under real distribution policies and tracing on an isolated full VM. The [audit](../audits/TECHNICAL-AUDIT.md) separates examples from exercised procedures.

### 3. [Bash](../03-bash/README.md)

Expanded · 31 primary questions · 6 incident walkthroughs · [Lab](../03-bash/08-hands-on-labs.md) · [Cheatsheet](../03-bash/06-debugging-cheatsheet.md)

Shell execution, arguments, pipelines, control flow, scheduling and safe failure. Further work includes job control, test frameworks and parser portability.

### 4. [Networking](../04-networking/README.md)

Expanded · 34 primary questions · 7 incident walkthroughs · [Lab](../04-networking/08-hands-on-labs.md) · [Cheatsheet](../04-networking/06-debugging-cheatsheet.md)

Addressing, resolution, routing, TCP, TLS, HTTP, AWS policy and service diagnosis. More depth is needed on BGP, VPNs and captures in controlled labs.

### 5. [Git and GitHub](../05-git/README.md)

Expanded · 32 primary questions · 7 incident walkthroughs · [Lab](../05-git/08-hands-on-labs.md) · [Cheatsheet](../05-git/06-debugging-cheatsheet.md)

Snapshots, refs, integration, conflicts, release recovery and GitHub controls. Further work includes signing policy, large repositories and submodule recovery.

## Delivery

### 6. [Builds and artifacts](../06-build-tools/README.md)

Focused round · [Opening question](../06-build-tools/README.md#basic) · [Incident](../06-build-tools/README.md#scenario)

The build is green but no integration tests ran. What next?

### 7. [YAML and JSON](../06-build-tools/configuration/README.md)

Focused round · [Opening question](../06-build-tools/configuration/README.md#basic) · [Incident](../06-build-tools/configuration/README.md#scenario)

A feature flag changes after a parser upgrade. What do you check?

### 8. [CI/CD](../07-cicd/README.md)

Focused round · [Opening question](../07-cicd/README.md#basic) · [Incident](../07-cicd/README.md#scenario)

Staging passed but production failed. Where do you start?

### 9. [Jenkins](../08-jenkins/README.md)

Focused round · [Opening question](../08-jenkins/README.md#basic) · [Incident](../08-jenkins/README.md#scenario)

Jenkins times out before running Maven. What do you do?

### 10. [GitHub Actions](../09-github-actions/README.md)

Focused round · [Opening question](../09-github-actions/README.md#basic) · [Incident](../09-github-actions/README.md#scenario)

A deployment job is waiting indefinitely. What next?

### 11. [Docker](../10-docker/README.md)

Focused round · [Opening question](../10-docker/README.md#basic) · [Incident](../10-docker/README.md#scenario)

The final image exits but the builder works. What do you check?

### 12. [Container internals](../10-docker/internals/README.md)

Focused round · [Opening question](../10-docker/internals/README.md#basic) · [Incident](../10-docker/internals/README.md#scenario)

Latency spikes every time workers scale. What next?

### 13. [Kubernetes](../11-kubernetes/README.md)

Focused round · [Opening question](../11-kubernetes/README.md#basic) · [Incident](../11-kubernetes/README.md#scenario)

Pods are Running but a Service has no usable endpoints. What do you do?

### 14. [Helm](../12-helm/README.md)

Focused round · [Opening question](../12-helm/README.md#basic) · [Incident](../12-helm/README.md#scenario)

An upgrade times out. Where do you start?

## AWS

### 15. [AWS foundations](../13-aws/foundations/README.md)

Focused round · [Opening question](../13-aws/foundations/README.md#basic) · [Incident](../13-aws/foundations/README.md#scenario)

A resource suddenly looks missing. What next?

### 16. [IAM](../13-aws/iam/README.md)

Focused round · [Opening question](../13-aws/iam/README.md#basic) · [Incident](../13-aws/iam/README.md#scenario)

A Jenkins deployment gets AccessDenied. What next?

### 17. [EC2, EBS and AMIs](../13-aws/ec2/README.md)

Focused round · [Opening question](../13-aws/ec2/README.md#basic) · [Incident](../13-aws/ec2/README.md#scenario)

An instance is unreachable after a kernel update. What next?

### 18. [VPC](../13-aws/vpc/README.md)

Focused round · [Opening question](../13-aws/vpc/README.md#basic) · [Incident](../13-aws/vpc/README.md#scenario)

Private builds cannot download dependencies. What next?

### 19. [S3](../13-aws/s3/README.md)

Focused round · [Opening question](../13-aws/s3/README.md#basic) · [Incident](../13-aws/s3/README.md#scenario)

Only one prefix returns 403. What next?

### 20. [Load balancing and Auto Scaling](../13-aws/load-balancing/README.md)

Focused round · [Opening question](../13-aws/load-balancing/README.md#basic) · [Incident](../13-aws/load-balancing/README.md#scenario)

A new rollout leaves no healthy targets. What next?

### 21. [Route 53 and CloudFront](../13-aws/dns-cdn/README.md)

Focused round · [Opening question](../13-aws/dns-cdn/README.md#basic) · [Incident](../13-aws/dns-cdn/README.md#scenario)

A new release serves old JavaScript. What next?

### 22. [RDS](../13-aws/rds/README.md)

Focused round · [Opening question](../13-aws/rds/README.md#basic) · [Incident](../13-aws/rds/README.md#scenario)

Connections time out after a failover. What next?

### 23. [ECR, ECS and EKS](../13-aws/containers/README.md)

Focused round · [Opening question](../13-aws/containers/README.md#basic) · [Incident](../13-aws/containers/README.md#scenario)

An ECS deployment reports CannotPullContainerError. What next?

### 24. [CloudWatch and CloudTrail](../13-aws/observability/README.md)

Focused round · [Opening question](../13-aws/observability/README.md#basic) · [Incident](../13-aws/observability/README.md#scenario)

An outage produced no alarm. What next?

### 25. [AWS delivery services](../13-aws/delivery/README.md)

Focused round · [Opening question](../13-aws/delivery/README.md#basic) · [Incident](../13-aws/delivery/README.md#scenario)

The build succeeds but deployment fails. What next?

## Infrastructure

### 26. [Terraform](../14-terraform/README.md)

Focused round · [Opening question](../14-terraform/README.md#basic) · [Incident](../14-terraform/README.md#scenario)

A deployment stops on a state lock. What next?

### 27. [Ansible](../15-ansible/README.md)

Focused round · [Opening question](../15-ansible/README.md#basic) · [Incident](../15-ansible/README.md#scenario)

A role restarts a service on every run. What next?

### 28. [GitOps and Argo CD](../16-gitops/README.md)

Focused round · [Opening question](../16-gitops/README.md#basic) · [Incident](../16-gitops/README.md#scenario)

A hotfix keeps disappearing. What next?

## Operations

### 29. [Prometheus](../17-monitoring/prometheus/README.md)

Focused round · [Opening question](../17-monitoring/prometheus/README.md#basic) · [Incident](../17-monitoring/prometheus/README.md#scenario)

An alert is firing but nobody was notified. What next?

### 30. [Grafana](../17-monitoring/grafana/README.md)

Focused round · [Opening question](../17-monitoring/grafana/README.md#basic) · [Incident](../17-monitoring/grafana/README.md#scenario)

The graph becomes flat after an edit. What next?

### 31. [Log aggregation](../18-logging/README.md)

Focused round · [Opening question](../18-logging/README.md#basic) · [Incident](../18-logging/README.md#scenario)

Logs vanish after a collector update. What next?

### 32. [OpenTelemetry](../19-observability/README.md)

Focused round · [Opening question](../19-observability/README.md#basic) · [Incident](../19-observability/README.md#scenario)

The Collector runs but traces disappear. What next?

### 33. [DevSecOps](../20-devsecops/README.md)

Focused round · [Opening question](../20-devsecops/README.md#basic) · [Incident](../20-devsecops/README.md#scenario)

A dependency gate blocks an urgent fix. What next?

### 34. [Secrets and certificates](../20-devsecops/secrets/README.md)

Focused round · [Opening question](../20-devsecops/secrets/README.md#basic) · [Incident](../20-devsecops/secrets/README.md#scenario)

A renewal succeeds but clients report expiry. What next?

### 35. [SRE](../21-sre/README.md)

Focused round · [Opening question](../21-sre/README.md#basic) · [Incident](../21-sre/README.md#scenario)

The service meets availability but users complain. What next?

### 36. [Incident management and RCA](../21-sre/incidents/README.md)

Focused round · [Opening question](../21-sre/incidents/README.md#basic) · [Incident](../21-sre/incidents/README.md#scenario)

Several engineers want to change production at once. What do you do?

### 37. [Backups and disaster recovery](../21-sre/recovery/README.md)

Focused round · [Opening question](../21-sre/recovery/README.md#basic) · [Incident](../21-sre/recovery/README.md#scenario)

The backup succeeded but a restore fails. What next?

### 38. [Availability and scalability](../21-sre/availability/README.md)

Focused round · [Opening question](../21-sre/availability/README.md#basic) · [Incident](../21-sre/availability/README.md#scenario)

Traffic spikes while scaling is delayed. What next?

### 39. [Databases](../22-databases/README.md)

Focused round · [Opening question](../22-databases/README.md#basic) · [Incident](../22-databases/README.md#scenario)

Requests time out waiting for a connection. What next?

### 40. [Nginx and reverse proxies](../23-nginx/README.md)

Focused round · [Opening question](../23-nginx/README.md#basic) · [Incident](../23-nginx/README.md#scenario)

Nginx starts returning 504. What next?

### 41. [FinOps](../cloud-cost/README.md)

Focused round · [Opening question](../cloud-cost/README.md#basic) · [Incident](../cloud-cost/README.md#scenario)

Data transfer cost doubles after a release. What next?

### 42. [Python automation](../24-python/README.md)

Focused round · [Opening question](../24-python/README.md#basic) · [Incident](../24-python/README.md#scenario)

A helper command hangs in CI. What next?

### 43. [System design](../25-system-design/README.md)

Focused round · [Opening question](../25-system-design/README.md#basic) · [Incident](../25-system-design/README.md#scenario)

Backlog grows while worker CPU stays low. What next?

### 44. [Deployment strategies](../25-system-design/deployments/README.md)

Focused round · [Opening question](../25-system-design/deployments/README.md#basic) · [Incident](../25-system-design/deployments/README.md#scenario)

A canary doubles failures only for one route. What next?

### 45. [Platform engineering](../26-platform-engineering/README.md)

Focused round · [Opening question](../26-platform-engineering/README.md#basic) · [Incident](../26-platform-engineering/README.md#scenario)

A template update breaks new services. What next?
