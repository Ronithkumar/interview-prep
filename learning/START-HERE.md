# Start here: your first DevOps study session

[Home](../README.md) · [Study order](../ROADMAP.md) · [Lab safety](LAB-SAFETY.md) · [Glossary](GLOSSARY.md)

This handbook is for students, engineers switching into DevOps or cloud, and engineers revising for SRE interviews. It is a study and practice resource, not an exam and not a guarantee of interview coverage. AWS is the cloud provider used here; the foundations transfer to other environments.

## What you need

- **Phone or browser:** enough for the concept pages, flash practice and paper-based incident exercises. No cloud account is required.
- **Computer for local labs:** a terminal, Git, Python 3 and access to a disposable Linux VM or WSL distribution. Start with the official [WSL instructions](https://learn.microsoft.com/en-us/windows/wsl/install) if you use Windows. Linux-specific systemd, networking and cgroup exercises may need a full Linux VM.
- **Optional, install when needed:** Docker, a local Kubernetes environment, kubectl, Helm, Jenkins, Terraform and Ansible. Use the installation instructions for your OS and check supported versions. You do not need them all on day one.
- **Optional cloud:** an isolated personal or employer-approved training account, explicit permission and a budget. Read the [lab safety guide](LAB-SAFETY.md) before creating resources.

## One 45-minute session

1. Pick a topic and answer three Basic questions aloud without reading the answers (10 minutes).
2. Read the examples, explain the mechanism in your own words and attempt an Intermediate follow-up (10 minutes).
3. Open its scenario page. Name the impact, first evidence, likely alternatives, reversible action and recovery check (10 minutes).
4. Do one safe local exercise or interpret sample evidence on paper (10 minutes).
5. Record one gap and one thing you can now explain; revisit the gap tomorrow (5 minutes).

Do not memorize every command. Learn what each probe would confirm or rule out. Use the subject's debugging guide when you forget syntax.

## Choose a study path

### New student or career switcher

Allow extra time for the terminal and networking before starting Kubernetes. Move on when you can explain and demonstrate the checkpoint, not after an arbitrary number of days.

- **Foundation:** [DevOps and SDLC](../interview-questions/devops-fundamentals.md), [Linux](../interview-questions/linux-concepts.md), [Bash](../interview-questions/bash-concepts.md), [Networking](../interview-questions/networking-concepts.md), [Git](../interview-questions/git-concepts.md). Checkpoint: explain a request path and investigate a failed local process.
- **Delivery:** [Builds](../interview-questions/build-tools.md), [YAML/JSON](../interview-questions/build-tools-configuration.md), [CI/CD](../interview-questions/cicd.md), [Jenkins](../interview-questions/jenkins.md), [GitHub Actions](../interview-questions/github-actions.md). Checkpoint: describe the stages from commit to tested artifact.
- **Containers:** [Docker](../interview-questions/docker.md), [Container internals](../interview-questions/docker-internals.md), [Kubernetes](../interview-questions/kubernetes.md), [Helm](../interview-questions/helm.md). Checkpoint: diagnose an unhealthy workload using events and logs.
- **Cloud and infrastructure:** [AWS service index](../interview-questions/aws.md), [Terraform](../interview-questions/terraform.md), [Ansible](../interview-questions/ansible.md), [GitOps](../interview-questions/gitops.md). Checkpoint: trace identity, routing and a safe planned change.
- **Operate:** [Prometheus](../interview-questions/prometheus.md), [SRE](../interview-questions/sre.md), [Incidents and RCA](../interview-questions/sre-incidents.md), [DevSecOps](../interview-questions/devsecops.md). Checkpoint: explain how you detect, mitigate and verify a failed release.

Continue with the other chapters in the [full subject index](../interview-questions/README.md). Treat specialised topics as optional depth until they become relevant to the role.

### Interview in a week

Use [rapid revision](../practice/quick-revision.md) and P0 essentials first. Each day, choose one weak foundation, one delivery/cloud topic and one incident. On the final two days, record a [mock interview](../practice/mock-interviews.md), then repeat only the missed questions and review the job description. Do not promise production work you have not done.

### Already working in operations

Use [find by symptom](../cheatsheets/INCIDENTS.md), [risk labels](../cheatsheets/README.md#risk-labels) and the advanced or scenario questions to rehearse unfamiliar failures. Every actual change requires the organisation's runbooks, permissions and incident policy.

## How to know you're ready for the next topic

- I can explain the concept without jargon or notes.
- I can draw the relevant path (request, artifact, identity or dependency).
- I can choose a probe and explain what different results mean.
- I can name the risk, rollback condition and recovery evidence.
- I can separate a lab example from a real work achievement.

Use a small notebook: topic, answer confidence (0–2), evidence I would check, missed point, date to repeat. Look for better reasoning, not a perfect number of questions.

[How to speak in interviews](../SPEAKING.md) · [Practice and project guide](PRACTICE.md) · [Learning resources](RESOURCES.md)
