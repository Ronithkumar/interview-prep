# Coverage matrix

[Home](../README.md) · [Progress](../PROGRESS.md) · [Evidence](INTERVIEW-EXPERIENCES.md)

**Expanded** chapters cover all three difficulty levels, tricky questions, incident cards, P0 revision, labs and references. Expanded study pages now use a topic guide with difficulty-specific jumps inside each topic; legacy level links land at that guide. **Focused** rounds each contain an opening answer, two deeper follow-ups, an incident, a misconception and a debugging check. Focused rounds need further case variety, dedicated labs and subject-level review before they reach expanded depth.

[Core](#core) · [Delivery](#delivery) · [AWS](#aws) · [Infrastructure](#infrastructure) · [Operations](#operations)

## Core

### 1. [DevOps and SDLC](../interview-questions/devops-fundamentals.md)

Expanded · **52 primary questions** including 11 scenarios. [Operational runbooks](../cheatsheets/devops-fundamentals.md) · [Three labs](../interview-questions/devops-fundamentals-scenarios-and-tricky.md#labs) · [Quick revision](../interview-questions/devops-fundamentals.md#quick-revision).

| Study area | Questions |
| --- | --- |
| Basic | 12 |
| Intermediate | 12 |
| Advanced | 9 |
| Scenarios | 11 |
| Tricky | 8 |

| Skill | Explain | Investigate |
| --- | --- | --- |
| Culture and SDLC | [Lifecycle](../interview-questions/devops-fundamentals.md#dv103) | [Incident ownership](../interview-questions/devops-fundamentals-scenarios-and-tricky.md#dv406) |
| Delivery safeguards | [Safe approval](../interview-questions/devops-fundamentals.md#dv203) | [Blocked emergency fix](../interview-questions/devops-fundamentals-scenarios-and-tricky.md#dv404) |
| Metrics | [Five DORA measures](../interview-questions/devops-fundamentals.md#dv110) | [Rework rises](../interview-questions/devops-fundamentals-scenarios-and-tricky.md#dv410) |
| Flow and feedback | [Value-stream mapping](../interview-questions/devops-fundamentals.md#dv302) | [Slow manual release](../interview-questions/devops-fundamentals-scenarios-and-tricky.md#dv402) |
| Reliability | [Rollback versus forward fix](../interview-questions/devops-fundamentals.md#dv204) | [Database rollback](../interview-questions/devops-fundamentals-scenarios-and-tricky.md#dv411) |
| Operational automation | [Safe recovery](../interview-questions/devops-fundamentals.md#dv307) | [Recurring drift](../interview-questions/devops-fundamentals-scenarios-and-tricky.md#dv405) |

The synthetic metrics exercise validates arithmetic only; real workflow instrumentation, incident drills and organizational outcome measurement remain open. [Audit](TECHNICAL-AUDIT.md#devops-fundamentals-expansion).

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

Remaining Linux validation includes controlled boot and storage recovery, enforcement under real distribution policies and tracing on an isolated full VM. The [audit](TECHNICAL-AUDIT.md) separates examples from exercised procedures.

### 3. [Bash](../interview-questions/bash-concepts.md)

Expanded · **145 primary questions** including 30 scenarios. [Production debugging](../cheatsheets/bash.md) · [Eight labs](../interview-questions/bash-scenarios-and-tricky.md#labs) · [P0 revision](../interview-questions/bash-concepts.md#quick-revision).

| Study area | Questions |
| --- | --- |
| [Basic](../interview-questions/bash-concepts.md#basic) | 30 |
| [Intermediate](../interview-questions/bash-concepts.md#intermediate) | 30 |
| [Advanced](../interview-questions/bash-concepts.md#advanced) | 25 |
| [Scenarios](../interview-questions/bash-scenarios-and-tricky.md#scenarios) | 30 |
| [Tricky](../interview-questions/bash-scenarios-and-tricky.md#tricky) | 30 |

#### Bash coverage by skill

| Skill | Explain | Practise |
| --- | --- | --- |
| Interpreter and startup | [Invocation](../interview-questions/bash-concepts.md#b101) | [Startup output](../interview-questions/bash-scenarios-and-tricky.md#b424) |
| Arguments | [getopts](../interview-questions/bash-concepts.md#b208) | [Argument boundaries](../interview-questions/bash-scenarios-and-tricky.md#b506) |
| Patterns and files | [Globs](../interview-questions/bash-concepts.md#b214) | [Empty input](../interview-questions/bash-scenarios-and-tricky.md#b429) |
| Logging and streams | [Descriptors](../interview-questions/bash-concepts.md#b218) | [A hidden redirect](../interview-questions/bash-scenarios-and-tricky.md#b430) |
| Exit codes | [errexit](../interview-questions/bash-concepts.md#b306) | [Stage vector](../interview-questions/bash-scenarios-and-tricky.md#b512) |
| Text processing | [Large logs](../interview-questions/bash-concepts.md#b304) | [Repeated keys](../interview-questions/bash-scenarios-and-tricky.md#b427) |
| Cleanup | [Trap timing](../interview-questions/bash-concepts.md#b219) | [Wrong path](../interview-questions/bash-scenarios-and-tricky.md#b420) |
| Concurrency | [Worker pool](../interview-questions/bash-concepts.md#b311) | [Child failure](../interview-questions/bash-scenarios-and-tricky.md#b419) |
| Security | [Credentials](../interview-questions/bash-concepts.md#b315) | [Exposed trace](../interview-questions/bash-scenarios-and-tricky.md#b406) |
| CI runners | [Jenkins and Actions](../interview-questions/bash-concepts.md#b316) | [Ignored failure](../interview-questions/bash-scenarios-and-tricky.md#b422) |
| Recovery | [Retries](../interview-questions/bash-concepts.md#b221) | [Duplicate operations](../interview-questions/bash-scenarios-and-tricky.md#b416) |
| Testing | [Fake worker](../interview-questions/bash-concepts.md#b321) | [Gate matrix](../interview-questions/bash-scenarios-and-tricky.md#labs) |

Open validation includes an isolated Jenkins agent, GitHub Actions runner, cron daemon and additional shell versions. [Audit details](TECHNICAL-AUDIT.md#bash-expansion).

### 4. [Networking](../interview-questions/networking-concepts.md)

Expanded · **165 primary questions** including 35 scenarios. [Production debugging](../cheatsheets/networking.md) · [Nine labs](../interview-questions/networking-scenarios-and-tricky.md#labs) · [P0 revision](../interview-questions/networking-concepts.md#quick-revision).

| Study area | Questions |
| --- | --- |
| [Basic](../interview-questions/networking-concepts.md#basic) | 35 |
| [Intermediate](../interview-questions/networking-concepts.md#intermediate) | 35 |
| [Advanced](../interview-questions/networking-concepts.md#advanced) | 30 |
| [Scenarios](../interview-questions/networking-scenarios-and-tricky.md#scenarios) | 35 |
| [Tricky](../interview-questions/networking-scenarios-and-tricky.md#tricky) | 30 |

#### Networking coverage by skill

| Skill | Explain | Practise |
| --- | --- | --- |
| Ethernet and neighbors | [ARP](../interview-questions/networking-concepts.md#n114) | [Prefix mismatch](../interview-questions/networking-scenarios-and-tricky.md#n508) |
| Subnets and capacity | [AWS sizing](../interview-questions/networking-concepts.md#n209) | [Reservations](../interview-questions/networking-scenarios-and-tricky.md#n506) |
| Routing and VPN | [BGP](../interview-questions/networking-concepts.md#n308) | [Return path](../interview-questions/networking-scenarios-and-tricky.md#n431) |
| DNS and caches | [Private zones](../interview-questions/networking-concepts.md#n218) | [Negative cache](../interview-questions/networking-scenarios-and-tricky.md#n414) |
| IPv6 | [Fallback](../interview-questions/networking-concepts.md#n327) | [AAAA rollout](../interview-questions/networking-scenarios-and-tricky.md#n416) |
| TCP | [Flow control](../interview-questions/networking-concepts.md#n223) | [Zero window](../interview-questions/networking-scenarios-and-tricky.md#n433) |
| TLS | [SNI and ALPN](../interview-questions/networking-concepts.md#n322) | [Client trust](../interview-questions/networking-scenarios-and-tricky.md#n425) |
| HTTP and CDN | [Validators](../interview-questions/networking-concepts.md#n228) | [Stale error](../interview-questions/networking-scenarios-and-tricky.md#n421) |
| HTTP/3 and RPC | [QUIC](../interview-questions/networking-concepts.md#n321) | [Deadline](../interview-questions/networking-scenarios-and-tricky.md#n424) |
| AWS VPC | [Peering](../interview-questions/networking-concepts.md#n214) | [RDS timeout](../interview-questions/networking-scenarios-and-tricky.md#n408) |
| Load balancing | [ALB path](../interview-questions/networking-concepts.md#n230) | [Drain race](../interview-questions/networking-scenarios-and-tricky.md#n418) |
| Containers | [Docker bridge](../interview-questions/networking-concepts.md#n233) | [Published port](../interview-questions/networking-scenarios-and-tricky.md#n429) |
| Kubernetes | [Policies](../interview-questions/networking-concepts.md#n329) | [DNS egress](../interview-questions/networking-scenarios-and-tricky.md#n428) |
| Packet evidence | [Capture limits](../interview-questions/networking-concepts.md#n319) | [SYN timeline](../interview-questions/networking-scenarios-and-tricky.md#n434) |

Open validation includes actual cloud and cluster routing, browser enforcement, live BGP and VPN convergence, and packet analysis on a controlled network. [Audit details](TECHNICAL-AUDIT.md#networking-expansion).

### 5. [Git and GitHub](../interview-questions/git-concepts.md)

Expanded · **114 primary questions** including 24 scenarios. [Production debugging](../cheatsheets/git.md) · [Eight labs](../interview-questions/git-scenarios-and-tricky.md#labs) · [Quick revision](../interview-questions/git-concepts.md#quick-revision).

| Study area | Questions |
| --- | --- |
| Basic | 23 |
| Intermediate | 26 |
| Advanced | 20 |
| Scenarios | 24 |
| Tricky | 21 |

| Skill | Explain | Investigate |
| --- | --- | --- |
| Working tree and staging | [Status columns](../interview-questions/git-concepts.md#g110) | [Checkout safety](../interview-questions/git-scenarios-and-tricky.md#g408) |
| Refs and tags | [Refspec](../interview-questions/git-concepts.md#g308) | [Release version](../interview-questions/git-scenarios-and-tricky.md#g413) |
| Integration and history | [Rebase choices](../interview-questions/git-concepts.md#g201) | [PR scope](../interview-questions/git-scenarios-and-tricky.md#g410) |
| GitHub policy | [Merge queue](../interview-questions/git-concepts.md#g310) | [Required checks](../interview-questions/git-scenarios-and-tricky.md#g411) |
| Dependency compatibility | [Submodules](../interview-questions/git-concepts.md#g211) | [Private submodule](../interview-questions/git-scenarios-and-tricky.md#g412) |
| Security and provenance | [Signature verification](../interview-questions/git-concepts.md#g312) | [Blocked push](../interview-questions/git-scenarios-and-tricky.md#g520) |
| Large repositories | [Sparse and partial clones](../interview-questions/git-concepts.md#g313) | [Missing script](../interview-questions/git-scenarios-and-tricky.md#g422) |
| Backup and recovery | [Object retention](../interview-questions/git-concepts.md#g315) | [Integrity failure](../interview-questions/git-scenarios-and-tricky.md#g424) |

Open validation includes a controlled GitHub merge queue, hosted runner, real signature policy and remote secret-scanning test using approved fixtures. [Audit details](TECHNICAL-AUDIT.md#git-expansion).


## Delivery

### 6. [Builds and artifacts](../interview-questions/build-tools.md)

Expanded · **39 primary questions** including nine scenarios. [Operational runbooks](../cheatsheets/build-tools.md) · [Three labs](../interview-questions/build-tools-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 8 |
| Intermediate | 9 |
| Advanced | 7 |
| Scenarios | 9 |
| Tricky | 6 |

| Skill | Explain | Investigate |
| --- | --- | --- |
| Maven lifecycle | [Verify](../interview-questions/build-tools.md#bt101) | [Missing integration tests](../interview-questions/build-tools-scenarios-and-tricky.md#bt401) |
| Dependency graph | [Version conflict](../interview-questions/build-tools.md#bt203) | [Runtime linkage error](../interview-questions/build-tools-scenarios-and-tricky.md#bt403) |
| Artifact integrity | [Provenance](../interview-questions/build-tools.md#bt304) | [Digest mismatch](../interview-questions/build-tools-scenarios-and-tricky.md#bt408) |
| Reproducible builds | [Rebuild and compare](../interview-questions/build-tools.md#bt302) | [Different checksums](../interview-questions/build-tools-scenarios-and-tricky.md#bt404) |
| npm and Gradle | [Strict CI](../interview-questions/build-tools.md#bt209) | [Manifest change](../interview-questions/build-tools-scenarios-and-tricky.md#bt407) |

Python ZIP and npm fixtures exercised locally; Maven and Gradle execution remains open. [Audit](TECHNICAL-AUDIT.md#builds-and-artifacts-expansion).

### 7. [YAML and JSON](../interview-questions/build-tools-configuration.md)

Expanded · **32 primary questions** including seven scenarios. [Operational runbooks](../cheatsheets/build-tools-configuration.md) · [Three labs](../interview-questions/build-tools-configuration-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 6 |
| Intermediate | 8 |
| Advanced | 6 |
| Scenarios | 7 |
| Tricky | 5 |

| Skill | Explain | Investigate |
| --- | --- | --- |
| Scalar resolution | [Parser schemas](../interview-questions/build-tools-configuration.md#yc302) | [Changed flag](../interview-questions/build-tools-configuration-scenarios-and-tricky.md#yc401) |
| Duplicate keys | [Strict parser](../interview-questions/build-tools-configuration.md#yc206) | [Overwritten value](../interview-questions/build-tools-configuration-scenarios-and-tricky.md#yc403) |
| Schema validation | [Validation levels](../interview-questions/build-tools-configuration.md#yc205) | [Wrong target type](../interview-questions/build-tools-configuration-scenarios-and-tricky.md#yc402) |
| Manifest compatibility | [Server dry-run](../interview-questions/build-tools-configuration.md#yc306) | [Unknown target field](../interview-questions/build-tools-configuration-scenarios-and-tricky.md#yc405) |

Local PyYAML and JSON Schema fixtures exercised; no live target API or admission validation. [Audit](TECHNICAL-AUDIT.md#yaml-and-json-expansion).

### 8. [CI/CD](../interview-questions/cicd.md)

Expanded · **49 primary questions** including 12 scenarios. [Operational runbooks](../cheatsheets/cicd.md) · [Four labs](../interview-questions/cicd-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 10 |
| Intermediate | 11 |
| Advanced | 8 |
| Scenarios | 12 |
| Tricky | 8 |

| Skill | Explain | Investigate |
| --- | --- | --- |
| Pipeline design | [End to end](../interview-questions/cicd.md#cd101) | [First failed stage](../interview-questions/cicd-scenarios-and-tricky.md#cd402) |
| Test evidence | [Quality gate](../interview-questions/cicd.md#cd110) | [Flaky tests](../interview-questions/cicd-scenarios-and-tricky.md#cd409) |
| Identity | [Federation](../interview-questions/cicd.md#cd204) | [Authentication failure](../interview-questions/cicd-scenarios-and-tricky.md#cd406) |
| Progressive release | [Canary criteria](../interview-questions/cicd.md#cd302) | [Candidate errors](../interview-questions/cicd-scenarios-and-tricky.md#cd404) |
| Artifact integrity | [Provenance](../interview-questions/cicd.md#cd304) | [Digest discrepancy](../interview-questions/cicd-scenarios-and-tricky.md#cd410) |
| Concurrency | [Stale promotion](../interview-questions/cicd.md#cd301) | [Older deployment](../interview-questions/cicd-scenarios-and-tricky.md#cd403) |

Synthetic release gates and canary classification exercised; real CI/CD controller behavior and failure tabletop remain unverified. [Audit](TECHNICAL-AUDIT.md#cicd-expansion).

### 9. [Jenkins](../interview-questions/jenkins.md)

Expanded · **93 primary questions** including 22 scenarios. [Operational runbooks](../cheatsheets/jenkins.md) · [3 labs](../interview-questions/jenkins-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 21 |
| Intermediate | 19 |
| Advanced | 12 |
| Scenarios | 22 |
| Tricky | 19 |

| Learning topic | Entry question |
| --- | --- |
| Jenkins fundamentals, orchestration and jobs | [Study](../interview-questions/jenkins.md#jk101) |
| Pipeline syntax, stages and safe control flow | [Study](../interview-questions/jenkins.md#jk108) |
| Source control, triggers and branch trust | [Study](../interview-questions/jenkins.md#jk113) |
| Builds, tests, artifacts and deployment | [Study](../interview-questions/jenkins.md#jk116) |
| Credentials, controller security and operations | [Study](../interview-questions/jenkins.md#jk120) |

[Technical audit](TECHNICAL-AUDIT.md#jenkins-expansion).

### 10. [GitHub Actions](../interview-questions/github-actions.md)

Expanded · **42 primary questions** including 10 scenarios. [Operational runbooks](../cheatsheets/github-actions.md) · [3 labs](../interview-questions/github-actions-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 8 |
| Intermediate | 10 |
| Advanced | 7 |
| Scenarios | 10 |
| Tricky | 7 |

| Learning topic | Entry question |
| --- | --- |
| Workflow structure and execution | [Study](../interview-questions/github-actions.md#ga101) |
| Reusable automation and data flow | [Study](../interview-questions/github-actions.md#ga201) |
| Security, privileged events and publishing | [Study](../interview-questions/github-actions.md#ga210) |

[Technical audit](TECHNICAL-AUDIT.md#github-actions-expansion).

### 11. [Docker](../interview-questions/docker.md)

Expanded · **92 primary questions** including 20 scenarios. [Operational runbooks](../cheatsheets/docker.md) · [3 labs](../interview-questions/docker-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 25 |
| Intermediate | 19 |
| Advanced | 9 |
| Scenarios | 20 |
| Tricky | 19 |

| Learning topic | Entry question |
| --- | --- |
| Container fundamentals, lifecycle and isolation | [Study](../interview-questions/docker.md#dk101) |
| Images, layers, registries and artifact identity | [Study](../interview-questions/docker.md#dk106) |
| Dockerfiles, builds and release artifacts | [Study](../interview-questions/docker.md#dk109) |
| Network models, discovery and publishing | [Study](../interview-questions/docker.md#dk115) |
| Storage, mounts and recovery | [Study](../interview-questions/docker.md#dk118) |
| Compose and runtime configuration | [Study](../interview-questions/docker.md#dk121) |
| Runtime health, lifecycle and operations | [Study](../interview-questions/docker.md#dk123) |
| Security and trust boundary | [Study](../interview-questions/docker.md#dk125) |

[Technical audit](TECHNICAL-AUDIT.md#docker-expansion).

### 12. [Container internals](../interview-questions/docker-internals.md)

Expanded · **37 primary questions** including 8 scenarios. [Operational runbooks](../cheatsheets/docker-internals.md) · [2 labs](../interview-questions/docker-internals-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 8 |
| Intermediate | 10 |
| Advanced | 5 |
| Scenarios | 8 |
| Tricky | 6 |

| Learning topic | Entry question |
| --- | --- |
| Namespaces and runtime isolation | [Study](../interview-questions/docker-internals.md#di101) |
| Cgroups and resource control | [Study](../interview-questions/docker-internals.md#di103) |
| Pressure and storage internals | [Study](../interview-questions/docker-internals.md#di208) |

[Technical audit](TECHNICAL-AUDIT.md#container-internals-expansion).

### 13. [Kubernetes](../interview-questions/kubernetes.md)

Expanded · **101 primary questions** including 23 scenarios. [Operational runbooks](../cheatsheets/kubernetes.md) · [3 labs](../interview-questions/kubernetes-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 12 |
| Intermediate | 31 |
| Advanced | 14 |
| Scenarios | 23 |
| Tricky | 21 |

| Learning topic | Entry question |
| --- | --- |
| Cluster architecture and API foundations | [Study](../interview-questions/kubernetes.md#kb102) |
| Workloads, health and release lifecycle | [Study](../interview-questions/kubernetes.md#kb101) |
| Resource management, placement and scaling | [Study](../interview-questions/kubernetes.md#kb209) |
| Service discovery, routing and network boundaries | [Study](../interview-questions/kubernetes.md#kb215) |
| Configuration, secrets and persistent storage | [Study](../interview-questions/kubernetes.md#kb222) |
| Authorization, policy and isolation | [Study](../interview-questions/kubernetes.md#kb225) |

[Technical audit](TECHNICAL-AUDIT.md#kubernetes-expansion).

### 14. [Helm](../interview-questions/helm.md)

Expanded · **65 primary questions** including 13 scenarios. [Operational runbooks](../cheatsheets/helm.md) · [1 lab](../interview-questions/helm-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 15 |
| Intermediate | 15 |
| Advanced | 8 |
| Scenarios | 13 |
| Tricky | 14 |

| Learning topic | Entry question |
| --- | --- |
| Chart, release and Kubernetes foundations | [Study](../interview-questions/helm.md#hm101) |
| Values, rendering, dependencies and repository | [Study](../interview-questions/helm.md#hm106) |
| Release operations, testing and version behavior | [Study](../interview-questions/helm.md#hm112) |
| Secure ownership and delivery workflow | [Study](../interview-questions/helm.md#hm212) |

[Technical audit](TECHNICAL-AUDIT.md#helm-expansion).

## AWS

### 15. [AWS foundations](../interview-questions/aws-foundations.md)

Expanded · **61 primary questions** including 12 scenarios. [Operational runbooks](../cheatsheets/aws-foundations.md) · [1 lab](../interview-questions/aws-foundations-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 13 |
| Intermediate | 14 |
| Advanced | 8 |
| Scenarios | 12 |
| Tricky | 14 |

| Learning topic | Entry question |
| --- | --- |
| Cloud foundations and infrastructure | [Study](../interview-questions/aws-foundations.md#aw102) |
| Accounts, identity and control | [Study](../interview-questions/aws-foundations.md#aw107) |
| Core service selection and architecture | [Study](../interview-questions/aws-foundations.md#aw109) |
| Reliability, capacity and recovery | [Study](../interview-questions/aws-foundations.md#aw112) |
| Operational evidence, cost and reviews | [Study](../interview-questions/aws-foundations.md#aw205) |

[Technical audit](TECHNICAL-AUDIT.md#aws-foundations-expansion).

### 16. [IAM](../interview-questions/aws-iam.md)

Expanded · **84 primary questions** including 18 scenarios. [Operational runbooks](../cheatsheets/aws-iam.md) · [2 labs](../interview-questions/aws-iam-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 19 |
| Intermediate | 15 |
| Advanced | 12 |
| Scenarios | 18 |
| Tricky | 20 |

| Learning topic | Entry question |
| --- | --- |
| Identity fundamentals and credential choices | [Study](../interview-questions/aws-iam.md#iam101) |
| Policy structure, boundaries and evaluation | [Study](../interview-questions/aws-iam.md#iam107) |
| Roles, workload identity and cross-account access | [Study](../interview-questions/aws-iam.md#iam111) |
| Analysis, least privilege and troubleshooting | [Study](../interview-questions/aws-iam.md#iam115) |

[Technical audit](TECHNICAL-AUDIT.md#aws-iam-expansion).

### 17. [EC2, EBS and AMIs](../interview-questions/aws-ec2.md)

Expanded · **83 primary questions** including 19 scenarios. [Operational runbooks](../cheatsheets/aws-ec2.md) · [3 labs](../interview-questions/aws-ec2-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 12 |
| Intermediate | 24 |
| Advanced | 10 |
| Scenarios | 19 |
| Tricky | 18 |

| Learning topic | Entry question |
| --- | --- |
| EC2 fundamentals, machine identity and lifecycle | [Study](../interview-questions/aws-ec2.md#ec101) |
| Secure guest access, IAM and metadata | [Study](../interview-questions/aws-ec2.md#ec109) |
| Block storage, performance and expansion | [Study](../interview-questions/aws-ec2.md#ec107) |
| Images, snapshots, encryption and recovery | [Study](../interview-questions/aws-ec2.md#ec111) |
| Health, telemetry and burstable compute | [Study](../interview-questions/aws-ec2.md#ec201) |
| Capacity, purchase models and cost decisions | [Study](../interview-questions/aws-ec2.md#ec221) |

[Technical audit](TECHNICAL-AUDIT.md#aws-ec2-ebs-and-amis-expansion).

### 18. [VPC](../interview-questions/aws-vpc.md)

Expanded · **66 primary questions** including 17 scenarios. [Operational runbooks](../cheatsheets/aws-vpc.md) · [3 labs](../interview-questions/aws-vpc-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 13 |
| Intermediate | 14 |
| Advanced | 8 |
| Scenarios | 17 |
| Tricky | 14 |

| Learning topic | Entry question |
| --- | --- |
| VPC design, addressing and isolation | [Study](../interview-questions/aws-vpc.md#vpc101) |
| Routing, gateways and IPv4/IPv6 egress | [Study](../interview-questions/aws-vpc.md#vpc106) |
| Security boundaries and network interfaces | [Study](../interview-questions/aws-vpc.md#vpc109) |
| Private AWS service connectivity and DNS | [Study](../interview-questions/aws-vpc.md#vpc112) |
| Cross-network connectivity | [Study](../interview-questions/aws-vpc.md#vpc208) |
| Observability, performance and cost | [Study](../interview-questions/aws-vpc.md#vpc211) |

[Technical audit](TECHNICAL-AUDIT.md#aws-vpc-expansion).

### 19. [S3](../interview-questions/aws-s3.md)

Expanded · **70 primary questions** including 18 scenarios. [Operational runbooks](../cheatsheets/aws-s3.md) · [3 labs](../interview-questions/aws-s3-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 14 |
| Intermediate | 15 |
| Advanced | 8 |
| Scenarios | 18 |
| Tricky | 15 |

| Learning topic | Entry question |
| --- | --- |
| S3 fundamentals, key layout and consistency | [Study](../interview-questions/aws-s3.md#st101) |
| Access, isolation and encryption | [Study](../interview-questions/aws-s3.md#st105) |
| Data versions, retention and replication | [Study](../interview-questions/aws-s3.md#st110) |
| Storage classes, cost and performance | [Study](../interview-questions/aws-s3.md#st111) |
| Secure uploads, website delivery and events | [Study](../interview-questions/aws-s3.md#st112) |

[Technical audit](TECHNICAL-AUDIT.md#aws-s3-expansion).

### 20. [Load balancing and Auto Scaling](../interview-questions/aws-load-balancing.md)

Expanded · **61 primary questions** including 15 scenarios. [Operational runbooks](../cheatsheets/aws-load-balancing.md) · [3 labs](../interview-questions/aws-load-balancing-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 7 |
| Intermediate | 17 |
| Advanced | 8 |
| Scenarios | 15 |
| Tricky | 14 |

| Learning topic | Entry question |
| --- | --- |
| Load balancer foundations and EC2 fleet design | [Study](../interview-questions/aws-load-balancing.md#lb101) |
| Listeners, routing and traffic security | [Study](../interview-questions/aws-load-balancing.md#lb202) |
| Target health, draining and monitoring | [Study](../interview-questions/aws-load-balancing.md#lb201) |
| Scaling strategies, lifecycle and cost | [Study](../interview-questions/aws-load-balancing.md#lb212) |

[Technical audit](TECHNICAL-AUDIT.md#aws-load-balancing-and-auto-scaling-expansion).

### 21. [Route 53 and CloudFront](../interview-questions/aws-dns-cdn.md)

Expanded · **69 primary questions** including 18 scenarios. [Operational runbooks](../cheatsheets/aws-dns-cdn.md) · [3 labs](../interview-questions/aws-dns-cdn-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 12 |
| Intermediate | 15 |
| Advanced | 9 |
| Scenarios | 18 |
| Tricky | 15 |

| Learning topic | Entry question |
| --- | --- |
| Route 53 hosted zones, records and naming | [Study](../interview-questions/aws-dns-cdn.md#dc101) |
| Routing, health checks and regional failover | [Study](../interview-questions/aws-dns-cdn.md#dc106) |
| CloudFront foundations and origins | [Study](../interview-questions/aws-dns-cdn.md#dc107) |
| Caching, versioning and private content | [Study](../interview-questions/aws-dns-cdn.md#dc111) |
| Monitoring, troubleshooting and cost | [Study](../interview-questions/aws-dns-cdn.md#dc214) |

[Technical audit](TECHNICAL-AUDIT.md#aws-route-53-and-cloudfront-expansion).

### 22. [RDS](../interview-questions/aws-rds.md)

Expanded · **69 primary questions** including 18 scenarios. [Operational runbooks](../cheatsheets/aws-rds.md) · [3 labs](../interview-questions/aws-rds-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 12 |
| Intermediate | 15 |
| Advanced | 9 |
| Scenarios | 18 |
| Tricky | 15 |

| Learning topic | Entry question |
| --- | --- |
| RDS basics, deployment, instance storage and Aurora | [Study](../interview-questions/aws-rds.md#rd101) |
| Connection architecture, subnet groups, authentication and encryption | [Study](../interview-questions/aws-rds.md#rd102) |
| Backups, recovery and cross-Region design | [Study](../interview-questions/aws-rds.md#rd107) |
| Parameter groups, maintenance and safe upgrades | [Study](../interview-questions/aws-rds.md#rd109) |
| Monitoring, performance and cost | [Study](../interview-questions/aws-rds.md#rd210) |

[Technical audit](TECHNICAL-AUDIT.md#aws-rds-and-aurora-expansion).

### 23. [ECR, ECS and EKS](../interview-questions/aws-containers.md)

Expanded · **67 primary questions** including 17 scenarios. [Operational runbooks](../cheatsheets/aws-containers.md) · [3 labs](../interview-questions/aws-containers-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 8 |
| Intermediate | 21 |
| Advanced | 7 |
| Scenarios | 17 |
| Tricky | 14 |

| Learning topic | Entry question |
| --- | --- |
| Registry and immutable software supply chain | [Study](../interview-questions/aws-containers.md#ct101) |
| ECS scheduling, deployment and operations | [Study](../interview-questions/aws-containers.md#ct102) |
| Managed Kubernetes on AWS | [Study](../interview-questions/aws-containers.md#ct107) |
| Identity, lifecycle and cost decisions | [Study](../interview-questions/aws-containers.md#ct201) |

[Technical audit](TECHNICAL-AUDIT.md#aws-ecr-ecs-and-eks-expansion).

### 24. [CloudWatch and CloudTrail](../interview-questions/aws-observability.md)

Expanded · **66 primary questions** including 17 scenarios. [Operational runbooks](../cheatsheets/aws-observability.md) · [4 labs](../interview-questions/aws-observability-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 8 |
| Intermediate | 20 |
| Advanced | 7 |
| Scenarios | 17 |
| Tricky | 14 |

| Learning topic | Entry question |
| --- | --- |
| Metrics, host and application telemetry | [Study](../interview-questions/aws-observability.md#ao101) |
| Alarm design, evaluation and incident notification | [Study](../interview-questions/aws-observability.md#ao105) |
| Log collection, querying and retention | [Study](../interview-questions/aws-observability.md#ao104) |
| API audit, event scope and governance | [Study](../interview-questions/aws-observability.md#ao107) |

[Technical audit](TECHNICAL-AUDIT.md#aws-cloudwatch-and-cloudtrail-expansion).

### 25. [AWS delivery services](../interview-questions/aws-delivery.md)

Expanded · **65 primary questions** including 17 scenarios. [Operational runbooks](../cheatsheets/aws-delivery.md) · [4 labs](../interview-questions/aws-delivery-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 8 |
| Intermediate | 19 |
| Advanced | 7 |
| Scenarios | 17 |
| Tricky | 14 |

| Learning topic | Entry question |
| --- | --- |
| AWS pipeline architecture, source and execution | [Study](../interview-questions/aws-delivery.md#ad101) |
| Build projects, artifacts, runtime and security | [Study](../interview-questions/aws-delivery.md#ad103) |
| Deployment contracts, strategies and recovery | [Study](../interview-questions/aws-delivery.md#ad105) |
| Cross-account and Region delivery, telemetry and costs | [Study](../interview-questions/aws-delivery.md#ad303) |

[Technical audit](TECHNICAL-AUDIT.md#aws-delivery-services-expansion).

## Infrastructure

### 26. [Terraform](../interview-questions/terraform.md)

Expanded · **74 primary questions** including 15 scenarios. [Operational runbooks](../cheatsheets/terraform.md) · [1 lab](../interview-questions/terraform-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 16 |
| Intermediate | 16 |
| Advanced | 10 |
| Scenarios | 15 |
| Tricky | 17 |

| Learning topic | Entry question |
| --- | --- |
| Terraform foundations and core configuration | [Study](../interview-questions/terraform.md#tf102) |
| Module design and dependencies | [Study](../interview-questions/terraform.md#tf107) |
| Lifecycle, state and recovery | [Study](../interview-questions/terraform.md#tf109) |
| Environments, CI/CD, security and testing | [Study](../interview-questions/terraform.md#tf114) |

[Technical audit](TECHNICAL-AUDIT.md#terraform-expansion).

### 27. [Ansible](../interview-questions/ansible.md)

Expanded · **43 primary questions** including 9 scenarios. [Operational runbooks](../cheatsheets/ansible.md) · [2 labs](../interview-questions/ansible-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 10 |
| Intermediate | 11 |
| Advanced | 6 |
| Scenarios | 9 |
| Tricky | 7 |

| Learning topic | Entry question |
| --- | --- |
| Ansible foundations, inventory and reusable content | [Study](../interview-questions/ansible.md#an101) |
| Variables, modules and configuration state | [Study](../interview-questions/ansible.md#an107) |
| Validation, privilege and rolling operations | [Study](../interview-questions/ansible.md#an201) |

[Technical audit](TECHNICAL-AUDIT.md#ansible-expansion).

### 28. [GitOps and Argo CD](../interview-questions/gitops.md)

Expanded · **39 primary questions** including 8 scenarios. [Operational runbooks](../cheatsheets/gitops.md) · [2 labs](../interview-questions/gitops-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 9 |
| Intermediate | 10 |
| Advanced | 6 |
| Scenarios | 8 |
| Tricky | 6 |

| Learning topic | Entry question |
| --- | --- |
| GitOps foundations and controllers | [Study](../interview-questions/gitops.md#go101) |
| Rendering, synchronization and resource ownership | [Study](../interview-questions/gitops.md#go201) |
| Security, release policy and recovery | [Study](../interview-questions/gitops.md#go208) |

[Technical audit](TECHNICAL-AUDIT.md#gitops-and-argo-cd-expansion).

## Operations

### 29. [Prometheus](../interview-questions/prometheus.md)

Expanded · **41 primary questions** including 9 scenarios. [Operational runbooks](../cheatsheets/prometheus.md) · [2 labs](../interview-questions/prometheus-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 10 |
| Intermediate | 10 |
| Advanced | 6 |
| Scenarios | 9 |
| Tricky | 6 |

| Learning topic | Entry question |
| --- | --- |
| Metrics, scraping and time series | [Study](../interview-questions/prometheus.md#pm102) |
| PromQL, aggregation and data interpretation | [Study](../interview-questions/prometheus.md#pm107) |
| Alerting, notification and storage | [Study](../interview-questions/prometheus.md#pm101) |

[Technical audit](TECHNICAL-AUDIT.md#prometheus-expansion).

### 30. [Grafana](../interview-questions/grafana.md)

Expanded · **31 primary questions** including 7 scenarios. [Operational runbooks](../cheatsheets/grafana.md) · [2 labs](../interview-questions/grafana-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 8 |
| Intermediate | 8 |
| Advanced | 3 |
| Scenarios | 7 |
| Tricky | 5 |

| Learning topic | Entry question |
| --- | --- |
| Dashboard and data source foundations | [Study](../interview-questions/grafana.md#gr101) |
| Query interpretation and panel transformations | [Study](../interview-questions/grafana.md#gr203) |
| Provisioning, alerts and access | [Study](../interview-questions/grafana.md#gr205) |

[Technical audit](TECHNICAL-AUDIT.md#grafana-expansion).

### 31. [Log aggregation](../interview-questions/logging.md)

Expanded · **37 primary questions** including 8 scenarios. [Operational runbooks](../cheatsheets/logging.md) · [2 labs](../interview-questions/logging-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 10 |
| Intermediate | 9 |
| Advanced | 4 |
| Scenarios | 8 |
| Tricky | 6 |

| Learning topic | Entry question |
| --- | --- |
| Log fundamentals, collection and backend models | [Study](../interview-questions/logging.md#lg101) |
| Parsing, label scope and secure delivery | [Study](../interview-questions/logging.md#lg201) |
| Retention, cost and incident design | [Study](../interview-questions/logging.md#lg208) |

[Technical audit](TECHNICAL-AUDIT.md#log-aggregation-expansion).

### 32. [OpenTelemetry](../interview-questions/observability.md)

Expanded · **57 primary questions** including 12 scenarios. [Operational runbooks](../cheatsheets/observability.md) · [4 labs](../interview-questions/observability-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 8 |
| Intermediate | 18 |
| Advanced | 7 |
| Scenarios | 12 |
| Tricky | 12 |

| Learning topic | Entry question |
| --- | --- |
| OpenTelemetry signals and instrumentation | [Study](../interview-questions/observability.md#ot101) |
| Context propagation and sampling | [Study](../interview-questions/observability.md#ot108) |
| Collector pipelines and transport | [Study](../interview-questions/observability.md#ot105) |
| Collector capacity, delivery and privacy | [Study](../interview-questions/observability.md#ot214) |

[Technical audit](TECHNICAL-AUDIT.md#opentelemetry-expansion).

### 33. [DevSecOps](../interview-questions/devsecops.md)

Expanded · **45 primary questions** including 9 scenarios. [Operational runbooks](../cheatsheets/devsecops.md) · [1 labs](../interview-questions/devsecops-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 12 |
| Intermediate | 12 |
| Advanced | 4 |
| Scenarios | 9 |
| Tricky | 8 |

| Learning topic | Entry question |
| --- | --- |
| Secure delivery and testing fundamentals | [Study](../interview-questions/devsecops.md#ds101) |
| Vulnerability management and policy | [Study](../interview-questions/devsecops.md#ds201) |
| Artifact integrity and CI runtime security | [Study](../interview-questions/devsecops.md#ds205) |

[Technical audit](TECHNICAL-AUDIT.md#devsecops-expansion).

### 34. [Secrets and certificates](../interview-questions/devsecops-secrets.md)

Expanded · **45 primary questions** including 9 scenarios. [Operational runbooks](../cheatsheets/devsecops-secrets.md) · [1 labs](../interview-questions/devsecops-secrets-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 13 |
| Intermediate | 12 |
| Advanced | 4 |
| Scenarios | 9 |
| Tricky | 7 |

| Learning topic | Entry question |
| --- | --- |
| Credential lifecycle and secure stores | [Study](../interview-questions/devsecops-secrets.md#sc101) |
| TLS identity, trust and certificate lifecycle | [Study](../interview-questions/devsecops-secrets.md#sc109) |

[Technical audit](TECHNICAL-AUDIT.md#secrets-and-certificates-expansion).

### 35. [SRE](../interview-questions/sre.md)

Expanded · **56 primary questions** including 12 scenarios. [Operational runbooks](../cheatsheets/sre.md) · [4 labs](../interview-questions/sre-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 8 |
| Intermediate | 17 |
| Advanced | 7 |
| Scenarios | 12 |
| Tricky | 12 |

| Learning topic | Entry question |
| --- | --- |
| SRE purpose, service reliability and operating model | [Study](../interview-questions/sre.md#sr102) |
| SLIs, SLOs and error-budget calculation | [Study](../interview-questions/sre.md#sr101) |
| Golden signals, monitoring and alerts | [Study](../interview-questions/sre.md#sr106) |
| Capacity, dependency health and release decisions | [Study](../interview-questions/sre.md#sr215) |

[Technical audit](TECHNICAL-AUDIT.md#sre-expansion).

### 36. [Incident management and RCA](../interview-questions/sre-incidents.md)

Expanded · **55 primary questions** including 12 scenarios. [Operational runbooks](../cheatsheets/sre-incidents.md) · [4 labs](../interview-questions/sre-incidents-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 8 |
| Intermediate | 17 |
| Advanced | 6 |
| Scenarios | 12 |
| Tricky | 12 |

| Learning topic | Entry question |
| --- | --- |
| Incident roles, severity and coordination | [Study](../interview-questions/sre-incidents.md#ir101) |
| Evidence, diagnosis and safe service recovery | [Study](../interview-questions/sre-incidents.md#ir107) |
| Postmortems, causal analysis and follow-up | [Study](../interview-questions/sre-incidents.md#ir106) |

[Technical audit](TECHNICAL-AUDIT.md#incident-management-and-rca-expansion).

### 37. [Backups and disaster recovery](../interview-questions/sre-recovery.md)

Expanded · **42 primary questions** including 8 scenarios. [Operational runbooks](../cheatsheets/sre-recovery.md) · [4 labs](../interview-questions/sre-recovery-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 9 |
| Intermediate | 11 |
| Advanced | 5 |
| Scenarios | 8 |
| Tricky | 9 |

| Learning topic | Entry question |
| --- | --- |
| Recovery objectives and service continuity | [Study](../interview-questions/sre-recovery.md#dr101) |
| Backups, snapshots, retention and consistent restores | [Study](../interview-questions/sre-recovery.md#dr103) |
| Replication, disaster recovery architecture and traffic handover | [Study](../interview-questions/sre-recovery.md#dr106) |
| Backup security and independent recovery access | [Study](../interview-questions/sre-recovery.md#dr107) |

[Technical audit](TECHNICAL-AUDIT.md#backups-and-disaster-recovery-expansion).

### 38. [Availability and scalability](../interview-questions/sre-availability.md)

Expanded · **44 primary questions** including 9 scenarios. [Operational runbooks](../cheatsheets/sre-availability.md) · [1 labs](../interview-questions/sre-availability-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 11 |
| Intermediate | 11 |
| Advanced | 5 |
| Scenarios | 9 |
| Tricky | 8 |

| Learning topic | Entry question |
| --- | --- |
| Availability foundations and failure domains | [Study](../interview-questions/sre-availability.md#av101) |
| Capacity, scaling and deployment | [Study](../interview-questions/sre-availability.md#av109) |
| Dependency resilience and safe testing | [Study](../interview-questions/sre-availability.md#av111) |

[Technical audit](TECHNICAL-AUDIT.md#availability-and-scalability-expansion).

### 39. [Databases](../interview-questions/databases.md)

Expanded · **50 primary questions** including 12 scenarios. [Operational runbooks](../cheatsheets/databases.md) · [4 labs](../interview-questions/databases-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 10 |
| Intermediate | 12 |
| Advanced | 6 |
| Scenarios | 12 |
| Tricky | 10 |

| Learning topic | Entry question |
| --- | --- |
| Database engine, query and transaction operations | [Study](../interview-questions/databases.md#db102) |
| Connections, transactions and access | [Study](../interview-questions/databases.md#db101) |
| Plans, metrics, maintenance and performance | [Study](../interview-questions/databases.md#db203) |
| Recovery, replication and release compatibility | [Study](../interview-questions/databases.md#db107) |

[Technical audit](TECHNICAL-AUDIT.md#databases-expansion).

### 40. [Nginx and reverse proxies](../interview-questions/nginx.md)

Expanded · **32 primary questions** including 7 scenarios. [Operational runbooks](../cheatsheets/nginx.md) · [2 labs](../interview-questions/nginx-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 8 |
| Intermediate | 8 |
| Advanced | 4 |
| Scenarios | 7 |
| Tricky | 5 |

| Learning topic | Entry question |
| --- | --- |
| Proxy foundations and request flow | [Study](../interview-questions/nginx.md#ng101) |
| Routing, connections and traffic behavior | [Study](../interview-questions/nginx.md#ng201) |
| Retries, caching and diagnostic timing | [Study](../interview-questions/nginx.md#ng301) |

[Technical audit](TECHNICAL-AUDIT.md#nginx-and-reverse-proxies-expansion).

### 41. [FinOps](../interview-questions/cloud-cost.md)

Expanded · **43 primary questions** including 9 scenarios. [Operational runbooks](../cheatsheets/cloud-cost.md) · [1 labs](../interview-questions/cloud-cost-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 12 |
| Intermediate | 11 |
| Advanced | 4 |
| Scenarios | 9 |
| Tricky | 7 |

| Learning topic | Entry question |
| --- | --- |
| FinOps visibility and ownership | [Study](../interview-questions/cloud-cost.md#fc101) |
| Compute, storage and networking optimization | [Study](../interview-questions/cloud-cost.md#fc108) |
| Guardrails, measurement and reliability | [Study](../interview-questions/cloud-cost.md#fc301) |

[Technical audit](TECHNICAL-AUDIT.md#finops-and-cloud-cost-expansion).

### 42. [Python automation](../interview-questions/python.md)

Expanded · **62 primary questions** including 12 scenarios. [Operational runbooks](../cheatsheets/python.md) · [5 labs](../interview-questions/python-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 10 |
| Intermediate | 20 |
| Advanced | 7 |
| Scenarios | 12 |
| Tricky | 13 |

| Learning topic | Entry question |
| --- | --- |
| Operational inventory, configuration and log/file handling | [Study](../interview-questions/python.md#py101) |
| CLI, environment, errors and subprocess management | [Study](../interview-questions/python.md#py108) |
| HTTP APIs, pagination and rate control | [Study](../interview-questions/python.md#py204) |
| Repeatable automation, testing and concurrency | [Study](../interview-questions/python.md#py215) |

[Technical audit](TECHNICAL-AUDIT.md#python-for-devops-expansion).

### 43. [System design](../interview-questions/system-design.md)

Expanded · **43 primary questions** including 8 scenarios. [Operational runbooks](../cheatsheets/system-design.md) · [1 labs](../interview-questions/system-design-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 12 |
| Intermediate | 11 |
| Advanced | 5 |
| Scenarios | 8 |
| Tricky | 7 |

| Learning topic | Entry question |
| --- | --- |
| Operational architecture and infrastructure choices | [Study](../interview-questions/system-design.md#sd101) |
| Queue, database and cache reliability | [Study](../interview-questions/system-design.md#sd201) |
| Capacity, observability and design exercises | [Study](../interview-questions/system-design.md#sd209) |

[Technical audit](TECHNICAL-AUDIT.md#system-design-expansion).

### 44. [Deployment strategies](../interview-questions/system-design-deployments.md)

Expanded · **46 primary questions** including 10 scenarios. [Operational runbooks](../cheatsheets/system-design-deployments.md) · [4 labs](../interview-questions/system-design-deployments-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 8 |
| Intermediate | 12 |
| Advanced | 6 |
| Scenarios | 10 |
| Tricky | 10 |

| Learning topic | Entry question |
| --- | --- |
| Strategy selection and progressive release | [Study](../interview-questions/system-design-deployments.md#dp101) |
| Capacity, readiness and graceful transition | [Study](../interview-questions/system-design-deployments.md#dp202) |
| Compatibility, rollback and delivery performance | [Study](../interview-questions/system-design-deployments.md#dp212) |

[Technical audit](TECHNICAL-AUDIT.md#deployment-strategies-expansion).

### 45. [Platform engineering](../interview-questions/platform-engineering.md)

Expanded · **40 primary questions** including 8 scenarios. [Operational runbooks](../cheatsheets/platform-engineering.md) · [4 labs](../interview-questions/platform-engineering-scenarios-and-tricky.md#labs).

| Study area | Questions |
| --- | --- |
| Basic | 8 |
| Intermediate | 11 |
| Advanced | 5 |
| Scenarios | 8 |
| Tricky | 8 |

| Learning topic | Entry question |
| --- | --- |
| Platform purpose, operating model and developer experience | [Study](../interview-questions/platform-engineering.md#pe101) |
| Self-service architecture, templates and delivery contracts | [Study](../interview-questions/platform-engineering.md#pe202) |
| Tenant isolation, guardrails and cost | [Study](../interview-questions/platform-engineering.md#pe207) |

[Technical audit](TECHNICAL-AUDIT.md#platform-engineering-expansion).
