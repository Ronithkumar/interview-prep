# Lab safety and prerequisites

[Home](../README.md) · [Start here](START-HERE.md) · [Practice guide](PRACTICE.md) · [Risk labels](../cheatsheets/README.md#risk-labels)

The handbook has tabletop exercises, offline fixtures and exercises for real tools. A passing fixture tests one model or sample input; it does not prove a live deployment or vendor service works. Every lab should have a known target, permission, expected result and cleanup plan.

## Pick the lowest-risk environment

- Start on paper or with a temporary directory and synthetic files. The repository's checker runs locally with `python3 tools/check_docs.py`; it validates Markdown and links, not live commands.
- Use a throwaway Linux VM for permissions, disks, service managers and network experiments. Never exhaust the disk or memory of your daily workstation.
- Use a dedicated container engine and cluster for workloads. Check your Docker context and Kubernetes current context and namespace before even a read. A bound port, mounted path or privileged container can affect the host. Avoid unnecessary daemon access and privileged workloads. See [Docker learning path](https://docs.docker.com/learn/paths/get-started-with-docker-containers/) and [local minikube prerequisites](https://minikube.sigs.k8s.io/docs/start/).
- Start a dedicated local Jenkins controller or test workflow with synthetic secrets and minimal permissions. Do not trigger a workplace deployment or attach a personal token to a public pipeline.
- Use local Terraform providers or disposable resources first. Read the plan. Never assume an apply or destroy is safe because a tutorial used it. State files and plan output can contain sensitive values.

## Read the command before running it

1. Check the account, context, region, working directory and target.
2. Understand placeholders such as `APPROVED_HOST` or sample resource IDs; they are not real endpoints.
3. Identify whether a command only reads, makes requests, modifies state or removes data. Read-only operations can still expose confidential data or consume resources.
4. Choose the least privilege needed. Capture the previous state and a rollback trigger before a disruptive exercise.
5. Stop if output differs unexpectedly. Do not paste whole command sequences into production, particularly those involving elevated privileges, deletion, restarts, IAM, disk changes, state manipulation or database recovery.

## AWS training: control cost and access

You can study AWS concepts without an account. For live practice, use an approved isolated account. Enable MFA, prefer temporary credentials and use a limited role following [AWS IAM best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html).

- Check current [AWS Budgets guidance](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html) and configure your own cost alerts before provisioning. Billing and alert data may lag; a budget alert is not a universal hard spending cap. See [budget best practices](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-best-practices.html).
- Estimate the current price in your region and confirm any free-tier eligibility. Leave expensive managed services (NAT gateways, load balancers, EKS, RDS, large storage, inter-region transfer) as tabletop until you have a cost limit and cleanup plan.
- Tag resources with a lab/owner identifier and end time where supported. Keep a list of resources and dependencies. Use a limited test region and do not grant broad account-wide privileges.
- After the exercise, remove only your own confirmed disposable resources in dependency order. Verify volumes, snapshots, public IPs, load balancers, NAT gateways, endpoints, databases, hosted zones, logs and other billable remnants. Review billing again later. Never delete a shared resource to reduce a lab bill.
- Never commit credentials, kubeconfig, Terraform state/plan files, secret manifests, keys, private logs or employer data. Use scrubbed sample evidence.

## Evidence and completion

Record the environment and tool version, target, expected state, actual observation, hypothesis, recovery check and remaining resources. Record whether it was a **tabletop**, **local fixture**, **isolated tool exercise** or **live training account exercise**. Mark skipped checks clearly. Do not claim a simulated result proves real production behavior.

If you cannot safely complete a lab, stop and describe what evidence would prove the answer. That is a useful interview response too.
