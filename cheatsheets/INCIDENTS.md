# Incident finder

[Home](../README.md) · [Read the triage and safety rules](README.md)

[Linux](#linux) · [Bash](#bash) · [Network](#networking) · [Git](#git-and-github) · [Delivery](#delivery-and-containers) · [AWS](#aws) · [Infrastructure](#infrastructure) · [Monitoring](#observability-and-security) · [Reliability](#reliability) · [Data](#data-and-platform)

## Linux

- [Slow API and high load](linux.md#case-l401)
- [Exit 137 and OOM evidence](linux.md#case-l402)
- [Missing space after log removal](linux.md#case-l403)
- [Free space but creation fails](linux.md#case-l404)
- [Release permission denied](linux.md#case-l405)
- [Host hangs and D state](linux.md#case-l406)
- [Too many open files](linux.md#case-l407)
- [Identify a log writer](linux.md#case-l408)
- [Stop a respawning worker](linux.md#case-l409)
- [Startup fails with 203/EXEC](linux.md#case-l410)
- [Timer triggers but backup runs once](linux.md#case-l411)
- [SSH key rejected](linux.md#case-l412)
- [Emergency mode after fstab edit](linux.md#case-l413)
- [Read-only database path](linux.md#case-l414)
- [Busy mount](linux.md#case-l415)
- [Cannot fork](linux.md#case-l416)
- [Watch creation returns ENOSPC](linux.md#case-l417)
- [Socket listens after service stop](linux.md#case-l418)
- [Log gap](linux.md#case-l419)
- [One tenant cannot upload](linux.md#case-l420)
- [Administrator cannot replace file](linux.md#case-l421)
- [Stale mount in a service](linux.md#case-l422)
- [RSS grows but heap is flat](linux.md#case-l423)
- [High VM steal time](linux.md#case-l424)
- [Repeated native crashes](linux.md#case-l425)
- [Duplicate scheduled jobs](linux.md#case-l426)
- [Missing executable interpreter](linux.md#case-l427)
- [Slow API during exports](linux.md#case-l428)
- [Throughput falls with more workers](linux.md#case-l429)
- [Unexplained reboot](linux.md#case-l430)

## Bash

- [Cron misses a backup](bash.md#case-b401)
- [Failed build still promotes](bash.md#case-b402)
- [CI sees the wrong file count](bash.md#case-b403)
- [Concurrent exports overlap](bash.md#case-b404)
- [Bad interpreter on checkout](bash.md#case-b405)
- [A secret appears in a trace](bash.md#case-b406)
- [No matches fail a healthy build](bash.md#case-b407)
- [Helper hides a failed check](bash.md#case-b408)
- [Missing build version](bash.md#case-b409)
- [Last record skipped](bash.md#case-b410)
- [Only first host runs](bash.md#case-b411)
- [Search term treated as an option](bash.md#case-b412)
- [Empty batch creates a phantom file](bash.md#case-b413)
- [Input truncated by redirection](bash.md#case-b414)
- [Partial manifest looks valid](bash.md#case-b415)
- [Timeout followed by duplicate jobs](bash.md#case-b416)
- [Log messages corrupt a JSON consumer](bash.md#case-b417)
- [Healthy HTTP with unhealthy response](bash.md#case-b418)
- [Parallel checks falsely pass](bash.md#case-b419)
- [Cleanup targets old directory](bash.md#case-b420)
- [Cron breaks a formatted date](bash.md#case-b421)
- [Jenkins ignores a returned status](bash.md#case-b422)
- [Environment lost between CI steps](bash.md#case-b423)
- [Unexpected startup output](bash.md#case-b424)
- [Template uses the wrong host](bash.md#case-b425)
- [Logger failure goes unnoticed](bash.md#case-b426)
- [Duplicate clients in a report](bash.md#case-b427)
- [September breaks a numeric check](bash.md#case-b428)
- [An empty search launches a command](bash.md#case-b429)
- [Later steps disappear from logs](bash.md#case-b430)

## Networking

- [Localhost works, remote fails](networking.md#case-n401)
- [Hostname fails, IP works](networking.md#case-n402)
- [SSH timeout on EC2](networking.md#case-n403)
- [TLS failure after rotation](networking.md#case-n404)
- [502 or 504 after release](networking.md#case-n405)
- [429 for one client](networking.md#case-n406)
- [Port already in use](networking.md#case-n407)
- [Only some scaled instances reach RDS](networking.md#case-n408)
- [Replies blocked at a subnet boundary](networking.md#case-n409)
- [Private subnet loses outbound access](networking.md#case-n410)
- [Bursts exhaust NAT capacity](networking.md#case-n411)
- [S3 access denied after endpoint change](networking.md#case-n412)
- [Private zone hides a public name](networking.md#case-n413)
- [New hostname still fails for some clients](networking.md#case-n414)
- [Large DNS answers fail](networking.md#case-n415)
- [Dual-stack rollout slows a subset](networking.md#case-n416)
- [ALB health checks fail despite local success](networking.md#case-n417)
- [Rollout resets in-flight requests](networking.md#case-n418)
- [First request after idle fails](networking.md#case-n419)
- [WebSocket upgrade rejected](networking.md#case-n420)
- [CDN serves an old or missing asset](networking.md#case-n421)
- [Browser blocks API calls](networking.md#case-n422)
- [Uploads rejected at a fixed size](networking.md#case-n423)
- [gRPC fails behind an HTTP gateway](networking.md#case-n424)
- [Some clients fail mutual TLS](networking.md#case-n425)
- [Pod cannot resolve a Service](networking.md#case-n426)
- [Service DNS works but no requests arrive](networking.md#case-n427)
- [Egress isolation breaks DNS](networking.md#case-n428)
- [Published Docker port does not respond](networking.md#case-n429)
- [VPN connects but a private prefix goes local](networking.md#case-n430)
- [Tunnel up, return route missing](networking.md#case-n431)
- [Tunnel stalls on full-sized packets](networking.md#case-n432)
- [TCP zero window during uploads](networking.md#case-n433)
- [A capture appears to lose replies](networking.md#case-n434)
- [Redirect loop after TLS termination](networking.md#case-n435)

## Git and GitHub

- [Two branches conflict in deployment configuration. How do you resolve it?](git.md#case-g401)
- [Your push was rejected. How do you avoid losing someone else’s work?](git.md#case-g402)
- [You switched away from a detached commit. Is the work gone?](git.md#case-g403)
- [A merged release broke production. How do you undo it?](git.md#case-g404)
- [A credential was committed and pushed. Is deleting the file enough?](git.md#case-g405)
- [A change from Windows marks every line modified. What would you do?](git.md#case-g406)
- [CI builds the wrong version from a tag. What evidence do you collect?](git.md#case-g407)

- [Checkout would overwrite local work](git.md#case-g408)
- [Ignored or missing staged file](git.md#case-g409)
- [Wrong commits in a PR](git.md#case-g410)
- [Required check remains pending](git.md#case-g411)
- [Private submodule authentication failure](git.md#case-g412)
- [Missing release version or tag](git.md#case-g413)
- [Unexpected executable-bit changes](git.md#case-g414)
- [Deleted remote release branch](git.md#case-g415)
- [Commit on wrong branch](git.md#case-g416)
- [Unsigned commit policy failure](git.md#case-g417)
- [Stale CI workspace](git.md#case-g418)
- [Oversized pushed blob](git.md#case-g419)
- [Merge resolution breaks deployment](git.md#case-g420)
- [Scanner and artifact mismatch](git.md#case-g421)
- [Sparse checkout omits build script](git.md#case-g422)
- [Occupied linked worktree](git.md#case-g423)
- [Missing or malformed Git objects](git.md#case-g424)

## Delivery and containers

[Release process](devops-fundamentals.md#case-dv401)

### DevOps and SDLC process incidents

- [Releases are faster but more incidents occur. What would you do?](devops-fundamentals.md#case-dv401)
- [A manual release takes three days, but its build takes ten minutes. Where would you improve it?](devops-fundamentals.md#case-dv402)
- [Production users cannot complete a purchase just after a green release. What evidence comes first?](devops-fundamentals.md#case-dv403)
- [A critical production fix is blocked by a required security control. How do you respond?](devops-fundamentals.md#case-dv404)
- [A team spends hours every week manually correcting configuration drift. How do you reduce that toil?](devops-fundamentals.md#case-dv405)
- [An incident spans three services and nobody agrees who leads the recovery. What would you do?](devops-fundamentals.md#case-dv406)
- [A pipeline's tests fail randomly and developers rerun until green. What would you change?](devops-fundamentals.md#case-dv407)
- [A staging deployment passes but production rejects requests because of a configuration difference. What would you inspect?](devops-fundamentals.md#case-dv408)
- [A provider outage appears in the team's failed-deployment recovery time. Is that correct?](devops-fundamentals.md#case-dv409)
- [Deployment rework rises while the change fail rate stays flat. What would you investigate?](devops-fundamentals.md#case-dv410)
- [A release appears to require rolling back a destructive database migration. What must happen before acting?](devops-fundamentals.md#case-dv411)


### Build and artifact incidents

- [The build is green but no integration tests ran. What next?](build-tools.md#case-bt401)
- [Maven cannot download dependencies in CI but works locally. What do you check?](build-tools.md#case-bt402)
- [A new dependency upgrade causes NoSuchMethodError at runtime. How do you respond?](build-tools.md#case-bt403)
- [The same Git commit produces different JAR checksums on two agents. What next?](build-tools.md#case-bt404)
- [An artifact publish receives HTTP 409 or 403. What would you do?](build-tools.md#case-bt405)
- [The pipeline became much slower after cache eviction. How do you troubleshoot?](build-tools.md#case-bt406)
- [npm ci fails after a developer changes package.json. What next?](build-tools.md#case-bt407)
- [The promoted binary digest differs from the tested binary digest. What next?](build-tools.md#case-bt408)
- [A module passes locally but fails in a clean reactor build. What next?](build-tools.md#case-bt409)

### Configuration parsing incidents

- [A feature flag changes after a parser upgrade. What do you check?](build-tools-configuration.md#case-yc401)
- [A valid YAML file is rejected by the API because a field is the wrong type. What next?](build-tools-configuration.md#case-yc402)
- [A configuration has two identical-looking keys and the wrong value wins. How do you respond?](build-tools-configuration.md#case-yc403)
- [A multi-line startup command behaves differently after a YAML edit. What next?](build-tools-configuration.md#case-yc404)
- [A manifest validates locally but a different target rejects an unknown field. What do you do?](build-tools-configuration.md#case-yc405)
- [The generated config accidentally includes a secret in a pipeline log. What action follows?](build-tools-configuration.md#case-yc406)
- [A configuration update unexpectedly replaces an entire list. How do you investigate?](build-tools-configuration.md#case-yc407)

### CI/CD and release incidents

- [Staging passed but production failed. Where do you start?](cicd.md#case-cd401)
- [A pipeline starts failing after a dependency update. How do you triage it?](cicd.md#case-cd402)
- [A production deployment starts from an older commit while a newer one is already running. What do you do?](cicd.md#case-cd403)
- [A canary has higher error rates but aggregate service metrics look fine. What next?](cicd.md#case-cd404)
- [A required security scan fails or never returns results. What do you do?](cicd.md#case-cd405)
- [Pipeline deploy job cannot authenticate to cloud but build succeeds. How do you respond?](cicd.md#case-cd406)
- [A runner is compromised after executing untrusted code. What action follows?](cicd.md#case-cd407)
- [A deployment script times out after partially applying changes. What would you do?](cicd.md#case-cd408)
- [A flaky test has been retried until green for weeks. What should change?](cicd.md#case-cd409)
- [The pipeline promoted a digest different from the signed approval. What next?](cicd.md#case-cd410)
- [A migration completes but the new application fails. Is rollback safe?](cicd.md#case-cd411)
- [There is an urgent production fix but the normal approval service is down. What do you do?](cicd.md#case-cd412)

### Jenkins incidents

- [Jenkins times out before running Maven. What do you do?](jenkins.md#case-jk401)
- [A push succeeds, but Jenkins never starts a build. What would you check?](jenkins.md#case-jk402)
- [A pipeline suddenly builds the wrong Git commit. How do you isolate it?](jenkins.md#case-jk403)
- [An agent is offline but the server itself looks up. What next?](jenkins.md#case-jk404)
- [Several jobs wait for next available executor while active builds finish slowly. How do you respond?](jenkins.md#case-jk405)
- [A queued Kubernetes pod agent never becomes ready. Where do you look?](jenkins.md#case-jk406)
- [A Jenkins build fails during dependency downloads. What is your investigation?](jenkins.md#case-jk407)
- [Build and test appear green, but no test results are archived. What should you do?](jenkins.md#case-jk408)
- [A build fails with an unexpected Java or Maven version. What next?](jenkins.md#case-jk409)
- [An artifact is present in Build but missing in Deploy running on another agent. How do you fix it?](jenkins.md#case-jk410)
- [A deployment runs successfully but production still serves the old version. What do you inspect?](jenkins.md#case-jk411)
- [Two jobs try to deploy to the same environment. What do you do?](jenkins.md#case-jk412)
- [The pipeline leaked a credential in logs. How do you respond?](jenkins.md#case-jk413)
- [A GitHub PR job unexpectedly gets access to release credentials. How do you contain it?](jenkins.md#case-jk414)
- [After a plugin update, several Jenkins jobs stop parsing their Jenkinsfiles. How do you recover?](jenkins.md#case-jk415)
- [The Jenkins controller is slow and builds remain queued. How do you separate causes?](jenkins.md#case-jk416)
- [A controller restarts halfway through a deployment, and the pipeline resumes. Is rerunning safe?](jenkins.md#case-jk417)
- [A build gets stuck waiting for manual approval and uses an executor. How do you improve it?](jenkins.md#case-jk418)
- [A long-running Pipeline was aborted, but the remote deployment is still active. What do you do?](jenkins.md#case-jk419)
- [The controller storage fills up and jobs begin failing. How do you recover safely?](jenkins.md#case-jk420)
- [JCasC reload rejects a controller configuration change. What do you check?](jenkins.md#case-jk421)
- [A Shared Library update breaks several teams' pipelines. How do you limit impact?](jenkins.md#case-jk422)

### GitHub Actions incidents

- [A deployment job is waiting indefinitely. What next?](github-actions.md#case-ga401)
- [A pull request workflow does not trigger for a changed file. How do you investigate?](github-actions.md#case-ga402)
- [A GitHub Actions job cannot find a self-hosted runner. What do you do?](github-actions.md#case-ga403)
- [A dependent job gets an empty output even though the build passed. What next?](github-actions.md#case-ga404)
- [A workflow fails with Resource not accessible by integration. What do you check?](github-actions.md#case-ga405)
- [Two PR matrix jobs upload artifacts with the same name and one fails. How do you fix it?](github-actions.md#case-ga406)
- [A release workflow is unexpectedly cancelled by another workflow. What next?](github-actions.md#case-ga407)
- [OIDC login to AWS fails after moving to a production environment. What do you do?](github-actions.md#case-ga408)
- [A workflow logs a credential even though masking was expected. What next?](github-actions.md#case-ga409)
- [A workflow_run job downloads artifacts from an untrusted PR. What should happen?](github-actions.md#case-ga410)

### Docker incidents

- [The final image exits but the builder works. What do you check?](docker.md#case-dk401)
- [A container exits immediately with code 0. Is it broken?](docker.md#case-dk402)
- [A container repeatedly restarts with exit 137. How do you diagnose it?](docker.md#case-dk403)
- [A container is running but marked unhealthy. What do you investigate?](docker.md#case-dk404)
- [A service stops slowly and is eventually killed. What should you inspect?](docker.md#case-dk405)
- [CI can build an image, but the production host pulls an old revision. What would you verify?](docker.md#case-dk406)
- [A private image cannot be pulled: unauthorized, denied or not found. What do you do?](docker.md#case-dk407)
- [The build is slow after a small source change. Where do you start?](docker.md#case-dk408)
- [A container adds hundreds of MB to the image despite deleting build files. What is the cause?](docker.md#case-dk409)
- [A container works locally but fails on ARM production with exec format error. What next?](docker.md#case-dk410)
- [An API is running but clients cannot reach host port 8080. How do you isolate it?](docker.md#case-dk411)
- [An API can reach the database only through a hard-coded IP, then fails after recreation. Why?](docker.md#case-dk412)
- [After deployment, the API starts with an empty database. What is your response?](docker.md#case-dk413)
- [A bind mount makes the executable disappear or creates a permissions problem. What would you check?](docker.md#case-dk414)
- [A Docker host unexpectedly runs out of disk. What is safe to check first?](docker.md#case-dk415)
- [Compose starts the API before its database is ready. How do you fix it?](docker.md#case-dk416)
- [A service logs nothing despite errors. What can explain it?](docker.md#case-dk417)
- [A secret was accidentally included in a Docker image. What do you do?](docker.md#case-dk418)
- [A container reports permission denied talking to the Docker daemon. What is appropriate?](docker.md#case-dk419)
- [A production update needs rollback after container startup fails, but the database schema changed. What now?](docker.md#case-dk420)

### Container internals incidents

- [Latency spikes every time workers scale. What next?](docker-internals.md#case-di401)
- [A container exits 137 but monitoring reports modest memory use. What next?](docker-internals.md#case-di402)
- [A service cannot create threads despite free CPU and memory. How do you diagnose?](docker-internals.md#case-di403)
- [A container ignores graceful shutdown and is force-killed. What do you inspect?](docker-internals.md#case-di404)
- [A container cannot see a file available on its host. What next?](docker-internals.md#case-di405)
- [Container disk writes are slow even though the filesystem has free space. What would you investigate?](docker-internals.md#case-di406)
- [A syscall works on a host but fails inside a container. How do you respond?](docker-internals.md#case-di407)
- [A container reports little memory but its parent workload group is under pressure. What next?](docker-internals.md#case-di408)

### Kubernetes incidents

- [Pods are Running but a Service has no usable endpoints. What do you do?](kubernetes.md#case-kb401)
- [A deployment is stuck with Pods Pending. How do you diagnose it?](kubernetes.md#case-kb402)
- [A Pod repeatedly enters CrashLoopBackOff after a release. What is your approach?](kubernetes.md#case-kb403)
- [New replicas cannot pull the image and show ImagePullBackOff. What next?](kubernetes.md#case-kb404)
- [A container is killed during peak load. How would you investigate memory?](kubernetes.md#case-kb405)
- [A rollout never finishes even though the manifest was accepted. How do you proceed?](kubernetes.md#case-kb406)
- [An app responds on localhost in its container but Service requests time out. What would you check?](kubernetes.md#case-kb407)
- [DNS resolution fails only from one namespace. How do you isolate it?](kubernetes.md#case-kb408)
- [An Ingress returns 502 or 503. How do you trace the problem?](kubernetes.md#case-kb409)
- [A NetworkPolicy change broke only calls to an external dependency. How do you recover?](kubernetes.md#case-kb410)
- [A Pod won't start because a Secret or ConfigMap reference is wrong. What now?](kubernetes.md#case-kb411)
- [A config update was accepted but the application still uses the old value. Why?](kubernetes.md#case-kb412)
- [A PVC is stuck Pending. How do you troubleshoot storage?](kubernetes.md#case-kb413)
- [A StatefulSet Pod is stuck terminating after a node outage. What would you do?](kubernetes.md#case-kb414)
- [A node is NotReady and applications are failing. What is the safe incident approach?](kubernetes.md#case-kb415)
- [HPA doesn't increase Pods even though CPU is high. How do you investigate?](kubernetes.md#case-kb416)
- [A service remains slow after scaling replicas. Where do you look?](kubernetes.md#case-kb417)
- [A deployment creation is rejected with Forbidden. What would you check?](kubernetes.md#case-kb418)
- [A node drain is blocked by eviction errors. How do you proceed?](kubernetes.md#case-kb419)
- [A kubectl rollout undo succeeds but users still see errors. Why?](kubernetes.md#case-kb420)
- [A CronJob produces duplicate or overlapping work. How would you handle it?](kubernetes.md#case-kb421)
- [kubectl logs shows nothing for a Pod that never became Ready. What next?](kubernetes.md#case-kb422)
- [A service has intermittent errors during rolling updates. How do you investigate?](kubernetes.md#case-kb423)

### Helm incidents

- [An upgrade times out. Where do you start?](helm.md#case-hm401)
- [A release is stuck in pending-upgrade. How do you recover?](helm.md#case-hm402)
- [A rendered chart fails installation with an ownership metadata error. What do you do?](helm.md#case-hm403)
- [A previously working chart now deploys Pods with ImagePullBackOff. How do you investigate?](helm.md#case-hm404)
- [A chart upgrade causes CrashLoopBackOff. What do you do?](helm.md#case-hm405)
- [An upgrade's database migration hook failed. What next?](helm.md#case-hm406)
- [A release suddenly uses unexpected old configuration after upgrade. What do you check?](helm.md#case-hm407)
- [A Helm template works locally but Kubernetes rejects the deployment. How do you troubleshoot?](helm.md#case-hm408)
- [A chart upgrade includes a new CRD schema but old CRD remains installed. What do you do?](helm.md#case-hm409)
- [An OCI chart download or dependency build fails in CI. What do you inspect?](helm.md#case-hm410)
- [A GitOps controller repeatedly reverses your manual Helm change. What next?](helm.md#case-hm411)
- [A Helm 4 upgrade reports a server-side apply field conflict. What next?](helm.md#case-hm412)
- [A failed install leaves resources behind. How do you clean up?](helm.md#case-hm413)

## AWS

### AWS foundations incidents

- [A resource suddenly looks missing. What next?](aws-foundations.md#case-aw401)
- [A pipeline unexpectedly targets production instead of staging. What do you do?](aws-foundations.md#case-aw402)
- [A zone is impaired; users see errors although you deployed into two zones. What next?](aws-foundations.md#case-aw403)
- [An application is down in the primary Region. Should you fail over immediately?](aws-foundations.md#case-aw404)
- [Your monthly AWS cost suddenly doubles. What do you investigate?](aws-foundations.md#case-aw405)
- [EC2 launch fails with a quota or capacity error. How do you distinguish them?](aws-foundations.md#case-aw406)
- [A CLI command succeeds from your machine but fails in CI. What do you compare?](aws-foundations.md#case-aw407)
- [AWS Health shows an event but the service dashboard looks normal. How do you respond?](aws-foundations.md#case-aw408)
- [Backups show success, but the restore exercise fails. What next?](aws-foundations.md#case-aw409)
- [An infrastructure update times out. Do you rerun it?](aws-foundations.md#case-aw410)
- [A service is throttling AWS API requests. How do you troubleshoot?](aws-foundations.md#case-aw411)
- [How do you escalate a cloud incident to AWS Support?](aws-foundations.md#case-aw412)

### AWS IAM incidents

- [A Jenkins deployment gets AccessDenied. What next?](aws-iam.md#case-iam401)
- [An EC2 application cannot access S3, although a role appears attached. What do you check?](aws-iam.md#case-iam402)
- [A cross-account AssumeRole call fails. What is your approach?](aws-iam.md#case-iam403)
- [S3 ListBucket works, but GetObject on the expected object fails. What next?](aws-iam.md#case-iam404)
- [A policy allows an action, but an organization SCP still blocks it. How do you respond?](aws-iam.md#case-iam405)
- [A role can read a resource but not after session-policy narrowing. What do you inspect?](aws-iam.md#case-iam406)
- [A long deployment starts failing with ExpiredToken after an hour. How do you handle it?](aws-iam.md#case-iam407)
- [An engineer gets iam:PassRole denied while launching an instance or Lambda. Where do you look?](aws-iam.md#case-iam408)
- [A repository's OIDC assume role works on main but not on a pull request. What should you do?](aws-iam.md#case-iam409)
- [An IAM key is accidentally committed to a public repository. What do you do?](aws-iam.md#case-iam410)
- [An Access Analyzer finding says a resource is accessible outside your account. How do you assess it?](aws-iam.md#case-iam411)
- [An assumed role can delete an object even though its permissions boundary does not allow DeleteObject. How do you investigate?](aws-iam.md#case-iam412)
- [A newly attached IAM policy appears ineffective just after deployment. What next?](aws-iam.md#case-iam413)
- [A service-to-service role trust is unexpectedly too broad. How do you tighten it?](aws-iam.md#case-iam414)
- [A KMS-encrypted artifact deployment fails even with an S3 read policy. How should you debug?](aws-iam.md#case-iam415)
- [An EKS pod can unexpectedly use the broad node role. What is your response?](aws-iam.md#case-iam416)
- [A security tag condition unexpectedly allows or denies requests with missing tags. How do you investigate?](aws-iam.md#case-iam417)
- [A third-party integration reports AccessDenied after rotating its AssumeRole external ID. What do you check?](aws-iam.md#case-iam418)

### AWS EC2, EBS and AMIs incidents

- [An instance is unreachable after a kernel update. What next?](aws-ec2.md#case-ec401)
- [EC2 system status check fails. What would you do?](aws-ec2.md#case-ec402)
- [EC2 has a public IP and an allowed security group rule but SSH times out. What next?](aws-ec2.md#case-ec403)
- [SSH reaches the server but returns Permission denied (publickey). How do you isolate it?](aws-ec2.md#case-ec404)
- [Session Manager doesn't list the private EC2 instance. What do you check?](aws-ec2.md#case-ec405)
- [EC2 is Running and status checks pass but the API returns errors. How do you troubleshoot?](aws-ec2.md#case-ec406)
- [CPU is sustained at 100% and latency increases on an EC2 host. How do you diagnose it?](aws-ec2.md#case-ec407)
- [A guest volume is full and the application cannot write logs. What is the safe fix?](aws-ec2.md#case-ec408)
- [EBS size was increased but the operating system still shows the old disk capacity. How do you resolve it?](aws-ec2.md#case-ec409)
- [An EBS volume cannot attach to a replacement instance. Why?](aws-ec2.md#case-ec410)
- [A restored disk is attached but appears empty or is mounted at the wrong path. What next?](aws-ec2.md#case-ec411)
- [A workload is slow after restoring from an EBS snapshot. How do you investigate?](aws-ec2.md#case-ec412)
- [A shared encrypted AMI is visible but the target AWS account cannot launch it. What do you check?](aws-ec2.md#case-ec413)
- [An encrypted volume restore fails after a KMS policy change. How do you proceed?](aws-ec2.md#case-ec414)
- [A burstable EC2 instance becomes slow during sustained demand. How do you isolate credit exhaustion?](aws-ec2.md#case-ec415)
- [An approved AMI launch works but bootstrap configuration is missing. How do you troubleshoot?](aws-ec2.md#case-ec416)
- [The monthly EC2 bill rises after shutting down several servers. How would you investigate?](aws-ec2.md#case-ec417)
- [A new EC2 instance cannot read from S3 although the expected role is attached. How do you diagnose from the host?](aws-ec2.md#case-ec418)
- [An EC2 launch fails intermittently with insufficient capacity. What is your approach?](aws-ec2.md#case-ec419)

### AWS VPC incidents

- [Private builds cannot download dependencies. What next?](aws-vpc.md#case-vpc401)
- [An EC2 instance has a public IP but SSH times out. How do you investigate?](aws-vpc.md#case-vpc402)
- [Only one AZ's application tier cannot reach the internet. What next?](aws-vpc.md#case-vpc403)
- [A route appears correct but a particular destination still times out.](aws-vpc.md#case-vpc404)
- [A new network ACL change broke HTTPS return traffic.](aws-vpc.md#case-vpc405)
- [An application cannot connect to a private database after deployment.](aws-vpc.md#case-vpc406)
- [S3 calls fail in an isolated subnet after removing a NAT route.](aws-vpc.md#case-vpc407)
- [An interface endpoint exists but calls still time out.](aws-vpc.md#case-vpc408)
- [VPC peering is active but services cannot communicate.](aws-vpc.md#case-vpc409)
- [Spoke A can reach the hub but not spoke B through Transit Gateway.](aws-vpc.md#case-vpc410)
- [Private DNS name works from one VPC but not another.](aws-vpc.md#case-vpc411)
- [Flow logs show REJECT on one ENI during an incident. What next?](aws-vpc.md#case-vpc412)
- [Traffic failures increase only at peak load through NAT.](aws-vpc.md#case-vpc413)
- [A new deployment fails because a subnet has no free IPs.](aws-vpc.md#case-vpc414)
- [An IPv4 isolation test passes but the dual-stack workload is reachable over IPv6.](aws-vpc.md#case-vpc415)
- [A NAT spend spike occurs after adding new subnets.](aws-vpc.md#case-vpc416)
- [Reachability Analyzer reports reachable but your service still fails.](aws-vpc.md#case-vpc417)

### AWS S3 incidents

- [Only one prefix returns 403. What next?](aws-s3.md#case-st401)
- [An EC2 workload can list a bucket but cannot download an object.](aws-s3.md#case-st402)
- [A recently uploaded object appears missing to the application.](aws-s3.md#case-st403)
- [Someone accidentally overwrote a production artifact.](aws-s3.md#case-st404)
- [A versioned object was deleted by mistake.](aws-s3.md#case-st405)
- [SSE-KMS objects suddenly fail to download.](aws-s3.md#case-st406)
- [A private CloudFront site returns S3 403 errors.](aws-s3.md#case-st407)
- [CloudFront serves an old S3 file after a successful update.](aws-s3.md#case-st408)
- [A signed upload link works on a server but fails in the browser.](aws-s3.md#case-st409)
- [An upload via presigned URL expires earlier than expected.](aws-s3.md#case-st410)
- [Incomplete multipart uploads are causing rising S3 bills.](aws-s3.md#case-st411)
- [A Glacier-archived file cannot be downloaded.](aws-s3.md#case-st412)
- [A replication destination lacks objects that exist in the source.](aws-s3.md#case-st413)
- [A Lambda triggered by S3 repeatedly processes the same object.](aws-s3.md#case-st414)
- [A lifecycle change could delete versions needed for recovery.](aws-s3.md#case-st415)
- [A bucket accidentally becomes publicly readable.](aws-s3.md#case-st416)
- [A storage cost spike follows a deployment change.](aws-s3.md#case-st417)
- [An uploaded file has an unexpected integrity checksum.](aws-s3.md#case-st418)

### AWS load balancing and Auto Scaling incidents

- [A new rollout leaves no healthy targets. What next?](aws-load-balancing.md#case-lb401)
- [ALB returns HTTP 503 to users. How would you debug?](aws-load-balancing.md#case-lb402)
- [ALB returns 502 after a backend deployment. What do you check?](aws-load-balancing.md#case-lb403)
- [ALB shows 504 errors during peak traffic. How do you isolate the bottleneck?](aws-load-balancing.md#case-lb404)
- [Targets fail with a response-code mismatch. What next?](aws-load-balancing.md#case-lb405)
- [Targets time out but applications work on localhost. What do you inspect?](aws-load-balancing.md#case-lb406)
- [A valid domain reaches the wrong backend service. How do you narrow it down?](aws-load-balancing.md#case-lb407)
- [A certificate renewal leaves some HTTPS clients unable to connect. What do you check?](aws-load-balancing.md#case-lb408)
- [One zone has worse latency although the remaining zones are healthy. What next?](aws-load-balancing.md#case-lb409)
- [Auto Scaling repeatedly launches instances that never enter service. How do you investigate?](aws-load-balancing.md#case-lb410)
- [Traffic doubles but no new EC2 instances launch. What would you check?](aws-load-balancing.md#case-lb411)
- [The ASG scales out then immediately scales in repeatedly. How do you stop the oscillation?](aws-load-balancing.md#case-lb412)
- [Scale-in interrupts long-running user requests. How do you handle it?](aws-load-balancing.md#case-lb413)
- [A rolling instance refresh stops halfway. How do you recover without losing healthy capacity?](aws-load-balancing.md#case-lb414)
- [The scaling bill jumps while traffic remains unchanged. How do you investigate?](aws-load-balancing.md#case-lb415)

### AWS Route 53 and CloudFront incidents

- [A new release serves old JavaScript. What next?](aws-dns-cdn.md#case-dc401)
- [A custom domain returns NXDOMAIN after creating the hosted zone.](aws-dns-cdn.md#case-dc402)
- [A DNS migration shows both old and new addresses.](aws-dns-cdn.md#case-dc403)
- [A weighted DNS rollout doesn't match the configured 90/10 split.](aws-dns-cdn.md#case-dc404)
- [Route 53 failover did not switch traffic quickly enough.](aws-dns-cdn.md#case-dc405)
- [An internal hostname resolves publicly but not in an associated VPC.](aws-dns-cdn.md#case-dc406)
- [CloudFront returns 403 for assets from a private bucket.](aws-dns-cdn.md#case-dc407)
- [A CloudFront custom domain shows a certificate mismatch.](aws-dns-cdn.md#case-dc408)
- [CloudFront responds 502 after an origin update.](aws-dns-cdn.md#case-dc409)
- [CloudFront returns intermittent 504 errors under traffic.](aws-dns-cdn.md#case-dc410)
- [A CloudFront cache is serving another user's data.](aws-dns-cdn.md#case-dc411)
- [Cache hit ratio drops after a query-string change.](aws-dns-cdn.md#case-dc412)
- [CloudFront keeps returning an error after the origin has recovered.](aws-dns-cdn.md#case-dc413)
- [A signed CloudFront URL returns 403 before expected expiry.](aws-dns-cdn.md#case-dc414)
- [CloudFront direct origin access remains publicly available despite OAC.](aws-dns-cdn.md#case-dc415)
- [Validating resolvers return SERVFAIL after a DNSSEC migration.](aws-dns-cdn.md#case-dc416)
- [CloudFront sends requests to the wrong origin for one path.](aws-dns-cdn.md#case-dc417)
- [CloudFront charges rise even though user traffic is similar.](aws-dns-cdn.md#case-dc418)

### AWS RDS and Aurora incidents

- [Connections time out after a failover. What next?](aws-rds.md#case-rd401)
- [A new application cannot connect to a private RDS instance.](aws-rds.md#case-rd402)
- [Password rotation is followed by application authentication errors.](aws-rds.md#case-rd403)
- [An IAM database token cannot authenticate.](aws-rds.md#case-rd404)
- [RDS CPU is high and application response time has increased.](aws-rds.md#case-rd405)
- [RDS free storage is falling rapidly.](aws-rds.md#case-rd406)
- [Database connections are exhausted after application scaling.](aws-rds.md#case-rd407)
- [A read replica returns stale data for newly updated records.](aws-rds.md#case-rd408)
- [An accidental DELETE damaged application data.](aws-rds.md#case-rd409)
- [A recovered RDS snapshot instance cannot be accessed by its application.](aws-rds.md#case-rd410)
- [RDS Proxy borrow latency increases despite moderate database CPU.](aws-rds.md#case-rd411)
- [Database TLS connections fail after certificate rotation.](aws-rds.md#case-rd412)
- [A parameter group change remains pending-reboot.](aws-rds.md#case-rd413)
- [A planned major version upgrade fails compatibility tests.](aws-rds.md#case-rd414)
- [RDS backup retention is unexpectedly disabled or insufficient.](aws-rds.md#case-rd415)
- [RDS status reports inaccessible encryption credentials.](aws-rds.md#case-rd416)
- [RDS spending increases without proportional traffic growth.](aws-rds.md#case-rd417)
- [Database writes fail after switching to a new cluster endpoint.](aws-rds.md#case-rd418)

### AWS ECR, ECS and EKS incidents

- [An ECS deployment reports CannotPullContainerError. What next?](aws-containers.md#case-ct401)
- [The CI pipeline receives ECR push AccessDenied although Docker login succeeded. What do you check?](aws-containers.md#case-ct402)
- [A release tag already exists in ECR and the pipeline cannot overwrite it. What next?](aws-containers.md#case-ct403)
- [ECS tasks cannot pull images in private subnets but public test tasks succeed. How do you investigate?](aws-containers.md#case-ct404)
- [An ECS service deployment remains pending and desired count is not met. What do you inspect?](aws-containers.md#case-ct405)
- [An ECS service starts its tasks then replaces them repeatedly. How do you isolate failure?](aws-containers.md#case-ct406)
- [ECS application gets AccessDenied on S3 but image pulls successfully. What next?](aws-containers.md#case-ct407)
- [The ECS rollout is blocked after a new task definition with higher CPU and memory. What do you do?](aws-containers.md#case-ct408)
- [ECS tasks are running but ALB returns errors. How do you investigate?](aws-containers.md#case-ct409)
- [A new ECS task cannot initialize logging or a referenced secret. What do you inspect?](aws-containers.md#case-ct410)
- [EKS Pod shows ImagePullBackOff although the image exists in ECR. What next?](aws-containers.md#case-ct411)
- [An EKS workload starts but receives AWS AccessDenied. How do you check IRSA or Pod Identity?](aws-containers.md#case-ct412)
- [EKS Pods remain pending after scaling replicas during a traffic spike. How do you narrow it down?](aws-containers.md#case-ct413)
- [A new EKS managed node group does not join the cluster. What do you inspect?](aws-containers.md#case-ct414)
- [EKS Ingress never receives an ALB address. How would you debug?](aws-containers.md#case-ct415)
- [An EKS add-on update causes DNS or Pod networking failures. What next?](aws-containers.md#case-ct416)
- [A deployment rollback fails because the previous image disappeared from ECR. How do you recover?](aws-containers.md#case-ct417)

- [An outage produced no alarm. What next?](../interview-questions/aws-observability.md#scenario)

- [The build succeeds but deployment fails. What next?](../interview-questions/aws-delivery.md#scenario)

## Infrastructure

### Terraform incidents

- [A deployment stops on a state lock. What next?](terraform.md#case-tf401)
- [Terraform state is missing or appears empty. What do you do?](terraform.md#case-tf402)
- [A plan wants to destroy and recreate a production database. How do you react?](terraform.md#case-tf403)
- [Someone changed a security group manually. How do you resolve drift?](terraform.md#case-tf404)
- [An apply fails halfway through. Can you rerun directly?](terraform.md#case-tf405)
- [A Terraform plan says the configuration has a dependency cycle. What next?](terraform.md#case-tf406)
- [A provider upgrade introduces unexpected resource changes. What do you do?](terraform.md#case-tf407)
- [S3 backend returns AccessDenied for a state or lock operation. How do you investigate?](terraform.md#case-tf408)
- [Terraform import succeeds but the next plan proposes replacements. What next?](terraform.md#case-tf409)
- [CI gets a different plan than a developer laptop. What do you compare?](terraform.md#case-tf410)
- [A saved plan becomes stale before apply. What next?](terraform.md#case-tf411)
- [A secret is accidentally visible in Terraform state or plan artifacts. What do you do?](terraform.md#case-tf412)
- [A refactor from root resources into a module plans deletion and creation. What do you do?](terraform.md#case-tf413)
- [A team wants to migrate from DynamoDB locks to S3 native lockfiles. What is your approach?](terraform.md#case-tf414)
- [A Terraform test unexpectedly launches real resources. What do you do?](terraform.md#case-tf415)

### Ansible incidents

- [A role restarts a service on every run. What next?](ansible.md#case-an401)
- [Ansible reports UNREACHABLE for only one host. How do you start?](ansible.md#case-an402)
- [A playbook modifies the wrong environment. What should you do?](ansible.md#case-an403)
- [A configuration file changed but the service did not reload after a later task failed. What next?](ansible.md#case-an404)
- [A playbook succeeds in check mode but fails during the real run. What next?](ansible.md#case-an405)
- [A role's file permission differs between Debian and RHEL targets. How do you triage?](ansible.md#case-an406)
- [A rolling update takes several web servers offline at once. What next?](ansible.md#case-an407)
- [A secret appeared in the rendered diff or CI logs. How do you respond?](ansible.md#case-an408)
- [A one-time database operation runs once for each serial batch. What do you do?](ansible.md#case-an409)

### GitOps and Argo CD incidents

- [A hotfix keeps disappearing. What next?](gitops.md#case-go401)
- [Argo CD shows Synced but the service is unavailable. What do you do?](gitops.md#case-go402)
- [An application stays OutOfSync because replicas keep changing. What next?](gitops.md#case-go403)
- [A new sync is blocked because a custom resource type is unknown. What do you check?](gitops.md#case-go404)
- [Prune preview includes a shared namespace or persistent resource. What action follows?](gitops.md#case-go405)
- [Argo CD cannot generate manifests after a Helm chart dependency update. What next?](gitops.md#case-go406)
- [An ApplicationSet unexpectedly generates applications in extra clusters. What next?](gitops.md#case-go407)
- [An approved sync cannot start during an incident. What do you check?](gitops.md#case-go408)

## Observability and security

### Prometheus incidents

- [An alert is firing but nobody was notified. What next?](prometheus.md#case-pm401)
- [Prometheus shows up=0 for one exporter. How do you investigate?](prometheus.md#case-pm402)
- [An alert never progresses from pending to firing. What next?](prometheus.md#case-pm403)
- [A dashboard shows a zero error rate but users report failures. What do you do?](prometheus.md#case-pm404)
- [Prometheus storage and memory usage suddenly grow. What next?](prometheus.md#case-pm405)
- [A p95 latency metric decreases unexpectedly after aggregating replicas. What do you check?](prometheus.md#case-pm406)
- [Remote storage dashboard has stale values but local Prometheus looks current. What next?](prometheus.md#case-pm407)
- [New deployment causes hundreds of near-identical pages. What do you do?](prometheus.md#case-pm408)
- [A recording rule stops producing a series after a query change. What next?](prometheus.md#case-pm409)

- [The graph becomes flat after an edit. What next?](../interview-questions/grafana.md#scenario)

- [Logs vanish after a collector update. What next?](../interview-questions/logging.md#scenario)

- [The Collector runs but traces disappear. What next?](../interview-questions/observability.md#scenario)

- [A dependency gate blocks an urgent fix. What next?](../interview-questions/devsecops.md#scenario)

- [A renewal succeeds but clients report expiry. What next?](../interview-questions/devsecops-secrets.md#scenario)

## Reliability

- [The service meets availability but users complain. What next?](../interview-questions/sre.md#scenario)

- [Several engineers want to change production at once. What do you do?](../interview-questions/sre-incidents.md#scenario)

- [The backup succeeded but a restore fails. What next?](../interview-questions/sre-recovery.md#scenario)

- [Traffic spikes while scaling is delayed. What next?](../interview-questions/sre-availability.md#scenario)

## Data and platform

- [Requests time out waiting for a connection. What next?](../interview-questions/databases.md#scenario)

- [Nginx starts returning 504. What next?](../interview-questions/nginx.md#scenario)

- [Data transfer cost doubles after a release. What next?](../interview-questions/cloud-cost.md#scenario)

- [A helper command hangs in CI. What next?](../interview-questions/python.md#scenario)

- [Backlog grows while worker CPU stays low. What next?](../interview-questions/system-design.md#scenario)

- [A canary doubles failures only for one route. What next?](../interview-questions/system-design-deployments.md#scenario)

- [A template update breaks new services. What next?](../interview-questions/platform-engineering.md#scenario)
