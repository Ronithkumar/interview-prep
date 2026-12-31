# AWS load balancing and Auto Scaling · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/aws-load-balancing.md) · [Scenarios](../interview-questions/aws-load-balancing-scenarios-and-tricky.md) · [Safety guide](README.md)

**P** AWS CLI examples are scoped read-only API inspections. First verify the approved account/profile/Region via STS caller identity; every target ARN, group, alarm and URL must refer to an explicitly authorized service. The bounded curl requests and local socket listing apply only to approved diagnostic hosts and expected read-only health endpoints. Outputs may contain private resource identifiers or customer data; redact before sharing. **C** Changes to routes, health thresholds, desired capacity, deployment versions, certificates and draining behavior require an approved plan, impact checks and rollback. Never run a cloud experiment in production, provision without budget approval, disable verification, widen security groups or delete resources as a default diagnosis.

## Find the symptom

- [A new rollout leaves no healthy targets. What next?](#case-lb401)
- [ALB returns HTTP 503 to users. How would you debug?](#case-lb402)
- [ALB returns 502 after a backend deployment. What do you check?](#case-lb403)
- [ALB shows 504 errors during peak traffic. How do you isolate the bottleneck?](#case-lb404)
- [Targets fail with a response-code mismatch. What next?](#case-lb405)
- [Targets time out but applications work on localhost. What do you inspect?](#case-lb406)
- [A valid domain reaches the wrong backend service. How do you narrow it down?](#case-lb407)
- [A certificate renewal leaves some HTTPS clients unable to connect. What do you check?](#case-lb408)
- [One zone has worse latency although the remaining zones are healthy. What next?](#case-lb409)
- [Auto Scaling repeatedly launches instances that never enter service. How do you investigate?](#case-lb410)
- [Traffic doubles but no new EC2 instances launch. What would you check?](#case-lb411)
- [The ASG scales out then immediately scales in repeatedly. How do you stop the oscillation?](#case-lb412)
- [Scale-in interrupts long-running user requests. How do you handle it?](#case-lb413)
- [A rolling instance refresh stops halfway. How do you recover without losing healthy capacity?](#case-lb414)
- [The scaling bill jumps while traffic remains unchanged. How do you investigate?](#case-lb415)

## Case LB401

[LB401 · A new rollout leaves no healthy targets. What next?](../interview-questions/aws-load-balancing-scenarios-and-tricky.md#lb401)

**Scope** — A new version has been deployed and healthy target count collapses. Confirm whether the prior pool still exists, which zones are affected and what changed.

**R/P · Evidence and commands** —

```bash
aws elbv2 describe-target-health --target-group-arn "${TG_ARN:?set approved TG_ARN}" --query 'TargetHealthDescriptions[].{Target:Target.Id,Port:Target.Port,State:TargetHealth.State,Reason:TargetHealth.Reason}' --output table --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws autoscaling describe-instance-refreshes --auto-scaling-group-name "${ASG_NAME:?set approved ASG_NAME}" --max-items 5 --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
curl -sS --connect-timeout 3 --max-time 10 -o /dev/null -w 'http=%{http_code} total=%{time_total}\n' "${APPROVED_HEALTH_URL:?set approved APPROVED_HEALTH_URL}"
```

**Interpret** — Target.ResponseCodeMismatch suggests a returned code; Target.Timeout suggests a slow or unreachable health endpoint. Refresh status indicates rollout progress, not application correctness.

**Mitigate · C** — I would first inspect target reason codes and refresh status, then compare the health path, listener, permitted network path and real application readiness against the previous version. If it is a bad release I would pause or stop further promotion and restore the known-good launch configuration or route to the already healthy pool through the approved procedure. I would keep healthy capacity serving during recovery rather than increase replacement pressure.

**Rollback** — Stop if healthy capacity drops further. If the failed release touched persistent state, validate compatibility before reverting. Revert the controlled routing or launch-template change, not unrelated infrastructure.

**Verify** — Healthy capacity by zone recovers, real requests meet error and latency goals, and replacement activity stabilizes.

**Prevent** — Canary gates, compatible migrations, explicit template versions and tested readiness.

[target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [load balancer troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html) · [asg instance refresh](https://docs.aws.amazon.com/autoscaling/ec2/userguide/asg-instance-refresh.html) · [instance refresh rollback](https://docs.aws.amazon.com/autoscaling/ec2/userguide/instance-refresh-rollback.html) · [describe target health](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html) · [describe instance refreshes](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-instance-refreshes.html)

## Case LB402

[LB402 · ALB returns HTTP 503 to users. How would you debug?](../interview-questions/aws-load-balancing-scenarios-and-tricky.md#lb402)

**Scope** — User traffic returns 503. Clarify whether all paths are affected and whether the observed response is from ALB or the target.

**R/P · Evidence and commands** —

```bash
aws elbv2 describe-rules --listener-arn "${LISTENER_ARN:?set approved LISTENER_ARN}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws elbv2 describe-target-health --target-group-arn "${TG_ARN:?set approved TG_ARN}" --query 'TargetHealthDescriptions[].{Target:Target.Id,Port:Target.Port,State:TargetHealth.State,Reason:TargetHealth.Reason}' --output table --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
curl -sS --connect-timeout 3 --max-time 10 -o /dev/null -w 'http=%{http_code} total=%{time_total}\n' "${APPROVED_HEALTH_URL:?set approved APPROVED_HEALTH_URL}"
aws cloudwatch get-metric-statistics --namespace AWS/ApplicationELB --metric-name HTTPCode_ELB_5XX_Count --start-time "${START_UTC:?approved window start}" --end-time "${END_UTC:?approved window end}" --period 60 --statistics Sum --dimensions Name=LoadBalancer,Value="${LB_DIM:?set approved app/name/id}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}" --query 'Datapoints'
aws cloudwatch get-metric-statistics --namespace AWS/ApplicationELB --metric-name HTTPCode_Target_5XX_Count --start-time "${START_UTC:?approved window start}" --end-time "${END_UTC:?approved window end}" --period 60 --statistics Sum --dimensions Name=LoadBalancer,Value="${LB_DIM:?set approved app/name/id}" Name=TargetGroup,Value="${TG_DIM:?set approved targetgroup/name/id}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}" --query 'Datapoints'
```

**Interpret** — No target descriptions or unused state plus matching rule is evidence of registration/routing problems; a target 503 is an application symptom.

**Mitigate · C** — I would inspect the listener rule that matched the request, its target group registration and health state. Then I would compare ELB 5xx and target 5xx metrics and recent routing changes. An empty group or only unused targets can produce an ALB 503; an app can return its own 503 as well. I would restore the intended group or address actual readiness only after identifying which case applies.

**Rollback** — Return to a previously verified rule or pool if the new routing caused the issue; do not route to unverified targets.

**Verify** — Correct host/path succeeds; healthy count and error metrics recover through representative traffic.

**Prevent** — Monitor target registration and real route success, validate deployment rule changes.

[load balancer troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html) · [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [rule action types](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/rule-action-types.html) · [load balancer cloudwatch metrics](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-cloudwatch-metrics.html) · [describe target health](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html) · [describe rules](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-rules.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html)

## Case LB403

[LB403 · ALB returns 502 after a backend deployment. What do you check?](../interview-questions/aws-load-balancing-scenarios-and-tricky.md#lb403)

**Scope** — Only the updated API shows 502 after a change to the backend server or protocol.

**R/P · Evidence and commands** —

```bash
aws elbv2 describe-target-groups --target-group-arns "${TG_ARN:?set approved TG_ARN}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws elbv2 describe-target-health --target-group-arn "${TG_ARN:?set approved TG_ARN}" --query 'TargetHealthDescriptions[].{Target:Target.Id,Port:Target.Port,State:TargetHealth.State,Reason:TargetHealth.Reason}' --output table --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
ss -lnt
curl -sS --connect-timeout 3 --max-time 10 -o /dev/null -w 'http=%{http_code} total=%{time_total}\n' "${APPROVED_HEALTH_URL:?set approved APPROVED_HEALTH_URL}"
aws cloudwatch get-metric-statistics --namespace AWS/ApplicationELB --metric-name HTTPCode_ELB_5XX_Count --start-time "${START_UTC:?approved window start}" --end-time "${END_UTC:?approved window end}" --period 60 --statistics Sum --dimensions Name=LoadBalancer,Value="${LB_DIM:?set approved app/name/id}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}" --query 'Datapoints'
aws cloudwatch get-metric-statistics --namespace AWS/ApplicationELB --metric-name HTTPCode_Target_5XX_Count --start-time "${START_UTC:?approved window start}" --end-time "${END_UTC:?approved window end}" --period 60 --statistics Sum --dimensions Name=LoadBalancer,Value="${LB_DIM:?set approved app/name/id}" Name=TargetGroup,Value="${TG_DIM:?set approved targetgroup/name/id}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}" --query 'Datapoints'
```

**Interpret** — Backend listener missing or listening on wrong port suggests configuration; logs and metrics distinguish target response from ALB failure.

**Mitigate · C** — I would distinguish ALB-generated errors from app responses in metrics and access logs, then compare the target group protocol and port to the actual service. I would inspect backend logs for connection resets, malformed responses or TLS handshake errors. I would validate the service locally on an approved host and restore the proven backend or route if the release introduced the fault.

**Rollback** — Revert the known matching app/protocol configuration or shift to the compatible prior pool; do not disable TLS verification controls casually.

**Verify** — Target connectivity, successful requests, latency and both error-rate categories stabilize.

**Prevent** — Test protocol and port compatibility, timeouts and graceful connection closure before promotion.

[load balancer troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html) · [load balancer cloudwatch metrics](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-cloudwatch-metrics.html) · [load balancer access logs](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-access-logs.html) · [load balancer target groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-target-groups.html) · [describe target groups](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-groups.html) · [describe target health](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html)

## Case LB404

[LB404 · ALB shows 504 errors during peak traffic. How do you isolate the bottleneck?](../interview-questions/aws-load-balancing-scenarios-and-tricky.md#lb404)

**Scope** — Latency and timeouts rise during a demand spike. Check whether the affected paths, zones and backend dependencies differ.

**R/P · Evidence and commands** —

```bash
aws autoscaling describe-auto-scaling-groups --auto-scaling-group-names "${ASG_NAME:?set approved ASG_NAME}" --query 'AutoScalingGroups[].{Desired:DesiredCapacity,Min:MinSize,Max:MaxSize,Instances:Instances,Health:HealthCheckType,Grace:HealthCheckGracePeriod}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws elbv2 describe-target-health --target-group-arn "${TG_ARN:?set approved TG_ARN}" --query 'TargetHealthDescriptions[].{Target:Target.Id,Port:Target.Port,State:TargetHealth.State,Reason:TargetHealth.Reason}' --output table --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
curl -sS --connect-timeout 3 --max-time 10 -o /dev/null -w 'http=%{http_code} total=%{time_total}\n' "${APPROVED_HEALTH_URL:?set approved APPROVED_HEALTH_URL}"
aws cloudwatch get-metric-statistics --namespace AWS/ApplicationELB --metric-name TargetResponseTime --start-time "${START_UTC:?approved window start}" --end-time "${END_UTC:?approved window end}" --period 60 --statistics Average --dimensions Name=LoadBalancer,Value="${LB_DIM:?set approved app/name/id}" Name=TargetGroup,Value="${TG_DIM:?set approved targetgroup/name/id}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}" --query 'Datapoints'
```

**Interpret** — Compare evidence with CloudWatch target response time and 504 logs; healthy targets plus high delay can implicate app/dependency, not registration.

**Mitigate · C** — I would compare ALB target response time with request count, healthy targets and backend saturation. I would inspect connection errors, application timings and dependencies before changing a timeout. If the workers are overloaded and scaling has room, I would use the approved capacity change; if a database or downstream dependency is limiting, I would mitigate that bottleneck or reduce demand. A longer timeout can hide or worsen queueing.

**Rollback** — Undo temporary capacity or timeout changes once stable if they do not improve the actual bottleneck.

**Verify** — Real request p95 latency, error rate, backend utilization and dependency health return to baseline.

**Prevent** — Load tests, useful scaling metrics, dependency limits and timeout budgets.

[load balancer troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html) · [load balancer cloudwatch metrics](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-cloudwatch-metrics.html) · [load balancer access logs](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-access-logs.html) · [as scaling target tracking](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-target-tracking.html) · [describe auto scaling groups](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-auto-scaling-groups.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html)

## Case LB405

[LB405 · Targets fail with a response-code mismatch. What next?](../interview-questions/aws-load-balancing-scenarios-and-tricky.md#lb405)

**Scope** — A newly introduced health endpoint returns codes that the load balancer rejects.

**R/P · Evidence and commands** —

```bash
aws elbv2 describe-target-groups --target-group-arns "${TG_ARN:?set approved TG_ARN}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws elbv2 describe-target-health --target-group-arn "${TG_ARN:?set approved TG_ARN}" --query 'TargetHealthDescriptions[].{Target:Target.Id,Port:Target.Port,State:TargetHealth.State,Reason:TargetHealth.Reason}' --output table --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
curl -sS --connect-timeout 3 --max-time 10 -o /dev/null -w 'http=%{http_code} total=%{time_total}\n' "${APPROVED_HEALTH_URL:?set approved APPROVED_HEALTH_URL}"
```

**Interpret** — ResponseCodeMismatch says a response did arrive; it is not sufficient evidence of a connectivity failure.

**Mitigate · C** — I would inspect the actual matcher, health path and protocol. Then I would call the exact readiness endpoint from an approved path, reproducing the expected host and port behavior, and check the backend response. If the server redirects or requires auth for health requests, I would make a deliberate lightweight readiness contract rather than accept every status code. I would validate one target before rolling out the fix.

**Rollback** — Restore the previous known-good health contract and application route if new settings cause broad failures.

**Verify** — Health transition succeeds and representative application traffic also succeeds.

**Prevent** — Readiness contract tests include status, host and backend port.

[target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [load balancer troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html) · [load balancer target groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-target-groups.html) · [describe target health](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html) · [describe target groups](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-groups.html)

## Case LB406

[LB406 · Targets time out but applications work on localhost. What do you inspect?](../interview-questions/aws-load-balancing-scenarios-and-tricky.md#lb406)

**Scope** — Local request passes; ELB's health check times out across one or more targets.

**R/P · Evidence and commands** —

```bash
aws elbv2 describe-target-health --target-group-arn "${TG_ARN:?set approved TG_ARN}" --query 'TargetHealthDescriptions[].{Target:Target.Id,Port:Target.Port,State:TargetHealth.State,Reason:TargetHealth.Reason}' --output table --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws elbv2 describe-target-groups --target-group-arns "${TG_ARN:?set approved TG_ARN}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
ss -lnt
curl -sS --connect-timeout 3 --max-time 10 -o /dev/null -w 'http=%{http_code} total=%{time_total}\n' "${APPROVED_HEALTH_URL:?set approved APPROVED_HEALTH_URL}"
```

**Interpret** — If socket listens only on loopback, the network listener cannot reach it; otherwise correlate networking and app timing.

**Mitigate · C** — I would compare the target group health port, application binding and actual allowed path. Localhost success is not network success. I would inspect listening sockets, security rules, route and network ACL behavior as applicable and test from approved reachability. If a change blocked only ALB traffic I would restore the required scoped connection, never open the backend to everyone.

**Rollback** — Undo a broad or ineffective rule change; restore only the verified prior access policy.

**Verify** — Health request reaches the target from the intended path, healthy count recovers; public/backend exposure remains correct.

**Prevent** — Check health-path reachability in infrastructure tests and validate target security group references.

[target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [load balancer update security groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-update-security-groups.html) · [load balancer security groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/load-balancer-security-groups.html) · [load balancer troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html) · [describe target health](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html) · [describe target groups](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-groups.html)

## Case LB407

[LB407 · A valid domain reaches the wrong backend service. How do you narrow it down?](../interview-questions/aws-load-balancing-scenarios-and-tricky.md#lb407)

**Scope** — The new /api route responds with the UI app, while another host is correct.

**R/P · Evidence and commands** —

```bash
aws elbv2 describe-rules --listener-arn "${LISTENER_ARN:?set approved LISTENER_ARN}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws elbv2 describe-target-health --target-group-arn "${TG_ARN:?set approved TG_ARN}" --query 'TargetHealthDescriptions[].{Target:Target.Id,Port:Target.Port,State:TargetHealth.State,Reason:TargetHealth.Reason}' --output table --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
curl -sS --connect-timeout 3 --max-time 10 -o /dev/null -w 'http=%{http_code} total=%{time_total}\n' "${APPROVED_HEALTH_URL:?set approved APPROVED_HEALTH_URL}"
```

**Interpret** — Rules list exposes priority and actions; compare with the exact URL and configured conditions.

**Mitigate · C** — I would inspect the actual HTTPS listener, rule priorities, host/path conditions and default action. I would then reproduce the exact approved hostname and path instead of just calling the LB DNS name. If a broad rule matches before the specific path, I would correct priority or pattern through the approved configuration and make sure unrelated routes still work.

**Rollback** — Restore the previous rule order if the intended route or unrelated paths fail.

**Verify** — Expected backend identity for each tested host/path, correct redirects and no unexpected default responses.

**Prevent** — Add a routing test matrix to deployment gates and explicit fallback handling.

[listener rules](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/listener-rules.html) · [rule action types](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/rule-action-types.html) · [load balancer listeners](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-listeners.html) · [describe rules](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-rules.html) · [describe target health](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html)

## Case LB408

[LB408 · A certificate renewal leaves some HTTPS clients unable to connect. What do you check?](../interview-questions/aws-load-balancing-scenarios-and-tricky.md#lb408)

**Scope** — Clients report certificate or TLS errors after a listener certificate change.

**R/P · Evidence and commands** —

```bash
aws elbv2 describe-listener-certificates --listener-arn "${LISTENER_ARN:?set approved LISTENER_ARN}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws elbv2 describe-listeners --listener-arns "${LISTENER_ARN:?set approved LISTENER_ARN}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
curl -sS --connect-timeout 3 --max-time 10 -o /dev/null -w 'http=%{http_code} total=%{time_total}\n' "${APPROVED_HEALTH_URL:?set approved APPROVED_HEALTH_URL}"
```

**Interpret** — Inspect certificate associations and listener policy; curl without -k validates server cert using local trust.

**Mitigate · C** — I would check the listener certificate list, default certificate, hostname coverage, expiry and TLS policy. I would reproduce a bounded TLS handshake using the real approved hostname and compare whether clients with different SNI or protocol support behave differently. I would restore a valid known-good certificate or policy if available and acceptable, not bypass certificate checks.

**Rollback** — Return to the approved valid prior cert/policy only if it covers the intended hosts and complies with security.

**Verify** — Successful certificate verification, expected hostname and client compatibility across affected routes.

**Prevent** — Renewal monitoring and automated compatibility checks for certificate and policy updates.

[https listener certificates](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/https-listener-certificates.html) · [create https listener](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/create-https-listener.html) · [load balancer listeners](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-listeners.html) · [describe listener certificates](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-listener-certificates.html) · [describe listeners](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-listeners.html)

## Case LB409

[LB409 · One zone has worse latency although the remaining zones are healthy. What next?](../interview-questions/aws-load-balancing-scenarios-and-tricky.md#lb409)

**Scope** — Service errors or slow requests correlate to one zone; compare client routing and healthy target count per zone.

**R/P · Evidence and commands** —

```bash
aws elbv2 describe-load-balancers --load-balancer-arns "${LB_ARN:?set approved LB_ARN}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws elbv2 describe-target-group-attributes --target-group-arn "${TG_ARN:?set approved TG_ARN}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws elbv2 describe-target-health --target-group-arn "${TG_ARN:?set approved TG_ARN}" --query 'TargetHealthDescriptions[].{Target:Target.Id,Port:Target.Port,State:TargetHealth.State,Reason:TargetHealth.Reason}' --output table --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudwatch get-metric-statistics --namespace AWS/ApplicationELB --metric-name HealthyHostCount --start-time "${START_UTC:?approved window start}" --end-time "${END_UTC:?approved window end}" --period 60 --statistics Minimum --dimensions Name=LoadBalancer,Value="${LB_DIM:?set approved app/name/id}" Name=TargetGroup,Value="${TG_DIM:?set approved targetgroup/name/id}" Name=AvailabilityZone,Value="${AZ:?set approved AZ}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Load balancer attributes and target group settings determine cross-zone behavior; per-zone metrics are needed to see actual impact. For ALB only, example uses CloudWatch dimension suffixes rather than full ARNs and an approved ISO-8601 UTC time window; NLB uses AWS/NetworkELB and its metric definitions.

**Mitigate · C** — I would inspect load balancer enabled zones, target registrations, target health and cross-zone settings. A zone with fewer healthy workers can become overloaded, especially with zonal-only routing. I would preserve sufficient capacity in healthy zones and use the approved zonal mitigation or restore balanced capacity when evidence supports it. I would confirm the remaining fleet and dependencies can handle the extra demand before shifting.

**Rollback** — Reverse any temporary traffic shift or capacity change only when the original zone is confirmed able to handle demand.

**Verify** — Per-zone latency, healthy capacity, user success and remaining-zone saturation are stable.

**Prevent** — Alert on per-zone health and load; test a whole-zone loss with controlled headroom.

[how elastic load balancing works](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html) · [edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html) · [edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/edit-target-group-attributes.html) · [disaster recovery resiliency](https://docs.aws.amazon.com/autoscaling/ec2/userguide/disaster-recovery-resiliency.html) · [describe load balancers](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-load-balancers.html) · [describe target group attributes](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-group-attributes.html) · [describe target health](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html)

## Case LB410

[LB410 · Auto Scaling repeatedly launches instances that never enter service. How do you investigate?](../interview-questions/aws-load-balancing-scenarios-and-tricky.md#lb410)

**Scope** — Desired capacity remains unmet and launch or initialization activity repeats.

**R/P · Evidence and commands** —

```bash
aws autoscaling describe-scaling-activities --auto-scaling-group-name "${ASG_NAME:?set approved ASG_NAME}" --max-items 10 --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws autoscaling describe-auto-scaling-groups --auto-scaling-group-names "${ASG_NAME:?set approved ASG_NAME}" --query 'AutoScalingGroups[].{Desired:DesiredCapacity,Min:MinSize,Max:MaxSize,Instances:Instances,Health:HealthCheckType,Grace:HealthCheckGracePeriod}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws autoscaling describe-lifecycle-hooks --auto-scaling-group-name "${ASG_NAME:?set approved ASG_NAME}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws elbv2 describe-target-health --target-group-arn "${TG_ARN:?set approved TG_ARN}" --query 'TargetHealthDescriptions[].{Target:Target.Id,Port:Target.Port,State:TargetHealth.State,Reason:TargetHealth.Reason}' --output table --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Failed activity reason is actionable; prolonged Pending:Wait may indicate a launch hook, while running unhealthy needs readiness evidence.

**Mitigate · C** — I would start with scaling activity status and reasons: failed launch due to capacity, quota or launch-template settings differs from a running instance stuck in Pending or failing health. Then I would compare the template version, hook state, startup logs and target health. For a common bootstrap regression I would stop the failing promotion and restore the known-good template rather than repeatedly launch identical broken servers.

**Rollback** — Use approved deployment rollback and preserve working capacity; do not disable health replacement globally just to hide the issue.

**Verify** — Activity reaches successful launch, ready targets increase and new instances follow normal lifecycle timing.

**Prevent** — Immutable tested images, bootstrap tests, quota visibility and alarms on prolonged Pending or launch failures.

[ts as instancelaunchfailure](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ts-as-instancelaunchfailure.html) · [ts as healthchecks](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ts-as-healthchecks.html) · [launch templates](https://docs.aws.amazon.com/autoscaling/ec2/userguide/launch-templates.html) · [lifecycle hooks](https://docs.aws.amazon.com/autoscaling/ec2/userguide/lifecycle-hooks.html) · [describe scaling activities](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-scaling-activities.html) · [describe auto scaling groups](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-auto-scaling-groups.html) · [describe lifecycle hooks](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-lifecycle-hooks.html)

## Case LB411

[LB411 · Traffic doubles but no new EC2 instances launch. What would you check?](../interview-questions/aws-load-balancing-scenarios-and-tricky.md#lb411)

**Scope** — Request load and latency rise while the ASG count stays unchanged.

**R/P · Evidence and commands** —

```bash
aws autoscaling describe-auto-scaling-groups --auto-scaling-group-names "${ASG_NAME:?set approved ASG_NAME}" --query 'AutoScalingGroups[].{Desired:DesiredCapacity,Min:MinSize,Max:MaxSize,Instances:Instances,Health:HealthCheckType,Grace:HealthCheckGracePeriod}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws autoscaling describe-policies --auto-scaling-group-name "${ASG_NAME:?set approved ASG_NAME}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws cloudwatch describe-alarms --alarm-names "${ALARM_NAME:?set approved ALARM_NAME}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws autoscaling describe-scaling-activities --auto-scaling-group-name "${ASG_NAME:?set approved ASG_NAME}" --max-items 10 --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Max equal desired means ordinary policy scale-out is bounded; missing metric or failed launch requires different action.

**Mitigate · C** — I would compare desired and max capacity, active scaling policy, metric data and alarm state. I would verify the metric reflects demand per unit of capacity, check whether new instances are warming up and inspect scaling activities. If the group reached its approved ceiling, I would request or use the authorized capacity adjustment after checking dependency limits. If the metric is missing or unsuitable, I would restore reliable measurement first.

**Rollback** — Undo emergency limits or policy changes when stable and validate their impact before making permanent.

**Verify** — Desired and ready capacity track demand, service latency improves and no unstable scaling appears.

**Prevent** — Use load testing, metric validity alarms and capacity ceiling alerts.

[as scaling target tracking](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-target-tracking.html) · [as scale based on demand](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scale-based-on-demand.html) · [ec2 auto scaling default instance warmup](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-default-instance-warmup.html) · [ec2 auto scaling metrics](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-metrics.html) · [describe auto scaling groups](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-auto-scaling-groups.html) · [describe policies](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-policies.html) · [describe alarms](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/describe-alarms.html)

## Case LB412

[LB412 · The ASG scales out then immediately scales in repeatedly. How do you stop the oscillation?](../interview-questions/aws-load-balancing-scenarios-and-tricky.md#lb412)

**Scope** — Capacity and cost oscillate during otherwise ordinary traffic.

**R/P · Evidence and commands** —

```bash
aws autoscaling describe-auto-scaling-groups --auto-scaling-group-names "${ASG_NAME:?set approved ASG_NAME}" --query 'AutoScalingGroups[].{Desired:DesiredCapacity,Min:MinSize,Max:MaxSize,Instances:Instances,Health:HealthCheckType,Grace:HealthCheckGracePeriod}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws autoscaling describe-policies --auto-scaling-group-name "${ASG_NAME:?set approved ASG_NAME}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws autoscaling describe-scaling-activities --auto-scaling-group-name "${ASG_NAME:?set approved ASG_NAME}" --max-items 10 --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Activities show actual timing and cause descriptions; compare with metric and policy intervals rather than guessing.

**Mitigate · C** — I would inspect the scaling activity timeline, policy conflicts, metric resolution and the time required for new instances to settle. I would check if the metric scales with instance count and whether readiness and warmup measurements are realistic. Then I would tune the approved scaling configuration, such as using appropriate target tracking behavior or consolidation of competing policies, while retaining enough safe minimum capacity.

**Rollback** — Revert changes if latency or healthy counts degrade. Do not arbitrarily suspend all scaling under live demand.

**Verify** — Fewer repetitive events, appropriate capacity under sustained load and stable latency and error levels.

**Prevent** — Staging demand replay, metric validation, measured warmup and alarms for scaling anomalies.

[as scaling target tracking](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-target-tracking.html) · [ec2 auto scaling default instance warmup](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-default-instance-warmup.html) · [as scaling simple step](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-simple-step.html) · [health check grace period](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-check-grace-period.html) · [describe auto scaling groups](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-auto-scaling-groups.html) · [describe policies](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-policies.html) · [describe scaling activities](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-scaling-activities.html)

## Case LB413

[LB413 · Scale-in interrupts long-running user requests. How do you handle it?](../interview-questions/aws-load-balancing-scenarios-and-tricky.md#lb413)

**Scope** — Requests or persistent connections break when the group scales in or deploys a replacement.

**R/P · Evidence and commands** —

```bash
aws elbv2 describe-target-group-attributes --target-group-arn "${TG_ARN:?set approved TG_ARN}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws autoscaling describe-scaling-activities --auto-scaling-group-name "${ASG_NAME:?set approved ASG_NAME}" --max-items 10 --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws autoscaling describe-lifecycle-hooks --auto-scaling-group-name "${ASG_NAME:?set approved ASG_NAME}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Target group draining settings plus lifecycle timestamps and app error timestamps can support the causal link.

**Mitigate · C** — I would correlate interrupted requests with deregistration, lifecycle events and application shutdown logs. I would confirm the target draining interval and termination behavior, then design a graceful shutdown that stops accepting new work and completes safe in-flight requests within the approved window. For work that cannot complete, use retries or durable checkpoints. I would retain enough capacity during mitigation instead of disabling all scale-in.

**Rollback** — Revert a shortened drain setting or faulty termination hook, ensure healthy capacity before continuing.

**Verify** — New traffic avoids the draining target, completion and retry behavior meet requirements, and scale-in finishes cleanly.

**Prevent** — Test long requests, idempotency and interruption handling before production rollout.

[edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html) · [edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/edit-target-group-attributes.html) · [lifecycle hooks](https://docs.aws.amazon.com/autoscaling/ec2/userguide/lifecycle-hooks.html) · [ec2 auto scaling lifecycle](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-lifecycle.html) · [ec2 auto scaling termination policies](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-termination-policies.html) · [describe target group attributes](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-group-attributes.html) · [describe scaling activities](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-scaling-activities.html) · [describe lifecycle hooks](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-lifecycle-hooks.html)

## Case LB414

[LB414 · A rolling instance refresh stops halfway. How do you recover without losing healthy capacity?](../interview-questions/aws-load-balancing-scenarios-and-tricky.md#lb414)

**Scope** — The deployment is partially replaced, and refresh progress stalls or fails.

**R/P · Evidence and commands** —

```bash
aws autoscaling describe-instance-refreshes --auto-scaling-group-name "${ASG_NAME:?set approved ASG_NAME}" --max-items 5 --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws autoscaling describe-auto-scaling-groups --auto-scaling-group-names "${ASG_NAME:?set approved ASG_NAME}" --query 'AutoScalingGroups[].{Desired:DesiredCapacity,Min:MinSize,Max:MaxSize,Instances:Instances,Health:HealthCheckType,Grace:HealthCheckGracePeriod}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws elbv2 describe-target-health --target-group-arn "${TG_ARN:?set approved TG_ARN}" --query 'TargetHealthDescriptions[].{Target:Target.Id,Port:Target.Port,State:TargetHealth.State,Reason:TargetHealth.Reason}' --output table --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — Refresh status reason identifies controller progress; compare actual fleet template versions and target state.

**Mitigate · C** — I would read the refresh status and reason, check healthy capacity, pending instances and target health, and confirm the old and new template versions. I would stop further rollout if customer impact is growing. If supported and appropriate, I would use the documented rollback to a known-good version, considering persistent-state compatibility; otherwise follow the approved manual recovery plan. I would verify both capacity and application versions before restarting.

**Rollback** — Maintain the verified old pool where possible; don't delete it while rollback is still required.

**Verify** — Refresh or rollback reaches intended terminal state; fleet configuration and real request success agree.

**Prevent** — Pin template versions, test rollback eligibility, add checkpoints and alarm gates.

[asg instance refresh](https://docs.aws.amazon.com/autoscaling/ec2/userguide/asg-instance-refresh.html) · [instance refresh rollback](https://docs.aws.amazon.com/autoscaling/ec2/userguide/instance-refresh-rollback.html) · [launch templates](https://docs.aws.amazon.com/autoscaling/ec2/userguide/launch-templates.html) · [describe instance refreshes](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-instance-refreshes.html) · [describe auto scaling groups](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-auto-scaling-groups.html) · [describe target health](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html)

## Case LB415

[LB415 · The scaling bill jumps while traffic remains unchanged. How do you investigate?](../interview-questions/aws-load-balancing-scenarios-and-tricky.md#lb415)

**Scope** — Cloud spend rises; request count does not appear to increase.

**R/P · Evidence and commands** —

```bash
aws autoscaling describe-auto-scaling-groups --auto-scaling-group-names "${ASG_NAME:?set approved ASG_NAME}" --query 'AutoScalingGroups[].{Desired:DesiredCapacity,Min:MinSize,Max:MaxSize,Instances:Instances,Health:HealthCheckType,Grace:HealthCheckGracePeriod}' --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws autoscaling describe-scaling-activities --auto-scaling-group-name "${ASG_NAME:?set approved ASG_NAME}" --max-items 10 --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
aws autoscaling describe-policies --auto-scaling-group-name "${ASG_NAME:?set approved ASG_NAME}" --profile "${AWS_PROFILE:?approved profile}" --region "${AWS_REGION:?approved region}"
```

**Interpret** — A rise in desired count or replacement activity can explain compute; actual billing breakdown is required to attribute dollars.

**Mitigate · C** — I would separate load balancer usage dimensions from compute, storage and data-transfer cost. I would compare the fleet size over time with desired capacity, activity causes, policy changes, replacement churn and any new warm-pool or instance configuration. Then I would verify rightsizing and scaling metrics and propose an approved correction with minimum resilience preserved. I would not terminate capacity blindly based on a daily cost chart.

**Rollback** — Restore expected capacity/policy configuration if evidence supports the change; preserve baseline and recover if SLOs degrade.

**Verify** — Capacity and request SLOs remain healthy; subsequent billing and usage trend toward expected values.

**Prevent** — Daily cost anomaly alerts, tag ownership, metric-based scaling and regular cost reviews.

[pricing](https://aws.amazon.com/elasticloadbalancing/pricing/) · [ec2 auto scaling metrics](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-metrics.html) · [ec2 auto scaling mixed instances groups](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-mixed-instances-groups.html) · [describe scaling activities](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-scaling-activities.html) · [describe auto scaling groups](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-auto-scaling-groups.html) · [describe policies](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-policies.html)
