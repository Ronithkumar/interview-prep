# AWS VPC · 31 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/aws-vpc.md) · [Concepts](aws-vpc.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Routing, NAT, IPv4 and IPv6](#topic-1) · 12 questions · [Scenarios](#vpc401) / [Tricky questions](#vpc501)
- [2. Security and capacity](#topic-2) · 7 questions · [Scenarios](#vpc405) / [Tricky questions](#vpc503)
- [3. Endpoints and DNS](#topic-3) · 5 questions · [Scenarios](#vpc407) / [Tricky questions](#vpc508)
- [4. Peering and transit networking](#topic-4) · 3 questions · [Scenarios](#vpc409) / [Tricky questions](#vpc507)
- [5. Evidence and verification](#topic-5) · 4 questions · [Scenarios](#vpc412) / [Tricky questions](#vpc506)

<a name="topic-1"></a>
## 1. Routing, NAT, IPv4 and IPv6

**Scenarios**

<a name="vpc401"></a>
### 1. Private builds cannot download dependencies. What next?

**Situation and task**

Private build workers fail to retrieve approved dependencies; scope the exact build, source subnet and time.

**Action**

I’d separate DNS from connection failures, compare working and failing route associations, check NAT state and return ACLs, then correct the confirmed route regression. I would also trace a known approved dependency host from the build ENI, inspect the actual default and any more-specific route, and verify the selected NAT mode. For zonal NAT I check public NAT subnet IGW path and both ACL directions. I do not attach public IPs as a shortcut.

**Result to verify**

I’d repeat the approved download and verify the original isolation policy.

**Rollback boundary**

I’d restore the saved association if other destinations lose reachability and keep the subnet private.

**Follow-up — What if DNS works but TCP times out?**

Trace actual destination IP route, NAT, return controls and the remote endpoint.

**Prevent recurrence**

I’d test egress per subnet after network changes.

[Commands and interpretation](../cheatsheets/aws-vpc.md#case-vpc401)

*References:* P0 · Original scenario · [vpc nat gateway](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html) · [nat gateway troubleshooting](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-troubleshooting.html) · [subnet route tables](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html) · [vpc network acls](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [vpc dns](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-dns.html) · [describe route tables](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-route-tables.html)

<a name="vpc402"></a>
### 2. An EC2 instance has a public IP but SSH times out. How do you investigate?

**Situation and task**

The same authorized client previously reached this single instance; capture client public IP and timestamp.

**Action**

Compare attached ENI address and groups, effective subnet route to IGW, and both ACL directions. Then check host service/firewall through an existing administrative channel. I keep SSH scoped to the approved source.

**Result to verify**

Retest from intended client and verify an unapproved source is denied.

**Rollback boundary**

Restore the last narrow rule or association if the change causes loss of access; use authorized recovery channel.

**Follow-up — Would an incorrect SSH key cause a timeout?**

Usually no; key failures generally occur after the TCP handshake.

**Prevent recurrence**

Add a secure administrative path and a configuration check for SSH exposure.

[Commands and interpretation](../cheatsheets/aws-vpc.md#case-vpc402)

*References:* P0 · Original scenario · [VPC_Internet_Gateway](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html) · [security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html) · [vpc network acls](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [using eni](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-eni.html) · [describe network interfaces](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-network-interfaces.html)

<a name="vpc403"></a>
### 3. Only one AZ's application tier cannot reach the internet. What next?

**Situation and task**

One zone reports dependency errors while the other serves normally.

**Action**

Compare the two source ENIs and effective routes, ACLs, DNS and NAT availability mode. For zonal NAT confirm the selected gateway and its public subnet; for regional NAT check coverage/expansion status. Shift workloads only under approved incident controls.

**Result to verify**

Verify approved requests and negative inbound tests in both zones.

**Rollback boundary**

Restore previous route or workload distribution if canary fails.

**Follow-up — Would using one zonal NAT for all zones solve availability?**

No; it concentrates dependency on one zone.

**Prevent recurrence**

Use zone-specific egress probes and record NAT mode and availability.

[Commands and interpretation](../cheatsheets/aws-vpc.md#case-vpc403)

*References:* P0 · Original scenario · [nat gateways regional](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html) · [nat gateway basics](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html) · [subnet route tables](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html) · [vpc network acls](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [describe nat gateways](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-nat-gateways.html)

<a name="vpc404"></a>
### 4. A route appears correct but a particular destination still times out.

**Situation and task**

Only a specific internal partner prefix fails after a route change.

**Action**

Inspect effective route table, compare exact destination against all matching prefixes, including any blackhole or propagated routes, and confirm reverse path. Restore the approved narrow route if a change introduced the failure; do not widen default routing.

**Result to verify**

Test the specific partner and another destination that was previously healthy.

**Rollback boundary**

Reinstate the recorded previous matching route rather than editing unrelated prefixes.

**Follow-up — Would a healthy default route override a more-specific blackhole?**

No.

**Prevent recurrence**

Use route diff review and synthetic longest-prefix checks.

[Commands and interpretation](../cheatsheets/aws-vpc.md#case-vpc404)

*References:* P0 · Original scenario · [route tables priority](https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html) · [subnet route tables](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html) · [describe route tables](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-route-tables.html)

<a name="vpc413"></a>
### 5. Traffic failures increase only at peak load through NAT.

**Situation and task**

Requests to one high-volume external destination fail under concurrency.

**Action**

Correlate ErrorPortAllocation and packet drops with timestamps and destination tuple. Check client pool usage and retries; verify destination availability. If exhaustion is confirmed, use approved pooling, address capacity or gateway scaling changes, not global retries.

**Result to verify**

Compare bounded representative load, external response rate and NAT metrics.

**Rollback boundary**

Roll back changed router/address allocation or client settings if error rate or partner allowlists fail.

**Follow-up — Is every packet drop a port exhaustion event?**

No; use appropriate metric and corroborating evidence.

**Prevent recurrence**

Monitor NAT metrics by workload and test planned peak concurrency.

[Commands and interpretation](../cheatsheets/aws-vpc.md#case-vpc413)

*References:* P0 · Original scenario · [metrics dimensions nat gateway](https://docs.aws.amazon.com/vpc/latest/userguide/metrics-dimensions-nat-gateway.html) · [nat gateway troubleshooting](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-troubleshooting.html) · [nat gateway basics](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html) · [nat gateways regional](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html) · [describe nat gateways](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-nat-gateways.html)

<a name="vpc415"></a>
### 6. An IPv4 isolation test passes but the dual-stack workload is reachable over IPv6.

**Situation and task**

A new IPv6 address creates an unexpected reachable path.

**Action**

Check AAAA resolution and real IPv6 path, ::/0 route target and IPv6 SG/ACL rules. If inbound exposure is unintended remove the precise IPv6 exposure or use approved egress-only route, and verify IPv4 policy remains intact.

**Result to verify**

Test allowed IPv6 outbound and denied inbound for both IP families.

**Rollback boundary**

Restore previous IPv6 routing only if necessary for approved service availability; avoid restoring unsafe exposure.

**Follow-up — Does removing the IPv4 IGW route also disable IPv6?**

No.

**Prevent recurrence**

Audit SG/ACL and routing policy per address family.

[Commands and interpretation](../cheatsheets/aws-vpc.md#case-vpc415)

*References:* P0 · Original scenario · [egress only internet gateway](https://docs.aws.amazon.com/vpc/latest/userguide/egress-only-internet-gateway.html) · [VPC_Internet_Gateway](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html) · [security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html) · [vpc network acls](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [describe route tables](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-route-tables.html)

<a name="vpc416"></a>
### 7. A NAT spend spike occurs after adding new subnets.

**Situation and task**

Billing shows a material increase after app scaling, without a known traffic change.

**Action**

Compare existing billing dimensions with NAT processing metrics, egress destinations and AZ placement. Check cross-AZ paths and available endpoint alternatives. Estimate current regional prices; choose a change that maintains redundancy and policy.

**Result to verify**

Verify user paths and cost trend after enough billing data arrives.

**Rollback boundary**

Restore old route if approved egress or performance regresses.

**Follow-up — Can a one-hour metric drop prove a monthly saving?**

No.

**Prevent recurrence**

Include egress architecture and cost forecast in subnet change review.

[Commands and interpretation](../cheatsheets/aws-vpc.md#case-vpc416)

*References:* P0 · Original scenario · [pricing](https://aws.amazon.com/vpc/pricing/) · [nat gateways regional](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html) · [gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html) · [metrics dimensions nat gateway](https://docs.aws.amazon.com/vpc/latest/userguide/metrics-dimensions-nat-gateway.html) · [describe nat gateways](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-nat-gateways.html)

**Tricky questions**

<a name="vpc501"></a>
### 8. Does a NAT gateway accept unsolicited inbound connections to private hosts?

**Interview answer**

No. It supports replies for initiated flows. I’d use a separate approved inbound design. For public traffic that typically means a public load balancer with controlled targets in private subnets, or another approved private service path for internal consumers. NAT is not a substitute for an inbound firewall or service entry point, and I still scope security policy and verify that unsolicited access is denied.

**Follow-up — Can I configure inbound port forwarding on an AWS managed NAT gateway?**

No; use the intended inbound architecture.

*References:* P1 · Documentation-based · [vpc nat gateway](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html) · [VPC_Internet_Gateway](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html)

<a name="vpc502"></a>
### 9. If a subnet auto-assigns public IPs, is it public?

**Interview answer**

Not necessarily. AWS classifies a public subnet by its direct route to an internet gateway. Auto-assigned public addresses are a separate subnet attribute, and even a public subnet can contain resources without public addresses. I verify the effective route, public IP association and traffic controls before making a reachability conclusion.

**Follow-up — Can a public IP alone guarantee SSH reachability?**

No.

*References:* P1 · Documentation-based · [configure subnets](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html) · [VPC_Internet_Gateway](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html)

<a name="vpc509"></a>
### 10. Does a NAT gateway always need a public subnet?

**Interview answer**

No. The traditional zonal public NAT gateway is created in a public subnet and uses an IGW path for public internet egress. Regional public NAT is a managed multi-AZ option with its own route table and no public hosting subnet requirement. A zonal private NAT gateway does not provide public internet egress. I establish availability mode and connectivity type before discussing design.

**Follow-up — Can regional NAT offer private connectivity mode?**

No.

*References:* P1 · Documentation-based · [nat gateways regional](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html) · [vpc nat gateway](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html)

<a name="vpc512"></a>
### 11. Does a VPC route table use the first row in the console?

**Interview answer**

No. The displayed ordering is not the selection rule. AWS ordinarily chooses the longest matching destination prefix and applies additional priority rules for equal prefix lengths and target types. I evaluate the actual destination and selected route state, then the return route and policies rather than assuming the first row wins.

**Follow-up — Can a more-specific blackhole break one service but not all internet access?**

Yes.

*References:* P1 · Documentation-based · [route tables priority](https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html)

<a name="vpc513"></a>
### 12. Does an IPv4-only security group rule also allow IPv6 traffic?

**Interview answer**

No. IPv4 and IPv6 addresses and routes must be considered separately. A dual-stack workload can behave differently for each family, including different DNS answers and internet paths. I check the actual family used by the client and verify the equivalent allowed or denied flows in both families.

**Follow-up — Does 0.0.0.0/0 cover ::/0?**

No.

*References:* P1 · Documentation-based · [security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html) · [egress only internet gateway](https://docs.aws.amazon.com/vpc/latest/userguide/egress-only-internet-gateway.html)

<a name="topic-2"></a>
## 2. Security and capacity

**Scenarios**

<a name="vpc405"></a>
### 13. A new network ACL change broke HTTPS return traffic.

**Situation and task**

Outbound requests start timing out after an ACL rollout.

**Action**

Compare source and destination ports in recorded flow metadata. Inspect both ACL directions and ordered rule numbers; restore only the approved source and destination ephemeral return range for the affected path. Do not assume browser port 443 is the return destination port.

**Result to verify**

Test a new HTTPS connection and negative disallowed traffic.

**Rollback boundary**

Revert the ACL association or changed numbered rule to the saved state.

**Follow-up — Does an SG need a matching ephemeral return rule for tracked connections?**

No; SGs are stateful.

**Prevent recurrence**

Review ACL ordering and client OS/NAT ephemeral ranges before deployment.

[Commands and interpretation](../cheatsheets/aws-vpc.md#case-vpc405)

*References:* P0 · Original scenario · [nacl rules](https://docs.aws.amazon.com/vpc/latest/userguide/nacl-rules.html) · [vpc network acls](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html) · [describe network acls](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-network-acls.html)

<a name="vpc406"></a>
### 14. An application cannot connect to a private database after deployment.

**Situation and task**

New app instances time out connecting to the existing database.

**Action**

Resolve approved DB hostname from the workload; compare source ENI/Security Group with the working version. Inspect DB inbound rule, app outbound rule, ACLs and route back before escalating to database listener/health. Fix the exact app identity or port mismatch.

**Result to verify**

Run a non-destructive database health operation from the new app and confirm external test fails.

**Rollback boundary**

Switch back to previous tested deployment or restore the narrow approved rule.

**Follow-up — Why prefer an app SG reference over individual app IPs?**

It adapts to changing app ENI addresses within supported referencing conditions.

**Prevent recurrence**

Use SG references and integration smoke tests on deployment.

[Commands and interpretation](../cheatsheets/aws-vpc.md#case-vpc406)

*References:* P0 · Original scenario · [security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html) · [vpc network acls](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [subnet route tables](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html) · [using eni](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-eni.html) · [describe security groups](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-security-groups.html)

<a name="vpc414"></a>
### 15. A new deployment fails because a subnet has no free IPs.

**Situation and task**

Auto scaling or a managed service cannot allocate additional interfaces.

**Action**

Check AvailableIpAddressCount and identify ENIs and burst demand. Avoid deleting unknown managed ENIs. Select a planned larger compatible subnet or temporarily reduce deployment surge only if operationally safe. Coordinate workload movement with owners.

**Result to verify**

Verify allocation succeeds, capacity is adequate and application paths function.

**Rollback boundary**

Restore last deployment strategy and placement if migration fails.

**Follow-up — Can you simply resize an existing subnet?**

No; plan new subnet and migration.

**Prevent recurrence**

Reserve IP headroom for scaling and rolling deployments; add alarms/checks for address pressure.

[Commands and interpretation](../cheatsheets/aws-vpc.md#case-vpc414)

*References:* P0 · Original scenario · [subnet sizing](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html) · [using eni](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-eni.html) · [vpc cidr blocks](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-cidr-blocks.html) · [describe subnets](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-subnets.html)

**Tricky questions**

<a name="vpc503"></a>
### 16. Can a subnet belong to two Availability Zones?

**Interview answer**

No. Each subnet belongs to one AZ. Multi-AZ architecture requires separate subnets in distinct zones and workloads placed across them. I also check dependencies like endpoint placement and classic zonal NAT egress to ensure a second subnet actually adds fault tolerance.

**Follow-up — Can a VPC include subnets in multiple zones?**

Yes.

*References:* P1 · Documentation-based · [configure subnets](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html)

<a name="vpc504"></a>
### 17. A security group has two conflicting attached policies: one allows and another does not. What happens?

**Interview answer**

Attached SGs aggregate allow rules. A group with no match isn't an explicit deny; another attached group that allows the traffic can permit it. I examine the entire attachment set and avoid attaching a broadly permissive group to a restricted resource. Other controls such as ACLs and the host firewall still apply.

**Follow-up — Can an SG explicitly deny a source?**

No.

*References:* P1 · Documentation-based · [security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html)

<a name="vpc505"></a>
### 18. Does a NACL allow response packets automatically?

**Interview answer**

No, it is stateless, unlike a security group. For a client connecting to a service, I determine the service destination port and source ephemeral port and ensure return traffic matches an allowed rule. The ephemeral range depends on client and translation components. I don't remove the whole ACL simply to diagnose a missing return rule.

**Follow-up — Which ACL rule is considered first?**

The lowest-numbered matching rule.

*References:* P1 · Documentation-based · [vpc network acls](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [nacl rules](https://docs.aws.amazon.com/vpc/latest/userguide/nacl-rules.html)

<a name="vpc510"></a>
### 19. Is a /28 AWS subnet sufficient for sixteen application interfaces?

**Interview answer**

No for typical AWS subnets. Sixteen total IPv4 addresses minus the five reservations leaves eleven assignable. That number also includes any ENIs allocated by the application and AWS-managed services. I leave spare capacity for rolling updates and extra endpoints rather than designing right up to the maximum.

**Follow-up — What happens at /27?**

Thirty-two total, twenty-seven normally assignable.

*References:* P1 · Documentation-based · [subnet sizing](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html)

<a name="topic-3"></a>
## 3. Endpoints and DNS

**Scenarios**

<a name="vpc407"></a>
### 20. S3 calls fail in an isolated subnet after removing a NAT route.

**Situation and task**

A worker used internet egress previously; intended target is regional S3.

**Action**

Confirm destination and Region, gateway endpoint association with the effective route table, service prefix and endpoint policy. Check app IAM and bucket policy if receiving AccessDenied. Reintroduce approved private endpoint path rather than public exposure.

**Result to verify**

Perform an authorized read of a dedicated test object and verify disallowed object remains denied.

**Rollback boundary**

Restore approved earlier route only if documented policy permits; otherwise roll back workload and preserve isolation.

**Follow-up — Would the S3 gateway endpoint cover arbitrary package mirrors?**

No.

**Prevent recurrence**

Add IaC checks for endpoint associations and service dependency inventory.

[Commands and interpretation](../cheatsheets/aws-vpc.md#case-vpc407)

*References:* P0 · Original scenario · [gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html) · [vpc endpoints access](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-access.html) · [subnet route tables](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html) · [describe vpc endpoints](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-vpc-endpoints.html)

<a name="vpc408"></a>
### 21. An interface endpoint exists but calls still time out.

**Situation and task**

Private client cannot reach a supported API, while endpoint is marked available.

**Action**

Resolve the standard service hostname in the VPC and verify addresses against endpoint ENIs. Check private DNS configuration, subnet placement, endpoint SG ingress from source and source egress. If it responds with an authorization error, inspect the applicable policies before route changes.

**Result to verify**

Run a permitted read-only API request from the same client, and confirm prohibited access remains blocked.

**Rollback boundary**

Revert private DNS or security change only to previously approved behavior; keep original endpoint available during diagnosis.

**Follow-up — Does available state prove endpoint client access?**

No.

**Prevent recurrence**

Record service-specific endpoint configuration and source SG references.

[Commands and interpretation](../cheatsheets/aws-vpc.md#case-vpc408)

*References:* P0 · Original scenario · [create interface endpoint](https://docs.aws.amazon.com/vpc/latest/privatelink/create-interface-endpoint.html) · [vpc dns](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-dns.html) · [vpc endpoints access](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-access.html) · [flow log records](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html) · [describe vpc endpoints](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-vpc-endpoints.html)

<a name="vpc411"></a>
### 22. Private DNS name works from one VPC but not another.

**Situation and task**

The same internal hostname resolves in VPC A but returns NXDOMAIN in VPC B.

**Action**

Check the exact queried name, client resolver, VPC DNS support and hosted-zone association. Compare resolver rules and private DNS behavior. Fix the missing approved association or forwarding record rather than publishing a private name globally.

**Result to verify**

Resolve from both intended locations, perform approved service request and confirm outside visibility remains restricted.

**Rollback boundary**

Remove unintended association or restore previous resolver rule if resolution regresses.

**Follow-up — Do SGs block Amazon-provided DNS requests directly?**

No; use supported DNS filtering mechanisms where required.

**Prevent recurrence**

Test resolution from each consumer network in DNS change review.

[Commands and interpretation](../cheatsheets/aws-vpc.md#case-vpc411)

*References:* P0 · Original scenario · [vpc dns](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-dns.html) · [resolver](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver.html) · [hosted zones private](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-private.html) · [vpc dns updating](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-dns-updating.html) · [describe vpc attribute](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-vpc-attribute.html)

**Tricky questions**

<a name="vpc508"></a>
### 23. Are VPC endpoints enough to make S3 or other APIs accessible?

**Interview answer**

No. Endpoints provide the network path for supported services, not blanket permission. The source route or private DNS has to lead there and, for an interface endpoint, SG and ACL rules must allow access. IAM identity, resource policies and endpoint policies where supported still determine whether an API action is permitted.

**Follow-up — Does a gateway endpoint cover all AWS services?**

No, S3 and DynamoDB.

*References:* P1 · Documentation-based · [vpc endpoints access](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-access.html) · [gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html) · [create interface endpoint](https://docs.aws.amazon.com/vpc/latest/privatelink/create-interface-endpoint.html)

<a name="vpc511"></a>
### 24. Does an endpoint security group affect gateway endpoint traffic?

**Interview answer**

A gateway endpoint itself has no endpoint ENI security group. It relies on routes and relevant policies, with client SG and network ACL still relevant. An interface endpoint has ENIs with SGs that must allow client traffic. I identify endpoint type before checking controls; otherwise it is easy to troubleshoot a component that does not exist.

**Follow-up — Do gateway endpoints add service routes?**

Yes, for associated route tables.

*References:* P1 · Documentation-based · [gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html) · [create interface endpoint](https://docs.aws.amazon.com/vpc/latest/privatelink/create-interface-endpoint.html)

<a name="topic-4"></a>
## 4. Peering and transit networking

**Scenarios**

<a name="vpc409"></a>
### 25. VPC peering is active but services cannot communicate.

**Situation and task**

Two teams report different results for cross-VPC calls after approval.

**Action**

Check overlapping CIDRs, the peering connection state, exact subnet route tables on both sides, peer source address/SG reference support, ACLs and listener. Correct the confirmed route or policy gap only in the intended path.

**Result to verify**

Test from both approved source networks and verify a prohibited source remains denied.

**Rollback boundary**

Restore prior route or SG rule if unrelated reachability changes.

**Follow-up — Does peering automatically share an internet gateway?**

No; peering is not an edge-to-edge transit path.

**Prevent recurrence**

Keep bidirectional route matrix and validate before accepting connections.

[Commands and interpretation](../cheatsheets/aws-vpc.md#case-vpc409)

*References:* P0 · Original scenario · [what is vpc peering](https://docs.aws.amazon.com/vpc/latest/peering/what-is-vpc-peering.html) · [vpc peering basics](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html) · [subnet route tables](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html) · [security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html) · [describe vpc peering connections](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-vpc-peering-connections.html)

<a name="vpc410"></a>
### 26. Spoke A can reach the hub but not spoke B through Transit Gateway.

**Situation and task**

The intended spoke-to-spoke path does not work though each spoke attachment exists.

**Action**

Check VPC route table target and attachment subnet coverage, then TGW ingress attachment association and matching destination route or propagation, and reverse route. Check intended segmentation rules before enabling reachability.

**Result to verify**

Test intended A–B service and confirm isolated spokes cannot communicate.

**Rollback boundary**

Restore previous TGW table association or route if unintended networks become reachable.

**Follow-up — Does successful A-to-hub traffic prove B is routable?**

No.

**Prevent recurrence**

Maintain connectivity matrix and review TGW propagation/association changes.

[Commands and interpretation](../cheatsheets/aws-vpc.md#case-vpc410)

*References:* P0 · Original scenario · [what is transit gateway](https://docs.aws.amazon.com/vpc/latest/tgw/what-is-transit-gateway.html) · [tgw route tables](https://docs.aws.amazon.com/vpc/latest/tgw/tgw-route-tables.html) · [subnet route tables](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html) · [describe transit gateway attachments](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-transit-gateway-attachments.html)

**Tricky questions**

<a name="vpc507"></a>
### 27. Can A reach C if A peers with B and B peers with C?

**Interview answer**

No, peering is not transitive. I add direct peering where simple and appropriate, or design a shared transit gateway when several networks need hub routing. Even then I need explicit permitted routes and traffic policies; routes should not violate isolation requirements.

**Follow-up — Can I use a peer VPC's NAT or IGW as my internet gateway?**

Not through ordinary VPC peering.

*References:* P1 · Documentation-based · [vpc peering basics](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html) · [what is vpc peering](https://docs.aws.amazon.com/vpc/latest/peering/what-is-vpc-peering.html)

<a name="topic-5"></a>
## 5. Evidence and verification

**Scenarios**

<a name="vpc412"></a>
### 28. Flow logs show REJECT on one ENI during an incident. What next?

**Situation and task**

Logs contain records for the exact time and flow tuple; the application timed out.

**Action**

Confirm direction and interface, then compare SG permits, subnet ACL first matching rule and connection context. Because REJECT does not identify the precise rule, inspect config and compare a working path. Keep changes minimal and evidence-linked.

**Result to verify**

Repeat the request; correlate new observations with application success and expected deny behavior.

**Rollback boundary**

Revert the exact rule change if verification or negative tests fail.

**Follow-up — Does an ACCEPT record guarantee the app received the request?**

No.

**Prevent recurrence**

Keep scoped flow log retention and timestamped change history.

[Commands and interpretation](../cheatsheets/aws-vpc.md#case-vpc412)

*References:* P0 · Original scenario · [flow logs](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs.html) · [flow log records](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html) · [flow logs limitations](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs-limitations.html) · [vpc network acls](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html) · [describe flow logs](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-flow-logs.html)

<a name="vpc417"></a>
### 29. Reachability Analyzer reports reachable but your service still fails.

**Situation and task**

A prior analysis reports a supported network path as reachable.

**Action**

Verify model source/destination, protocol, port and time against actual failed call. Check DNS, guest routing/firewall, listener, TLS, application health and logs. A configuration model is evidence, not a live request. Fix the confirmed runtime cause.

**Result to verify**

Repeat authorized live request and confirm application outcome.

**Rollback boundary**

Restore only the changed application or guest configuration if the canary fails.

**Follow-up — Does creating another analysis send actual packets?**

No; a new analysis can incur charges, so use approved scope.

**Prevent recurrence**

Keep both configuration reachability and runtime health tests.

[Commands and interpretation](../cheatsheets/aws-vpc.md#case-vpc417)

*References:* P0 · Original scenario · [what is reachability analyzer](https://docs.aws.amazon.com/vpc/latest/reachability/what-is-reachability-analyzer.html) · [flow logs](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs.html) · [flow log records](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html) · [describe network insights analyses](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-network-insights-analyses.html)

**Tricky questions**

<a name="vpc506"></a>
### 30. Does an ALLOW or ACCEPT flow log prove the application is healthy?

**Interview answer**

No. Flow log metadata records traffic and action for the observed flow, but does not measure HTTP response status, validate a certificate or show the application successfully handled a request. Delivery is best effort and aggregation introduces delay; I correlate the exact tuple and timeframe with application logs and a controlled request.

**Follow-up — Does SKIPDATA mean the network rejected traffic?**

No; it means records were skipped.

*References:* P1 · Documentation-based · [flow log records](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html) · [flow logs limitations](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs-limitations.html)

<a name="vpc514"></a>
### 31. Does a successful Reachability Analyzer result replace runtime testing?

**Interview answer**

No. It analyzes supported AWS network configuration and can identify route or policy blockers, but it doesn't send live traffic. Application process, guest firewall, DNS, TLS and runtime behavior can still fail. I use existing results as one input and verify actual behavior from the approved client.

**Follow-up — Is starting a new analysis necessarily free?**

No; check current pricing and use approved scope.

*References:* P1 · Documentation-based · [what is reachability analyzer](https://docs.aws.amazon.com/vpc/latest/reachability/what-is-reachability-analyzer.html)

## Labs

### Lab 1 — Offline route and ACL reasoning (executed)

Run from the repository root:

```bash
python3 tools/check_vpc_triage.py
```

 Uses synthetic CIDRs and models unique longest-prefix routes, ordered TCP ACL decisions and normal address reservations; equal-prefix routing, full stateful SG processing and real AWS behavior are not simulated.

### Lab 2 — Three-tier design (paper)

Draw two zones with public ALB subnets, private workloads and isolated databases; specify CIDRs, count capacity, identify routing and policies in both directions. Acceptance: only intended paths and sufficient headroom, no cloud provisioning.

### Lab 3 — Private endpoint reasoning (paper)

Draw S3 gateway and API interface endpoints, then inject missing route association and private DNS/SG faults. Acceptance: identify evidence, bounded correction and negative authorization checks. No live AWS calls.

[Home](../README.md) · [Concepts](aws-vpc.md) · [Scenarios and tricky](aws-vpc-scenarios-and-tricky.md) · [Debug](../cheatsheets/aws-vpc.md)
