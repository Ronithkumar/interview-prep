# Networking · Intermediate

[Home](../README.md) · [Networking](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Basic](01-basic.md) · [Advanced →](03-advanced.md)

## Questions

- [N201 · How do security groups and network ACLs differ in AWS?](#n201)
- [N202 · How does a host choose between overlapping routes?](#n202)
- [N203 · How do HTTP status codes change your investigation?](#n203)
- [N204 · How does TLS protect an HTTPS connection?](#n204)
- [N205 · Why can a NAT gateway allow outbound traffic without publishing the server?](#n205)
- [N206 · When would you use a layer 7 load balancer instead of layer 4?](#n206)
- [N207 · What can ping and traceroute actually tell you?](#n207)
- [N208 · Why can a DNS change and a CDN change take different amounts of time?](#n208)

## N201

**How do security groups and network ACLs differ in AWS?**

P0 · Documentation-based · [N19](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [N20](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html) · [X18](https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html)

**Say it aloud**

Security groups are stateful allow rules associated with network interfaces. Network ACLs apply at subnet boundaries, evaluate rules in number order and support allow and deny. A permitted connection’s return traffic is handled by security-group state. A stateless ACL needs the return direction allowed independently.

For a client reaching HTTPS I’d trace outbound destination 443 and the response to the client’s actual ephemeral port range. I’d also check both route tables.

**Follow-up — Will adding an inbound security-group rule fix a missing route?**

No. Routing and policy are separate checks.

[Questions ↑](#questions)

## N202

**How does a host choose between overlapping routes?**

P0 · Documentation-based · [N2](https://man7.org/linux/man-pages/man8/ip-route.8.html) · [N7](https://datatracker.ietf.org/doc/html/rfc4632) · [X18](https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html)

**Say it aloud**

I’d first identify the relevant routing rules and table. Within that lookup a more specific matching prefix normally wins. For example, a /24 for a private network takes precedence over a matching /16 and the default route. Metrics matter among otherwise comparable choices.

I’d use `ip route get 192.0.2.10` from the client context to see the selected interface, source and next hop. A policy rule or namespace can change the result.

**Follow-up — Does a successful route lookup prove delivery?**

No. It establishes a local forwarding decision only.

[Questions ↑](#questions)

## N203

**How do HTTP status codes change your investigation?**

P0 · Documentation-based · [N5](https://datatracker.ietf.org/doc/html/rfc9110) · [N17](https://datatracker.ietf.org/doc/html/rfc6585)

**Say it aloud**

I’d identify the responder first. A 403 indicates refusal, a 404 means the resource is unavailable at that path or its presence is concealed, and a 429 suggests rate limiting. A 500 points to an unexpected server condition. A 502 indicates an invalid upstream response at a gateway, 503 indicates temporary unavailability and 504 means an upstream response was too late.

I’d use the request ID to find the emitting layer, then compare a working request before making changes.

**Follow-up — Can I retry every 5xx?**

No. Check idempotency, retry budget and whether a previous attempt already committed.

[Questions ↑](#questions)

## N204

**How does TLS protect an HTTPS connection?**

P0 · Documentation-based · [N6](https://datatracker.ietf.org/doc/html/rfc8446) · [N25](https://datatracker.ietf.org/doc/html/rfc9525) · [N34](https://datatracker.ietf.org/doc/html/rfc6066) · [N23](https://docs.openssl.org/3.0/man1/openssl-s_client/)

**Say it aloud**

The client and server negotiate protocol details and establish protected traffic keys. In ordinary certificate-based HTTPS the client verifies the certificate chain and expected service identity. SNI can help a shared endpoint select a certificate. It does not itself validate that certificate.

If one hostname fails behind a shared load balancer, I’d test with the expected name and inspect the served chain, validity dates, client clock and trust store. I’d keep verification enabled.

**Follow-up — What does mutual TLS add?**

The server also authenticates a client certificate according to its policy.

[Questions ↑](#questions)

## N205

**Why can a NAT gateway allow outbound traffic without publishing the server?**

P1 · Documentation-based · [N9](https://datatracker.ietf.org/doc/html/rfc3022) · [N8](https://datatracker.ietf.org/doc/html/rfc1918)

**Say it aloud**

Address and port translation can map an internal outbound connection to an external address and port. Replies use the mapping to return to the initiating client. An unrelated inbound connection does not automatically have a corresponding mapping. I’d still apply explicit firewall policy.

If outbound calls fail only under heavy concurrency I’d check connection reuse, translation capacity and destination concentration before increasing timeouts.

**Follow-up — Does NAT replace routing?**

No. Both directions still need a valid network path.

[Questions ↑](#questions)

## N206

**When would you use a layer 7 load balancer instead of layer 4?**

P1 · Documentation-based · [N36](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html) · [X20](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [N5](https://datatracker.ietf.org/doc/html/rfc9110)

**Say it aloud**

I’d choose layer 7 when I need HTTP-aware decisions such as host or path routing. Layer 4 fits transport forwarding where the application protocol may be opaque. The choice also affects where I terminate TLS and which access logs are available.

For two APIs sharing a domain I’d use path rules and check each target group separately. For a raw TCP protocol I’d start with a transport-level listener.

**Follow-up — Can a healthy TCP check miss an outage?**

Yes. The port may accept connections while application operations fail.

[Questions ↑](#questions)

## N207

**What can ping and traceroute actually tell you?**

P1 · Reported question, adapted · [N29](https://man7.org/linux/man-pages/man8/ping.8.html) · [N30](https://man7.org/linux/man-pages/man8/traceroute.8.html) · [N39](https://datatracker.ietf.org/doc/html/rfc791) · [E4](../research/INTERVIEW-EXPERIENCES.md#e4)

**Say it aloud**

Ping commonly measures ICMP echo reachability and round-trip time. Traceroute sends probes with increasing lifetime limits and listens for expiry or destination replies. Routers can filter or deprioritize these responses. Return paths can also differ from forward paths.

If one intermediate hop shows stars while later hops reply, I wouldn’t declare that router down. I’d compare an approved application-level check from the affected client.

**Follow-up — Does a successful ping clear the firewall?**

No. A firewall can allow ICMP while blocking the application’s transport port.

[Questions ↑](#questions)

## N208

**Why can a DNS change and a CDN change take different amounts of time?**

P1 · Documentation-based · [N4](https://datatracker.ietf.org/doc/html/rfc1035) · [N35](https://datatracker.ietf.org/doc/html/rfc9111) · [X21](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html) · [X52](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-working-with.html)

**Say it aloud**

DNS caches map names to records. A CDN can independently cache HTTP representations according to its cache key, policy and origin headers. Changing the destination does not automatically remove a response already cached at an edge.

I’d compare the client’s DNS answer with the expected endpoint and inspect response age, cache indicators and content version. Then I’d address the layer still serving the old value.

**Follow-up — Does lowering TTL now shorten every existing DNS cache entry?**

No. Previously cached answers can retain the original lifetime.

[Questions ↑](#questions)

---

[Home](../README.md) · [Networking](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Basic](01-basic.md) · [Advanced →](03-advanced.md)
