# DevOps interview prep and troubleshooting

[STAR answers](mock-interviews/STAR.md) · [Rapid revision](quick-revision/README.md) · [Incident finder](troubleshooting/INCIDENTS.md) · [Mock interviews](mock-interviews/README.md) · [SadServers](sadservers/README.md)

**Preparing for an interview?** Read [How to answer](SPEAKING.md), then pick a subject. Say the answer before opening the explanation. For a scenario, name the impact, explain what would change your mind and describe how you would verify recovery.

**On call?** Start with [the first five minutes](troubleshooting/README.md). Check your target, permissions and rollback path before acting. The examples use fictional identifiers and include probes that can produce traffic or reveal data.

## Start here

### Linux · 140 questions

- [Concepts](interview-questions/linux-concepts.md) · [Basic 30](interview-questions/linux-concepts.md#basic) · [Intermediate 30](interview-questions/linux-concepts.md#intermediate) · [Advanced 25](interview-questions/linux-concepts.md#advanced)
- [Scenarios 30](interview-questions/linux-scenarios-and-tricky.md#scenarios) · [Tricky 25](interview-questions/linux-scenarios-and-tricky.md#tricky) · [Six labs](interview-questions/linux-scenarios-and-tricky.md#labs)
- [Debugging cheatsheet](cheatsheets/linux.md) · [Rapid revision](interview-questions/linux-concepts.md#quick-revision) · [Expansion queue](PROGRESS.md#expansion-queue)

### Next subjects

**[Bash](03-bash/README.md)** · [Basic](03-bash/01-basic.md) · [Intermediate](03-bash/02-intermediate.md) · [Advanced](03-bash/03-advanced.md) · [Scenarios](03-bash/04-scenario-based.md) · [Tricky](03-bash/05-tricky-questions.md) · [Debug](03-bash/06-debugging-cheatsheet.md)

**[Networking](04-networking/README.md)** · [Basic](04-networking/01-basic.md) · [Intermediate](04-networking/02-intermediate.md) · [Advanced](04-networking/03-advanced.md) · [Scenarios](04-networking/04-scenario-based.md) · [Tricky](04-networking/05-tricky-questions.md) · [Debug](04-networking/06-debugging-cheatsheet.md)

**[Git](05-git/README.md)** · [Basic](05-git/01-basic.md) · [Intermediate](05-git/02-intermediate.md) · [Advanced](05-git/03-advanced.md) · [Scenarios](05-git/04-scenario-based.md) · [Tricky](05-git/05-tricky-questions.md) · [Debug](05-git/06-debugging-cheatsheet.md)

## Delivery and cloud

- [DevOps and SDLC](01-devops-fundamentals/README.md) · [Maven and artifacts](06-build-tools/README.md) · [YAML and JSON](06-build-tools/configuration/README.md)
- [CI/CD](07-cicd/README.md) · [Jenkins](08-jenkins/README.md) · [GitHub Actions](09-github-actions/README.md)
- [Docker](10-docker/README.md) · [Internals](10-docker/internals/README.md) · [Kubernetes](11-kubernetes/README.md) · [Helm](12-helm/README.md)
- [AWS · 11 service rounds](13-aws/README.md) · [Terraform](14-terraform/README.md) · [Ansible](15-ansible/README.md) · [Argo CD](16-gitops/README.md)

## Operations and design

- [Prometheus and Grafana](17-monitoring/README.md) · [Logging](18-logging/README.md) · [OpenTelemetry](19-observability/README.md)
- [DevSecOps](20-devsecops/README.md) · [Secrets and certificates](20-devsecops/secrets/README.md)
- [SRE](21-sre/README.md) · [Incidents and RCA](21-sre/incidents/README.md) · [Recovery](21-sre/recovery/README.md) · [Availability](21-sre/availability/README.md)
- [Databases](22-databases/README.md) · [Nginx](23-nginx/README.md) · [FinOps](cloud-cost/README.md) · [Python](24-python/README.md)
- [System design](25-system-design/README.md) · [Deployments](25-system-design/deployments/README.md) · [Platforms](26-platform-engineering/README.md)

## Production cheatsheets

- [Linux](cheatsheets/linux.md)
- [Bash](03-bash/06-debugging-cheatsheet.md)
- [Networking](04-networking/06-debugging-cheatsheet.md)
- [Git](05-git/06-debugging-cheatsheet.md)
- [Docker](10-docker/06-debugging-cheatsheet.md)
- [Kubernetes](11-kubernetes/06-debugging-cheatsheet.md)
- [Jenkins](08-jenkins/06-debugging-cheatsheet.md)
- [AWS](13-aws/06-debugging-cheatsheet.md)
- [Terraform](14-terraform/06-debugging-cheatsheet.md)

## How to read the labels

P0 covers essentials, P1 practical depth and P2 specialised trade-offs. Priorities are editorial judgments. Reported themes and adapted questions link to candidate accounts. All scenarios are original practice cases. The answers are examples of reasoning, never a claim about the reader’s employment.

## Handbook maintenance

[Study order](ROADMAP.md) · [Coverage](research/COVERAGE-MATRIX.md) · [Progress](PROGRESS.md) · [Interview evidence](research/INTERVIEW-EXPERIENCES.md) · [Sources](research/SOURCES.md) · [Research log](research/RESEARCH-LOG.md) · [Technical audit](audits/TECHNICAL-AUDIT.md) · [Limits](audits/KNOWN-LIMITATIONS.md) · [Contributing](CONTRIBUTING.md) · [Master prompt](MASTER_PROMPT.md) · [Changes](CHANGELOG.md)
