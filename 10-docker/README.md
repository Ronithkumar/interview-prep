# Docker

[Open the production cheatsheet](06-debugging-cheatsheet.md)

[Home](../README.md) · [Answer strategy](../SPEAKING.md) · [Safety](../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**Why use a multistage Docker build?**

I’d compile the application in a builder stage and copy only required artifacts into a runtime stage. That can reduce image size and the amount of tooling shipped. I’d still check runtime dependencies and the effective user.

## Intermediate

P1 · Decision follow-up

**Where do persistent files belong?**

I’d keep durable data in managed storage with a backup plan. A container’s writable layer is tied to that container. Mounting a volume can also hide files originally at that path.

## Advanced

P2 · Trade-off follow-up

**How do you isolate a connectivity problem?**

I’d compare the app’s bind address, container port, network membership and published host port. A process listening only on its own loopback can be unreachable through port publishing.

## Scenario

P0 · Original practice incident

**The final image exits but the builder works. What do you check?**

I’d inspect the exit reason and startup logs, then compare entrypoint, copied paths, runtime libraries and permissions. I’d correct the missing dependency in the final stage.

**Rollback** — I’d restore the previous verified digest and compatible mounts if the replacement fails its smoke test.

**Result I’d verify** — I’d launch the exact final image with its runtime identity, verify health and confirm expected data survives replacement.

## Tricky

P1 · Challenge the assumption

**Does EXPOSE publish a host port?**

No. It documents the intended port. Reachability depends on the runtime networking setup.

## Debugging

**R** — `docker logs --tail 50 api` bounds output. `docker inspect --format '{{.State.ExitCode}}' api` reads the recorded code. Check the logging driver if output is absent.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X11](https://docs.docker.com/build/building/multi-stage/) · [Z21](https://docs.docker.com/reference/dockerfile/) · [X46](https://docs.docker.com/reference/cli/docker/container/logs/) · [X61](https://docs.docker.com/reference/cli/docker/container/inspect/) · [Y1](https://docs.docker.com/engine/network/) · [Y2](https://docs.docker.com/engine/storage/volumes/) · [E8](../research/INTERVIEW-EXPERIENCES.md#e8)

- [Multi-stage builds | Docker Docs](https://docs.docker.com/build/building/multi-stage/)
- [Dockerfile reference | Docker Docs](https://docs.docker.com/reference/dockerfile/)
- [docker container logs | Docker Docs](https://docs.docker.com/reference/cli/docker/container/logs/)
- [docker container inspect | Docker Docs](https://docs.docker.com/reference/cli/docker/container/inspect/)
- [Networking overview | Docker Docs](https://docs.docker.com/engine/network/)
- [Volumes | Docker Docs](https://docs.docker.com/engine/storage/volumes/)

- [Related round · Container internals](../10-docker/internals/README.md)

---

[GitHub Actions](../09-github-actions/README.md) · [Container internals](../10-docker/internals/README.md)
