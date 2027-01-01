# Docker · 39 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/docker.md) · [Concepts](docker.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Container startup, exit and health](#topic-1) · 10 questions · [Scenarios](#dk401) / [Tricky questions](#dk502)
- [2. Artifact delivery, registries and builds](#topic-2) · 10 questions · [Scenarios](#dk406) / [Tricky questions](#dk503)
- [3. Connectivity and service discovery](#topic-3) · 5 questions · [Scenarios](#dk411) / [Tricky questions](#dk501)
- [4. Storage, mounts and resource pressure](#topic-4) · 6 questions · [Scenarios](#dk413) / [Tricky questions](#dk510)
- [5. Compose, logs and recovery](#topic-5) · 5 questions · [Scenarios](#dk416) / [Tricky questions](#dk513)
- [6. Security and daemon access](#topic-6) · 3 questions · [Scenarios](#dk418) / [Tricky questions](#dk517)

<a name="topic-1"></a>
## 1. Container startup, exit and health

**Scenarios**

<a name="dk401"></a>
### 1. The final image exits but the builder works. What do you check?

**Situation and task**

A newly built runtime image fails its startup smoke test; establish the exact image digest, startup command and whether any user requests are impacted.

**Action**

I’d inspect the exit reason and startup logs, then compare entrypoint, copied paths, runtime libraries and permissions. I’d correct the missing dependency in the final stage. I check whether an unexpected volume overlays the path and whether the executable matches the intended platform, rather than adding a shell only to keep the container alive.

**Result to verify**

I’d launch the exact final image with its runtime identity, verify health and confirm expected data survives replacement.

**Rollback boundary**

I’d restore the previous verified digest and compatible mounts if the replacement fails its smoke test.

**Follow-up — Why can the builder pass tests while final runtime fails?**

Builder-stage tools and libraries are not automatically copied to the runtime stage.

**Prevent recurrence**

Run final-image smoke tests in CI, including runtime UID and required mounts.

[Commands and interpretation](../cheatsheets/docker.md#case-dk401)

*References:* P0 · Original scenario · [multi stage](https://docs.docker.com/build/building/multi-stage/) · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [logs](https://docs.docker.com/reference/cli/docker/container/logs/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/)

<a name="dk402"></a>
### 2. A container exits immediately with code 0. Is it broken?

**Situation and task**

A supposed web service disappears from docker ps, yet its recorded exit status is 0. Establish whether it was designed to run continuously or finish.

**Action**

I compare the requested command, entrypoint and expected lifecycle. An init script may have started a daemon in the background and exited, or the container may correctly be a one-shot job. For a continuous service I correct the command to execute the main foreground process with graceful signal handling rather than adding arbitrary sleep or an infinite loop.

**Result to verify**

Verify the intended process stays running and application health succeeds, or that a finite job produces its expected artifact.

**Rollback boundary**

Restore prior command or image if the canary fails to serve requests or terminates unexpectedly.

**Follow-up — Does adding tail -f /dev/null solve the service problem?**

No; it merely keeps a process alive.

**Prevent recurrence**

Document service versus batch lifecycle and run final container smoke tests.

[Commands and interpretation](../cheatsheets/docker.md#case-dk402)

*References:* P0 · Original scenario · [run](https://docs.docker.com/engine/containers/run/) · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [ls](https://docs.docker.com/reference/cli/docker/container/ls/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/)

<a name="dk403"></a>
### 3. A container repeatedly restarts with exit 137. How do you diagnose it?

**Situation and task**

A production API is restarting and capacity is falling. Pause rollout; identify failing IDs, restart count, previous release, resource limits and time of failure.

**Action**

I check OOMKilled, termination timestamps, memory limit and host events. A SIGKILL may also result from an operator, stop timeout or another cause, so I don't infer OOM from 137 alone. I compare historical workload demand, memory indicators, health and startup logs; if the limit is inadequate, use a controlled canary with an approved adjustment and sufficient host headroom, or roll back a new memory regression.

**Result to verify**

Confirm running version, stable restart count, memory trend and representative requests under agreed traffic.

**Rollback boundary**

Roll back incompatible resource changes or restore prior verified image if failure continues or another workload is pressured.

**Follow-up — Can a newly created replacement have low memory after previous OOM?**

Yes; a current snapshot cannot reconstruct the previous peak.

**Prevent recurrence**

Track per-container memory, host pressure and release-related memory regressions.

[Commands and interpretation](../cheatsheets/docker.md#case-dk403)

*References:* P0 · Original scenario · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/) · [events](https://docs.docker.com/reference/cli/docker/system/events/) · [resource_constraints](https://docs.docker.com/engine/containers/resource_constraints/) · [stats](https://docs.docker.com/reference/cli/docker/container/stats/) · [start containers automatically](https://docs.docker.com/engine/containers/start-containers-automatically/)

<a name="dk404"></a>
### 4. A container is running but marked unhealthy. What do you investigate?

**Situation and task**

Health status failed while the primary process remains running. Establish user-visible impact and whether all replicas or only the new release are affected.

**Action**

I inspect configured health timings and the latest health entries, compare probe behavior with a direct representative request from the intended client, and check whether the required tool exists in the image. I consider initialization time, incorrect path, dependency outage and permission differences. If the probe is wrong, correct it deliberately; if the service is failing, fix or roll back the actual problem.

**Result to verify**

Confirm sustained healthy status and successful transactions, not just a green probe.

**Rollback boundary**

Restore prior compatible configuration or image if the candidate worsens real health; don't simply disable the check.

**Follow-up — Does a standalone Docker healthcheck force restart?**

No; health status is not automatically an Engine restart policy trigger.

**Prevent recurrence**

Use realistic startup grace and bounded dependency-aware health tests.

[Commands and interpretation](../cheatsheets/docker.md#case-dk404)

*References:* P0 · Original scenario · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/) · [logs](https://docs.docker.com/reference/cli/docker/container/logs/) · [startup order](https://docs.docker.com/compose/how-tos/startup-order/)

<a name="dk405"></a>
### 5. A service stops slowly and is eventually killed. What should you inspect?

**Situation and task**

A deployment window shows interrupted requests or incomplete shutdown when replacing a container. Determine the configured stop signal and grace period, and whether an application worker drains requests.

**Action**

I examine the entrypoint and process model, correlate termination events and application logs, and check whether a wrapper forwards signals or execs the workload. I ensure graceful shutdown handles requests, flushes state and exits in an agreed period. If the workload needs more time, adjust it only after proving the behavior and protecting deployment capacity.

**Result to verify**

Verify accepted requests complete or are safely retried; process exits normally within the shutdown window, then representative traffic recovers.

**Rollback boundary**

Restore last known-good image/stop configuration if graceful drain or service availability fails.

**Follow-up — Could an exec-form entrypoint still ignore SIGTERM?**

Yes, the application must implement suitable signal handling.

**Prevent recurrence**

Test SIGTERM handling in controlled CI and document shutdown time and data safety.

[Commands and interpretation](../cheatsheets/docker.md#case-dk405)

*References:* P0 · Original scenario · [run](https://docs.docker.com/engine/containers/run/) · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/) · [events](https://docs.docker.com/reference/cli/docker/system/events/)

**Tricky questions**

<a name="dk502"></a>
### 6. Does docker run always create a new image?

**Interview answer**

No. Docker run creates a new container using an existing image or pulls required content if missing according to the pull policy. It does not ordinarily build an image from the application's source code. That distinction is important when troubleshooting a release: even if a source file changed, running an older image reference still creates an instance of its packaged content.

**Follow-up — Does docker start create another container?**

No, it starts the existing stopped container with its recorded configuration.

*References:* P1 · Documentation-based · [run](https://docs.docker.com/engine/containers/run/) · [pull](https://docs.docker.com/reference/cli/docker/image/pull/)

<a name="dk504"></a>
### 7. Will files written by RUN in a builder stage be available in the final stage?

**Interview answer**

Not automatically. The final stage begins from its own base or selected previous stage; only intended inherited or copied content comes with it. If dependency installation happened solely in an unrelated builder stage, final runtime libraries or files may be missing. I explicitly copy artifacts and account for requirements such as dynamic libraries, permissions and certificates, then test the final image.

**Follow-up — Can FROM builder intentionally inherit all builder files?**

Yes, when the final stage uses that earlier stage as its base; that changes size and dependency trade-offs.

*References:* P1 · Documentation-based · [multi stage](https://docs.docker.com/build/building/multi-stage/) · [dockerfile](https://docs.docker.com/reference/dockerfile/)

<a name="dk514"></a>
### 8. Does Docker's healthy status guarantee users can access the application?

**Interview answer**

No. A healthcheck observes only its configured command under container conditions. It might check a local endpoint while a real external client is blocked by DNS, host mapping, firewall or an upstream dependency. I validate the path that users use and compare meaningful transaction telemetry. Healthy is one piece of evidence, not an end-to-end service guarantee.

**Follow-up — Can a healthcheck show unhealthy even while the main process is running?**

Yes. For example, the configured command may fail or an application dependency may be unavailable.

*References:* P1 · Documentation-based · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [port publishing](https://docs.docker.com/engine/network/port-publishing/) · [network](https://docs.docker.com/engine/network/)

<a name="dk515"></a>
### 9. Does exit 137 prove Docker killed a container due to memory?

**Interview answer**

No. In typical Unix exit reporting, 137 corresponds to a SIGKILL-style termination, but that can come from an OOM killer, a forced stop or an operator action. I correlate the exact failed container's OOMKilled state, timestamps, host and cgroup events, resource constraints and prior metrics. I avoid increasing memory just because the exit code looks familiar.

**Follow-up — Can an OOM occur before docker stats shows high memory on a replacement?**

Yes. A snapshot of a healthy replacement cannot reconstruct the previous container's peak.

*References:* P1 · Documentation-based · [resource_constraints](https://docs.docker.com/engine/containers/resource_constraints/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/) · [events](https://docs.docker.com/reference/cli/docker/system/events/)

<a name="dk516"></a>
### 10. If docker stats shows 100% CPU, is the entire host saturated?

**Interview answer**

Not necessarily. Docker CPU percentages depend on engine reporting and host core usage; a process can use approximately one CPU's capacity while other cores are idle, or can be limited by quota despite host headroom. I compare host metrics, workload limits and observed latency over time instead of interpreting one point as the total host saturation.

**Follow-up — Can CPU constraints produce latency even without host-wide CPU exhaustion?**

Yes. Quota throttling can constrain the workload independently of other cores.

*References:* P1 · Documentation-based · [stats](https://docs.docker.com/reference/cli/docker/container/stats/) · [resource_constraints](https://docs.docker.com/engine/containers/resource_constraints/)

<a name="topic-2"></a>
## 2. Artifact delivery, registries and builds

**Scenarios**

<a name="dk406"></a>
### 11. CI can build an image, but the production host pulls an old revision. What would you verify?

**Situation and task**

A release passed CI, yet application behavior suggests old code. Scope affected hosts and obtain approved artifact identity before changing tags.

**Action**

I compare the digest produced and pushed by CI with the intended deployment reference, the image ID of the running container and repository digests recorded locally. I check whether deployment recreated the container or merely restarted it, and whether an old mutable tag resolved locally. I don't pull or replace production without a reviewed change; I deploy the verified artifact identity to a canary.

**Result to verify**

Confirm actual running image identity and representative feature behavior across affected hosts.

**Rollback boundary**

Restore the last compatible verified digest and deployment declaration if smoke tests fail.

**Follow-up — Does restarting an existing container refresh its image tag?**

No. Restart reuses the original container.

**Prevent recurrence**

Promote immutable digests and capture release-to-artifact evidence.

[Commands and interpretation](../cheatsheets/docker.md#case-dk406)

*References:* P0 · Original scenario · [tag](https://docs.docker.com/reference/cli/docker/image/tag/) · [pull](https://docs.docker.com/reference/cli/docker/image/pull/) · [push](https://docs.docker.com/reference/cli/docker/image/push/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/) · [inspect](https://docs.docker.com/reference/cli/docker/image/inspect/)

<a name="dk407"></a>
### 12. A private image cannot be pulled: unauthorized, denied or not found. What do you do?

**Situation and task**

A CI or deployment pull fails. Establish exact registry, repository, tag/digest, execution identity and whether other clients succeed.

**Action**

I distinguish authentication failure from authorization and absent artifact; a private registry can obscure existence behind access errors. I verify approved identity, token expiry and repository policy without printing credentials, check the exact hostname and image reference, then validate connectivity and TLS separately. I request only the minimum repository pull permission or correct the reference before retrying.

**Result to verify**

Verify pull of the intended immutable artifact using the intended identity, and ensure no unauthorized repository becomes accessible.

**Rollback boundary**

Restore previous credential scope or deployment reference if the change broadens access or wrong content is selected; revoke exposed credentials.

**Follow-up — Is unauthenticated docker login an appropriate diagnostic for someone else's registry?**

No; use a verified authorized account and protected credential delivery.

**Prevent recurrence**

Use scoped credentials, expiry monitoring and repository/digest checks in promotion.

[Commands and interpretation](../cheatsheets/docker.md#case-dk407)

*References:* P0 · Original scenario · [pull](https://docs.docker.com/reference/cli/docker/image/pull/) · [login](https://docs.docker.com/reference/cli/docker/login/) · [tag](https://docs.docker.com/reference/cli/docker/image/tag/) · [ls](https://docs.docker.com/reference/cli/docker/image/ls/)

<a name="dk408"></a>
### 13. The build is slow after a small source change. Where do you start?

**Situation and task**

A routine source-only change increases CI build time. Establish previous and current build logs, context size, cache source and changed files.

**Action**

I inspect cache progress and compare Dockerfile instruction order. I look for copying all sources before dependency installation, changing generated files or an unexpectedly empty cache backend. I verify the lockfile, builder identity and context inputs first, then re-order stable dependencies and scope ignores in a branch. I won't remove tests or pin old vulnerable dependencies just to preserve a fast cache.

**Result to verify**

Verify equivalent tested artifact behavior and measurable improvement during representative builds.

**Rollback boundary**

Revert the Dockerfile adjustment if final image contents or tests change unexpectedly.

**Follow-up — Can changing a file timestamp alone invalidate COPY cache?**

Build cache checks vary by instruction; file modification time alone is generally not part of COPY/ADD cache checksums.

**Prevent recurrence**

Document stable input boundaries, monitor context and cache hit behavior.

[Commands and interpretation](../cheatsheets/docker.md#case-dk408)

*References:* P0 · Original scenario · [invalidation](https://docs.docker.com/build/cache/invalidation/) · [optimize](https://docs.docker.com/build/cache/optimize/) · [context](https://docs.docker.com/build/concepts/context/) · [build](https://docs.docker.com/reference/cli/docker/buildx/build/)

<a name="dk409"></a>
### 14. A container adds hundreds of MB to the image despite deleting build files. What is the cause?

**Situation and task**

A candidate image is unexpectedly large and delivery time worsens. Compare earlier version, target stage, image history and build context.

**Action**

I inspect image history and stage design. Downloading large packages in one layer and deleting in another can keep underlying bytes. I move temporary work into a single appropriate build step or a separate builder stage, copy only needed outputs, and avoid unrelated runtime tools. I validate required libraries so optimization doesn't break startup.

**Result to verify**

Compare unique artifact size and image history, then run final smoke tests and vulnerability checks.

**Rollback boundary**

Restore the prior known-good image if final runtime compatibility or security checks fail.

**Follow-up — Is the sum of all image sizes the exact disk usage of the daemon?**

No; layers may be shared and cache/runtime data add other storage.

**Prevent recurrence**

Set measured size expectations and review build-stage outputs.

[Commands and interpretation](../cheatsheets/docker.md#case-dk409)

*References:* P0 · Original scenario · [multi stage](https://docs.docker.com/build/building/multi-stage/) · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [drivers](https://docs.docker.com/engine/storage/drivers/) · [history](https://docs.docker.com/reference/cli/docker/image/history/) · [ls](https://docs.docker.com/reference/cli/docker/image/ls/)

<a name="dk410"></a>
### 15. A container works locally but fails on ARM production with exec format error. What next?

**Situation and task**

A released artifact starts on one architecture but fails on another. Scope which hosts/platform variants fail and check exact digest/manifest.

**Action**

I verify image OS/architecture and the architecture of bundled application binaries. I check whether the release index contains the intended variant and whether the Dockerfile copied a binary produced for the builder architecture, not the target. I build or select the correct variant, test it using a suitable platform, and promote the approved digest. I also consider malformed scripts or missing shebang if architecture matches.

**Result to verify**

Verify platform-appropriate image and native startup plus representative behavior on the actual target.

**Rollback boundary**

Restore a compatible tested artifact and isolate the affected platform until validation passes.

**Follow-up — Can a valid multi-platform manifest still contain an incompatible application binary?**

Yes. Build an artifact for the selected target platform and test it.

**Prevent recurrence**

Add platform matrix checks, record target architectures and test runtime assets.

[Commands and interpretation](../cheatsheets/docker.md#case-dk410)

*References:* P0 · Original scenario · [multi platform](https://docs.docker.com/build/building/multi-platform/) · [build](https://docs.docker.com/reference/cli/docker/buildx/build/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/) · [inspect](https://docs.docker.com/reference/cli/docker/image/inspect/)

**Tricky questions**

<a name="dk503"></a>
### 16. If I change a tag in the registry, will running containers automatically update?

**Interview answer**

No. A running container was created from a specific image identity. Repointing a tag does not modify its existing filesystem or process. A fresh pull and recreate under the deployment workflow is needed to adopt intentional new content. I compare the actual running image ID and verified digest rather than relying on the text of a mutable tag.

**Follow-up — What if a container was originally launched by a tag instead of a digest?**

Its created image identity is still fixed; check it with inspect.

*References:* P1 · Documentation-based · [tag](https://docs.docker.com/reference/cli/docker/image/tag/) · [pull](https://docs.docker.com/reference/cli/docker/image/pull/) · [run](https://docs.docker.com/engine/containers/run/)

<a name="dk505"></a>
### 17. Does using a small base image guarantee a secure runtime?

**Interview answer**

No. A smaller image may have fewer packages and reduce attack surface, but the retained application and libraries may still be vulnerable. An unsuitable base can also hide compatibility or debugging issues. I choose a trusted maintained base appropriate to the workload, scan the final image, minimize runtime privileges and patch through a reviewed artifact update process.

**Follow-up — Can an image with zero reported CVEs still be risky?**

Yes. Scanner coverage and vulnerability intelligence are incomplete, and runtime configuration matters.

*References:* P1 · Documentation-based · [security](https://docs.docker.com/engine/security/) · [multi stage](https://docs.docker.com/build/building/multi-stage/) · [attestations](https://docs.docker.com/build/metadata/attestations/)

<a name="dk506"></a>
### 18. If a secret is removed with RUN rm, is it absent from the image?

**Interview answer**

Not necessarily. Image layers retain previous changes. If a secret was copied in an earlier layer, deleting the visible file later can leave the content in underlying layers. It may also appear in build metadata or logs. I would rotate the affected credential and rebuild from clean inputs using a secret mount, then validate the produced artifact and incident scope.

**Follow-up — Does a multi-stage build always guarantee no build secret leakage?**

No. The build process can copy secrets into final artifacts or logs, and builder artifacts/cache can carry risk.

*References:* P1 · Documentation-based · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [drivers](https://docs.docker.com/engine/storage/drivers/) · [secrets](https://docs.docker.com/build/building/secrets/)

<a name="dk507"></a>
### 19. Is docker build --no-cache equivalent to --pull?

**Interview answer**

No. No-cache tells the builder not to reuse ordinary cached build results; pull requests checking for newer versions of referenced base images. They address different aspects of freshness. Even with both, an unpinned remote dependency can change across executions. For predictable production builds I track base digests and dependency lockfiles and change them intentionally rather than treating flags as reproducibility guarantees.

**Follow-up — If the base is pinned by digest, will pull choose a new version automatically?**

No. Update the digest explicitly to select different content.

*References:* P1 · Documentation-based · [build](https://docs.docker.com/reference/cli/docker/buildx/build/) · [invalidation](https://docs.docker.com/build/cache/invalidation/)

<a name="dk518"></a>
### 20. If an image build succeeds, does that prove the image can run in production?

**Interview answer**

No. A successful build demonstrates only the build steps that actually executed. The runtime stage may lack a library, expect different permissions, expose the wrong port or be incompatible with the target architecture and config. I test the final digest with production-like parameters in an authorized test environment, then validate the real deployment and known rollback path.

**Follow-up — Why should test-stage success not be the only release gate?**

It can verify application behavior in a different filesystem or identity than the final runtime.

*References:* P1 · Documentation-based · [build](https://docs.docker.com/reference/cli/docker/buildx/build/) · [multi stage](https://docs.docker.com/build/building/multi-stage/) · [dockerfile](https://docs.docker.com/reference/dockerfile/)

<a name="topic-3"></a>
## 3. Connectivity and service discovery

**Scenarios**

<a name="dk411"></a>
### 21. An API is running but clients cannot reach host port 8080. How do you isolate it?

**Situation and task**

The API status is running but requests from outside fail. Ask which source client, expected address, protocol and whether the failure is timeout, refusal or HTTP error.

**Action**

I check the exact running container, published mapping and expected address. Then I inspect the actual listener in the container and from the host or approved peer. I distinguish internal loopback binding, wrong target port, host loopback-only mapping, firewall policy and app readiness. I use a bounded representative request and correct only the intended mapping or listener.

**Result to verify**

Verify request success from intended clients and denied access from unauthorized paths.

**Rollback boundary**

Roll back the deployment configuration if exposure exceeds policy or the corrected route remains unhealthy.

**Follow-up — Does a container listening on 127.0.0.1 necessarily accept Docker published traffic?**

No. Use the intended container interface and restrict published exposure separately.

**Prevent recurrence**

Version network declarations and test both reachability and isolation.

[Commands and interpretation](../cheatsheets/docker.md#case-dk411)

*References:* P0 · Original scenario · [port publishing](https://docs.docker.com/engine/network/port-publishing/) · [port](https://docs.docker.com/reference/cli/docker/container/port/) · [network](https://docs.docker.com/engine/network/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/) · [bridge](https://docs.docker.com/engine/network/drivers/bridge/)

<a name="dk412"></a>
### 22. An API can reach the database only through a hard-coded IP, then fails after recreation. Why?

**Situation and task**

Application error indicates connection refused or unknown host after database container recreation. Determine names, network memberships and database's actual listener.

**Action**

I compare both containers' networks and service aliases, then test DNS resolution from the API container or an approved diagnostic on the same network. I use the declared service name and container port rather than a transient address, and ensure data readiness and protocol credentials separately. I avoid publishing the database externally as a workaround for a local network mismatch.

**Result to verify**

Recreate an isolated database instance or validate a staged restart and confirm the API reconnects by service name.

**Rollback boundary**

Restore the previous network declaration or application config if other clients lose connectivity, preserving data mappings.

**Follow-up — Would localhost in the API always resolve to the database?**

No. It normally means the API's own namespace.

**Prevent recurrence**

Use reviewed service discovery names and retry logic; test container replacement.

[Commands and interpretation](../cheatsheets/docker.md#case-dk412)

*References:* P0 · Original scenario · [bridge](https://docs.docker.com/engine/network/drivers/bridge/) · [network](https://docs.docker.com/engine/network/) · [networking](https://docs.docker.com/compose/how-tos/networking/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/)

**Tricky questions**

<a name="dk501"></a>
### 23. Does EXPOSE publish a host port?

**Interview answer**

No. It documents the intended port. Reachability depends on the runtime networking setup. I still need an explicit port publication for host access on an ordinary bridge or a proxy/network path for container-to-container communication. I verify actual host and container ports and listeners instead of treating EXPOSE as a firewall rule.

**Follow-up — What can docker run -P do?**

Publish exposed ports to automatically allocated host ports, subject to networking mode.

*References:* P1 · Documentation-based · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [port publishing](https://docs.docker.com/engine/network/port-publishing/)

<a name="dk508"></a>
### 24. Will EXPOSE 80 and -p 8080:80 fix an app listening only on localhost?

**Interview answer**

Not necessarily. Publishing forwards traffic to the target container port through the configured network path. If the application accepts only traffic on its own loopback, external peers or forwarded traffic can still fail even when the mapping is correct. I check the application bind address, port and network scope separately, then restrict exposure at the host or upstream boundary.

**Follow-up — Can a process on container loopback still serve a curl inside the same container?**

Yes; that misleading successful check does not prove reachability from any other namespace.

*References:* P1 · Documentation-based · [port publishing](https://docs.docker.com/engine/network/port-publishing/) · [network](https://docs.docker.com/engine/network/) · [run](https://docs.docker.com/engine/containers/run/)

<a name="dk509"></a>
### 25. Can two containers use port 8080 at the same time?

**Interview answer**

Yes, normally each container has its own network namespace and can listen on the same internal port. The conflict occurs when both try to publish the same host address, protocol and port, or share host networking and bind colliding addresses. I give them distinct host mappings or let an internal network and reverse proxy select the appropriate service.

**Follow-up — Can two distinct host addresses publish the same numeric port?**

Potentially, if binding and platform networking allow it and no wildcard listener conflicts.

*References:* P1 · Documentation-based · [port publishing](https://docs.docker.com/engine/network/port-publishing/) · [network](https://docs.docker.com/engine/network/)

<a name="topic-4"></a>
## 4. Storage, mounts and resource pressure

**Scenarios**

<a name="dk413"></a>
### 26. After deployment, the API starts with an empty database. What is your response?

**Situation and task**

A recreated stateful service shows missing customer records. Stop risky writes and preserve affected and prior containers, volumes and backups before touching data.

**Action**

I compare mount identity, destination, expected database version and Compose project name against the known-good deployment. A new anonymous or differently named volume can present a fresh database; a changed mount path can hide old content. I keep evidence, confirm the authoritative dataset with the owner and use the approved restore or reconnection path. I reconcile writes made to the wrong dataset before returning traffic.

**Result to verify**

Verify approved record counts, application transaction and a tested backup/recovery procedure across recreation.

**Rollback boundary**

If data mapping is uncertain or a test changes record state, stop the rollout and preserve all copies rather than switching blindly.

**Follow-up — Does deleting the new volume restore the old database?**

No. It may destroy new writes and is not a reconciliation plan.

**Prevent recurrence**

Use explicit volume identity, tested restores and release preflight checks.

[Commands and interpretation](../cheatsheets/docker.md#case-dk413)

*References:* P0 · Original scenario · [volumes](https://docs.docker.com/engine/storage/volumes/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/) · [bind mounts](https://docs.docker.com/engine/storage/bind-mounts/) · [ls](https://docs.docker.com/reference/cli/docker/volume/ls/)

<a name="dk414"></a>
### 27. A bind mount makes the executable disappear or creates a permissions problem. What would you check?

**Situation and task**

A runtime fails after a configuration update. Establish whether mount metadata changed, which source path is expected and whether the application UID changed.

**Action**

I inspect actual mount type, destination, source and read-only flag, then compare the image's expected files with the mounted path in a safe environment. A mount over a populated image directory can obscure these files. I confirm the daemon host path exists and process permissions match, then adjust a narrowly scoped mount or ownership only after validating the dataset.

**Result to verify**

Validate expected files, effective user access and application health without widening unrelated host permissions.

**Rollback boundary**

Restore the previous mount declaration and compatible image if startup or permitted writes fail.

**Follow-up — Should I chmod -R 777 on the source path?**

No; investigate and grant only the intended permissions under security policy.

**Prevent recurrence**

Use explicit mount paths, required-file checks and numeric UID/GID documentation.

[Commands and interpretation](../cheatsheets/docker.md#case-dk414)

*References:* P0 · Original scenario · [bind mounts](https://docs.docker.com/engine/storage/bind-mounts/) · [volumes](https://docs.docker.com/engine/storage/volumes/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/) · [dockerfile](https://docs.docker.com/reference/dockerfile/)

<a name="dk415"></a>
### 28. A Docker host unexpectedly runs out of disk. What is safe to check first?

**Situation and task**

A host exceeds disk thresholds and deployments fail. Determine affected filesystems and services, preserve state and stop unnecessary new builds or writes if authorized.

**Action**

I inspect host block and inode availability and Docker disk accounting to distinguish images, build cache, writable layers, logs and volumes. I inspect known image/container owners and retention requirements. I avoid blanket prune commands, especially volume cleanup, and request targeted cleanup only after identifying unused objects and keeping recovery artifacts. I plan controlled log rotation or storage expansion if active data is the cause.

**Result to verify**

Confirm disk and inode headroom, current service health and ability to perform expected deployments while preserving recovery images.

**Rollback boundary**

Stop cleanup or revert proposed lifecycle policy if required artifact or dataset retention is uncertain. Restore only from verified backups if necessary.

**Follow-up — Does a reclaimable label authorize deletion?**

No. It indicates a tool estimate, not operational approval or business retention requirements.

**Prevent recurrence**

Set log/build-cache retention and storage alerts; document protected data and images.

[Commands and interpretation](../cheatsheets/docker.md#case-dk415)

*References:* P0 · Original scenario · [df](https://docs.docker.com/reference/cli/docker/system/df/) · [pruning](https://docs.docker.com/engine/manage-resources/pruning/) · [configure](https://docs.docker.com/engine/logging/configure/) · [volumes](https://docs.docker.com/engine/storage/volumes/)

**Tricky questions**

<a name="dk510"></a>
### 29. Will a named volume keep data forever after docker compose down?

**Interview answer**

Named volumes are normally retained when Compose down is run without removal flags, and can be reused if the project and declaration identify the same named volume. This does not protect against explicit removal, disk failure, a changed name, or application corruption. Anonymous volumes have different reuse behavior. I use explicit durable storage and backups, and verify restoration rather than promising permanence.

**Follow-up — Does down -v preserve Compose-managed named volumes?**

No; it requests removal of declared named and attached anonymous volumes. External volumes are managed separately.

*References:* P1 · Documentation-based · [volumes](https://docs.docker.com/engine/storage/volumes/) · [compose application model](https://docs.docker.com/compose/intro/compose-application-model/) · [down](https://docs.docker.com/reference/cli/docker/compose/down/)

<a name="dk511"></a>
### 30. If a mount overlays /app, are files originally in the image deleted?

**Interview answer**

No; a mount can obscure the image's contents at that path while the container is running. A bind mount with an empty host directory can make packaged files appear missing. A newly created empty volume may be populated from image contents under the normal copy behavior, so volume and bind behavior are not interchangeable. I inspect the mount and verified image before changing anything.

**Follow-up — Can the hidden files reappear in a container recreated without the mount?**

Yes, if those files belong to the image and its runtime configuration permits access.

*References:* P1 · Documentation-based · [bind mounts](https://docs.docker.com/engine/storage/bind-mounts/) · [volumes](https://docs.docker.com/engine/storage/volumes/) · [drivers](https://docs.docker.com/engine/storage/drivers/)

<a name="dk512"></a>
### 31. Does killing a container and launching it again preserve all files?

**Interview answer**

Stopping and starting the same container normally preserves its writable layer, while removing it and creating another container loses ordinary changes stored in that layer. Mounted volumes or external storage can preserve appropriate data if correctly reattached. I don't use manual file changes in a running container as a release mechanism or assume a new instance has old local state.

**Follow-up — Does docker run --rm always remove named volumes?**

No; --rm also removes associated anonymous volumes, but named volumes are independently managed.

*References:* P1 · Documentation-based · [run](https://docs.docker.com/engine/containers/run/) · [volumes](https://docs.docker.com/engine/storage/volumes/) · [drivers](https://docs.docker.com/engine/storage/drivers/)

<a name="topic-5"></a>
## 5. Compose, logs and recovery

**Scenarios**

<a name="dk416"></a>
### 32. Compose starts the API before its database is ready. How do you fix it?

**Situation and task**

Startup intermittently fails after stack recreation; identify whether the database process merely started or its protocol is actually ready.

**Action**

I correlate database startup logs and health state with API error timing. I add an appropriate database healthcheck, configure startup dependency to wait for a successful check where supported and keep API retry/backoff bounded. I don't hardcode a fixed sleep as the only mitigation; I test a delayed database and a later transient outage to prove application recovery.

**Result to verify**

Verify API serves an end-to-end transaction after delayed startup and reconnects after a controlled dependency restart.

**Rollback boundary**

Restore earlier compatible stack or configuration if dependency checks block healthy releases indefinitely.

**Follow-up — Does service_healthy solve network or credential errors?**

No; readiness of the dependency does not prove the caller uses the right configuration.

**Prevent recurrence**

Version readiness policy and exercise delayed-dependency cases in CI.

[Commands and interpretation](../cheatsheets/docker.md#case-dk416)

*References:* P0 · Original scenario · [startup order](https://docs.docker.com/compose/how-tos/startup-order/) · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [compose application model](https://docs.docker.com/compose/intro/compose-application-model/) · [ps](https://docs.docker.com/reference/cli/docker/compose/ps/) · [logs](https://docs.docker.com/reference/cli/docker/compose/logs/)

<a name="dk417"></a>
### 33. A service logs nothing despite errors. What can explain it?

**Situation and task**

An application returns errors but Docker logs is empty. Establish failing container ID, application logging configuration, logging driver and whether logs previously appeared.

**Action**

I verify the service sends stdout/stderr to the expected driver, and whether it instead writes to an internal file, external collector or closed log path. I check bounded recent events and the approved logging destination. If a logging change is required I preserve existing evidence and verify retention before replacing an affected instance. I do not disable security or redirect private logs into a public location.

**Result to verify**

Reproduce a synthetic permitted error and verify timestamped correlation in the intended sink.

**Rollback boundary**

Restore a known-good logging config if retention or application performance worsens.

**Follow-up — Can a log driver make docker logs limited or unavailable?**

Yes; availability depends on driver and configuration.

**Prevent recurrence**

Document stdout/stderr requirements and monitor collector health/rotation.

[Commands and interpretation](../cheatsheets/docker.md#case-dk417)

*References:* P0 · Original scenario · [logs](https://docs.docker.com/reference/cli/docker/container/logs/) · [configure](https://docs.docker.com/engine/logging/configure/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/)

<a name="dk420"></a>
### 34. A production update needs rollback after container startup fails, but the database schema changed. What now?

**Situation and task**

A release introduced a data migration and new container fails smoke tests. Establish migration state, compatibility and user impact; pause risky writes and rollout.

**Action**

I compare current database schema and prior artifact's compatibility before restoring anything. If old code can read and write safely, I can canary the prior verified digest with the correct config and mounts. If incompatible, I coordinate with the data owner on a reviewed forward fix or application-consistent restore, rather than treating an image rollback as a database rollback. I preserve logs and migration evidence.

**Result to verify**

Verify actual image identity, critical transactions, data consistency and service metrics on the selected recovery path.

**Rollback boundary**

Abort image rollback if it cannot operate on the current schema without corruption or data loss. A data restore needs explicit recovery requirements and approval.

**Follow-up — Does changing back to the old image undo external writes?**

No. Container rollback changes application code/config, not already committed database writes.

**Prevent recurrence**

Use backward-compatible migrations, migration records, tested recovery points and explicit rollback criteria.

[Commands and interpretation](../cheatsheets/docker.md#case-dk420)

*References:* P0 · Original scenario · [pull](https://docs.docker.com/reference/cli/docker/image/pull/) · [volumes](https://docs.docker.com/engine/storage/volumes/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/)

**Tricky questions**

<a name="dk513"></a>
### 35. If Compose starts db before api, is a database connection guaranteed?

**Interview answer**

No. Start ordering is not a readiness or connectivity guarantee. The database may still initialize, listen on a different port or require authentication; the API's own configuration can be wrong. A dependency health condition can reduce startup races, while the caller still needs bounded retry behavior and a meaningful success check after the dependency becomes available.

**Follow-up — Can the database become unhealthy after initial readiness passes?**

Yes. Client recovery logic and monitoring still matter.

*References:* P1 · Documentation-based · [startup order](https://docs.docker.com/compose/how-tos/startup-order/) · [networking](https://docs.docker.com/compose/how-tos/networking/)

<a name="dk519"></a>
### 36. Can Docker Compose automatically replace a failed database host on a different machine?

**Interview answer**

Not by default. Ordinary Compose operates an application against a selected Docker environment and defines how services should start together. Local restart behavior does not create cross-host scheduling, replicate local volumes or restore a failed host. I choose an appropriate orchestrator and resilient data architecture for multi-host production recovery and keep Compose for local or deliberately managed single-host stacks.

**Follow-up — Does named volume mean the data is replicated across every Compose host?**

No. Replication depends on the storage driver and external architecture.

*References:* P1 · Documentation-based · [compose application model](https://docs.docker.com/compose/intro/compose-application-model/) · [volumes](https://docs.docker.com/engine/storage/volumes/) · [start containers automatically](https://docs.docker.com/engine/containers/start-containers-automatically/)

<a name="topic-6"></a>
## 6. Security and daemon access

**Scenarios**

<a name="dk418"></a>
### 37. A secret was accidentally included in a Docker image. What do you do?

**Situation and task**

A credential was copied into an image layer, logged during build or published as build metadata. Establish registry scope, affected versions and access under security procedure.

**Action**

I report and contain first: revoke or rotate the exposed credential promptly through the approved owner, identify impacted artifacts, restrict access as appropriate and preserve audit evidence. Deleting a file in a later layer or moving a tag does not guarantee older layers are inaccessible. I rebuild from clean inputs using secret mounts, validate history/artifact metadata without exposing the credential and coordinate removal with registry policy.

**Result to verify**

Verify credential is invalidated, new image and metadata lack the secret, approved workloads access intended resources and no secret remains in distribution paths identified by incident assessment.

**Rollback boundary**

Never roll back to an image known to embed the revoked secret. Keep containment until a safe compatible artifact and rotation are verified.

**Follow-up — Should you just delete the registry tag?**

No. Tag removal doesn't necessarily delete underlying manifests, layers or cached copies.

**Prevent recurrence**

Use build secret mechanisms and pre-publish scanning; restrict CI and registry access.

[Commands and interpretation](../cheatsheets/docker.md#case-dk418)

*References:* P0 · Original scenario · [secrets](https://docs.docker.com/build/building/secrets/) · [security](https://docs.docker.com/engine/security/) · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [attestations](https://docs.docker.com/build/metadata/attestations/) · [history](https://docs.docker.com/reference/cli/docker/image/history/) · [inspect](https://docs.docker.com/reference/cli/docker/image/inspect/)

<a name="dk419"></a>
### 38. A container reports permission denied talking to the Docker daemon. What is appropriate?

**Situation and task**

A user or CI runner can't perform an Engine operation. Determine intended daemon, requester identity, requested action and auth model before changing privileges.

**Action**

I check the selected context, effective endpoint and authorized socket or remote API policy. I distinguish an unavailable daemon from permission denial and avoid adding users to powerful groups or changing socket permissions as a generic fix. I request minimum approved access where business need is established; for a development task rootless mode may be appropriate.

**Result to verify**

Verify only the intended operation on the intended daemon and confirm unrelated workloads remain protected.

**Rollback boundary**

Restore previous access controls if the change widens daemon access; stop if no authorized access path is available.

**Follow-up — Is chmod 666 on docker.sock an acceptable quick fix?**

No. It can grant very powerful daemon access to arbitrary local users.

**Prevent recurrence**

Use documented access policies, scoped runners and regular access review.

[Commands and interpretation](../cheatsheets/docker.md#case-dk419)

*References:* P0 · Original scenario · [security](https://docs.docker.com/engine/security/) · [rootless](https://docs.docker.com/engine/security/rootless/) · [contexts](https://docs.docker.com/engine/manage-resources/contexts/) · [ls](https://docs.docker.com/reference/cli/docker/context/ls/)

**Tricky questions**

<a name="dk517"></a>
### 39. Does the Docker group offer the same security boundary as a normal unprivileged Linux group?

**Interview answer**

No. On a conventional rootful engine, control of the Docker socket is highly privileged; it can enable creation of containers with extensive host access. I treat daemon control as an administrative capability and follow approved access controls. For some development workloads rootless mode can reduce exposure, but it still must be configured and governed appropriately.

**Follow-up — Would you fix access by opening the daemon TCP port without authentication?**

No. Use a secure authorized endpoint and appropriate identity controls.

*References:* P1 · Documentation-based · [security](https://docs.docker.com/engine/security/) · [rootless](https://docs.docker.com/engine/security/rootless/)

## Labs

These are isolated fixture and lab designs, not production commands. No Docker or Podman executable was available in the current workspace; only Lab 3 was executed.

### Lab 1. Loopback port publishing (not executed)

Prerequisite: Docker Engine and a trusted pinned base image in a disposable context. Build a small synthetic image and run a named container listening on a loopback-bound host port; compare EXPOSE metadata vs actual published mapping and test the expected client path. No externally exposed ports; pin a trusted base artifact and use unique fixture names. Acceptance: the client succeeds on the expected loopback port and no other interface is published. Clean up only the named lab container and lab image after verifying ownership.

### Lab 2. Compose discovery and readiness (not executed)

Prerequisite: local Docker Engine and Compose plugin, trusted pinned images and a unique project name. An API peer resolves a database fixture by service name, not a container IP; demonstrate readiness dependency separately from network lookup, then verify expected response after controlled recreation. Acceptance: service-name resolution works, the readiness dependency is distinguishable from DNS, and recreation restores the expected client response. Remove only the verified disposable project and its own data if intentionally created for the lab. No real DB data or secrets.

### Lab 3. Synthetic incident decisions (executed)

Run the offline fixture from the repository root. It uses inspect-like fictional values to distinguish OOM evidence, exit codes, digests, mounts and port publishing. No live engine or data required.

```bash
python3 tools/check_docker_triage.py
```

[Home](../README.md) · [Concepts](docker.md) · [Scenarios and tricky](docker-scenarios-and-tricky.md) · [Debug](../cheatsheets/docker.md)
