# Docker · production checks

[Interview round](../interview-questions/docker.md) · [Home](../README.md) · [Safety and rollback](README.md)

[Exits](#exits) · [Networking](#networking) · [Data](#data)

**R** Check the Docker context and the exact container ID. Docker socket access is privileged. Use only an approved account. Full inspect output may contain secrets.

## Exits

```bash
docker context show
docker ps -a --filter name=api
docker inspect --format '{{.State.Status}} {{.State.ExitCode}} {{.State.OOMKilled}}' api
docker logs --since 10m --tail 60 api
docker stats --no-stream api
```

- `-a` includes stopped containers. Confirm creation time and ID so you do not inspect the replacement. A name filter may match several containers.
- An immediate zero exit can mean the foreground job simply finished. Inspect the expected entrypoint. A nonzero exit with a missing-file message points to paths, mounts or the final image content.
- For 137, correlate OOMKilled with the workload limit and host events. A single stats snapshot of a new process cannot reconstruct a past peak. Log availability depends on driver and retention.
- **C** Canary the corrected image or resource setting. Restore the earlier digest and compatible configuration if restarts continue. Verify a representative transaction and stable restart counts under load.

## Networking

**R** `docker port api` shows published mappings. `docker inspect --format '{{json .NetworkSettings.Networks}}' api` shows network membership. Keep private addresses out of tickets.

1. Distinguish host-to-container traffic from communication between containers. The latter may use container ports and network DNS directly.
2. Check the actual listener inside the appropriate namespace and the published host address. An internal loopback bind or a host mapping limited to loopback can explain failed remote access.
3. **C** Correct the declared network, port or bind address without broadening exposure beyond design. Revert the deployment definition if an unintended route becomes reachable. Verify from the intended client and confirm denied paths through policy tests.

## Data

**R** `docker inspect --format '{{json .Mounts}}' api` shows sources and destinations. A mount can obscure image contents. Check path, read-only flag, effective UID and the expected volume identity.

**C** Keep writes paused if the wrong dataset is mounted. Take a protected recovery point before reconnecting storage. Restore prior mapping only after reconciling competing writes. Verify record counts and an approved read/write check across recreation. **X** Never start with volume deletion or pruning.

## Technical reading

- [docker container logs | Docker Docs](https://docs.docker.com/reference/cli/docker/container/logs/)
- [docker container inspect | Docker Docs](https://docs.docker.com/reference/cli/docker/container/inspect/)
- [docker container ls | Docker Docs](https://docs.docker.com/reference/cli/docker/container/ls/)
- [docker container port | Docker Docs](https://docs.docker.com/reference/cli/docker/container/port/)
- [docker container stats | Docker Docs](https://docs.docker.com/reference/cli/docker/container/stats/)
- [Resource constraints | Docker Docs](https://docs.docker.com/engine/containers/resource_constraints/)
- [Networking overview | Docker Docs](https://docs.docker.com/engine/network/)
- [Volumes | Docker Docs](https://docs.docker.com/engine/storage/volumes/)
- [Dockerfile reference | Docker Docs](https://docs.docker.com/reference/dockerfile/)

## Expanded interview incident cards

[Concepts](../interview-questions/docker.md) · [Scenario practice](../interview-questions/docker-scenarios-and-tricky.md)

The earlier production checks above are retained unchanged. The cards below add incident-specific diagnosis and bounded recovery.

All Docker CLI probes are syntax-checked examples only. Confirm the active Docker context and fictional target, get authorization for remote daemon access, do not disclose container secrets, and avoid destructive cleanup or storage mutation until scope and recovery are established.

## Find the symptom

- [The final image exits but the builder works. What do you check?](#case-dk401)
- [A container exits immediately with code 0. Is it broken?](#case-dk402)
- [A container repeatedly restarts with exit 137. How do you diagnose it?](#case-dk403)
- [A container is running but marked unhealthy. What do you investigate?](#case-dk404)
- [A service stops slowly and is eventually killed. What should you inspect?](#case-dk405)
- [CI can build an image, but the production host pulls an old revision. What would you verify?](#case-dk406)
- [A private image cannot be pulled: unauthorized, denied or not found. What do you do?](#case-dk407)
- [The build is slow after a small source change. Where do you start?](#case-dk408)
- [A container adds hundreds of MB to the image despite deleting build files. What is the cause?](#case-dk409)
- [A container works locally but fails on ARM production with exec format error. What next?](#case-dk410)
- [An API is running but clients cannot reach host port 8080. How do you isolate it?](#case-dk411)
- [An API can reach the database only through a hard-coded IP, then fails after recreation. Why?](#case-dk412)
- [After deployment, the API starts with an empty database. What is your response?](#case-dk413)
- [A bind mount makes the executable disappear or creates a permissions problem. What would you check?](#case-dk414)
- [A Docker host unexpectedly runs out of disk. What is safe to check first?](#case-dk415)
- [Compose starts the API before its database is ready. How do you fix it?](#case-dk416)
- [A service logs nothing despite errors. What can explain it?](#case-dk417)
- [A secret was accidentally included in a Docker image. What do you do?](#case-dk418)
- [A container reports permission denied talking to the Docker daemon. What is appropriate?](#case-dk419)
- [A production update needs rollback after container startup fails, but the database schema changed. What now?](#case-dk420)

## Case DK401

[DK401 · The final image exits but the builder works. What do you check?](../interview-questions/docker-scenarios-and-tricky.md#dk401)

**Scope** — A newly built runtime image fails its startup smoke test; establish the exact image digest, startup command and whether any user requests are impacted.

**R/P · Evidence and commands** —

```bash
docker context show
docker ps -a --filter name=api
docker inspect --format '{{.State.Status}} {{.State.ExitCode}} {{.State.Error}}' api
docker logs --tail 50 api
```

**Interpret** — Compare the actual failed container ID and final stage digest. File-not-found or permission messages identify a path/runtime issue; a zero exit may mean the foreground job completed.

**Mitigate · C** — I’d inspect the exit reason and startup logs, then compare entrypoint, copied paths, runtime libraries and permissions. I’d correct the missing dependency in the final stage. I check whether an unexpected volume overlays the path and whether the executable matches the intended platform, rather than adding a shell only to keep the container alive.

**Rollback** — I’d restore the previous verified digest and compatible mounts if the replacement fails its smoke test.

**Verify** — I’d launch the exact final image with its runtime identity, verify health and confirm expected data survives replacement.

**Prevent** — Run final-image smoke tests in CI, including runtime UID and required mounts.

[multi stage](https://docs.docker.com/build/building/multi-stage/) · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [logs](https://docs.docker.com/reference/cli/docker/container/logs/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/)

## Case DK402

[DK402 · A container exits immediately with code 0. Is it broken?](../interview-questions/docker-scenarios-and-tricky.md#dk402)

**Scope** — A supposed web service disappears from docker ps, yet its recorded exit status is 0. Establish whether it was designed to run continuously or finish.

**R/P · Evidence and commands** —

```bash
docker ps -a --filter name=api
docker inspect --format '{{.State.Status}} {{.State.ExitCode}} {{.Path}} {{json .Args}}' api
docker logs --tail 50 api
```

**Interpret** — Only view command args privately because they may contain sensitive data. Verify zero exit alongside entrypoint and intended lifecycle.

**Mitigate · C** — I compare the requested command, entrypoint and expected lifecycle. An init script may have started a daemon in the background and exited, or the container may correctly be a one-shot job. For a continuous service I correct the command to execute the main foreground process with graceful signal handling rather than adding arbitrary sleep or an infinite loop.

**Rollback** — Restore prior command or image if the canary fails to serve requests or terminates unexpectedly.

**Verify** — Verify the intended process stays running and application health succeeds, or that a finite job produces its expected artifact.

**Prevent** — Document service versus batch lifecycle and run final container smoke tests.

[run](https://docs.docker.com/engine/containers/run/) · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [ls](https://docs.docker.com/reference/cli/docker/container/ls/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/)

## Case DK403

[DK403 · A container repeatedly restarts with exit 137. How do you diagnose it?](../interview-questions/docker-scenarios-and-tricky.md#dk403)

**Scope** — A production API is restarting and capacity is falling. Pause rollout; identify failing IDs, restart count, previous release, resource limits and time of failure.

**R/P · Evidence and commands** —

```bash
docker inspect --format '{{.State.ExitCode}} {{.State.OOMKilled}} {{.RestartCount}} {{.HostConfig.Memory}}' api
docker stats --no-stream api
docker events --since 10m --until "$(date -u +%Y-%m-%dT%H:%M:%SZ)" --filter type=container --filter container=api
```

**Interpret** — Check historical exact IDs because names can be reused. OOMKilled=true is useful evidence, not a memory sizing baseline; inspect authorized host telemetry too.

**Mitigate · C** — I check OOMKilled, termination timestamps, memory limit and host events. A SIGKILL may also result from an operator, stop timeout or another cause, so I don't infer OOM from 137 alone. I compare historical workload demand, memory indicators, health and startup logs; if the limit is inadequate, use a controlled canary with an approved adjustment and sufficient host headroom, or roll back a new memory regression.

**Rollback** — Roll back incompatible resource changes or restore prior verified image if failure continues or another workload is pressured.

**Verify** — Confirm running version, stable restart count, memory trend and representative requests under agreed traffic.

**Prevent** — Track per-container memory, host pressure and release-related memory regressions.

[inspect](https://docs.docker.com/reference/cli/docker/container/inspect/) · [events](https://docs.docker.com/reference/cli/docker/system/events/) · [resource_constraints](https://docs.docker.com/engine/containers/resource_constraints/) · [stats](https://docs.docker.com/reference/cli/docker/container/stats/) · [start containers automatically](https://docs.docker.com/engine/containers/start-containers-automatically/)

## Case DK404

[DK404 · A container is running but marked unhealthy. What do you investigate?](../interview-questions/docker-scenarios-and-tricky.md#dk404)

**Scope** — Health status failed while the primary process remains running. Establish user-visible impact and whether all replicas or only the new release are affected.

**R/P · Evidence and commands** —

```bash
docker inspect --format '{{json .State.Health}}' api
docker logs --since 10m --tail 60 api
```

**Interpret** — Health output may contain sensitive data. Nil health can mean no check configured; compare probe exit codes and timing to the application's actual behavior.

**Mitigate · C** — I inspect configured health timings and the latest health entries, compare probe behavior with a direct representative request from the intended client, and check whether the required tool exists in the image. I consider initialization time, incorrect path, dependency outage and permission differences. If the probe is wrong, correct it deliberately; if the service is failing, fix or roll back the actual problem.

**Rollback** — Restore prior compatible configuration or image if the candidate worsens real health; don't simply disable the check.

**Verify** — Confirm sustained healthy status and successful transactions, not just a green probe.

**Prevent** — Use realistic startup grace and bounded dependency-aware health tests.

[dockerfile](https://docs.docker.com/reference/dockerfile/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/) · [logs](https://docs.docker.com/reference/cli/docker/container/logs/) · [startup order](https://docs.docker.com/compose/how-tos/startup-order/)

## Case DK405

[DK405 · A service stops slowly and is eventually killed. What should you inspect?](../interview-questions/docker-scenarios-and-tricky.md#dk405)

**Scope** — A deployment window shows interrupted requests or incomplete shutdown when replacing a container. Determine the configured stop signal and grace period, and whether an application worker drains requests.

**R/P · Evidence and commands** —

```bash
docker inspect --format '{{.Config.StopSignal}} {{.State.ExitCode}}' api
docker logs --since 10m --tail 60 api
docker events --since 10m --until "$(date -u +%Y-%m-%dT%H:%M:%SZ)" --filter type=container
```

**Interpret** — Validate events against rollout timeline. Repeated force kills require investigation before extending timeouts or retrying.

**Mitigate · C** — I examine the entrypoint and process model, correlate termination events and application logs, and check whether a wrapper forwards signals or execs the workload. I ensure graceful shutdown handles requests, flushes state and exits in an agreed period. If the workload needs more time, adjust it only after proving the behavior and protecting deployment capacity.

**Rollback** — Restore last known-good image/stop configuration if graceful drain or service availability fails.

**Verify** — Verify accepted requests complete or are safely retried; process exits normally within the shutdown window, then representative traffic recovers.

**Prevent** — Test SIGTERM handling in controlled CI and document shutdown time and data safety.

[run](https://docs.docker.com/engine/containers/run/) · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/) · [events](https://docs.docker.com/reference/cli/docker/system/events/)

## Case DK406

[DK406 · CI can build an image, but the production host pulls an old revision. What would you verify?](../interview-questions/docker-scenarios-and-tricky.md#dk406)

**Scope** — A release passed CI, yet application behavior suggests old code. Scope affected hosts and obtain approved artifact identity before changing tags.

**R/P · Evidence and commands** —

```bash
# R: set IMAGE_ID to the verified local image ID first.
docker inspect --format '{{.Config.Image}} {{.Image}}' api
docker image inspect --format '{{json .RepoDigests}}' "$IMAGE_ID"
```

**Interpret** — A configured tag is not proof of the running content; compare IDs and registry manifests with CI records. A locally built image may have no RepoDigests value until distributed or pulled; use recorded provenance.

**Mitigate · C** — I compare the digest produced and pushed by CI with the intended deployment reference, the image ID of the running container and repository digests recorded locally. I check whether deployment recreated the container or merely restarted it, and whether an old mutable tag resolved locally. I don't pull or replace production without a reviewed change; I deploy the verified artifact identity to a canary.

**Rollback** — Restore the last compatible verified digest and deployment declaration if smoke tests fail.

**Verify** — Confirm actual running image identity and representative feature behavior across affected hosts.

**Prevent** — Promote immutable digests and capture release-to-artifact evidence.

[tag](https://docs.docker.com/reference/cli/docker/image/tag/) · [pull](https://docs.docker.com/reference/cli/docker/image/pull/) · [push](https://docs.docker.com/reference/cli/docker/image/push/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/) · [inspect](https://docs.docker.com/reference/cli/docker/image/inspect/)

## Case DK407

[DK407 · A private image cannot be pulled: unauthorized, denied or not found. What do you do?](../interview-questions/docker-scenarios-and-tricky.md#dk407)

**Scope** — A CI or deployment pull fails. Establish exact registry, repository, tag/digest, execution identity and whether other clients succeed.

**R/P · Evidence and commands** —

```bash
docker context show
docker image ls --digests
# P only with approval against the intended registry:
# docker pull registry.example.com/team/api@sha256:<verified-digest>
```

**Interpret** — Do not copy auth configuration or token into an incident ticket. Correlate the supplied pull error and registry audit records to identify 401/403/reference errors.

**Mitigate · C** — I distinguish authentication failure from authorization and absent artifact; a private registry can obscure existence behind access errors. I verify approved identity, token expiry and repository policy without printing credentials, check the exact hostname and image reference, then validate connectivity and TLS separately. I request only the minimum repository pull permission or correct the reference before retrying.

**Rollback** — Restore previous credential scope or deployment reference if the change broadens access or wrong content is selected; revoke exposed credentials.

**Verify** — Verify pull of the intended immutable artifact using the intended identity, and ensure no unauthorized repository becomes accessible.

**Prevent** — Use scoped credentials, expiry monitoring and repository/digest checks in promotion.

[pull](https://docs.docker.com/reference/cli/docker/image/pull/) · [login](https://docs.docker.com/reference/cli/docker/login/) · [tag](https://docs.docker.com/reference/cli/docker/image/tag/) · [ls](https://docs.docker.com/reference/cli/docker/image/ls/)

## Case DK408

[DK408 · The build is slow after a small source change. Where do you start?](../interview-questions/docker-scenarios-and-tricky.md#dk408)

**Scope** — A routine source-only change increases CI build time. Establish previous and current build logs, context size, cache source and changed files.

**R/P · Evidence and commands** —

```bash
# P: run only in a disposable build workspace with authorized inputs
# docker buildx build --progress=plain --load -t interview-api:lab .
```

**Interpret** — Use build logs to locate uncached work. A large build context or changed previous layer can trigger repeated dependency operations.

**Mitigate · C** — I inspect cache progress and compare Dockerfile instruction order. I look for copying all sources before dependency installation, changing generated files or an unexpectedly empty cache backend. I verify the lockfile, builder identity and context inputs first, then re-order stable dependencies and scope ignores in a branch. I won't remove tests or pin old vulnerable dependencies just to preserve a fast cache.

**Rollback** — Revert the Dockerfile adjustment if final image contents or tests change unexpectedly.

**Verify** — Verify equivalent tested artifact behavior and measurable improvement during representative builds.

**Prevent** — Document stable input boundaries, monitor context and cache hit behavior.

[invalidation](https://docs.docker.com/build/cache/invalidation/) · [optimize](https://docs.docker.com/build/cache/optimize/) · [context](https://docs.docker.com/build/concepts/context/) · [build](https://docs.docker.com/reference/cli/docker/buildx/build/)

## Case DK409

[DK409 · A container adds hundreds of MB to the image despite deleting build files. What is the cause?](../interview-questions/docker-scenarios-and-tricky.md#dk409)

**Scope** — A candidate image is unexpectedly large and delivery time worsens. Compare earlier version, target stage, image history and build context.

**R/P · Evidence and commands** —

```bash
# R: set IMAGE_ID to the verified local image ID first.
docker image history "$IMAGE_ID"
docker image ls --digests
docker system df
```

**Interpret** — Inspect history privately; commands and build arguments can expose data. Layer and aggregate disk usage are different measures.

**Mitigate · C** — I inspect image history and stage design. Downloading large packages in one layer and deleting in another can keep underlying bytes. I move temporary work into a single appropriate build step or a separate builder stage, copy only needed outputs, and avoid unrelated runtime tools. I validate required libraries so optimization doesn't break startup.

**Rollback** — Restore the prior known-good image if final runtime compatibility or security checks fail.

**Verify** — Compare unique artifact size and image history, then run final smoke tests and vulnerability checks.

**Prevent** — Set measured size expectations and review build-stage outputs.

[multi stage](https://docs.docker.com/build/building/multi-stage/) · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [drivers](https://docs.docker.com/engine/storage/drivers/) · [history](https://docs.docker.com/reference/cli/docker/image/history/) · [ls](https://docs.docker.com/reference/cli/docker/image/ls/)

## Case DK410

[DK410 · A container works locally but fails on ARM production with exec format error. What next?](../interview-questions/docker-scenarios-and-tricky.md#dk410)

**Scope** — A released artifact starts on one architecture but fails on another. Scope which hosts/platform variants fail and check exact digest/manifest.

**R/P · Evidence and commands** —

```bash
# R: set IMAGE_ID to the verified local image ID first.
docker image inspect --format '{{.Os}}/{{.Architecture}}' "$IMAGE_ID"
# P with approved registry access:
# docker buildx imagetools inspect registry.example.com/team/api@sha256:<verified-index-digest>
```

**Interpret** — Distinguish the index and platform manifests. An image's architecture field alone cannot prove every copied binary matches.

**Mitigate · C** — I verify image OS/architecture and the architecture of bundled application binaries. I check whether the release index contains the intended variant and whether the Dockerfile copied a binary produced for the builder architecture, not the target. I build or select the correct variant, test it using a suitable platform, and promote the approved digest. I also consider malformed scripts or missing shebang if architecture matches.

**Rollback** — Restore a compatible tested artifact and isolate the affected platform until validation passes.

**Verify** — Verify platform-appropriate image and native startup plus representative behavior on the actual target.

**Prevent** — Add platform matrix checks, record target architectures and test runtime assets.

[multi platform](https://docs.docker.com/build/building/multi-platform/) · [build](https://docs.docker.com/reference/cli/docker/buildx/build/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/) · [inspect](https://docs.docker.com/reference/cli/docker/image/inspect/)

## Case DK411

[DK411 · An API is running but clients cannot reach host port 8080. How do you isolate it?](../interview-questions/docker-scenarios-and-tricky.md#dk411)

**Scope** — The API status is running but requests from outside fail. Ask which source client, expected address, protocol and whether the failure is timeout, refusal or HTTP error.

**R/P · Evidence and commands** —

```bash
docker port api
docker inspect --format '{{json .NetworkSettings.Ports}}' api
# P approved target only: curl --max-time 5 -fsS http://127.0.0.1:8080/health
```

**Interpret** — A mapping alone doesn't prove a listener exists. Use authorized internal checks if available; do not add exposed ports to production just to probe.

**Mitigate · C** — I check the exact running container, published mapping and expected address. Then I inspect the actual listener in the container and from the host or approved peer. I distinguish internal loopback binding, wrong target port, host loopback-only mapping, firewall policy and app readiness. I use a bounded representative request and correct only the intended mapping or listener.

**Rollback** — Roll back the deployment configuration if exposure exceeds policy or the corrected route remains unhealthy.

**Verify** — Verify request success from intended clients and denied access from unauthorized paths.

**Prevent** — Version network declarations and test both reachability and isolation.

[port publishing](https://docs.docker.com/engine/network/port-publishing/) · [port](https://docs.docker.com/reference/cli/docker/container/port/) · [network](https://docs.docker.com/engine/network/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/) · [bridge](https://docs.docker.com/engine/network/drivers/bridge/)

## Case DK412

[DK412 · An API can reach the database only through a hard-coded IP, then fails after recreation. Why?](../interview-questions/docker-scenarios-and-tricky.md#dk412)

**Scope** — Application error indicates connection refused or unknown host after database container recreation. Determine names, network memberships and database's actual listener.

**R/P · Evidence and commands** —

```bash
docker inspect --format '{{json .NetworkSettings.Networks}}' api
docker inspect --format '{{json .NetworkSettings.Networks}}' db
# R if an approved tool exists: docker exec api getent hosts db
```

**Interpret** — Inspect network output privately. An absent DNS alias or lack of common network is evidence; verify the database listener before changing topology.

**Mitigate · C** — I compare both containers' networks and service aliases, then test DNS resolution from the API container or an approved diagnostic on the same network. I use the declared service name and container port rather than a transient address, and ensure data readiness and protocol credentials separately. I avoid publishing the database externally as a workaround for a local network mismatch.

**Rollback** — Restore the previous network declaration or application config if other clients lose connectivity, preserving data mappings.

**Verify** — Recreate an isolated database instance or validate a staged restart and confirm the API reconnects by service name.

**Prevent** — Use reviewed service discovery names and retry logic; test container replacement.

[bridge](https://docs.docker.com/engine/network/drivers/bridge/) · [network](https://docs.docker.com/engine/network/) · [networking](https://docs.docker.com/compose/how-tos/networking/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/)

## Case DK413

[DK413 · After deployment, the API starts with an empty database. What is your response?](../interview-questions/docker-scenarios-and-tricky.md#dk413)

**Scope** — A recreated stateful service shows missing customer records. Stop risky writes and preserve affected and prior containers, volumes and backups before touching data.

**R/P · Evidence and commands** —

```bash
docker inspect --format '{{json .Mounts}}' db
docker volume ls
docker ps -a --filter name=db
```

**Interpret** — Mount sources and destination establish a candidate mismatch; use authorized data checks, don't assume volume names prove content.

**Mitigate · C** — I compare mount identity, destination, expected database version and Compose project name against the known-good deployment. A new anonymous or differently named volume can present a fresh database; a changed mount path can hide old content. I keep evidence, confirm the authoritative dataset with the owner and use the approved restore or reconnection path. I reconcile writes made to the wrong dataset before returning traffic.

**Rollback** — If data mapping is uncertain or a test changes record state, stop the rollout and preserve all copies rather than switching blindly.

**Verify** — Verify approved record counts, application transaction and a tested backup/recovery procedure across recreation.

**Prevent** — Use explicit volume identity, tested restores and release preflight checks.

[volumes](https://docs.docker.com/engine/storage/volumes/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/) · [bind mounts](https://docs.docker.com/engine/storage/bind-mounts/) · [ls](https://docs.docker.com/reference/cli/docker/volume/ls/)

## Case DK414

[DK414 · A bind mount makes the executable disappear or creates a permissions problem. What would you check?](../interview-questions/docker-scenarios-and-tricky.md#dk414)

**Scope** — A runtime fails after a configuration update. Establish whether mount metadata changed, which source path is expected and whether the application UID changed.

**R/P · Evidence and commands** —

```bash
docker inspect --format '{{json .Mounts}}' api
docker inspect --format '{{.Config.User}}' api
# R privately and if tools exist: docker exec api id
```

**Interpret** — A mount at the application path may mask image files. Check the verified source on the daemon host with approved permission; avoid dumping entire filesystem.

**Mitigate · C** — I inspect actual mount type, destination, source and read-only flag, then compare the image's expected files with the mounted path in a safe environment. A mount over a populated image directory can obscure these files. I confirm the daemon host path exists and process permissions match, then adjust a narrowly scoped mount or ownership only after validating the dataset.

**Rollback** — Restore the previous mount declaration and compatible image if startup or permitted writes fail.

**Verify** — Validate expected files, effective user access and application health without widening unrelated host permissions.

**Prevent** — Use explicit mount paths, required-file checks and numeric UID/GID documentation.

[bind mounts](https://docs.docker.com/engine/storage/bind-mounts/) · [volumes](https://docs.docker.com/engine/storage/volumes/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/) · [dockerfile](https://docs.docker.com/reference/dockerfile/)

## Case DK415

[DK415 · A Docker host unexpectedly runs out of disk. What is safe to check first?](../interview-questions/docker-scenarios-and-tricky.md#dk415)

**Scope** — A host exceeds disk thresholds and deployments fail. Determine affected filesystems and services, preserve state and stop unnecessary new builds or writes if authorized.

**R/P · Evidence and commands** —

```bash
df -h
df -i
docker system df -v
docker ps -a
```

**Interpret** — Look for host versus Docker accounting differences; shared layers and active logs may make totals hard to compare. Output can be large.

**Mitigate · C** — I inspect host block and inode availability and Docker disk accounting to distinguish images, build cache, writable layers, logs and volumes. I inspect known image/container owners and retention requirements. I avoid blanket prune commands, especially volume cleanup, and request targeted cleanup only after identifying unused objects and keeping recovery artifacts. I plan controlled log rotation or storage expansion if active data is the cause.

**Rollback** — Stop cleanup or revert proposed lifecycle policy if required artifact or dataset retention is uncertain. Restore only from verified backups if necessary.

**Verify** — Confirm disk and inode headroom, current service health and ability to perform expected deployments while preserving recovery images.

**Prevent** — Set log/build-cache retention and storage alerts; document protected data and images.

[df](https://docs.docker.com/reference/cli/docker/system/df/) · [pruning](https://docs.docker.com/engine/manage-resources/pruning/) · [configure](https://docs.docker.com/engine/logging/configure/) · [volumes](https://docs.docker.com/engine/storage/volumes/)

## Case DK416

[DK416 · Compose starts the API before its database is ready. How do you fix it?](../interview-questions/docker-scenarios-and-tricky.md#dk416)

**Scope** — Startup intermittently fails after stack recreation; identify whether the database process merely started or its protocol is actually ready.

**R/P · Evidence and commands** —

```bash
# R: set DB_ID to the verified database container ID first.
docker compose ps
docker compose logs --since 10m --tail 60 api db
docker inspect --format '{{json .State.Health}}' "$DB_ID"
```

**Interpret** — A healthy database plus API error directs investigation to network/protocol/credentials. Avoid revealing secrets in logs.

**Mitigate · C** — I correlate database startup logs and health state with API error timing. I add an appropriate database healthcheck, configure startup dependency to wait for a successful check where supported and keep API retry/backoff bounded. I don't hardcode a fixed sleep as the only mitigation; I test a delayed database and a later transient outage to prove application recovery.

**Rollback** — Restore earlier compatible stack or configuration if dependency checks block healthy releases indefinitely.

**Verify** — Verify API serves an end-to-end transaction after delayed startup and reconnects after a controlled dependency restart.

**Prevent** — Version readiness policy and exercise delayed-dependency cases in CI.

[startup order](https://docs.docker.com/compose/how-tos/startup-order/) · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [compose application model](https://docs.docker.com/compose/intro/compose-application-model/) · [ps](https://docs.docker.com/reference/cli/docker/compose/ps/) · [logs](https://docs.docker.com/reference/cli/docker/compose/logs/)

## Case DK417

[DK417 · A service logs nothing despite errors. What can explain it?](../interview-questions/docker-scenarios-and-tricky.md#dk417)

**Scope** — An application returns errors but Docker logs is empty. Establish failing container ID, application logging configuration, logging driver and whether logs previously appeared.

**R/P · Evidence and commands** —

```bash
docker inspect --format '{{.HostConfig.LogConfig.Type}}' api
docker logs --since 10m --tail 50 api
```

**Interpret** — Driver information distinguishes a configuration issue from an application with no captured stdout/stderr. Check approved external sink if used.

**Mitigate · C** — I verify the service sends stdout/stderr to the expected driver, and whether it instead writes to an internal file, external collector or closed log path. I check bounded recent events and the approved logging destination. If a logging change is required I preserve existing evidence and verify retention before replacing an affected instance. I do not disable security or redirect private logs into a public location.

**Rollback** — Restore a known-good logging config if retention or application performance worsens.

**Verify** — Reproduce a synthetic permitted error and verify timestamped correlation in the intended sink.

**Prevent** — Document stdout/stderr requirements and monitor collector health/rotation.

[logs](https://docs.docker.com/reference/cli/docker/container/logs/) · [configure](https://docs.docker.com/engine/logging/configure/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/)

## Case DK418

[DK418 · A secret was accidentally included in a Docker image. What do you do?](../interview-questions/docker-scenarios-and-tricky.md#dk418)

**Scope** — A credential was copied into an image layer, logged during build or published as build metadata. Establish registry scope, affected versions and access under security procedure.

**R/P · Evidence and commands** —

```bash
# R: set IMAGE_ID to the verified local image ID first.
# R: use artifact metadata privately; avoid printing suspected secret
# docker image history "$IMAGE_ID"
docker image inspect --format '{{json .RepoDigests}}' "$IMAGE_ID"
```

**Interpret** — Use controlled incident tooling to inspect only necessary evidence; never print or paste credentials. History alone cannot establish absence.

**Mitigate · C** — I report and contain first: revoke or rotate the exposed credential promptly through the approved owner, identify impacted artifacts, restrict access as appropriate and preserve audit evidence. Deleting a file in a later layer or moving a tag does not guarantee older layers are inaccessible. I rebuild from clean inputs using secret mounts, validate history/artifact metadata without exposing the credential and coordinate removal with registry policy.

**Rollback** — Never roll back to an image known to embed the revoked secret. Keep containment until a safe compatible artifact and rotation are verified.

**Verify** — Verify credential is invalidated, new image and metadata lack the secret, approved workloads access intended resources and no secret remains in distribution paths identified by incident assessment.

**Prevent** — Use build secret mechanisms and pre-publish scanning; restrict CI and registry access.

[secrets](https://docs.docker.com/build/building/secrets/) · [security](https://docs.docker.com/engine/security/) · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [attestations](https://docs.docker.com/build/metadata/attestations/) · [history](https://docs.docker.com/reference/cli/docker/image/history/) · [inspect](https://docs.docker.com/reference/cli/docker/image/inspect/)

## Case DK419

[DK419 · A container reports permission denied talking to the Docker daemon. What is appropriate?](../interview-questions/docker-scenarios-and-tricky.md#dk419)

**Scope** — A user or CI runner can't perform an Engine operation. Determine intended daemon, requester identity, requested action and auth model before changing privileges.

**R/P · Evidence and commands** —

```bash
docker context show
docker context ls
# approved host: stat -c '%a %U %G' /var/run/docker.sock
```

**Interpret** — Socket details apply to the actual target: rootless or remote contexts may use a different endpoint. Do not attempt privilege changes.

**Mitigate · C** — I check the selected context, effective endpoint and authorized socket or remote API policy. I distinguish an unavailable daemon from permission denial and avoid adding users to powerful groups or changing socket permissions as a generic fix. I request minimum approved access where business need is established; for a development task rootless mode may be appropriate.

**Rollback** — Restore previous access controls if the change widens daemon access; stop if no authorized access path is available.

**Verify** — Verify only the intended operation on the intended daemon and confirm unrelated workloads remain protected.

**Prevent** — Use documented access policies, scoped runners and regular access review.

[security](https://docs.docker.com/engine/security/) · [rootless](https://docs.docker.com/engine/security/rootless/) · [contexts](https://docs.docker.com/engine/manage-resources/contexts/) · [ls](https://docs.docker.com/reference/cli/docker/context/ls/)

## Case DK420

[DK420 · A production update needs rollback after container startup fails, but the database schema changed. What now?](../interview-questions/docker-scenarios-and-tricky.md#dk420)

**Scope** — A release introduced a data migration and new container fails smoke tests. Establish migration state, compatibility and user impact; pause risky writes and rollout.

**R/P · Evidence and commands** —

```bash
docker inspect --format '{{.Config.Image}} {{.Image}}' api
docker inspect --format '{{json .Mounts}}' db
docker logs --since 10m --tail 50 api
```

**Interpret** — Reconcile artifact identity and migration evidence with the database owner. Avoid exposing sensitive records or destructive volume operations.

**Mitigate · C** — I compare current database schema and prior artifact's compatibility before restoring anything. If old code can read and write safely, I can canary the prior verified digest with the correct config and mounts. If incompatible, I coordinate with the data owner on a reviewed forward fix or application-consistent restore, rather than treating an image rollback as a database rollback. I preserve logs and migration evidence.

**Rollback** — Abort image rollback if it cannot operate on the current schema without corruption or data loss. A data restore needs explicit recovery requirements and approval.

**Verify** — Verify actual image identity, critical transactions, data consistency and service metrics on the selected recovery path.

**Prevent** — Use backward-compatible migrations, migration records, tested recovery points and explicit rollback criteria.

[pull](https://docs.docker.com/reference/cli/docker/image/pull/) · [volumes](https://docs.docker.com/engine/storage/volumes/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/)
