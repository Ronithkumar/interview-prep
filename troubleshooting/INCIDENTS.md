# Incident finder

[Home](../README.md) · [Read the triage and safety rules](README.md)

[Linux](#linux) · [Bash](#bash) · [Network](#networking) · [Git](#git-and-github) · [Delivery](#delivery-and-containers) · [AWS](#aws) · [Infrastructure](#infrastructure) · [Monitoring](#observability-and-security) · [Reliability](#reliability) · [Data](#data-and-platform)

## Linux

- [Slow API and high load](../cheatsheets/linux.md#case-l401)
- [Exit 137 and OOM evidence](../cheatsheets/linux.md#case-l402)
- [Missing space after log removal](../cheatsheets/linux.md#case-l403)
- [Free space but creation fails](../cheatsheets/linux.md#case-l404)
- [Release permission denied](../cheatsheets/linux.md#case-l405)
- [Host hangs and D state](../cheatsheets/linux.md#case-l406)
- [Too many open files](../cheatsheets/linux.md#case-l407)
- [Identify a log writer](../cheatsheets/linux.md#case-l408)
- [Stop a respawning worker](../cheatsheets/linux.md#case-l409)
- [Startup fails with 203/EXEC](../cheatsheets/linux.md#case-l410)
- [Timer triggers but backup runs once](../cheatsheets/linux.md#case-l411)
- [SSH key rejected](../cheatsheets/linux.md#case-l412)
- [Emergency mode after fstab edit](../cheatsheets/linux.md#case-l413)
- [Read-only database path](../cheatsheets/linux.md#case-l414)
- [Busy mount](../cheatsheets/linux.md#case-l415)
- [Cannot fork](../cheatsheets/linux.md#case-l416)
- [Watch creation returns ENOSPC](../cheatsheets/linux.md#case-l417)
- [Socket listens after service stop](../cheatsheets/linux.md#case-l418)
- [Log gap](../cheatsheets/linux.md#case-l419)
- [One tenant cannot upload](../cheatsheets/linux.md#case-l420)
- [Administrator cannot replace file](../cheatsheets/linux.md#case-l421)
- [Stale mount in a service](../cheatsheets/linux.md#case-l422)
- [RSS grows but heap is flat](../cheatsheets/linux.md#case-l423)
- [High VM steal time](../cheatsheets/linux.md#case-l424)
- [Repeated native crashes](../cheatsheets/linux.md#case-l425)
- [Duplicate scheduled jobs](../cheatsheets/linux.md#case-l426)
- [Missing executable interpreter](../cheatsheets/linux.md#case-l427)
- [Slow API during exports](../cheatsheets/linux.md#case-l428)
- [Throughput falls with more workers](../cheatsheets/linux.md#case-l429)
- [Unexplained reboot](../cheatsheets/linux.md#case-l430)

## Bash

- [A backup works manually and fails under cron. Where do you start?](../03-bash/06-debugging-cheatsheet.md#case-b401)
- [A failed build still promotes an artifact. How would you investigate?](../03-bash/06-debugging-cheatsheet.md#case-b402)
- [A script processes the wrong number of files only in CI. What would you check?](../03-bash/06-debugging-cheatsheet.md#case-b403)
- [Two scheduled exports wrote overlapping data. How would you respond?](../03-bash/06-debugging-cheatsheet.md#case-b404)
- [A checked-out script exists but the runner says bad interpreter. Why?](../03-bash/06-debugging-cheatsheet.md#case-b405)
- [A CI trace prints a secret. What do you do first?](../03-bash/06-debugging-cheatsheet.md#case-b406)

## Networking

- [An API works on localhost but another host cannot reach it. What next?](../04-networking/06-debugging-cheatsheet.md#case-n401)
- [The service works by IP but fails by hostname. How do you isolate DNS?](../04-networking/06-debugging-cheatsheet.md#case-n402)
- [SSH to an EC2 VM times out. How would you avoid locking everyone out?](../04-networking/06-debugging-cheatsheet.md#case-n403)
- [TLS breaks on one hostname after certificate rotation. What do you check?](../04-networking/06-debugging-cheatsheet.md#case-n404)
- [A gateway returns 502 or 504 after a release. Where do you look?](../04-networking/06-debugging-cheatsheet.md#case-n405)
- [Only one client sees 429 while others see 200. Is the service down?](../04-networking/06-debugging-cheatsheet.md#case-n406)
- [A rollout fails with address already in use. Should you stop the existing process?](../04-networking/06-debugging-cheatsheet.md#case-n407)

## Git and GitHub

- [Two branches conflict in deployment configuration. How do you resolve it?](../05-git/06-debugging-cheatsheet.md#case-g401)
- [Your push was rejected. How do you avoid losing someone else’s work?](../05-git/06-debugging-cheatsheet.md#case-g402)
- [You switched away from a detached commit. Is the work gone?](../05-git/06-debugging-cheatsheet.md#case-g403)
- [A merged release broke production. How do you undo it?](../05-git/06-debugging-cheatsheet.md#case-g404)
- [A credential was committed and pushed. Is deleting the file enough?](../05-git/06-debugging-cheatsheet.md#case-g405)
- [A change from Windows marks every line modified. What would you do?](../05-git/06-debugging-cheatsheet.md#case-g406)
- [CI builds the wrong version from a tag. What evidence do you collect?](../05-git/06-debugging-cheatsheet.md#case-g407)

## Delivery and containers

[Release process](../01-devops-fundamentals/README.md#scenario)


- [The build is green but no integration tests ran. What next?](../06-build-tools/README.md#scenario)

- [A feature flag changes after a parser upgrade. What do you check?](../06-build-tools/configuration/README.md#scenario)

- [Staging passed but production failed. Where do you start?](../07-cicd/README.md#scenario)

- [Jenkins times out before running Maven. What do you do?](../08-jenkins/README.md#scenario)

- [A deployment job is waiting indefinitely. What next?](../09-github-actions/README.md#scenario)

- [The final image exits but the builder works. What do you check?](../10-docker/README.md#scenario)

- [Latency spikes every time workers scale. What next?](../10-docker/internals/README.md#scenario)

- [Pods are Running but a Service has no usable endpoints. What do you do?](../11-kubernetes/README.md#scenario)

- [An upgrade times out. Where do you start?](../12-helm/README.md#scenario)

## AWS

- [A resource suddenly looks missing. What next?](../13-aws/foundations/README.md#scenario)

- [A Jenkins deployment gets AccessDenied. What next?](../13-aws/iam/README.md#scenario)

- [An instance is unreachable after a kernel update. What next?](../13-aws/ec2/README.md#scenario)

- [Private builds cannot download dependencies. What next?](../13-aws/vpc/README.md#scenario)

- [Only one prefix returns 403. What next?](../13-aws/s3/README.md#scenario)

- [A new rollout leaves no healthy targets. What next?](../13-aws/load-balancing/README.md#scenario)

- [A new release serves old JavaScript. What next?](../13-aws/dns-cdn/README.md#scenario)

- [Connections time out after a failover. What next?](../13-aws/rds/README.md#scenario)

- [An ECS deployment reports CannotPullContainerError. What next?](../13-aws/containers/README.md#scenario)

- [An outage produced no alarm. What next?](../13-aws/observability/README.md#scenario)

- [The build succeeds but deployment fails. What next?](../13-aws/delivery/README.md#scenario)

## Infrastructure

- [A deployment stops on a state lock. What next?](../14-terraform/README.md#scenario)

- [A role restarts a service on every run. What next?](../15-ansible/README.md#scenario)

- [A hotfix keeps disappearing. What next?](../16-gitops/README.md#scenario)

## Observability and security

- [An alert is firing but nobody was notified. What next?](../17-monitoring/prometheus/README.md#scenario)

- [The graph becomes flat after an edit. What next?](../17-monitoring/grafana/README.md#scenario)

- [Logs vanish after a collector update. What next?](../18-logging/README.md#scenario)

- [The Collector runs but traces disappear. What next?](../19-observability/README.md#scenario)

- [A dependency gate blocks an urgent fix. What next?](../20-devsecops/README.md#scenario)

- [A renewal succeeds but clients report expiry. What next?](../20-devsecops/secrets/README.md#scenario)

## Reliability

- [The service meets availability but users complain. What next?](../21-sre/README.md#scenario)

- [Several engineers want to change production at once. What do you do?](../21-sre/incidents/README.md#scenario)

- [The backup succeeded but a restore fails. What next?](../21-sre/recovery/README.md#scenario)

- [Traffic spikes while scaling is delayed. What next?](../21-sre/availability/README.md#scenario)

## Data and platform

- [Requests time out waiting for a connection. What next?](../22-databases/README.md#scenario)

- [Nginx starts returning 504. What next?](../23-nginx/README.md#scenario)

- [Data transfer cost doubles after a release. What next?](../cloud-cost/README.md#scenario)

- [A helper command hangs in CI. What next?](../24-python/README.md#scenario)

- [Backlog grows while worker CPU stays low. What next?](../25-system-design/README.md#scenario)

- [A canary doubles failures only for one route. What next?](../25-system-design/deployments/README.md#scenario)

- [A template update breaks new services. What next?](../26-platform-engineering/README.md#scenario)
