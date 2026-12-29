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
