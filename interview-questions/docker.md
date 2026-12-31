# Docker · 53 interview questions

<!-- expanded-subject: docker -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/docker.md) · [Scenarios and tricky](docker-scenarios-and-tricky.md)

Start with container isolation and lifecycle, then images and builds, networking, persistent data, Compose and safe operations. Docker internals gets a separate deeper chapter.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](docker-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/docker.md).
- [1. Container fundamentals, lifecycle and isolation](#topic-1) · 9 questions · [Basic](#dk101) / [Intermediate](#dk201) / [Advanced](#dk301)
- [2. Images, layers, registries and artifact identity](#topic-2) · 6 questions · [Basic](#dk106) / [Intermediate](#dk204) / [Advanced](#dk302)
- [3. Dockerfiles, builds and release artifacts](#topic-3) · 12 questions · [Basic](#dk109) / [Intermediate](#dk206) / [Advanced](#dk303)
- [4. Network models, discovery and publishing](#topic-4) · 6 questions · [Basic](#dk115) / [Intermediate](#dk210) / [Advanced](#dk305)
- [5. Storage, mounts and recovery](#topic-5) · 6 questions · [Basic](#dk118) / [Intermediate](#dk212) / [Advanced](#dk306)
- [6. Compose and runtime configuration](#topic-6) · 5 questions · [Basic](#dk121) / [Intermediate](#dk214) / [Advanced](#dk307)
- [7. Runtime health, lifecycle and operations](#topic-7) · 6 questions · [Basic](#dk123) / [Intermediate](#dk216) / [Advanced](#dk308)
- [8. Security and trust boundary](#topic-8) · 3 questions · [Basic](#dk125) / [Intermediate](#dk219) / [Advanced](#dk309)

<a name="topic-1"></a>
## 1. Container fundamentals, lifecycle and isolation

**Basic**

<a name="dk101"></a>
### 1. What is containerization, and how does a Docker container differ from a virtual machine?

**Interview answer**

I see a container as an isolated application process with its runtime and supporting files packaged in an image. Linux containers share the kernel of the machine or VM running the engine, whereas a VM boots its own guest kernel. Containers normally start quickly and share resources efficiently, but they aren't automatically a security boundary equivalent to a VM. I choose between them based on isolation, operating system dependencies and deployment needs.

**Follow-up — Can a Linux container require a Linux kernel on Windows?**

Yes. Docker Desktop typically runs Linux containers through a Linux VM or WSL2 environment.

*References:* P0 · Original on a reported topic · [what is a container](https://docs.docker.com/learn/content/what-is-a-container/) · [run](https://docs.docker.com/engine/containers/run/) · [security](https://docs.docker.com/engine/security/) · [E22](../research/INTERVIEW-EXPERIENCES.md#e22)

<a name="dk102"></a>
### 2. Explain the Docker client, daemon, container runtime and registry.

**Interview answer**

When I use the Docker CLI, it talks to the Engine API at the selected Docker context. The daemon manages images, networks and containers, and delegates container lifecycle tasks to its runtime stack. A registry is a separate service that stores image manifests and layers. If I run a container and the required image is missing, the engine normally pulls it first, then creates and starts the container. I check the target daemon before every operational command.

**Follow-up — Does the Docker client have to be installed on the same host as the daemon?**

No, the API can be accessed through an approved remote context; access must be protected.

*References:* P0 · Original on a reported topic · [what is a container](https://docs.docker.com/learn/content/what-is-a-container/) · [run](https://docs.docker.com/engine/containers/run/) · [contexts](https://docs.docker.com/engine/manage-resources/contexts/) · [engine](https://docs.docker.com/engine/) · [E51](../research/INTERVIEW-EXPERIENCES.md#e51)

<a name="dk103"></a>
### 3. Distinguish a Dockerfile, image and container.

**Interview answer**

A Dockerfile describes how to construct an image and defines defaults such as the command. The image is the packaged, reusable artifact. A container is an instance created from the image plus runtime configuration and a writable layer. A single image can run many independent containers. For example I would build an application once, record its immutable identity and run distinct test and production instances with different environment configuration.

**Follow-up — Does editing a file inside a container modify the base image?**

No, ordinary writes affect the container's writable layer or its mounted storage.

*References:* P0 · Original on a reported topic · [what is a container](https://docs.docker.com/learn/content/what-is-a-container/) · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [run](https://docs.docker.com/engine/containers/run/) · [E52](../research/INTERVIEW-EXPERIENCES.md#e52)

<a name="dk104"></a>
### 4. What does docker run do, and how is it different from create, start and exec?

**Interview answer**

Docker run creates and starts a new container. Docker create makes a stopped container without starting its primary process. Docker start runs an existing stopped container with its original configuration. Docker exec starts another process inside an already running container. For an application configuration change I normally recreate the container from a reviewed declaration rather than repeatedly exec into it and manually patch files.

**Follow-up — Does docker start fetch a newer image tag?**

No; it reuses the existing container and its image identity.

*References:* P0 · Documentation-based · [run](https://docs.docker.com/engine/containers/run/) · [exec](https://docs.docker.com/reference/cli/docker/container/exec/)

<a name="dk105"></a>
### 5. How do you inspect running and stopped containers?

**Interview answer**

I start by confirming the context and list all containers with docker ps -a, not just running ones. I identify the exact ID and creation time before inspecting state and logs. A stopped container can still contain useful evidence. Names may be reused; I correlate the deployment timestamp and workload identity before trusting the last exit code or changing anything.

**Follow-up — What does a created state suggest?**

The container was created but the main process has not completed a successful start; inspect events and configuration.

*References:* P0 · Documentation-based · [ls](https://docs.docker.com/reference/cli/docker/container/ls/) · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/) · [logs](https://docs.docker.com/reference/cli/docker/container/logs/)

**Intermediate**

<a name="dk201"></a>
### 6. What are Docker contexts and how do you avoid operating the wrong host?

**Interview answer**

A context describes a daemon endpoint and the connection information for the CLI. I can use a local development engine, a remote environment or a Desktop engine with the same commands. Before acting I inspect the selected context, any environment override, and verify the host and exact workload. I avoid relying on a terminal prompt because it might not identify the Engine I actually reached.

**Follow-up — What can override a selected context?**

Command flags and Docker environment variables can select a different endpoint or context; verify effective selection.

*References:* P1 · Documentation-based · [contexts](https://docs.docker.com/engine/manage-resources/contexts/) · [security](https://docs.docker.com/engine/security/) · [ls](https://docs.docker.com/reference/cli/docker/context/ls/)

<a name="dk202"></a>
### 7. How does a container lifetime relate to its foreground process?

**Interview answer**

A container normally remains running as long as its main process is running. A daemonized application can exit its parent, so the container stops even though startup appeared successful. I use an entrypoint that runs or execs the foreground workload, preserves meaningful exit codes and handles termination. For a finite batch task, a zero exit may be entirely expected; I distinguish that from a service that should remain running.

**Follow-up — Will keeping the shell alive with sleep fix a failed API?**

No; it hides the application's actual lifecycle and does not prove that it is serving requests.

*References:* P1 · Documentation-based · [run](https://docs.docker.com/engine/containers/run/) · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [start containers automatically](https://docs.docker.com/engine/containers/start-containers-automatically/)

<a name="dk203"></a>
### 8. How do you select foreground, detached and interactive modes?

**Interview answer**

Foreground mode attaches the CLI to the primary process's streams; detached mode returns a container ID while the process continues independently. Interactive mode keeps standard input open and a tty can support an interactive terminal. For a server I use the service manager or detached lifecycle with proper logs and health checks; for a local diagnostic I might run a short exec session. I avoid requiring a tty in automated noninteractive jobs.

**Follow-up — Does removing the terminal necessarily stop a detached container?**

No, its lifetime follows the main process and Engine rather than the original terminal.

*References:* P1 · Documentation-based · [run](https://docs.docker.com/engine/containers/run/) · [exec](https://docs.docker.com/reference/cli/docker/container/exec/)

**Advanced**

<a name="dk301"></a>
### 9. Why are containers not equivalent to virtual machines for isolation?

**Interview answer**

Containers rely on kernel isolation, limits and security controls such as capabilities, namespaces and seccomp; they share a kernel within the execution environment. A kernel vulnerability or unsafe mounts can widen the impact of a compromised workload. I avoid privileged mode and restrict Docker socket access. If I need stronger isolation across untrusted tenants, I consider separate hosts or VM-backed isolation rather than assuming a container is a standalone machine.

**Follow-up — Does rootless mode remove every container risk?**

No. It reduces privileged Engine exposure, but application flaws, data access and configuration risks remain.

*References:* P1 · Documentation-based · [security](https://docs.docker.com/engine/security/) · [rootless](https://docs.docker.com/engine/security/rootless/) · [run](https://docs.docker.com/engine/containers/run/)

<a name="topic-2"></a>
## 2. Images, layers, registries and artifact identity

**Basic**

<a name="dk106"></a>
### 10. How do image layers and the writable layer work?

**Interview answer**

Image filesystem changes are stored in reusable, usually read-only layers. A container adds its own writable layer, generally using copy-on-write behavior for changes. This keeps many instances efficient and allows the build cache to reuse unchanged work. The writable layer is not the place for important durable data because removing the container removes that layer; use appropriate volumes or external storage for persistent state.

**Follow-up — Does every Dockerfile instruction add filesystem bytes?**

No. Metadata-only instructions may alter image configuration without creating a substantive filesystem layer.

*References:* P0 · Documentation-based · [what is a container](https://docs.docker.com/learn/content/what-is-a-container/) · [drivers](https://docs.docker.com/engine/storage/drivers/) · [dockerfile](https://docs.docker.com/reference/dockerfile/)

<a name="dk107"></a>
### 11. What is a Docker repository, tag, image ID and digest?

**Interview answer**

A repository groups related image versions within a registry. A tag is a human-readable reference and can move unless the registry enforces immutability. A digest is a content-based reference to an image manifest or index. The local image ID identifies the image configuration, so it is not necessarily the same SHA as a registry digest. I use a release tag for convenience but record the deployed manifest digest for reproducibility.

**Follow-up — Does a tag named 1.0 guarantee immutability?**

No; check registry policy and deploy by verified digest when reproducibility matters.

*References:* P0 · Documentation-based · [pull](https://docs.docker.com/reference/cli/docker/image/pull/) · [tag](https://docs.docker.com/reference/cli/docker/image/tag/) · [what is a container](https://docs.docker.com/learn/content/what-is-a-container/)

<a name="dk108"></a>
### 12. What is Docker Hub, and what does push versus pull mean?

**Interview answer**

Docker Hub is one registry service; an organization can also operate private registries such as ECR. Pull retrieves an image and its required content from a registry to the target engine. Push publishes a named image reference and its content to the registry. I authenticate using an appropriately scoped credential, check the registry hostname and artifact identity and verify the published digest before deploying.

**Follow-up — Does docker push automatically build your application?**

No. Push distributes an existing tagged image; build and test are separate workflow steps.

*References:* P0 · Documentation-based · [pull](https://docs.docker.com/reference/cli/docker/image/pull/) · [push](https://docs.docker.com/reference/cli/docker/image/push/) · [login](https://docs.docker.com/reference/cli/docker/login/)

**Intermediate**

<a name="dk204"></a>
### 13. How would you avoid mutable-image issues in CI/CD?

**Interview answer**

I build the artifact once, test it, and record the registry digest after publishing. I promote that same digest to subsequent environments rather than rebuilding or relying on latest. Environment settings and secrets should be injected independently at runtime. I also ensure the digest remains retained for rollback and record provenance where supported. If the deployment is multi-platform, I distinguish the index digest from the platform-specific manifest and verify the intended platform.

**Follow-up — Do pinned digests eliminate the need for upgrades?**

No. A digest freezes content; security updates require a deliberate new build and promotion.

*References:* P1 · Documentation-based · [pull](https://docs.docker.com/reference/cli/docker/image/pull/) · [tag](https://docs.docker.com/reference/cli/docker/image/tag/) · [attestations](https://docs.docker.com/build/metadata/attestations/)

<a name="dk205"></a>
### 14. How do docker save/load differ from export/import?

**Interview answer**

Save and load transport Docker image content, including the layers and image metadata associated with the saved references. Export writes a container filesystem snapshot as an archive; it does not preserve the original image history and excludes volume contents. Import creates an image from a filesystem archive. I choose save/load for disconnected image distribution and a separate approved, application-consistent backup procedure for actual durable data.

**Follow-up — Can I recover a database volume from docker export?**

No. Export excludes mounted volume contents; use the database's backup procedure and protected storage.

*References:* P1 · Documentation-based · [save](https://docs.docker.com/reference/cli/docker/image/save/) · [export](https://docs.docker.com/reference/cli/docker/container/export/) · [load](https://docs.docker.com/reference/cli/docker/image/load/) · [import](https://docs.docker.com/reference/cli/docker/image/import/)

**Advanced**

<a name="dk302"></a>
### 15. How do multi-platform Docker images work?

**Interview answer**

A multi-platform image index points to manifests for specific OS and architecture combinations. The engine selects a compatible manifest when pulling. I use Buildx and suitable native or cross-platform builders to produce and test the intended variants. Emulation can be slower and isn't a substitute for testing on the actual target. I record the index digest and verify the specific platform variant when different architectures are deployed.

**Follow-up — Why might an image pull work but startup report exec format error?**

The workload or copied binary may target the wrong architecture, even if the chosen manifest was valid.

*References:* P1 · Documentation-based · [multi platform](https://docs.docker.com/build/building/multi-platform/) · [build](https://docs.docker.com/reference/cli/docker/buildx/build/) · [pull](https://docs.docker.com/reference/cli/docker/image/pull/)

<a name="topic-3"></a>
## 3. Dockerfiles, builds and release artifacts

**Basic**

<a name="dk109"></a>
### 16. What are the main Dockerfile instructions?

**Interview answer**

FROM chooses the base or stage; WORKDIR sets the working directory for subsequent instructions; COPY places build-context content into the image; RUN executes a build-time operation; USER sets the default user; ENTRYPOINT and CMD define runtime command behavior. I write the Dockerfile as reproducible build instructions and keep runtime configuration separate. I also inspect the final stage, since settings or files from the builder are not automatically inherited.

**Follow-up — Is RUN executed every time a container starts?**

No. RUN is build-time; startup uses ENTRYPOINT and CMD or overrides.

*References:* P0 · Documentation-based · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [build](https://docs.docker.com/reference/cli/docker/buildx/build/)

<a name="dk110"></a>
### 17. What is the difference between COPY and ADD?

**Interview answer**

COPY is the straightforward choice for transferring files from a build context or another stage. ADD also supports extra behavior, such as local tar extraction and certain remote sources. Those extras can be useful, but I prefer explicit fetching and verification for external artifacts and use COPY for normal application files. I keep the context small and avoid copying credentials into any layer.

**Follow-up — Can COPY read an arbitrary host path outside the context?**

Not as an ordinary context-relative source; provide an approved build context or named context instead.

*References:* P0 · Documentation-based · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [context](https://docs.docker.com/build/concepts/context/)

<a name="basic"></a>
<a name="dk111"></a>
### 18. Why use a multistage Docker build?

**Interview answer**

I’d compile the application in a builder stage and copy only required artifacts into a runtime stage. That can reduce image size and the amount of tooling shipped. I’d still check runtime dependencies and the effective user. For a Java service, I might build and test with a JDK then copy the tested JAR to a suitable runtime image. I smoke-test the final stage, not just the builder.

**Follow-up — Does the final stage automatically inherit every file from the builder?**

No. Copy intended artifacts and account for shared base/stage inheritance explicitly.

*References:* P0 · Documentation-based · [multi stage](https://docs.docker.com/build/building/multi-stage/) · [dockerfile](https://docs.docker.com/reference/dockerfile/)

<a name="dk112"></a>
### 19. What are CMD and ENTRYPOINT, and what does exec form change?

**Interview answer**

ENTRYPOINT normally sets the executable and CMD supplies defaults for commands or arguments. Arguments supplied to docker run generally replace CMD and are appended to an exec-form ENTRYPOINT. JSON-array exec form avoids an implicit shell, so it preserves argument boundaries and can improve signal handling. If I use a shell wrapper I explicitly forward signals or exec the real workload rather than letting it daemonize.

**Follow-up — Does exec form expand shell variables by itself?**

No. Use application-level parsing or an explicit shell only where expansion is needed.

*References:* P0 · Documentation-based · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [run](https://docs.docker.com/engine/containers/run/)

<a name="dk113"></a>
### 20. What is a build context and why use .dockerignore?

**Interview answer**

The build context is the set of files made available to the builder. A Dockerfile can copy only the allowed input paths or named contexts, so the location from which I run a build matters. A Dockerignore excludes irrelevant files such as local dependencies, generated artifacts and sensitive files. This improves transfer size and cache behavior, and reduces accidental disclosure, but it is not a replacement for managed secrets.

**Follow-up — Can changing .dockerignore fix a missing COPY source?**

Yes, if it excluded an intended file; verify the context and ignore rules before changing code.

*References:* P0 · Documentation-based · [context](https://docs.docker.com/build/concepts/context/) · [dockerfile](https://docs.docker.com/reference/dockerfile/)

<a name="dk114"></a>
### 21. How are ARG and ENV different in Dockerfiles?

**Interview answer**

ARG is a build-time parameter, while ENV establishes environment variables for subsequent build instructions and the resulting container unless overridden. Neither is suitable for long-lived secret values because image history, build metadata or runtime configuration may expose them. I use a secret mount for build-only credentials and an approved runtime secret delivery mechanism for application credentials.

**Follow-up — Does setting a build ARG make it automatically available at runtime?**

No, unless it is deliberately persisted in image configuration or files; never do that with a secret.

*References:* P0 · Documentation-based · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [secrets](https://docs.docker.com/build/building/secrets/)

**Intermediate**

<a name="dk206"></a>
### 22. How do you design a Dockerfile for better cache utilization?

**Interview answer**

I order instructions from stable to frequently changing. For a Node.js application I copy the dependency manifest and lockfile, install pinned dependencies, then copy the changing source code. That avoids invalidating dependency installation when only source changes. I use appropriate BuildKit cache mounts for expensive downloads and keep contexts small. Cache reuse improves speed but should not silently replace version pinning or security updates.

**Follow-up — What happens if an earlier layer changes?**

Dependent later build steps generally need reevaluation; design dependency boundaries deliberately.

*References:* P1 · Documentation-based · [invalidation](https://docs.docker.com/build/cache/invalidation/) · [optimize](https://docs.docker.com/build/cache/optimize/) · [dockerfile](https://docs.docker.com/reference/dockerfile/)

<a name="dk207"></a>
### 23. How do you produce small and maintainable images?

**Interview answer**

I start with a suitable trusted runtime image, use multiple stages, copy only required artifacts, and remove temporary dependency metadata within the same build step where it is created. I weigh size against library compatibility and diagnostic support rather than always choosing Alpine or scratch. I run tests against the final image and check its vulnerabilities, startup behavior and effective identity.

**Follow-up — Does deleting a file in a later layer remove its bytes from older layers?**

Usually not; the later layer can hide it but underlying earlier content remains.

*References:* P1 · Documentation-based · [multi stage](https://docs.docker.com/build/building/multi-stage/) · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [optimize](https://docs.docker.com/build/cache/optimize/)

<a name="dk208"></a>
### 24. How do you handle build-time credentials securely?

**Interview answer**

I use BuildKit secret or SSH mounts with short-lived, least-privileged credentials, instead of ARG, ENV or COPY. A secret is supplied only for the required build operation, and that operation must not write it into persistent artifacts or logs. I review build output and image metadata. If a credential has been copied into an image, deleting it later isn't enough; rotate the credential and rebuild from clean inputs.

**Follow-up — Does mounting a secret guarantee application code cannot leak it?**

No; a build process can still deliberately copy or log the secret. Scope and review the operation.

*References:* P1 · Documentation-based · [secrets](https://docs.docker.com/build/building/secrets/) · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [attestations](https://docs.docker.com/build/metadata/attestations/)

<a name="dk209"></a>
### 25. How do you ensure your local build and CI build package the same application?

**Interview answer**

I record source revision, lockfiles, Dockerfile, target stage, platform, build arguments and base image references. The CI build starts from a clean known checkout and uses the reviewed context rather than untracked local files. I run integration and smoke tests against the exact published digest. If a local build is different, I compare those inputs before assuming the runtime is defective.

**Follow-up — Why not rebuild after tests just for production?**

The rebuilt artifact could differ; promote the tested digest rather than a new unverified build.

*References:* P1 · Documentation-based · [build](https://docs.docker.com/reference/cli/docker/buildx/build/) · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [context](https://docs.docker.com/build/concepts/context/) · [pull](https://docs.docker.com/reference/cli/docker/image/pull/)

**Advanced**

<a name="dk303"></a>
### 26. When would you rebuild without cache, and why isn't no-cache sufficient for freshness?

**Interview answer**

I use a no-cache build when testing cache assumptions or debugging stale inputs. It rebuilds applicable steps instead of reusing the previous build cache, but a local base image can still be reused unless I ask to pull or pin a deliberately updated reference. I separate investigation from the release: update dependency versions or base digest explicitly, test the new artifact, and retain the known-good digest for rollback.

**Follow-up — Can a RUN package-manager command be cached despite remote package changes?**

Yes; ordinary cached RUN instructions do not necessarily monitor remote repositories. Pin and refresh intentionally.

*References:* P1 · Documentation-based · [build](https://docs.docker.com/reference/cli/docker/buildx/build/) · [invalidation](https://docs.docker.com/build/cache/invalidation/) · [pull](https://docs.docker.com/reference/cli/docker/image/pull/)

<a name="dk304"></a>
### 27. What should you retain as evidence for container supply-chain integrity?

**Interview answer**

I record source revision, build inputs, image digest, pipeline identity, test evidence and a software bill of materials where supported. Provenance can describe how an image was built, but it does not independently prove every dependency is secure. I validate attestations and signatures through the organization's trust policy and scan for vulnerabilities. The production gate should use the identity of the tested artifact, not a mutable name.

**Follow-up — Does an SBOM prove an image has no vulnerabilities?**

No. It inventories identified components; assessment depends on coverage, version data and current vulnerability intelligence.

*References:* P1 · Documentation-based · [attestations](https://docs.docker.com/build/metadata/attestations/) · [build](https://docs.docker.com/reference/cli/docker/buildx/build/) · [pull](https://docs.docker.com/reference/cli/docker/image/pull/)

<a name="topic-4"></a>
## 4. Network models, discovery and publishing

**Basic**

<a name="dk115"></a>
### 28. What are default bridge and user-defined bridge networks?

**Interview answer**

A bridge provides same-host networking between containers and connectivity through the host. The default bridge offers basic connectivity, while user-defined bridges provide better isolation between groups and automatic DNS resolution by supported container names or aliases. For a small API and database on one host, I normally use a user-defined bridge or Compose network and avoid exposing the database to external clients.

**Follow-up — Can services on different user-defined bridges always access each other directly?**

No; network membership, published ports and host policy matter.

*References:* P0 · Documentation-based · [network](https://docs.docker.com/engine/network/) · [bridge](https://docs.docker.com/engine/network/drivers/bridge/) · [networking](https://docs.docker.com/compose/how-tos/networking/)

<a name="dk116"></a>
### 29. What does port mapping mean with Docker?

**Interview answer**

Port publishing maps an address and port on the Docker host to a port inside the container. I read the syntax as host port first and container port second. The application must listen on the expected internal address and port. I bind a published port to the minimum required host interface, and use the container port for peers on the same application network.

**Follow-up — Does exposing 8080 in the image automatically make host port 8080 reachable?**

No; EXPOSE metadata is not the same as publishing.

*References:* P0 · Documentation-based · [port publishing](https://docs.docker.com/engine/network/port-publishing/) · [run](https://docs.docker.com/engine/containers/run/) · [port](https://docs.docker.com/reference/cli/docker/container/port/)

<a name="dk117"></a>
### 30. How do two containers communicate on the same host?

**Interview answer**

I attach the containers to the intended user-defined network and configure each application to use the peer's DNS name or network alias and its actual listening container port. Container addresses can change on recreation, so stable service names are safer than hardcoded IPs. I test DNS, TCP reachability and application-level protocol separately from the caller's network context.

**Follow-up — Can the API use localhost to reach a separate database container?**

Normally no, localhost refers to the API container's own network namespace.

*References:* P0 · Documentation-based · [bridge](https://docs.docker.com/engine/network/drivers/bridge/) · [networking](https://docs.docker.com/compose/how-tos/networking/) · [network](https://docs.docker.com/engine/network/)

**Intermediate**

<a name="dk210"></a>
### 31. What is the difference between bridge, host, none and overlay networking?

**Interview answer**

Bridge is a usual choice for isolated containers on a single host. Host networking shares relevant host networking rather than allocating a separate container network stack; published-port flags do not provide normal mapping in that mode. None removes ordinary network connectivity beyond loopback. Overlay networks can connect nodes in a supported multi-host environment. I choose the smallest network and exposure that meet the workload's needs.

**Follow-up — Is host networking behavior identical on all platforms?**

No. Docker Desktop support and implementation differ by platform and version; review the current platform documentation.

*References:* P1 · Documentation-based · [network](https://docs.docker.com/engine/network/) · [bridge](https://docs.docker.com/engine/network/drivers/bridge/) · [port publishing](https://docs.docker.com/engine/network/port-publishing/) · [host](https://docs.docker.com/engine/network/drivers/host/)

<a name="dk211"></a>
### 32. How do you publish a service only to a reverse proxy on the same host?

**Interview answer**

If the reverse proxy is a host process, I can publish the application on a loopback host address and configure the proxy to use that host port. If the proxy is itself a container, I prefer an internal user-defined network and route using the service name and container port without publishing the backend externally. I verify both the intended route and denied routes rather than assuming all firewall policy behaves the same.

**Follow-up — Would omitting the host IP usually bind to loopback only?**

No, published ports commonly bind to all configured host interfaces unless constrained.

*References:* P1 · Documentation-based · [port publishing](https://docs.docker.com/engine/network/port-publishing/) · [bridge](https://docs.docker.com/engine/network/drivers/bridge/)

**Advanced**

<a name="advanced"></a>
<a name="dk305"></a>
### 33. How do you isolate a connectivity problem?

**Interview answer**

I’d compare the app’s bind address, container port, network membership and published host port. A process listening only on its own loopback can be unreachable through port publishing. I first separate DNS resolution from TCP connection and HTTP behavior, then test from the expected client location and compare with a healthy container. I check the actual host interface and firewall policy before changing a mapping.

**Follow-up — Why can a request work inside the target container but fail from peers?**

Internal loopback succeeds even if the listener does not accept traffic through the container network interface.

*References:* P1 · Documentation-based · [network](https://docs.docker.com/engine/network/) · [port publishing](https://docs.docker.com/engine/network/port-publishing/) · [bridge](https://docs.docker.com/engine/network/drivers/bridge/) · [port](https://docs.docker.com/reference/cli/docker/container/port/)

<a name="topic-5"></a>
## 5. Storage, mounts and recovery

**Basic**

<a name="dk118"></a>
### 34. What is a Docker volume?

**Interview answer**

A volume is Docker-managed storage that can be mounted into a container separately from its ordinary writable image layer. A named volume can be attached to a recreated container, allowing application data to survive container replacement. I verify the volume identity, mount path and application consistency before relying on it. Volumes are local unless the selected driver or storage architecture provides something different.

**Follow-up — Do volumes automatically replicate across Docker hosts?**

No. Choose storage with suitable availability and backup characteristics for the workload.

*References:* P0 · Documentation-based · [volumes](https://docs.docker.com/engine/storage/volumes/) · [drivers](https://docs.docker.com/engine/storage/drivers/)

<a name="dk119"></a>
### 35. What is a bind mount, and how does it differ from a volume?

**Interview answer**

A bind mount exposes a specified path on the daemon host inside a container, so it is useful for local development or a controlled host configuration file. A volume is managed by Docker and usually better for persistent application data not coupled to a particular host path. Bind mounts can grant broad host access, so I select exact paths and use read-only where appropriate.

**Follow-up — Does a remote daemon mount a directory from the client laptop?**

Not automatically; bind source paths refer to the daemon host, with Desktop sharing behavior as a platform-specific layer.

*References:* P0 · Documentation-based · [bind mounts](https://docs.docker.com/engine/storage/bind-mounts/) · [volumes](https://docs.docker.com/engine/storage/volumes/)

<a name="dk120"></a>
### 36. What is tmpfs and when would you choose it?

**Interview answer**

A tmpfs mount typically stores ephemeral data in memory rather than the normal container writable layer. I use it for temporary working files that should disappear when the container stops, where the application can tolerate loss. I limit its size and check memory capacity, because temporary data still consumes resources and may be affected by host swap settings. Persistent databases need a different storage design.

**Follow-up — Should tmpfs be treated as absolutely guaranteed never to reach disk?**

No; swap behavior can write memory-backed data to persistent storage.

*References:* P0 · Documentation-based · [tmpfs](https://docs.docker.com/engine/storage/tmpfs/) · [run](https://docs.docker.com/engine/containers/run/)

**Intermediate**

<a name="intermediate"></a>
<a name="dk212"></a>
### 37. Where do persistent files belong?

**Interview answer**

I’d keep durable data in managed storage with a backup plan. A container’s writable layer is tied to that container. Mounting a volume can also hide files originally at that path. I identify whether the application needs a named volume, an externally managed data service or an application-specific backup approach, and validate recovery before relying on it. Recreate the container only after confirming the mount identity and ownership.

**Follow-up — Why do I not use docker commit for database backup?**

It doesn't capture volume data consistently and doesn't replace application-specific backups.

*References:* P1 · Documentation-based · [volumes](https://docs.docker.com/engine/storage/volumes/) · [bind mounts](https://docs.docker.com/engine/storage/bind-mounts/) · [drivers](https://docs.docker.com/engine/storage/drivers/)

<a name="dk213"></a>
### 38. How do you troubleshoot permission denied on a mounted directory?

**Interview answer**

I identify the process's effective numeric UID and GID, the mount destination and whether it is writable. Then I inspect the relevant host or volume permission and ownership using an approved account, including any SELinux or other policy requirements. I make the smallest reviewed ownership or mount correction on the intended dataset rather than granting world-write access. I verify with a representative application write.

**Follow-up — Can USER in the Dockerfile override host filesystem permissions?**

No. The running identity must be authorized for the mounted data under the host and security configuration.

*References:* P1 · Documentation-based · [volumes](https://docs.docker.com/engine/storage/volumes/) · [bind mounts](https://docs.docker.com/engine/storage/bind-mounts/) · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [security](https://docs.docker.com/engine/security/)

**Advanced**

<a name="dk306"></a>
### 39. How do you safely plan volume backup and recovery for a database?

**Interview answer**

A volume preserves data across replacement but doesn't automatically provide backup integrity. I identify the database's supported backup mechanism, capture an application-consistent recovery point, encrypt and retain it outside the affected host, and test restoration in a separate environment. I record the expected schema and version before restoring or rolling back a container. A raw archive of a live write-active volume may not be consistent.

**Follow-up — Would you attach the same writable database volume to two independent server containers?**

Not unless the database/storage architecture explicitly supports that; concurrent writers can corrupt data.

*References:* P1 · Documentation-based · [volumes](https://docs.docker.com/engine/storage/volumes/) · [bind mounts](https://docs.docker.com/engine/storage/bind-mounts/)

<a name="topic-6"></a>
## 6. Compose and runtime configuration

**Basic**

<a name="dk121"></a>
### 40. What is Docker Compose and how does it differ from Dockerfile?

**Interview answer**

A Dockerfile defines the build and runtime defaults for one image, while Compose declares an application made of services, networks, volumes and runtime settings. Compose can build services or reference already published images. It lets me reproduce a local API/database stack without manually running each container. It is not automatically a highly available multi-host production orchestrator.

**Follow-up — Does every Compose service need a Dockerfile?**

No, it can use a registry image directly.

*References:* P0 · Original on a reported topic · [compose application model](https://docs.docker.com/compose/intro/compose-application-model/) · [networking](https://docs.docker.com/compose/how-tos/networking/) · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [E1](../research/INTERVIEW-EXPERIENCES.md#e1)

<a name="dk122"></a>
### 41. What do docker compose up, stop and down do?

**Interview answer**

Compose up creates or recreates required services and starts them, while stop stops defined containers without ordinarily removing them. Down removes the project's containers and default created networks; named volumes are preserved by default. I inspect the selected project, effective configuration and mounts before cleanup, because optional deletion flags can destroy storage. For a stateful project I have a backup and recovery path first.

**Follow-up — What is risky about docker compose down -v?**

It removes declared named volumes and attached anonymous volumes, subject to external-volume behavior. Do not use it casually.

*References:* P0 · Documentation-based · [compose application model](https://docs.docker.com/compose/intro/compose-application-model/) · [startup order](https://docs.docker.com/compose/how-tos/startup-order/) · [volumes](https://docs.docker.com/engine/storage/volumes/) · [up](https://docs.docker.com/reference/cli/docker/compose/up/) · [down](https://docs.docker.com/reference/cli/docker/compose/down/)

**Intermediate**

<a name="dk214"></a>
### 42. How do service startup ordering and readiness differ in Compose?

**Interview answer**

With Compose dependency declarations, startup order can be controlled, but a started process is not automatically ready. I use a meaningful healthcheck and a service_healthy dependency where supported, plus application-level retries for dependencies that can become temporarily unavailable later. An application should handle a restarted database even after the first startup succeeded.

**Follow-up — Is healthcheck alone the same as a recovery strategy?**

No, it observes health; restart behavior depends on the service and orchestration policy.

*References:* P1 · Documentation-based · [startup order](https://docs.docker.com/compose/how-tos/startup-order/) · [dockerfile](https://docs.docker.com/reference/dockerfile/)

<a name="dk215"></a>
### 43. How do you pass configuration and environment variables to a Compose service?

**Interview answer**

I keep nonsecret runtime configuration in approved environment-specific files or deployment settings and secrets in the relevant secret mechanism. Compose has interpolation and runtime environment precedence rules; an env file used for interpolation isn't automatically the same as a service's env_file. I inspect the effective configuration privately and check what the actual application reads without copying secret values into tickets.

**Follow-up — Does the host shell always override an explicit service environment entry?**

Not as a blanket rule; interpolation and runtime precedence are separate. Consult the effective configuration.

*References:* P1 · Documentation-based · [envvars precedence](https://docs.docker.com/compose/how-tos/environment-variables/envvars-precedence/) · [compose application model](https://docs.docker.com/compose/intro/compose-application-model/) · [dockerfile](https://docs.docker.com/reference/dockerfile/)

**Advanced**

<a name="dk307"></a>
### 44. How would you share a local Compose stack with a teammate without exposing credentials?

**Interview answer**

I version the Compose declaration and Dockerfiles, provide a sample environment file with placeholder values and document required secret setup separately. Service names and startup health dependencies replace local hardcoded machine paths wherever possible. I define named data volumes and expose only ports needed for local use. The teammate tests the required transaction and teardown plan on a disposable project before using real data.

**Follow-up — Should I commit an actual .env with working production credentials?**

No. Store secrets in an approved mechanism and ensure ignored files cannot be accidentally included in builds.

*References:* P1 · Documentation-based · [compose application model](https://docs.docker.com/compose/intro/compose-application-model/) · [envvars precedence](https://docs.docker.com/compose/how-tos/environment-variables/envvars-precedence/) · [secrets](https://docs.docker.com/build/building/secrets/) · [networking](https://docs.docker.com/compose/how-tos/networking/)

<a name="topic-7"></a>
## 7. Runtime health, lifecycle and operations

**Basic**

<a name="dk123"></a>
### 45. How do you read container logs and check container resource usage?

**Interview answer**

I use docker logs with a bounded tail or since interval to inspect available stdout and stderr, then docker stats with no-stream or repeated samples to check current CPU and memory. I correlate an exact container identity and timestamp with the reported incident. The logging driver may limit local access; a snapshot of a replacement container does not tell me why the previous process failed.

**Follow-up — Does docker logs read every application log file?**

No. It obtains captured output through supported logging drivers, not arbitrary files in the container.

*References:* P0 · Documentation-based · [logs](https://docs.docker.com/reference/cli/docker/container/logs/) · [stats](https://docs.docker.com/reference/cli/docker/container/stats/) · [configure](https://docs.docker.com/engine/logging/configure/)

<a name="dk124"></a>
### 46. What is a Docker healthcheck?

**Interview answer**

A healthcheck periodically invokes a configured test to assess application health and records a status such as starting, healthy or unhealthy. I choose a bounded test that reflects the service's actual ability to do essential work without generating load or revealing secrets. I configure timing based on realistic startup behavior and use user-facing health or transaction checks as well. Health status does not inherently restart a container under standalone Docker.

**Follow-up — What if the health probe tool isn't present in the final image?**

The check fails independently of app behavior. Ensure the command and required tool are part of the tested runtime.

*References:* P0 · Documentation-based · [dockerfile](https://docs.docker.com/reference/dockerfile/) · [run](https://docs.docker.com/engine/containers/run/)

**Intermediate**

<a name="dk216"></a>
### 47. How do CPU and memory limits affect a container?

**Interview answer**

Docker can use kernel control groups to enforce resource controls such as CPU quotas and memory constraints. I size limits using representative workload metrics and host headroom; without appropriate limits a workload may contend with others. I distinguish CPU throttling from application latency and a real out-of-memory kill from other exit causes. The available host memory is not necessarily what a constrained container can use.

**Follow-up — Does host free memory rule out a container OOM?**

No; the container may reach its own cgroup limit even when the host has free memory.

*References:* P1 · Documentation-based · [resource_constraints](https://docs.docker.com/engine/containers/resource_constraints/) · [stats](https://docs.docker.com/reference/cli/docker/container/stats/) · [run](https://docs.docker.com/engine/containers/run/)

<a name="dk217"></a>
### 48. How do restart policies work and when do you use them?

**Interview answer**

Restart policies govern whether Docker restarts a stopped container, using conditions such as always, unless-stopped or on-failure within their defined behavior. I configure them according to service expectations and distinguish batch jobs from long-running services. A restart policy helps recover transient process failure, but repeated restarts are evidence of an unresolved cause. I use health checks and alerting rather than hiding startup failures.

**Follow-up — Will an unhealthy status on its own trigger an on-failure restart?**

No. The policy reacts to container exit rather than merely a failing healthcheck in standalone Docker.

*References:* P1 · Documentation-based · [start containers automatically](https://docs.docker.com/engine/containers/start-containers-automatically/) · [run](https://docs.docker.com/engine/containers/run/)

<a name="dk218"></a>
### 49. How do you set up Docker log retention?

**Interview answer**

I determine the logging driver and delivery guarantees used for the service. The default json-file driver can consume disk if not configured for bounded retention. I set appropriate size and file rotation options or use the local driver or an approved centralized log system, then verify expected logs and retention. Existing containers may need a controlled recreation to adopt daemon logging defaults.

**Follow-up — Can changing daemon log options immediately alter every existing container?**

Typically no; defaults apply to newly created containers, so plan and verify recreation.

*References:* P1 · Documentation-based · [configure](https://docs.docker.com/engine/logging/configure/) · [logs](https://docs.docker.com/reference/cli/docker/container/logs/) · [df](https://docs.docker.com/reference/cli/docker/system/df/)

**Advanced**

<a name="dk308"></a>
### 50. What is an evidence-based strategy for diagnosing container failures?

**Interview answer**

I start with scope and the last healthy version, then collect exact state, exit code, error, OOM indication, health history and bounded logs. I compare recent events, configuration, mounts, resource settings and the known-good image. I consider several hypotheses before taking action, and verify the representative transaction on a corrected or prior compatible release. Restarting or removing the failing container before investigation can erase useful evidence or increase impact.

**Follow-up — Does exit 137 prove the application exceeded memory?**

No; it indicates a SIGKILL-style termination in common cases. Correlate OOMKilled and runtime/host events.

*References:* P1 · Original on a reported topic · [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/) · [events](https://docs.docker.com/reference/cli/docker/system/events/) · [logs](https://docs.docker.com/reference/cli/docker/container/logs/) · [resource_constraints](https://docs.docker.com/engine/containers/resource_constraints/) · [E53](../research/INTERVIEW-EXPERIENCES.md#e53)

<a name="topic-8"></a>
## 8. Security and trust boundary

**Basic**

<a name="dk125"></a>
### 51. Why should application containers run as a non-root user?

**Interview answer**

A non-root application reduces the privileges available to compromised application code. I create or select the intended user in the image and set file permissions so the app can write only to approved locations. I also account for host-mounted directories and required ports. This does not make the container airtight: capabilities, socket mounts, writable sensitive data and kernel vulnerabilities can still widen exposure.

**Follow-up — Does USER nobody make access to a mounted Docker socket safe?**

No. Access to the privileged daemon socket can still confer powerful control.

*References:* P0 · Documentation-based · [security](https://docs.docker.com/engine/security/) · [rootless](https://docs.docker.com/engine/security/rootless/) · [dockerfile](https://docs.docker.com/reference/dockerfile/)

**Intermediate**

<a name="dk219"></a>
### 52. How do you secure Docker registry authentication and runtime secrets?

**Interview answer**

For a private registry I use scoped, short-lived credentials and the approved credential store, with noninteractive login via protected standard input where appropriate. Build secrets are provided as restricted mounts; runtime credentials are mounted or injected by an authorized secret system. I avoid committing tokens in config, image layers or shell histories, and avoid sharing unredacted inspect output.

**Follow-up — Can a secret provided as ENV be read by sufficiently privileged Docker users?**

Yes, runtime configuration and process access can expose it; scope access and use suitable secret mechanisms.

*References:* P1 · Documentation-based · [login](https://docs.docker.com/reference/cli/docker/login/) · [secrets](https://docs.docker.com/build/building/secrets/) · [security](https://docs.docker.com/engine/security/)

**Advanced**

<a name="dk309"></a>
### 53. How do you reduce container runtime privileges and exposure?

**Interview answer**

I start with trusted images, a non-root runtime user and minimal published ports; I apply resource limits, a read-only root filesystem where compatible, explicit writable paths and only required capabilities. I retain default seccomp and approved MAC policies unless there is a documented requirement. Rootless mode may be appropriate. I explicitly avoid mounting the Docker socket or privileged host devices casually, because those bypass core isolation assumptions.

**Follow-up — Would you add privileged mode to solve a permission problem?**

Only if an explicit approved use case truly requires it; first inspect exact identity, permissions, policy and required capabilities.

*References:* P1 · Documentation-based · [security](https://docs.docker.com/engine/security/) · [rootless](https://docs.docker.com/engine/security/rootless/) · [run](https://docs.docker.com/engine/containers/run/) · [port publishing](https://docs.docker.com/engine/network/port-publishing/)

## Quick revision

- [What is containerization, and how does a Docker container differ from a virtual machine?](#dk101) · [What are Docker contexts and how do you avoid operating the wrong host?](#dk201) · [Why are containers not equivalent to virtual machines for isolation?](#dk301)
- [How do image layers and the writable layer work?](#dk106) · [How would you avoid mutable-image issues in CI/CD?](#dk204) · [How do multi-platform Docker images work?](#dk302)
- [What are the main Dockerfile instructions?](#dk109) · [How do you design a Dockerfile for better cache utilization?](#dk206) · [When would you rebuild without cache, and why isn't no-cache sufficient for freshness?](#dk303)
- [What are default bridge and user-defined bridge networks?](#dk115) · [What is the difference between bridge, host, none and overlay networking?](#dk210) · [How do you isolate a connectivity problem?](#dk305)
- [What is a Docker volume?](#dk118) · [Where do persistent files belong?](#dk212) · [How do you safely plan volume backup and recovery for a database?](#dk306)
- [What is Docker Compose and how does it differ from Dockerfile?](#dk121) · [How do service startup ordering and readiness differ in Compose?](#dk214) · [How would you share a local Compose stack with a teammate without exposing credentials?](#dk307)
- [How do you read container logs and check container resource usage?](#dk123) · [How do CPU and memory limits affect a container?](#dk216) · [What is an evidence-based strategy for diagnosing container failures?](#dk308)
- [Why should application containers run as a non-root user?](#dk125) · [How do you secure Docker registry authentication and runtime secrets?](#dk219) · [How do you reduce container runtime privileges and exposure?](#dk309)

## References

Official technical references reviewed in this chapter.

- [what is a container](https://docs.docker.com/learn/content/what-is-a-container/)
- [run](https://docs.docker.com/engine/containers/run/)
- [dockerfile](https://docs.docker.com/reference/dockerfile/)
- [multi stage](https://docs.docker.com/build/building/multi-stage/)
- [invalidation](https://docs.docker.com/build/cache/invalidation/)
- [optimize](https://docs.docker.com/build/cache/optimize/)
- [context](https://docs.docker.com/build/concepts/context/)
- [network](https://docs.docker.com/engine/network/)
- [bridge](https://docs.docker.com/engine/network/drivers/bridge/)
- [port publishing](https://docs.docker.com/engine/network/port-publishing/)
- [volumes](https://docs.docker.com/engine/storage/volumes/)
- [bind mounts](https://docs.docker.com/engine/storage/bind-mounts/)
- [tmpfs](https://docs.docker.com/engine/storage/tmpfs/)
- [drivers](https://docs.docker.com/engine/storage/drivers/)
- [resource_constraints](https://docs.docker.com/engine/containers/resource_constraints/)
- [logs](https://docs.docker.com/reference/cli/docker/container/logs/)
- [inspect](https://docs.docker.com/reference/cli/docker/container/inspect/)
- [stats](https://docs.docker.com/reference/cli/docker/container/stats/)
- [ls](https://docs.docker.com/reference/cli/docker/container/ls/)
- [port](https://docs.docker.com/reference/cli/docker/container/port/)
- [pull](https://docs.docker.com/reference/cli/docker/image/pull/)
- [tag](https://docs.docker.com/reference/cli/docker/image/tag/)
- [push](https://docs.docker.com/reference/cli/docker/image/push/)
- [login](https://docs.docker.com/reference/cli/docker/login/)
- [multi platform](https://docs.docker.com/build/building/multi-platform/)
- [secrets](https://docs.docker.com/build/building/secrets/)
- [security](https://docs.docker.com/engine/security/)
- [rootless](https://docs.docker.com/engine/security/rootless/)
- [compose application model](https://docs.docker.com/compose/intro/compose-application-model/)
- [startup order](https://docs.docker.com/compose/how-tos/startup-order/)
- [envvars precedence](https://docs.docker.com/compose/how-tos/environment-variables/envvars-precedence/)
- [networking](https://docs.docker.com/compose/how-tos/networking/)
- [start containers automatically](https://docs.docker.com/engine/containers/start-containers-automatically/)
- [configure](https://docs.docker.com/engine/logging/configure/)
- [df](https://docs.docker.com/reference/cli/docker/system/df/)
- [pruning](https://docs.docker.com/engine/manage-resources/pruning/)
- [events](https://docs.docker.com/reference/cli/docker/system/events/)
- [exec](https://docs.docker.com/reference/cli/docker/container/exec/)
- [save](https://docs.docker.com/reference/cli/docker/image/save/)
- [export](https://docs.docker.com/reference/cli/docker/container/export/)
- [build](https://docs.docker.com/reference/cli/docker/buildx/build/)
- [attestations](https://docs.docker.com/build/metadata/attestations/)
- [contexts](https://docs.docker.com/engine/manage-resources/contexts/)
- [engine](https://docs.docker.com/engine/)
- [history](https://docs.docker.com/reference/cli/docker/image/history/)
- [inspect](https://docs.docker.com/reference/cli/docker/image/inspect/)
- [ls](https://docs.docker.com/reference/cli/docker/image/ls/)
- [ls](https://docs.docker.com/reference/cli/docker/volume/ls/)
- [up](https://docs.docker.com/reference/cli/docker/compose/up/)
- [down](https://docs.docker.com/reference/cli/docker/compose/down/)
- [ps](https://docs.docker.com/reference/cli/docker/compose/ps/)
- [logs](https://docs.docker.com/reference/cli/docker/compose/logs/)
- [load](https://docs.docker.com/reference/cli/docker/image/load/)
- [import](https://docs.docker.com/reference/cli/docker/image/import/)
- [host](https://docs.docker.com/engine/network/drivers/host/)
- [ls](https://docs.docker.com/reference/cli/docker/context/ls/)

[Home](../README.md) · [Concepts](docker.md) · [Scenarios and tricky](docker-scenarios-and-tricky.md) · [Debug](../cheatsheets/docker.md)
