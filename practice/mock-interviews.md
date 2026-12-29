# Mock interview rounds

[Home](../README.md) · [Four STAR answers](star.md) · [Speaking guide](../SPEAKING.md)

Allow 45 seconds for the opening, 90 seconds per incident and 30 seconds for the changed fact. Ask one clarifying question before each scenario. All situations are practice cases.

## Score each round out of ten

Give 0 for missing or wrong, 1 for partial and 2 for clear and correct on each dimension.

1. Direct answer and correct mechanism.
2. Scope and plausible competing explanations.
3. A specific observation and what it means.
4. Controlled action, risk and rollback.
5. Verification, changed assumption and prevention.

Aim for 8 or more on two attempts with different follow-ups. This is a practice target. Repeat any answer that risks data loss, exposes secrets or claims an invented result.

- [Linux and Bash](#round-1)
- [Networking](#round-2)
- [Git and release safety](#round-3)
- [AWS](#round-4)
- [Docker](#round-5)
- [Kubernetes](#round-6)
- [Jenkins and CI/CD](#round-7)
- [Terraform](#round-8)
- [Production triage](#round-9)
- [System design](#round-10)
- [Security](#round-11)
- [Mixed final round](#round-12)

## Round 1

**Linux and Bash**

1. Load climbs while CPU stays low.
2. Logs were removed and writes still fail.
3. The recovery script works only in your shell.

**Change one fact** — What if df -i shows zero free inodes?

<details><summary>Interviewer key and answer links</summary>

Explain runnable versus blocked demand, match the deleted descriptor to the affected mount and compare the scheduler identity.

**Follow-up** — Prioritize the producer of small files. A log-reopen procedure helps only if an unlinked file actually releases the constrained resource.

[Opening answer](../interview-questions/linux-concepts.md#l201) · [Investigation](../interview-questions/linux-scenarios-and-tricky.md#l403) · [Recovery](../interview-questions/bash-scenarios-and-tricky.md#b401)

</details>

## Round 2

**Networking**

1. Trace a fresh HTTPS request.
2. A name fails but the address appears to work.
3. One TLS listener serves an expired certificate.

**Change one fact** — What if only IPv6 clients fail?

<details><summary>Interviewer key and answer links</summary>

Preserve the URL identity, validate the resolver path and inspect the chain at the affected endpoint.

**Follow-up** — Compare AAAA, IPv6 routes, listeners and policy before blaming the certificate issuer.

[Opening answer](../interview-questions/networking-concepts.md#n101) · [Investigation](../interview-questions/networking-scenarios-and-tricky.md#n402) · [Recovery](../interview-questions/networking-scenarios-and-tricky.md#n404)

</details>

## Round 3

**Git and release safety**

1. Choose merge or rebase for a shared release.
2. Resolve a configuration conflict.
3. The release is already affecting customers.

**Change one fact** — What if a schema migration already ran?

<details><summary>Interviewer key and answer links</summary>

Explain ancestry, preserve unrelated edits, identify the deployed digest and distinguish code recovery from data recovery.

**Follow-up** — Verify backward compatibility and isolate risky writes. Use a coordinated forward fix if the previous binary cannot operate safely.

[Opening answer](../interview-questions/git-concepts.md#g201) · [Investigation](../interview-questions/git-scenarios-and-tricky.md#g401) · [Recovery](../interview-questions/git-scenarios-and-tricky.md#g404)

</details>

## Round 4

**AWS**

1. Explain the caller and trust relationship.
2. Only one subnet cannot reach a dependency.
3. New targets repeatedly disappear.

**Change one fact** — What if the target returns 301?

<details><summary>Interviewer key and answer links</summary>

Trace effective identity, both route directions, target-health reasons and scaling activity.

**Follow-up** — Check the health path, host, protocol and matcher. Do not blindly widen success criteria to hide redirects.

[Opening answer](../interview-questions/aws-iam.md) · [Investigation](../interview-questions/aws-vpc.md#scenario) · [Recovery](../interview-questions/aws-load-balancing.md#scenario)

</details>

## Round 5

**Docker**

1. Explain a multistage build.
2. The runtime image exits on startup.
3. A mounted path looks empty.

**Change one fact** — What if the old volume contains recent writes?

<details><summary>Interviewer key and answer links</summary>

Compare the final stage with runtime expectations and distinguish missing files from obscured image content.

**Follow-up** — Preserve both datasets and reconcile with the owner before reconnecting a writer.

[Opening answer](../interview-questions/docker.md) · [Investigation](../cheatsheets/docker.md#exits) · [Recovery](../cheatsheets/docker.md#data)

</details>

## Round 6

**Kubernetes**

1. Explain the path from Deployment to Service.
2. Several replicas remain Pending.
3. Other replicas are Running but traffic fails.

**Change one fact** — What if the endpoint works directly?

<details><summary>Interviewer key and answer links</summary>

Use scheduling conditions, actual placement, Pod readiness, EndpointSlices, port mapping and request evidence.

**Follow-up** — Compare Service port, DNS, client namespace, network policy and forwarding path. A direct endpoint check bypasses several layers.

[Opening answer](../interview-questions/kubernetes.md) · [Investigation](../cheatsheets/kubernetes.md#pending) · [Recovery](../cheatsheets/kubernetes.md#service-path)

</details>

## Round 7

**Jenkins and CI/CD**

1. Walk through a controlled pipeline.
2. The job waits before checkout.
3. A failed test still produces a release.

**Change one fact** — What if a retry would repeat a migration?

<details><summary>Interviewer key and answer links</summary>

Separate provisioning time from execution time and demonstrate a failed test cannot promote.

**Follow-up** — Check the durable migration state, stop automatic retries and continue only with a safe recovery procedure.

[Opening answer](../interview-questions/jenkins.md) · [Investigation](../cheatsheets/jenkins.md#queue) · [Recovery](../interview-questions/bash-scenarios-and-tricky.md#b402)

</details>

## Round 8

**Terraform**

1. Explain the relationship between state and real resources.
2. Another job holds the lock.
3. A plan proposes replacing a database.

**Change one fact** — What if the job crashed after creating a resource?

<details><summary>Interviewer key and answer links</summary>

Confirm workspace and owner, separate drift from an address change and protect state and data independently.

**Follow-up** — Inspect actual identifiers and recorded state. Reconcile under one writer before generating a fresh full plan.

[Opening answer](../interview-questions/terraform.md) · [Investigation](../cheatsheets/terraform.md#lock) · [Recovery](../cheatsheets/terraform.md#drift)

</details>

## Round 9

**Production triage**

1. Explain your first three decisions on call.
2. New sockets fail on one worker.
3. Pool checkout latency increases elsewhere.

**Change one fact** — What if the first mitigation worsens p95?

<details><summary>Interviewer key and answer links</summary>

Scope the impact, compare per-process capacity and downstream wait evidence and choose a reversible intervention.

**Follow-up** — Stop or reverse it at the agreed threshold, record the result and reassess the next bottleneck.

[Opening answer](../interview-questions/sre-incidents.md) · [Investigation](../interview-questions/linux-scenarios-and-tricky.md#l407) · [Recovery](../interview-questions/databases.md#scenario)

</details>

## Round 10

**System design**

1. Design an order-processing workflow.
2. Healthy capacity falls as traffic grows.
3. The recovery drill misses its objective.

**Change one fact** — What if the consumer committed before losing the acknowledgement?

<details><summary>Interviewer key and answer links</summary>

State consistency and throughput assumptions, bound retries and size recovery from measured restoration time.

**Follow-up** — Reconcile by a durable operation key. A retry must avoid a second business effect.

[Opening answer](../interview-questions/system-design.md) · [Investigation](../interview-questions/sre-availability.md#scenario) · [Recovery](../interview-questions/sre-recovery.md#scenario)

</details>

## Round 11

**Security**

1. Describe a release security gate.
2. A token reached repository history.
3. Clients still see an expired certificate.

**Change one fact** — What would you never roll back to?

<details><summary>Interviewer key and answer links</summary>

Contain exposed credentials, preserve restricted evidence and verify the identity actually served to clients.

**Follow-up** — A revoked or compromised credential. Use a fresh authorized replacement.

[Opening answer](../interview-questions/devsecops.md) · [Investigation](../interview-questions/git-scenarios-and-tricky.md#g405) · [Recovery](../interview-questions/devsecops-secrets.md#scenario)

</details>

## Round 12

**Mixed final round**

1. Prove which revision was built.
2. A new replica starts crashing.
3. Decide whether to stop the canary.

**Change one fact** — What if the canary seems healthy overall?

<details><summary>Interviewer key and answer links</summary>

Connect source, artifact, runtime evidence and customer outcomes. Define the abort threshold and a compatible recovery path.

**Follow-up** — Compare affected routes and cohorts with a matched control. An aggregate can conceal a critical failure.

[Opening answer](../interview-questions/git-scenarios-and-tricky.md#g407) · [Investigation](../cheatsheets/kubernetes.md#crashloopbackoff) · [Recovery](../interview-questions/system-design-deployments.md#scenario)

</details>
