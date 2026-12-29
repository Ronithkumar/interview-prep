# Networking · 65 scenario and tricky questions

[Home](../README.md) · [Concepts](../interview-questions/networking-concepts.md) · [Scenarios and tricky](../interview-questions/networking-scenarios-and-tricky.md) · [Debug](../cheatsheets/networking.md) · [Speaking guide](../SPEAKING.md)

[Scenarios · 35](#scenarios) · [Tricky · 30](#tricky) · [Nine practice labs](#labs) · [Quick revision](networking-concepts.md#quick-revision)

**Scenario round.** Take 90 seconds. Explain the impact, your immediate task, the observation that separates two causes, the safest action and a measurable recovery result. Change your answer if the evidence changes. Use “I would” unless the incident is yours. [STAR examples](../practice/star.md).

**Tricky round.** Make a prediction and name the assumption behind it. Open the explanation and try the follow-up. P0 covers essentials, P1 practical decisions and P2 specialist depth. The scenarios and sample evidence are original practice material. [Probe safety](../cheatsheets/networking.md#probe-safety).

## Scenarios

- [P0 · N401 · An API works on localhost but another host cannot reach it. What next?](#n401)
- [P0 · N402 · The service works by IP but fails by hostname. How do you isolate DNS?](#n402)
- [P0 · N403 · SSH to an EC2 VM times out. How would you avoid locking everyone out?](#n403)
- [P0 · N404 · TLS breaks on one hostname after certificate rotation. What do you check?](#n404)
- [P0 · N405 · A gateway returns 502 or 504 after a release. Where do you look?](#n405)
- [P1 · N406 · Only one client sees 429 while others see 200. Is the service down?](#n406)
- [P1 · N407 · A rollout fails with address already in use. Should you stop the existing process?](#n407)
- [P0 · N408 · New EC2 workers in one VPC intermittently time out connecting to RDS in a peered VPC. Where do you begin?](#n408)
- [P0 · N409 · HTTPS breaks after a stateless ACL change. The forward request is accepted. What might be missing?](#n409)
- [P0 · N410 · Private instances can reach other VPC services but cannot fetch updates from the internet. How would you isolate egress?](#n410)
- [P1 · N411 · At peak load, new calls to one external API time out but existing connections survive. What would you measure?](#n411)
- [P1 · N412 · A build can reach S3 but gets 403 after a gateway endpoint rollout. How do you separate networking from policy?](#n412)
- [P0 · N413 · An API resolves outside the VPC but returns NXDOMAIN inside it. What would you check first?](#n413)
- [P1 · N414 · The DNS record now exists but callers that tried earlier still see NXDOMAIN. How do you prove negative caching?](#n414)
- [P1 · N415 · A small A lookup works but a larger record set fails after a firewall change. What would separate packet size from DNS content?](#n415)
- [P0 · N416 · Mobile users report a delay after an AAAA rollout. Desktop requests eventually succeed. How would you investigate?](#n416)
- [P0 · N417 · The application responds locally but the ALB marks every new target unhealthy. What do you inspect?](#n417)
- [P1 · N418 · Users see errors only while old targets are removed. How would you test a drain race?](#n418)
- [P1 · N419 · A pooled client fails once after a quiet minute, then immediately succeeds. What evidence would you collect?](#n419)
- [P1 · N420 · A notification stream works directly in the test environment but gets HTTP 400 through NGINX. What changes at the proxy?](#n420)
- [P1 · N421 · After a frontend release only some users see a missing JavaScript bundle. How do you isolate the cache layer?](#n421)
- [P0 · N422 · A frontend release works in Postman but the browser reports a CORS error. What would you show the interviewer?](#n422)
- [P1 · N423 · Files just over 10 MiB fail immediately. Small uploads work. Is this a network MTU problem?](#n423)
- [P1 · N424 · The dashboard is all HTTP 200 but a checkout RPC is failing. What would you add to the investigation?](#n424)
- [P1 · N425 · After a partner certificate rollover one client fleet fails before HTTP. How would you restore service safely?](#n425)
- [P0 · N426 · A Pod in namespace jobs cannot resolve payments but a Pod in namespace shop can. What next?](#n426)
- [P0 · N427 · A Kubernetes Service has a ClusterIP and DNS record, but the new Pods receive no traffic. How do you isolate it?](#n427)
- [P1 · N428 · After a namespace policy rollout, outbound calls fail by name before the server sees any traffic. How do you narrow it down?](#n428)
- [P0 · N429 · The application works inside the container and Docker reports a published port. Why might the host request fail?](#n429)
- [P1 · N430 · A user can connect to the corporate VPN yet one internal service fails only from home. How do you prove why?](#n430)
- [P2 · N431 · A site-to-site VPN shows both tunnels up but a new application subnet gets no replies. What proves a routing issue?](#n431)
- [P2 · N432 · A tunnel carries health checks but bulk transfers hang. What evidence would support an MTU problem?](#n432)
- [P2 · N433 · A sender stops making progress and the receiver advertises a zero window. Where do you look next?](#n433)
- [P2 · N434 · A short client trace shows repeated SYNs. A server trace shows SYN-ACKs. Can you name the failing device?](#n434)
- [P1 · N435 · An HTTPS URL redirects to itself after adding a reverse proxy. How do you locate the loop?](#n435)

## N401

**An API works on localhost but another host cannot reach it. What next?**

**Evidence from the interviewer** — The service listens on 127.0.0.1:8080. A local check returns 200. The design expects a separate proxy to accept user traffic.

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d confirm the caller, port, protocol, intended exposure and whether a proxy is supposed to be the only listener. I’d avoid opening access before locating the boundary.

**Action**

A loopback-only listener explains direct remote failure if direct access is intended. If the correct address is listening, I’d check the client route, security policy and return path. An immediate refusal and a timeout point to different hypotheses.

I’d restore the approved listener or proxy mapping on one target, keeping access limited to intended callers.

**Result to verify**

I’d verify the intended caller succeeds and a prohibited path remains blocked using approved policy checks.

**Rollback boundary**

I’d restore the previous configuration if unexpected clients gain access or the canary fails health checks.

**Follow-up — Should you immediately bind the app to every interface?**

No. If the proxy is the intended entry point, test that route and keep the backend private.

**Prevent recurrence**

Test from the consumer network as well as inside the service.

[Commands and interpretation](../cheatsheets/networking.md#case-n401)

Original scenario · [ss(8)](https://man7.org/linux/man-pages/man8/ss.8.html) · [ip-route(8)](https://man7.org/linux/man-pages/man8/ip-route.8.html) · [curl](https://curl.se/docs/manpage.html) · [network_namespaces(7)](https://man7.org/linux/man-pages/man7/network_namespaces.7.html)

</details>

[Scenarios ↑](#scenarios)

## N402

**The service works by IP but fails by hostname. How do you isolate DNS?**

**Evidence from the interviewer** — The OS resolver returns 192.0.2.9. The configured DNS server gives 192.0.2.10 for the same absolute name.

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d ask which clients fail and whether the original IP test preserved TLS and HTTP hostname routing. The goal is to test one variable at a time.

**Action**

I’d compare application resolution with the DNS answer and status. A mismatch suggests an override, cache or resolver path. NXDOMAIN, a missing type and a resolver timeout each require a different next check.

I’d correct a confirmed stale override or restore the intended record through the DNS owner and respect existing cache lifetimes.

**Result to verify**

I’d verify resolution and a hostname-based request from the affected client and a separate resolver context.

**Rollback boundary**

I’d restore the prior record set if more clients fail and keep the previous endpoint healthy through cache expiry.

**Follow-up — How could the OS return a different result?**

A hosts entry or name-service module can supply an address before DNS. Test the path the application actually uses.

**Prevent recurrence**

Test private and public views separately and plan TTL changes ahead of migrations.

[Commands and interpretation](../cheatsheets/networking.md#case-n402)

Original scenario · [getent(1)](https://man7.org/linux/man-pages/man1/getent.1.html) · [BIND dig](https://bind9.readthedocs.io/en/latest/manpages.html) · [nsswitch.conf(5)](https://man7.org/linux/man-pages/man5/nsswitch.conf.5.html) · [RFC 2308](https://datatracker.ietf.org/doc/html/rfc2308) · [curl](https://curl.se/docs/manpage.html)

</details>

[Scenarios ↑](#scenarios)

## N403

**SSH to an EC2 VM times out. How would you avoid locking everyone out?**

**Evidence from the interviewer** — The TCP connect times out before a server banner. Another authorized management path remains available.

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d keep any existing session open, confirm the instance state and approved access path, and distinguish timeout from authentication failure or a host-key warning.

**Action**

If the TCP connection never establishes I’d check the chosen address, route, subnet ACLs, permitted source, firewall and listener via approved console access. A completed handshake followed by permission denial moves the investigation to identity and account policy.

I’d restore the last known-good narrow rule or listener configuration through the management path. I’d independently verify any changed host key.

**Result to verify**

I’d open a fresh session through the approved route, verify the host identity and confirm intended source restrictions.

**Rollback boundary**

I’d revert the change from the preserved management session if a second connection fails or access broadens.

**Follow-up — Would replacing the private key help now?**

The observed failure occurs before key authentication. First establish the network path and listening service.

**Prevent recurrence**

Keep a tested recovery path and validate access changes before retiring the previous route.

[Commands and interpretation](../cheatsheets/networking.md#case-n403)

Original scenario · [ssh(1)](https://man7.org/linux/man-pages/man1/ssh.1.html) · [ssh_config(5)](https://man7.org/linux/man-pages/man5/ssh_config.5.html) · [ip-route(8)](https://man7.org/linux/man-pages/man8/ip-route.8.html) · [AWS network ACLs](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [AWS security groups](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html) · [E4](../research/INTERVIEW-EXPERIENCES.md#e4)

</details>

[Scenarios ↑](#scenarios)

## N404

**TLS breaks on one hostname after certificate rotation. What do you check?**

**Evidence from the interviewer** — One listener presents an older certificate for a different hostname. Other listeners present the expected SAN and chain.

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d capture the verification error and client time. I’d identify where TLS terminates and whether all listeners received the same certificate.

**Action**

I’d separate a name mismatch from an incomplete chain, expiry or unknown authority. If only one edge fails I’d compare its SNI mapping and chain with a healthy edge using the same trust context.

I’d deploy the correct chain and hostname binding to one endpoint. I’d keep verification enabled throughout.

**Result to verify**

I’d validate from affected client types, confirm the intended hostname and check handshake errors across all targets.

**Rollback boundary**

I’d restore the previous certificate only if it remains valid and uncompromised. Otherwise I’d use a fresh valid replacement.

**Follow-up — What if one client alone fails?**

I’d check its clock, trust store, TLS support and whether it takes a different proxy or DNS path.

**Prevent recurrence**

Monitor served certificates, chain validity and expiry from outside the termination layer.

[Commands and interpretation](../cheatsheets/networking.md#case-n404)

Original scenario · [OpenSSL s_client](https://docs.openssl.org/3.0/man1/openssl-s_client/) · [RFC 9525](https://datatracker.ietf.org/doc/html/rfc9525) · [RFC 6066](https://datatracker.ietf.org/doc/html/rfc6066) · [RFC 8446](https://datatracker.ietf.org/doc/html/rfc8446)

</details>

[Scenarios ↑](#scenarios)

## N405

**A gateway returns 502 or 504 after a release. Where do you look?**

**Evidence from the interviewer** — One target refuses the upstream connection immediately. A different target accepts it but never responds before the gateway deadline.

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d identify the gateway issuing the status, get a request ID and compare old and new targets. My immediate goal is to keep known-good capacity available.

**Action**

A 502 with connection refusal suggests the upstream listener, port or protocol. A 504 after the upstream accepted the request pushes me toward queueing, dependency latency and timeout budgets. I’d compare logs and target-health reasons.

For a confirmed bad target mapping I’d shift a small share to the last healthy version and correct the mapping. I’d avoid extending timeouts blindly.

**Result to verify**

I’d compare representative requests, upstream latency, queue depth and gateway error rate across versions.

**Rollback boundary**

I’d stop the shift and restore the preceding routing weights if healthy capacity saturates or errors rise.

**Follow-up — Could the backend itself return a 502?**

Yes. Compare gateway and upstream status fields and trace the response to its actual origin.

**Prevent recurrence**

Make readiness checks cover the actual protocol and add deployment gates for errors and latency.

[Commands and interpretation](../cheatsheets/networking.md#case-n405)

Original scenario · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [curl](https://curl.se/docs/manpage.html) · [ALB health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [NGINX proxy](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) · [ALB troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html) · [ALB access logs](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-access-logs.html)

</details>

[Scenarios ↑](#scenarios)

## N406

**Only one client sees 429 while others see 200. Is the service down?**

**Evidence from the interviewer** — Several tenants now share one egress address. Throttling began when an IP-based rule replaced per-account limits.

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d identify the rate-limiting layer and the quota key. I’d check whether separate callers share an identity or egress address and whether retries changed recently.

**Action**

I’d use existing request logs and response metadata to examine Retry-After and request rates by approved client dimension. A healthy health path does not prove that the affected endpoint has budget.

I’d reduce concurrency and apply capped backoff with jitter for safe retries. For a quota regression I’d restore the reviewed limit with the owner.

**Result to verify**

I’d verify useful throughput recovers while retries, throttles and dependency saturation fall.

**Rollback boundary**

I’d return to the last stable client configuration if queues grow unsafely and stop retries that amplify load.

**Follow-up — Is Retry-After always present?**

No. Use server guidance if supplied. Otherwise use a bounded policy and avoid replaying unsafe operations.

**Prevent recurrence**

Budget retries and alert on throttled operations by service class.

[Commands and interpretation](../cheatsheets/networking.md#case-n406)

Original scenario · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [RFC 6585](https://datatracker.ietf.org/doc/html/rfc6585) · [curl](https://curl.se/docs/manpage.html)

</details>

[Scenarios ↑](#scenarios)

## N407

**A rollout fails with address already in use. Should you stop the existing process?**

**Evidence from the interviewer** — The old process still serves requests on a wildcard socket at port 8080. The new process requests that port on one specific host address.

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d identify who owns the port and whether the existing process serves live traffic. A duplicate launch and a legitimate shared listener need different responses.

**Action**

I’d compare the listener address and network namespace with the deployment configuration. A wildcard bind can overlap a more specific address. Missing ownership details can mean insufficient privileges.

If two supervisors started the same app, I’d disable the duplicate launch through its deployment configuration and retain the healthy owner.

**Result to verify**

I’d verify only the intended owner serves the route, traffic succeeds and the next deployment starts cleanly.

**Rollback boundary**

I’d restore the prior supervisor configuration if readiness drops, taking care to avoid another double start.

**Follow-up — What if the listener belongs to a socket unit?**

Check socket activation and descriptor handoff before stopping the service. A manager may intentionally own the listener.

**Prevent recurrence**

Document port ownership and reserve distinct ports for overlapping releases.

[Commands and interpretation](../cheatsheets/networking.md#case-n407)

Original scenario · [ss(8)](https://man7.org/linux/man-pages/man8/ss.8.html) · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html) · [systemctl](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html)

</details>

[Scenarios ↑](#scenarios)

## N408

**New EC2 workers in one VPC intermittently time out connecting to RDS in a peered VPC. Where do you begin?**

**Evidence from the interviewer** — Workers in 10.8.1.0/24 succeed. Workers in 10.8.2.0/24 resolve the same address but time out. The remote table has only a return route for 10.8.1.0/24.

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d pause scale-out changes and group successful and failed workers by subnet, security group and resolved database address. My goal is to preserve healthy capacity while locating the boundary.

**Action**

The missing return prefix explains the cohort split if no other matching route exists. I’d still compare ACLs and effective source rules. A database authentication error would point beyond TCP.

I’d keep healthy workers serving and restore the reviewed return route for the intended subnet through the peering connection, then test one worker.

**Result to verify**

I’d verify an approved read-only database operation from both subnets and check timeout rates during the next scale event.

**Rollback boundary**

If other routes change or peers lose connectivity I’d restore the saved route table and keep the failing cohort out of rotation.

**Follow-up — Why isn’t an active peering state enough?**

Peering supplies a path option. The associated tables and policies decide whether a given flow uses it.

**Prevent recurrence**

Test every allowed worker subnet in the deployment gate.

[Commands and interpretation](../cheatsheets/networking.md#case-n408)

Original scenario · [Peering routes](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-routing.html) · [Security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html) · [NACL examples](https://docs.aws.amazon.com/vpc/latest/userguide/custom-network-acl.html) · [RDS connectivity](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_VPC.Scenarios.html) · [Flow record fields](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html) · [E37](../research/INTERVIEW-EXPERIENCES.md#e37) · [AWS CLI route tables](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-route-tables.html)

</details>

[Scenarios ↑](#scenarios)

## N409

**HTTPS breaks after a stateless ACL change. The forward request is accepted. What might be missing?**

**Evidence from the interviewer** — Client 10.1.1.4 port 49160 sends to 10.1.2.8 port 443. Service egress allows destination 443 only. A matching reply record shows REJECT.

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d identify the original client address and source port, the server port and any translation between the subnets. I want the exact rule decision on the reply.

**Action**

The reply is addressed to client port 49160. I’d compare that port with the client’s real ephemeral range and confirm where policy rejected it. A missing server reply would require a different investigation.

Restore the approved return rule for the affected client networks and their actual port range. Confirm both subnet boundaries.

**Result to verify**

I’d check several normal new client connections using different local ports and confirm the intended policy remains narrow.

**Rollback boundary**

If the change permits unintended sources or leaves failures unchanged, restore the saved association or rules and keep the canary isolated.

**Follow-up — Should I open only 49160?**

That would repair one example tuple. New connections can use other client ports.

**Prevent recurrence**

Document both directions and test ACL order whenever the client platform changes.

[Commands and interpretation](../cheatsheets/networking.md#case-n409)

Original scenario · [AWS network ACLs](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [AWS security groups](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html) · [NACL examples](https://docs.aws.amazon.com/vpc/latest/userguide/custom-network-acl.html) · [Flow record fields](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html) · [RFC 6056](https://datatracker.ietf.org/doc/html/rfc6056)

</details>

[Scenarios ↑](#scenarios)

## N410

**Private instances can reach other VPC services but cannot fetch updates from the internet. How would you isolate egress?**

**Evidence from the interviewer** — The approved resolver returns the expected IPv4 address. The affected subnet’s associated table has only the local route. A healthy subnet also sends 0.0.0.0/0 to the approved NAT.

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d confirm whether a controlled proxy, NAT gateway or private service endpoint should handle this destination, then compare one working subnet with one failing subnet.

**Action**

An absent matching egress route explains loss of internet access while local traffic works. If both tables match I’d inspect NAT health and the public side’s path to the internet gateway.

I’d restore the reviewed egress association for a canary subnet or move one worker to a known-good pool. I’d preserve the private addressing model.

**Result to verify**

I’d verify a permitted package metadata fetch with normal certificate checks, intended egress identity and healthy internal service traffic.

**Rollback boundary**

If any destination bypasses required inspection, restore the previous association and suspend external fetches.

**Follow-up — Would assigning a public IP fix a missing NAT route?**

That changes the exposure model and still needs an appropriate route. I’d repair the intended design.

**Prevent recurrence**

Check route-table associations by subnet and keep an independent canary for external dependencies.

[Commands and interpretation](../cheatsheets/networking.md#case-n410)

Original scenario · [NAT gateways](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html) · [Internet gateways](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html) · [Subnet associations](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html) · [Private workload design](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-example-private-subnets-nat.html) · [NAT diagnosis](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-troubleshooting.html) · [AWS CLI route tables](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-route-tables.html)

</details>

[Scenarios ↑](#scenarios)

## N411

**At peak load, new calls to one external API time out but existing connections survive. What would you measure?**

**Evidence from the interviewer** — One destination receives a burst of short sessions. ErrorPortAllocation rises from zero while CPU and the vendor’s accepted request latency stay normal.

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d separate new connection failures from request failures on established connections. I’d compare the vendor endpoint, NAT path, destination tuple and connection reuse across workers.

**Action**

The metric indicates failed NAT source-port allocation. Destination concentration and connection churn make it plausible for this workload. I’d still correlate instance-level errors and concurrent jobs before assigning responsibility.

I’d reduce connection creation and enable tested connection reuse on one worker group. If necessary, plan supported NAT capacity changes with the egress owner.

**Result to verify**

I’d compare new connection success, allocation errors, logical throughput and backlog at comparable demand.

**Rollback boundary**

If the pool produces stale-session errors or queues grow beyond budget, restore its prior settings and limit intake while adding capacity.

**Follow-up — Would more application replicas automatically fix this?**

Replicas sharing one translation budget can create even more connection pressure.

**Prevent recurrence**

Measure connection churn by downstream destination and load-test egress before traffic spikes.

[Commands and interpretation](../cheatsheets/networking.md#case-n411)

Original scenario · [NAT capacity](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html) · [NAT metrics](https://docs.aws.amazon.com/vpc/latest/userguide/metrics-dimensions-nat-gateway.html) · [NAT diagnosis](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-troubleshooting.html) · [ss(8)](https://man7.org/linux/man-pages/man8/ss.8.html)

</details>

[Scenarios ↑](#scenarios)

## N412

**A build can reach S3 but gets 403 after a gateway endpoint rollout. How do you separate networking from policy?**

**Evidence from the interviewer** — The request has an S3 request ID. The endpoint policy allows the artifact bucket but excludes the release prefix that just failed.

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d identify the caller, bucket, operation and exact service response. I’d compare pre-change and post-change request context without copying credentials or object content.

**Action**

A real S3 response supports working transport. I’d check the exact action and object ARN, including explicit denies and bucket conditions. A 403 alone cannot identify the rejecting policy.

For an approved prefix omitted by mistake I’d restore its narrowly scoped permission on the endpoint and keep existing bucket protections.

**Result to verify**

I’d verify a known authorized object can be read and use policy review to confirm unrelated prefixes remain restricted.

**Rollback boundary**

If access expands unexpectedly I’d roll back the policy and keep publication paused pending an access review.

**Follow-up — Does an endpoint grant IAM permissions?**

No. It supplies connectivity and an additional policy boundary.

**Prevent recurrence**

Test all required object prefixes and list operations separately before changing endpoint policy.

[Commands and interpretation](../cheatsheets/networking.md#case-n412)

Original scenario · [Gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html) · [Endpoint policies](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-access.html) · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [AWS CLI endpoint details](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-vpc-endpoints.html)

</details>

[Scenarios ↑](#scenarios)

## N413

**An API resolves outside the VPC but returns NXDOMAIN inside it. What would you check first?**

**Evidence from the interviewer** — The public zone has api. A private zone for example.test is associated with this VPC and lacks the owner name. The VPC answer is NXDOMAIN.

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d establish which private namespace and resolver rule should answer. I’d avoid sending an internal hostname to an unrelated public resolver.

**Action**

A matching private zone can prevent fallback to the public zone. I’d check whether a more specific private zone or a resolver forwarding rule takes precedence before editing records.

I’d restore the intended private record or the approved forwarding design, preserving separation of private services.

**Result to verify**

I’d verify the expected answers and the actual HTTPS operation from each affected resolver context.

**Rollback boundary**

If unrelated names resolve incorrectly, restore the prior zone configuration and keep old endpoints available during cache expiry.

**Follow-up — Would deleting the whole private zone be a quick fix?**

It could break unrelated private records and change exposure. I’d correct the smallest confirmed mismatch.

**Prevent recurrence**

Inventory overlaps between private and public namespaces and test critical names during association changes.

[Commands and interpretation](../cheatsheets/networking.md#case-n413)

Original scenario · [Private zone selection](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zone-private-considerations.html) · [Zone associations](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zone-private-associate-vpcs.html) · [Route 53 Resolver](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver.html) · [BIND dig](https://bind9.readthedocs.io/en/latest/manpages.html) · [E38](../research/INTERVIEW-EXPERIENCES.md#e38)

</details>

[Scenarios ↑](#scenarios)

## N414

**The DNS record now exists but callers that tried earlier still see NXDOMAIN. How do you prove negative caching?**

**Evidence from the interviewer** — The intended authoritative view has an A record. One recursive resolver still returns NXDOMAIN with a decreasing SOA TTL. Another resolver has the new address.

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d compare the time of the first failed lookup with publication and query the same name, type and resolver view. I’d keep the previous service available.

**Action**

This is consistent with a negative cached entry. I’d rule out split views and inconsistent authoritative servers first. A new positive record’s TTL does not remove an existing negative answer.

I’d keep the working name active and defer the client switch through the observed window, using approved targeted invalidation only where we control the resolver.

**Result to verify**

I’d verify the same resolver, affected application and a fresh client converge on the intended endpoint.

**Rollback boundary**

If the authoritative view is inconsistent I’d pause rollout and restore the last validated record set before expecting cache recovery.

**Follow-up — What sets the original negative lifetime?**

RFC 2308 uses the lower of the SOA record TTL and its MINIMUM field, subject to resolver policy.

**Prevent recurrence**

Pre-publish destination names and consider negative caching before releasing clients.

[Commands and interpretation](../cheatsheets/networking.md#case-n414)

Original scenario · [RFC 2308](https://datatracker.ietf.org/doc/html/rfc2308) · [RFC 1035](https://datatracker.ietf.org/doc/html/rfc1035) · [BIND dig](https://bind9.readthedocs.io/en/latest/manpages.html)

</details>

[Scenarios ↑](#scenarios)

## N415

**A small A lookup works but a larger record set fails after a firewall change. What would separate packet size from DNS content?**

**Evidence from the interviewer** — The UDP response sets TC. TCP to the same resolver times out. Small UDP responses are unaffected.

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d hold the query name, type and resolver constant and identify whether this is a timeout, a truncated reply or an explicit DNS error.

**Action**

I’d investigate the required TCP 53 path and resolver listener. A large UDP timeout without a TC response could instead indicate loss or fragmentation. The record type alone doesn’t determine transport.

Restore approved TCP access between the client and its designated resolver when the policy diff confirms a regression.

**Result to verify**

I’d verify small and large responses through the normal client resolver, including a successful fallback.

**Rollback boundary**

If the change admits unintended callers or the test still fails, restore the previous policy and escalate with the paired query evidence.

**Follow-up — Would forcing every client to UDP solve it?**

No. It removes the fallback that delivers a complete response.

**Prevent recurrence**

Test both DNS transports and realistic response sizes in firewall validation.

[Commands and interpretation](../cheatsheets/networking.md#case-n415)

Original scenario · [RFC 7766](https://datatracker.ietf.org/doc/html/rfc7766) · [RFC 6891](https://datatracker.ietf.org/doc/html/rfc6891) · [BIND dig](https://bind9.readthedocs.io/en/latest/manpages.html)

</details>

[Scenarios ↑](#scenarios)

## N416

**Mobile users report a delay after an AAAA rollout. Desktop requests eventually succeed. How would you investigate?**

**Evidence from the interviewer** — IPv4 succeeds. A client with a validated IPv6 route gets a TCP timeout to the new IPv6 address. Native IPv6 requests to a healthy peer work.

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d segment clients by network and chosen address family and compare the same safe hostname-based request without changing certificate checks.

**Action**

I’d check the AAAA target, IPv6 listener, firewall and path back. A client with no local IPv6 route would be a weak control. Mixed-family success can conceal fallback delay.

I’d restore a verified IPv6 target and keep the former endpoint available for cached clients. I’d avoid disabling IPv6 across the fleet.

**Result to verify**

I’d compare IPv6-only, IPv4-only and ordinary dual-stack request times from affected regions.

**Rollback boundary**

If the restored endpoint fails identity or readiness checks, halt traffic expansion and use the last verified dual-stack mapping.

**Follow-up — Does curl -6 prove the origin used IPv6 behind a proxy?**

It can describe the proxy connection. Check both hops independently.

**Prevent recurrence**

Track family-specific availability and actual selected addresses, including fallback latency.

[Commands and interpretation](../cheatsheets/networking.md#case-n416)

Original scenario · [RFC 3596](https://datatracker.ietf.org/doc/html/rfc3596) · [RFC 8305](https://datatracker.ietf.org/doc/html/rfc8305) · [curl](https://curl.se/docs/manpage.html) · [ip-route(8)](https://man7.org/linux/man-pages/man8/ip-route.8.html)

</details>

[Scenarios ↑](#scenarios)

## N417

**The application responds locally but the ALB marks every new target unhealthy. What do you inspect?**

**Evidence from the interviewer** — The target reports a response-code mismatch. The public host returns 200 on /ready. The target-IP Host value selects the default virtual host and returns 404.

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d pause the rollout and keep the last healthy group available. I need the health-check reason, path, host behavior, port, protocol and success matcher.

**Action**

An HTTP response proves this particular probe reached a responder. The Host-dependent result points to virtual-host selection. A timeout reason would instead prioritize path, policy and service latency.

I’d add the intended minimal readiness route to the correct target configuration and test a canary. I’d keep a meaningful matcher.

**Result to verify**

I’d require healthy target state across the expected checks and a representative application request through the ALB.

**Rollback boundary**

If the route exposes unrelated content or hides a real dependency failure, revert the canary and hold the release.

**Follow-up — Will an all-unhealthy target group always stop traffic?**

No. ALB can fail open when all registered targets are unhealthy. Use explicit traffic controls.

**Prevent recurrence**

Reproduce the checker’s host, port and protocol in staging. Keep previous healthy capacity during rollouts.

[Commands and interpretation](../cheatsheets/networking.md#case-n417)

Original scenario · [ALB health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [ALB targets](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-target-groups.html) · [ALB troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html) · [NGINX server selection](https://nginx.org/en/docs/http/request_processing.html) · [AWS CLI target health](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html)

</details>

[Scenarios ↑](#scenarios)

## N418

**Users see errors only while old targets are removed. How would you test a drain race?**

**Evidence from the interviewer** — A request starts five seconds before deregistration. The process exits two seconds into a normal 20-second operation. Failures cluster on those retiring targets.

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d map individual failed requests to target IDs, deregistration time, shutdown signal and actual process exit. The immediate goal is preserving in-flight work.

**Action**

If the application closes sockets before outstanding work completes, a longer load-balancer delay alone cannot save those requests. I’d also check gateway idle limits and any client cancellation.

Pause further replacement, keep validated capacity and sequence removal from service before graceful shutdown with a measured completion budget.

**Result to verify**

I’d run a long, harmless request through a controlled rollout and verify completion, target removal and stable error rates.

**Rollback boundary**

If the new sequence blocks deployment or exhausts capacity, stop replacement and restore the previous healthy pool without replaying uncertain writes.

**Follow-up — Should clients automatically retry every reset?**

Only after checking operation safety and whether a result was already committed.

**Prevent recurrence**

Test long requests and streams during release rehearsals and document each component’s deadline.

[Commands and interpretation](../cheatsheets/networking.md#case-n418)

Original scenario · [Draining and stickiness](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html) · [ALB troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html) · [ALB access logs](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-access-logs.html)

</details>

[Scenarios ↑](#scenarios)

## N419

**A pooled client fails once after a quiet minute, then immediately succeeds. What evidence would you collect?**

**Evidence from the interviewer** — The client reuses connections for 120 seconds. The intermediary closes inactive sessions around 60 seconds. A fresh connection succeeds during the same interval.

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d compare the failed connection’s age and last byte time with the application pool, load balancer and any translation boundary.

**Action**

The timing supports a stale pooled connection if logs confirm reuse. If fresh connects also fail I’d reconsider DNS, capacity and upstream health.

I’d canary an idle eviction budget below the observed cutoff, with bounded reuse and safe request handling.

**Result to verify**

I’d repeat requests across idle boundaries and check resets, new connections and latency together.

**Rollback boundary**

If connection churn or handshake latency spikes, restore the prior pool policy and coordinate compatible timeout settings.

**Follow-up — Why might TCP keepalive still leave failures?**

Some intermediaries require application traffic. Probe responses alone may not refresh their idle budget.

**Prevent recurrence**

Document the shortest idle policy on every hop and test the client’s stale connection handling.

[Commands and interpretation](../cheatsheets/networking.md#case-n419)

Original scenario · [ALB timeouts](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-load-balancer-attributes.html) · [tcp(7)](https://man7.org/linux/man-pages/man7/tcp.7.html) · [RFC 9112](https://datatracker.ietf.org/doc/html/rfc9112) · [NAT diagnosis](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-troubleshooting.html)

</details>

[Scenarios ↑](#scenarios)

## N420

**A notification stream works directly in the test environment but gets HTTP 400 through NGINX. What changes at the proxy?**

**Evidence from the interviewer** — The client requested an upgrade. The intended upstream receives an ordinary GET without Upgrade. Its direct controlled handshake returns 101.

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d confirm the client uses the HTTP/1.1 WebSocket upgrade path and find the component returning 400. I’d compare the matched location with the last good proxy config.

**Action**

Upgrade and Connection are hop-specific. I’d verify the reverse proxy explicitly handles the upgrade on that route. An HTTP 403 from the upstream would also require checking identity and allowed origins.

Restore the reviewed WebSocket proxy behavior on the specific route and test one gateway with normal origin and authentication checks.

**Result to verify**

I’d verify 101 for the intended HTTP/1.1 client and bidirectional messages beyond the prior idle window.

**Rollback boundary**

If ordinary requests change behavior or unauthorized origins succeed, remove the canary configuration and restore the previous route.

**Follow-up — What if 101 succeeds but the stream dies later?**

I’d move to idle timeouts, heartbeat handling and upstream lifecycle.

**Prevent recurrence**

Include upgrade, data exchange and idle behavior in gateway release tests.

[Commands and interpretation](../cheatsheets/networking.md#case-n420)

Original scenario · [RFC 6455](https://datatracker.ietf.org/doc/html/rfc6455) · [NGINX WebSockets](https://nginx.org/en/docs/http/websocket.html) · [NGINX proxy](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)

</details>

[Scenarios ↑](#scenarios)

## N421

**After a frontend release only some users see a missing JavaScript bundle. How do you isolate the cache layer?**

**Evidence from the interviewer** — The origin now contains v2. One edge returns 404 with a growing Age. The first client fetched the new HTML before the bundle was available.

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d record the exact HTML revision, asset URL, cache key and client region. I’d keep the previous assets available until I understand which versions are in circulation.

**Action**

A cached negative HTTP response is plausible. I’d verify the same cache key and response method, and check for a different origin or browser service worker. DNS TTL is a separate control.

I’d restore the required object, deploy assets before references and request narrow invalidation for a confirmed stale error where appropriate.

**Result to verify**

I’d verify the HTML and asset pair from multiple edges and an affected client, then monitor errors and origin demand.

**Rollback boundary**

If misses overload the origin, halt further invalidation and serve the last compatible HTML while retaining both asset generations.

**Follow-up — Does a successful HEAD prove the complete GET works?**

No. Confirm the actual asset bytes or a trusted digest through a safe GET.

**Prevent recurrence**

Publish immutable assets before HTML and set deliberate error-cache lifetimes.

[Commands and interpretation](../cheatsheets/networking.md#case-n421)

Original scenario · [CloudFront cache keys](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/understanding-the-cache-key.html) · [CloudFront expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html) · [CloudFront invalidation](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Invalidation.html) · [Cached errors](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/custom-error-pages-expiration.html) · [RFC 9111](https://datatracker.ietf.org/doc/html/rfc9111) · [curl](https://curl.se/docs/manpage.html)

</details>

[Scenarios ↑](#scenarios)

## N422

**A frontend release works in Postman but the browser reports a CORS error. What would you show the interviewer?**

**Evidence from the interviewer** — OPTIONS returns 204 but the allowed origin names the previous frontend. The browser never sends the intended POST.

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d identify the exact origin, request method, credentials mode and headers. I’d check the browser’s network panel for a preflight and whether the actual request was sent.

**Action**

A successful OPTIONS status alone is insufficient. I’d verify the allowed origin, method and headers match the browser request. If the actual write was sent, I’d establish its outcome before any retry.

I’d restore the reviewed origin and response rules for the affected route, with proper cache variation for dynamic origins. I’d keep authentication intact.

**Result to verify**

I’d verify an authorized browser operation and an approved negative-origin fixture. I’d confirm no duplicate orders were created.

**Rollback boundary**

If another origin gains unintended permission I’d revert the rule and restore the last trusted frontend mapping.

**Follow-up — Why avoid a wildcard with credentials?**

The browser requires an explicit allowed origin for a credentialed cross-origin response.

**Prevent recurrence**

Test browser behavior as part of frontend domain changes, including preflight and credentialed requests.

[Commands and interpretation](../cheatsheets/networking.md#case-n422)

Original scenario · [CORS protocol](https://fetch.spec.whatwg.org/) · [Same origin](https://html.spec.whatwg.org/multipage/browsers.html) · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [curl](https://curl.se/docs/manpage.html)

</details>

[Scenarios ↑](#scenarios)

## N423

**Files just over 10 MiB fail immediately. Small uploads work. Is this a network MTU problem?**

**Evidence from the interviewer** — The gateway records 413 for files over the boundary and the application has no matching request. Uploads below it complete.

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d capture the exact HTTP response, size threshold and gateway request ID before changing any network parameter.

**Action**

A 413 is an explicit content-size decision. A path MTU issue typically causes transfer stalls or loss and warrants packet-level evidence. I’d check whether encoded payload overhead pushed the request over the configured limit.

For an approved larger payload I’d align route-specific limits and resource protections or use the supported object-upload workflow.

**Result to verify**

I’d test just below and above the intended limit with synthetic data and confirm clear rejection of oversized requests.

**Rollback boundary**

If memory, latency or error rates grow unsafely, restore the previous limit and direct users to the supported alternative.

**Follow-up — Why can a 10 MiB file exceed a 10 MiB request limit?**

Multipart headers or encoding can make the complete request larger than the file.

**Prevent recurrence**

Publish the accepted wire size and include boundary tests across the full chain.

[Commands and interpretation](../cheatsheets/networking.md#case-n423)

Original scenario · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [RFC 8201](https://datatracker.ietf.org/doc/html/rfc8201) · [RFC 1191](https://datatracker.ietf.org/doc/html/rfc1191) · [ALB access logs](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-access-logs.html)

</details>

[Scenarios ↑](#scenarios)

## N424

**The dashboard is all HTTP 200 but a checkout RPC is failing. What would you add to the investigation?**

**Evidence from the interviewer** — The front connection negotiates h2. The response has HTTP 200 and grpc-status 4. The caller’s deadline is 500 ms while one dependency takes 800 ms.

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d measure the specific RPC, its deadline and the client-visible status, then correlate with the gateway and server under one request ID.

**Action**

Code 4 means DEADLINE_EXCEEDED. I’d find which deadline expired and whether the operation committed. Negotiating h2 to the proxy does not establish backend protocol or RPC success.

I’d contain retries and roll back the confirmed slow dependency change on a canary while preserving caller deadlines.

**Result to verify**

I’d check successful RPCs, deadline errors and retry volume against client latency, including a controlled slow call.

**Rollback boundary**

If logical success doesn’t recover, stop the rollback and isolate the dependency. Reconcile writes before a replay.

**Follow-up — Can a completed write appear as deadline exceeded?**

Yes. A delayed response can arrive after the client has given up.

**Prevent recurrence**

Alert on RPC outcomes and trace remaining deadlines across service boundaries.

[Commands and interpretation](../cheatsheets/networking.md#case-n424)

Original scenario · [gRPC status codes](https://grpc.io/docs/guides/status-codes/) · [gRPC deadlines](https://grpc.io/docs/guides/deadlines/) · [gRPC transport](https://github.com/grpc/grpc/blob/master/doc/PROTOCOL-HTTP2.md) · [RFC 7301](https://datatracker.ietf.org/doc/html/rfc7301) · [OpenSSL s_client](https://docs.openssl.org/3.0/man1/openssl-s_client/)

</details>

[Scenarios ↑](#scenarios)

## N425

**After a partner certificate rollover one client fleet fails before HTTP. How would you restore service safely?**

**Evidence from the interviewer** — Server logs show an untrusted client issuer. The new partner certificates chain to a different approved issuer. Old clients continue to authenticate.

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d distinguish which side rejects the handshake, identify the actual termination point and compare one failing and one working client certificate’s public metadata.

**Action**

The issuer split and server-side alert support a missing client trust configuration. I’d verify that the partner sends required intermediates and that the new chain is intended for this identity.

After independent trust approval I’d deploy the intended trust bundle to a canary and retain only approved overlap. I’d leave certificate verification enabled.

**Result to verify**

I’d verify approved old and new identities during overlap plus rejection of a controlled untrusted client. I’d also check application authorization.

**Rollback boundary**

If an unintended identity is accepted, restore the last trusted configuration immediately and hold the affected clients out of service.

**Follow-up — Why might a successful TLS check still produce 403?**

The verified client identity may lack application permissions.

**Prevent recurrence**

Track both client and server chain rotations and schedule removal of retired trust.

[Commands and interpretation](../cheatsheets/networking.md#case-n425)

Original scenario · [ALB mTLS](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/mutual-authentication.html) · [RFC 8446](https://datatracker.ietf.org/doc/html/rfc8446) · [RFC 5280](https://datatracker.ietf.org/doc/html/rfc5280) · [RFC 9525](https://datatracker.ietf.org/doc/html/rfc9525)

</details>

[Scenarios ↑](#scenarios)

## N426

**A Pod in namespace jobs cannot resolve payments but a Pod in namespace shop can. What next?**

**Evidence from the interviewer** — The Service exists in shop. The bare name fails from jobs, while payments.shop resolves to the expected ClusterIP.

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d verify the Service’s actual namespace and the failing Pod’s DNS policy. I’d determine whether just the short name fails or all service lookups fail.

**Action**

A short name is normally searched within the caller’s namespace first. A working namespace-qualified lookup suggests a naming issue. If the fully qualified name also fails I’d inspect DNS endpoints, egress policy and resolver configuration.

I’d change one caller to the namespace-qualified service name and verify the application’s hostname and TLS expectations.

**Result to verify**

I’d test resolution and a safe application request from the real workload’s network context after restart.

**Rollback boundary**

If the new name selects an unexpected service or fails identity validation, restore the last reviewed application configuration.

**Follow-up — Is cluster.local guaranteed?**

No. Use the cluster’s configured DNS domain rather than hard-coding the common default.

**Prevent recurrence**

Keep cross-namespace service names explicit and test deployment configuration in each namespace.

[Commands and interpretation](../cheatsheets/networking.md#case-n426)

Original scenario · [Kubernetes DNS](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/) · [Debug DNS](https://kubernetes.io/docs/tasks/administer-cluster/dns-debugging-resolution/) · [Kubernetes Services](https://kubernetes.io/docs/concepts/services-networking/service/) · [kubectl exec](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_exec/) · [kubectl get](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_get/)

</details>

[Scenarios ↑](#scenarios)

## N427

**A Kubernetes Service has a ClusterIP and DNS record, but the new Pods receive no traffic. How do you isolate it?**

**Evidence from the interviewer** — The Service selects app=api. The new Pods have app=api-v2. No eligible endpoint appears after reconciliation.

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d compare one working release with the new one and check whether the Service actually selects eligible endpoints.

**Action**

A selector mismatch fits the missing backends even though DNS is healthy. If endpoints are present I’d compare readiness, targetPort, listener and policy. A selectorless Service may use manually managed endpoints.

Restore the intended labels in the workload template on one controlled rollout. Avoid broadening the selector to unrelated Pods.

**Result to verify**

I’d verify the expected Ready endpoints and a successful Service request returning the correct build ID.

**Rollback boundary**

If unexpected revisions enter the pool, revert the template and retain the prior healthy backend set.

**Follow-up — Why avoid editing an individual Pod label as the durable fix?**

A controller replacement can recreate it from the unchanged template.

**Prevent recurrence**

Check rendered selectors and endpoint availability during release validation.

[Commands and interpretation](../cheatsheets/networking.md#case-n427)

Original scenario · [Kubernetes Services](https://kubernetes.io/docs/concepts/services-networking/service/) · [Debug Services](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/) · [EndpointSlices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/) · [kubectl get](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_get/)

</details>

[Scenarios ↑](#scenarios)

## N428

**After a namespace policy rollout, outbound calls fail by name before the server sees any traffic. How do you narrow it down?**

**Evidence from the interviewer** — The policy permits the API port but no path to the configured DNS resolver. The isolated application reports lookup timeouts. An unaffected control still resolves.

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d check which Pods the policy selects and whether the first failure is DNS or the later connection. I’d preserve the intended isolation.

**Action**

That evidence suggests DNS egress is missing. I’d confirm enforcement by the network plugin and check whether node-local DNS or address translation affects policy matching.

Add the approved narrow resolver path for necessary DNS transports, then separately verify destination access. Avoid disabling the namespace policy.

**Result to verify**

I’d verify ordinary and larger DNS replies, a permitted application request and expected denial of an unrelated controlled destination.

**Rollback boundary**

If unintended destinations become reachable, restore the last reviewed rules and keep the affected workload isolated.

**Follow-up — Why could adding another policy fail to restore access?**

The new policy might select the wrong source or destination, or destination ingress could still disallow the connection.

**Prevent recurrence**

Include DNS and runtime dependencies in the egress inventory before isolation.

[Commands and interpretation](../cheatsheets/networking.md#case-n428)

Original scenario · [NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) · [Kubernetes DNS](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/) · [Debug DNS](https://kubernetes.io/docs/tasks/administer-cluster/dns-debugging-resolution/) · [kubectl exec](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_exec/)

</details>

[Scenarios ↑](#scenarios)

## N429

**The application works inside the container and Docker reports a published port. Why might the host request fail?**

**Evidence from the interviewer** — The mapping is 127.0.0.1:8080 to container 80. Inside the container the only listener is 127.0.0.1:80.

<details><summary>P0 · STAR answer and follow-up</summary>

**Situation and task**

I’d compare the host’s published address and port with the actual application listener in the container’s namespace. I’d confirm whether only local access is intended.

**Action**

The application listens only on its own loopback. Forwarded traffic to the container interface cannot reach that listener. A mismatched published port could look similar.

I’d bind the application to the intended container interface, retaining loopback-only host publication for local access and reviewing other attached networks.

**Result to verify**

I’d verify the host request, the container health check and the intended host exposure boundary.

**Rollback boundary**

If exposure expands beyond intended peers, withdraw the canary and restore the old mapping and bind configuration.

**Follow-up — Will a second container’s localhost reach this one?**

Separate network namespaces have separate loopbacks. Use the intended network and service name.

**Prevent recurrence**

Test the published route as well as the in-container readiness probe.

[Commands and interpretation](../cheatsheets/networking.md#case-n429)

Original scenario · [Docker port publishing](https://docs.docker.com/engine/network/port-publishing/) · [Docker bridge](https://docs.docker.com/engine/network/drivers/bridge/) · [network_namespaces(7)](https://man7.org/linux/man-pages/man7/network_namespaces.7.html) · [ss(8)](https://man7.org/linux/man-pages/man8/ss.8.html) · [docker port](https://docs.docker.com/reference/cli/docker/container/port/)

</details>

[Scenarios ↑](#scenarios)

## N430

**A user can connect to the corporate VPN yet one internal service fails only from home. How do you prove why?**

**Evidence from the interviewer** — The client has 192.168.1.0/24 on its home interface. The corporate tunnel advertises 192.168.0.0/16. The lookup chooses the home interface.

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d compare the same service name, address and route decision on an affected and unaffected client. I’d keep internal host information within approved channels.

**Action**

Within the selected table the more specific local prefix wins. I’d also check policy routing because split-tunnel rules can change the lookup. The VPN being connected is insufficient evidence of the actual path.

I’d use the approved alternative access path and coordinate a nonoverlapping address plan or reviewed scoped routing solution with the network owner.

**Result to verify**

I’d verify the intended next hop and service identity from both overlapping and nonoverlapping client networks.

**Rollback boundary**

If a proposed route disrupts local or management access, restore the previous profile through the recovery channel.

**Follow-up — Why not replace the default route?**

A more specific matching prefix would still win within that lookup.

**Prevent recurrence**

Check common partner, home and cloud address ranges during IP planning.

[Commands and interpretation](../cheatsheets/networking.md#case-n430)

Original scenario · [RFC 4632](https://datatracker.ietf.org/doc/html/rfc4632) · [Peering constraints](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html) · [ip-route(8)](https://man7.org/linux/man-pages/man8/ip-route.8.html) · [Transit gateway routing](https://docs.aws.amazon.com/vpc/latest/tgw/tgw-route-tables.html) · [ip-rule(8)](https://man7.org/linux/man-pages/man8/ip-rule.8.html)

</details>

[Scenarios ↑](#scenarios)

## N431

**A site-to-site VPN shows both tunnels up but a new application subnet gets no replies. What proves a routing issue?**

**Evidence from the interviewer** — The new cloud subnet sends a request to the on-premises service, which receives it. The site router lacks a route back to the new cloud source prefix. Existing prefixes work.

<details><summary>P2 · STAR answer and follow-up</summary>

**Situation and task**

I’d compare a reachable old subnet with the new prefix, including the exact return path. I’d preserve an independent management channel.

**Action**

I’d follow the missing prefix through export filters, import policy and installation. I’d also check stateful inspection along the reverse path because one-way evidence alone cannot distinguish routing from filtering.

I’d restore the approved exact prefix advertisement or propagation on one controlled path, preserving route filters and existing prefixes.

**Result to verify**

I’d verify both directions from the affected subnet, compare selected routes and schedule a controlled backup-tunnel check.

**Rollback boundary**

Withdraw the change if unintended routes appear, routing churn increases or established prefixes regress.

**Follow-up — Would resetting both tunnels be a sensible first move?**

It risks healthy routes and removes useful state without correcting a missing prefix.

**Prevent recurrence**

Validate prefix inventories and route propagation before each subnet rollout.

[Commands and interpretation](../cheatsheets/networking.md#case-n431)

Original scenario · [RFC 4271](https://datatracker.ietf.org/doc/html/rfc4271) · [VPN routing](https://docs.aws.amazon.com/vpn/latest/s2svpn/VPNRoutingTypes.html) · [VPN metrics](https://docs.aws.amazon.com/vpn/latest/s2svpn/monitoring-cloudwatch-vpn.html) · [Transit gateway routing](https://docs.aws.amazon.com/vpc/latest/tgw/tgw-route-tables.html) · [E36](../research/INTERVIEW-EXPERIENCES.md#e36) · [AWS CLI VPN state](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-vpn-connections.html)

</details>

[Scenarios ↑](#scenarios)

## N432

**A tunnel carries health checks but bulk transfers hang. What evidence would support an MTU problem?**

**Evidence from the interviewer** — Smaller packets work. Larger TCP ranges are retransmitted without progress. The problem starts after adding tunnel encapsulation. No HTTP 413 is recorded.

<details><summary>P2 · STAR answer and follow-up</summary>

**Situation and task**

I’d compare the same client and server with small and large safe fixtures, recording whether there’s an explicit HTTP error or a transport stall.

**Action**

The example has 1372 payload bytes plus 28 bytes for basic IPv4 and ICMP. Failure could still reflect filtered echo traffic. I’d look for missing fragmentation-needed feedback and correlate full transfers.

I’d restore the validated tunnel MTU or required path feedback policy on one approved path, accounting for encapsulation overhead.

**Result to verify**

I’d transfer a known object in each direction, compare size and digest and check retransmissions and latency.

**Rollback boundary**

If throughput falls or other peers regress, return to the recorded tunnel settings and isolate the change.

**Follow-up — Can a 1400-byte echo success prove a 1500-byte path?**

No. It establishes a lower bound for one tested path and packet type only.

**Prevent recurrence**

Include realistic payloads and tunnel overhead in acceptance tests.

[Commands and interpretation](../cheatsheets/networking.md#case-n432)

Original scenario · [RFC 8201](https://datatracker.ietf.org/doc/html/rfc8201) · [RFC 1191](https://datatracker.ietf.org/doc/html/rfc1191) · [RFC 6691](https://datatracker.ietf.org/doc/html/rfc6691) · [tracepath(8)](https://man7.org/linux/man-pages/man8/tracepath.8.html) · [E31](../research/INTERVIEW-EXPERIENCES.md#e31) · [ping(8)](https://man7.org/linux/man-pages/man8/ping.8.html)

</details>

[Scenarios ↑](#scenarios)

## N433

**A sender stops making progress and the receiver advertises a zero window. Where do you look next?**

**Evidence from the interviewer** — The receiving service’s Recv-Q grows. Its worker pool is blocked on a storage dependency. A sanitized trace shows the receiver advertising zero.

<details><summary>P2 · STAR answer and follow-up</summary>

**Situation and task**

I’d identify which endpoint advertised zero and whether that endpoint is the application or a buffering proxy. I’d compare receive queues and worker health.

**Action**

The receiver is temporarily unable to accept more data. I’d focus on why the application isn’t draining its buffers. Packet loss may coexist but doesn’t by itself explain the zero advertised window.

I’d limit intake to the sustainable rate and restore progress on the blocked dependency through its owner. I’d avoid masking a stalled application with larger buffers.

**Result to verify**

I’d verify the window reopens, receive queues drain and full uploads complete without retries.

**Rollback boundary**

If backlog or client error rates worsen, restore the previous admission settings and shift to healthy capacity within budget.

**Follow-up — Is a zero window the same as network congestion?**

It signals receiver-side flow control. The sender’s congestion window is a separate mechanism.

**Prevent recurrence**

Measure application read rate and dependency delays alongside socket queue depth.

[Commands and interpretation](../cheatsheets/networking.md#case-n433)

Original scenario · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293) · [ss(8)](https://man7.org/linux/man-pages/man8/ss.8.html) · [RFC 7323](https://datatracker.ietf.org/doc/html/rfc7323) · [Wireshark TCP analysis](https://www.wireshark.org/docs/wsug_html_chunked/ChAdvTCPAnalysis.html)

</details>

[Scenarios ↑](#scenarios)

## N434

**A short client trace shows repeated SYNs. A server trace shows SYN-ACKs. Can you name the failing device?**

**Evidence from the interviewer** — Client sees SYN at 0, 1 and 3 seconds. Server receives each matching attempt and emits a SYN-ACK. The client capture contains no SYN-ACK.

<details><summary>P2 · STAR answer and follow-up</summary>

**Situation and task**

I’d verify both captures represent the same attempt, including clocks, interface, address translation and capture drops. The goal is to narrow the unobserved segment.

**Action**

This narrows the investigation to the return path or observation gap. I’d compare an approved intermediate flow record and both capture locations before blaming an ACL. A proxy can create a second independent TCP session.

I’d restore only a confirmed changed return route or narrow policy rule through the network owner. Until then I’d steer the affected test cohort to a verified healthy path.

**Result to verify**

I’d verify a completed handshake plus a successful TLS and application request on the original path.

**Rollback boundary**

If the change alters unrelated traffic or the missing replies persist, revert immediately and preserve both timelines.

**Follow-up — What does an empty filtered capture prove?**

Only that this capture and filter produced no matches. It could be the wrong interface or tuple.

**Prevent recurrence**

Retain timestamped topology and translation context with restricted incident evidence.

[Commands and interpretation](../cheatsheets/networking.md#case-n434)

Original scenario · [tcpdump(8)](https://man7.org/linux/man-pages/man8/tcpdump.8.html) · [pcap-filter(7)](https://man7.org/linux/man-pages/man7/pcap-filter.7.html) · [Wireshark TCP analysis](https://www.wireshark.org/docs/wsug_html_chunked/ChAdvTCPAnalysis.html) · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293) · [Debian tcpdump](https://manpages.debian.org/bookworm/tcpdump/tcpdump.8.en.html) · [Debian pcap-filter](https://manpages.debian.org/bookworm/libpcap0.8/pcap-filter.7.en.html)

</details>

[Scenarios ↑](#scenarios)

## N435

**An HTTPS URL redirects to itself after adding a reverse proxy. How do you locate the loop?**

**Evidence from the interviewer** — The browser requests HTTPS and receives a redirect to that same HTTPS URL. The backend sees HTTP from its trusted proxy and has lost the original scheme.

<details><summary>P1 · STAR answer and follow-up</summary>

**Situation and task**

I’d inspect one response at a time and identify which component generated each Location field. I’d avoid following unknown destinations with credentials.

**Action**

The application’s HTTPS enforcement may be reacting to the internal hop. I’d also check competing host or trailing-slash rewrites and verify the trusted proxy’s actual scheme header.

I’d restore controlled forwarding of the original scheme and configure the application to accept it only from trusted proxies. I’d keep external HTTPS enforcement.

**Result to verify**

I’d verify the intended HTTP-to-HTTPS transition once, then a successful HTTPS response with correct host and session behavior.

**Rollback boundary**

If the canary permits an insecure path or loops persist, revert to the previous proxy and application configuration together.

**Follow-up — Would turning off verification stop the redirects?**

Certificate checking and HTTP redirect policy are separate. I’d leave verification on.

**Prevent recurrence**

Keep canonical redirect logic in one layer and test the complete proxy chain.

[Commands and interpretation](../cheatsheets/networking.md#case-n435)

Original scenario · [Forwarded headers](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/x-forwarded-headers.html) · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [NGINX server selection](https://nginx.org/en/docs/http/request_processing.html) · [NGINX proxy](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) · [curl](https://curl.se/docs/manpage.html)

</details>

[Scenarios ↑](#scenarios)

## Tricky

- [P0 · N501 · Does a curl exit code of zero mean the API succeeded?](#n501)
- [P0 · N502 · Does fetching an HTTPS URL by IP isolate DNS?](#n502)
- [P1 · N503 · Does connection refused prove the server is offline?](#n503)
- [P1 · N504 · Does an empty dig +short result prove the name does not exist?](#n504)
- [P1 · N505 · Can a timed-out POST already have succeeded?](#n505)
- [P0 · N506 · Are the first and last addresses of every IPv4 prefix unusable?](#n506)
- [P0 · N507 · Is 10.1.4.0 necessarily a network address?](#n507)
- [P0 · N508 · Can two hosts disagree about whether they are on the same network?](#n508)
- [P1 · N509 · Does the most specific route always win on Linux?](#n509)
- [P1 · N510 · Does an IPv6 wildcard listener guarantee access from IPv4 clients?](#n510)
- [P0 · N511 · Can a successful UDP connect call prove a server is listening?](#n511)
- [P1 · N512 · If send returned the full byte count, did the server process the request?](#n512)
- [P1 · N513 · Does a duplicate ACK always mean packet loss?](#n513)
- [P1 · N514 · Is a bigger receive window always enough to make a download faster?](#n514)
- [P1 · N515 · Is a router dropping 80 percent of user traffic if its trace line shows 80 percent loss?](#n515)
- [P0 · N516 · Does dig report failure through its process exit status for every bad DNS answer?](#n516)
- [P1 · N517 · Does lowering TTL now force existing resolvers to refresh sooner?](#n517)
- [P1 · N518 · Can a DNS answer with the AA flag still be wrong for your application?](#n518)
- [P1 · N519 · Does a 90/10 weighted DNS configuration guarantee 100 out of 1,000 requests hit the canary?](#n519)
- [P1 · N520 · Does a DNS alias change the URL that the user sees?](#n520)
- [P0 · N521 · Does a 504 mean the caller’s deadline expired first?](#n521)
- [P1 · N522 · Can a 304 be the correct answer even after a deployment?](#n522)
- [P0 · N523 · Does Cache-Control no-cache forbid the response from being stored?](#n523)
- [P1 · N524 · Can a browser show a CORS error after the server already created a record?](#n524)
- [P0 · N525 · Does a wildcard certificate for `*.example.test` cover every name below example.test?](#n525)
- [P1 · N526 · If every registered ALB target is unhealthy, is zero traffic guaranteed?](#n526)
- [P1 · N527 · Will removing a security group rule always disconnect an existing client immediately?](#n527)
- [P1 · N528 · Can you infer zero traffic from an empty VPC Flow Log search?](#n528)
- [P1 · N529 · Does an EndpointSlice with two addresses prove there are two ready backends?](#n529)
- [P2 · N530 · Do 100 simultaneous HTTP requests require 100 TCP connections?](#n530)

## N501

**Does a curl exit code of zero mean the API succeeded?**

<details><summary>P0 · Prediction and explanation</summary>

No. By default curl can complete an HTTP transfer successfully even when the response status is 503. I check transport status and the endpoint’s expected HTTP and content contract separately. For an automated readiness gate I’d validate the exact accepted status and a meaningful body where appropriate.

A login redirect can produce a valid HTTP response while the protected operation remains unavailable. I’d test that case explicitly.

**Follow-up — Does --fail catch all unacceptable statuses?**

No. For example a redirect may still pass. Check the expected response explicitly.

Documentation-based · [curl](https://curl.se/docs/manpage.html) · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110)

</details>

[Tricky ↑](#tricky)

## N502

**Does fetching an HTTPS URL by IP isolate DNS?**

<details><summary>P0 · Prediction and explanation</summary>

It changes more than DNS. The URL host can change the TLS name, certificate check and HTTP virtual host. I’d preserve the hostname and direct a single authorized request to the intended IP using curl’s resolve option. I’d account for any proxy performing resolution.

If the pinned request works while normal resolution fails, I’d compare the selected addresses, caches and paths. I still need evidence before blaming an authoritative record.

**Follow-up — Is a Host header alone enough?**

No. TLS negotiation occurs before the HTTP header is sent.

Documentation-based · [RFC 8446](https://datatracker.ietf.org/doc/html/rfc8446) · [curl](https://curl.se/docs/manpage.html) · [RFC 6066](https://datatracker.ietf.org/doc/html/rfc6066)

</details>

[Tricky ↑](#tricky)

## N503

**Does connection refused prove the server is offline?**

<details><summary>P1 · Prediction and explanation</summary>

No. It generally indicates an active rejection, often a reset from a host without a listener or from an intermediary. A timeout means the expected progress did not occur in time. I’d confirm the exact connection phase, address family and destination.

For a refusal I’d start with listener ownership and port mapping. For a timeout I’d compare route, filtering and return traffic before inspecting application credentials.

**Follow-up — Can a firewall cause either?**

Yes. A rejecting rule and a silent drop have different observable effects.

Documentation-based · [ss(8)](https://man7.org/linux/man-pages/man8/ss.8.html) · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293)

</details>

[Tricky ↑](#tricky)

## N504

**Does an empty dig +short result prove the name does not exist?**

<details><summary>P1 · Prediction and explanation</summary>

No. Short output can hide the response status and authority information. The requested type may be absent even though the name exists. I’d inspect the complete response, resolver, record type and timeouts.

A NOERROR response with no AAAA data can coexist with a working A record. NXDOMAIN is about the queried name, while SERVFAIL indicates a resolution failure.

**Follow-up — What can keep a corrected record invisible?**

A resolver may retain a previously cached negative response.

Documentation-based · [RFC 1035](https://datatracker.ietf.org/doc/html/rfc1035) · [RFC 2308](https://datatracker.ietf.org/doc/html/rfc2308) · [BIND dig](https://bind9.readthedocs.io/en/latest/manpages.html)

</details>

[Tricky ↑](#tricky)

## N505

**Can a timed-out POST already have succeeded?**

<details><summary>P1 · Prediction and explanation</summary>

Yes. The server could commit the operation before the response is lost or the client’s deadline expires. I’d check the request ID, transaction state and any idempotency contract before retrying. A transport timeout cannot answer that business question.

For an order submission I’d query the existing operation or reuse an agreed idempotency key. A blind second submission could create duplicate work.

**Follow-up — What if the outcome is still unknown?**

Reconcile with the system of record and escalate ambiguous state instead of guessing.

Documentation-based · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293) · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [curl](https://curl.se/docs/manpage.html)

</details>

[Tricky ↑](#tricky)

## N506

**Are the first and last addresses of every IPv4 prefix unusable?**

**Given** — One router link uses 192.0.2.8/31. A proposed AWS subnet uses 10.0.0.0/28.

<details><summary>P0 · Prediction and explanation</summary>

No. On a supported point-to-point /31 both addresses can be endpoints because the link doesn’t need ordinary network and broadcast assignments. A standard AWS /28 contains 16 addresses and reserves five, leaving 11. I’d first identify the environment and link purpose. Applying the familiar total-minus-two rule to both would give two wrong answers.

**Follow-up — Which addresses are assignable in that standard AWS /28?**

10.0.0.4 through 10.0.0.14 under the ordinary AWS reservation rules.

Documentation-based · [RFC 4632](https://datatracker.ietf.org/doc/html/rfc4632) · [RFC 3021](https://datatracker.ietf.org/doc/html/rfc3021) · [AWS subnet sizes](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html)

</details>

[Tricky ↑](#tricky)

## N507

**Is 10.1.4.0 necessarily a network address?**

**Given** — The host is configured with 10.1.4.0/21. Ignore provider-specific reservations.

<details><summary>P0 · Prediction and explanation</summary>

No. The block runs from 10.1.0.0 through 10.1.7.255. The low eight bits happen to be zero, but the host field is eleven bits wide. This address is inside the usable range of that conventional subnet. I’d check the prefix before rejecting a server configuration merely because the last octet is zero.

**Follow-up — What if the mask changed to /24?**

Then 10.1.4.0 would be the network address of that /24.

Documentation-based · [RFC 4632](https://datatracker.ietf.org/doc/html/rfc4632) · [RFC 1918](https://datatracker.ietf.org/doc/html/rfc1918) · [ip-route(8)](https://man7.org/linux/man-pages/man8/ip-route.8.html)

</details>

[Tricky ↑](#tricky)

## N508

**Can two hosts disagree about whether they are on the same network?**

**Given** — A uses 10.0.0.20/24 and B uses 10.0.0.180/25 on the same Ethernet segment. No special routes are present.

<details><summary>P0 · Prediction and explanation</summary>

Yes. A treats B as directly connected. B’s ordinary connected prefix runs from .128 through .255, so B treats A as off-link. Replies may go through its gateway or fail altogether. I’d compare route decisions on both hosts and verify the intended subnet plan. A successful ARP entry on one side doesn’t clear the other side.

**Follow-up — Could it sometimes appear to work?**

A gateway or proxy ARP arrangement may mask the inconsistent masks.

Documentation-based · [RFC 4632](https://datatracker.ietf.org/doc/html/rfc4632) · [RFC 1812](https://datatracker.ietf.org/doc/html/rfc1812) · [ip-route(8)](https://man7.org/linux/man-pages/man8/ip-route.8.html)

</details>

[Tricky ↑](#tricky)

## N509

**Does the most specific route always win on Linux?**

**Given** — An earlier matching rule looks up table 100 with a usable default route. The later main table contains a /24.

<details><summary>P1 · Prediction and explanation</summary>

For a normal policy lookup the earlier rule can return its usable default and finish the decision before the main table is consulted. Longest-prefix selection applies inside the selected lookup. I’d inspect rule priorities and repeat the lookup using the real source and relevant marks. Looking only at the main table would predict the wrong device here.

**Follow-up — What if the first table has no matching route?**

Under ordinary lookup rules the search can continue to later rules.

Documentation-based · [ip-route(8)](https://man7.org/linux/man-pages/man8/ip-route.8.html) · [ip-rule(8)](https://man7.org/linux/man-pages/man8/ip-rule.8.html) · [RFC 4632](https://datatracker.ietf.org/doc/html/rfc4632)

</details>

[Tricky ↑](#tricky)

## N510

**Does an IPv6 wildcard listener guarantee access from IPv4 clients?**

**Given** — The listener is shown as `[::]:8080`. No explicit IPv4 listener is visible.

<details><summary>P1 · Prediction and explanation</summary>

No. Dual-stack behavior depends on the socket’s IPv6-only setting, the host default and whether IPv4-mapped connections are supported. I’d test a controlled connection over each family and confirm the real application socket policy in its namespace. An IPv6 wildcard tells me the IPv6 binding, while the IPv4 path still needs evidence.

**Follow-up — What if a separate IPv4 listener fails to bind?**

A dual-stack IPv6 socket may already cover that port for IPv4.

Documentation-based · [ss(8)](https://man7.org/linux/man-pages/man8/ss.8.html) · [socket(7)](https://man7.org/linux/man-pages/man7/socket.7.html) · [ipv6(7)](https://man7.org/linux/man-pages/man7/ipv6.7.html) · [Linux IP settings](https://docs.kernel.org/networking/ip-sysctl.html)

</details>

[Tricky ↑](#tricky)

## N511

**Can a successful UDP connect call prove a server is listening?**

**Given** — A monitoring tool reports that its UDP socket connected immediately. No reply was received.

<details><summary>P0 · Prediction and explanation</summary>

No. A UDP connect typically selects the socket’s default peer and can restrict which incoming datagrams are delivered to it. There is no TCP-style connection handshake. I’d require a valid protocol response for a known request or check evidence from the service. No reply might mean filtering, packet loss or a service that simply doesn’t respond to that message.

**Follow-up — Can a connected UDP socket still report an error?**

Yes. The operating system may deliver local or asynchronous network errors.

Documentation-based · [ss(8)](https://man7.org/linux/man-pages/man8/ss.8.html) · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293) · [RFC 768](https://datatracker.ietf.org/doc/html/rfc768) · [udp(7)](https://man7.org/linux/man-pages/man7/udp.7.html)

</details>

[Tricky ↑](#tricky)

## N512

**If send returned the full byte count, did the server process the request?**

**Given** — The client wrote 2,048 bytes. Its connection closed before it got a response.

<details><summary>P1 · Prediction and explanation</summary>

No. A successful send means the local socket accepted those bytes for transmission. Even a TCP acknowledgement demonstrates transport progress rather than a committed application operation. I’d check server request IDs, durable state or an application acknowledgement. Without that evidence I’d describe the outcome as unknown and avoid duplicate writes.

**Follow-up — Would a clean FIN prove success?**

No. It can close a stream with an incomplete or unsuccessful application exchange.

Documentation-based · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293) · [send(2)](https://man7.org/linux/man-pages/man2/send.2.html) · [recv(2)](https://man7.org/linux/man-pages/man2/recv.2.html)

</details>

[Tricky ↑](#tricky)

## N513

**Does a duplicate ACK always mean packet loss?**

**Given** — A trace has repeated ACK 1001, then a cumulative ACK 4001. The capture was taken at one endpoint.

<details><summary>P1 · Prediction and explanation</summary>

No. Reordering can leave a temporary hole while later bytes arrive. Repeated acknowledgements identify the receiver’s next expected position. They don’t establish why it was delayed. I’d compare the missing sequence range, SACK information and timestamps at both ends. Capture loss or delayed original packets can produce misleading analyzer labels.

**Follow-up — What would the jump to 4001 suggest?**

The receiver now has contiguous bytes through 4000. It doesn’t tell me which transmission supplied them.

Documentation-based · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293) · [RFC 2018](https://datatracker.ietf.org/doc/html/rfc2018) · [Wireshark TCP analysis](https://www.wireshark.org/docs/wsug_html_chunked/ChAdvTCPAnalysis.html)

</details>

[Tricky ↑](#tricky)

## N514

**Is a bigger receive window always enough to make a download faster?**

**Given** — The path has 100 ms RTT. The effective receive window is 64 KiB. The congestion window and application supply are initially sufficient.

<details><summary>P1 · Prediction and explanation</summary>

At that window the simple upper bound is about 655,360 bytes per second, roughly 5.24 Mbit/s. A bigger window can help if that limit is binding. Once the sender, path or application becomes the bottleneck, more buffer space may only consume memory. I’d confirm the effective scaled value and measure actual throughput before changing anything.

**Follow-up — Would cutting the RTT in half change that bound?**

With the same window and assumptions it would roughly double.

Documentation-based · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293) · [RFC 5681](https://datatracker.ietf.org/doc/html/rfc5681) · [RFC 7323](https://datatracker.ietf.org/doc/html/rfc7323)

</details>

[Tricky ↑](#tricky)

## N515

**Is a router dropping 80 percent of user traffic if its trace line shows 80 percent loss?**

**Given** — An intermediate hop replies once in five samples. Every subsequent hop and the service respond on every sample.

<details><summary>P1 · Prediction and explanation</summary>

I’d suspect control-response rate limiting or differences in how those probes return. The later replies show packets continued beyond that point during the test. I’d compare application errors, latency and loss at the destination before escalating a forwarding problem. Five samples are weak evidence, and different flows may traverse different paths.

**Follow-up — When would it become more concerning?**

Persistent loss also visible downstream and in user traffic would justify a focused path investigation.

Documentation-based · [RFC 791](https://datatracker.ietf.org/doc/html/rfc791) · [RFC 792](https://datatracker.ietf.org/doc/html/rfc792) · [ping(8)](https://man7.org/linux/man-pages/man8/ping.8.html) · [traceroute(8)](https://man7.org/linux/man-pages/man8/traceroute.8.html)

</details>

[Tricky ↑](#tricky)

## N516

**Does dig report failure through its process exit status for every bad DNS answer?**

**Given** — A resolver replies NXDOMAIN. The wrapper records dig exit status zero.

<details><summary>P0 · Prediction and explanation</summary>

No. Dig can complete a DNS exchange and return zero even when the reply says the name doesn’t exist. I’d inspect the DNS response code and expected record type and value. For an automated readiness check I’d prefer a DNS-aware parser with separate results for timeout, negative answers and malformed data. Process success alone is too weak.

**Follow-up — Would a NOERROR response guarantee an IPv4 address?**

No. The owner can exist without the requested A record.

Documentation-based · [RFC 1035](https://datatracker.ietf.org/doc/html/rfc1035) · [BIND dig](https://bind9.readthedocs.io/en/latest/manpages.html) · [RFC 2308](https://datatracker.ietf.org/doc/html/rfc2308)

</details>

[Tricky ↑](#tricky)

## N517

**Does lowering TTL now force existing resolvers to refresh sooner?**

**Given** — A resolver cached the previous answer at 10:00 for 3,600 seconds. The owner lowers the authoritative TTL at 10:05.

<details><summary>P1 · Prediction and explanation</summary>

Normally the resolver can continue using its cached answer until around 11:00. The new TTL affects responses learned after the change. I’d lower it at least one old cache window before the planned cutover and keep the previous endpoint healthy. Application caches and pooled connections can extend the transition even after DNS converges.

**Follow-up — What if the old answer was NXDOMAIN?**

I’d review the separate negative-cache lifetime.

Documentation-based · [RFC 2308](https://datatracker.ietf.org/doc/html/rfc2308) · [RFC 1035](https://datatracker.ietf.org/doc/html/rfc1035) · [RFC 1034](https://datatracker.ietf.org/doc/html/rfc1034)

</details>

[Tricky ↑](#tricky)

## N518

**Can a DNS answer with the AA flag still be wrong for your application?**

**Given** — An authoritative response contains an address from the production public zone. The failing client is in a test VPC.

<details><summary>P1 · Prediction and explanation</summary>

Yes. The flag indicates authority for the relevant name in that response. It does not establish that the client should use that particular DNS view or that the configured record is correct. I’d compare the intended private zone, application resolver and deployment inventory. A perfectly authoritative public result can still be the wrong endpoint for this environment.

**Follow-up — Does AA prove DNSSEC validation?**

No. Authority and validation are different properties.

Documentation-based · [RFC 1035](https://datatracker.ietf.org/doc/html/rfc1035) · [RFC 1034](https://datatracker.ietf.org/doc/html/rfc1034) · [BIND dig](https://bind9.readthedocs.io/en/latest/manpages.html)

</details>

[Tricky ↑](#tricky)

## N519

**Does a 90/10 weighted DNS configuration guarantee 100 out of 1,000 requests hit the canary?**

**Given** — A few large recursive resolvers serve most users. Clients reuse connections for several minutes.

<details><summary>P1 · Prediction and explanation</summary>

No. The weights affect eligible DNS answer selection. A single answer can be reused by many clients, and one persistent connection can carry many requests. The observed share can deviate substantially at small sample sizes. I’d measure actual traffic and errors at both backends. For request-level control I’d consider an appropriate traffic-routing layer.

**Follow-up — What if the low-weight destination is unhealthy?**

Health policy can change which records participate. Check the actual routing configuration.

Documentation-based · [DNS weights](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-weighted.html) · [RFC 1035](https://datatracker.ietf.org/doc/html/rfc1035) · [RFC 9112](https://datatracker.ietf.org/doc/html/rfc9112)

</details>

[Tricky ↑](#tricky)

## N520

**Does a DNS alias change the URL that the user sees?**

**Given** — shop.example.test resolves through an alias to edge.example.test. The browser receives HTTP 200 without a redirect.

<details><summary>P1 · Prediction and explanation</summary>

No. Resolution determines where to connect. The original URL still supplies the requested service identity and HTTP authority. The edge must serve the original name under a valid certificate. I’d use an HTTP redirect only if I want clients to make a new request to another URL. A DNS alias alone won’t repair a canonical-host policy.

**Follow-up — What name should the browser validate?**

The intended reference identity for shop.example.test, unless a new URL is deliberately selected.

Documentation-based · [RFC 9499](https://datatracker.ietf.org/doc/html/rfc9499) · [RFC 1035](https://datatracker.ietf.org/doc/html/rfc1035) · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [Alias records](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-choosing-alias-non-alias.html) · [RFC 9525](https://datatracker.ietf.org/doc/html/rfc9525)

</details>

[Tricky ↑](#tricky)

## N521

**Does a 504 mean the caller’s deadline expired first?**

**Given** — The gateway returns a 504 at 8 seconds. The caller was configured to wait 15 seconds.

<details><summary>P0 · Prediction and explanation</summary>

The caller received an HTTP response, so its own 15-second deadline did not expire first in this example. I’d identify the gateway that generated the 504, then examine its upstream connect and response timers. Another gateway farther downstream could also be the original source. I’d align the request ID with the logs before changing any budgets.

**Follow-up — What if a local tool exits 28 with HTTP 000?**

That suggests its own timeout without a usable response code. Inspect which transfer phase stalled.

Documentation-based · [ALB timeouts](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-load-balancer-attributes.html) · [ALB troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html) · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110)

</details>

[Tricky ↑](#tricky)

## N522

**Can a 304 be the correct answer even after a deployment?**

**Given** — A client revalidates app.css with its previous ETag. Only JavaScript changed in the new deployment.

<details><summary>P1 · Prediction and explanation</summary>

Yes. A conditional request is about the selected representation. An unchanged stylesheet can still have a matching validator after an unrelated release. I’d confirm the cache key, actual file digest and validator policy. A real defect would be a changed representation still carrying a validator that incorrectly permits reuse. I’d test that separately.

**Follow-up — Can a 304 be used to download a missing body?**

No. A client without the stored representation needs a request that obtains the content.

Documentation-based · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [RFC 9111](https://datatracker.ietf.org/doc/html/rfc9111) · [curl](https://curl.se/docs/manpage.html)

</details>

[Tricky ↑](#tricky)

## N523

**Does Cache-Control no-cache forbid the response from being stored?**

**Given** — A proxy stores a response carrying no-cache and revalidates it on every reuse.

<details><summary>P0 · Prediction and explanation</summary>

That behavior can be correct. An unqualified no-cache directive allows storage but requires successful validation before reuse. No-store tells caches not to store the response under the HTTP rules. I’d inspect the CDN’s effective policy too, especially any configured minimum TTL. For sensitive data I’d test the real path with separate synthetic identities.

**Follow-up — Is private equivalent to no-store?**

No. Private limits shared-cache storage while allowing a private cache under applicable rules.

Documentation-based · [RFC 9111](https://datatracker.ietf.org/doc/html/rfc9111) · [CloudFront cache keys](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/understanding-the-cache-key.html) · [CloudFront expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html)

</details>

[Tricky ↑](#tricky)

## N524

**Can a browser show a CORS error after the server already created a record?**

**Given** — A simple cross-origin fetch with a form-encoded body reaches the API. The response lacks the required access-control header.

<details><summary>P1 · Prediction and explanation</summary>

Yes. A browser can send the request and then restrict script access to its response. That differs from a failed preflight that prevented the intended request. I’d check the browser timeline and server-side request state before letting the user retry. The API still needs appropriate authorization and protections against unwanted cross-site requests.

**Follow-up — How would a JSON request with custom headers differ?**

It commonly triggers a preflight, so the actual write may never be sent.

Documentation-based · [CORS protocol](https://fetch.spec.whatwg.org/) · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110)

</details>

[Tricky ↑](#tricky)

## N525

**Does a wildcard certificate for `*.example.test` cover every name below example.test?**

**Given** — The listener serves api.example.test, example.test and blue.api.example.test with only that wildcard SAN.

<details><summary>P0 · Prediction and explanation</summary>

Only api.example.test matches the single wildcard label under ordinary service identity rules. The apex has no extra label and blue.api has two. I’d inspect the actual served SAN list with the intended SNI value, then deploy a valid identity covering the required names. I’d keep hostname verification enabled throughout the change.

**Follow-up — Could the same certificate cover all three?**

Yes, with appropriate additional explicit SAN entries and a suitable trust chain.

Documentation-based · [RFC 9525](https://datatracker.ietf.org/doc/html/rfc9525) · [RFC 8446](https://datatracker.ietf.org/doc/html/rfc8446) · [ALB certificates](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/https-listener-certificates.html)

</details>

[Tricky ↑](#tricky)

## N526

**If every registered ALB target is unhealthy, is zero traffic guaranteed?**

**Given** — A deployment deliberately makes every target fail its readiness check to stop writes.

<details><summary>P1 · Prediction and explanation</summary>

No. When the group has only unhealthy registered targets, the ALB can fail open and route to them. I wouldn’t rely on failing health checks as a maintenance barrier. I’d use an explicit maintenance response or a controlled application write guard and verify actual traffic, while retaining a recovery path. An empty group is a different condition.

**Follow-up — What if only one target is unhealthy?**

Under normal settings with sufficient healthy targets, the failing target is excluded once the health threshold is reached.

Documentation-based · [ALB health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [ALB troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html) · [ALB targets](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-target-groups.html)

</details>

[Tricky ↑](#tricky)

## N527

**Will removing a security group rule always disconnect an existing client immediately?**

**Given** — A long-lived session survives a rule removal. New sessions fail.

<details><summary>P1 · Prediction and explanation</summary>

Existing tracked flows can continue under AWS connection-tracking behavior. I’d distinguish that session from fresh attempts and confirm the interface and security groups involved. If immediate containment is required, I’d coordinate an approved incident procedure that accounts for existing connections, other paths and management access. I’d avoid using one still-open connection to judge the new admission policy.

**Follow-up — Do all flows behave identically?**

No. AWS documents tracked and untracked cases. The effective rule combination matters.

Documentation-based · [AWS security groups](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html) · [Security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html) · [VPC security group tracking](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/security-group-connection-tracking.html)

</details>

[Tricky ↑](#tricky)

## N528

**Can you infer zero traffic from an empty VPC Flow Log search?**

**Given** — The search filters one interface and one minute. The client’s clock is two minutes ahead.

<details><summary>P1 · Prediction and explanation</summary>

No. I’d check the actual interface, direction, translation point, aggregation window, timestamp alignment, log filter and delivery delay. Some traffic is excluded and records can be skipped. I’d search the correct bounded window using a known successful control flow before deciding a missing record is meaningful. I’d compare independent endpoint evidence too.

**Follow-up — What does SKIPDATA tell you?**

Some flow records were skipped during the interval. It is not evidence that the application sent no traffic.

Documentation-based · [VPC Flow Logs](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs.html) · [Flow record fields](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html) · [Flow Log limits](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs-limitations.html)

</details>

[Tricky ↑](#tricky)

## N529

**Does an EndpointSlice with two addresses prove there are two ready backends?**

**Given** — One endpoint is terminating. Another is present but marked unready. The Service has a valid ClusterIP.

<details><summary>P1 · Prediction and explanation</summary>

No. Addresses alone don’t establish readiness or eligibility. I’d inspect the ready, serving and terminating conditions along with the Service’s publish and traffic policies. Then I’d check what the proxy is routing and whether the workload is listening on the expected port. A stable virtual address can outlive every working backend.

**Follow-up — Can a terminating endpoint still serve?**

It may still be serving during drain. Actual use depends on the implementation and traffic policy.

Documentation-based · [Kubernetes Services](https://kubernetes.io/docs/concepts/services-networking/service/) · [EndpointSlices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/) · [Kubernetes DNS](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/)

</details>

[Tricky ↑](#tricky)

## N530

**Do 100 simultaneous HTTP requests require 100 TCP connections?**

**Given** — A dashboard shows one busy HTTP/2 session and 100 overlapping requests. Another client uses HTTP/3.

<details><summary>P2 · Prediction and explanation</summary>

No. HTTP/2 can multiplex many streams over one TCP connection within negotiated limits. HTTP/3 carries streams over QUIC instead of TCP. I’d compare active streams, connection limits and the gateway’s upstream connection policy before translating request volume into socket capacity. A proxy can expose one client connection while opening several backend connections.

**Follow-up — What changes for HTTP/1.1 without pipelining?**

Concurrent outstanding requests normally need separate connections on that hop.

Documentation-based · [RFC 9000](https://datatracker.ietf.org/doc/html/rfc9000) · [RFC 9113](https://datatracker.ietf.org/doc/html/rfc9113) · [RFC 9114](https://datatracker.ietf.org/doc/html/rfc9114)

</details>

[Tricky ↑](#tricky)

## Labs

Use synthetic evidence or a disposable local fixture. No live infrastructure is required. Name your expected observation before you test it. The labs and follow-ups are excluded from the primary question count.

## A · Route selection

Given a default route via A, 10.0.0.0/8 via B and 10.4.0.0/16 via C, predict the path to 10.4.7.9 and 10.5.1.1. Assume one ordinary routing table.

<details><summary>Check</summary>

C and B respectively. Explain the longest matching prefix before considering a default.

</details>

## B · Separate two kinds of success

On an isolated local test service, arrange a healthy route returning 200 and an unavailable route returning 503. **P** Request each once with curl using a short deadline and collect both the HTTP status and process exit status.

**Pass** if your deployment gate accepts the healthy route and rejects the other even when both transfers complete. Add a redirect case and explain the allowed response contract.

## C · VPC return path

A client uses source port 49160 to call a service on TCP 443 in another subnet. Draw the four subnet ACL checks and annotate the destination port in each direction. Assume the VPC routes are present.

<details><summary>Check</summary>

Client outbound and service inbound need the forward path to 443. Service outbound and client inbound need the return path to 49160 for this connection. Derive the real client port range from its environment. Also evaluate stateful security groups.

</details>

## D · Plan a two-zone rollout

An AWS VPC has a free 10.0.8.0/24 range. Each of two zones needs 42 service interfaces and 20 extra addresses during a deployment. Assume standard AWS subnet reservations and no other consumers. Propose disjoint subnets and decide whether an additional pair of public subnets fits.

<details><summary>Check the reasoning</summary>

A /26 provides 59 assignable addresses, three short of the peak. Two /25s starting at .0 and .128 provide 123 each and consume the entire /24. I’d request additional planned space for public subnets or revise the capacity assumptions. I’d also model what happens if one zone fails.

</details>

**Pass** if you give both ranges, explain why spare addresses inside a subnet cannot form a new overlapping subnet and distinguish peak from steady allocation. [Capacity question](networking-concepts.md#n209).

## E · Diagnose a slow HTTPS request

Use these illustrative milestones for a fresh, direct HTTPS GET without redirects. All values are cumulative seconds.

| Milestone | Slow | Control |
| --- | --- | --- |
| Name resolved | 0.010 | 0.010 |
| TCP connected | 0.030 | 0.030 |
| TLS complete | 0.080 | 0.080 |
| First byte | 1.800 | 0.180 |
| Complete | 1.830 | 0.210 |

<details><summary>Answer</summary>

Both have 20 ms between name resolution and TCP connection, 50 ms of additional TLS setup and 30 ms after the first byte. The interval from TLS completion to first byte grew from 100 ms to 1,720 ms. Align the gateway’s upstream connect and response metrics with the application trace. This interval includes request transfer and queuing as well as backend processing.

</details>

**Pass** if you locate the 1,620 ms difference, identify a competing cause and explain how connection reuse changes the calculation. [Timing guide](../cheatsheets/networking.md#work-down-the-path).

## F · Keep the hostname constant

**P** In an isolated loopback lab, use a test HTTPS server whose certificate names only api.example.test. Trust that fixture only for the test process. Route both api.example.test and other.example.test to this same local endpoint using a per-request mapping. Keep verification enabled.

Predict the results for the correct name with the test trust, the wrong name with that trust, the wrong name plus an HTTP Host override and the correct name without the test trust.

<details><summary>Observed local results</summary>

The valid case produced HTTP 200. The other three returned curl exit 60 without an HTTP status. An HTTP header cannot repair the TLS identity checked earlier. A correct name also needs a trusted chain.

</details>

**Pass** if you can distinguish the two reasons for the same exit code without disabling verification. [TLS case](#n404).

## G · Find the missing return path

A private database at 10.42.8.19 receives traffic from a newly scaled worker group. The remote route table has a return route for 10.8.1.0/24 through peering, no matching wider route and no entry for 10.8.2.0/24. Worker 10.8.1.20 succeeds. Worker 10.8.2.20 times out. Both resolve the same address.

<details><summary>Change one fact</summary>

First identify the absent return prefix. Now assume both workers can establish TCP, and the second gets a database login error. Shift to identity, endpoint and database access evidence before suggesting another route change.

</details>

**Pass** if you check the real associations and both directions, propose a narrowly scoped correction and verify an approved read from each subnet. [Case N408](#n408).

## H · Read the packets without collecting any

You have these synthetic observations for one connection. Clocks are synchronized and the two points observe the same untranslated flow.

| Time | Client | Server |
| --- | --- | --- |
| 0 s | SYN out | SYN in, SYN-ACK out |
| 1 s | SYN out | SYN in, SYN-ACK out |
| 3 s | SYN out | SYN in, SYN-ACK out |

<details><summary>Reasoning</summary>

There is no observed SYN-ACK at the client. That narrows the issue to a return-path or observation gap. Check capture drops, timestamp and tuple correlation first. Next inspect the return route and an authorized intermediate observation. The data does not name a failing firewall.

</details>

**Pass** if you can explain why no TLS conclusion follows and how a terminating proxy would change the correlation. [Case N434](#n434).

## I · Give a 90-second incident answer

A new deployment has green local checks but fails at the load balancer. Answer as if you own incident coordination. After 45 seconds, add that targets return 404 only when the health check uses its target-IP host header.

**Pass** if you preserve healthy capacity, distinguish response-code mismatch from timeout, compare virtual-host routing and name a rollback trigger. Finish with a request through the real entry point and a state check across zones. [Compare the STAR response](#n417) · [Score yourself](../practice/mock-interviews.md).

[Home](../README.md) · [Concepts](../interview-questions/networking-concepts.md) · [Scenarios and tricky](../interview-questions/networking-scenarios-and-tricky.md) · [Debug](../cheatsheets/networking.md) · [Speaking guide](../SPEAKING.md)
