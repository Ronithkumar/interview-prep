# Technical audit · through 2026-12-31

[Home](../README.md) · [Known limits](KNOWN-LIMITATIONS.md) · [Research method](RESEARCH-LOG.md)

## Platform engineering expansion

Reviewed 2026-12-31 from main 9d621996733420ceffab06647ece558e6526c6f6. Preserved five prior prompts and legacy entry links. Added 35 primary prompts: 8 Basic, 11 Intermediate, 5 Advanced, 8 scenarios and 8 tricky.

PASS: 40 unique IDs, all 19 source keys resolved and used, complete topic grouping and row schemas, eight bash syntax checks. PASS: four offline synthetic labs (16 checks): stable retry identity, tenant scope/quota, outcome interpretation, and preservation of consumer customization. No cloud, Backstage, Kubernetes, Crossplane, real authorization, actual provisioning or deployment was executed.

## Deployment strategies expansion

Reviewed 2026-12-31 from main feb1c3fd2f28d85374d023438b296af29634a304. Preserved five prior prompts and legacy entry links. Added 41 primary prompts: 8 Basic, 12 Intermediate, 6 Advanced, 10 scenarios and 10 tricky.

PASS: 46 unique IDs, complete groups, source keys and row schema; 10 Bash syntax checks, 8 local print/arithmetic execution checks. PASS: rolling count limits (3), illustrative route gate conditions (5), rollback preconditions model (4), additive contract compatibility (3). 15 offline assertions. Actual local outputs: DP401: relative change: 2.0 absolute points: 0.2 | DP404: Inspect per-version connection counts; session store compatibility; deregistration delay; shutdown timeline | DP405: observed weight: 2.0 percent | DP406: Check candidate and stable eligible request totals; query result state; provider readiness; analysis thresholds | DP407: Check schema phase; stable/candidate compatibility; transaction invariants; migration progress; owner-approved recovery | DP408: Identify shadow write path and affected operation keys; stop authorized exposure; reconcile via data owner | DP409: headroom: -200 | DP410: Check producer revision; old/new consumer contracts; delayed messages; compatibility and business recovery. Kubectl probes syntax checked but never executed; no actual cluster, load balancer, traffic or data operations performed.

## System design expansion

Reviewed 2026-12-31 from main 6e413af1d1c80dffa090c4a75f267400694e7b7e. Preserved five prior prompts and legacy entry links. Added 38 primary prompts: 12 Basic, 11 Intermediate, 5 Advanced, 8 scenarios and 7 tricky.

Five local synthetic queue growth, drain and failure-domain capacity checks. No network, cloud resources, application implementation, external messages, payments, real data or load generation. Previous app-design fixture superseded by operational capacity-only fixture.

## Nginx and reverse proxies expansion

Reviewed 2026-12-31 from main ad8687def1c035f90c755effff1879669260aa66. Preserved five prior prompts and legacy entry links. Added 27 primary prompts: 8 Basic, 8 Intermediate, 4 Advanced, 7 scenarios and 5 tricky.

Nine local synthetic URI-prefix, timeout classification and retry-contract assertions passed. Nginx binary unavailable; no real proxy routing, TLS, backend request, application mutation or live upstream tested. The simplified arithmetic/decisions are not server implementation tests.

## Python for DevOps expansion

Reviewed 2026-12-31 from main 956fcba5bb3378d785cfe1b1738b123a5fc21339. Preserved five prior prompts and legacy entry links. Added 57 primary prompts: 10 Basic, 20 Intermediate, 7 Advanced, 12 scenarios and 13 tricky.

PASS: 62 unique IDs, full groups/source keys/row schema, 12 Bash syntax and harmless local execution checks. Python standard-library unittest suite: 12 tests passed, including subprocess success/failure/timeout, mock pagination/partial failure, local temp file replacement, idempotency and UTC conversion. Actual scenario output: PY401: 123 | PY402: /opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3; 3.12.16; /workspace/scratch/b4e1a9cb98e8 | PY403: Counter({'ERROR': 2, 'INFO': 1}) | PY404: ['a', 'b'] | PY405: reconcile, do not duplicate | PY406: planned waits (seconds): [1, 2, 4, 8] | PY407: new | PY408: {'svc': 'enabled'} | PY409: returncode: 7 | PY410: {'status': 200} | PY411: 2026-01-01T04:30:00+00:00 | PY412: ['report.txt']. No real HTTP requests, AWS SDK calls, YAML third-party package execution, production changes, concurrency/load or process-tree tests performed.

## FinOps and cloud cost expansion

Reviewed 2026-12-31 from main b418ba1343a33237737f6097cec4cce62e95c93e. Preserved five prior prompts and legacy entry links. Added 38 primary prompts: 12 Basic, 11 Intermediate, 4 Advanced, 9 scenarios and 7 tricky.

Python fictional arithmetic passed: PASS cost per successful request 0.10 -> 0.05 fictional units despite higher total; PASS synthetic commitment utilization 75%; PASS synthetic eligible usage coverage 40%; PASS separate consumption and rate savings total 36 fictional units; PASS sample NAT total 90 fictional units; not AWS pricing. Unique IDs, complete grouping and source keys validated. No cloud resources, accounts, invoices or actual spending were accessed or modified.

## Databases expansion

Reviewed 2026-12-31 from main fc17c2b77672c6c08abd5865ca8e73ce24602dcb. Preserved five prior prompts and legacy entry links. Added 45 primary prompts: 10 Basic, 12 Intermediate, 6 Advanced, 12 scenarios and 10 tricky.

PASS: 14 offline fixture assertions across four labs. PASS: 12 bash syntax checks for print-only SQL probes. PASS: unique IDs, row schema, group coverage, original five prompts and source key resolution. SQLite in-memory only; PostgreSQL probes are illustrative, checked for documented semantics but not executed. No external databases, credentials, production data, DDL, live queries or GitHub writes.

## Backups and disaster recovery expansion

Reviewed 2026-12-31 from main 54b1e5f5ab4218d94f931b98c24f574bdc32d955. Preserved five prior prompts and legacy entry links. Added 37 primary prompts: 9 Basic, 11 Intermediate, 5 Advanced, 8 scenarios and 9 tricky.

PASS: 42 unique IDs, 20 official source keys referenced, exact group allocation, row schema and source key resolution; eight bash syntax checks. PASS: Python 3 standard-library offline exercises: recovery time/point arithmetic (4), recovery point selection (4), SHA-256 fixture integrity (3), cross-store invariant checks (4): 15 assertions. No cloud or production command, actual service restore, failover, attack simulation, load testing or state change executed.

## Availability and scalability expansion

Reviewed 2026-12-31 from main 9de51df524441f647d18b526490c160ca8ea79c6. Preserved five prior prompts and legacy entry links. Added 39 primary prompts: 11 Basic, 11 Intermediate, 5 Advanced, 9 scenarios and 8 tricky.

Local Python synthetic math checks: PASS one-zone-loss capacity 400 rps; below 500 rps demand; PASS three layers with three attempts each: 27 worst-case downstream attempts; PASS ideal backlog drain 12 seconds; PASS time-based 30-day 99.9% unavailable budget 43.2 min; PASS request-based success 99% for 9900/10000. Unique IDs, complete group coverage and source references checked. No live testing, actual traffic or infrastructure modification.

## Incident management and RCA expansion

Reviewed 2026-12-31 from main 26daa236c409d193afcb7a55d15d83ffa345ce3f. Preserved five prior prompts and legacy entry links. Added 50 primary prompts: 8 Basic, 17 Intermediate, 6 Advanced, 12 scenarios and 12 tricky.

PASS: 55 unique IDs, complete groups, source keys and row schema; 12 Bash syntax checks. PASS: synthetic timeline intervals (5), handoff checklist (4), closure criteria (6), corrective action checklist (3); 18 offline assertions. No production diagnosis, network, incident communications, rollback, recovery or security operations performed.

## Secrets and certificates expansion

Reviewed 2026-12-31 from main 41e74b8e6e1f8f1dfb2260a01f8e3fb7a194975a. Preserved five prior prompts and legacy entry links. Added 40 primary prompts: 13 Basic, 12 Intermediate, 4 Advanced, 9 scenarios and 7 tricky.

Local Python + OpenSSL OpenSSL 3.5.10 1 Dec 2026 (Library: OpenSSL 3.5.10 1 Dec 2026): PASS base64 reversible; PASS trusted fixture and correct hostname; PASS wrong hostname rejected and certificate valid for next hour; PASS private temporary files removed. Group and source key checks passed. No real credentials, live network, trust store modifications or external changes.

## OpenTelemetry expansion

Reviewed 2026-12-31 from main fb0180bffc7712ccc4f3e88f97fbe89884a63e5f. Preserved five prior prompts and legacy entry links. Added 52 primary prompts: 8 Basic, 18 Intermediate, 7 Advanced, 12 scenarios and 12 tricky.

PASS: 57 unique IDs, complete groups/source keys/row schema; 12 Bash syntax checks. PASS: W3C v00 basic traceparent (4), synthetic pipeline activation (4), routing/cardinality/allowlist (5), bounded queue (4). 17 offline assertions. No real SDK, Collector, OTLP transport, backend, privacy processor or networking tested. Internal metrics and config validation commands were syntax-checked only.

## DevSecOps expansion

Reviewed 2026-12-31 from main 73179828587922900795d523f8fb2396f578d1f8. Preserved five prior prompts and legacy entry links. Added 40 primary prompts: 12 Basic, 12 Intermediate, 4 Advanced, 9 scenarios and 8 tricky.

Offline Python fixture passed: PASS exact artifact digest mismatch detected; PASS exception scope and expiry; PASS failed scan, wrong digest, blocked finding cannot pass; PASS synthetic inventory match. Unique IDs, group coverage and source references validated. No real scan, actual secrets, network requests or production changes.

## SRE expansion

Reviewed 2026-12-31 from main bdc28979b2361eea7ea92c26966c1afada3ac9f6. Preserved five prior prompts and legacy entry links. Added 51 primary prompts: 8 Basic, 17 Intermediate, 7 Advanced, 12 scenarios and 12 tricky.

PASS: 56 unique IDs, complete groups, source key resolution, row schema; 12 bash syntax checks. PASS: event-budget boundaries, no-data and weighted aggregation (6); burn rates and time-based allowance (6); example multi-window alert (5); independent dependency model and toil arithmetic (2). Total 19 offline assertions. PromQL examples are illustrative and were not parsed or executed against a server. No production queries, load, alert modifications or deployments.

## Log aggregation expansion

Reviewed 2026-12-31 from main 508285fd5bc70a8e97d4dc1164889dce8786d186. Preserved five prior prompts and legacy entry links. Added 32 primary prompts: 10 Basic, 9 Intermediate, 4 Advanced, 8 scenarios and 6 tricky.

Nine local synthetic assertions passed for JSON fields, stable label combinations, removal of synthetic secret field, query scope, first missing marker stage and duplicate counting. No actual log collector, Loki/Elastic backend, query engine, credentials, customer logs or live events accessed; tests are not proof of delivery or complete redaction semantics.

## AWS delivery services expansion

Reviewed 2026-12-31 from main 1f3f4cc374f362e8a38ae012460f4f9d21ebf3cc. Preserved five prior prompts and legacy entry links. Added 60 primary prompts: 8 Basic, 19 Intermediate, 7 Advanced, 17 scenarios and 14 tricky.

PASS: unique IDs, complete topic groups, source key resolution and row schema (65); Bash syntax (17). PASS: EC2 archive root and hook path checks (3); ECS default provider artifact distinction (4); retry planning checks (6); failure boundary checks including post-deployment regression (5). Total 18 offline assertions. AWS CLI was unavailable; no AWS calls, hosts, real YAML parsing, deployment, billing or IAM tests were performed.

## Grafana expansion

Reviewed 2026-12-31 from main 29aa4b9bb08e98cb341924408398fb8cac8d6030. Preserved five prior prompts and legacy entry links. Added 26 primary prompts: 8 Basic, 8 Intermediate, 3 Advanced, 7 scenarios and 5 tricky.

Eight synthetic Python assertions passed distinguishing raw/missing/flat display and error ratio/percentage cases. The fixture illustrates arithmetic and diagnostic branching, not actual Grafana or Prometheus query/transform behavior. No dashboards, datasource endpoints, alerts or notifications accessed in the fixture.

## AWS CloudWatch and CloudTrail expansion

Reviewed 2026-12-31 from main 1a671ad15d7b575cf4da6d90a4d8428ae867e842. Preserved five prior prompts and legacy entry links. Added 61 primary prompts: 8 Basic, 20 Intermediate, 7 Advanced, 17 scenarios and 14 tricky.

Python 3 fixture: 16 synthetic assertions across 4 labs. All 17 scenario command sequences parsed with bash -n (syntax-only; never executed). AWS CLI and CloudWatch agent unavailable in this environment; no AWS account, metrics, alarms, log groups, audit trails, SNS topics or resources accessed or modified. No live AWS behavior, query execution, permissions or deliveries tested. Synthetic fixtures intentionally do not emulate AWS algorithms or APIs.

## Prometheus expansion

Reviewed 2026-12-31 from main 2c6418ffd3e4b03efa02cffbe0e678306e638bdd. Preserved five prior prompts and legacy entry links. Added 36 primary prompts: 10 Basic, 10 Intermediate, 6 Advanced, 9 scenarios and 6 tricky.

Eleven synthetic Python assertions passed for simplified counter increases/reset, weighted error ratio including zero denominator and missing/failed/no-traffic telemetry cases. Fixture is not PromQL rate/extrapolation, actual query engine, Alertmanager or real receiver test. Prometheus/promtool absent; no monitoring endpoints, exporters, pages or live data contacted.

## GitOps and Argo CD expansion

Reviewed 2026-12-31 from main fffca12c232e7df9fc5d8746b0bbd2f3a842048f. Preserved five prior prompts and legacy entry links. Added 34 primary prompts: 9 Basic, 10 Intermediate, 6 Advanced, 8 scenarios and 6 tricky.

Ten synthetic Python assertions passed for desired/live comparison, deletion candidates restricted to fictional tracked resources and independent sync/health/smoke/authorization gates. This is an illustrative local model, not the Argo CD controller or Kubernetes API. Argo CD and kubectl binaries unavailable; no live clusters, repo credentials, sync, prune, rollout or resource changes exercised.

## Ansible expansion

Reviewed 2026-12-31 from main b891f87379f980db6f6a740913e3ad6e72f0d0a0. Preserved five prior prompts and legacy entry links. Added 38 primary prompts: 10 Basic, 11 Intermediate, 6 Advanced, 9 scenarios and 7 tricky.

Nine local synthetic assertions passed for a temporary file's convergence and actual changes, approved fictional inventory set, and two batch sizes. The fixture does not run Ansible modules, Jinja templates, variable precedence or handler behavior. Ansible/playbook binaries are unavailable, no managed hosts, SSH, cloud or privileges accessed or changed.

## AWS RDS and Aurora expansion

Reviewed 2026-12-31 from main 9fd438c60424040b8c4e267a8b8538e7805d64c8. Preserved five prior prompts and legacy entry links. Added 64 primary prompts: 12 Basic, 15 Intermediate, 9 Advanced, 18 scenarios and 15 tricky.

Sixteen local synthetic assertions passed: deployment distinctions, connection pool budget, diagnostic driver error classification, replica consistency and eligible recovery timestamps. All 18 describe-only probe snippets syntax checked with bash -n; no CLI, database queries, AWS API calls or resource changes. The fixture is not a live AWS or database model. Two other paper labs were not independently executed.

## AWS ECR, ECS and EKS expansion

Reviewed 2026-12-31 from main 1bc1e322af657518095685e0836ff63782c9065e. Preserved five prior prompts and legacy entry links. Added 62 primary prompts: 8 Basic, 21 Intermediate, 7 Advanced, 17 scenarios and 14 tricky.

Python 3 fixture: 17 synthetic assertions across three labs. All 17 scenario command sequences parsed with bash -n syntax-only. AWS CLI and kubectl not available in this environment; no AWS account, images, tasks, Pods, workloads, endpoints, credentials or infrastructure accessed or modified. No actual AWS IAM evaluation, image pull, deployment, routing or network test was performed. CLI/kubectl examples are documentation-based and not runtime tested.

## Helm expansion

Reviewed 2026-12-31 from main 60bd3c7b6f9684317e3ac50a48182af23ca55540. Preserved five prior prompts and legacy entry links. Added 60 primary prompts: 15 Basic, 15 Intermediate, 8 Advanced, 13 scenarios and 14 tricky.

12 offline synthetic checks passed. Actual stdout:

replicas: 2
replicas: 3
replicas: 4
replicas: 3
replicas: 5
review: eligible for further review
review: hold: context
review: hold: namespace
review: hold: release
review: hold: active writer
review: hold: data compatibility
review: hold: hooks
12 synthetic assertions passed; no Helm, kubectl or cluster calls.

Structural validation: 65 unique question IDs, all grouped once, every source key resolves. Helm and kubectl absent; no real rendering, hooks, Kubernetes API or cluster testing.

## Container internals expansion

Reviewed 2026-12-31 from main b81ac88e0237b14336bb5b3828d5d996b91fbd1e. Preserved five prior prompts and legacy entry links. Added 32 primary prompts: 8 Basic, 10 Intermediate, 5 Advanced, 8 scenarios and 6 tricky.

Ten local synthetic quota/counter/evidence assertions passed. Read /proc/self/cgroup, observed unified entry 0::/, and observed namespace links for self; /sys/fs/cgroup was unavailable, so no actual controller limit, usage, pressure or throttling was tested. Docker CLI absent in this workspace; no container, cgroup mutation, resource pressure or privileged operation executed.

## AWS Route 53 and CloudFront expansion

Reviewed 2026-12-31 from main d5093ea121b8a6005d02efc1646ad2f86307c876. Preserved five prior prompts and legacy entry links. Added 64 primary prompts: 12 Basic, 15 Intermediate, 9 Advanced, 18 scenarios and 15 tricky.

Seventeen offline synthetic assertions passed; local fixture illustrates prior TTL, ordinary two-record failover, ordered behavior matching, cache-key inputs and release identity. Simplified model does not implement real DNS or CloudFront routing/cache. All 18 probe snippets passed bash -n syntax validation; no live AWS, DNS or curl calls. Two design tabletop labs are documented, not independently executed.

## Terraform expansion

Reviewed 2026-12-31 from main c7c3845878c3fb194abb2ccd8f9c2e46e2635737. Preserved five prior prompts and legacy entry links. Added 69 primary prompts: 16 Basic, 16 Intermediate, 10 Advanced, 15 scenarios and 17 tricky.

12 offline synthetic assertions passed. Actual stdout:

plan: eligible for review
plan: eligible for review
plan: hold: destructive action
plan: hold: destructive action
plan: eligible for review
plan: hold: target
plan: hold: stale state
address migration: verified mapping, wrong identity, occupied destination, missing source, unchanged original
12 synthetic assertions passed; no Terraform binary or cloud calls.

Structural validation: 74 unique IDs, all grouped once, source keys resolve. Terraform binary not installed; no real Terraform plan execution, remote state, provider calls or cloud provisioning.

## AWS load balancing and Auto Scaling expansion

Reviewed 2026-12-31 from main acbf753dd69cb9ec94a56a327a1ad8f80212d078. Preserved five prior prompts and legacy entry links. Added 56 primary prompts: 7 Basic, 17 Intermediate, 8 Advanced, 15 scenarios and 14 tricky.

Python 3 fixture: 15 synthetic assertions across three labs. All 15 incident command sequences parsed with bash -n (syntax-only; no command execution). AWS CLI unavailable and no AWS account, resources, credentials or endpoints accessed. No live AWS behavior, permissions, deployment, network paths, performance or costs tested; model checks limited reasoning branches only.

## AWS S3 expansion

Reviewed 2026-12-31 from main 2fd0941c66ee27cfe0e76727da8f97e7dafb2c97. Preserved five prior prompts and legacy entry links. Added 65 primary prompts: 14 Basic, 15 Intermediate, 8 Advanced, 18 scenarios and 15 tricky.

Seventeen offline synthetic assertions passed: object read authorization/status examples, prefix match and case sensitivity, version deletion and prior version hints, archive restore, presigned credential time and same-key event ordering. The fixture does not implement full IAM policy evaluation or live S3 behavior. All 18 metadata-only command snippets passed bash -n (syntax only). No AWS CLI/API, credentials, persistent resources, access changes or billing operations. Two additional tabletop labs described, not live-tested.

## AWS foundations expansion

Reviewed 2026-12-31 from main 32fc020506cd401e5faf0cc7050194a4878cf9d6. Preserved five prior prompts and legacy entry links. Added 56 primary prompts: 13 Basic, 14 Intermediate, 8 Advanced, 12 scenarios and 14 tricky.

12 local synthetic assertions passed. Actual stdout:

context: eligible for review
context: hold: account
context: hold: region
context: hold: role
context: hold: resource
context: hold: region
recovery: eligible for further checks
recovery: hold: capacity
recovery: hold: RPO
recovery: hold: RTO
recovery: invalid
recovery: eligible for further checks
12 synthetic assertions passed; no AWS calls made.

Structural validation: 61 unique IDs, 61 grouped rows, all source keys resolve. No AWS calls or real cloud testing.

## AWS EC2, EBS and AMIs expansion

Reviewed 2026-12-31 from main 59f6d958d8055c11da289d42808d525d4f8a2790. Preserved five prior prompts and legacy entry links. Added 78 primary prompts: 12 Basic, 24 Intermediate, 10 Advanced, 19 scenarios and 18 tricky.

Python 3 fixture: 15 synthetic assertions across three offline labs. All 19 incident command sequences parsed using bash -n (syntax-only, never executed). AWS CLI unavailable and no AWS account/instances/volumes were accessed, provisioned or modified. All AWS outputs and cloud operations remain documentation-based and untested in a real environment. The fixture models limited diagnosis gates only, not actual AWS service behavior.

## AWS VPC expansion

Reviewed 2026-12-31 from main b7fd08c536c93069429f1382a6ca96605a7c4d77. Preserved five prior prompts and legacy entry links. Added 61 primary prompts: 13 Basic, 14 Intermediate, 8 Advanced, 17 scenarios and 14 tricky.

Re-ran 16 offline synthetic assertions: unique longest-prefix routes, local/specific blackhole and IPv6 route cases, ordered TCP ACL checks, normal /24 and /28 capacity, overlap, flow-log reasoning, and explicit rejection of unmodeled equal-prefix ties. All 17 describe-only example command snippets passed bash -n; no AWS API was executed. The examples do not implement complete AWS routing, SG stateful behavior or reachability. Two tabletop labs described but not independently executed. No live resources, credentials, billing or network changes.

## AWS IAM expansion

Reviewed 2026-12-31 from main e8348e394465467e3e8ecc5184b37da335990598. Preserved five prior prompts and legacy entry links. Added 79 primary prompts: 19 Basic, 15 Intermediate, 12 Advanced, 18 scenarios and 20 tricky.

18 local synthetic fixtures passed (13 decision-flag cases + five exact action/ARN-pattern cases). No AWS calls and no full IAM simulator. Actual stdout: identity allow: allow
no grant: deny
boundary is not grant: deny
explicit deny wins: deny
organization excludes: deny
identity grant exceeds boundary: deny
session restriction: deny
direct session grant: allow
direct session explicit deny: deny
grant to role instead of session: deny
cross account only source allows: deny
cross account only destination allows: deny
cross account both allow: allow
s3:ListBucket scope check: True
s3:ListBucket scope check: False
s3:GetObject scope check: True
s3:GetObject scope check: False
s3:DeleteObject scope check: False
18 synthetic checks passed; no AWS calls made 84 unique IDs, each grouped once; all source keys resolve; 47 unique official AWS URLs checked.

## Kubernetes expansion

Reviewed 2026-12-31 from main f4faa9eeebe932bb2ca4b6e9fe3d14abbd7ef4d5. Preserved five prior prompts and legacy entry links. Added 96 primary prompts: 12 Basic, 31 Intermediate, 14 Advanced, 23 scenarios and 21 tricky.

Offline Python 3/PyYAML fixture: 11 assertions across three synthetic labs; simple Service label/readiness and named-port selection, resource-fit exercise and diagnostic classification. No live Kubernetes cluster, kubectl, Docker or kind available. No claims of live deployment, network policy enforcement, actual scheduler behavior, real storage provisioning, HPA, rollout or etcd recovery testing. Prior Kubernetes production guide remains unchanged; new cards augment it.

## Docker expansion

Reviewed 2026-12-31 from main 46cd0b09ac93b228d0fd97268bf1c9512f101e44. Preserved five prior prompts and legacy entry links. Added 87 primary prompts: 25 Basic, 19 Intermediate, 9 Advanced, 20 scenarios and 19 tricky.

Re-ran the supplied Python fixture: 13 synthetic assertions for exits/OOM evidence, artifact digest, mounted dataset and publish mappings. All 20 incident probe command blocks passed bash -n (syntax check only; no Docker CLI calls). No Docker or Podman executable was installed; live Engine/BuildKit/Compose labs not executed. Prior Docker production guide and anchors remain unchanged; new incident cards appended. No AWS, registry, production host or real application operations.

## GitHub Actions expansion

Reviewed 2026-12-31 from main 2f71dd6fa51be0ceb22e79bdbf59b4d350734f8b. Preserved five prior prompts and legacy entry links. Added 37 primary prompts: 8 Basic, 10 Intermediate, 7 Advanced, 10 scenarios and 7 tricky.

The synthetic local PyYAML BaseLoader fixture examined event mapping, permissions, job dependency and environment fields; custom graph checks rejected unknown and cyclic dependencies. A fixed shell program received a contributor-controlled synthetic string through an environment value and returned it literally. This is a limited local structural and data-handling check, not a full Actions schema, scheduler, expression interpreter, GitHub-hosted runner or authorization validation. Third lab not executed. No workflow run, deployment, token exchange, real secret or external credential operation occurred.

## Jenkins expansion

Reviewed 2026-12-31 from main 0bdd1c8dfb9c0493fa64c358339063a6f0f6f98b. Preserved five prior prompts and legacy entry links. Added 88 primary prompts: 21 Basic, 19 Intermediate, 12 Advanced, 22 scenarios and 19 tricky.

10 synthetic checks executed: bash status 0 for false followed by successful printf, 1 with set -e; 4 synthetic queue classifiers; 4 synthetic digest/test-evidence release gates. Actual stdout: shell status: 0; shell status: 1; check label eligibility; inspect provisioning or remoting; check capacity or blocked executors; inspect additional queue constraints; eligible for further checks; blocked: digest mismatch; blocked: missing or failed test evidence; blocked: missing or failed test evidence; 10 synthetic checks passed; no real Jenkins behavior executed. No Jenkins CLI/controller present in workspace. Jenkins DSL and live agent/credential/deployment behavior reviewed against official docs; not executed. 93 unique IDs, grouped exactly once; every reference key exists; 39 unique official reference URLs.

## CI/CD expansion

Reviewed 2026-12-31 from main 3d5e57822ee294a43dff9e2f51e55a44ffd0eae3. Retained all five former prompts, original chapter filename and former links. Added 44 original prompts, yielding ten Basic, 11 Intermediate, eight Advanced, 12 scenarios and eight tricky questions. Reviewed 17 official sources and opened candidate accounts [E1](INTERVIEW-EXPERIENCES.md#e1) and [E48](INTERVIEW-EXPERIENCES.md#e48).

The synthetic fixture passed 11 assertions: one eligible gate, and blocks for mismatched digest, stale target, missing approval, skipped test and missing required check. Canary examples halted on excessive errors, allowed further checks in the passing example, held on sparse or absent samples and rejected invalid counts. These are illustrative policy mechanics; they are not a live deployment controller, atomic update or statistical model. No hosted CI, real credential use, production traffic, migration or rollback was executed. The fourth lab is a tabletop not independently facilitated.

## YAML and JSON expansion

Reviewed 2026-12-31 based on main c1e49b353ac69535b77aea3d5b0dcd3bdbe93c4f. Retained all five focused prompts, former filename and legacy section anchors. Added 27 original questions: resulting six Basic, eight Intermediate, six Advanced, seven scenarios and five tricky questions. Reviewed 12 primary references; no exact candidate question evidence was claimed.

The synthetic fixture ran under PyYAML 6.0.3 and jsonschema 4.26.0. SafeLoader resolved plain yes to boolean true and 0012 to integer 10, while quoted 0012 remained a string. Literal/folded block scalars differed in newline structure. The sample strict loaders rejected duplicate keys and strict JSON rejected NaN. The Draft 2020-12 schema accepted an integer, rejected a string, null and an unexpected field and did not insert the optional default. The sample YAML loader intentionally assumes string-keyed configurations and does not implement denial-of-service mitigation or merge-key support. There were no real secrets, live cluster or external API calls in this fixture.

## Builds and artifacts expansion

Reviewed 2026-12-31, starting from main 54f3d37003936a556dbb937b40dd777683059f46. Preserved the five original focused question prompts, former filename, and legacy section anchors with updated spoken answers. Added 34 new primary prompts, totaling eight Basic, nine Intermediate, seven Advanced, nine scenarios and six tricky questions.

The 22 successfully retrieved official sources cover Maven semantics, Maven plugin configuration, Gradle dependency versions and caching, npm lockfile behavior and provenance/SBOM. The adjacent [SDET candidate report](INTERVIEW-EXPERIENCES.md#e47) supports a lifecycle theme; it does not indicate DevOps interview frequency.

The local Python fixture demonstrated deterministic ZIP bytes for fixed inputs; changed metadata and changed payload each produced a different digest. Under npm 11.21.3, an offline no-dependency npm ci with a generated lockfile passed without changing that lockfile; the changed manifest was rejected and the lock remained unchanged. The fixture does not assert the specific rejection code. No registry traffic, remote publishing or real credential injection was used. Maven, Gradle and the JDK jar utility were unavailable, so their commands were checked against documentation and the test-gate lab remains unexecuted.

## DevOps fundamentals expansion

Reviewed 2026-12-31. Baseline was main 1d3b6241f7f3817a73d633df0e5f714c099efded. Preserved the five exact focused prompts and original answer content, while moving the applied practice into its own file. Retained the former concept filename and legacy section anchors. Added 47 original primary prompts, yielding 12 Basic, 12 Intermediate, nine Advanced, 11 scenarios and eight tricky questions. All scenarios have matching operational incident cards. The 11 new cards use explicit evidence fields and risk/remediation boundaries instead of fictitious vendor APIs.

Opened four candidate accounts [E43–E46](INTERVIEW-EXPERIENCES.md#e43), and checked DORA capabilities and current five-metric guide, Google SRE, AWS Well-Architected, NIST SSDF and Agile Manifesto references. Interview accounts indicate themes only. The guide distinguishes failed deployment recovery time from broader operational outage metrics and avoids individual rankings.

The synthetic delivery fixture confirms 20 deployments in 5 days, median commit-to-production time 105 minutes, 3/20 = 15% change fail rate, 5/20 = 25% deployment rework, and median failed deployment recovery time 60 minutes. A zero eligible denominator is undefined. Value-stream arithmetic verifies 105 minutes active plus 600 minutes waiting = 705 minutes total, with a 360-minute largest wait. Tests exercised fictional records only. The third lab is a tabletop exercise and has not been independently facilitated.

No production data, real incident record, deployment approval, security exception, organizational outcome or live delivery pipeline was tested. The documentation checker and whitespace validation were rerun before publication.

## Git expansion

Reviewed 2026-12-31.

Baseline: the merged topic-first layout at a4ece0154be8b80bfa6768bd3bd5aee3887d4c43. Retained the 32 earlier question IDs, exact question prompts, answers, technical references, seven incident cards and three labs. Added 82 original prompts: 15 Basic, 19 Intermediate, 15 Advanced, 17 scenarios and 16 tricky questions. The resulting 114 questions contain 69 concepts, 24 scenarios and 21 tricky questions; five added labs bring Git to eight. All new questions use the same visible, topic-first reading pattern. Duplicate topics were differentiated by decision or evidence (for example, commit identity versus tag identity; a previously pushed secret versus a blocked push).

Opened [E40–E42](INTERVIEW-EXPERIENCES.md#e40) and previously indexed [E22](INTERVIEW-EXPERIENCES.md#e22). Retrieved each of the 52 distinct new-source destinations and the replacement push-protection reference after rewriting the duplicate item. This is source retrieval and author review, not independent technical certification. GitHub pages describe current features and their access limitations; the installed Git version may differ.

18 offline fixture checks passed under Git 2.56.1. Temporary repositories contained only synthetic data and used a controlled configuration:

- Staged and unstaged changes showed MM; separate diffs differed, and unstaging preserved the working edit.
- An empty tracked diff coexisted with an untracked file; clean dry-runs with and without ignored paths had the expected selection. No cleanup command was executed with destructive flags against user data.
- An annotated tag had a distinct object and peeled to its known commit.
- A squash merge preserved patch content without the prior feature commit in main ancestry; branch --contains did not treat the squash as ancestry.
- A new linked worktree matched its intended tip; checking out an already occupied branch normally failed.
- A conflicted stash pop returned failure and preserved the stash.
- Sparse checkout omitted an excluded file while its exact path remained present in the commit tree.
- A local file-URL shallow clone was shallow and had one visible commit. A complete bundle verified and fsck passed on the synthetic repository.

No hosted GitHub merge queue, external remote credential, signing service, production runner, secret-scanning event or deployment was exercised. All production scenarios remain reasoned examples. Repository-wide offline checks passed: 80 Markdown files, 2,639 local links, 589 distinct external destinations, 769 primary prompts, 119 expanded scenarios, 41 focused rounds, and all 186 Bash fences parsed with bash -n. Git diff --check passed. The 49 new concept answers average approximately 71 words (59–77), allowing a roughly 30–40-second spoken response depending on pace; follow-ups are separate. Existing technical limits still apply.

## Reading-layout revision · 2026-12-31 (offline review)

Baseline: main commit afabbae6f9aaca43a790eeae04b7f215bfa233df. No remote commits or branches were created during this review. Reordered Linux, Bash, Networking and Git study files by cohesive topics, preserving 482 expanded questions and all 102 corresponding incident cases. All 41 focused rounds and nine production cheatsheets remain unchanged.

- Verified a one-to-one mapping between every prior expanded question ID and an explicit lowercase anchor; no question prompt was removed or duplicated. All original answer paragraphs, pre-answer code examples and external source URLs were retained. Existing priority/evidence labels are compact reference footers.
- Updated the offline checker to recognize these explicit anchors and question headings while retaining support for the previous heading convention.
- Re-ran the repository-wide offline docs checker and whitespace checks. All 687 primary prompts, 169 Bash fences and 562 external destinations remain. Existing lab fixtures, scope and prior test results were not changed.
- A nine-page mobile PDF rendering of the first two Linux topics was visually inspected. This is a restructure, not a new technical execution pass or new source retrieval. Existing cloud, orchestration, systemd and production-testing limitations remain. No claim of independent peer review or live validation is made.

## Networking expansion

Started at main `37e5fb6`. Compared the previous 34 IDs and prompts and all technical URLs against the three revised Networking files. Retained them and added 131 primary questions. The [coverage matrix](COVERAGE-MATRIX.md) maps skills to individual examples.

- Counted 35 Basic, 35 Intermediate, 30 Advanced, 35 scenarios and 30 tricky questions. All 165 have a follow-up. The 62 priority cues, nine labs and 35 matching incident cards are excluded from that count. Across the repository there are 687 primary prompts including 143 incidents.
- The offline checker found 80 Markdown files, 3,350 local links and 562 distinct external URLs. Checked IDs, prompt duplicates, heading links, category placement and the pairing of scenarios with incident cards. All 169 Bash blocks (159 distinct) parsed with `bash -n`. Parsing does not test a command against its target.
- Checked retrieval of all 196 distinct technical URLs linked from the Networking study and debugging files. Reviewed [eleven additional interview pages](INTERVIEW-EXPERIENCES.md#e29) for themes. Public accounts and aggregate listings have different levels of detail. AmbitionBox remained inaccessible.
- Reviewed overlap between the EC2 timeout and subnet ACL cases, public and private DNS answers, client and gateway deadlines, and service routing versus application binding. Each pair uses different evidence to decide what to check next.

### Networking test results

All 35 checks passed. Ten checked calculations for subnet boundaries, membership, subdivision, reserved addresses, aligned and unaligned aggregation, longest prefix, bandwidth-delay product and the differences between cumulative curl timings. Twenty-five used local fixtures with curl 8.14.1, OpenSSL 3.5.10 and temporary sockets on loopback.

- Checked nine HTTP status codes. A 503 produced curl exit 0 by default and exit 22 with `--fail`. A redirect followed to 200, a bounded loop produced exit 47, a conditional request returned 304 and a deadline expired with exit 28 and no HTTP status. Two OPTIONS requests checked the presence or absence of an allowed origin header.
- Tested a disposable certificate and local name mapping. The matching name and explicit trust succeeded. Missing trust and a mismatched name each produced exit 60. An HTTP Host override did not repair the name mismatch. Verified both name outcomes separately with `s_client` and observed HTTP/1.1 via ALPN.
- A closed local listener produced curl exit 7. A UDP socket and TCP socket could bind the same numeric port concurrently.

These checks used no production endpoint, cloud account, customer data or live traffic capture. Browser enforcement, DNS infrastructure, IPv6 paths, AWS, Kubernetes, Docker, SSH, VPN and BGP behavior received documentation review only. No independent peer review or physical phone test was performed.

## Bash expansion

The folder-only revision `e1bee31` consolidated 35 top-level folders into five. Inventory comparison against `6b2cd67` preserved all 442 question texts, 372 external destinations and 103 fenced examples. A new question index and the shared cheatsheet index replaced the old subject navigation. The move changed bookmarks to former numbered subject paths.

The Bash expansion starts from the merged cleanup at `259171d`. All 31 previous Bash IDs, prompts and technical URLs were compared against the new pages. This revision adds 114 questions, giving 30 Basic, 30 Intermediate, 25 Advanced, 30 scenarios and 30 tricky questions. Each has an answer and follow-up. The eight labs, 52 revision links and 30 runbook copies are excluded from the primary count.

- The repository contains 556 primary prompts including 115 incidents. The offline checker found 80 Markdown pages, 2,742 internal links and 409 distinct external URLs. It checks IDs, prompt text duplicates, local destinations, heading fragments, category placement and incident card coverage.
- Checked retrieval of all 60 distinct technical URLs used in the Bash study and debugging pages. Seven additional public interview sources were opened, including an aggregate listing and accounts that mention a round without giving the question. They inform themes and format only. The GNU Bash web pages attempted in this pass and the AmbitionBox interview page were unavailable. The distributed Bash manual and Debian manual were accessible.
- Parsed all 145 Bash fences with `bash -n`. There were 125 distinct blocks. Syntax checking alone cannot establish runtime behavior.
- Executed the 24 new incident probes and 25 new output puzzles directly from the generated Markdown. All 49 matched their expected stdout in separate temporary directories using Bash 5.2.37, a clean environment, C locale and GNU/Linux utilities. The JSON fixtures used jq 1.7.
- Separately checked the stage capture example, Lab A, behavior behind B501–B505 and the earlier B402 and B403 probes. Under the tested Linux setup the early-close example produced producer status 141 and consumer status zero. Scheduling and producer behavior can affect that example.
- Checked a synthetic threshold fixture with two qualifying records and one malformed record. Ran five synthetic release-gate cases. The marker was created only for a successful build, functioning logger and valid output.
- Compared related cases. The Bash cron incident covers invocation and execution context. Linux covers timer state. The Bash lock incident covers writer reconciliation. The advanced lock question explains descriptor lifetime. The CI questions distinguish shell status from decisions made by an external runner.

These tests did not use a live Jenkins or GitHub Actions runner, active scheduler, production service, remote host or real credentials. ShellCheck and Bats were documented but unavailable for execution. No physical phone or independent peer review was used. Shell implementations, cron variants, locale behavior and tool versions can differ.

## Linux expansion

The baseline was GitHub main at `2641c75`. The former ten Linux pages are consolidated into two interview pages and one separate cheatsheet. All 34 existing question IDs and prompts were checked against the baseline. All previously cited technical URLs in those questions were retained. Use the new links in the home page if an old bookmark breaks.

- Counted 30 Basic, 30 Intermediate, 25 Advanced, 30 scenarios and 25 tricky questions. All 140 have a spoken response and a follow-up. The 46 revision prompts, six labs and 30 incident cards reuse material or provide practice and are excluded from primary counts.
- Reviewed overlaps across chapters. The Linux timer case tests an active oneshot, the Bash case tests cron execution context. The Linux socket case tests socket activation, the Networking case tests a bind conflict. The exit status question tests interpretation, while the OOM incident requires evidence and a recovery decision.
- Checked 160 distinct technical URLs used by the Linux pages for retrieval, including the Ubuntu AppArmor redirect. Opened all nine new candidate links E13–E21. Access to AmbitionBox remained unavailable. Public accounts are evidence of themes only. Manual access does not validate every local software version.
- The repository now has 442 primary prompts including 91 incidents. The checker found 100 Markdown pages, 2,378 internal links and 372 distinct external URLs. External retrieval in this revision focused on Linux. The offline checker verifies the category split, follow-ups, source links, incident fields and one-to-one scenario and card IDs for migrated subjects.
- Parsed 102 Bash fences, 75 distinct, with `bash -n`. This checks syntax only. No production command was run.
- In a temporary directory, launched an owned slow writer, matched its PID and writable descriptor using lsof, checked the device and inode through procfs and confirmed the original descriptor survived rename, path replacement and unlink. Verified a zero link count before terminating only the owned child with SIGTERM. This tested signal delivery and exit. The fixture had no application drain or supervisor.
- A synthetic common-format access log with two 5xx responses and one 200 returned the expected client count of two. A 105 MiB sparse fixture matched the GNU find filter while consuming fewer allocated bytes than its apparent size.

No live systemd boot, WSL session, storage failover, deliberate resource exhaustion, VM kernel rollout or production recovery was tested. No independent reviewer or physical phone was used.

## Initial publication

Author review and local validation of the first published handbook. The public repository initially showed no files or history to migrate. The default branch was initialized with a README and edits were assembled incrementally on a documentation branch. The working tree was compared with each GitHub tree before advancing its branch reference.

### Documentation checks

The offline checker found 131 primary prompts across four expanded chapters and 205 across 41 focused rounds. Those counts include 27 expanded incidents and 41 shorter scenarios. Mock questions, STAR examples, linked revision prompts, repeated incident cards and secondary follow-ups are excluded.

- Checked relative Markdown destinations and simple heading anchors, closed code fences and details elements, question identifiers, exact prompt duplicates and required focused-round sections.
- Parsed all 85 Bash fences, representing 48 distinct blocks, with Bash in syntax-only mode. No syntax errors. This checks parsing, not availability, permissions or operational outcomes.
- Matched technical reference URLs to retrieved documentation or community material. Candidate sources and the two search-only Reddit excerpts are distinguished in the evidence log. Repeated references to sections of one manual share a URL.
- Reviewed common traps including cumulative curl milestones, directory search permission, live versus historic CPU, the limits of status 137, Git rebase conflict sides, caller identity, state locks and ALB behavior when all registered targets fail health checks.
- The offline checker can be rerun from the root with `python3 tools/check_docs.py`. It never runs example commands. It does not test future availability of external pages, judge semantic accuracy or simulate GitHub’s entire Markdown renderer.

## Observed local results

Environment used Linux 6.18.64, GNU Bash 5.2.37, Git 2.56.1, curl 8.14.1 and Python 3.12.16. The checks used temporary files, an isolated Git history and a loopback HTTP fixture.

### Linux

Two temporary names shared a device and inode with link count two. After unlinking both names the open reader reported zero links and returned the original content. This demonstrates lifetime, without claiming a measurable change in disk usage.

Selected invocations of df, du, free, vmstat, ps, top, uptime, findmnt and namei succeeded against local fixtures or process views. The I/O pressure file was unavailable. PID 1 was not systemd. No service, host configuration or workload was changed.

### Bash

- Default failed-producer pipeline returned 0. With pipefail it returned 1.
- Unquoted two-word expansion produced two arguments. Quoting produced one.
- An empty variable gave the default expansion pair `/B` in the lab.
- Post-increment from zero returned status 1 with counter value 1.
- A loop in a default pipeline left the outer counter at 0. A quoted two-word argument and an empty argument retained a count of 2.

### Networking

- Checked the /23 example independently. It spans 172.16.22.0 through 172.16.23.255 and contains 512 addresses.
- Local HTTP 200 and 503 both completed with curl exit status zero under default error handling.
- The socket listing showed the temporary loopback listener but reported a netlink restriction. Route lookup was denied. OpenSSL help confirmed the hostname and verification-error options. No external login or TLS failure was simulated.

### Git

A disposable repository had one commit unique to each branch. Merging produced UU and three index stages. Stage 2 contained red and stage 3 green. Merge abort restored the initial red file. A detached draft survived through a recovery branch. A normal revert restored the prior blue content and retained the original history.

## Limits and release checks

Cloud and production examples received documentation review only. No production incident, provider outage, network-policy change, credential rotation, service restart or live disaster recovery was performed. The source set is selective. Human peer review and mobile device testing remain open.

Before publishing another revision, compare the reviewed branch and base, check the file list for unrelated changes, inspect the generated differences and re-run the local checker. Record any version-specific differences and expand the focused rounds with real lab evidence.
