# DevOps glossary: terms you will actually hear

[Home](../README.md) · [Start here](START-HERE.md)

Use this page when a term interrupts your reading. For full explanations, trade-offs and questions, follow the chapter link.

## Delivery

- **CI (continuous integration):** integrate small changes frequently and validate them automatically. [CI/CD](../interview-questions/cicd.md)
- **Continuous delivery:** keep verified changes deployable with release decisions controlled by the team. Continuous deployment goes further and automatically releases passing changes.
- **Artifact:** a versioned output of a build, such as a package or container image. [Build tools](../interview-questions/build-tools.md)
- **Idempotency:** repeating an operation should leave the intended result unchanged once achieved. [Ansible](../interview-questions/ansible.md)
- **Rollback:** return to a previously verified release or configuration where safe; state/schema compatibility matters. [Deployment strategies](../interview-questions/system-design-deployments.md)
- **Canary:** expose a small portion of traffic or users to a new release and compare evidence before expanding.

## Linux and networking

- **PID:** process identifier; a name alone cannot establish ownership or health. [Linux](../interview-questions/linux-concepts.md)
- **Exit status:** numeric result of a command or process; zero usually means success by convention. [Bash](../interview-questions/bash-concepts.md)
- **DNS:** maps names to resource records, not only IP addresses. [Networking](../interview-questions/networking-concepts.md)
- **TCP:** reliable ordered byte-stream transport; connection success does not prove application health.
- **TLS:** protects communications against eavesdropping and tampering when trust and protocol checks succeed.
- **CIDR:** notation for an IP prefix, such as `10.0.1.0/24`; the prefix length determines the network range.

## Containers and cloud

- **Image:** packaged filesystem layers and metadata used to create containers. [Docker](../interview-questions/docker.md)
- **Pod:** Kubernetes scheduling unit; contains one or more cooperating containers. [Kubernetes](../interview-questions/kubernetes.md)
- **Desired state:** declared target that a controller or automation tool attempts to reconcile.
- **Service:** stable way to expose a set of Kubernetes endpoints to clients.
- **IAM:** identity and access management; who can do what and under which conditions. [AWS IAM](../interview-questions/aws-iam.md)
- **VPC:** logically isolated cloud network where routing and network controls determine connectivity. [AWS VPC](../interview-questions/aws-vpc.md)
- **IaC:** infrastructure as code, versioned configuration used to describe and manage infrastructure. [Terraform](../interview-questions/terraform.md)
- **Drift:** actual state diverges from the desired or recorded state. [GitOps](../interview-questions/gitops.md)

## Production operations

- **SLI:** measured indicator of service behavior, such as successful request fraction. [SRE](../interview-questions/sre.md)
- **SLO:** target for an SLI over a defined window; an SLA is a service commitment, often contractual.
- **Error budget:** permitted unreliability relative to an SLO during its window.
- **RTO:** target time to restore service after an interruption. **RPO:** target maximum data-loss window expressed in time. [Recovery](../interview-questions/sre-recovery.md)
- **RCA:** root cause analysis; investigates contributing conditions and prevention, not blame. [Incidents](../interview-questions/sre-incidents.md)
- **Cardinality:** number of distinct label combinations or dimension values; high cardinality may raise monitoring cost and resource consumption. [Prometheus](../interview-questions/prometheus.md)
- **RED:** rate, errors and duration, useful for request-driven service signals. [Observability](../interview-questions/observability.md)
- **MTTR:** ambiguous abbreviation; explicitly state whether it means time to restore, repair or recover and define the measurement boundary.
- **FinOps:** collaboration and accountability for business value and cloud spending. [Cloud cost](../interview-questions/cloud-cost.md)
