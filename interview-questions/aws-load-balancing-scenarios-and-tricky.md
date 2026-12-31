# AWS load balancing and Auto Scaling · 29 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/aws-load-balancing.md) · [Concepts](aws-load-balancing.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Routing, target health and connectivity](#topic-1) · 14 questions · [Scenarios](#lb402) / [Tricky questions](#lb501)
- [2. Deployment, lifecycle and safe changes](#topic-2) · 9 questions · [Scenarios](#lb401) / [Tricky questions](#lb503)
- [3. Demand, scaling and cost](#topic-3) · 6 questions · [Scenarios](#lb411) / [Tricky questions](#lb508)

<a name="topic-1"></a>
## 1. Routing, target health and connectivity

**Scenarios**

<a name="lb402"></a>
### 1. ALB returns HTTP 503 to users. How would you debug?

**Situation and task**

User traffic returns 503. Clarify whether all paths are affected and whether the observed response is from ALB or the target.

**Action**

I would inspect the listener rule that matched the request, its target group registration and health state. Then I would compare ELB 5xx and target 5xx metrics and recent routing changes. An empty group or only unused targets can produce an ALB 503; an app can return its own 503 as well. I would restore the intended group or address actual readiness only after identifying which case applies.

**Result to verify**

Correct host/path succeeds; healthy count and error metrics recover through representative traffic.

**Rollback boundary**

Return to a previously verified rule or pool if the new routing caused the issue; do not route to unverified targets.

**Follow-up — Why not just add EC2 instances?**

It won't fix a rule pointing at an empty or wrong group.

**Prevent recurrence**

Monitor target registration and real route success, validate deployment rule changes.

[Commands and interpretation](../cheatsheets/aws-load-balancing.md#case-lb402)

*References:* P0 · Original scenario · [load balancer troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html) · [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [rule action types](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/rule-action-types.html) · [load balancer cloudwatch metrics](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-cloudwatch-metrics.html) · [describe target health](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html) · [describe rules](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-rules.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html)

<a name="lb403"></a>
### 2. ALB returns 502 after a backend deployment. What do you check?

**Situation and task**

Only the updated API shows 502 after a change to the backend server or protocol.

**Action**

I would distinguish ALB-generated errors from app responses in metrics and access logs, then compare the target group protocol and port to the actual service. I would inspect backend logs for connection resets, malformed responses or TLS handshake errors. I would validate the service locally on an approved host and restore the proven backend or route if the release introduced the fault.

**Result to verify**

Target connectivity, successful requests, latency and both error-rate categories stabilize.

**Rollback boundary**

Revert the known matching app/protocol configuration or shift to the compatible prior pool; do not disable TLS verification controls casually.

**Follow-up — What if the targets are all healthy?**

A health endpoint can pass while a particular route or connection pattern fails.

**Prevent recurrence**

Test protocol and port compatibility, timeouts and graceful connection closure before promotion.

[Commands and interpretation](../cheatsheets/aws-load-balancing.md#case-lb403)

*References:* P0 · Original scenario · [load balancer troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html) · [load balancer cloudwatch metrics](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-cloudwatch-metrics.html) · [load balancer access logs](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-access-logs.html) · [load balancer target groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-target-groups.html) · [describe target groups](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-groups.html) · [describe target health](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html)

<a name="lb404"></a>
### 3. ALB shows 504 errors during peak traffic. How do you isolate the bottleneck?

**Situation and task**

Latency and timeouts rise during a demand spike. Check whether the affected paths, zones and backend dependencies differ.

**Action**

I would compare ALB target response time with request count, healthy targets and backend saturation. I would inspect connection errors, application timings and dependencies before changing a timeout. If the workers are overloaded and scaling has room, I would use the approved capacity change; if a database or downstream dependency is limiting, I would mitigate that bottleneck or reduce demand. A longer timeout can hide or worsen queueing.

**Result to verify**

Real request p95 latency, error rate, backend utilization and dependency health return to baseline.

**Rollback boundary**

Undo temporary capacity or timeout changes once stable if they do not improve the actual bottleneck.

**Follow-up — Can 504 happen with low CPU?**

Yes. Network connections, I/O waits and downstream services can cause timeouts.

**Prevent recurrence**

Load tests, useful scaling metrics, dependency limits and timeout budgets.

[Commands and interpretation](../cheatsheets/aws-load-balancing.md#case-lb404)

*References:* P0 · Original scenario · [load balancer troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html) · [load balancer cloudwatch metrics](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-cloudwatch-metrics.html) · [load balancer access logs](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-access-logs.html) · [as scaling target tracking](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-target-tracking.html) · [describe auto scaling groups](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-auto-scaling-groups.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html) · [E74](../research/INTERVIEW-EXPERIENCES.md#e74)

<a name="lb405"></a>
### 4. Targets fail with a response-code mismatch. What next?

**Situation and task**

A newly introduced health endpoint returns codes that the load balancer rejects.

**Action**

I would inspect the actual matcher, health path and protocol. Then I would call the exact readiness endpoint from an approved path, reproducing the expected host and port behavior, and check the backend response. If the server redirects or requires auth for health requests, I would make a deliberate lightweight readiness contract rather than accept every status code. I would validate one target before rolling out the fix.

**Result to verify**

Health transition succeeds and representative application traffic also succeeds.

**Rollback boundary**

Restore the previous known-good health contract and application route if new settings cause broad failures.

**Follow-up — Would accepting 200–499 solve it?**

It might hide broken readiness or authentication errors; match only intentional outcomes.

**Prevent recurrence**

Readiness contract tests include status, host and backend port.

[Commands and interpretation](../cheatsheets/aws-load-balancing.md#case-lb405)

*References:* P0 · Original scenario · [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [load balancer troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html) · [load balancer target groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-target-groups.html) · [describe target health](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html) · [describe target groups](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-groups.html)

<a name="lb406"></a>
### 5. Targets time out but applications work on localhost. What do you inspect?

**Situation and task**

Local request passes; ELB's health check times out across one or more targets.

**Action**

I would compare the target group health port, application binding and actual allowed path. Localhost success is not network success. I would inspect listening sockets, security rules, route and network ACL behavior as applicable and test from approved reachability. If a change blocked only ALB traffic I would restore the required scoped connection, never open the backend to everyone.

**Result to verify**

Health request reaches the target from the intended path, healthy count recovers; public/backend exposure remains correct.

**Rollback boundary**

Undo a broad or ineffective rule change; restore only the verified prior access policy.

**Follow-up — Does Target.Timeout prove the security group is wrong?**

No; a slow application, incorrect port, missing route or dropped connection can all produce it.

**Prevent recurrence**

Check health-path reachability in infrastructure tests and validate target security group references.

[Commands and interpretation](../cheatsheets/aws-load-balancing.md#case-lb406)

*References:* P0 · Original scenario · [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [load balancer update security groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-update-security-groups.html) · [load balancer security groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/load-balancer-security-groups.html) · [load balancer troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html) · [describe target health](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html) · [describe target groups](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-groups.html)

<a name="lb407"></a>
### 6. A valid domain reaches the wrong backend service. How do you narrow it down?

**Situation and task**

The new /api route responds with the UI app, while another host is correct.

**Action**

I would inspect the actual HTTPS listener, rule priorities, host/path conditions and default action. I would then reproduce the exact approved hostname and path instead of just calling the LB DNS name. If a broad rule matches before the specific path, I would correct priority or pattern through the approved configuration and make sure unrelated routes still work.

**Result to verify**

Expected backend identity for each tested host/path, correct redirects and no unexpected default responses.

**Rollback boundary**

Restore the previous rule order if the intended route or unrelated paths fail.

**Follow-up — Do path rules automatically strip the path prefix?**

Do not assume that; forwarding and any configured transformations determine what the target receives.

**Prevent recurrence**

Add a routing test matrix to deployment gates and explicit fallback handling.

[Commands and interpretation](../cheatsheets/aws-load-balancing.md#case-lb407)

*References:* P0 · Original scenario · [listener rules](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/listener-rules.html) · [rule action types](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/rule-action-types.html) · [load balancer listeners](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-listeners.html) · [describe rules](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-rules.html) · [describe target health](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html)

<a name="lb408"></a>
### 7. A certificate renewal leaves some HTTPS clients unable to connect. What do you check?

**Situation and task**

Clients report certificate or TLS errors after a listener certificate change.

**Action**

I would check the listener certificate list, default certificate, hostname coverage, expiry and TLS policy. I would reproduce a bounded TLS handshake using the real approved hostname and compare whether clients with different SNI or protocol support behave differently. I would restore a valid known-good certificate or policy if available and acceptable, not bypass certificate checks.

**Result to verify**

Successful certificate verification, expected hostname and client compatibility across affected routes.

**Rollback boundary**

Return to the approved valid prior cert/policy only if it covers the intended hosts and complies with security.

**Follow-up — Can a health check stay green while HTTPS clients fail?**

Yes; target health and front-end TLS negotiation are separate.

**Prevent recurrence**

Renewal monitoring and automated compatibility checks for certificate and policy updates.

[Commands and interpretation](../cheatsheets/aws-load-balancing.md#case-lb408)

*References:* P0 · Original scenario · [https listener certificates](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/https-listener-certificates.html) · [create https listener](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/create-https-listener.html) · [load balancer listeners](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-listeners.html) · [describe listener certificates](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-listener-certificates.html) · [describe listeners](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-listeners.html)

<a name="lb409"></a>
### 8. One zone has worse latency although the remaining zones are healthy. What next?

**Situation and task**

Service errors or slow requests correlate to one zone; compare client routing and healthy target count per zone.

**Action**

I would inspect load balancer enabled zones, target registrations, target health and cross-zone settings. A zone with fewer healthy workers can become overloaded, especially with zonal-only routing. I would preserve sufficient capacity in healthy zones and use the approved zonal mitigation or restore balanced capacity when evidence supports it. I would confirm the remaining fleet and dependencies can handle the extra demand before shifting.

**Result to verify**

Per-zone latency, healthy capacity, user success and remaining-zone saturation are stable.

**Rollback boundary**

Reverse any temporary traffic shift or capacity change only when the original zone is confirmed able to handle demand.

**Follow-up — Does an ASG with three subnets guarantee each has equal healthy capacity at all times?**

No; launches, failures, instance availability and health can temporarily cause imbalance.

**Prevent recurrence**

Alert on per-zone health and load; test a whole-zone loss with controlled headroom.

[Commands and interpretation](../cheatsheets/aws-load-balancing.md#case-lb409)

*References:* P0 · Original scenario · [how elastic load balancing works](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html) · [edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html) · [edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/edit-target-group-attributes.html) · [disaster recovery resiliency](https://docs.aws.amazon.com/autoscaling/ec2/userguide/disaster-recovery-resiliency.html) · [describe load balancers](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-load-balancers.html) · [describe target group attributes](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-group-attributes.html) · [describe target health](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html) · [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html)

**Tricky questions**

<a name="lb501"></a>
### 9. Will an ALB always stop routing when every target is unhealthy?

**Interview answer**

No. In the documented all-unhealthy condition, ALB can fail open and send traffic to registered targets regardless of health status. Therefore target health is not a reliable isolation mechanism. If I need to remove bad capacity I would explicitly shift traffic to an approved known-good target group or isolate the offending targets, verify actual requests and avoid relying only on the health indicator.

**Follow-up — Is an empty group the same as all registered targets being unhealthy?**

No. Empty or unused target groups can yield different behavior such as ALB 503; inspect the real state.

*References:* P1 · Documentation-based · [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html)

<a name="lb502"></a>
### 10. A new target receives traffic after one successful health check. Is that a bug?

**Interview answer**

Not necessarily. For an ALB newly registered target, one successful check is enough for initial healthy status. The configured healthy threshold is important for returning an already unhealthy target to service. That means I would make the readiness endpoint accurately reflect the ability to serve from the first successful response. I would not depend on several checks delaying initial traffic.

**Follow-up — Does initial healthy mean fully warmed for peak traffic?**

No; use measured warmup and appropriate traffic management.

*References:* P1 · Documentation-based · [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)

<a name="lb504"></a>
### 11. Is ALB's 502 necessarily an application-generated 502?

**Interview answer**

No. A load balancer can generate its own 502 if the target connection or response fails in a documented way, and an application can also return a 502 response itself. I compare the ELB and target 5xx metrics and access log fields, then inspect backend logs. The next action depends on where the failure originated rather than the status code alone.

**Follow-up — Does an ALB 504 identify the exact root cause?**

No; it indicates a timeout class; examine connection timing, backend latency and relevant settings.

*References:* P1 · Documentation-based · [load balancer troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html) · [load balancer cloudwatch metrics](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-cloudwatch-metrics.html) · [load balancer access logs](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-access-logs.html)

<a name="lb505"></a>
### 12. Does an NLB always preserve the original source IP?

**Interview answer**

No, preservation depends on target type, protocol and target-group attributes, with documented restrictions. I would verify what source address the target really observes, and use Proxy Protocol v2 only when the backend supports it and the specific design needs it. Enabling it blindly can break an application that expects plain protocol bytes. Security-group behavior should also be checked separately.

**Follow-up — Can the application simply trust an arbitrary forwarded-value header?**

No. Establish the trusted proxy boundary and sanitize or interpret forwarded values accordingly.

*References:* P1 · Documentation-based · [edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/edit-target-group-attributes.html) · [load balancer target groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/load-balancer-target-groups.html) · [load balancer security groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/load-balancer-security-groups.html)

<a name="lb506"></a>
### 13. Can an NLB use a public IP that never changes even if AZs change?

**Interview answer**

NLB provides stable addresses per enabled zone, and an internet-facing configuration can use allocated Elastic IP addresses. It does not mean one universal address for every zone or all future configurations. The application should normally use the load balancer DNS name, and any IP allowlist design must maintain the full set of intended zonal addresses.

**Follow-up — Why might a zonal IP disappear from DNS?**

NLB zonal health or failover behavior can remove an affected zone's record.

*References:* P1 · Documentation-based · [introduction](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/introduction.html) · [how elastic load balancing works](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html)

<a name="lb513"></a>
### 14. Can an internal ALB be used by an internet client without additional networking?

**Interview answer**

Not normally. An internal ALB resolves to private addresses, and a client needs an authorized reachable private network path. Its DNS hostname alone does not make it Internet-accessible. I would verify the intended caller and use an approved access pattern rather than switch the load balancer to public to solve a connectivity problem.

**Follow-up — Can a public ALB send requests to private targets?**

Yes, when the private target networking and permissions support it.

*References:* P1 · Documentation-based · [how elastic load balancing works](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html) · [application load balancers](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/application-load-balancers.html)

<a name="topic-2"></a>
## 2. Deployment, lifecycle and safe changes

**Scenarios**

<a name="lb401"></a>
### 15. A new rollout leaves no healthy targets. What next?

**Situation and task**

A new version has been deployed and healthy target count collapses. Confirm whether the prior pool still exists, which zones are affected and what changed.

**Action**

I would first inspect target reason codes and refresh status, then compare the health path, listener, permitted network path and real application readiness against the previous version. If it is a bad release I would pause or stop further promotion and restore the known-good launch configuration or route to the already healthy pool through the approved procedure. I would keep healthy capacity serving during recovery rather than increase replacement pressure.

**Result to verify**

Healthy capacity by zone recovers, real requests meet error and latency goals, and replacement activity stabilizes.

**Rollback boundary**

Stop if healthy capacity drops further. If the failed release touched persistent state, validate compatibility before reverting. Revert the controlled routing or launch-template change, not unrelated infrastructure.

**Follow-up — What if all targets are unhealthy even after stopping the rollout?**

Check whether an old healthy pool actually exists; treat documented fail-open as possible, so explicitly isolate bad routing if needed.

**Prevent recurrence**

Canary gates, compatible migrations, explicit template versions and tested readiness.

[Commands and interpretation](../cheatsheets/aws-load-balancing.md#case-lb401)

*References:* P0 · Original scenario · [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [load balancer troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html) · [asg instance refresh](https://docs.aws.amazon.com/autoscaling/ec2/userguide/asg-instance-refresh.html) · [instance refresh rollback](https://docs.aws.amazon.com/autoscaling/ec2/userguide/instance-refresh-rollback.html) · [describe target health](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html) · [describe instance refreshes](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-instance-refreshes.html)

<a name="lb410"></a>
### 16. Auto Scaling repeatedly launches instances that never enter service. How do you investigate?

**Situation and task**

Desired capacity remains unmet and launch or initialization activity repeats.

**Action**

I would start with scaling activity status and reasons: failed launch due to capacity, quota or launch-template settings differs from a running instance stuck in Pending or failing health. Then I would compare the template version, hook state, startup logs and target health. For a common bootstrap regression I would stop the failing promotion and restore the known-good template rather than repeatedly launch identical broken servers.

**Result to verify**

Activity reaches successful launch, ready targets increase and new instances follow normal lifecycle timing.

**Rollback boundary**

Use approved deployment rollback and preserve working capacity; do not disable health replacement globally just to hide the issue.

**Follow-up — How would you distinguish capacity error from application startup error?**

Scaling activity shows launch failures before instances run; target and app evidence applies after launch.

**Prevent recurrence**

Immutable tested images, bootstrap tests, quota visibility and alarms on prolonged Pending or launch failures.

[Commands and interpretation](../cheatsheets/aws-load-balancing.md#case-lb410)

*References:* P0 · Original scenario · [ts as instancelaunchfailure](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ts-as-instancelaunchfailure.html) · [ts as healthchecks](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ts-as-healthchecks.html) · [launch templates](https://docs.aws.amazon.com/autoscaling/ec2/userguide/launch-templates.html) · [lifecycle hooks](https://docs.aws.amazon.com/autoscaling/ec2/userguide/lifecycle-hooks.html) · [describe scaling activities](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-scaling-activities.html) · [describe auto scaling groups](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-auto-scaling-groups.html) · [describe lifecycle hooks](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-lifecycle-hooks.html)

<a name="lb413"></a>
### 17. Scale-in interrupts long-running user requests. How do you handle it?

**Situation and task**

Requests or persistent connections break when the group scales in or deploys a replacement.

**Action**

I would correlate interrupted requests with deregistration, lifecycle events and application shutdown logs. I would confirm the target draining interval and termination behavior, then design a graceful shutdown that stops accepting new work and completes safe in-flight requests within the approved window. For work that cannot complete, use retries or durable checkpoints. I would retain enough capacity during mitigation instead of disabling all scale-in.

**Result to verify**

New traffic avoids the draining target, completion and retry behavior meet requirements, and scale-in finishes cleanly.

**Rollback boundary**

Revert a shortened drain setting or faulty termination hook, ensure healthy capacity before continuing.

**Follow-up — Does extending deregistration delay guarantee every connection survives?**

No; application shutdown, backend timeouts and connection duration still matter.

**Prevent recurrence**

Test long requests, idempotency and interruption handling before production rollout.

[Commands and interpretation](../cheatsheets/aws-load-balancing.md#case-lb413)

*References:* P0 · Original scenario · [edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html) · [edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/edit-target-group-attributes.html) · [lifecycle hooks](https://docs.aws.amazon.com/autoscaling/ec2/userguide/lifecycle-hooks.html) · [ec2 auto scaling lifecycle](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-lifecycle.html) · [ec2 auto scaling termination policies](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-termination-policies.html) · [describe target group attributes](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-group-attributes.html) · [describe scaling activities](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-scaling-activities.html) · [describe lifecycle hooks](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-lifecycle-hooks.html)

<a name="lb414"></a>
### 18. A rolling instance refresh stops halfway. How do you recover without losing healthy capacity?

**Situation and task**

The deployment is partially replaced, and refresh progress stalls or fails.

**Action**

I would read the refresh status and reason, check healthy capacity, pending instances and target health, and confirm the old and new template versions. I would stop further rollout if customer impact is growing. If supported and appropriate, I would use the documented rollback to a known-good version, considering persistent-state compatibility; otherwise follow the approved manual recovery plan. I would verify both capacity and application versions before restarting.

**Result to verify**

Refresh or rollback reaches intended terminal state; fleet configuration and real request success agree.

**Rollback boundary**

Maintain the verified old pool where possible; don't delete it while rollback is still required.

**Follow-up — Does canceling a refresh roll back already replaced instances?**

No; cancellation stops the process. Rollback is a separate operation.

**Prevent recurrence**

Pin template versions, test rollback eligibility, add checkpoints and alarm gates.

[Commands and interpretation](../cheatsheets/aws-load-balancing.md#case-lb414)

*References:* P0 · Original scenario · [asg instance refresh](https://docs.aws.amazon.com/autoscaling/ec2/userguide/asg-instance-refresh.html) · [instance refresh rollback](https://docs.aws.amazon.com/autoscaling/ec2/userguide/instance-refresh-rollback.html) · [launch templates](https://docs.aws.amazon.com/autoscaling/ec2/userguide/launch-templates.html) · [describe instance refreshes](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-instance-refreshes.html) · [describe auto scaling groups](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-auto-scaling-groups.html) · [describe target health](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html)

**Tricky questions**

<a name="lb503"></a>
### 19. If an ALB target group has weight zero, can it still affect health monitoring?

**Interview answer**

Weight zero means the routing weight excludes that group from the weighted forwarding share, subject to applicable stickiness behavior. It does not mean the registered targets disappear or that all monitoring stops. I would still inspect target health and associated costs, and test how existing sticky sessions behave before using weight changes as a rollback mechanism.

**Follow-up — Should I delete the old pool immediately after lowering its weight?**

No; retain known-good rollback capacity for an agreed window.

*References:* P1 · Documentation-based · [rule action types](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/rule-action-types.html) · [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)

<a name="lb507"></a>
### 20. If you choose two target groups and one is unhealthy, will ALB shift its weight to the other?

**Interview answer**

No. Weighted forwarding does not automatically reallocate the weight of an empty or unhealthy target group to a different healthy group. That is why a canary rollout must monitor real request success and have an explicit rollback. I would update the forwarding action to restore a known-good pool using the approved deployment process rather than assume the health checks will do cross-group failover.

**Follow-up — Does health within one group still matter?**

Yes; it controls target selection subject to documented fail-open conditions.

*References:* P1 · Documentation-based · [rule action types](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/rule-action-types.html) · [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)

<a name="lb509"></a>
### 21. Does changing the ASG launch template to $Latest safely update old instances?

**Interview answer**

No. Existing instances are not replaced just because a template selector changes. A moving alias also makes deployments and rollback less predictable, and instance refresh rollback has documented limitations when aliases are used. I would pin a numeric version for the desired configuration and control replacement with a refresh or deployment pipeline.

**Follow-up — What should rollback reference?**

An identified known-good immutable configuration and compatible application/data version.

*References:* P1 · Documentation-based · [launch templates](https://docs.aws.amazon.com/autoscaling/ec2/userguide/launch-templates.html) · [asg instance refresh](https://docs.aws.amazon.com/autoscaling/ec2/userguide/asg-instance-refresh.html) · [instance refresh rollback](https://docs.aws.amazon.com/autoscaling/ec2/userguide/instance-refresh-rollback.html)

<a name="lb510"></a>
### 22. If a scale-in protection flag is enabled, can an instance never be terminated?

**Interview answer**

No. Scale-in protection is for ASG scale-in selection, not a universal instance protection mechanism. It does not protect from all health-related replacements, Spot interruptions or manual termination. I would protect the workload data and design graceful shutdown and replacement regardless of the flag.

**Follow-up — Is EC2 termination protection the same as ASG scale-in protection?**

No; they address different operations and neither guarantees an ASG instance lives forever.

*References:* P1 · Documentation-based · [ec2 auto scaling instance protection](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-instance-protection.html) · [health checks overview](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-checks-overview.html) · [ec2 auto scaling termination policies](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-termination-policies.html)

<a name="lb511"></a>
### 23. Does a huge health check grace period solve a failing rollout?

**Interview answer**

No. A grace period delays some replacement decisions; it does not repair the service or make ALB route to a healthy application. A very large value may leave unusable capacity in the fleet longer. I would compare bootstrap timing against actual errors and correct the template or readiness contract before adjusting the measured grace period.

**Follow-up — Can an EC2 instance stopped during grace still be replaced?**

Yes; documented checks for instances no longer running can trigger replacement even during grace.

*References:* P1 · Documentation-based · [health check grace period](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-check-grace-period.html) · [ts as healthchecks](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ts-as-healthchecks.html) · [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)

<a name="topic-3"></a>
## 3. Demand, scaling and cost

**Scenarios**

<a name="lb411"></a>
### 24. Traffic doubles but no new EC2 instances launch. What would you check?

**Situation and task**

Request load and latency rise while the ASG count stays unchanged.

**Action**

I would compare desired and max capacity, active scaling policy, metric data and alarm state. I would verify the metric reflects demand per unit of capacity, check whether new instances are warming up and inspect scaling activities. If the group reached its approved ceiling, I would request or use the authorized capacity adjustment after checking dependency limits. If the metric is missing or unsuitable, I would restore reliable measurement first.

**Result to verify**

Desired and ready capacity track demand, service latency improves and no unstable scaling appears.

**Rollback boundary**

Undo emergency limits or policy changes when stable and validate their impact before making permanent.

**Follow-up — If the alarm is ALARM, must desired capacity increase?**

Not necessarily: maximum bounds, policy interactions or scaling conditions may prevent another increase.

**Prevent recurrence**

Use load testing, metric validity alarms and capacity ceiling alerts.

[Commands and interpretation](../cheatsheets/aws-load-balancing.md#case-lb411)

*References:* P0 · Original scenario · [as scaling target tracking](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-target-tracking.html) · [as scale based on demand](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scale-based-on-demand.html) · [ec2 auto scaling default instance warmup](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-default-instance-warmup.html) · [ec2 auto scaling metrics](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-metrics.html) · [describe auto scaling groups](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-auto-scaling-groups.html) · [describe policies](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-policies.html) · [describe alarms](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/describe-alarms.html)

<a name="lb412"></a>
### 25. The ASG scales out then immediately scales in repeatedly. How do you stop the oscillation?

**Situation and task**

Capacity and cost oscillate during otherwise ordinary traffic.

**Action**

I would inspect the scaling activity timeline, policy conflicts, metric resolution and the time required for new instances to settle. I would check if the metric scales with instance count and whether readiness and warmup measurements are realistic. Then I would tune the approved scaling configuration, such as using appropriate target tracking behavior or consolidation of competing policies, while retaining enough safe minimum capacity.

**Result to verify**

Fewer repetitive events, appropriate capacity under sustained load and stable latency and error levels.

**Rollback boundary**

Revert changes if latency or healthy counts degrade. Do not arbitrarily suspend all scaling under live demand.

**Follow-up — Is warmup the same as health check grace?**

No. Warmup relates to scaling metrics; grace relates to replacement health evaluation.

**Prevent recurrence**

Staging demand replay, metric validation, measured warmup and alarms for scaling anomalies.

[Commands and interpretation](../cheatsheets/aws-load-balancing.md#case-lb412)

*References:* P0 · Original scenario · [as scaling target tracking](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-target-tracking.html) · [ec2 auto scaling default instance warmup](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-default-instance-warmup.html) · [as scaling simple step](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-simple-step.html) · [health check grace period](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-check-grace-period.html) · [describe auto scaling groups](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-auto-scaling-groups.html) · [describe policies](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-policies.html) · [describe scaling activities](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-scaling-activities.html)

<a name="lb415"></a>
### 26. The scaling bill jumps while traffic remains unchanged. How do you investigate?

**Situation and task**

Cloud spend rises; request count does not appear to increase.

**Action**

I would separate load balancer usage dimensions from compute, storage and data-transfer cost. I would compare the fleet size over time with desired capacity, activity causes, policy changes, replacement churn and any new warm-pool or instance configuration. Then I would verify rightsizing and scaling metrics and propose an approved correction with minimum resilience preserved. I would not terminate capacity blindly based on a daily cost chart.

**Result to verify**

Capacity and request SLOs remain healthy; subsequent billing and usage trend toward expected values.

**Rollback boundary**

Restore expected capacity/policy configuration if evidence supports the change; preserve baseline and recover if SLOs degrade.

**Follow-up — Does fewer load balancers automatically mean lower total system cost?**

No; traffic dimensions, shared architecture and reliability constraints matter.

**Prevent recurrence**

Daily cost anomaly alerts, tag ownership, metric-based scaling and regular cost reviews.

[Commands and interpretation](../cheatsheets/aws-load-balancing.md#case-lb415)

*References:* P0 · Original scenario · [pricing](https://aws.amazon.com/elasticloadbalancing/pricing/) · [ec2 auto scaling metrics](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-metrics.html) · [ec2 auto scaling mixed instances groups](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-mixed-instances-groups.html) · [describe scaling activities](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-scaling-activities.html) · [describe auto scaling groups](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-auto-scaling-groups.html) · [describe policies](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-policies.html)

**Tricky questions**

<a name="lb508"></a>
### 27. Can desired capacity be less than the minimum after a policy requests scale-in?

**Interview answer**

A normal scaling policy respects the minimum and maximum capacity bounds. Desired capacity is not a promise that the actual number of healthy ready targets matches immediately; launches may be pending or fail. During operational troubleshooting I separate configured capacity, actual lifecycle state and load balancer health. That makes it clear whether we have a scaling issue or an application readiness issue.

**Follow-up — What if the minimum itself is lowered?**

That changes the allowed capacity range and requires operational review.

*References:* P1 · Documentation-based · [auto scaling groups](https://docs.aws.amazon.com/autoscaling/ec2/userguide/auto-scaling-groups.html) · [as scale based on demand](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scale-based-on-demand.html)

<a name="lb512"></a>
### 28. Can you view application memory usage using ASG default metrics?

**Interview answer**

No. Standard ASG group metrics report things such as desired and in-service capacity, not per-instance application memory utilization. EC2's ordinary built-in metrics also do not provide guest memory. I would publish guest memory through a supported monitoring agent or application telemetry and choose a meaningful aggregated metric if using it for scaling.

**Follow-up — Does CPU utilization always correlate with demand?**

No; I/O-bound or blocked workloads may show a different bottleneck.

*References:* P1 · Documentation-based · [ec2 auto scaling metrics](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-metrics.html) · [as scaling target tracking](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-target-tracking.html)

<a name="lb514"></a>
### 29. Does more ASG capacity always fix slow application requests?

**Interview answer**

No. Scaling out helps if the worker fleet is the limiting factor and the application can share demand. If the shared database, dependency, locking or network is saturated, adding workers might increase contention. I would trace latency, inspect saturation and compare per-target work before deciding scaling is the right mitigation.

**Follow-up — What if latency falls and per-target saturation falls after added capacity?**

That supports the hypothesis that worker capacity was a limiting factor, but confirm sustained success.

*References:* P1 · Documentation-based · [as scaling target tracking](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-target-tracking.html) · [as scale based on demand](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scale-based-on-demand.html) · [load balancer cloudwatch metrics](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-cloudwatch-metrics.html)

## Labs

The runnable offline fixture requires Python 3 only. Run from the repository root:

```bash
python3 tools/check_load_balancing_fixtures.py
```

 No AWS API calls, credentials or cloud resources are necessary.

### Lab 1 · Read target evidence correctly

Given a target state, reason and ELB versus application error counts, identify the first useful evidence to collect. Cases include unused targets, a response code mismatch, a timeout, load balancer-only errors and backend-only errors. Explain why each observation is not proof of its root cause.

**Hints and check**

Run `python3 tools/check_load_balancing_fixtures.py` from the repository root. The first fixture checks six next-step choices. Use the target health and ALB troubleshooting references for additional hypotheses.



### Lab 2 · Diagnose missing scale-out

Compare four synthetic observations: a failed launch activity, instances still pending, desired at maximum and a group below its maximum with no pending launches. Decide the next evidence to collect and explain why increasing capacity immediately may not help.

**Hints and check**

The second fixture checks four evidence branches. Use actual lifecycle and scaling activity output in an authorized test environment to validate your own reasoning; the fixture is not a live AWS simulator.



### Lab 3 · Progressive rollout gate

Define minimum healthy capacity and maximum tolerated error rate for a fictional deployment. A release also requires persistent data compatibility and a retained healthy rollback pool. Compare one passing version with four failing cases. State what you would do if the gate fails.

**Hints and check**

The third fixture checks five cases. Success means all conditions pass; no assumption about AWS automatic rollback or routing behavior is built into the exercise.



### Optional practical rehearsal (not executed)

In a separately authorized disposable AWS environment with budget limits, demonstrate two private EC2 target instances behind an ALB, path-specific routing, meaningful health checks and an ASG. Replace one instance with a bad readiness endpoint only in the lab; confirm reason codes, recover using a known-good pinned template and validate real request traffic. Clean up only the resources explicitly created for the lab after verifying isolation and ownership. Provisioning can incur load balancer, EC2, EBS, IPv4 and data-transfer charges. No live test was performed for this guide.

[Home](../README.md) · [Concepts](aws-load-balancing.md) · [Scenarios and tricky](aws-load-balancing-scenarios-and-tricky.md) · [Debug](../cheatsheets/aws-load-balancing.md)
