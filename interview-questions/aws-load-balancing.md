# AWS load balancing and Auto Scaling · 32 interview questions

<!-- expanded-subject: aws-load-balancing -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/aws-load-balancing.md) · [Scenarios and tricky](aws-load-balancing-scenarios-and-tricky.md)

Read from traffic entry to backend health, then from desired capacity to real service readiness. Use these examples to explain a hypothetical approach, not to claim a production incident you did not personally handle.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](aws-load-balancing-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/aws-load-balancing.md).
- [1. Load balancer foundations and EC2 fleet design](#topic-1) · 9 questions · [Basic](#lb101) / [Intermediate](#lb203)
- [2. Listeners, routing and traffic security](#topic-2) · 7 questions · [Intermediate](#lb202) / [Advanced](#lb302)
- [3. Target health, draining and monitoring](#topic-3) · 8 questions · [Intermediate](#lb201) / [Advanced](#lb301)
- [4. Scaling strategies, lifecycle and cost](#topic-4) · 8 questions · [Intermediate](#lb212) / [Advanced](#lb303)

<a name="topic-1"></a>
## 1. Load balancer foundations and EC2 fleet design

**Basic**

<a name="basic"></a>
<a name="lb101"></a>
### 1. How do a load balancer and Auto Scaling work together?

**Interview answer**

The load balancer distributes requests across registered healthy targets, while an Auto Scaling group manages the number of EC2 instances and replaces unhealthy ones. They solve different problems but work together. For a web API I would attach an ASG to the ALB target group, configure a meaningful health check and scale on a useful demand metric. The new instances become targets as they come up, rather than requiring someone to update server addresses manually.

**Follow-up — Does ALB automatically add capacity?**

It scales its own managed infrastructure; compute fleet capacity is a separate decision controlled by the ASG.

*References:* P0 · Original on a reported topic · [what is load balancing](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/what-is-load-balancing.html) · [what is amazon ec2 auto scaling](https://docs.aws.amazon.com/autoscaling/ec2/userguide/what-is-amazon-ec2-auto-scaling.html) · [getting started elastic load balancing](https://docs.aws.amazon.com/autoscaling/ec2/userguide/getting-started-elastic-load-balancing.html) · [E71](../research/INTERVIEW-EXPERIENCES.md#e71)

<a name="lb102"></a>
### 2. When would you choose ALB, NLB, Gateway Load Balancer or Classic Load Balancer?

**Interview answer**

I choose by how traffic needs to be handled. ALB is a Layer 7 HTTP and HTTPS load balancer, so it can route based on hostname and path. NLB works with transport-level traffic such as TCP and UDP and offers stable zonal addresses. Gateway Load Balancer is for transparent insertion and scaling of compatible network appliances. Classic is the older option; for new applications I would generally choose ALB or NLB based on the protocol.

**Follow-up — Which is preferable for a REST API with many routes?**

ALB; it understands HTTP routing and can use different target groups.

*References:* P0 · Original on a reported topic · [introduction](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html) · [introduction](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/introduction.html) · [introduction](https://docs.aws.amazon.com/elasticloadbalancing/latest/gateway/introduction.html) · [introduction](https://docs.aws.amazon.com/elasticloadbalancing/latest/classic/introduction.html) · [E71](../research/INTERVIEW-EXPERIENCES.md#e71)

<a name="lb103"></a>
### 3. What is a listener, rule, target group and target?

**Interview answer**

A listener accepts traffic on a protocol and port, like HTTPS 443. It evaluates rules and sends matching requests to a target group. A target group defines the backend protocol, port, health contract and registered addresses. The target is the individual destination, such as an EC2 instance on port 8080. For example the same listener could route /api to an API group and /admin to a different group, without exposing either backend port publicly.

**Follow-up — Does creating a target group alone receive requests?**

No; it must be associated with a forwarding action and contain usable targets.

*References:* P0 · Documentation-based · [load balancer listeners](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-listeners.html) · [listener rules](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/listener-rules.html) · [load balancer target groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-target-groups.html)

<a name="lb104"></a>
### 4. What is the difference between internet-facing and internal load balancers?

**Interview answer**

Internet-facing load balancer nodes have publicly reachable addresses, subject to applicable connection controls. Internal load balancer nodes use private addresses. Targets behind either type can use private addresses, so a public application can have private backend servers. I would expose only the entry point, permit the required connections and keep internal services behind an internal load balancer if public access is unnecessary.

**Follow-up — Does an internet-facing ALB require public EC2 addresses?**

No; it forwards to targets over their private addresses.

*References:* P0 · Documentation-based · [how elastic load balancing works](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html) · [application load balancers](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/application-load-balancers.html)

<a name="lb105"></a>
### 5. How does an Auto Scaling group maintain capacity?

**Interview answer**

An Auto Scaling group has minimum, desired and maximum capacity. Desired is the group's current target; minimum and maximum constrain scaling. It launches or replaces instances according to its configuration and termination rules. For example I might keep a minimum of two, desired four and maximum eight during peak hours. If an instance fails health, the group attempts to replace it, but actual capacity can temporarily differ from desired because launches take time or fail.

**Follow-up — What happens when desired equals maximum?**

The group generally cannot scale out further through ordinary scaling policies without changing the configured limit.

*References:* P0 · Documentation-based · [auto scaling groups](https://docs.aws.amazon.com/autoscaling/ec2/userguide/auto-scaling-groups.html) · [ec2 auto scaling lifecycle](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-lifecycle.html)

<a name="lb106"></a>
### 6. What is a launch template and why version it?

**Interview answer**

A launch template describes how to create instances: AMI, instance type or overrides, security groups, instance profile, volumes and bootstrap settings. Versions give us repeatable deployments. I would build an approved image, create a new template version and explicitly pin it before a controlled refresh. That makes it possible to identify which configuration produced an unhealthy instance and return to the previous known-good version instead of guessing what changed.

**Follow-up — Does editing a template change every current instance?**

No; it affects subsequent launches when selected. Existing instances need replacement or another controlled update.

*References:* P0 · Documentation-based · [launch templates](https://docs.aws.amazon.com/autoscaling/ec2/userguide/launch-templates.html) · [asg instance refresh](https://docs.aws.amazon.com/autoscaling/ec2/userguide/asg-instance-refresh.html)

<a name="lb107"></a>
### 7. What is horizontal scaling versus vertical scaling?

**Interview answer**

Horizontal scaling changes the number of workers, while vertical scaling changes the size of an individual worker. An Auto Scaling group mainly adds or removes EC2 capacity horizontally. A stateless web application can use both, but I would first measure whether request throughput improves with additional replicas or whether a single worker lacks memory. Scaling out does not fix a saturated shared database or code that serializes everything.

**Follow-up — When is vertical scaling reasonable?**

For per-instance resource exhaustion or a workload that cannot parallelize, after measuring constraints.

*References:* P0 · Original on a reported topic · [what is amazon ec2 auto scaling](https://docs.aws.amazon.com/autoscaling/ec2/userguide/what-is-amazon-ec2-auto-scaling.html) · [auto scaling groups](https://docs.aws.amazon.com/autoscaling/ec2/userguide/auto-scaling-groups.html) · [as scale based on demand](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scale-based-on-demand.html) · [E72](../research/INTERVIEW-EXPERIENCES.md#e72)

**Intermediate**

<a name="lb203"></a>
### 8. How do ALB and NLB target types differ?

**Interview answer**

ALB can register EC2 instances, IP addresses or Lambda functions depending on the target type. NLB groups support instance, IP and ALB targets, with protocol restrictions for each. I would choose instance targets for simple EC2 fleets or IP targets when workload addresses are managed separately. An NLB in front of ALB can combine stable IP entry with Layer 7 routing, but adds cost and health complexity.

**Follow-up — Can the target type be changed in place?**

No; create a compatible replacement target group and migrate traffic safely.

*References:* P1 · Documentation-based · [load balancer target groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-target-groups.html) · [load balancer target groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/load-balancer-target-groups.html)

<a name="lb216"></a>
### 9. How do you survive an Availability Zone failure?

**Interview answer**

I would enable more than one zone on the load balancer and configure the Auto Scaling group across corresponding subnets. I would ensure the remaining zones can handle the workload, including network and instance capacity, and avoid depending on a single-zone stateful component. Health checks and scaling help replace failed compute, but the design needs enough headroom and resilient dependencies. I would test failover and observe actual error rates.

**Follow-up — Does multi-AZ in one Region cover a complete regional outage?**

No; a separate multi-Region recovery design is needed.

*References:* P1 · Original on a reported topic · [disaster recovery resiliency](https://docs.aws.amazon.com/autoscaling/ec2/userguide/disaster-recovery-resiliency.html) · [how elastic load balancing works](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html) · [health checks overview](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-checks-overview.html) · [auto scaling groups](https://docs.aws.amazon.com/autoscaling/ec2/userguide/auto-scaling-groups.html) · [E74](../research/INTERVIEW-EXPERIENCES.md#e74)

<a name="topic-2"></a>
## 2. Listeners, routing and traffic security

**Intermediate**

<a name="lb202"></a>
### 10. How are ALB listener rules evaluated?

**Interview answer**

ALB evaluates non-default rules by ascending priority number and applies the first matching rule, otherwise the default action. I would put precise host and path conditions ahead of broader catch-all patterns and test real request URLs, including expected Host headers. A rule can forward, redirect or return a fixed response, subject to its allowed actions. Rules are not a chain that sends one request through several target groups.

**Follow-up — Why does /api/users go to the wrong app when a broad /* rule matches first?**

A higher-priority matching rule wins; correct the ordering and test the default behavior.

*References:* P1 · Documentation-based · [listener rules](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/listener-rules.html) · [rule action types](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/rule-action-types.html)

<a name="lb204"></a>
### 11. How would you design an HTTPS listener and backend connection?

**Interview answer**

I would attach a valid certificate, usually from ACM, to an HTTPS listener and select a suitable TLS security policy. The listener terminates client TLS; forwarding to HTTP makes the backend hop plaintext, while forwarding to HTTPS establishes another encrypted connection. I would explicitly consider whether backend authentication is required, since ALB does not validate certificates presented by HTTPS targets. I would also verify renewal, hostname and application behavior after changes.

**Follow-up — Does HTTPS at the ALB mean end-to-end encrypted traffic?**

Only if backend traffic also uses encrypted protocols; certificate verification requirements need their own design.

*References:* P1 · Original on a reported topic · [create https listener](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/create-https-listener.html) · [https listener certificates](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/https-listener-certificates.html) · [load balancer listeners](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-listeners.html) · [load balancer target groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-target-groups.html) · [E73](../research/INTERVIEW-EXPERIENCES.md#e73)

<a name="lb205"></a>
### 12. Why use TLS passthrough with NLB rather than terminating TLS?

**Interview answer**

With an NLB TCP listener, the encrypted TLS bytes can reach the backend and the backend handles the handshake. An NLB TLS listener instead terminates TLS at the load balancer and can use a separate supported backend protocol. I would choose passthrough when the backend must own the client TLS session, and termination when centralized certificate management fits the protocol and security requirements. The two designs have different visibility and certificate responsibilities.

**Follow-up — Does a TCP listener select an HTTP /api path?**

No; NLB does not inspect HTTP paths for routing.

*References:* P1 · Documentation-based · [load balancer listeners](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/load-balancer-listeners.html) · [load balancer target groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/load-balancer-target-groups.html)

<a name="lb206"></a>
### 13. What is cross-zone load balancing and why does it matter?

**Interview answer**

Cross-zone load balancing lets a load balancer node route to targets in other enabled Availability Zones, rather than only its own zone. For ALB it is always enabled at load balancer level, though target groups can override it. For NLB it is disabled by default at load balancer level. I would examine traffic and target count per zone before choosing settings; otherwise a zone with two targets may receive disproportionate work compared with one containing eight.

**Follow-up — Does cross-zone mean cross-Region?**

No; it applies across enabled zones of the load balancer.

*References:* P1 · Documentation-based · [how elastic load balancing works](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html) · [edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html) · [edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/edit-target-group-attributes.html)

<a name="lb208"></a>
### 14. How do stickiness and request routing algorithms affect scaling?

**Interview answer**

ALB normally routes according to the target-group algorithm, but stickiness can keep a client associated with a particular target using cookies. That may help a legacy session-based system, yet it makes uneven load and replacement more visible from the client perspective. I would prefer external session storage and stateless workers. If stickiness is necessary, check compatibility with the algorithm and test session behavior during scale-in.

**Follow-up — Does stickiness guarantee a user always reaches the same server?**

No; target removal, failures or expiration can send the user elsewhere.

*References:* P1 · Documentation-based · [edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html) · [edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/edit-target-group-attributes.html)

<a name="lb209"></a>
### 15. How should targets allow connections only from the load balancer?

**Interview answer**

For an ALB, I would allow relevant incoming listener traffic in the ALB security group and allow the application and health-check ports on targets from the ALB security group, not everyone. For NLB, the configuration depends on whether security groups were associated at creation and target settings; I would follow its documented controls. I would test the approved network paths and keep authentication at the application too. Network reachability alone is not authorization.

**Follow-up — Does every load balancer use the same SG behavior?**

No; NLB and ALB differ, and GWLB has different service-specific design.

*References:* P1 · Documentation-based · [load balancer update security groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-update-security-groups.html) · [load balancer security groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/load-balancer-security-groups.html) · [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)

**Advanced**

<a name="lb302"></a>
### 16. How would you do a progressive rollout using two target groups?

**Interview answer**

I would provision a known-good blue pool and a separate green pool running the new version, verify the green health checks and synthetic requests, then gradually change the ALB forwarding weights while measuring errors and latency. I would keep blue capacity available for fast rollback and check session compatibility and database changes first. Weighted routing is not automatic error-based failover: if green becomes unhealthy, I must explicitly restore the safe route.

**Follow-up — Does weighted routing guarantee exact traffic percentages over a handful of requests?**

No; evaluate over sufficient traffic and consider stickiness and connection behavior.

*References:* P1 · Documentation-based · [rule action types](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/rule-action-types.html) · [edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html) · [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [instance refresh rollback](https://docs.aws.amazon.com/autoscaling/ec2/userguide/instance-refresh-rollback.html)

<a name="topic-3"></a>
## 3. Target health, draining and monitoring

**Intermediate**

<a name="intermediate"></a>
<a name="lb201"></a>
### 17. Why might a running instance be unhealthy?

**Interview answer**

Running means the EC2 lifecycle state is active, not that the application can serve traffic. The load balancer tests a configured protocol, port, path, timeout and acceptable response. A process may have crashed, bound to the wrong address, returned a nonmatching code or been blocked by network rules. I would read the target reason, test the exact health contract from an approved source and compare with application logs before changing thresholds.

**Follow-up — Does a passing EC2 status check prove the API is ready?**

No; infrastructure and application checks answer different questions.

*References:* P1 · Documentation-based · [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [health checks overview](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-checks-overview.html)

<a name="lb207"></a>
### 18. What is deregistration delay or connection draining?

**Interview answer**

When a target is removed from service, the load balancer stops assigning new traffic as appropriate while allowing existing work to finish during the draining interval. I would keep the application running until requests complete, use graceful shutdown and align the delay with real request or connection duration. It is especially important during scale-in and deployments; terminating a server immediately after deregistration can interrupt users.

**Follow-up — Does waiting for draining guarantee all long requests finish?**

No; requests or connections beyond the configured window can be interrupted; timeouts and graceful application behavior matter.

*References:* P1 · Documentation-based · [edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html) · [edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/edit-target-group-attributes.html)

<a name="lb210"></a>
### 19. What is the difference between ALB health checks and ASG health checks?

**Interview answer**

ELB health controls routing based on whether a target satisfies its check. The Auto Scaling group decides whether an instance should stay in the fleet. By default it uses EC2 health checks; ELB health can be enabled as an additional replacement signal. I would choose an application health check carefully so that a shared downstream outage does not cause every instance to be replaced unnecessarily, even though replacing individual broken instances is useful.

**Follow-up — If ELB rejects a target and ASG remains healthy, what might explain it?**

ELB health is not enabled for replacement, or the instance is still in the grace period.

*References:* P1 · Documentation-based · [health checks overview](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-checks-overview.html) · [getting started elastic load balancing](https://docs.aws.amazon.com/autoscaling/ec2/userguide/getting-started-elastic-load-balancing.html) · [health check grace period](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-check-grace-period.html)

<a name="lb211"></a>
### 20. How do health check grace period, instance warmup and cooldown differ?

**Interview answer**

The health check grace period gives instances time to initialize before additional health failures cause replacement; it does not delay routing checks. Instance warmup prevents scaling decisions from overreacting to new instances before their metrics stabilize. Cooldown is mainly relevant to simple scaling. I would measure boot and readiness separately from time to stable workload, set appropriate values and avoid using huge timers to hide an unhealthy release.

**Follow-up — Does increasing grace make an unready instance receive ALB traffic?**

No; ALB independently applies target health checks.

*References:* P1 · Documentation-based · [health check grace period](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-check-grace-period.html) · [ec2 auto scaling default instance warmup](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-default-instance-warmup.html) · [as scaling simple step](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-simple-step.html)

<a name="lb217"></a>
### 21. How do ALB and Auto Scaling observability complement each other?

**Interview answer**

For an ALB I look at target health, latency, request volume and load balancer versus target error counts. Access logs can show response codes and processing times for investigation. For the ASG I compare desired, pending and in-service capacity and inspect scaling activity reasons. Together those distinguish demand, application failure and launch problems, so I would dashboard them and alert on real user symptoms as well as capacity shortages.

**Follow-up — Is UnHealthyHostCount alone sufficient?**

No; also look at HealthyHostCount, request success, latency and group capacity.

*References:* P1 · Documentation-based · [load balancer cloudwatch metrics](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-cloudwatch-metrics.html) · [load balancer access logs](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-access-logs.html) · [ec2 auto scaling metrics](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-metrics.html) · [describe scaling activities](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-scaling-activities.html)

**Advanced**

<a name="advanced"></a>
<a name="lb301"></a>
### 22. Why might replacement repeat endlessly?

**Interview answer**

If new instances repeat the same broken bootstrap, configuration or dependency failure, replacing them will not help. The ASG may also judge them unhealthy too early if the grace period is too short. I would inspect scaling activities, instance startup evidence, target reason codes and the exact template version. I would stop or roll back the faulty change through an approved recovery plan and preserve healthy capacity instead of simply increasing desired count.

**Follow-up — What indicates a systemic defect rather than one bad instance?**

Repeated failures with the same template, timing and error across multiple new instances.

*References:* P1 · Documentation-based · [health checks overview](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-checks-overview.html) · [health check grace period](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-check-grace-period.html) · [ts as instancelaunchfailure](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ts-as-instancelaunchfailure.html) · [ts as healthchecks](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ts-as-healthchecks.html)

<a name="lb307"></a>
### 23. How would you avoid using health checks as the only security or isolation control?

**Interview answer**

I would design health as a routing signal, not an access-control decision. A load balancer may fail open under documented conditions when there are no healthy targets, and health endpoints often test only a small part of the application. For actual isolation I would use authorized routing or security configuration and verify requests externally. I would not assume returning a bad readiness code makes a vulnerable application unreachable.

**Follow-up — What would you do to quarantine a specific unsafe target?**

Use approved explicit isolation or deregistration and verify routing, rather than just forcing its health to fail.

*References:* P1 · Documentation-based · [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html) · [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/target-group-health-checks.html) · [load balancer update security groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-update-security-groups.html)

<a name="lb308"></a>
### 24. How do you choose health check thresholds without causing flapping?

**Interview answer**

I choose a lightweight, meaningful readiness endpoint and measure actual response time under normal and peak load. The interval, timeout and success or failure thresholds trade detection speed against noise. If checks are too aggressive, temporary pauses can remove good targets; if too slow, real failures affect users longer. I would correlate health state with logs and customer errors, then tune from measurements instead of merely increasing timeouts.

**Follow-up — Should every optional dependency determine target health?**

No; choose dependencies reflecting ability to serve the traffic and avoid fleet-wide cascading failures.

*References:* P1 · Documentation-based · [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/target-group-health-checks.html) · [edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html)

<a name="topic-4"></a>
## 4. Scaling strategies, lifecycle and cost

**Intermediate**

<a name="lb212"></a>
### 25. When do you choose target tracking, step, simple, scheduled or predictive scaling?

**Interview answer**

Target tracking maintains a metric around a chosen value, for example average CPU or requests per target. Step scaling has explicit changes for different alarm-breach sizes; simple scaling uses one adjustment and cooldown. Scheduled scaling changes capacity for known times, while predictive scaling forecasts recurring demand. For a typical API I would start with target tracking and set a sensible minimum. If a sale starts at a known time, I would pre-scale as well.

**Follow-up — Can predictive scaling replace reactive scaling for surprise demand?**

No; unexpected spikes require reactive capacity and appropriate headroom.

*References:* P1 · Original on a reported topic · [as scaling target tracking](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-target-tracking.html) · [as scaling simple step](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-simple-step.html) · [ec2 auto scaling scheduled scaling](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-scheduled-scaling.html) · [ec2 auto scaling predictive scaling](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-predictive-scaling.html) · [E72](../research/INTERVIEW-EXPERIENCES.md#e72)

<a name="lb213"></a>
### 26. What makes a good target-tracking metric?

**Interview answer**

A good target-tracking metric changes sensibly with fleet size under stable total demand. Request count per target can be useful for a request-driven service; average CPU works when CPU reflects real work. Raw total requests normally do not fall when capacity increases, so they can drive endless scale-out. I would load-test the service and check that scaling lowers the chosen per-capacity metric while improving latency.

**Follow-up — Can target tracking use average memory?**

A properly published custom metric can be considered if it behaves proportionally with capacity and represents the bottleneck.

*References:* P1 · Documentation-based · [as scaling target tracking](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-target-tracking.html) · [as scale based on demand](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scale-based-on-demand.html) · [ec2 auto scaling metrics](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-metrics.html)

<a name="lb214"></a>
### 27. How do lifecycle hooks help launch and termination?

**Interview answer**

A lifecycle hook places an instance in a wait state at a supported launch or termination transition. On launch I can perform custom setup or checks before letting it proceed; on termination I can drain work or save required logs. A handler must be idempotent, send heartbeats when appropriate and complete the action within limits. I would alert on stuck hooks rather than let all launches or terminations wait silently.

**Follow-up — Is a hook permanent?**

No. It times out and applies its configured default result if not completed.

*References:* P1 · Documentation-based · [lifecycle hooks](https://docs.aws.amazon.com/autoscaling/ec2/userguide/lifecycle-hooks.html) · [ec2 auto scaling lifecycle](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-lifecycle.html)

<a name="lb215"></a>
### 28. What is an instance refresh?

**Interview answer**

An instance refresh replaces qualifying existing instances with new ones using a chosen configuration. I would pin the launch template version, configure healthy-capacity percentages and warmup, use checkpoints or alarms when appropriate and track the refresh status. This avoids manually replacing every server, but it still changes production capacity. I would keep a known-good rollback path and validate the application before declaring the deployment successful.

**Follow-up — Does changing the template alone launch a refresh?**

No; explicitly initiate it or use an authorized deployment mechanism.

*References:* P1 · Documentation-based · [asg instance refresh](https://docs.aws.amazon.com/autoscaling/ec2/userguide/asg-instance-refresh.html) · [launch templates](https://docs.aws.amazon.com/autoscaling/ec2/userguide/launch-templates.html) · [instance refresh rollback](https://docs.aws.amazon.com/autoscaling/ec2/userguide/instance-refresh-rollback.html)

**Advanced**

<a name="lb303"></a>
### 29. How would you use mixed instance types and Spot safely?

**Interview answer**

A mixed instances group can use several compatible instance types and combine On-Demand and Spot capacity. I would maintain enough On-Demand baseline for availability, diversify compatible types across zones and design workloads for interruption. The capacity allocation strategy should match reliability and price requirements, not simply choose the cheapest visible instance. I would also account for capacity weights if configured, because desired capacity may represent units rather than instance count.

**Follow-up — Can every instance in a mixed group run any AMI?**

No; architecture, required features and software compatibility must match.

*References:* P1 · Documentation-based · [ec2 auto scaling mixed instances groups](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-mixed-instances-groups.html) · [auto scaling groups](https://docs.aws.amazon.com/autoscaling/ec2/userguide/auto-scaling-groups.html) · [ec2 auto scaling termination policies](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-termination-policies.html)

<a name="lb304"></a>
### 30. How does ASG select an instance for scale-in?

**Interview answer**

The group considers Availability Zone balance and its configured termination policy, and scale-in protection can exclude protected instances from ordinary scale-in. I would check the active policy and whether stateful or long-running work is still present. Any termination action should integrate with draining and graceful shutdown. I would not assume protection prevents all termination; health replacement and other events can still terminate an instance.

**Follow-up — What is the risk if all instances are protected?**

Scale-in cannot select an eligible instance until protection changes or an applicable separate action occurs.

*References:* P1 · Documentation-based · [ec2 auto scaling termination policies](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-termination-policies.html) · [ec2 auto scaling instance protection](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-instance-protection.html) · [ec2 auto scaling lifecycle](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-lifecycle.html)

<a name="lb305"></a>
### 31. When do warm pools help?

**Interview answer**

A warm pool keeps pre-initialized instances available for faster scaling when startup is lengthy. Depending on configuration those instances might be stopped, hibernated or running. I would measure startup time first and compare the cost and complexity of keeping extra capacity with improvements such as prebuilt images. Warm pools have their own lifecycle transitions, so hooks and software initialization should handle them correctly.

**Follow-up — Are warm pools free?**

No. Stored volumes and running resources may cost money even when not serving traffic.

*References:* P1 · Documentation-based · [ec2 auto scaling warm pools](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-warm-pools.html) · [ec2 auto scaling default instance warmup](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-default-instance-warmup.html) · [lifecycle hooks](https://docs.aws.amazon.com/autoscaling/ec2/userguide/lifecycle-hooks.html)

<a name="lb306"></a>
### 32. How would you minimize load balancing and Auto Scaling costs without hurting availability?

**Interview answer**

I would measure actual traffic, connection volume, response size, instance utilization and scaling headroom. ELB pricing includes running time and usage-dependent capacity dimensions, while the ASG's EC2 and related resources carry their own bills. I would right-size the pool, scale predictable demand and evaluate suitable purchase options without sacrificing the minimum needed for zone failure. Removing all idle headroom can make the bill look better while increasing outage risk.

**Follow-up — Is reducing desired count always savings?**

Not if it violates SLOs, causes retries or eliminates failover capacity.

*References:* P1 · Documentation-based · [pricing](https://aws.amazon.com/elasticloadbalancing/pricing/) · [as scaling target tracking](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-target-tracking.html) · [ec2 auto scaling mixed instances groups](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-mixed-instances-groups.html) · [disaster recovery resiliency](https://docs.aws.amazon.com/autoscaling/ec2/userguide/disaster-recovery-resiliency.html)

## Quick revision

- [How do a load balancer and Auto Scaling work together?](#lb101) · [How do ALB and NLB target types differ?](#lb203)
- [How are ALB listener rules evaluated?](#lb202) · [How would you do a progressive rollout using two target groups?](#lb302)
- [Why might a running instance be unhealthy?](#lb201) · [Why might replacement repeat endlessly?](#lb301)
- [When do you choose target tracking, step, simple, scheduled or predictive scaling?](#lb212) · [How would you use mixed instance types and Spot safely?](#lb303)

## References

Official technical references reviewed in this chapter.

- [what is load balancing](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/what-is-load-balancing.html)
- [how elastic load balancing works](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html)
- [introduction](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html)
- [introduction](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/introduction.html)
- [introduction](https://docs.aws.amazon.com/elasticloadbalancing/latest/gateway/introduction.html)
- [introduction](https://docs.aws.amazon.com/elasticloadbalancing/latest/classic/introduction.html)
- [load balancer target groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-target-groups.html)
- [load balancer target groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/load-balancer-target-groups.html)
- [load balancer listeners](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-listeners.html)
- [listener rules](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/listener-rules.html)
- [rule action types](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/rule-action-types.html)
- [https listener certificates](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/https-listener-certificates.html)
- [create https listener](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/create-https-listener.html)
- [load balancer listeners](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/load-balancer-listeners.html)
- [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)
- [target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/target-group-health-checks.html)
- [edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html)
- [edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/edit-target-group-attributes.html)
- [load balancer update security groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-update-security-groups.html)
- [load balancer security groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/load-balancer-security-groups.html)
- [load balancer access logs](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-access-logs.html)
- [load balancer cloudwatch metrics](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-cloudwatch-metrics.html)
- [load balancer cloudwatch metrics](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/load-balancer-cloudwatch-metrics.html)
- [load balancer troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html)
- [load balancer troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/load-balancer-troubleshooting.html)
- [application load balancers](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/application-load-balancers.html)
- [what is amazon ec2 auto scaling](https://docs.aws.amazon.com/autoscaling/ec2/userguide/what-is-amazon-ec2-auto-scaling.html)
- [auto scaling groups](https://docs.aws.amazon.com/autoscaling/ec2/userguide/auto-scaling-groups.html)
- [launch templates](https://docs.aws.amazon.com/autoscaling/ec2/userguide/launch-templates.html)
- [getting started elastic load balancing](https://docs.aws.amazon.com/autoscaling/ec2/userguide/getting-started-elastic-load-balancing.html)
- [health checks overview](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-checks-overview.html)
- [health check grace period](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-check-grace-period.html)
- [ec2 auto scaling default instance warmup](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-default-instance-warmup.html)
- [as scale based on demand](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scale-based-on-demand.html)
- [as scaling target tracking](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-target-tracking.html)
- [as scaling simple step](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-simple-step.html)
- [ec2 auto scaling scheduled scaling](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-scheduled-scaling.html)
- [ec2 auto scaling predictive scaling](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-predictive-scaling.html)
- [lifecycle hooks](https://docs.aws.amazon.com/autoscaling/ec2/userguide/lifecycle-hooks.html)
- [ec2 auto scaling lifecycle](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-lifecycle.html)
- [asg instance refresh](https://docs.aws.amazon.com/autoscaling/ec2/userguide/asg-instance-refresh.html)
- [instance refresh rollback](https://docs.aws.amazon.com/autoscaling/ec2/userguide/instance-refresh-rollback.html)
- [ec2 auto scaling mixed instances groups](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-mixed-instances-groups.html)
- [ec2 auto scaling termination policies](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-termination-policies.html)
- [ec2 auto scaling instance protection](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-instance-protection.html)
- [ts as instancelaunchfailure](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ts-as-instancelaunchfailure.html)
- [ts as healthchecks](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ts-as-healthchecks.html)
- [ec2 auto scaling metrics](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-metrics.html)
- [disaster recovery resiliency](https://docs.aws.amazon.com/autoscaling/ec2/userguide/disaster-recovery-resiliency.html)
- [ec2 auto scaling warm pools](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-warm-pools.html)
- [pricing](https://aws.amazon.com/elasticloadbalancing/pricing/)
- [describe target health](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html)
- [describe listeners](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-listeners.html)
- [describe rules](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-rules.html)
- [describe target groups](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-groups.html)
- [describe load balancers](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-load-balancers.html)
- [describe auto scaling groups](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-auto-scaling-groups.html)
- [describe scaling activities](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-scaling-activities.html)
- [describe policies](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-policies.html)
- [describe instance refreshes](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-instance-refreshes.html)
- [describe lifecycle hooks](https://docs.aws.amazon.com/cli/latest/reference/autoscaling/describe-lifecycle-hooks.html)
- [describe alarms](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/describe-alarms.html)
- [describe target group attributes](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-group-attributes.html)
- [describe load balancer attributes](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-load-balancer-attributes.html)
- [describe launch template versions](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-launch-template-versions.html)
- [describe listener certificates](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-listener-certificates.html)
- [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)
- [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html)

[Home](../README.md) · [Concepts](aws-load-balancing.md) · [Scenarios and tricky](aws-load-balancing-scenarios-and-tricky.md) · [Debug](../cheatsheets/aws-load-balancing.md)
