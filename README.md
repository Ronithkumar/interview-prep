# DevOps interview prep and troubleshooting

[STAR answers](practice/star.md) · [Rapid revision](practice/quick-revision.md) · [Incident finder](cheatsheets/INCIDENTS.md) · [Mock interviews](practice/mock-interviews.md) · [SadServers](practice/sadservers.md)

**Preparing for an interview?** Read [How to answer](SPEAKING.md), then pick a subject. Say the answer before opening the explanation. For a scenario, name the impact, explain what would change your mind and describe how you would verify recovery.

**On call?** Start with [the first five minutes](cheatsheets/README.md). Check your target, permissions and rollback path before acting. The examples use fictional identifiers and include probes that can produce traffic or reveal data.

## Browse on mobile

[Question index](interview-questions/README.md) · [All debugging guides](cheatsheets/README.md) · [Practice](practice/quick-revision.md) · [Coverage and gaps](research/COVERAGE-MATRIX.md)

## Start here

### Linux · 140 questions

- [Concepts](interview-questions/linux-concepts.md) · [Basic 30](interview-questions/linux-concepts.md#basic) · [Intermediate 30](interview-questions/linux-concepts.md#intermediate) · [Advanced 25](interview-questions/linux-concepts.md#advanced)
- [Scenarios 30](interview-questions/linux-scenarios-and-tricky.md#scenarios) · [Tricky 25](interview-questions/linux-scenarios-and-tricky.md#tricky) · [Six labs](interview-questions/linux-scenarios-and-tricky.md#labs)
- [Debugging cheatsheet](cheatsheets/linux.md) · [Rapid revision](interview-questions/linux-concepts.md#quick-revision) · [Expansion queue](PROGRESS.md#expansion-queue)

### Bash · 145 questions

- [Concepts](interview-questions/bash-concepts.md) · [Basic 30](interview-questions/bash-concepts.md#basic) · [Intermediate 30](interview-questions/bash-concepts.md#intermediate) · [Advanced 25](interview-questions/bash-concepts.md#advanced)
- [Scenarios 30](interview-questions/bash-scenarios-and-tricky.md#scenarios) · [Tricky 30](interview-questions/bash-scenarios-and-tricky.md#tricky) · [Eight labs](interview-questions/bash-scenarios-and-tricky.md#labs)
- [Debugging cheatsheet](cheatsheets/bash.md) · [Rapid revision](interview-questions/bash-concepts.md#quick-revision) · [Predict output](interview-questions/bash-scenarios-and-tricky.md#b506)

### Networking · 165 questions

- [Concepts](interview-questions/networking-concepts.md) · [Basic 35](interview-questions/networking-concepts.md#basic) · [Intermediate 35](interview-questions/networking-concepts.md#intermediate) · [Advanced 30](interview-questions/networking-concepts.md#advanced)
- [Scenarios 35](interview-questions/networking-scenarios-and-tricky.md#scenarios) · [Tricky 30](interview-questions/networking-scenarios-and-tricky.md#tricky) · [Nine labs](interview-questions/networking-scenarios-and-tricky.md#labs)
- [Debugging cheatsheet](cheatsheets/networking.md) · [Rapid revision](interview-questions/networking-concepts.md#quick-revision) · [Trace a request](cheatsheets/networking.md#first-five-minutes)

### Next subject

**[Git](interview-questions/git-concepts.md)** · [Basic](interview-questions/git-concepts.md#basic) · [Intermediate](interview-questions/git-concepts.md#intermediate) · [Advanced](interview-questions/git-concepts.md#advanced) · [Scenarios](interview-questions/git-scenarios-and-tricky.md#scenarios) · [Tricky](interview-questions/git-scenarios-and-tricky.md#tricky) · [Debug](cheatsheets/git.md)

## Delivery and cloud

- [DevOps and SDLC](interview-questions/devops-fundamentals.md) · [Maven and artifacts](interview-questions/build-tools.md) · [YAML and JSON](interview-questions/build-tools-configuration.md)
- [CI/CD](interview-questions/cicd.md) · [Jenkins](interview-questions/jenkins.md) · [GitHub Actions](interview-questions/github-actions.md)
- [Docker](interview-questions/docker.md) · [Internals](interview-questions/docker-internals.md) · [Kubernetes](interview-questions/kubernetes.md) · [Helm](interview-questions/helm.md)
- [AWS · 11 service rounds](interview-questions/aws.md) · [Terraform](interview-questions/terraform.md) · [Ansible](interview-questions/ansible.md) · [Argo CD](interview-questions/gitops.md)

## Operations and design

- [Prometheus and Grafana](interview-questions/monitoring.md) · [Logging](interview-questions/logging.md) · [OpenTelemetry](interview-questions/observability.md)
- [DevSecOps](interview-questions/devsecops.md) · [Secrets and certificates](interview-questions/devsecops-secrets.md)
- [SRE](interview-questions/sre.md) · [Incidents and RCA](interview-questions/sre-incidents.md) · [Recovery](interview-questions/sre-recovery.md) · [Availability](interview-questions/sre-availability.md)
- [Databases](interview-questions/databases.md) · [Nginx](interview-questions/nginx.md) · [FinOps](interview-questions/cloud-cost.md) · [Python](interview-questions/python.md)
- [System design](interview-questions/system-design.md) · [Deployments](interview-questions/system-design-deployments.md) · [Platforms](interview-questions/platform-engineering.md)

## Production cheatsheets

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
