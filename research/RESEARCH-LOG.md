# Research log

[Home](../README.md)

## 2026-12-29

1. Inspected the public GitHub repository and authenticated repository metadata before initialization. Both indicated an empty repository. The default branch was main. There were no existing files to reconcile.
2. Searched public DevOps and SRE accounts by role and topic. Read four LeetCode role reports plus an operations report, a GeeksforGeeks campus report and a public Glassdoor report. Compared overlapping versions of the same posts by URL and context. Two Reddit search excerpts inform context only. AmbitionBox was unavailable under robots.txt.
3. Compared reported themes with a GitHub practice repository, the SadServers catalogue and Google SRE troubleshooting guidance. Used the reports to prioritize coverage. No frequency model or employer endorsement is implied.
4. Looked up matching behaviors or terms within manuals, standards and vendor pages. The technical references identify the relevant source, with section cues for the expanded chapters. Some GNU Bash HTML pages were inaccessible. Used the Bash manual distributed through man7, local Bash behavior and ShellCheck explanations for specific pitfalls.
5. Authored independent examples, tested selected outputs, reviewed rollback boundaries and checked the Markdown graph. No cloud resource changes were performed.

## Platform engineering expansion · 2026-12-31

19 source keys: CNCF Platforms and Maturity Model, DORA platform engineering and delivery metrics, Backstage catalog/template documentation, Kubernetes tenancy and policy, OpenGitOps, Crossplane v2 composition APIs, NIST SSDF, Google SRE and the legacy platformengineering.org reference. Checked public results 2026-12-31. Legacy X45, X33 and X35 preserved. Examples are conceptual and version-dependent; check installed Backstage, Kubernetes and Crossplane capabilities. Candidate reports are public excerpts, not employer-verified.

[References](../interview-questions/platform-engineering.md#references).

## Deployment strategies expansion · 2026-12-31

27 official or primary upstream sources verified, including Kubernetes, AWS, Google SRE, Argo Rollouts, Gateway API, Istio, GitLab database migration practices, OpenFeature and DORA. Original X44=KDEP, X20=ALBHEALTH, X35=SLO retained. Three full public candidate accounts opened.

[References](../interview-questions/system-design-deployments.md#references).

## System design expansion · 2026-12-31

Original X43/X35/X37 and existing operational primary references retained. Removed transactional outbox/saga implementation sources from the chapter and narrowed newly added answers to DevOps operational architecture only, without algorithm, business application or general design-pattern training. Existing candidate themes are broad reliability context, not exact questions.

[References](../interview-questions/system-design.md#references).

## Nginx and reverse proxies expansion · 2026-12-31

Reviewed 18 official primary reference destinations: 17 retrieved directly and RFC 9110 opened via public web index. Prior X40/N5/N18 retained; contemporary Nginx 1.27.3 dynamic DNS support and 1.29.7 keepalive/default proxy changes checked against official module docs. No new exact candidate question evidence verified.

[References](../interview-questions/nginx.md#references).

## Python for DevOps expansion · 2026-12-31

38 official Python, GNU/Linux manual, Requests, urllib3, PyYAML, AWS SDK and IETF sources verified by opening. Original X42 SUB and B18 TIMEOUT preserved. Five candidate/community reports opened and separately attributed.

[References](../interview-questions/python.md#references).

## FinOps and cloud cost expansion · 2026-12-31

Official AWS Cost Explorer, Budgets, Cost Anomaly, cost allocation tags, Savings Plans, EC2 RIs, Spot, Compute Optimizer, S3 Lifecycle, NAT pricing docs; FinOps Foundation Framework and unit economics; OpenCost docs and original DORA guide opened 2026-12-31. No current AWS rate quoted. Public LinkedIn excerpts are self-reported candidate themes, not exact questions or independently proven interviews.

[References](../interview-questions/cloud-cost.md#references).

## Databases expansion · 2026-12-31

24 official primary documentation URLs checked through web search/open during drafting, including original X39, Y15 and X22. Two public candidate reports visible within related-post/comment sections; no exact candidate prompts reproduced.

[References](../interview-questions/databases.md#references).

## Backups and disaster recovery expansion · 2026-12-31

20 direct primary/official references discovered and checked in public search results 2026-12-31, including the original X37 (AWS disaster recovery options) and X57 (EBS snapshots). PostgreSQL illustrations refer to v18 documentation for physical backup and verification; pg_restore current page is cited for its stable archive listing interface. AWS capabilities vary by Region, resource type and engine. CISA guidance supports ransomware recovery hygiene only. Three publicly visible report excerpts corroborate themes; no candidate source represents a guaranteed interview question.

[References](../interview-questions/sre-recovery.md#references).

## Availability and scalability expansion · 2026-12-31

Verified official AWS health checks and retries/backoff, Google SRE SLO, overload, cascading failures and testing, Kubernetes topology spread, HPA, deployment and probe docs. Microsoft Architecture Center breaker/bulkhead pages opened with authorization banner but article content visible in indexed summary; Google cascading failure complements. E82 public candidate account on fault-tolerant database and variable-load design; original AV101 answer not quoted. 13 distinct primary references in the chapter. Existing [E82](INTERVIEW-EXPERIENCES.md#e82) is a broad candidate theme.

[References](../interview-questions/sre-availability.md#references).

## Incident management and RCA expansion · 2026-12-31

21 distinct official or primary authoritative sources checked during drafting. Original X36=INC, X35=SLO, E11=TRO (technical reading, not a candidate theme). Five public candidate accounts opened. No frequency claims.

[References](../interview-questions/sre-incidents.md#references).

## Secrets and certificates expansion · 2026-12-31

Opened OWASP secrets guidance, RFC 9525 service identity, OpenSSL 3.0 s_client/verify/x509, AWS Secrets Manager/rotation and SSM Parameter Store, Kubernetes Secret/good practices, External Secrets Operator, cert-manager Certificate docs and GitHub secure use. Current IETF RFC 9846 (July 2026) obsoletes RFC 8446; cite latest. Candidate E29 includes TLS handshake in reported CSA preparation syllabus, not exact interview prompting. 14 distinct official technical sources reviewed. Existing [E29](INTERVIEW-EXPERIENCES.md#e29) gives a broad TLS interview theme.

[References](../interview-questions/devsecops-secrets.md#references).

## OpenTelemetry expansion · 2026-12-31

31 distinct official OTel specification/docs, W3C and upstream project README sources checked during drafting. Original X32 retained as TRO. Three opened interview accounts separately labeled.

[References](../interview-questions/observability.md#references).

## DevSecOps expansion · 2026-12-31

Opened NIST SSDF SP800-218 final v1.1, OWASP DevSecOps and secrets guidance, GitHub secure-use reference, SLSA approved v1.2, Sigstore verification, Trivy vulnerability and misconfiguration, CycloneDX SBOM, FIRST CVSS v4.0. CISA KEV catalog itself inaccessible to web tool; checked publicly indexed official CISA CPG checklist and VEX guidance. E60 candidate self-report evidence only. Security examples are original and defensive. 12 primary reference destinations reviewed (CISA catalog itself unavailable; source guidance used instead). Existing [E60](INTERVIEW-EXPERIENCES.md#e60) is broad candidate evidence.

[References](../interview-questions/devsecops.md#references).

## SRE expansion · 2026-12-31

24 unique official/primary documentation URLs verified during drafting (Google SRE Book and Workbook, Prometheus, DORA). Original X35 and X1 retained as SLO and DORA. All five public candidate reports opened; no gated reports or unsupported frequency claims.

[References](../interview-questions/sre.md#references).

## Log aggregation expansion · 2026-12-31

Twenty-one authoritative upstream destinations reviewed (20 direct successful HTTP retrievals and indexed web opening of OpenTelemetry troubleshooting). Grafana Loki docs explicitly confirm Promtail EOL March 2, 2026; Alloy or another supported client recommended. Original X31/X32 references retained. Existing [E1](INTERVIEW-EXPERIENCES.md#e1) gives broad ELK monitoring/logging interview topic context; additions independently authored.

[References](../interview-questions/logging.md#references).

## AWS delivery services expansion · 2026-12-31

86 distinct source keys (official AWS documentation) researched for this draft; existing three troubleshooting URLs retained. Candidate evidence is separately attributed and does not establish frequency or employer requirements. AWS documentation verified during drafting on 2026-12-31. Four candidate themes: newly indexed [E87](INTERVIEW-EXPERIENCES.md#e87), existing [E78](INTERVIEW-EXPERIENCES.md#e78), [E74](INTERVIEW-EXPERIENCES.md#e74), and [E84](INTERVIEW-EXPERIENCES.md#e84). Source index avoids duplicate URL entries.

[References](../interview-questions/aws-delivery.md#references).

## Grafana expansion · 2026-12-31

Reviewed 19 official Grafana and Prometheus reference destinations: 18 direct HTTP retrievals and one official transformation page via public web opening. Original X30/X29 documentation URLs remain referenced, with official redirect to current visualizations routes. Existing [E1](INTERVIEW-EXPERIENCES.md#e1) gives broad Grafana interview topic context; no exact dashboard question attributed.

[References](../interview-questions/grafana.md#references).

## AWS CloudWatch and CloudTrail expansion · 2026-12-31

Reviewed 2026-12-31. 83 official AWS CloudWatch, Logs, CloudTrail, SNS, EventBridge, Config, EC2, pricing and CLI source URLs retrieved; obsolete agent prerequisite and metric query paths replaced with current docs, old alarm link retained and confirmed redirect. Original three technical URLs X24, X50 and Y14 are retained as ALARM, HIST and AGENTMET. CloudTrail Lake eligibility verified in AWS documentation: closed to new customers starting 2026-05-31. Three public LinkedIn self-reports and an anonymous Reddit interviewer comment were read and classified. No claims of interview frequency or copied interview answer bank.

[References](../interview-questions/aws-observability.md#references).

## Prometheus expansion · 2026-12-31

Reviewed 22 primary Prometheus documentation destinations. Twenty-one direct HTTP retrievals confirmed, metric types opened via public web index when direct retrieval remained unavailable. Original X29/Y16 retained. Existing [E1](INTERVIEW-EXPERIENCES.md#e1) lists Prometheus among interview topics; individual questions and incident cases authored independently.

[References](../interview-questions/prometheus.md#references).

## GitOps and Argo CD expansion · 2026-12-31

All 23 official GitOps/Argo CD/Flux/Argo Rollouts reference destinations directly retrieved; OpenGitOps principles and current auto-sync, deletion, diffing, sync windows and resource tracking reviewed. Original X28 retained. No exact candidate GitOps question attributed to a specific report; all additions are technical original practice.

[References](../interview-questions/gitops.md#references).

## Ansible expansion · 2026-12-31

All 25 official Ansible documentation destinations retrieved directly, redirecting to current official docs. Original X27/Z20 retained; previously indexed [E54](INTERVIEW-EXPERIENCES.md#e54) gives broad Ansible/Terraform practical round context, not a verbatim question. No new candidate report of an exact Ansible question was verified.

[References](../interview-questions/ansible.md#references).

## AWS RDS and Aurora expansion · 2026-12-31

Reviewed 67 distinct primary AWS and PostgreSQL technical references (68 keys), including eight distinct AWS CLI references; original X22/Y13/Y15 retained. Current Database Insights guidance, traditional Multi-AZ instance versus Multi-AZ cluster, read replica and Aurora topology distinguished. New [E80–E82](INTERVIEW-EXPERIENCES.md#e80) are candidate themes, not verbatim prompts or frequency claims. No AWS or database operations.

[References](../interview-questions/aws-rds.md#references).

## AWS ECR, ECS and EKS expansion · 2026-12-31

Reviewed 2026-12-31. 82 official AWS ECR, ECS, EKS, pricing and AWS CLI and upstream Kubernetes source URLs reviewed; one obsolete capacity-provider URL replaced with the current comparison document. Three public LinkedIn self-reported interview recaps and one Reddit community interview discussion read and classified by reliability. Five exact original technical URLs X23, X49, X53, X65 and Y19 are retained as PULLERR, TROUBLE, AUTH, SERVICE and EXEC. Technical answers are original practice, and managed-service features/pricing change; check current supported compute configuration. Reused existing [E74](INTERVIEW-EXPERIENCES.md#e74) for broad ECS/EKS/Fargate decisions; three new LinkedIn evidence entries [E77–E79](INTERVIEW-EXPERIENCES.md#e77).

[References](../interview-questions/aws-containers.md#references).

## Helm expansion · 2026-12-31

Official Helm 4, version-pinned Helm 3 command docs, Kubernetes docs, and official Argo CD/Flux guidance directly opened 2026-12-31. Original links X14/X44/Z18/Z19 and E2 preserved. Existing Helm round's five exact prompts, scenario action/rollback/verify and legacy anchor compatibility retained. Helm 4 defaults server-side apply for new releases and latches existing apply method; --atomic renamed/deprecated in favor of --rollback-on-failure for upgrade; version-specific wait strategy and post-renderer plugin changes documented. Explicitly distinguish install/upgrade from render, test hooks and controller-driven GitOps. Existing Kubernetes production cheatsheet is retained; Helm-specific cards may be added separately. Every CLI example requiring cluster operations must use authorized RBAC and protect release data, manifests and logs. Neither Helm nor kubectl binaries detected; no cluster calls, no downloads, no mutation or live Helm rendering. Candidate E2 explicitly reports Helm install vs upgrade --install and how Helm works; E1 reports Helm chart topic. All questions/answers are original paraphrased study material except original repository prompts preserved. There are 49 distinct official technical reference URLs.

[References](../interview-questions/helm.md#references).

## Container internals expansion · 2026-12-31

All 20 official or authoritative upstream Linux kernel, Docker, Linux manual page and OCI runtime references retrieved directly. Original X12/L14/L19 sources retained in the reference set. No specific candidate report for a cgroup internals question was verified; prompts are independently authored technical practice. Runtime and kernel versions affect available counters and features.

[References](../interview-questions/docker-internals.md#references).

## AWS Route 53 and CloudFront expansion · 2026-12-31

Directly opened 77 unique official reference destinations (78 source keys), including AWS Route 53/CloudFront and CLI references and curl reference. Current routing, VPC origins, OAC, health checks and cache behavior verified; original X21/X52/Y24/Y27 retained. Existing [E2](INTERVIEW-EXPERIENCES.md#e2) and new [E75](INTERVIEW-EXPERIENCES.md#e75)/[E76](INTERVIEW-EXPERIENCES.md#e76) describe broad candidate themes, not exact AWS questions. No real AWS or public DNS probes used.

[References](../interview-questions/aws-dns-cdn.md#references).

## Terraform expansion · 2026-12-31

Official HashiCorp documentation and release notes directly opened 2026-12-31; original X26, Z23, X48, X60, Y10, Y11 and Y12 preserved with original URL strings. Z23 redirects to the current sensitive-data guide. Original candidate E2 retained and independently rechecked, including state-loss interview topic. Preserve #basic/#intermediate/#advanced/#scenario/#tricky/#debugging/#references compatibility. The existing Terraform production cheatsheet remains intact: append new scenario-specific runbooks and cross-links. Terraform 1.10 native S3 locking and ephemeral values release confirmed; legacy DynamoDB locking deprecated in current S3 documentation; both mechanisms may coexist during a coordinated compatible migration. CLI import vs 1.5 declarative import, 1.1 moved blocks, 1.7 provider mocks and 1.11 write-only provider arguments distinguished. No actual Terraform binary present locally; no downloads, cloud calls, state edits or resources provisioned. Every operational example requires a trusted initialized directory, authorized identity, protected state/plan data and review before mutation; force-unlock, state pushes, object deletion and lock disabling never suggested as shortcuts. 58 distinct official source URLs referenced. Existing candidate themes [E2](INTERVIEW-EXPERIENCES.md#e2), [E1](INTERVIEW-EXPERIENCES.md#e1), [E54](INTERVIEW-EXPERIENCES.md#e54) independently reopened.

[References](../interview-questions/terraform.md#references).

## AWS load balancing and Auto Scaling expansion · 2026-12-31

Reviewed 2026-12-31. 68 official AWS ELB, Auto Scaling, EC2/CLI and pricing URLs retrieved. Three public LinkedIn interview-related accounts (two self-described, one secondhand) and a Reddit interview discussion were read and classified by evidence quality. A misleading viral post was excluded after reviewing its disclaimer. The existing four technical reference URLs (X20, X38, Y21, Y22) are preserved as HEALTH, AHEALTH, TROUBLE and ACTIVITY. Original answers and scenarios are documentation-based expansions, not candidate recollections.

[References](../interview-questions/aws-load-balancing.md#references).

## AWS S3 expansion · 2026-12-31

Directly opened 69 official AWS and CLI technical references; redirects to canonical AWS sources observed and original X19/Y18/Z22/X16 retained. Includes current S3 multipart maximum and namespace behavior, current lifecycle transition constraints and official authorization/consistency guidance. New [E68–E70](INTERVIEW-EXPERIENCES.md#e68) are independently authored candidate topic signals, not verbatim employer questions. No AWS operations.

[References](../interview-questions/aws-s3.md#references).

## AWS foundations expansion · 2026-12-31

Verified official AWS documentation through direct opens and search results on 2026-12-31. Original source keys X15/X59/Z16/Z24/Z15 retained exactly. Canonical updated links chosen for quota, architecture and isolation guidance. All original five prompt texts remain, with old anchors preserved through compatibility links. Original scenario action/rollback/verification preserved. Existing AWS operational cheatsheet should remain and be cross-linked. The P-class caller identity command calls STS; check Region separately. All diagnostic cloud commands/examples require authorized diagnostic identity and appropriate data handling; no cloud resources were created or AWS commands run in this draft. Candidate accounts motivate broad topic coverage; independent original prompts do not reproduce exact candidate questions.

[References](../interview-questions/aws-foundations.md#references).

## AWS EC2, EBS and AMIs expansion · 2026-12-31

Reviewed 2026-12-31. Official AWS EC2, EBS, Systems Manager, CloudWatch, KMS, pricing, Savings Plans and CLI documentation URLs retrieved (79 final distinct URLs; two initial dead paths replaced by verified current official paths). Four public interview-related accounts/collections: E64 candidate excerpt, E65 firsthand commenter, E66 curated secondary compilation (corrected its AMI/snapshot-sharing claim against AWS), E67 behavioral discussion only. These are topic signals and not frequency/employer claims. All chapter incidents are original. Exact features, pricing and service limits vary by Region, account, instance generation and version; no fixed pricing quoted. No gated sources used.

[References](../interview-questions/aws-ec2.md#references).

## AWS VPC expansion · 2026-12-31

Opened 53 official AWS documentation/CLI destinations, retaining original reference IDs X18/Y20/N19/N20. Reviewed contemporary regional public NAT gateway and zonal/private NAT distinctions. Existing [E28](INTERVIEW-EXPERIENCES.md#e28) and [E29](INTERVIEW-EXPERIENCES.md#e29) and new [E61–E63](INTERVIEW-EXPERIENCES.md#e61) support general networking interview themes, not verbatim questions. Worker source log included retrieved primary sources. No AWS API calls.

[References](../interview-questions/aws-vpc.md#references).

## AWS IAM expansion · 2026-12-31

Checked 47 distinct official AWS documentation URLs for IAM, STS, Organizations, EC2, EKS, KMS, S3, CloudTrail, CLI and IAM Identity Center on 2026-12-31; original X16/X50/X59 retained. Exact counts verified by distinct URL set; redirects to AWS canonical pages recorded. No AWS API calls. Original five focused prompts unchanged as IAM101, IAM201, IAM301, IAM401 and IAM501. Preserve #basic/#intermediate/#advanced/#scenario/#tricky/#debugging/#references compatibility; original AccessDenied scenario's action, rollback and verify text retained. Existing general AWS Identity cheatsheet remains; add separate IAM cards/cheatsheet and cross-link. Every CLI diagnostic in incident cards is illustrative authorized read/access only. Use designated lab/diagnostic identity and protect ARNs, outputs, policy details, access tokens and key material. Any mutation or credential revocation must follow owner-approved process. No cloud resources were created, no credentials accessed, no costs incurred. Existing [E1](INTERVIEW-EXPERIENCES.md#e1) and [E37](INTERVIEW-EXPERIENCES.md#e37), plus newly indexed [E60](INTERVIEW-EXPERIENCES.md#e60), indicate IAM/security interview themes only.

[References](../interview-questions/aws-iam.md#references).

## Kubernetes expansion · 2026-12-31

Reviewed 2026-12-31: four publicly readable self-reported Reddit candidate/interviewer accounts (E56–E59) establish topic signals only, not employers or frequencies. All practice scenarios are original. Technical references are upstream Kubernetes documentation; retrieved 60 distinct URLs including the old round's ten direct sources. Docs current version may change; check version/add-on support, CNI, CSI, provider, controller, and metrics API availability. No gated pages were used. References identify technical authority separately from reported themes.

[References](../interview-questions/kubernetes.md#references).

## Docker expansion · 2026-12-31

Directly opened 56 primary Docker, OCI and related official reference URLs, including original X11, Z21, X46, X61, Y1 and Y2 sources. Existing candidate references [E1](INTERVIEW-EXPERIENCES.md#e1), [E8](INTERVIEW-EXPERIENCES.md#e8), [E22](INTERVIEW-EXPERIENCES.md#e22) retained; new [E51–E55](INTERVIEW-EXPERIENCES.md#e51) are separately indexed first-person themes. Candidate reports are anecdotal and actual questions/scenarios here are original. Docker features vary by operating system, daemon, Compose and BuildKit version.

[References](../interview-questions/docker.md#references).

## GitHub Actions expansion · 2026-12-31

Retrieved 22 official GitHub documentation destinations successfully; redirected links updated to observed canonical targets. Opened current concurrency documentation, including default single pending behavior, optional queue: max and incompatibility with cancel-in-progress: true. Existing [E48](INTERVIEW-EXPERIENCES.md#e48) supports the tool/pipeline theme, not a claim of exact question wording. The new prompts are documentation-based or original on a reported broad topic.

[References](../interview-questions/github-actions.md#references).

## Jenkins expansion · 2026-12-31

Checked 39 unique official Jenkins, plugin and Maven URLs via public web search/open on 2026-12-31. The original X8/X9/Y9/Y28 references remain mapped. Official pages checked cover Pipeline syntax, Jenkinsfile, node management, credentials, SCM, durability, libraries, artifacts, Maven, controller isolation, plugin administration, JCasC and backup. Original 5 focused-round prompts preserved as JK101, JK201, JK301, JK401, JK501; original #basic, #intermediate, #advanced, #scenario, #tricky, #debugging and #references anchors should redirect to the appropriate new files/anchors using prior repo migration convention. Existing Jenkins cheat sheet Queue, Build, Deployment text and links must remain. Original scenario rollback/result wording and old references retained in expanded rows. Scenario evidence probes are diagnostic examples for authorized environments, not actually executed. No Jenkins runtime or controller was available. Plugins, permissions and exact behavior depend on installed versions. Candidate self-reports are themes, not employer-wide statistics. No gated pages or claimed company-specific exact questions. Candidate evidence: existing [E1](INTERVIEW-EXPERIENCES.md#e1), [E28](INTERVIEW-EXPERIENCES.md#e28), new [E49](INTERVIEW-EXPERIENCES.md#e49) and [E50](INTERVIEW-EXPERIENCES.md#e50). The latter two are anecdotal first-person Reddit reports.

[References](../interview-questions/jenkins.md#references).

## CI/CD expansion · 2026-12-31

Opened the existing [E1](INTERVIEW-EXPERIENCES.md#e1) DevOps II account and one new [E48](INTERVIEW-EXPERIENCES.md#e48) candidate report. Themes include pipeline design, security, deployment problems and blue-green traffic handling; published answers are original and avoid guaranteeing zero downtime.

Reviewed 17 primary sources, including DORA integration/delivery/test capabilities, Jenkins and GitHub workflow docs, Google SRE canarying, SLSA, NIST SSDF, OpenFeature and AWS deployment guidance. Fourteen were directly retrieved; three AWS sources were accessed through web index openings due to HTTP restrictions. [References](../interview-questions/cicd.md#references).

## YAML and JSON expansion · 2026-12-31

Reviewed 12 primary references: YAML 1.2.2 and legacy boolean resolution, RFC 8259 and RFC 7396, JSON Schema object and annotation docs, Python JSON, PyYAML and Kubernetes API/validation/secret guidance. Ten were retrieved directly and the two RFCs were opened through indexed web sources. No new candidate report of an exact scalar, schema or parser question was verified; these questions are therefore original documentation-based coverage, not attributed employer questions. [References](../interview-questions/build-tools-configuration.md#references).

## Builds and artifacts expansion · 2026-12-31

Opened [E47](INTERVIEW-EXPERIENCES.md#e47), a candidate account from an adjacent SDET role covering Maven lifecycle. Reviewed the official Maven lifecycle, dependency management, POM, reactor, Surefire, Failsafe, repository settings and deployment documentation; npm CI and lockfile docs, Gradle dependency locking and cache docs, SLSA and CycloneDX. Retrieved 22 official source URLs successfully; excluded two unavailable initial links and replaced the Maven publishing source with the official Deploy Plugin page. [References](../interview-questions/build-tools.md#references).

## DevOps fundamentals/SDLC expansion · 2026-12-31

Opened four additional candidate-account pages [E43–E46](INTERVIEW-EXPERIENCES.md#e43), including a campus role, a hiring-manager report and an aggregate listing. Confirmed themes of DevOps responsibilities, lifecycle, Agile, CI/CD and infrastructure as code, without reproducing an employer answer bank or inferring frequency.

Retrieved official DORA capability and metric guidance, Google SRE texts, AWS Well-Architected operational excellence guidance, the Agile Manifesto principles and NIST SSDF. The current DORA guide (updated January 2026) lists five software delivery measures; earlier model terminology is distinguished, including failed deployment recovery time rather than all-outage MTTR. [Technical source links](../interview-questions/devops-fundamentals.md#references). The actual exercise tests are synthetic, not claims about a real service.

## Git expansion · 2026-12-31

Opened four public accounts related to Git and DevOps: three new source entries [E40–E42](INTERVIEW-EXPERIENCES.md#e40), and the previously indexed [E22](INTERVIEW-EXPERIENCES.md#e22), which describes repository setup. Sources support themes including conflicts, fetch/pull and integration strategy; the new questions and incident narratives are independently composed. Glassdoor's aggregate page supplies one visible dated account. No interview frequency or company-wide practice inferred.

Retrieved each of the 52 distinct official Git/GitHub manual URLs used by the new prompts; the final set substitutes a command-line push-protection guide for the redundant secret-removal prompt. Cross-checked Git behavior and GitHub policy distinctions. GitHub feature availability depends on repository, organization and plan. [Technical source index](../interview-questions/git-concepts.md#references). The 18 local fixture checks are recorded in the [audit](TECHNICAL-AUDIT.md#git-expansion).

## Networking expansion · 2026-12-29

Opened eleven additional public sources [E29–E39](INTERVIEW-EXPERIENCES.md#e29), including three GeeksforGeeks accounts, four LeetCode posts and four Glassdoor pages. Some Glassdoor pages collect multiple experiences. These are themes, not a frequency ranking or verbatim employer questions. AmbitionBox was inaccessible during this revision.

- [AWS cloud support](INTERVIEW-EXPERIENCES.md#e29), [Newfold](INTERVIEW-EXPERIENCES.md#e30) and [Cisco](INTERVIEW-EXPERIENCES.md#e35) informed [link-layer reasoning](../interview-questions/networking-concepts.md#n112) and [subnet calculations](../interview-questions/networking-concepts.md#n116).
- [Production engineering](INTERVIEW-EXPERIENCES.md#e31) inspired a [tunnel size investigation](../interview-questions/networking-scenarios-and-tricky.md#n432). [Cisco SRE](INTERVIEW-EXPERIENCES.md#e32) informed the [reverse lookup discussion](../interview-questions/networking-concepts.md#n129).
- [eBay](INTERVIEW-EXPERIENCES.md#e33) and [Akamai](INTERVIEW-EXPERIENCES.md#e34) informed [QUIC](../interview-questions/networking-concepts.md#n321) and [steering choices](../interview-questions/networking-concepts.md#n220).
- [Network engineering listings](INTERVIEW-EXPERIENCES.md#e36) motivated the [BGP and OSPF comparison](../interview-questions/networking-concepts.md#n306). A [DevOps listing](INTERVIEW-EXPERIENCES.md#e37) inspired the [cross-VPC database investigation](../interview-questions/networking-scenarios-and-tricky.md#n408). Its topology, address ranges, evidence and resolution are independent examples.
- [Private access](INTERVIEW-EXPERIENCES.md#e38) and [Hyderabad listings](INTERVIEW-EXPERIENCES.md#e39) informed [split DNS](../interview-questions/networking-concepts.md#n218) and [subnet planning](../interview-questions/networking-concepts.md#n209).

Matched technical behavior to protocol RFCs, Linux manuals, BIND, IANA, AWS, OpenSSL, curl, NGINX, browser standards, gRPC, Docker, Kubernetes and Wireshark guidance. [Source index](../interview-questions/networking-concepts.md#references). The local checks cover a narrower environment than the production cases. [Validation scope](TECHNICAL-AUDIT.md#networking-expansion).

## Bash expansion · 2026-12-29

Reviewed seven additional public sources across LeetCode, GeeksforGeeks and Glassdoor. [E22 to E28](INTERVIEW-EXPERIENCES.md#e22) separate first-person accounts, format-only mentions and an aggregate listing. The exercises are original. These sources cannot establish interview frequency.

- [Fortinet report](INTERVIEW-EXPERIENCES.md#e22) and [process filter listing](INTERVIEW-EXPERIENCES.md#e26) → [host-health report](../interview-questions/bash-concepts.md#b227). The practice data and threshold were chosen for the exercise.
- [Amazon report](INTERVIEW-EXPERIENCES.md#e23) → [literal search](../interview-questions/bash-concepts.md#b125) and [option-like inputs](../interview-questions/bash-scenarios-and-tricky.md#b412).
- [Ascendeum listing](INTERVIEW-EXPERIENCES.md#e24) → [measurement units](../interview-questions/bash-concepts.md#b127) and [file ranking](../interview-questions/bash-concepts.md#b229).
- [Qualys](INTERVIEW-EXPERIENCES.md#e25) and [Zoho](INTERVIEW-EXPERIENCES.md#e27) informed the timed [labs](../interview-questions/bash-scenarios-and-tricky.md#labs). [Q2](INTERVIEW-EXPERIENCES.md#e28) mentions Bash as a subject.

Checked the Bash manual distributed through man7 and Debian, relevant Linux utility manuals, ShellCheck project guidance, Bats, curl, jq, OpenSSH, Jenkins, GitHub and HTTP documentation. The GNU Bash HTML pages tried in this pass and the AmbitionBox interview page could not be retrieved. No gated material or unverified question attribution was used. [Documentation index](../interview-questions/bash-concepts.md#references).

## Linux expansion · 2026-12-29

Reviewed nine additional public accounts [E13 to E21](INTERVIEW-EXPERIENCES.md#e13) across four LeetCode posts, three GeeksforGeeks reports and two Glassdoor pages. Deduplicated by account and URL. Used themes to choose prompts, then checked behavior against upstream and distribution documentation. These are separate forms of evidence. The examples are original.

- [E13](INTERVIEW-EXPERIENCES.md#e13) → [fleet kernel rollout](../interview-questions/linux-concepts.md#l324).
- [E15](INTERVIEW-EXPERIENCES.md#e15) → [PID 1](../interview-questions/linux-concepts.md#l209) and [file transfer](../interview-questions/linux-concepts.md#l229).
- [E19](INTERVIEW-EXPERIENCES.md#e19) → distinguish [inode exhaustion](../interview-questions/linux-scenarios-and-tricky.md#l404), [quota](../interview-questions/linux-scenarios-and-tricky.md#l420) and [file attributes](../interview-questions/linux-scenarios-and-tricky.md#l421). These are practice branches, not an asserted employer answer key.
- [E21](INTERVIEW-EXPERIENCES.md#e21) → [inode identity](../interview-questions/linux-concepts.md#l112) and [CPU by thread](../interview-questions/linux-concepts.md#l214).

Reviewed Linux manual pages, procfs, cgroup v2 and memory documentation, systemd manuals, OpenSSH, Debian, Ubuntu, GNU binutils and Microsoft WSL guidance. [Reference index](../interview-questions/linux-concepts.md#references). Version-sensitive behavior must be checked against the actual machine.

## Trace examples

- [E5](INTERVIEW-EXPERIENCES.md#e5) motivated [background jobs](../interview-questions/bash-concepts.md#b106), [subnet reasoning](../interview-questions/networking-concepts.md#n104) and [large-log aggregation](../interview-questions/bash-concepts.md#b304).
- [E8](INTERVIEW-EXPERIENCES.md#e8) informed [service health](../interview-questions/linux-concepts.md#l106) and [filesystem capacity](../interview-questions/linux-concepts.md#l105).
- [E1](INTERVIEW-EXPERIENCES.md#e1) describes Git topics. [Merge versus rebase](../interview-questions/git-concepts.md#g201) is an independently composed follow-up.
- [E2](INTERVIEW-EXPERIENCES.md#e2) describes Bash output reasoning. The [false green build](../interview-questions/bash-scenarios-and-tricky.md#b402) is a new practice scenario.

## Research limits

The reviewed accounts are a convenience sample across roles and years. Public access varies. A topic absent from the sample can still be operationally important. When a source or product changes, record the revised version and repeat the relevant checks.
