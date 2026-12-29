# Networking · Interview questions

[Home](../README.md) · [Concepts](../interview-questions/networking-concepts.md) · [Scenarios and tricky](../interview-questions/networking-scenarios-and-tricky.md) · [Debug](../cheatsheets/networking.md) · [Speaking guide](../SPEAKING.md)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Quick revision](#quick-revision) · [References](#references)

Practise following one request from the affected client to its dependency. Draw the forward and return paths before changing cloud policy. Commands use a GNU/Linux client and fictional service names. No live target is required for the reasoning exercises.

## Basic

- [N101 · Walk me through opening an HTTPS URL in a browser.](#n101)
- [N102 · How do you choose TCP or UDP?](#n102)
- [N103 · What does the TCP three-way handshake establish?](#n103)
- [N104 · Is 172.16.23.1 in the network 172.16.22.0/23?](#n104)
- [N105 · What distinguishes a private address from a reachable service?](#n105)
- [N106 · How does DNS resolution work?](#n106)
- [N107 · How does a socket differ from a port?](#n107)
- [N108 · What happens when the destination is outside the local subnet?](#n108)
- [N109 · What does DHCP contribute when a new VM starts?](#n109)

## N101

**Walk me through opening an HTTPS URL in a browser.**

<details><summary>Answer and follow-up</summary>

P0 · Reported question, adapted · [N4](https://datatracker.ietf.org/doc/html/rfc1035) · [N6](https://datatracker.ietf.org/doc/html/rfc8446) · [N33](https://datatracker.ietf.org/doc/html/rfc1034) · [N26](https://datatracker.ietf.org/doc/html/rfc9114) · [N5](https://datatracker.ietf.org/doc/html/rfc9110) · [E5](../research/INTERVIEW-EXPERIENCES.md#e5)

**Say it aloud**

I’d start by asking what the browser already has cached. For a fresh HTTP/2 connection it resolves the hostname, chooses an address and route, establishes TCP and negotiates TLS while validating the service identity. It sends the request and receives an HTTP response, possibly through a proxy or CDN.

If DNS succeeds but TLS fails, I’d check identity and trust before investigating application code. A reused connection can skip setup, and HTTP/3 uses QUIC over UDP.

**Follow-up — Does every request require a new lookup?**

No. Resolver caches and connection reuse can avoid one.

</details>

[Basic ↑](#basic)

## N102

**How do you choose TCP or UDP?**

<details><summary>Answer and follow-up</summary>

P0 · Documentation-based · [N3](https://datatracker.ietf.org/doc/html/rfc9293) · [N16](https://datatracker.ietf.org/doc/html/rfc768) · [N26](https://datatracker.ietf.org/doc/html/rfc9114)

**Say it aloud**

I’d start with the delivery behavior the application needs. TCP delivers an ordered byte stream with retransmission and flow control. UDP carries independent datagrams without built-in delivery or ordering guarantees. The application protocol still determines how loss, security and message boundaries are handled.

I’d expect TCP for a typical database connection. A real-time application might prefer to discard stale data, while QUIC builds reliable streams over UDP.

**Follow-up — Does one TCP write equal one read?**

No. The application needs framing because TCP preserves a byte sequence.

</details>

[Basic ↑](#basic)

## N103

**What does the TCP three-way handshake establish?**

<details><summary>Answer and follow-up</summary>

P0 · Documentation-based · [N3](https://datatracker.ietf.org/doc/html/rfc9293) · [N1](https://man7.org/linux/man-pages/man8/ss.8.html)

**Say it aloud**

In the usual active and passive open, the client sends SYN, the server replies with SYN-ACK and the client acknowledges it. This synchronizes initial sequence numbers in both directions. It establishes transport state before the normal exchange of application data.

If a client stays in SYN-SENT I’d check the listener and return path. If TCP succeeds and the request then stalls, I’d move up to TLS and application timing.

**Follow-up — Does a successful handshake establish server identity?**

No. HTTPS authenticates the endpoint through TLS certificate validation.

</details>

[Basic ↑](#basic)

## N104

**Is 172.16.23.1 in the network 172.16.22.0/23?**

<details><summary>Answer and follow-up</summary>

P0 · Reported question, adapted · [N7](https://datatracker.ietf.org/doc/html/rfc4632) · [N27](https://datatracker.ietf.org/doc/html/rfc3021) · [E5](../research/INTERVIEW-EXPERIENCES.md#e5)

**Say it aloud**

Yes. A /23 uses 23 network bits and leaves nine host bits, giving 512 addresses. The third octet advances in blocks of two. The block beginning at 22 covers both 22 and 23. Its last address is 172.16.23.255, so the given address is inside the block and is an ordinary host address.

I’d calculate the range before debugging a route rule. A mistaken /24 could match only half the intended clients.

**Follow-up — Are there always 510 assignable addresses?**

That is a conventional IPv4 subnet count. Cloud reservations and special prefix types change usable counts.

</details>

[Basic ↑](#basic)

## N105

**What distinguishes a private address from a reachable service?**

<details><summary>Answer and follow-up</summary>

P0 · Documentation-based · [N8](https://datatracker.ietf.org/doc/html/rfc1918) · [N9](https://datatracker.ietf.org/doc/html/rfc3022) · [N2](https://man7.org/linux/man-pages/man8/ip-route.8.html)

**Say it aloud**

RFC 1918 reserves IPv4 ranges for private use. Their reachability depends on routing between networks, filtering and any translation or proxy in the path. Public addressing alone also cannot prove a service is reachable.

For an internal database I’d verify private connectivity, return routes, policy and the listening address. A public web tier can reach it privately without exposing the database directly.

**Follow-up — Which ranges are private?**

10.0.0.0/8, 172.16.0.0/12 and 192.168.0.0/16.

</details>

[Basic ↑](#basic)

## N106

**How does DNS resolution work?**

<details><summary>Answer and follow-up</summary>

P0 · Reported question, adapted · [N33](https://datatracker.ietf.org/doc/html/rfc1034) · [N4](https://datatracker.ietf.org/doc/html/rfc1035) · [N11](https://datatracker.ietf.org/doc/html/rfc2308) · [N38](https://man7.org/linux/man-pages/man5/nsswitch.conf.5.html) · [E5](../research/INTERVIEW-EXPERIENCES.md#e5)

**Say it aloud**

An application usually asks a local resolver that may consult hosts files, caches or a recursive DNS service. On a miss, recursion can follow referrals from the root through the top-level domain to an authoritative server. The result can contain addresses or aliases and is cached according to DNS rules.

When only one client fails, I’d compare its actual resolution path with a direct DNS query. A local override can make both results correct for different clients.

**Follow-up — Can failures be cached?**

Yes. Negative answers such as NXDOMAIN can be cached under defined rules.

</details>

[Basic ↑](#basic)

## N107

**How does a socket differ from a port?**

<details><summary>Answer and follow-up</summary>

P0 · Documentation-based · [N1](https://man7.org/linux/man-pages/man8/ss.8.html) · [N3](https://datatracker.ietf.org/doc/html/rfc9293) · [N32](https://man7.org/linux/man-pages/man7/tcp.7.html)

**Say it aloud**

A port is a transport-layer number. A socket is an endpoint managed by the operating system. A server can listen on a local address and port, then accept many distinct connections. Established connections are distinguished by local and remote addresses and ports within the transport protocol and network context.

I’d inspect `ss -lntp` to see whether the expected process listens on loopback or an interface that clients can reach.

**Follow-up — Can TCP and UDP both use port 53?**

Yes. They use separate transport namespaces.

</details>

[Basic ↑](#basic)

## N108

**What happens when the destination is outside the local subnet?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [N14](https://datatracker.ietf.org/doc/html/rfc826) · [N13](https://datatracker.ietf.org/doc/html/rfc4861) · [N2](https://man7.org/linux/man-pages/man8/ip-route.8.html)

**Say it aloud**

The host selects a route and usually sends the frame to a next-hop router. For IPv4 over Ethernet, ARP resolves that local next hop to a link-layer address. The IP destination normally remains the remote host as the link-layer header changes hop by hop.

I’d compare the selected gateway with the neighbor entry. Chasing the distant server’s MAC on a different subnet would lead me in the wrong direction.

**Follow-up — What changes for IPv6?**

Neighbor Discovery uses ICMPv6. IPv6 does not use ARP.

</details>

[Basic ↑](#basic)

## N109

**What does DHCP contribute when a new VM starts?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [N12](https://datatracker.ietf.org/doc/html/rfc2131) · [N4](https://datatracker.ietf.org/doc/html/rfc1035)

**Say it aloud**

A DHCPv4 client can obtain an address lease and settings such as routers and DNS servers. In the common initial exchange it discovers servers, receives offers, requests an allocation and receives acknowledgment. The configuration is time-bound and can be renewed.

If a new host has an address but cannot resolve names, I’d compare the supplied resolver and route with a working peer. A lease alone cannot establish end-to-end access.

**Follow-up — Does renewal always repeat the full exchange?**

No. A client can request renewal directly from the leasing server.

</details>

[Basic ↑](#basic)

## Intermediate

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

<details><summary>Answer and follow-up</summary>

P0 · Documentation-based · [N19](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [N20](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html) · [X18](https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html)

**Say it aloud**

Security groups are stateful allow rules associated with network interfaces. Network ACLs apply at subnet boundaries, evaluate rules in number order and support allow and deny. A permitted connection’s return traffic is handled by security-group state. A stateless ACL needs the return direction allowed independently.

For a client reaching HTTPS I’d trace outbound destination 443 and the response to the client’s actual ephemeral port range. I’d also check both route tables.

**Follow-up — Will adding an inbound security-group rule fix a missing route?**

No. Routing and policy are separate checks.

</details>

[Intermediate ↑](#intermediate)

## N202

**How does a host choose between overlapping routes?**

<details><summary>Answer and follow-up</summary>

P0 · Documentation-based · [N2](https://man7.org/linux/man-pages/man8/ip-route.8.html) · [N7](https://datatracker.ietf.org/doc/html/rfc4632) · [X18](https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html)

**Say it aloud**

I’d first identify the relevant routing rules and table. Within that lookup a more specific matching prefix normally wins. For example, a /24 for a private network takes precedence over a matching /16 and the default route. Metrics matter among otherwise comparable choices.

I’d use `ip route get 192.0.2.10` from the client context to see the selected interface, source and next hop. A policy rule or namespace can change the result.

**Follow-up — Does a successful route lookup prove delivery?**

No. It establishes a local forwarding decision only.

</details>

[Intermediate ↑](#intermediate)

## N203

**How do HTTP status codes change your investigation?**

<details><summary>Answer and follow-up</summary>

P0 · Documentation-based · [N5](https://datatracker.ietf.org/doc/html/rfc9110) · [N17](https://datatracker.ietf.org/doc/html/rfc6585)

**Say it aloud**

I’d identify the responder first. A 403 indicates refusal, a 404 means the resource is unavailable at that path or its presence is concealed, and a 429 suggests rate limiting. A 500 points to an unexpected server condition. A 502 indicates an invalid upstream response at a gateway, 503 indicates temporary unavailability and 504 means an upstream response was too late.

I’d use the request ID to find the emitting layer, then compare a working request before making changes.

**Follow-up — Can I retry every 5xx?**

No. Check idempotency, retry budget and whether a previous attempt already committed.

</details>

[Intermediate ↑](#intermediate)

## N204

**How does TLS protect an HTTPS connection?**

<details><summary>Answer and follow-up</summary>

P0 · Documentation-based · [N6](https://datatracker.ietf.org/doc/html/rfc8446) · [N25](https://datatracker.ietf.org/doc/html/rfc9525) · [N34](https://datatracker.ietf.org/doc/html/rfc6066) · [N23](https://docs.openssl.org/3.0/man1/openssl-s_client/)

**Say it aloud**

The client and server negotiate protocol details and establish protected traffic keys. In ordinary certificate-based HTTPS the client verifies the certificate chain and expected service identity. SNI can help a shared endpoint select a certificate. It does not itself validate that certificate.

If one hostname fails behind a shared load balancer, I’d test with the expected name and inspect the served chain, validity dates, client clock and trust store. I’d keep verification enabled.

**Follow-up — What does mutual TLS add?**

The server also authenticates a client certificate according to its policy.

</details>

[Intermediate ↑](#intermediate)

## N205

**Why can a NAT gateway allow outbound traffic without publishing the server?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [N9](https://datatracker.ietf.org/doc/html/rfc3022) · [N8](https://datatracker.ietf.org/doc/html/rfc1918)

**Say it aloud**

Address and port translation can map an internal outbound connection to an external address and port. Replies use the mapping to return to the initiating client. An unrelated inbound connection does not automatically have a corresponding mapping. I’d still apply explicit firewall policy.

If outbound calls fail only under heavy concurrency I’d check connection reuse, translation capacity and destination concentration before increasing timeouts.

**Follow-up — Does NAT replace routing?**

No. Both directions still need a valid network path.

</details>

[Intermediate ↑](#intermediate)

## N206

**When would you use a layer 7 load balancer instead of layer 4?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [N36](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html) · [X20](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [N5](https://datatracker.ietf.org/doc/html/rfc9110)

**Say it aloud**

I’d choose layer 7 when I need HTTP-aware decisions such as host or path routing. Layer 4 fits transport forwarding where the application protocol may be opaque. The choice also affects where I terminate TLS and which access logs are available.

For two APIs sharing a domain I’d use path rules and check each target group separately. For a raw TCP protocol I’d start with a transport-level listener.

**Follow-up — Can a healthy TCP check miss an outage?**

Yes. The port may accept connections while application operations fail.

</details>

[Intermediate ↑](#intermediate)

## N207

**What can ping and traceroute actually tell you?**

<details><summary>Answer and follow-up</summary>

P1 · Reported question, adapted · [N29](https://man7.org/linux/man-pages/man8/ping.8.html) · [N30](https://man7.org/linux/man-pages/man8/traceroute.8.html) · [N39](https://datatracker.ietf.org/doc/html/rfc791) · [E4](../research/INTERVIEW-EXPERIENCES.md#e4)

**Say it aloud**

Ping commonly measures ICMP echo reachability and round-trip time. Traceroute sends probes with increasing lifetime limits and listens for expiry or destination replies. Routers can filter or deprioritize these responses. Return paths can also differ from forward paths.

If one intermediate hop shows stars while later hops reply, I wouldn’t declare that router down. I’d compare an approved application-level check from the affected client.

**Follow-up — Does a successful ping clear the firewall?**

No. A firewall can allow ICMP while blocking the application’s transport port.

</details>

[Intermediate ↑](#intermediate)

## N208

**Why can a DNS change and a CDN change take different amounts of time?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [N4](https://datatracker.ietf.org/doc/html/rfc1035) · [N35](https://datatracker.ietf.org/doc/html/rfc9111) · [X21](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html) · [X52](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-working-with.html)

**Say it aloud**

DNS caches map names to records. A CDN can independently cache HTTP representations according to its cache key, policy and origin headers. Changing the destination does not automatically remove a response already cached at an edge.

I’d compare the client’s DNS answer with the expected endpoint and inspect response age, cache indicators and content version. Then I’d address the layer still serving the old value.

**Follow-up — Does lowering TTL now shorten every existing DNS cache entry?**

No. Previously cached answers can retain the original lifetime.

</details>

[Intermediate ↑](#intermediate)

## Advanced

- [N301 · How would you break down high request latency?](#n301)
- [N302 · How do you interpret TIME-WAIT versus CLOSE-WAIT?](#n302)
- [N303 · Why might small requests work while bigger transfers stall?](#n303)
- [N304 · Why can a DNS lookup fail only for some record types?](#n304)
- [N305 · How would you debug a dual-stack service that fails on a few clients?](#n305)

## N301

**How would you break down high request latency?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [N18](https://curl.se/docs/manpage.html) · [N5](https://datatracker.ietf.org/doc/html/rfc9110)

**Say it aloud**

I’d measure the same safe operation from an affected client and a healthy control. For a fresh direct HTTPS request I’d separate DNS, TCP connection, TLS negotiation, waiting for the first byte and downloading the response. Curl’s timing milestones are cumulative. I’d subtract adjacent milestones and check for connection reuse, proxies and redirects.

If TLS finishes at 80 milliseconds and the first byte arrives at 1.8 seconds, I’d correlate that gap with gateway and backend traces. It includes more than server CPU.

**Follow-up — Why use several samples?**

A single request can reflect a cold cache or a transient delay.

</details>

[Advanced ↑](#advanced)

## N302

**How do you interpret TIME-WAIT versus CLOSE-WAIT?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [N3](https://datatracker.ietf.org/doc/html/rfc9293) · [N1](https://man7.org/linux/man-pages/man8/ss.8.html)

**Say it aloud**

TIME-WAIT normally protects a completed active close against delayed segments and permits retransmitting a final acknowledgment. CLOSE-WAIT means the remote side sent a FIN and the local application still has to finish closing. I compare counts, age, owning process and request volume.

A busy proxy may legitimately have many TIME-WAIT sockets. A growing CLOSE-WAIT population tied to one worker after traffic falls makes me investigate socket cleanup.

**Follow-up — Would you tune kernel timers first?**

No. I’d first show a capacity or lifecycle problem and identify the owner.

</details>

[Advanced ↑](#advanced)

## N303

**Why might small requests work while bigger transfers stall?**

<details><summary>Answer and follow-up</summary>

P2 · Documentation-based · [N15](https://datatracker.ietf.org/doc/html/rfc8201) · [N28](https://datatracker.ietf.org/doc/html/rfc1191) · [N3](https://datatracker.ietf.org/doc/html/rfc9293)

**Say it aloud**

One possibility is path MTU discovery failure. Encapsulation can reduce the usable packet size. If required feedback cannot reach the sender, larger packets may repeatedly fail. I’d compare size thresholds across paths and check interface MTUs, retransmissions and network changes before deciding.

If failures begin only after a tunnel change, I’d test a corrected path on a canary. I’d also rule out upload limits and slow request processing because they can produce a similar symptom.

**Follow-up — How is IPv6 different?**

Routers do not fragment forwarded IPv6 packets. Endpoints rely on path information and suitable packet sizing.

</details>

[Advanced ↑](#advanced)

## N304

**Why can a DNS lookup fail only for some record types?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [N4](https://datatracker.ietf.org/doc/html/rfc1035) · [N11](https://datatracker.ietf.org/doc/html/rfc2308) · [N10](https://datatracker.ietf.org/doc/html/rfc7766)

**Say it aloud**

I distinguish NXDOMAIN from a successful response with no matching type and from SERVFAIL. A name can exist with an A record and no AAAA record. I’d also compare truncated UDP responses with TCP and examine resolver-specific caching behavior.

If short responses work but large responses fail, I’d check DNS transport and fallback before editing authoritative records. For an absent type I’d check the intended record set.

**Follow-up — Is DNS limited to UDP?**

No. General-purpose DNS implementations need TCP support too.

</details>

[Advanced ↑](#advanced)

## N305

**How would you debug a dual-stack service that fails on a few clients?**

<details><summary>Answer and follow-up</summary>

P2 · Documentation-based · [N2](https://man7.org/linux/man-pages/man8/ip-route.8.html) · [N13](https://datatracker.ietf.org/doc/html/rfc4861) · [N40](https://datatracker.ietf.org/doc/html/rfc8200) · [N18](https://curl.se/docs/manpage.html)

**Say it aloud**

I’d compare A and AAAA answers and test the two families independently while preserving the hostname. Clients can prefer different addresses and apply different fallback behavior. Then I’d compare routes, listeners and policy for each family. IPv4 success cannot prove IPv6 connectivity.

If IPv6 reaches the wrong target after a DNS update, I’d correct that mapping or restore a known-good endpoint and verify both paths from affected networks.

**Follow-up — Why avoid permanently forcing IPv4?**

It can hide a broken IPv6 path and leave IPv6-only clients without service.

</details>

[Advanced ↑](#advanced)

## Quick revision

Cover the cue below each P0 question. Give your answer, then follow the link for the example and follow-up.

- [N101 · Walk me through opening an HTTPS URL in a browser.](#n101)

  I’d start by asking what the browser already has cached. For a fresh HTTP/2 connection it resolves the hostname, chooses an address and route, establishes TCP and negotiates TLS while validating the service identity.

- [N102 · How do you choose TCP or UDP?](#n102)

  I’d start with the delivery behavior the application needs. TCP delivers an ordered byte stream with retransmission and flow control. UDP carries independent datagrams without built-in delivery or ordering guarantees.

- [N103 · What does the TCP three-way handshake establish?](#n103)

  In the usual active and passive open, the client sends SYN, the server replies with SYN-ACK and the client acknowledges it. This synchronizes initial sequence numbers in both directions.

- [N104 · Is 172.16.23.1 in the network 172.16.22.0/23?](#n104)

  Yes. A /23 uses 23 network bits and leaves nine host bits, giving 512 addresses. The third octet advances in blocks of two.

- [N105 · What distinguishes a private address from a reachable service?](#n105)

  RFC 1918 reserves IPv4 ranges for private use. Their reachability depends on routing between networks, filtering and any translation or proxy in the path.

- [N106 · How does DNS resolution work?](#n106)

  An application usually asks a local resolver that may consult hosts files, caches or a recursive DNS service. On a miss, recursion can follow referrals from the root through the top-level domain to an authoritative server.

- [N107 · How does a socket differ from a port?](#n107)

  A port is a transport-layer number. A socket is an endpoint managed by the operating system. A server can listen on a local address and port, then accept many distinct connections.

- [N201 · How do security groups and network ACLs differ in AWS?](#n201)

  Security groups are stateful allow rules associated with network interfaces. Network ACLs apply at subnet boundaries, evaluate rules in number order and support allow and deny.

- [N202 · How does a host choose between overlapping routes?](#n202)

  I’d first identify the relevant routing rules and table. Within that lookup a more specific matching prefix normally wins.

- [N203 · How do HTTP status codes change your investigation?](#n203)

  I’d identify the responder first. A 403 indicates refusal, a 404 means the resource is unavailable at that path or its presence is concealed, and a 429 suggests rate limiting.

- [N204 · How does TLS protect an HTTPS connection?](#n204)

  The client and server negotiate protocol details and establish protected traffic keys. In ordinary certificate-based HTTPS the client verifies the certificate chain and expected service identity.

- [N401 · An API works on localhost but another host cannot reach it. What next?](networking-scenarios-and-tricky.md#n401)

  A loopback-only listener explains direct remote failure if direct access is intended. If the correct address is listening, I’d check the client route, security policy and return path. An immediate refusal and a timeout point to different hypotheses.

- [N402 · The service works by IP but fails by hostname. How do you isolate DNS?](networking-scenarios-and-tricky.md#n402)

  I’d compare application resolution with the DNS answer and status. A mismatch suggests an override, cache or resolver path. NXDOMAIN, a missing type and a resolver timeout each require a different next check.

- [N403 · SSH to an EC2 VM times out. How would you avoid locking everyone out?](networking-scenarios-and-tricky.md#n403)

  If the TCP connection never establishes I’d check the chosen address, route, subnet ACLs, permitted source, firewall and listener via approved console access. A completed handshake followed by permission denial moves the investigation to identity and account policy.

- [N404 · TLS breaks on one hostname after certificate rotation. What do you check?](networking-scenarios-and-tricky.md#n404)

  I’d separate a name mismatch from an incomplete chain, expiry or unknown authority. If only one edge fails I’d compare its SNI mapping and chain with a healthy edge using the same trust context.

- [N405 · A gateway returns 502 or 504 after a release. Where do you look?](networking-scenarios-and-tricky.md#n405)

  A 502 with connection refusal suggests the upstream listener, port or protocol. A 504 after the upstream accepted the request pushes me toward queueing, dependency latency and timeout budgets. I’d compare logs and target-health reasons.

- [N501 · Does a curl exit code of zero mean the API succeeded?](networking-scenarios-and-tricky.md#n501)

  No. By default curl can complete an HTTP transfer successfully even when the response status is 503. I check transport status and the endpoint’s expected HTTP and content contract separately.

- [N502 · Does fetching an HTTPS URL by IP isolate DNS?](networking-scenarios-and-tricky.md#n502)

  It changes more than DNS. The URL host can change the TLS name, certificate check and HTTP virtual host.

## References

Reviewed 2026-12-29. Reference IDs point to a manual or standard and a search term. Different sections of the same manual may share a URL. Check the version on the target machine.

- [E4](../research/INTERVIEW-EXPERIENCES.md#e4) · Candidate report
- [E5](../research/INTERVIEW-EXPERIENCES.md#e5) · Candidate report
- [L3 · ps(1) - Linux manual page](https://man7.org/linux/man-pages/man1/ps.1.html) — find `defunct`
- [L12 · systemctl](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) — find `reload`
- [N1 · ss(8) - Linux manual page](https://man7.org/linux/man-pages/man8/ss.8.html) — find `listening`
- [N2 · ip-route(8) - Linux manual page](https://man7.org/linux/man-pages/man8/ip-route.8.html) — find `get`
- [N3 · RFC 9293 - Transmission Control Protocol (TCP)](https://datatracker.ietf.org/doc/html/rfc9293) — find `TIME-WAIT`
- [N4 · RFC 1035 - Domain names - implementation and specification](https://datatracker.ietf.org/doc/html/rfc1035) — find `TTL`
- [N5 · RFC 9110 - HTTP Semantics](https://datatracker.ietf.org/doc/html/rfc9110) — find `504`
- [N6 · RFC 8446 - The Transport Layer Security (TLS) Protocol Version 1.3](https://datatracker.ietf.org/doc/html/rfc8446) — find `handshake`
- [N7 · RFC 4632 - Classless Inter-domain Routing (CIDR): The Internet Address Assignment and Aggregation Plan](https://datatracker.ietf.org/doc/html/rfc4632) — find `prefix`
- [N8 · RFC 1918 - Address Allocation for Private Internets](https://datatracker.ietf.org/doc/html/rfc1918) — find `private`
- [N9 · RFC 3022 - Traditional IP Network Address Translator (Traditional NAT)](https://datatracker.ietf.org/doc/html/rfc3022) — find `NAPT`
- [N10 · RFC 7766 - DNS Transport over TCP - Implementation Requirements](https://datatracker.ietf.org/doc/html/rfc7766) — find `TCP`
- [N11 · RFC 2308 - Negative Caching of DNS Queries (DNS NCACHE)](https://datatracker.ietf.org/doc/html/rfc2308) — find `NXDOMAIN`
- [N12 · RFC 2131 - Dynamic Host Configuration Protocol](https://datatracker.ietf.org/doc/html/rfc2131) — find `DHCPACK`
- [N13 · RFC 4861 - Neighbor Discovery for IP version 6 (IPv6)](https://datatracker.ietf.org/doc/html/rfc4861) — find `neighbor`
- [N14 · RFC 826 - An Ethernet Address Resolution Protocol: Or Converting Network Protocol Addresses to 48.bit Ethernet Address for Transmission on Ethernet Hardware](https://datatracker.ietf.org/doc/html/rfc826) — find `address`
- [N15 · RFC 8201 - Path MTU Discovery for IP version 6](https://datatracker.ietf.org/doc/html/rfc8201) — find `MTU`
- [N16 · RFC 768 - User Datagram Protocol](https://datatracker.ietf.org/doc/html/rfc768) — find `datagram`
- [N17 · RFC 6585 - Additional HTTP Status Codes](https://datatracker.ietf.org/doc/html/rfc6585) — find `429`
- [N18 · curl - How To Use](https://curl.se/docs/manpage.html) — find `--resolve`
- [N19 · Control subnet traffic with network access control lists - Amazon Virtual Private Cloud](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) — find `stateless`
- [N20 · Control traffic to your AWS resources using security groups - Amazon Virtual Private Cloud](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html) — find `stateful`
- [N21 · getent(1) - Linux manual page](https://man7.org/linux/man-pages/man1/getent.1.html) — find `ahosts`
- [N22 · ssh(1) - Linux manual page](https://man7.org/linux/man-pages/man1/ssh.1.html) — find `verbose`
- [N23 · openssl-s_client - OpenSSL Documentation](https://docs.openssl.org/3.0/man1/openssl-s_client/) — find `verify_hostname`
- [N24 · Manual Pages — BIND 9 9.21.30-dev documentation](https://bind9.readthedocs.io/en/latest/manpages.html) — find `+tcp`
- [N25 · RFC 9525 - Service Identity in TLS](https://datatracker.ietf.org/doc/html/rfc9525) — find `identity`
- [N26 · RFC 9114 - HTTP/3](https://datatracker.ietf.org/doc/html/rfc9114) — find `QUIC`
- [N27 · RFC 3021 - Using 31-Bit Prefixes on IPv4 Point-to-Point Links](https://datatracker.ietf.org/doc/html/rfc3021) — find `point-to-point`
- [N28 · RFC 1191 - Path MTU discovery](https://datatracker.ietf.org/doc/html/rfc1191) — find `fragmentation`
- [N29 · ping(8) - Linux manual page](https://man7.org/linux/man-pages/man8/ping.8.html) — find `ECHO`
- [N30 · traceroute(8) - Linux manual page](https://man7.org/linux/man-pages/man8/traceroute.8.html) — find `TTL`
- [N32 · tcp(7) - Linux manual page](https://man7.org/linux/man-pages/man7/tcp.7.html) — find `TCP`
- [N33 · RFC 1034 - Domain names - concepts and facilities](https://datatracker.ietf.org/doc/html/rfc1034) — find `resolver`
- [N34 · RFC 6066 - Transport Layer Security (TLS) Extensions: Extension Definitions](https://datatracker.ietf.org/doc/html/rfc6066) — find `server name`
- [N35 · RFC 9111 - HTTP Caching](https://datatracker.ietf.org/doc/html/rfc9111) — find `freshness`
- [N36 · What is an Application Load Balancer? - Elastic Load Balancing](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html) — find `application layer`
- [N37 · ssh_config(5) - Linux manual page](https://man7.org/linux/man-pages/man5/ssh_config.5.html) — find `StrictHostKeyChecking`
- [N38 · nsswitch.conf(5) - Linux manual page](https://man7.org/linux/man-pages/man5/nsswitch.conf.5.html) — find `hosts`
- [N39 · RFC 791 - Internet Protocol](https://datatracker.ietf.org/doc/html/rfc791) — find `time to live`
- [N40 · RFC 8200 - Internet Protocol, Version 6 (IPv6) Specification](https://datatracker.ietf.org/doc/html/rfc8200) — find `address`
- [X18 · How route priority works - Amazon Virtual Private Cloud](https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html) — find `longest`
- [X20 · Health checks for Application Load Balancer target groups - Elastic Load Balancing](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) — find `reason`
- [X21 · Manage how long content stays in the cache (expiration) - Amazon CloudFront](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html) — find `TTL`
- [X40 · Module ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) — find `proxy_read_timeout`
- [X52 · Working with hosted zones - Amazon Route 53](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-working-with.html) — find `hosted zone`

[Home](../README.md) · [Concepts](../interview-questions/networking-concepts.md) · [Scenarios and tricky](../interview-questions/networking-scenarios-and-tricky.md) · [Debug](../cheatsheets/networking.md) · [Speaking guide](../SPEAKING.md)
