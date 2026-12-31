# AWS VPC · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/aws-vpc.md) · [Scenarios](../interview-questions/aws-vpc-scenarios-and-tricky.md) · [Safety guide](README.md)

P: all AWS commands are audited describe-only calls; use a designated diagnostic role. First verify `aws sts get-caller-identity --profile lab`, Region and approved account. Set the indicated environment variables in a disposable shell. No resources are created, modified, or deleted. Do not run commands against unapproved accounts or share private network data. Reachability Analyzer execution, new flow log subscriptions, live requests and route changes require separately approved scope and cost review.

## Find the symptom

- [Private builds cannot download dependencies. What next?](#case-vpc401)
- [An EC2 instance has a public IP but SSH times out. How do you investigate?](#case-vpc402)
- [Only one AZ's application tier cannot reach the internet. What next?](#case-vpc403)
- [A route appears correct but a particular destination still times out.](#case-vpc404)
- [A new network ACL change broke HTTPS return traffic.](#case-vpc405)
- [An application cannot connect to a private database after deployment.](#case-vpc406)
- [S3 calls fail in an isolated subnet after removing a NAT route.](#case-vpc407)
- [An interface endpoint exists but calls still time out.](#case-vpc408)
- [VPC peering is active but services cannot communicate.](#case-vpc409)
- [Spoke A can reach the hub but not spoke B through Transit Gateway.](#case-vpc410)
- [Private DNS name works from one VPC but not another.](#case-vpc411)
- [Flow logs show REJECT on one ENI during an incident. What next?](#case-vpc412)
- [Traffic failures increase only at peak load through NAT.](#case-vpc413)
- [A new deployment fails because a subnet has no free IPs.](#case-vpc414)
- [An IPv4 isolation test passes but the dual-stack workload is reachable over IPv6.](#case-vpc415)
- [A NAT spend spike occurs after adding new subnets.](#case-vpc416)
- [Reachability Analyzer reports reachable but your service still fails.](#case-vpc417)

## Case VPC401

[VPC401 · Private builds cannot download dependencies. What next?](../interview-questions/aws-vpc-scenarios-and-tricky.md#vpc401)

**Scope** — Private build workers fail to retrieve approved dependencies; scope the exact build, source subnet and time.

**P · Evidence command**

```bash
aws ec2 describe-route-tables --profile lab --region ap-south-2 --filters "Name=vpc-id,Values=${VPC_ID:?set approved VPC ID}"
```

**Interpret** — Find explicit subnet associations; if absent use main; inspect selected route and state.

**Mitigate · C** — I’d separate DNS from connection failures, compare working and failing route associations, check NAT state and return ACLs, then correct the confirmed route regression. I would also trace a known approved dependency host from the build ENI, inspect the actual default and any more-specific route, and verify the selected NAT mode. For zonal NAT I check public NAT subnet IGW path and both ACL directions. I do not attach public IPs as a shortcut.

**Rollback** — I’d restore the saved association if other destinations lose reachability and keep the subnet private.

**Verify** — I’d repeat the approved download and verify the original isolation policy.

**Prevent** — I’d test egress per subnet after network changes.

[vpc nat gateway](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html) · [nat gateway troubleshooting](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-troubleshooting.html) · [subnet route tables](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html) · [vpc network acls](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [vpc dns](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-dns.html) · [describe route tables](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-route-tables.html)

## Case VPC402

[VPC402 · An EC2 instance has a public IP but SSH times out. How do you investigate?](../interview-questions/aws-vpc-scenarios-and-tricky.md#vpc402)

**Scope** — The same authorized client previously reached this single instance; capture client public IP and timestamp.

**P · Evidence command**

```bash
aws ec2 describe-network-interfaces --profile lab --region ap-south-2 --network-interface-ids "${ENI_ID:?set approved interface ID}"
```

**Interpret** — Check public IP association, exact subnet and group IDs.

**Mitigate · C** — Compare attached ENI address and groups, effective subnet route to IGW, and both ACL directions. Then check host service/firewall through an existing administrative channel. I keep SSH scoped to the approved source.

**Rollback** — Restore the last narrow rule or association if the change causes loss of access; use authorized recovery channel.

**Verify** — Retest from intended client and verify an unapproved source is denied.

**Prevent** — Add a secure administrative path and a configuration check for SSH exposure.

[VPC_Internet_Gateway](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html) · [security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html) · [vpc network acls](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [using eni](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-eni.html) · [describe network interfaces](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-network-interfaces.html)

## Case VPC403

[VPC403 · Only one AZ's application tier cannot reach the internet. What next?](../interview-questions/aws-vpc-scenarios-and-tricky.md#vpc403)

**Scope** — One zone reports dependency errors while the other serves normally.

**P · Evidence command**

```bash
aws ec2 describe-nat-gateways --profile lab --region ap-south-2 --filter "Name=vpc-id,Values=${VPC_ID:?set approved VPC ID}"
```

**Interpret** — Inspect NAT state, connectivity and availability mode, address and subnet where applicable.

**Mitigate · C** — Compare the two source ENIs and effective routes, ACLs, DNS and NAT availability mode. For zonal NAT confirm the selected gateway and its public subnet; for regional NAT check coverage/expansion status. Shift workloads only under approved incident controls.

**Rollback** — Restore previous route or workload distribution if canary fails.

**Verify** — Verify approved requests and negative inbound tests in both zones.

**Prevent** — Use zone-specific egress probes and record NAT mode and availability.

[nat gateways regional](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html) · [nat gateway basics](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html) · [subnet route tables](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html) · [vpc network acls](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [describe nat gateways](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-nat-gateways.html)

## Case VPC404

[VPC404 · A route appears correct but a particular destination still times out.](../interview-questions/aws-vpc-scenarios-and-tricky.md#vpc404)

**Scope** — Only a specific internal partner prefix fails after a route change.

**P · Evidence command**

```bash
aws ec2 describe-route-tables --profile lab --region ap-south-2 --route-table-ids "${RT_ID:?set approved route table ID}"
```

**Interpret** — The longest active or blackhole candidate is important; note equal-prefix rules.

**Mitigate · C** — Inspect effective route table, compare exact destination against all matching prefixes, including any blackhole or propagated routes, and confirm reverse path. Restore the approved narrow route if a change introduced the failure; do not widen default routing.

**Rollback** — Reinstate the recorded previous matching route rather than editing unrelated prefixes.

**Verify** — Test the specific partner and another destination that was previously healthy.

**Prevent** — Use route diff review and synthetic longest-prefix checks.

[route tables priority](https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html) · [subnet route tables](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html) · [describe route tables](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-route-tables.html)

## Case VPC405

[VPC405 · A new network ACL change broke HTTPS return traffic.](../interview-questions/aws-vpc-scenarios-and-tricky.md#vpc405)

**Scope** — Outbound requests start timing out after an ACL rollout.

**P · Evidence command**

```bash
aws ec2 describe-network-acls --profile lab --region ap-south-2 --filters "Name=association.subnet-id,Values=${SUBNET_ID:?set approved subnet ID}"
```

**Interpret** — Check ordered ingress and egress entries, rule action, protocol and port range.

**Mitigate · C** — Compare source and destination ports in recorded flow metadata. Inspect both ACL directions and ordered rule numbers; restore only the approved source and destination ephemeral return range for the affected path. Do not assume browser port 443 is the return destination port.

**Rollback** — Revert the ACL association or changed numbered rule to the saved state.

**Verify** — Test a new HTTPS connection and negative disallowed traffic.

**Prevent** — Review ACL ordering and client OS/NAT ephemeral ranges before deployment.

[nacl rules](https://docs.aws.amazon.com/vpc/latest/userguide/nacl-rules.html) · [vpc network acls](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html) · [describe network acls](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-network-acls.html)

## Case VPC406

[VPC406 · An application cannot connect to a private database after deployment.](../interview-questions/aws-vpc-scenarios-and-tricky.md#vpc406)

**Scope** — New app instances time out connecting to the existing database.

**P · Evidence command**

```bash
aws ec2 describe-security-groups --profile lab --region ap-south-2 --group-ids "${APP_SG:?set app SG}" "${DB_SG:?set database SG}"
```

**Interpret** — Compare intended source group, port and destination; other attached groups may matter.

**Mitigate · C** — Resolve approved DB hostname from the workload; compare source ENI/Security Group with the working version. Inspect DB inbound rule, app outbound rule, ACLs and route back before escalating to database listener/health. Fix the exact app identity or port mismatch.

**Rollback** — Switch back to previous tested deployment or restore the narrow approved rule.

**Verify** — Run a non-destructive database health operation from the new app and confirm external test fails.

**Prevent** — Use SG references and integration smoke tests on deployment.

[security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html) · [vpc network acls](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [subnet route tables](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html) · [using eni](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-eni.html) · [describe security groups](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-security-groups.html)

## Case VPC407

[VPC407 · S3 calls fail in an isolated subnet after removing a NAT route.](../interview-questions/aws-vpc-scenarios-and-tricky.md#vpc407)

**Scope** — A worker used internet egress previously; intended target is regional S3.

**P · Evidence command**

```bash
aws ec2 describe-vpc-endpoints --profile lab --region ap-south-2 --filters "Name=vpc-id,Values=${VPC_ID:?set VPC ID}"
```

**Interpret** — Check endpoint type, state, service and associated route table IDs.

**Mitigate · C** — Confirm destination and Region, gateway endpoint association with the effective route table, service prefix and endpoint policy. Check app IAM and bucket policy if receiving AccessDenied. Reintroduce approved private endpoint path rather than public exposure.

**Rollback** — Restore approved earlier route only if documented policy permits; otherwise roll back workload and preserve isolation.

**Verify** — Perform an authorized read of a dedicated test object and verify disallowed object remains denied.

**Prevent** — Add IaC checks for endpoint associations and service dependency inventory.

[gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html) · [vpc endpoints access](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-access.html) · [subnet route tables](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html) · [describe vpc endpoints](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-vpc-endpoints.html)

## Case VPC408

[VPC408 · An interface endpoint exists but calls still time out.](../interview-questions/aws-vpc-scenarios-and-tricky.md#vpc408)

**Scope** — Private client cannot reach a supported API, while endpoint is marked available.

**P · Evidence command**

```bash
aws ec2 describe-vpc-endpoints --profile lab --region ap-south-2 --vpc-endpoint-ids "${VPCE_ID:?set endpoint ID}"
```

**Interpret** — Look at private DNS, endpoint network interfaces, subnets and group IDs.

**Mitigate · C** — Resolve the standard service hostname in the VPC and verify addresses against endpoint ENIs. Check private DNS configuration, subnet placement, endpoint SG ingress from source and source egress. If it responds with an authorization error, inspect the applicable policies before route changes.

**Rollback** — Revert private DNS or security change only to previously approved behavior; keep original endpoint available during diagnosis.

**Verify** — Run a permitted read-only API request from the same client, and confirm prohibited access remains blocked.

**Prevent** — Record service-specific endpoint configuration and source SG references.

[create interface endpoint](https://docs.aws.amazon.com/vpc/latest/privatelink/create-interface-endpoint.html) · [vpc dns](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-dns.html) · [vpc endpoints access](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-access.html) · [flow log records](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html) · [describe vpc endpoints](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-vpc-endpoints.html)

## Case VPC409

[VPC409 · VPC peering is active but services cannot communicate.](../interview-questions/aws-vpc-scenarios-and-tricky.md#vpc409)

**Scope** — Two teams report different results for cross-VPC calls after approval.

**P · Evidence command**

```bash
aws ec2 describe-vpc-peering-connections --profile lab --region ap-south-2 --vpc-peering-connection-ids "${PCX_ID:?set peering ID}"
```

**Interpret** — Check connection state and requester/accepter CIDRs; inspect actual routes separately.

**Mitigate · C** — Check overlapping CIDRs, the peering connection state, exact subnet route tables on both sides, peer source address/SG reference support, ACLs and listener. Correct the confirmed route or policy gap only in the intended path.

**Rollback** — Restore prior route or SG rule if unrelated reachability changes.

**Verify** — Test from both approved source networks and verify a prohibited source remains denied.

**Prevent** — Keep bidirectional route matrix and validate before accepting connections.

[what is vpc peering](https://docs.aws.amazon.com/vpc/latest/peering/what-is-vpc-peering.html) · [vpc peering basics](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html) · [subnet route tables](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html) · [security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html) · [describe vpc peering connections](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-vpc-peering-connections.html)

## Case VPC410

[VPC410 · Spoke A can reach the hub but not spoke B through Transit Gateway.](../interview-questions/aws-vpc-scenarios-and-tricky.md#vpc410)

**Scope** — The intended spoke-to-spoke path does not work though each spoke attachment exists.

**P · Evidence command**

```bash
aws ec2 describe-transit-gateway-attachments --profile lab --region ap-south-2 --filters "Name=transit-gateway-id,Values=${TGW_ID:?set TGW ID}"
```

**Interpret** — Identify attachment state and route table association; inspect propagation and route search separately.

**Mitigate · C** — Check VPC route table target and attachment subnet coverage, then TGW ingress attachment association and matching destination route or propagation, and reverse route. Check intended segmentation rules before enabling reachability.

**Rollback** — Restore previous TGW table association or route if unintended networks become reachable.

**Verify** — Test intended A–B service and confirm isolated spokes cannot communicate.

**Prevent** — Maintain connectivity matrix and review TGW propagation/association changes.

[what is transit gateway](https://docs.aws.amazon.com/vpc/latest/tgw/what-is-transit-gateway.html) · [tgw route tables](https://docs.aws.amazon.com/vpc/latest/tgw/tgw-route-tables.html) · [subnet route tables](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html) · [describe transit gateway attachments](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-transit-gateway-attachments.html)

## Case VPC411

[VPC411 · Private DNS name works from one VPC but not another.](../interview-questions/aws-vpc-scenarios-and-tricky.md#vpc411)

**Scope** — The same internal hostname resolves in VPC A but returns NXDOMAIN in VPC B.

**P · Evidence command**

```bash
aws ec2 describe-vpc-attribute --profile lab --region ap-south-2 --vpc-id "${VPC_ID:?set VPC ID}" --attribute enableDnsSupport
```

**Interpret** — Check DNS support; separately check enableDnsHostnames, zone associations and resolver path.

**Mitigate · C** — Check the exact queried name, client resolver, VPC DNS support and hosted-zone association. Compare resolver rules and private DNS behavior. Fix the missing approved association or forwarding record rather than publishing a private name globally.

**Rollback** — Remove unintended association or restore previous resolver rule if resolution regresses.

**Verify** — Resolve from both intended locations, perform approved service request and confirm outside visibility remains restricted.

**Prevent** — Test resolution from each consumer network in DNS change review.

[vpc dns](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-dns.html) · [resolver](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver.html) · [hosted zones private](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-private.html) · [vpc dns updating](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-dns-updating.html) · [describe vpc attribute](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-vpc-attribute.html)

## Case VPC412

[VPC412 · Flow logs show REJECT on one ENI during an incident. What next?](../interview-questions/aws-vpc-scenarios-and-tricky.md#vpc412)

**Scope** — Logs contain records for the exact time and flow tuple; the application timed out.

**P · Evidence command**

```bash
aws ec2 describe-flow-logs --profile lab --region ap-south-2 --filter "Name=resource-id,Values=${ENI_ID:?set approved interface ID}"
```

**Interpret** — Identify existing interface logging; subnet/VPC-level subscriptions may cover it as well.

**Mitigate · C** — Confirm direction and interface, then compare SG permits, subnet ACL first matching rule and connection context. Because REJECT does not identify the precise rule, inspect config and compare a working path. Keep changes minimal and evidence-linked.

**Rollback** — Revert the exact rule change if verification or negative tests fail.

**Verify** — Repeat the request; correlate new observations with application success and expected deny behavior.

**Prevent** — Keep scoped flow log retention and timestamped change history.

[flow logs](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs.html) · [flow log records](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html) · [flow logs limitations](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs-limitations.html) · [vpc network acls](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html) · [describe flow logs](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-flow-logs.html)

## Case VPC413

[VPC413 · Traffic failures increase only at peak load through NAT.](../interview-questions/aws-vpc-scenarios-and-tricky.md#vpc413)

**Scope** — Requests to one high-volume external destination fail under concurrency.

**P · Evidence command**

```bash
aws ec2 describe-nat-gateways --profile lab --region ap-south-2 --nat-gateway-ids "${NAT_ID:?set approved NAT ID}"
```

**Interpret** — Inspect available addresses and gateway mode; use CloudWatch existing metrics for error evidence.

**Mitigate · C** — Correlate ErrorPortAllocation and packet drops with timestamps and destination tuple. Check client pool usage and retries; verify destination availability. If exhaustion is confirmed, use approved pooling, address capacity or gateway scaling changes, not global retries.

**Rollback** — Roll back changed router/address allocation or client settings if error rate or partner allowlists fail.

**Verify** — Compare bounded representative load, external response rate and NAT metrics.

**Prevent** — Monitor NAT metrics by workload and test planned peak concurrency.

[metrics dimensions nat gateway](https://docs.aws.amazon.com/vpc/latest/userguide/metrics-dimensions-nat-gateway.html) · [nat gateway troubleshooting](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-troubleshooting.html) · [nat gateway basics](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html) · [nat gateways regional](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html) · [describe nat gateways](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-nat-gateways.html)

## Case VPC414

[VPC414 · A new deployment fails because a subnet has no free IPs.](../interview-questions/aws-vpc-scenarios-and-tricky.md#vpc414)

**Scope** — Auto scaling or a managed service cannot allocate additional interfaces.

**P · Evidence command**

```bash
aws ec2 describe-subnets --profile lab --region ap-south-2 --subnet-ids "${SUBNET_ID:?set approved subnet ID}"
```

**Interpret** — Compare available IP count, CIDR, AZ and intended placement.

**Mitigate · C** — Check AvailableIpAddressCount and identify ENIs and burst demand. Avoid deleting unknown managed ENIs. Select a planned larger compatible subnet or temporarily reduce deployment surge only if operationally safe. Coordinate workload movement with owners.

**Rollback** — Restore last deployment strategy and placement if migration fails.

**Verify** — Verify allocation succeeds, capacity is adequate and application paths function.

**Prevent** — Reserve IP headroom for scaling and rolling deployments; add alarms/checks for address pressure.

[subnet sizing](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html) · [using eni](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-eni.html) · [vpc cidr blocks](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-cidr-blocks.html) · [describe subnets](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-subnets.html)

## Case VPC415

[VPC415 · An IPv4 isolation test passes but the dual-stack workload is reachable over IPv6.](../interview-questions/aws-vpc-scenarios-and-tricky.md#vpc415)

**Scope** — A new IPv6 address creates an unexpected reachable path.

**P · Evidence command**

```bash
aws ec2 describe-route-tables --profile lab --region ap-south-2 --route-table-ids "${RT_ID:?set route table ID}"
```

**Interpret** — Separate DestinationIpv6CidrBlock entries from IPv4 routes.

**Mitigate · C** — Check AAAA resolution and real IPv6 path, ::/0 route target and IPv6 SG/ACL rules. If inbound exposure is unintended remove the precise IPv6 exposure or use approved egress-only route, and verify IPv4 policy remains intact.

**Rollback** — Restore previous IPv6 routing only if necessary for approved service availability; avoid restoring unsafe exposure.

**Verify** — Test allowed IPv6 outbound and denied inbound for both IP families.

**Prevent** — Audit SG/ACL and routing policy per address family.

[egress only internet gateway](https://docs.aws.amazon.com/vpc/latest/userguide/egress-only-internet-gateway.html) · [VPC_Internet_Gateway](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html) · [security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html) · [vpc network acls](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [describe route tables](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-route-tables.html)

## Case VPC416

[VPC416 · A NAT spend spike occurs after adding new subnets.](../interview-questions/aws-vpc-scenarios-and-tricky.md#vpc416)

**Scope** — Billing shows a material increase after app scaling, without a known traffic change.

**P · Evidence command**

```bash
aws ec2 describe-nat-gateways --profile lab --region ap-south-2 --filter "Name=vpc-id,Values=${VPC_ID:?set approved VPC ID}"
```

**Interpret** — Map gateways and mode to workload routes; billing and metrics establish actual spend.

**Mitigate · C** — Compare existing billing dimensions with NAT processing metrics, egress destinations and AZ placement. Check cross-AZ paths and available endpoint alternatives. Estimate current regional prices; choose a change that maintains redundancy and policy.

**Rollback** — Restore old route if approved egress or performance regresses.

**Verify** — Verify user paths and cost trend after enough billing data arrives.

**Prevent** — Include egress architecture and cost forecast in subnet change review.

[pricing](https://aws.amazon.com/vpc/pricing/) · [nat gateways regional](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html) · [gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html) · [metrics dimensions nat gateway](https://docs.aws.amazon.com/vpc/latest/userguide/metrics-dimensions-nat-gateway.html) · [describe nat gateways](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-nat-gateways.html)

## Case VPC417

[VPC417 · Reachability Analyzer reports reachable but your service still fails.](../interview-questions/aws-vpc-scenarios-and-tricky.md#vpc417)

**Scope** — A prior analysis reports a supported network path as reachable.

**P · Evidence command**

```bash
aws ec2 describe-network-insights-analyses --profile lab --region ap-south-2 --network-insights-analysis-ids "${ANALYSIS_ID:?set existing approved analysis ID}"
```

**Interpret** — Check existing result timestamp and path status; compare with actual test.

**Mitigate · C** — Verify model source/destination, protocol, port and time against actual failed call. Check DNS, guest routing/firewall, listener, TLS, application health and logs. A configuration model is evidence, not a live request. Fix the confirmed runtime cause.

**Rollback** — Restore only the changed application or guest configuration if the canary fails.

**Verify** — Repeat authorized live request and confirm application outcome.

**Prevent** — Keep both configuration reachability and runtime health tests.

[what is reachability analyzer](https://docs.aws.amazon.com/vpc/latest/reachability/what-is-reachability-analyzer.html) · [flow logs](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs.html) · [flow log records](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html) · [describe network insights analyses](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-network-insights-analyses.html)
