# AWS VPC · 35 interview questions

<!-- expanded-subject: aws-vpc -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/aws-vpc.md) · [Scenarios and tricky](aws-vpc-scenarios-and-tricky.md)

Read by AWS-specific topic. Generic network protocols and Linux commands belong in the Networking round. Answers describe design and troubleshooting reasoning, not claimed personal work experience.

## Follow a public application request

```mermaid
flowchart TD
  A["Approved internet client"] --> B["Public load balancer"]
  B --> C["Private application target"]
  C --> D["Private data dependency"]
```

A common design exposes only the load balancer. The private application responds through the load balancer; routes, security groups, NACLs and target health still determine reachability.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](aws-vpc-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/aws-vpc.md).
- [1. VPC design, addressing and isolation](#topic-1) · 9 questions · [Basic](#vpc101) / [Intermediate](#vpc201) / [Advanced](#vpc307)
- [2. Routing, gateways and IPv4/IPv6 egress](#topic-2) · 10 questions · [Basic](#vpc106) / [Intermediate](#vpc202) / [Advanced](#vpc301)
- [3. Security boundaries and network interfaces](#topic-3) · 4 questions · [Basic](#vpc109) / [Intermediate](#vpc214)
- [4. Private AWS service connectivity and DNS](#topic-4) · 4 questions · [Basic](#vpc112) / [Intermediate](#vpc206)
- [5. Cross-network connectivity](#topic-5) · 3 questions · [Intermediate](#vpc208) / [Advanced](#vpc305)
- [6. Observability, performance and cost](#topic-6) · 5 questions · [Intermediate](#vpc211) / [Advanced](#vpc303)

<a name="topic-1"></a>
## 1. VPC design, addressing and isolation

**Basic**

<a name="vpc101"></a>
### 1. What is an Amazon VPC?

**Interview answer**

A VPC is a logically isolated network that I define inside an AWS Region. I choose its address ranges, create subnets in specific Availability Zones, and control routing and access with route tables, security groups and network ACLs. I can connect it to the internet, other VPCs or a company network through explicit gateways. The VPC is regional but a subnet is zonal, so I design the subnets across zones rather than treating the whole VPC as one failure domain.

**Follow-up — Is VPC isolation a substitute for authentication?**

No. Network controls limit reachability; IAM and application security still apply.

*References:* P0 · Documentation-based · [what is amazon vpc](https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html) · [configure subnets](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html)

<a name="basic"></a>
<a name="vpc102"></a>
### 2. What makes an AWS subnet public?

**Interview answer**

Its route table has a path to an internet gateway. For direct IPv4 internet communication an instance also needs public addressing and appropriate traffic policy. I’d verify all three separately. For example, an instance with only a private IPv4 address in a public subnet still cannot use the internet gateway for ordinary IPv4 internet access. I keep application and database tiers private and expose only an approved entry point.

**Follow-up — Does enabling auto-assign public IPv4 create a public subnet?**

No; direct routing to an IGW determines subnet type.

*References:* P0 · Documentation-based · [configure subnets](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html) · [VPC_Internet_Gateway](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html)

<a name="vpc103"></a>
### 3. How do public, private and isolated subnets differ?

**Interview answer**

A public subnet routes directly to an internet gateway. A private subnet does not have a direct IGW route but can reach external destinations through another path, typically NAT for IPv4 or private endpoints for supported services. An isolated subnet has no route to destinations outside the VPC. These are routing characteristics, not security labels: I still check SGs, ACLs and addressing, and design each tier according to its required communication.

**Follow-up — Can a private subnet access the internet?**

Yes, when an approved outbound path such as public NAT exists.

*References:* P0 · Documentation-based · [configure subnets](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html) · [vpc nat gateway](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html) · [egress only internet gateway](https://docs.aws.amazon.com/vpc/latest/userguide/egress-only-internet-gateway.html)

<a name="vpc104"></a>
### 4. Why do you create subnets in multiple Availability Zones?

**Interview answer**

A subnet belongs to exactly one Availability Zone. If all application resources are in one subnet, an AZ outage can remove the entire tier. I allocate separate subnets in at least two zones and deploy application capacity across them. I also verify load balancer, databases, endpoint placement and egress paths so the second zone is genuinely usable. Creating two subnets within the same zone does not provide AZ-level redundancy.

**Follow-up — Can one subnet cover two zones?**

No.

*References:* P0 · Documentation-based · [what is amazon vpc](https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html) · [configure subnets](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html)

<a name="vpc105"></a>
### 5. How many usable IPv4 addresses are in an AWS /24 subnet?

**Interview answer**

A /24 contains 256 IPv4 addresses, but a normal AWS subnet reserves the first four addresses and the last address, so 251 are available for resource allocation. For a /28 there are 16 total and usually 11 assignable. I plan capacity for ENIs, scaling, rolling deployments and managed service reservations rather than only the number of EC2 instances. I confirm the actual available-IP count before making a change.

**Follow-up — Which five are reserved in 10.0.1.0/24?**

.0, .1, .2, .3 and .255; eligible BYOIP allocations can have different treatment.

*References:* P0 · Original on a reported topic · [subnet sizing](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html) · [vpc cidr blocks](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-cidr-blocks.html) · [E61](../research/INTERVIEW-EXPERIENCES.md#e61)

<a name="vpc113"></a>
### 6. What is a default VPC?

**Interview answer**

AWS provides a default VPC in Regions where applicable, with default subnets and internet connectivity configured for convenient launching. That convenience is not necessarily a suitable production architecture. I inspect the actual route tables, default subnet settings and policies rather than assuming their original state. For controlled production networks I normally define a custom VPC with explicit addressing, workload boundaries and repeatable IaC.

**Follow-up — Is a default VPC inherently unsafe?**

No; exposure depends on resource configuration.

*References:* P0 · Documentation-based · [default vpc](https://docs.aws.amazon.com/vpc/latest/userguide/default-vpc.html) · [configure subnets](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html)

**Intermediate**

<a name="vpc201"></a>
### 7. How do you plan a VPC CIDR without creating future network conflicts?

**Interview answer**

I begin with non-overlapping address space coordinated with the company network and other VPCs. Then I allocate subnets per AZ and application tier, leave spare capacity for growth, and account for AWS reserved addresses. Existing CIDR blocks cannot simply be resized, though additional compatible ranges may be associated. This matters for peering, hybrid connectivity and scaling platforms that allocate many ENIs, so I document allocation centrally.

**Follow-up — What if an existing subnet is too small?**

Create a larger non-overlapping subnet and migrate workloads using a controlled rollout; don't assume in-place resize.

*References:* P1 · Documentation-based · [vpc cidr blocks](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-cidr-blocks.html) · [subnet sizing](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html) · [vpc peering basics](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html)

<a name="vpc203"></a>
### 8. How would you design a three-tier application network?

**Interview answer**

I use separate subnets across multiple AZs, typically public subnets for an internet-facing load balancer and private subnets for app instances and data resources. The app SG accepts only the load balancer SG on the application port, and the database accepts only approved app connections. I choose NAT or endpoints for required egress and omit unnecessary internet routes in the database tier. I validate health and deny tests from each boundary.

**Follow-up — How do operators reach private instances?**

Use an approved administrative path such as Systems Manager with required connectivity and IAM, or a tightly restricted bastion.

*References:* P1 · Documentation-based · [configure subnets](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html) · [security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html) · [route table options](https://docs.aws.amazon.com/vpc/latest/userguide/route-table-options.html)

**Advanced**

<a name="vpc307"></a>
### 9. How does overlapping IP addressing affect hybrid connectivity?

**Interview answer**

Overlapping ranges make it ambiguous which network owns a destination. VPC peering rejects overlapping CIDRs, and transit gateway attachment or propagation behavior cannot make the ambiguity disappear. I coordinate unique addressing before connecting networks; if migration is constrained, I assess scoped service connectivity or translation with the network team. I avoid simply adding default routes that broaden reachability and document both directions and dependencies.

**Follow-up — Can adding a more-specific route always fix overlap?**

No; the underlying service restrictions and address ambiguity may still make it invalid.

*References:* P1 · Documentation-based · [vpc cidr blocks](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-cidr-blocks.html) · [vpc peering basics](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html) · [what is transit gateway](https://docs.aws.amazon.com/vpc/latest/tgw/what-is-transit-gateway.html)

<a name="topic-2"></a>
## 2. Routing, gateways and IPv4/IPv6 egress

**Basic**

<a name="vpc106"></a>
### 10. What is a VPC route table?

**Interview answer**

A route table tells AWS which next hop to use for a destination prefix. Every subnet has an effective route table, either explicitly associated or inherited from the VPC main table. Local entries normally allow communication inside the VPC; default entries may send other destinations to an IGW or NAT. I look at the actual associated table rather than assuming the main table applies, and check route target state along with the return path.

**Follow-up — Does routing allow all packets through?**

No. Traffic policy and application listeners are independent.

*References:* P0 · Documentation-based · [subnet route tables](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html) · [route tables priority](https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html)

<a name="vpc107"></a>
### 11. What is an internet gateway?

**Interview answer**

An internet gateway is a managed VPC component that enables communication between a VPC and the internet. I attach it to the VPC and add appropriate routes for public subnets. For IPv4 it maps an instance private address to the associated public IPv4 address; the operating system may only see its private IP. Direct traffic also needs matching policies and a listening service. I avoid assigning public addresses when workloads only need private connectivity.

**Follow-up — Does an attached IGW expose all EC2 instances?**

No; route, public addressing and security configuration matter.

*References:* P0 · Documentation-based · [VPC_Internet_Gateway](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html) · [route table options](https://docs.aws.amazon.com/vpc/latest/userguide/route-table-options.html)

<a name="intermediate"></a>
<a name="vpc108"></a>
### 12. How does a private instance reach external IPv4 services?

**Interview answer**

A common design sends its default route to a public NAT gateway with an internet gateway path. Private service endpoints can keep supported calls off that path. With a zonal public NAT gateway, I place the NAT in a public subnet with an Elastic IP and route its internet traffic to the IGW. Traffic is initiated by the private instance, and replies use the translation state. Regional public NAT is another deployment model.

**Follow-up — Does a NAT gateway require a security group?**

No; inspect the surrounding subnet ACLs and workload SGs instead.

*References:* P0 · Original on a reported topic · [vpc nat gateway](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html) · [VPC_Internet_Gateway](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html) · [nat gateways regional](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html) · [gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html) · [E61](../research/INTERVIEW-EXPERIENCES.md#e61)

**Intermediate**

<a name="vpc202"></a>
### 13. How does AWS choose between a default route and a more-specific route?

**Interview answer**

AWS typically selects the longest matching prefix. If 0.0.0.0/0 points to NAT but 10.20.0.0/16 points at peering, traffic to 10.20.4.8 takes the peering route. Equal-prefix conflicts have additional route-priority rules, so I check the exact target type rather than using longest prefix alone. I also check whether the selected route is blackhole: a valid-looking default does not rescue a broken more-specific route.

**Follow-up — Can SG rules select a route?**

No; routing and filtering are distinct.

*References:* P1 · Documentation-based · [route tables priority](https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html) · [subnet route tables](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html)

<a name="vpc204"></a>
### 14. What happens to source IP through a public NAT gateway?

**Interview answer**

For a zonal public NAT path, AWS first translates the workload's private IPv4 source to the NAT gateway private IP. The internet gateway maps that to an associated Elastic IP for internet destinations. Replies then reverse the translations to reach the original connection. If a public NAT is instead used toward a transit or virtual private gateway, the destination sees its private IP, not necessarily the EIP.

**Follow-up — Can a partner allowlist a zonal NAT's Elastic IP?**

Yes for internet egress through that gateway; account for all egress addresses and failover.

*References:* P1 · Documentation-based · [vpc nat gateway](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html) · [VPC_Internet_Gateway](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html)

<a name="vpc205"></a>
### 15. When should you use a NAT gateway versus a NAT instance?

**Interview answer**

A NAT gateway is AWS-managed and removes the burden of patching and scaling an EC2 NAT device. A NAT instance can offer custom control, but I must maintain availability, forwarding, source/destination checks, security and capacity. I generally choose a managed NAT for production unless a justified special requirement needs an instance. I compare current cost and operational load and select the correct zonal or regional availability model.

**Follow-up — Does a NAT instance need source/destination check disabled?**

Yes, because it forwards traffic not sourced from or destined to itself.

*References:* P1 · Documentation-based · [nat gateway basics](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html) · [VPC_NAT_Instance](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_NAT_Instance.html) · [pricing](https://aws.amazon.com/vpc/pricing/) · [nat gateways regional](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html)

<a name="vpc213"></a>
### 16. What is an egress-only internet gateway?

**Interview answer**

For native IPv6, an egress-only internet gateway allows resources to initiate IPv6 internet connections while preventing unsolicited inbound initiation. I route ::/0 toward it for private IPv6 workloads where required and retain separate IPv6 policies. IPv6 connectivity is independent from IPv4, so I check both paths in dual-stack designs. NAT64 with DNS64 is a different option when IPv6-only clients need IPv4 services.

**Follow-up — Does an IPv4 NAT route control IPv6?**

No.

*References:* P1 · Documentation-based · [egress only internet gateway](https://docs.aws.amazon.com/vpc/latest/userguide/egress-only-internet-gateway.html) · [vpc nat gateway](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html)

**Advanced**

<a name="advanced"></a>
<a name="vpc301"></a>
### 17. Why can only one subnet lose connectivity?

**Interview answer**

Route table associations, more-specific routes, ACLs and zonal infrastructure can differ. I’d trace the selected path from the affected interface and back. I compare its effective routes and policy against a working subnet, then check NAT availability mode, AZ placement and endpoint coverage. I change only the confirmed difference with an approved rollback and verify both the affected path and paths that were already healthy.

**Follow-up — Can identical main-route entries ensure identical behavior?**

No; explicit association, ACLs, endpoints and resources can differ.

*References:* P1 · Documentation-based · [subnet route tables](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html) · [route tables priority](https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html) · [vpc network acls](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [nat gateways regional](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html)

<a name="vpc302"></a>
### 18. How would you design highly available NAT egress today?

**Interview answer**

For traditional zonal public NAT, I put one gateway in each required AZ and route private workloads to their same-zone NAT to reduce cross-zone dependence. AWS also offers regional public NAT, which can expand across AZs automatically, using one NAT ID and its own route table rather than requiring public hosting subnets. I compare availability, IP allowlists, costs and regional support. Expanding into a new AZ may take time, and migration can reset existing connections.

**Follow-up — Does regional NAT support private NAT replacement?**

No; private NAT uses zonal mode.

*References:* P1 · Documentation-based · [vpc nat gateway](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html) · [nat gateways regional](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html) · [nat gateway basics](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html) · [pricing](https://aws.amazon.com/vpc/pricing/)

<a name="vpc306"></a>
### 19. How would you migrate from zonal to regional public NAT safely?

**Interview answer**

I inventory existing NAT IP allowlists and subnet associations, check regional support, and choose whether new EIPs are acceptable. I plan a maintenance window because changing the NAT path can reset established sessions; reusing old addresses can require interruption. I canary routes with a retained old path when feasible, validate egress addresses and negative inbound tests, and only then remove obsolete NAT resources after dependency review.

**Follow-up — Does a regional NAT need a public hosting subnet?**

No; it has its own route table.

*References:* P1 · Documentation-based · [nat gateways regional](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html) · [pricing](https://aws.amazon.com/vpc/pricing/)

<a name="topic-3"></a>
## 3. Security boundaries and network interfaces

**Basic**

<a name="vpc109"></a>
### 20. What is a security group?

**Interview answer**

A security group is a stateful traffic policy associated with supported AWS resources, typically their network interfaces. I specify allowed protocols, ports and sources or destinations. A permitted connection's response traffic is tracked and can return without an independent reverse rule. Several attached groups combine their allowed traffic. I prefer referencing the application's source group for internal services, and I use narrow CIDR ranges for external access.

**Follow-up — Can an SG contain an explicit deny rule?**

No; it only contains allow rules.

*References:* P0 · Documentation-based · [vpc security groups](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html) · [security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html)

<a name="vpc110"></a>
### 21. What is a network ACL and how does it differ from an SG?

**Interview answer**

A network ACL filters traffic entering or leaving a subnet. It is stateless and evaluates numbered allow or deny rules from lowest to highest until a match, so both traffic directions need suitable rules. A security group acts at the resource interface, combines allow rules and tracks responses. I usually use SGs for workload isolation, with ACLs as a deliberate subnet-wide boundary where requirements justify the extra complexity.

**Follow-up — Does adding a later allow override an earlier matching deny?**

No; first matching numbered ACL rule wins.

*References:* P0 · Original on a reported topic · [vpc network acls](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [nacl rules](https://docs.aws.amazon.com/vpc/latest/userguide/nacl-rules.html) · [vpc security groups](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html) · [E61](../research/INTERVIEW-EXPERIENCES.md#e61)

<a name="vpc111"></a>
### 22. What is an Elastic Network Interface?

**Interview answer**

An ENI represents a network interface in a VPC. It carries private addresses and attributes such as security groups and can have a public IPv4 association. EC2 instances have a primary interface and can support additional interfaces within service limits. When debugging, I identify the exact ENI because its subnet, addresses and security groups determine the path, and managed services may allocate interfaces that are not obvious from the instance list.

**Follow-up — Can you detach an instance's primary ENI?**

No; a secondary ENI may be detachable subject to constraints.

*References:* P0 · Documentation-based · [using eni](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-eni.html) · [vpc security groups](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)

**Intermediate**

<a name="vpc214"></a>
### 23. How do you troubleshoot an EC2 public IP connection from a VPC perspective?

**Interview answer**

I confirm the destination address belongs to the intended interface and its subnet uses an active IGW route. Then I check the resource SG for the actual client and port, both subnet ACL directions and the guest listener and firewall. I correlate logs and use a bounded approved connection attempt. I avoid opening SSH to the world just to see whether the timeout stops.

**Follow-up — What does a healthy EC2 status check prove?**

Host and guest checks may be healthy without proving port or application connectivity.

*References:* P1 · Documentation-based · [VPC_Internet_Gateway](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html) · [security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html) · [vpc network acls](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [subnet route tables](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html)

<a name="topic-4"></a>
## 4. Private AWS service connectivity and DNS

**Basic**

<a name="vpc112"></a>
### 24. What is a VPC endpoint?

**Interview answer**

A VPC endpoint provides private connectivity to supported AWS services or endpoint services without requiring the workload to traverse the public internet. Gateway endpoints for S3 and DynamoDB use route table entries. Interface endpoints use private IP addresses on endpoint ENIs and usually rely on DNS to steer service calls. I choose based on the specific service, network path, access policies and cost and verify that application permissions are also correct.

**Follow-up — Does adding an endpoint grant API authorization?**

No.

*References:* P0 · Documentation-based · [concepts](https://docs.aws.amazon.com/vpc/latest/privatelink/concepts.html) · [gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html) · [create interface endpoint](https://docs.aws.amazon.com/vpc/latest/privatelink/create-interface-endpoint.html)

**Intermediate**

<a name="vpc206"></a>
### 25. How do interface and gateway endpoints differ operationally?

**Interview answer**

Gateway endpoints add routes using AWS service prefix lists and support S3 and DynamoDB. Interface endpoints create private ENIs in selected subnets, with security groups and DNS options. The gateway kind has no additional endpoint charge, while the interface kind generally has hourly and data processing charges. I check the supported service, private DNS behavior, endpoint policy and actual client route before concluding an endpoint is usable.

**Follow-up — Does an interface endpoint need port 443 ingress?**

For HTTPS, its SG must permit the relevant source and port.

*References:* P1 · Documentation-based · [gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html) · [create interface endpoint](https://docs.aws.amazon.com/vpc/latest/privatelink/create-interface-endpoint.html) · [vpc endpoints access](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-access.html)

<a name="vpc207"></a>
### 26. How does Amazon-provided DNS work inside a VPC?

**Interview answer**

Amazon Route 53 VPC Resolver handles DNS queries for workloads using Amazon-provided DNS. I inspect the VPC DNS support settings, DHCP options and the client resolver configuration. Private hosted zones are associated with selected VPCs and can resolve internal names. Private DNS for many interface endpoints needs DNS support and hostnames enabled. I compare resolution from the affected subnet and a working workload before changing DNS.

**Follow-up — Does successful DNS prove HTTPS will work?**

No; resolution, routing, policy, TLS and application authorization are distinct.

*References:* P1 · Original on a reported topic · [vpc dns](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-dns.html) · [resolver](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver.html) · [vpc dns updating](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-dns-updating.html) · [hosted zones private](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-private.html) · [E29](../research/INTERVIEW-EXPERIENCES.md#e29)

<a name="vpc210"></a>
### 27. How do you access an AWS API privately while still enforcing least privilege?

**Interview answer**

I choose a supported endpoint and ensure DNS or prefix routes direct the request there. For interface endpoints I limit ingress to approved source SGs, and for gateway endpoints I limit route table associations where practical. Then I apply an endpoint policy if that service supports one, with the necessary IAM and resource permissions. I validate an allowed request and a denied request from the intended workload.

**Follow-up — Does an endpoint policy replace an IAM policy?**

No; it is an additional access-control layer.

*References:* P1 · Documentation-based · [create interface endpoint](https://docs.aws.amazon.com/vpc/latest/privatelink/create-interface-endpoint.html) · [gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html) · [vpc endpoints access](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-access.html)

<a name="topic-5"></a>
## 5. Cross-network connectivity

**Intermediate**

<a name="vpc208"></a>
### 28. What is VPC peering and why is it not transitive?

**Interview answer**

Peering connects two non-overlapping VPCs privately using their IP addresses. I create and accept the connection as required, then add routes on both sides and scope security controls. A peering link A–B and another B–C do not make A–C reachable. I choose direct peering for simple point-to-point networks or a transit gateway for hub routing at scale.

**Follow-up — Can peering connect VPCs with overlapping CIDRs?**

No.

*References:* P1 · Documentation-based · [what is vpc peering](https://docs.aws.amazon.com/vpc/latest/peering/what-is-vpc-peering.html) · [vpc peering basics](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html)

<a name="vpc209"></a>
### 29. What is a Transit Gateway?

**Interview answer**

Transit Gateway is a managed regional network hub that connects attachments such as VPCs and VPNs and can simplify a large mesh. Attachments use TGW route table associations and route propagation or explicitly configured routes, plus VPC subnet route tables. I use separate routing domains when isolation matters and verify the forward and reverse paths. It adds cost and is not necessary for two simple VPCs.

**Follow-up — Does attaching a VPC alone make all networks reachable?**

No; both TGW and VPC routing and policies must permit the intended path.

*References:* P1 · Documentation-based · [what is transit gateway](https://docs.aws.amazon.com/vpc/latest/tgw/what-is-transit-gateway.html) · [tgw route tables](https://docs.aws.amazon.com/vpc/latest/tgw/tgw-route-tables.html)

**Advanced**

<a name="vpc305"></a>
### 30. How do you connect many VPCs and maintain isolation?

**Interview answer**

I first identify who must reach whom, with non-overlapping address plans. Direct peering can quickly become a complex mesh. With a transit gateway I can associate attachments to distinct route tables and control propagated or static destinations to establish routing domains. I may prefer PrivateLink if consumers need just one service rather than broad network reachability. I verify both paths and negative isolation tests after each change.

**Follow-up — Does a transit gateway behave like a firewall?**

No; route segmentation is not application or stateful firewall enforcement.

*References:* P1 · Documentation-based · [what is transit gateway](https://docs.aws.amazon.com/vpc/latest/tgw/what-is-transit-gateway.html) · [tgw route tables](https://docs.aws.amazon.com/vpc/latest/tgw/tgw-route-tables.html) · [vpc peering basics](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html) · [vpc endpoints access](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-access.html)

<a name="topic-6"></a>
## 6. Observability, performance and cost

**Intermediate**

<a name="vpc211"></a>
### 31. What are VPC Flow Logs useful for?

**Interview answer**

Flow Logs capture aggregated IP flow metadata for VPCs, subnets or ENIs, including endpoints, ports, protocol and action. I correlate the exact interface, timestamps and direction with the failing request to see accepted or rejected traffic and where to investigate. They don't contain HTTP payloads or prove application success, and some traffic or records may not be represented. I combine them with configuration and application evidence.

**Follow-up — Can REJECT identify the exact SG rule?**

No; inspect SGs, ACLs and connection context.

*References:* P1 · Documentation-based · [flow logs](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs.html) · [flow log records](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html) · [flow logs limitations](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs-limitations.html)

<a name="vpc212"></a>
### 32. How does Reachability Analyzer differ from a live network test?

**Interview answer**

Reachability Analyzer evaluates AWS network configuration along a supported path and shows components or blockers. It is a useful way to isolate a missing route or policy without sending actual packets. It doesn't prove that the guest firewall, process, DNS or application is healthy. I pair it with an authorized live request from the right source and flow logs, and use existing analysis results when possible because new analyses can incur charges.

**Follow-up — Can a reachable analysis rule out TLS errors?**

No.

*References:* P1 · Documentation-based · [what is reachability analyzer](https://docs.aws.amazon.com/vpc/latest/reachability/what-is-reachability-analyzer.html) · [flow logs](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs.html)

**Advanced**

<a name="vpc303"></a>
### 33. How do you diagnose NAT port exhaustion?

**Interview answer**

I correlate failed connections with NAT metrics such as ErrorPortAllocation and active connection counts, focusing on popular destinations. High traffic volume alone does not prove exhaustion. If many connections target one destination, I look at client pooling, retries, address capacity and gateway mode; I choose a measured change rather than immediately adding gateways. I verify application success and the error metric across representative load.

**Follow-up — What is the per-IP connection constraint?**

AWS documents up to 55,000 simultaneous connections per unique destination combination of IP, port and protocol per associated IP address.

*References:* P1 · Documentation-based · [metrics dimensions nat gateway](https://docs.aws.amazon.com/vpc/latest/userguide/metrics-dimensions-nat-gateway.html) · [nat gateway basics](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html) · [nat gateway troubleshooting](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-troubleshooting.html) · [nat gateways regional](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html)

<a name="vpc304"></a>
### 34. How do you reduce VPC egress cost without weakening isolation?

**Interview answer**

I break spending into gateway availability charges, processing, cross-zone or other transfer, endpoint charges and public IP costs. I identify high-volume destinations and consider gateway endpoints for S3 or DynamoDB, appropriate interface endpoints, and zonal affinity or regional NAT. I use actual workload traffic and current regional pricing instead of a fixed rule that endpoints are always cheaper. I maintain availability and verify that the replacement path is policy-compliant.

**Follow-up — Would fewer NAT gateways always be cheaper overall?**

Not necessarily; cross-AZ traffic and outage exposure can outweigh savings.

*References:* P1 · Documentation-based · [pricing](https://aws.amazon.com/vpc/pricing/) · [gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html) · [create interface endpoint](https://docs.aws.amazon.com/vpc/latest/privatelink/create-interface-endpoint.html) · [nat gateways regional](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html)

<a name="vpc308"></a>
### 35. How do you separate a network failure from an application authorization failure?

**Interview answer**

I capture the failing request's source, target, port and timestamp, distinguish DNS and transport from TLS and API response, then check selected route and policy. A 403 from the genuine target suggests that the transport path worked for that attempt, so I inspect endpoint, IAM and resource policies. If the request times out, I compare flow logs, listener and return path. I don't relax permissions merely to diagnose a networking issue.

**Follow-up — Does HTTP 403 prove all paths are healthy?**

No; it only establishes an HTTP response for the tested path.

*References:* P1 · Original on a reported topic · [what is reachability analyzer](https://docs.aws.amazon.com/vpc/latest/reachability/what-is-reachability-analyzer.html) · [flow log records](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html) · [vpc endpoints access](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-access.html) · [security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html) · [E28](../research/INTERVIEW-EXPERIENCES.md#e28)

## Quick revision

- [What is an Amazon VPC?](#vpc101) · [How do you plan a VPC CIDR without creating future network conflicts?](#vpc201) · [How does overlapping IP addressing affect hybrid connectivity?](#vpc307)
- [What is a VPC route table?](#vpc106) · [How does AWS choose between a default route and a more-specific route?](#vpc202) · [Why can only one subnet lose connectivity?](#vpc301)
- [What is a security group?](#vpc109) · [How do you troubleshoot an EC2 public IP connection from a VPC perspective?](#vpc214)
- [What is a VPC endpoint?](#vpc112) · [How do interface and gateway endpoints differ operationally?](#vpc206)
- [What is VPC peering and why is it not transitive?](#vpc208) · [How do you connect many VPCs and maintain isolation?](#vpc305)
- [What are VPC Flow Logs useful for?](#vpc211) · [How do you diagnose NAT port exhaustion?](#vpc303)

## References

Official technical references reviewed in this chapter.

- [what is amazon vpc](https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html)
- [configure subnets](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html)
- [vpc cidr blocks](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-cidr-blocks.html)
- [VPC_Route_Tables](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Route_Tables.html)
- [route tables priority](https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html)
- [VPC_Internet_Gateway](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html)
- [vpc nat gateway](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html)
- [nat gateway troubleshooting](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-troubleshooting.html)
- [vpc security groups](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)
- [vpc network acls](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html)
- [vpc dns](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-dns.html)
- [using eni](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-eni.html)
- [what is vpc peering](https://docs.aws.amazon.com/vpc/latest/peering/what-is-vpc-peering.html)
- [what is transit gateway](https://docs.aws.amazon.com/vpc/latest/tgw/what-is-transit-gateway.html)
- [concepts](https://docs.aws.amazon.com/vpc/latest/privatelink/concepts.html)
- [gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html)
- [create interface endpoint](https://docs.aws.amazon.com/vpc/latest/privatelink/create-interface-endpoint.html)
- [flow logs](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs.html)
- [what is reachability analyzer](https://docs.aws.amazon.com/vpc/latest/reachability/what-is-reachability-analyzer.html)
- [egress only internet gateway](https://docs.aws.amazon.com/vpc/latest/userguide/egress-only-internet-gateway.html)
- [pricing](https://aws.amazon.com/vpc/pricing/)
- [resolver](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver.html)
- [vpc nat gateway cloudwatch](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway-cloudwatch.html)
- [nacl rules](https://docs.aws.amazon.com/vpc/latest/userguide/nacl-rules.html)
- [security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html)
- [default vpc](https://docs.aws.amazon.com/vpc/latest/userguide/default-vpc.html)
- [vpc peering basics](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html)
- [route table options](https://docs.aws.amazon.com/vpc/latest/userguide/route-table-options.html)
- [flow log records](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html)
- [subnet sizing](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html)
- [nat gateways regional](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html)
- [subnet route tables](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html)
- [nat gateway basics](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html)
- [VPC_NAT_Instance](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_NAT_Instance.html)
- [vpc dns updating](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-dns-updating.html)
- [ec2](https://docs.aws.amazon.com/cli/latest/reference/ec2/)
- [hosted zones private](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-private.html)
- [vpc endpoints access](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-access.html)
- [tgw route tables](https://docs.aws.amazon.com/vpc/latest/tgw/tgw-route-tables.html)
- [metrics dimensions nat gateway](https://docs.aws.amazon.com/vpc/latest/userguide/metrics-dimensions-nat-gateway.html)
- [flow logs limitations](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs-limitations.html)
- [describe route tables](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-route-tables.html)
- [describe network interfaces](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-network-interfaces.html)
- [describe nat gateways](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-nat-gateways.html)
- [describe network acls](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-network-acls.html)
- [describe security groups](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-security-groups.html)
- [describe vpc endpoints](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-vpc-endpoints.html)
- [describe vpc peering connections](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-vpc-peering-connections.html)
- [describe transit gateway attachments](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-transit-gateway-attachments.html)
- [describe vpc attribute](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-vpc-attribute.html)
- [describe flow logs](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-flow-logs.html)
- [describe subnets](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-subnets.html)
- [describe network insights analyses](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-network-insights-analyses.html)

[Home](../README.md) · [Concepts](aws-vpc.md) · [Scenarios and tricky](aws-vpc-scenarios-and-tricky.md) · [Debug](../cheatsheets/aws-vpc.md)
