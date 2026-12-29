# Networking · 100 interview questions

[Home](../README.md) · [Concepts](../interview-questions/networking-concepts.md) · [Scenarios and tricky](../interview-questions/networking-scenarios-and-tricky.md) · [Debug](../cheatsheets/networking.md) · [Speaking guide](../SPEAKING.md)

[Basic · 35](#basic) · [Intermediate · 35](#intermediate) · [Advanced · 30](#advanced) · [Quick revision](#quick-revision) · [References](#references)

Practise following one request from the affected client to its dependency. Draw the forward and return paths before changing cloud policy. Commands use a GNU/Linux client and fictional service names. No live target is required for the reasoning exercises.

**Practise aloud.** Start with the decision, explain the mechanism and show how you’d verify it. Pick one follow-up that changes your initial answer. For a short round try [HTTPS](#n101), [subnet math](#n116), [ACL return traffic](#n213), [latency](#n301) and [a failed deployment](networking-scenarios-and-tricky.md#n417).

**P0** essentials · **P1** practical depth · **P2** specialist trade-offs. E links identify interview themes. RFCs, implementation manuals and vendor references support the technical details. Read the [safety guide](../cheatsheets/networking.md#probe-safety) before applying examples.

## Basic

- [P0 · N101 · Walk me through opening an HTTPS URL in a browser.](#n101)
- [P0 · N102 · How do you choose TCP or UDP?](#n102)
- [P0 · N103 · What does the TCP three-way handshake establish?](#n103)
- [P0 · N104 · Is 172.16.23.1 in the network 172.16.22.0/23?](#n104)
- [P0 · N105 · What distinguishes a private address from a reachable service?](#n105)
- [P0 · N106 · How does DNS resolution work?](#n106)
- [P0 · N107 · How does a socket differ from a port?](#n107)
- [P1 · N108 · What happens when the destination is outside the local subnet?](#n108)
- [P1 · N109 · What does DHCP contribute when a new VM starts?](#n109)
- [P0 · N110 · How do you use the OSI model when a website fails?](#n110)
- [P0 · N111 · What happens to an HTTP request as it moves down the TCP/IP stack?](#n111)
- [P0 · N112 · What is the difference between a switch and a router?](#n112)
- [P0 · N113 · How do MAC and IP addresses work together when a server calls an off-site API?](#n113)
- [P1 · N114 · How does ARP work and what would a failed neighbor entry tell you?](#n114)
- [P1 · N115 · What is a VLAN and how does a trunk differ from an access port?](#n115)
- [P0 · N116 · Given 10.20.5.77/27, what are the network, broadcast and usable addresses?](#n116)
- [P0 · N117 · How would you subdivide a /24 into four equal subnets?](#n117)
- [P1 · N118 · When would you use /32, /31 and /30 in IPv4?](#n118)
- [P0 · N119 · How would you explain IPv6 to a team moving from IPv4?](#n119)
- [P1 · N120 · What are loopback, link-local and unique-local IPv6 addresses for?](#n120)
- [P0 · N121 · Which IPv4 address ranges would you recognize in a network diagram?](#n121)
- [P0 · N122 · What is ICMP useful for beyond ping?](#n122)
- [P1 · N123 · Why do packets have a TTL or hop limit?](#n123)
- [P0 · N124 · How can many clients connect to the same server port simultaneously?](#n124)
- [P0 · N125 · Which service ports would you check first during a deployment?](#n125)
- [P0 · N126 · How does TCP handle missing or reordered data?](#n126)
- [P1 · N127 · When would you choose UDP even though packets can be lost?](#n127)
- [P0 · N128 · What do A, AAAA, CNAME, MX, NS and PTR records do?](#n128)
- [P1 · N129 · How do forward and reverse DNS differ in an incident?](#n129)
- [P0 · N130 · What is the difference between an authoritative DNS server and a recursive resolver?](#n130)
- [P0 · N131 · How would you explain the main HTTP methods to an interviewer?](#n131)
- [P0 · N132 · What is the difference between HTTP and HTTPS from an operations perspective?](#n132)
- [P0 · N133 · What is a forward proxy versus a reverse proxy?](#n133)
- [P0 · N134 · Why would you place a CDN in front of an application?](#n134)
- [P0 · N135 · How do you decide whether an AWS subnet is public or private?](#n135)

## N101

**Walk me through opening an HTTPS URL in a browser.**

<details><summary>P0 · Spoken answer and follow-up</summary>

I’d start by asking what the browser already has cached. For a fresh HTTP/2 connection it resolves the hostname, chooses an address and route, establishes TCP and negotiates TLS while validating the service identity. It sends the request and receives an HTTP response, possibly through a proxy or CDN.

If DNS succeeds but TLS fails, I’d check identity and trust before investigating application code. A reused connection can skip setup, and HTTP/3 uses QUIC over UDP.

**Follow-up — Does every request require a new lookup?**

No. Resolver caches and connection reuse can avoid one.

Adapted report · [RFC 1035](https://datatracker.ietf.org/doc/html/rfc1035) · [RFC 8446](https://datatracker.ietf.org/doc/html/rfc8446) · [RFC 1034](https://datatracker.ietf.org/doc/html/rfc1034) · [RFC 9114](https://datatracker.ietf.org/doc/html/rfc9114) · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [E5](../research/INTERVIEW-EXPERIENCES.md#e5) · [E30](../research/INTERVIEW-EXPERIENCES.md#e30)

</details>

[Basic ↑](#basic)

## N102

**How do you choose TCP or UDP?**

<details><summary>P0 · Spoken answer and follow-up</summary>

I’d start with the delivery behavior the application needs. TCP delivers an ordered byte stream with retransmission and flow control. UDP carries independent datagrams without built-in delivery or ordering guarantees. The application protocol still determines how loss, security and message boundaries are handled.

I’d expect TCP for a typical database connection. A real-time application might prefer to discard stale data, while QUIC builds reliable streams over UDP.

**Follow-up — Does one TCP write equal one read?**

No. The application needs framing because TCP preserves a byte sequence.

Original on a reported topic · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293) · [RFC 768](https://datatracker.ietf.org/doc/html/rfc768) · [RFC 9114](https://datatracker.ietf.org/doc/html/rfc9114) · [E29](../research/INTERVIEW-EXPERIENCES.md#e29)

</details>

[Basic ↑](#basic)

## N103

**What does the TCP three-way handshake establish?**

<details><summary>P0 · Spoken answer and follow-up</summary>

In the usual active and passive open, the client sends SYN, the server replies with SYN-ACK and the client acknowledges it. This synchronizes initial sequence numbers in both directions. It establishes transport state before the normal exchange of application data.

If a client stays in SYN-SENT I’d check the listener and return path. If TCP succeeds and the request then stalls, I’d move up to TLS and application timing.

**Follow-up — Does a successful handshake establish server identity?**

No. HTTPS authenticates the endpoint through TLS certificate validation.

Original on a reported topic · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293) · [ss(8)](https://man7.org/linux/man-pages/man8/ss.8.html) · [E29](../research/INTERVIEW-EXPERIENCES.md#e29)

</details>

[Basic ↑](#basic)

## N104

**Is 172.16.23.1 in the network 172.16.22.0/23?**

<details><summary>P0 · Spoken answer and follow-up</summary>

Yes. A /23 uses 23 network bits and leaves nine host bits, giving 512 addresses. The third octet advances in blocks of two. The block beginning at 22 covers both 22 and 23. Its last address is 172.16.23.255, so the given address is inside the block and is an ordinary host address.

I’d calculate the range before debugging a route rule. A mistaken /24 could match only half the intended clients.

**Follow-up — Are there always 510 assignable addresses?**

That is a conventional IPv4 subnet count. Cloud reservations and special prefix types change usable counts.

Adapted report · [RFC 4632](https://datatracker.ietf.org/doc/html/rfc4632) · [RFC 3021](https://datatracker.ietf.org/doc/html/rfc3021) · [E5](../research/INTERVIEW-EXPERIENCES.md#e5)

</details>

[Basic ↑](#basic)

## N105

**What distinguishes a private address from a reachable service?**

<details><summary>P0 · Spoken answer and follow-up</summary>

RFC 1918 reserves IPv4 ranges for private use. Their reachability depends on routing between networks, filtering and any translation or proxy in the path. Public addressing alone also cannot prove a service is reachable.

For an internal database I’d verify private connectivity, return routes, policy and the listening address. A public web tier can reach it privately without exposing the database directly.

**Follow-up — Which ranges are private?**

10.0.0.0/8, 172.16.0.0/12 and 192.168.0.0/16.

Documentation-based · [RFC 1918](https://datatracker.ietf.org/doc/html/rfc1918) · [RFC 3022](https://datatracker.ietf.org/doc/html/rfc3022) · [ip-route(8)](https://man7.org/linux/man-pages/man8/ip-route.8.html)

</details>

[Basic ↑](#basic)

## N106

**How does DNS resolution work?**

<details><summary>P0 · Spoken answer and follow-up</summary>

An application usually asks a local resolver that may consult hosts files, caches or a recursive DNS service. On a miss, recursion can follow referrals from the root through the top-level domain to an authoritative server. The result can contain addresses or aliases and is cached according to DNS rules.

When only one client fails, I’d compare its actual resolution path with a direct DNS query. A local override can make both results correct for different clients.

**Follow-up — Can failures be cached?**

Yes. Negative answers such as NXDOMAIN can be cached under defined rules.

Adapted report · [RFC 1034](https://datatracker.ietf.org/doc/html/rfc1034) · [RFC 1035](https://datatracker.ietf.org/doc/html/rfc1035) · [RFC 2308](https://datatracker.ietf.org/doc/html/rfc2308) · [nsswitch.conf(5)](https://man7.org/linux/man-pages/man5/nsswitch.conf.5.html) · [E5](../research/INTERVIEW-EXPERIENCES.md#e5) · [E29](../research/INTERVIEW-EXPERIENCES.md#e29)

</details>

[Basic ↑](#basic)

## N107

**How does a socket differ from a port?**

<details><summary>P0 · Spoken answer and follow-up</summary>

A port is a transport-layer number. A socket is an endpoint managed by the operating system. A server can listen on a local address and port, then accept many distinct connections. Established connections are distinguished by local and remote addresses and ports within the transport protocol and network context.

I’d inspect `ss -lntp` to see whether the expected process listens on loopback or an interface that clients can reach.

**Follow-up — Can TCP and UDP both use port 53?**

Yes. They use separate transport namespaces.

Documentation-based · [ss(8)](https://man7.org/linux/man-pages/man8/ss.8.html) · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293) · [tcp(7)](https://man7.org/linux/man-pages/man7/tcp.7.html)

</details>

[Basic ↑](#basic)

## N108

**What happens when the destination is outside the local subnet?**

<details><summary>P1 · Spoken answer and follow-up</summary>

The host selects a route and usually sends the frame to a next-hop router. For IPv4 over Ethernet, ARP resolves that local next hop to a link-layer address. The IP destination normally remains the remote host as the link-layer header changes hop by hop.

I’d compare the selected gateway with the neighbor entry. Chasing the distant server’s MAC on a different subnet would lead me in the wrong direction.

**Follow-up — What changes for IPv6?**

Neighbor Discovery uses ICMPv6. IPv6 does not use ARP.

Documentation-based · [RFC 826](https://datatracker.ietf.org/doc/html/rfc826) · [RFC 4861](https://datatracker.ietf.org/doc/html/rfc4861) · [ip-route(8)](https://man7.org/linux/man-pages/man8/ip-route.8.html) · [ip-neighbour(8)](https://man7.org/linux/man-pages/man8/ip-neighbour.8.html)

</details>

[Basic ↑](#basic)

## N109

**What does DHCP contribute when a new VM starts?**

<details><summary>P1 · Spoken answer and follow-up</summary>

A DHCPv4 client can obtain an address lease and settings such as routers and DNS servers. In the common initial exchange it discovers servers, receives offers, requests an allocation and receives acknowledgment. The configuration is time-bound and can be renewed.

If a new host has an address but cannot resolve names, I’d compare the supplied resolver and route with a working peer. A lease alone cannot establish end-to-end access.

**Follow-up — Does renewal always repeat the full exchange?**

No. A client can request renewal directly from the leasing server.

Documentation-based · [RFC 2131](https://datatracker.ietf.org/doc/html/rfc2131) · [RFC 1035](https://datatracker.ietf.org/doc/html/rfc1035) · [RFC 2132](https://datatracker.ietf.org/doc/html/rfc2132)

</details>

[Basic ↑](#basic)

## N110

**How do you use the OSI model when a website fails?**

<details><summary>P0 · Spoken answer and follow-up</summary>

I use the layers to decide what to rule out next. I’d check the interface and link, local neighbor reachability, IP routing and then the transport connection. For HTTPS I’d separate TLS negotiation from the HTTP response. If I already have an HTTP 403 from the intended gateway, I’d start with its access decision and request logs. Repeating physical checks would add little.

**Follow-up — Where does TLS fit?**

In a typical HTTPS over TCP stack it operates between HTTP and TCP. The OSI labels are a teaching aid.

Original on a reported topic · [RFC 1122](https://datatracker.ietf.org/doc/html/rfc1122) · [RFC 1812](https://datatracker.ietf.org/doc/html/rfc1812) · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [RFC 8446](https://datatracker.ietf.org/doc/html/rfc8446) · [E30](../research/INTERVIEW-EXPERIENCES.md#e30)

</details>

[Basic ↑](#basic)

## N111

**What happens to an HTTP request as it moves down the TCP/IP stack?**

<details><summary>P0 · Spoken answer and follow-up</summary>

For HTTP over TCP, the application produces bytes, TLS may protect them, TCP moves a stream in segments and IP carries packets across networks. On Ethernet each local transmission uses a frame. The receiver processes those layers in reverse. A large HTTP response can span many segments, and a single read in my application may return only part of a message.

**Follow-up — Why care when reading a trace?**

A packet boundary rarely tells me where the application message ends.

Original on a reported topic · [RFC 1122](https://datatracker.ietf.org/doc/html/rfc1122) · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293) · [RFC 768](https://datatracker.ietf.org/doc/html/rfc768) · [RFC 791](https://datatracker.ietf.org/doc/html/rfc791) · [E30](../research/INTERVIEW-EXPERIENCES.md#e30)

</details>

[Basic ↑](#basic)

## N112

**What is the difference between a switch and a router?**

<details><summary>P0 · Spoken answer and follow-up</summary>

A Layer 2 switch forwards frames within a broadcast domain using MAC addresses. A router looks up the destination IP to move a packet between networks. For two hosts in separate VLANs I’d verify the gateway and the policy between them, even if their cables enter the same device. One physical switch can also perform routing when configured for Layer 3.

**Follow-up — Does a switch need an IP to forward ordinary frames?**

Basic Layer 2 forwarding uses its MAC table. Management and routing have separate address requirements.

Original on a reported topic · [RFC 826](https://datatracker.ietf.org/doc/html/rfc826) · [RFC 1812](https://datatracker.ietf.org/doc/html/rfc1812) · [Linux bridge](https://docs.kernel.org/networking/bridge.html) · [E29](../research/INTERVIEW-EXPERIENCES.md#e29) · [Cisco switching](https://www.cisco.com/c/en/us/solutions/small-business/resource-center/networking/network-switch-vs-router.html)

</details>

[Basic ↑](#basic)

## N113

**How do MAC and IP addresses work together when a server calls an off-site API?**

<details><summary>P0 · Spoken answer and follow-up</summary>

The destination IP identifies the remote endpoint for routing. The local Ethernet frame is addressed to the next hop’s MAC, usually the gateway. Each routed link gets new link-layer headers. If a service on another network is unreachable, I’d check the gateway’s neighbor entry on my host. I don’t expect a local MAC entry for every remote server.

**Follow-up — Can the IP addresses change along the path?**

Yes. A translation device can rewrite addresses, and a proxy starts a separate connection.

Original on a reported topic · [RFC 826](https://datatracker.ietf.org/doc/html/rfc826) · [RFC 4861](https://datatracker.ietf.org/doc/html/rfc4861) · [ip-neighbour(8)](https://man7.org/linux/man-pages/man8/ip-neighbour.8.html) · [E35](../research/INTERVIEW-EXPERIENCES.md#e35)

</details>

[Basic ↑](#basic)

## N114

**How does ARP work and what would a failed neighbor entry tell you?**

<details><summary>P1 · Spoken answer and follow-up</summary>

On a typical IPv4 Ethernet LAN, a host broadcasts a request asking which interface owns an on-link IP. The owner normally replies with its MAC, which the sender caches. A persistent FAILED entry for the selected gateway makes me check the local interface, subnet mask and VLAN. A stale cached entry alone is common and doesn’t prove an outage.

**Follow-up — What replaces ARP in IPv6?**

Neighbor Discovery uses ICMPv6 neighbor solicitation and advertisement.

Original on a reported topic · [RFC 826](https://datatracker.ietf.org/doc/html/rfc826) · [ip-neighbour(8)](https://man7.org/linux/man-pages/man8/ip-neighbour.8.html) · [RFC 4861](https://datatracker.ietf.org/doc/html/rfc4861) · [E30](../research/INTERVIEW-EXPERIENCES.md#e30)

</details>

[Basic ↑](#basic)

## N115

**What is a VLAN and how does a trunk differ from an access port?**

<details><summary>P1 · Spoken answer and follow-up</summary>

A VLAN defines a Layer 2 broadcast domain. A typical access port connects an endpoint to one untagged VLAN. A trunk can carry several VLANs using tags, with possible native VLAN exceptions. If only the application VLAN fails after a switch change, I’d compare allowed VLANs and tagging at both ends before changing IP routes.

**Follow-up — Can VLANs communicate directly?**

Traffic between different VLANs normally needs Layer 3 forwarding and any applicable policy.

Original on a reported topic · [Linux bridge](https://docs.kernel.org/networking/bridge.html) · [ip-link(8)](https://man7.org/linux/man-pages/man8/ip-link.8.html) · [bridge(8)](https://man7.org/linux/man-pages/man8/bridge.8.html) · [E36](../research/INTERVIEW-EXPERIENCES.md#e36)

</details>

[Basic ↑](#basic)

## N116

**Given 10.20.5.77/27, what are the network, broadcast and usable addresses?**

<details><summary>P0 · Spoken answer and follow-up</summary>

A /27 leaves five host bits, giving blocks of 32. The address 77 falls in the 64 through 95 block. The network is 10.20.5.64 and the conventional broadcast is 10.20.5.95. On an ordinary IPv4 LAN, hosts run from .65 through .94. For an AWS subnet I’d apply the provider’s reservation policy before promising capacity.

**Follow-up — What is the dotted mask?**

255.255.255.224. The last octet has three network bits set.

Original on a reported topic · [RFC 4632](https://datatracker.ietf.org/doc/html/rfc4632) · [RFC 3021](https://datatracker.ietf.org/doc/html/rfc3021) · [AWS subnet sizes](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html) · [E35](../research/INTERVIEW-EXPERIENCES.md#e35)

</details>

[Basic ↑](#basic)

## N117

**How would you subdivide a /24 into four equal subnets?**

<details><summary>P0 · Spoken answer and follow-up</summary>

I’d borrow two host bits to create four /26 networks. In 10.0.8.0/24 the starting addresses are .0, .64, .128 and .192. Each range contains 64 addresses. I’d map each subnet to its role and availability zone and account for reservations and temporary scale-out before assigning it. Four equally sized subnets are convenient only if demand is similar.

**Follow-up — How many hosts fit on an ordinary /26?**

Usually 62. A standard AWS IPv4 subnet of that size has 59 assignable addresses.

Original on a reported topic · [RFC 4632](https://datatracker.ietf.org/doc/html/rfc4632) · [AWS subnet sizes](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html) · [E39](../research/INTERVIEW-EXPERIENCES.md#e39)

</details>

[Basic ↑](#basic)

## N118

**When would you use /32, /31 and /30 in IPv4?**

<details><summary>P1 · Spoken answer and follow-up</summary>

A /32 represents one address and is useful for an exact host route. A /31 can number the two ends of a supported point-to-point link. A conventional /30 contains four addresses and normally leaves two host addresses. I’d check the platform’s rules first because a cloud provider can require a larger subnet even when a route may be as narrow as /32.

**Follow-up — Is a /32 a complete subnet for two hosts?**

It names one address. Any peer reachability requires additional routing or link configuration.

Documentation-based · [RFC 4632](https://datatracker.ietf.org/doc/html/rfc4632) · [RFC 3021](https://datatracker.ietf.org/doc/html/rfc3021) · [ip-route(8)](https://man7.org/linux/man-pages/man8/ip-route.8.html)

</details>

[Basic ↑](#basic)

## N119

**How would you explain IPv6 to a team moving from IPv4?**

<details><summary>P0 · Spoken answer and follow-up</summary>

IPv6 has 128-bit addresses and uses hexadecimal groups. One run of zero groups can be compressed with a double colon. I’d plan a dual-stack rollout with separate address records, routes, listeners and access rules. IPv6 uses multicast rather than broadcast, and Neighbor Discovery relies on ICMPv6. I’d verify both families because a successful IPv4 test can mask an incomplete rollout.

**Follow-up — Is every IPv6 address public?**

No. Loopback, link-local and unique-local ranges have different scope and routing expectations.

Original on a reported topic · [RFC 4291](https://datatracker.ietf.org/doc/html/rfc4291) · [RFC 8200](https://datatracker.ietf.org/doc/html/rfc8200) · [RFC 4861](https://datatracker.ietf.org/doc/html/rfc4861) · [E30](../research/INTERVIEW-EXPERIENCES.md#e30)

</details>

[Basic ↑](#basic)

## N120

**What are loopback, link-local and unique-local IPv6 addresses for?**

<details><summary>P1 · Spoken answer and follow-up</summary>

Loopback `::1` reaches the local host. A link-local address under fe80::/10 is scoped to a link and commonly appears as a next hop. A unique-local prefix in fc00::/7 is intended for internal use. When I see the same link-local address on two interfaces I’d include the interface scope in the diagnosis. The address text alone can be ambiguous.

**Follow-up — Can a router forward a link-local packet to another link?**

It must keep link-local traffic within its scope.

Documentation-based · [RFC 4291](https://datatracker.ietf.org/doc/html/rfc4291) · [RFC 4007](https://datatracker.ietf.org/doc/html/rfc4007) · [RFC 4193](https://datatracker.ietf.org/doc/html/rfc4193) · [RFC 4861](https://datatracker.ietf.org/doc/html/rfc4861)

</details>

[Basic ↑](#basic)

## N121

**Which IPv4 address ranges would you recognize in a network diagram?**

<details><summary>P0 · Spoken answer and follow-up</summary>

I’d recognize 10.0.0.0/8, 172.16.0.0/12 and 192.168.0.0/16 as private ranges. I’d also distinguish 127.0.0.0/8 loopback, 169.254.0.0/16 link-local and 100.64.0.0/10 shared address space. Seeing one of these tells me to check its intended scope and routing. I’d avoid treating every address outside the private ranges as globally reachable.

**Follow-up — Is 172.32.1.1 private under RFC 1918?**

No. The private 172 range ends at 172.31.255.255.

Documentation-based · [RFC 1918](https://datatracker.ietf.org/doc/html/rfc1918) · [IPv4 special addresses](https://www.iana.org/assignments/iana-ipv4-special-registry/iana-ipv4-special-registry.xhtml) · [RFC 5737](https://datatracker.ietf.org/doc/html/rfc5737)

</details>

[Basic ↑](#basic)

## N122

**What is ICMP useful for beyond ping?**

<details><summary>P0 · Spoken answer and follow-up</summary>

ICMP carries control and error information. A router can report that a packet’s lifetime expired or that it was too large for a link. Those messages help traceroute and path MTU discovery. If small checks pass while larger transfers stall, I’d review the handling of required ICMP messages. I’d preserve necessary network feedback when defining a filtering policy.

**Follow-up — Does ICMP use a TCP port?**

No. It has its own protocol and messages identified by type and code.

Original on a reported topic · [RFC 792](https://datatracker.ietf.org/doc/html/rfc792) · [RFC 4443](https://datatracker.ietf.org/doc/html/rfc4443) · [ping(8)](https://man7.org/linux/man-pages/man8/ping.8.html) · [RFC 8201](https://datatracker.ietf.org/doc/html/rfc8201) · [E31](../research/INTERVIEW-EXPERIENCES.md#e31)

</details>

[Basic ↑](#basic)

## N123

**Why do packets have a TTL or hop limit?**

<details><summary>P1 · Spoken answer and follow-up</summary>

It bounds how far a packet can circulate when routes form a loop. IPv4 routers reduce TTL during forwarding. IPv6 uses a Hop Limit. A packet that reaches its limit is discarded and may generate a Time Exceeded response. I’d use that behavior to interpret a path trace and compare repeated addresses against the routing configuration.

**Follow-up — Is this the same as DNS TTL?**

No. A DNS TTL limits cache reuse over time. An IP lifetime field limits packet forwarding.

Documentation-based · [RFC 791](https://datatracker.ietf.org/doc/html/rfc791) · [RFC 8200](https://datatracker.ietf.org/doc/html/rfc8200) · [RFC 1035](https://datatracker.ietf.org/doc/html/rfc1035)

</details>

[Basic ↑](#basic)

## N124

**How can many clients connect to the same server port simultaneously?**

<details><summary>P0 · Spoken answer and follow-up</summary>

For TCP, a connection is distinguished by the local and remote address and port pair within the relevant network context. Several clients can reach the same destination on 443 using different source ports or addresses. I’d use the protocol as well when correlating flow records. A listener on one port does not limit the server to one client.

**Follow-up — Can TCP and UDP both use 443?**

Yes. They have distinct transport namespaces. HTTP/3 commonly uses QUIC over UDP.

Documentation-based · [RFC 6335](https://datatracker.ietf.org/doc/html/rfc6335) · [RFC 6056](https://datatracker.ietf.org/doc/html/rfc6056) · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293) · [RFC 768](https://datatracker.ietf.org/doc/html/rfc768) · [Service names and ports](https://www.iana.org/assignments/service-names-port-numbers/service-names-port-numbers.xhtml)

</details>

[Basic ↑](#basic)

## N125

**Which service ports would you check first during a deployment?**

<details><summary>P0 · Spoken answer and follow-up</summary>

I start with the service contract. Common defaults are TCP 22 for SSH, TCP 80 for HTTP and TCP 443 for HTTPS. DNS commonly needs UDP and TCP 53. A proxy might accept 443 and send requests to an application on 8080, with a different health port. I’d trace each hop instead of assuming one port number applies throughout.

**Follow-up — Does a listener on 443 prove HTTPS?**

No. The configured application protocol and a verified handshake establish what it serves.

Documentation-based · [Service names and ports](https://www.iana.org/assignments/service-names-port-numbers/service-names-port-numbers.xhtml) · [RFC 6335](https://datatracker.ietf.org/doc/html/rfc6335) · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [RFC 1035](https://datatracker.ietf.org/doc/html/rfc1035) · [ssh(1)](https://man7.org/linux/man-pages/man1/ssh.1.html)

</details>

[Basic ↑](#basic)

## N126

**How does TCP handle missing or reordered data?**

<details><summary>P0 · Spoken answer and follow-up</summary>

TCP numbers bytes and acknowledges the next expected position. A receiver can buffer out-of-order data while waiting for a gap. The sender may retransmit based on acknowledgement patterns or a timer. The application gets an ordered byte stream, which is useful for HTTP. The trade-off is that an early gap can delay later data already received.

**Follow-up — Does TCP remove the need for application framing?**

No. The receiver still needs a way to find the end of each message.

Documentation-based · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293) · [tcp(7)](https://man7.org/linux/man-pages/man7/tcp.7.html) · [RFC 5681](https://datatracker.ietf.org/doc/html/rfc5681)

</details>

[Basic ↑](#basic)

## N127

**When would you choose UDP even though packets can be lost?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d use it when message boundaries or timeliness matter and the application has a clear loss policy. For live audio, a late packet may be less useful than moving ahead. A DNS client can retry a bounded query. QUIC also runs over UDP and supplies its own reliability and congestion control. I’d choose the application protocol first and verify its behavior under loss.

**Follow-up — Can UDP datagrams arrive twice?**

Yes. Delivery, ordering and deduplication are application or higher-protocol responsibilities.

Original on a reported topic · [RFC 768](https://datatracker.ietf.org/doc/html/rfc768) · [udp(7)](https://man7.org/linux/man-pages/man7/udp.7.html) · [RFC 9000](https://datatracker.ietf.org/doc/html/rfc9000) · [E33](../research/INTERVIEW-EXPERIENCES.md#e33)

</details>

[Basic ↑](#basic)

## N128

**What do A, AAAA, CNAME, MX, NS and PTR records do?**

<details><summary>P0 · Spoken answer and follow-up</summary>

A and AAAA publish IPv4 and IPv6 addresses. CNAME points one name to a canonical name. MX identifies mail exchangers, NS names the authoritative servers and PTR is commonly used for reverse lookup. For a new API I’d check the alias chain and both address families. An unrelated successful mail or reverse lookup tells me little about the API endpoint.

**Follow-up — Where would you find a service port in DNS?**

An SRV record can include a port when the client supports service discovery through SRV.

Original on a reported topic · [RFC 1035](https://datatracker.ietf.org/doc/html/rfc1035) · [RFC 1034](https://datatracker.ietf.org/doc/html/rfc1034) · [RFC 3596](https://datatracker.ietf.org/doc/html/rfc3596) · [RFC 2782](https://datatracker.ietf.org/doc/html/rfc2782) · [E32](../research/INTERVIEW-EXPERIENCES.md#e32)

</details>

[Basic ↑](#basic)

## N129

**How do forward and reverse DNS differ in an incident?**

<details><summary>P1 · Spoken answer and follow-up</summary>

Forward resolution usually maps a name to addresses. Reverse resolution queries the address’s reverse namespace for PTR records. They can be managed by different administrators. If the API hostname resolves correctly but its IP has no PTR, I’d check whether the affected client requires reverse identity. I wouldn’t change the application’s forward record merely to satisfy a reverse lookup.

**Follow-up — Does a PTR record prove TLS identity?**

No. The client validates the intended service name against the certificate.

Original on a reported topic · [RFC 1035](https://datatracker.ietf.org/doc/html/rfc1035) · [RFC 1034](https://datatracker.ietf.org/doc/html/rfc1034) · [RFC 3596](https://datatracker.ietf.org/doc/html/rfc3596) · [E32](../research/INTERVIEW-EXPERIENCES.md#e32)

</details>

[Basic ↑](#basic)

## N130

**What is the difference between an authoritative DNS server and a recursive resolver?**

<details><summary>P0 · Spoken answer and follow-up</summary>

An authoritative server publishes data for a zone. A recursive resolver answers a client using cached data or by following referrals and querying other servers. During a cutover I’d compare the intended zone data with what the affected client’s resolver returns. An old result may be valid in cache even if the authoritative service has already changed.

**Follow-up — Where does a local hosts file fit?**

The operating system may consult it before DNS. Applications can use a separate resolution path too.

Original on a reported topic · [RFC 1034](https://datatracker.ietf.org/doc/html/rfc1034) · [RFC 1035](https://datatracker.ietf.org/doc/html/rfc1035) · [RFC 9499](https://datatracker.ietf.org/doc/html/rfc9499) · [E34](../research/INTERVIEW-EXPERIENCES.md#e34)

</details>

[Basic ↑](#basic)

## N131

**How would you explain the main HTTP methods to an interviewer?**

<details><summary>P0 · Spoken answer and follow-up</summary>

GET retrieves a representation, HEAD asks for response metadata without the response content, POST submits data for processing, PUT creates or replaces state at a chosen URI and DELETE requests removal of the association. I’d use the API contract to decide what can be retried safely. For an order submission I’d look for a stable operation key before replaying after a timeout.

**Follow-up — Does idempotent mean every response is identical?**

No. Repeating a DELETE can yield a different status while leaving the same intended state.

Documentation-based · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [RFC 9112](https://datatracker.ietf.org/doc/html/rfc9112) · [RFC 9111](https://datatracker.ietf.org/doc/html/rfc9111)

</details>

[Basic ↑](#basic)

## N132

**What is the difference between HTTP and HTTPS from an operations perspective?**

<details><summary>P0 · Spoken answer and follow-up</summary>

HTTPS carries HTTP through a secured connection that authenticates the service and protects traffic in transit. I’d identify where that protection ends. If a load balancer terminates TLS and connects to the application over HTTP, the backend hop has its own security assumptions. I’d check the listener, certificate and backend protocol independently when a rollout fails.

**Follow-up — Can HTTPS protect data already written to application logs?**

No. Logging and data retention require separate controls.

Documentation-based · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [RFC 9112](https://datatracker.ietf.org/doc/html/rfc9112) · [RFC 8446](https://datatracker.ietf.org/doc/html/rfc8446)

</details>

[Basic ↑](#basic)

## N133

**What is a forward proxy versus a reverse proxy?**

<details><summary>P0 · Spoken answer and follow-up</summary>

A forward proxy acts for clients reaching a destination. A reverse proxy accepts requests on behalf of backend services. A corporate build agent may use a forward proxy to fetch artifacts, while an API sits behind a reverse proxy that handles TLS and routes by path. I’d find which side issued an error before changing either application or access policy.

**Follow-up — Can either proxy affect DNS?**

Yes. Depending on the protocol and configuration the proxy may resolve the destination itself.

Documentation-based · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [NGINX upstreams](https://nginx.org/en/docs/http/ngx_http_upstream_module.html) · [NGINX server selection](https://nginx.org/en/docs/http/request_processing.html)

</details>

[Basic ↑](#basic)

## N134

**Why would you place a CDN in front of an application?**

<details><summary>P0 · Spoken answer and follow-up</summary>

I’d put cacheable content closer to users to reduce network travel and origin work. For versioned static files I can use a longer freshness lifetime. For personalized responses I’d explicitly control whether they can be shared and which request fields affect the cache key. I’d watch hit ratio, origin traffic and actual response correctness together.

**Follow-up — Does every request stop at the edge?**

No. Misses, expired entries and noncacheable requests can still reach the origin.

Original on a reported topic · [RFC 9111](https://datatracker.ietf.org/doc/html/rfc9111) · [CloudFront cache keys](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/understanding-the-cache-key.html) · [CloudFront TTL](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html) · [E30](../research/INTERVIEW-EXPERIENCES.md#e30)

</details>

[Basic ↑](#basic)

## N135

**How do you decide whether an AWS subnet is public or private?**

<details><summary>P0 · Spoken answer and follow-up</summary>

I inspect the subnet’s effective route table. A direct route to an internet gateway makes it public in AWS terminology. For ordinary public IPv4 access, an instance also needs public addressing and appropriate controls. A private subnet can route outbound connections through a NAT gateway. I’d check what the specific destination matches, including more specific routes.

**Follow-up — Does automatic public IP assignment make a subnet public by itself?**

No. Address assignment and route selection are separate settings.

Original on a reported topic · [Internet gateways](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html) · [Subnet associations](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html) · [NAT gateways](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html) · [E39](../research/INTERVIEW-EXPERIENCES.md#e39)

</details>

[Basic ↑](#basic)

## Intermediate

- [P0 · N201 · How do security groups and network ACLs differ in AWS?](#n201)
- [P0 · N202 · How does a host choose between overlapping routes?](#n202)
- [P0 · N203 · How do HTTP status codes change your investigation?](#n203)
- [P0 · N204 · How does TLS protect an HTTPS connection?](#n204)
- [P1 · N205 · Why can a NAT gateway allow outbound traffic without publishing the server?](#n205)
- [P1 · N206 · When would you use a layer 7 load balancer instead of layer 4?](#n206)
- [P1 · N207 · What can ping and traceroute actually tell you?](#n207)
- [P1 · N208 · Why can a DNS change and a CDN change take different amounts of time?](#n208)
- [P0 · N209 · A service needs 42 addresses today and 20 more during a rolling update. How do you size its AWS subnet?](#n209)
- [P1 · N210 · How would you summarize routes without accidentally attracting someone else’s traffic?](#n210)
- [P0 · N211 · Walk me through outbound HTTPS from a private EC2 instance through a public NAT gateway.](#n211)
- [P1 · N212 · How do source NAT, destination NAT and port translation differ?](#n212)
- [P0 · N213 · Trace the four AWS network ACL checks for an HTTPS connection between subnets.](#n213)
- [P0 · N214 · What do you need besides an accepted VPC peering connection?](#n214)
- [P1 · N215 · When would you use a transit gateway instead of more peering links?](#n215)
- [P1 · N216 · How do gateway and interface VPC endpoints change the path to an AWS service?](#n216)
- [P1 · N217 · How would you give IPv6 instances outbound internet access without accepting new inbound sessions?](#n217)
- [P1 · N218 · How does split-horizon DNS affect a hybrid application?](#n218)
- [P1 · N219 · When would you use a Route 53 alias instead of a CNAME?](#n219)
- [P1 · N220 · How would you prepare a DNS cutover with a rollback window?](#n220)
- [P1 · N221 · Why might getent and dig return different answers on the same host?](#n221)
- [P0 · N222 · How do you separate a refused TCP connection from a connection timeout?](#n222)
- [P1 · N223 · How do TCP flow control and congestion control differ?](#n223)
- [P1 · N224 · What do FIN and RST mean for a long-running API connection?](#n224)
- [P1 · N225 · How do HTTP connection reuse and TCP keepalive differ?](#n225)
- [P0 · N226 · How can several domain names share one IP and port?](#n226)
- [P1 · N227 · How do 301, 302, 307 and 308 affect an API migration?](#n227)
- [P1 · N228 · How do ETag, If-None-Match and 304 reduce traffic?](#n228)
- [P1 · N229 · Why can an API work from curl and still fail in the browser?](#n229)
- [P0 · N230 · Explain the ALB listener, rule, target group and health check using one request.](#n230)
- [P1 · N231 · How do you choose a load-balancing strategy for uneven request costs?](#n231)
- [P1 · N232 · How would you determine the real client address behind several proxies?](#n232)
- [P1 · N233 · Why can a service be reachable inside Docker but unavailable from the host’s published port?](#n233)
- [P1 · N234 · What does a Kubernetes Service add between a client and changing Pods?](#n234)
- [P1 · N235 · When would you use VPC Flow Logs and when would you use Reachability Analyzer?](#n235)

## N201

**How do security groups and network ACLs differ in AWS?**

<details><summary>P0 · Spoken answer and follow-up</summary>

Security groups are stateful allow rules associated with network interfaces. Network ACLs apply at subnet boundaries, evaluate rules in number order and support allow and deny. A permitted connection’s return traffic is handled by security-group state. A stateless ACL needs the return direction allowed independently.

For a client reaching HTTPS I’d trace outbound destination 443 and the response to the client’s actual ephemeral port range. I’d also check both route tables.

**Follow-up — Will adding an inbound security-group rule fix a missing route?**

No. Routing and policy are separate checks.

Documentation-based · [AWS network ACLs](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [AWS security groups](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html) · [AWS route priority](https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html) · [NACL examples](https://docs.aws.amazon.com/vpc/latest/userguide/custom-network-acl.html)

</details>

[Intermediate ↑](#intermediate)

## N202

**How does a host choose between overlapping routes?**

<details><summary>P0 · Spoken answer and follow-up</summary>

I’d first identify the relevant routing rules and table. Within that lookup a more specific matching prefix normally wins. For example, a /24 for a private network takes precedence over a matching /16 and the default route. Metrics matter among otherwise comparable choices.

I’d use `ip route get 192.0.2.10` from the client context to see the selected interface, source and next hop. A policy rule or namespace can change the result.

**Follow-up — Does a successful route lookup prove delivery?**

No. It establishes a local forwarding decision only.

Documentation-based · [ip-route(8)](https://man7.org/linux/man-pages/man8/ip-route.8.html) · [RFC 4632](https://datatracker.ietf.org/doc/html/rfc4632) · [AWS route priority](https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html)

</details>

[Intermediate ↑](#intermediate)

## N203

**How do HTTP status codes change your investigation?**

<details><summary>P0 · Spoken answer and follow-up</summary>

I’d identify the responder first. A 403 indicates refusal, a 404 means the resource is unavailable at that path or its presence is concealed, and a 429 suggests rate limiting. A 500 points to an unexpected server condition. A 502 indicates an invalid upstream response at a gateway, 503 indicates temporary unavailability and 504 means an upstream response was too late.

I’d use the request ID to find the emitting layer, then compare a working request before making changes.

**Follow-up — Can I retry every 5xx?**

No. Check idempotency, retry budget and whether a previous attempt already committed.

Documentation-based · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [RFC 6585](https://datatracker.ietf.org/doc/html/rfc6585)

</details>

[Intermediate ↑](#intermediate)

## N204

**How does TLS protect an HTTPS connection?**

<details><summary>P0 · Spoken answer and follow-up</summary>

The client and server negotiate protocol details and establish protected traffic keys. In ordinary certificate-based HTTPS the client verifies the certificate chain and expected service identity. SNI can help a shared endpoint select a certificate. It does not itself validate that certificate.

If one hostname fails behind a shared load balancer, I’d test with the expected name and inspect the served chain, validity dates, client clock and trust store. I’d keep verification enabled.

**Follow-up — What does mutual TLS add?**

The server also authenticates a client certificate according to its policy.

Documentation-based · [RFC 8446](https://datatracker.ietf.org/doc/html/rfc8446) · [RFC 9525](https://datatracker.ietf.org/doc/html/rfc9525) · [RFC 6066](https://datatracker.ietf.org/doc/html/rfc6066) · [OpenSSL s_client](https://docs.openssl.org/3.0/man1/openssl-s_client/)

</details>

[Intermediate ↑](#intermediate)

## N205

**Why can a NAT gateway allow outbound traffic without publishing the server?**

<details><summary>P1 · Spoken answer and follow-up</summary>

Address and port translation can map an internal outbound connection to an external address and port. Replies use the mapping to return to the initiating client. An unrelated inbound connection does not automatically have a corresponding mapping. I’d still apply explicit firewall policy.

If outbound calls fail only under heavy concurrency I’d check connection reuse, translation capacity and destination concentration before increasing timeouts.

**Follow-up — Does NAT replace routing?**

No. Both directions still need a valid network path.

Documentation-based · [RFC 3022](https://datatracker.ietf.org/doc/html/rfc3022) · [RFC 1918](https://datatracker.ietf.org/doc/html/rfc1918) · [NAT gateways](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html)

</details>

[Intermediate ↑](#intermediate)

## N206

**When would you use a layer 7 load balancer instead of layer 4?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d choose layer 7 when I need HTTP-aware decisions such as host or path routing. Layer 4 fits transport forwarding where the application protocol may be opaque. The choice also affects where I terminate TLS and which access logs are available.

For two APIs sharing a domain I’d use path rules and check each target group separately. For a raw TCP protocol I’d start with a transport-level listener.

**Follow-up — Can a healthy TCP check miss an outage?**

Yes. The port may accept connections while application operations fail.

Documentation-based · [AWS ALB](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html) · [ALB health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [Network Load Balancer](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/introduction.html)

</details>

[Intermediate ↑](#intermediate)

## N207

**What can ping and traceroute actually tell you?**

<details><summary>P1 · Spoken answer and follow-up</summary>

Ping commonly measures ICMP echo reachability and round-trip time. Traceroute sends probes with increasing lifetime limits and listens for expiry or destination replies. Routers can filter or deprioritize these responses. Return paths can also differ from forward paths.

If one intermediate hop shows stars while later hops reply, I wouldn’t declare that router down. I’d compare an approved application-level check from the affected client.

**Follow-up — Does a successful ping clear the firewall?**

No. A firewall can allow ICMP while blocking the application’s transport port.

Adapted report · [ping(8)](https://man7.org/linux/man-pages/man8/ping.8.html) · [traceroute(8)](https://man7.org/linux/man-pages/man8/traceroute.8.html) · [RFC 791](https://datatracker.ietf.org/doc/html/rfc791) · [E4](../research/INTERVIEW-EXPERIENCES.md#e4)

</details>

[Intermediate ↑](#intermediate)

## N208

**Why can a DNS change and a CDN change take different amounts of time?**

<details><summary>P1 · Spoken answer and follow-up</summary>

DNS caches map names to records. A CDN can independently cache HTTP representations according to its cache key, policy and origin headers. Changing the destination does not automatically remove a response already cached at an edge.

I’d compare the client’s DNS answer with the expected endpoint and inspect response age, cache indicators and content version. Then I’d address the layer still serving the old value.

**Follow-up — Does lowering TTL now shorten every existing DNS cache entry?**

No. Previously cached answers can retain the original lifetime.

Documentation-based · [RFC 1035](https://datatracker.ietf.org/doc/html/rfc1035) · [RFC 9111](https://datatracker.ietf.org/doc/html/rfc9111) · [CloudFront TTL](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html) · [Hosted zones](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-working-with.html)

</details>

[Intermediate ↑](#intermediate)

## N209

**A service needs 42 addresses today and 20 more during a rolling update. How do you size its AWS subnet?**

<details><summary>P0 · Spoken answer and follow-up</summary>

I’d size for peak simultaneous allocation, including replacement instances, interfaces and any load balancer capacity. Forty-two plus twenty is 62. A standard AWS /26 has 64 total addresses but only 59 usable. I’d start at /25 with 123 assignable addresses and repeat the estimate in each zone, including any capacity shifted there during failure.

**Follow-up — Why avoid relying on the VPC’s total free count?**

An individual subnet can exhaust addresses while other subnets still have plenty.

Original on a reported topic · [RFC 4632](https://datatracker.ietf.org/doc/html/rfc4632) · [AWS subnet sizes](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html) · [Private workload design](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-example-private-subnets-nat.html) · [E39](../research/INTERVIEW-EXPERIENCES.md#e39)

</details>

[Intermediate ↑](#intermediate)

## N210

**How would you summarize routes without accidentally attracting someone else’s traffic?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d combine aligned, contiguous prefixes only when the resulting range and forwarding policy are intentional. For example 10.24.8.0/24 and 10.24.9.0/24 fit exactly into 10.24.8.0/23. I’d check ownership and the behavior when one component route fails. A summary that remains advertised can attract packets for a destination the next hop no longer reaches.

**Follow-up — Can 10.24.9.0/24 and 10.24.10.0/24 form an exact /23?**

No. Those adjacent ranges straddle the boundary between two aligned /23 networks.

Documentation-based · [RFC 4632](https://datatracker.ietf.org/doc/html/rfc4632) · [RFC 1812](https://datatracker.ietf.org/doc/html/rfc1812) · [RFC 4271](https://datatracker.ietf.org/doc/html/rfc4271)

</details>

[Intermediate ↑](#intermediate)

## N211

**Walk me through outbound HTTPS from a private EC2 instance through a public NAT gateway.**

<details><summary>P0 · Spoken answer and follow-up</summary>

For the usual zonal design, the workload subnet sends matching internet traffic to the NAT gateway in a public subnet. The gateway translates the source and its public subnet has a route to the internet gateway. For internet traffic the internet gateway maps the gateway’s private address to its Elastic IP. The reply must match existing state. I’d verify both route tables and the workload’s egress rules.

**Follow-up — Which address should an external partner normally see?**

The Elastic IP used by the effective public NAT path. Confirm it for each egress path.

Documentation-based · [NAT gateways](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html) · [Internet gateways](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html) · [Private workload design](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-example-private-subnets-nat.html) · [Subnet associations](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html)

</details>

[Intermediate ↑](#intermediate)

## N212

**How do source NAT, destination NAT and port translation differ?**

<details><summary>P1 · Spoken answer and follow-up</summary>

Source NAT rewrites the source endpoint, often to let multiple private clients share egress. Destination NAT changes the destination, as in a published port sent to an internal listener. Port translation allows distinct sessions to share an address. For an incident I’d record the tuple on both sides of the translator so I can correlate host evidence with the remote log.

**Follow-up — Does translation grant application access?**

No. The request still has to satisfy routing, filtering and service authorization.

Documentation-based · [RFC 2663](https://datatracker.ietf.org/doc/html/rfc2663) · [RFC 3022](https://datatracker.ietf.org/doc/html/rfc3022) · [RFC 4787](https://datatracker.ietf.org/doc/html/rfc4787)

</details>

[Intermediate ↑](#intermediate)

## N213

**Trace the four AWS network ACL checks for an HTTPS connection between subnets.**

<details><summary>P0 · Spoken answer and follow-up</summary>

Suppose the client uses port 49160 and the server listens on 443. The forward path needs client-subnet egress and service-subnet ingress to destination 443. The reply needs service-subnet egress and client-subnet ingress to destination 49160. I’d derive the real client port range from the client or intermediary doing the connecting and keep source and destination networks narrow.

**Follow-up — Would a stateful security group need a separate response rule?**

Ordinary return traffic for an allowed tracked connection is permitted by the security group.

Documentation-based · [AWS network ACLs](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [AWS security groups](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html) · [NACL examples](https://docs.aws.amazon.com/vpc/latest/userguide/custom-network-acl.html) · [RFC 6056](https://datatracker.ietf.org/doc/html/rfc6056)

</details>

[Intermediate ↑](#intermediate)

## N214

**What do you need besides an accepted VPC peering connection?**

<details><summary>P0 · Spoken answer and follow-up</summary>

I’d check that the address spaces do not overlap and the actual caller and service subnets each have routes to the other network through the peering connection. Then I’d check security groups, network ACLs and any name-resolution requirements. Peering does not give automatic transitive routing. If a third VPC needs access, I’d design an explicit path for it.

**Follow-up — Can VPC A use a NAT gateway in peered VPC B just through peering?**

Peering does not provide that edge-to-edge transit path.

Documentation-based · [Peering constraints](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html) · [Peering routes](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-routing.html) · [Peering DNS](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-dns.html)

</details>

[Intermediate ↑](#intermediate)

## N215

**When would you use a transit gateway instead of more peering links?**

<details><summary>P1 · Spoken answer and follow-up</summary>

For two VPCs with straightforward reachability I’d start with peering. For many VPCs, separate trust domains or connections to an on-premises network, a transit gateway can centralize forwarding and segmentation. I’d map each attachment’s associated route table and which routes propagate into it. I’d weigh operational simplicity against data processing costs and the impact of an incorrect central route.

**Follow-up — What would you check if traffic works in only one direction?**

Follow each entering attachment’s lookup and both workload subnet routes independently.

Documentation-based · [Transit gateway routing](https://docs.aws.amazon.com/vpc/latest/tgw/tgw-route-tables.html) · [Peering constraints](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html) · [Peering routes](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-routing.html)

</details>

[Intermediate ↑](#intermediate)

## N216

**How do gateway and interface VPC endpoints change the path to an AWS service?**

<details><summary>P1 · Spoken answer and follow-up</summary>

A gateway endpoint installs service-prefix routes in chosen route tables for supported services such as S3 and DynamoDB. An interface endpoint uses private addresses on network interfaces. With suitable private DNS, the normal service hostname can resolve to those addresses. I’d check the actual route or resolver result, security group where applicable, endpoint policy and the caller’s service permissions.

**Follow-up — Does a successful TCP connection prove the endpoint policy is correct?**

No. Authorization can still reject the request.

Original on a reported topic · [Gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html) · [Interface endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/create-interface-endpoint.html) · [Private DNS and endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/privatelink-access-aws-services.html) · [Endpoint policies](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-access.html) · [E38](../research/INTERVIEW-EXPERIENCES.md#e38)

</details>

[Intermediate ↑](#intermediate)

## N217

**How would you give IPv6 instances outbound internet access without accepting new inbound sessions?**

<details><summary>P1 · Spoken answer and follow-up</summary>

For an AWS IPv6 subnet I’d consider an egress-only internet gateway and an appropriate IPv6 route, often ::/0. It lets instances initiate internet traffic and receive responses while preventing unsolicited inbound initiation through that gateway. I’d keep least-privilege security rules and verify the application listens where intended. IPv4 still needs its own route design.

**Follow-up — Does this translate IPv6 addresses to IPv4?**

No. Reaching IPv4-only destinations is a separate translation design.

Documentation-based · [IPv6 egress](https://docs.aws.amazon.com/vpc/latest/userguide/egress-only-internet-gateway.html) · [RFC 4291](https://datatracker.ietf.org/doc/html/rfc4291) · [Internet gateways](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html) · [RFC 6146](https://datatracker.ietf.org/doc/html/rfc6146)

</details>

[Intermediate ↑](#intermediate)

## N218

**How does split-horizon DNS affect a hybrid application?**

<details><summary>P1 · Spoken answer and follow-up</summary>

The same hostname can have a private answer inside a VPC and a public answer elsewhere. I’d identify the resolver used by each client, which private zones are associated with the VPC and where conditional forwarding sends the query. An on-premises client connected by VPN may have IP reachability but still see the public answer. I’d test the name and the resulting path separately.

**Follow-up — Does adding a VPN automatically integrate DNS?**

No. Resolver endpoints, forwarding rules and zone visibility must match the intended design.

Original on a reported topic · [Amazon DNS](https://docs.aws.amazon.com/vpc/latest/userguide/AmazonDNS-concepts.html) · [Private zone selection](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zone-private-considerations.html) · [Zone associations](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zone-private-associate-vpcs.html) · [Route 53 Resolver](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver.html) · [E38](../research/INTERVIEW-EXPERIENCES.md#e38)

</details>

[Intermediate ↑](#intermediate)

## N219

**When would you use a Route 53 alias instead of a CNAME?**

<details><summary>P1 · Spoken answer and follow-up</summary>

A CNAME tells DNS clients to follow another name and generally cannot coexist with other record types at that owner name. At a zone apex the required records already occupy the name. A Route 53 alias can point the apex at supported targets such as an AWS load balancer. I’d verify the target type, address family and health behavior before switching.

**Follow-up — Does every DNS provider implement AWS aliases?**

No. Alias and flattening features are provider-specific.

Documentation-based · [RFC 1035](https://datatracker.ietf.org/doc/html/rfc1035) · [RFC 1034](https://datatracker.ietf.org/doc/html/rfc1034) · [Alias records](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-choosing-alias-non-alias.html)

</details>

[Intermediate ↑](#intermediate)

## N220

**How would you prepare a DNS cutover with a rollback window?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d lower the relevant positive TTL early enough for previously cached answers to age out, prepare both endpoints and verify the new service under its real hostname. I’d shift a small share where appropriate and measure traffic by endpoint. I’d keep the previous destination valid until cached clients and existing connections have drained. A rollback changes future lookups before it changes every client.

**Follow-up — What if the destination name previously didn’t exist?**

Negative caching has a separate lifetime. I’d test that path in advance too.

Original on a reported topic · [RFC 1035](https://datatracker.ietf.org/doc/html/rfc1035) · [RFC 2308](https://datatracker.ietf.org/doc/html/rfc2308) · [DNS weights](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-weighted.html) · [DNS failover](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover.html) · [E34](../research/INTERVIEW-EXPERIENCES.md#e34)

</details>

[Intermediate ↑](#intermediate)

## N221

**Why might getent and dig return different answers on the same host?**

<details><summary>P1 · Spoken answer and follow-up</summary>

Getent follows the configured name-service path, which can include local hosts entries and resolver services. Dig sends a DNS query. The search suffix, record type and selected server can differ too. I’d compare an absolute name with a trailing dot, query A and AAAA separately and check the application’s own resolver. A Java runtime or browser can also cache results independently.

**Follow-up — Which answer should you trust?**

I’d establish which path the failing application actually uses and explain the discrepancy.

Documentation-based · [nsswitch.conf(5)](https://man7.org/linux/man-pages/man5/nsswitch.conf.5.html) · [resolv.conf(5)](https://man7.org/linux/man-pages/man5/resolv.conf.5.html) · [hosts(5)](https://man7.org/linux/man-pages/man5/hosts.5.html) · [getent(1)](https://man7.org/linux/man-pages/man1/getent.1.html) · [BIND dig](https://bind9.readthedocs.io/en/latest/manpages.html)

</details>

[Intermediate ↑](#intermediate)

## N222

**How do you separate a refused TCP connection from a connection timeout?**

<details><summary>P0 · Spoken answer and follow-up</summary>

An immediate refusal often means a reset or active rejection reached the client. A timeout means connection establishment did not finish before a deadline. I’d inspect the exact target, local listener and filtered path, then compare authorized evidence at both ends. A missing listener can explain a refusal, while one-way routing or dropped traffic can produce a timeout.

**Follow-up — What if TLS fails immediately afterward?**

For ordinary HTTPS over TCP the transport connection was established. I’d inspect the TLS error separately.

Documentation-based · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293) · [connect(2)](https://man7.org/linux/man-pages/man2/connect.2.html) · [RFC 792](https://datatracker.ietf.org/doc/html/rfc792)

</details>

[Intermediate ↑](#intermediate)

## N223

**How do TCP flow control and congestion control differ?**

<details><summary>P1 · Spoken answer and follow-up</summary>

Flow control protects the receiver by advertising how much data it can accept. Congestion control adjusts the sender’s transmission budget based on network conditions. A small receive window during a slow consumer sends me to application reads and buffers. Growing retransmissions and delay under load point me toward the path. The sender also needs actual application data ready to send.

**Follow-up — Which window limits in-flight data?**

The smaller effective receive and congestion budgets constrain it, subject to other limits.

Documentation-based · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293) · [RFC 5681](https://datatracker.ietf.org/doc/html/rfc5681) · [RFC 7323](https://datatracker.ietf.org/doc/html/rfc7323)

</details>

[Intermediate ↑](#intermediate)

## N224

**What do FIN and RST mean for a long-running API connection?**

<details><summary>P1 · Spoken answer and follow-up</summary>

FIN ends one direction of a TCP byte stream. The peer may still send data before it closes its side. RST aborts connection state and usually appears as a reset error. I’d compare the timing with idle limits, application exits and proxy connection reuse. A reset seen by the client may have come from an intermediary, so I’d correlate both hops.

**Follow-up — Does FIN mean the request finished successfully?**

No. I still need the complete application response and its status.

Documentation-based · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293) · [tcp(7)](https://man7.org/linux/man-pages/man7/tcp.7.html)

</details>

[Intermediate ↑](#intermediate)

## N225

**How do HTTP connection reuse and TCP keepalive differ?**

<details><summary>P1 · Spoken answer and follow-up</summary>

HTTP reuse sends multiple requests over an established connection and saves setup time. TCP keepalive can probe an idle peer when enabled. A proxy may enforce a separate application idle timeout that these probes do not reset. I’d align client pool eviction, proxy idle policies and upstream behavior, then measure how many requests fail on reused connections.

**Follow-up — Would raising the timeout always help?**

Keeping more idle sockets can exhaust connection budgets. I’d size the pool and timeout together.

Documentation-based · [tcp(7)](https://man7.org/linux/man-pages/man7/tcp.7.html) · [RFC 9112](https://datatracker.ietf.org/doc/html/rfc9112) · [ALB timeouts](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-load-balancer-attributes.html) · [NAT diagnosis](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-troubleshooting.html)

</details>

[Intermediate ↑](#intermediate)

## N226

**How can several domain names share one IP and port?**

<details><summary>P0 · Spoken answer and follow-up</summary>

At TLS setup a client typically sends the server name through SNI so the endpoint can choose the right certificate. At the HTTP layer Host or the authority field helps select the virtual service. I’d inspect both decisions when the browser gets a valid certificate but the wrong site. A proxy can preserve or replace the authority on its upstream hop.

**Follow-up — Can an HTTP Host header fix a certificate mismatch?**

The TLS certificate is checked before that HTTP header is processed.

Documentation-based · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [RFC 9112](https://datatracker.ietf.org/doc/html/rfc9112) · [NGINX server selection](https://nginx.org/en/docs/http/request_processing.html) · [RFC 6066](https://datatracker.ietf.org/doc/html/rfc6066)

</details>

[Intermediate ↑](#intermediate)

## N227

**How do 301, 302, 307 and 308 affect an API migration?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d separate how long a redirect is intended to last from how the client handles the method. 301 and 308 are permanent. 302 and 307 are temporary. For 301 and 302 some clients can change POST to GET. 307 and 308 preserve the method on automatic redirection. Before redirecting writes I’d verify body handling, destination trust and duplicate protection.

**Follow-up — What about 303?**

It directs the client toward a retrieval request, commonly a GET to a result resource.

Documentation-based · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [RFC 9111](https://datatracker.ietf.org/doc/html/rfc9111)

</details>

[Intermediate ↑](#intermediate)

## N228

**How do ETag, If-None-Match and 304 reduce traffic?**

<details><summary>P1 · Spoken answer and follow-up</summary>

The server supplies a validator such as an ETag. When the client needs to revalidate a cached GET it can send If-None-Match. If the selected representation still matches, a 304 lets it reuse the stored body and update metadata. I’d check cache keys and validators when users see stale responses because a fast revalidation can still validate the wrong variant.

**Follow-up — Does a 304 contain a new response body?**

No. It relies on the stored representation.

Documentation-based · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [RFC 9111](https://datatracker.ietf.org/doc/html/rfc9111) · [CloudFront cache keys](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/understanding-the-cache-key.html)

</details>

[Intermediate ↑](#intermediate)

## N229

**Why can an API work from curl and still fail in the browser?**

<details><summary>P1 · Spoken answer and follow-up</summary>

Browsers apply origin rules based on scheme, host and port. For some cross-origin requests a browser sends an OPTIONS preflight to check the intended method and headers. I’d inspect whether the preflight failed, the actual request failed, or the browser withheld the response. Curl helps inspect HTTP but does not enforce the browser’s access rules.

**Follow-up — Does successful CORS authorize the user?**

No. The service still needs its normal identity and authorization checks.

Documentation-based · [CORS protocol](https://fetch.spec.whatwg.org/) · [Same origin](https://html.spec.whatwg.org/multipage/browsers.html) · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110)

</details>

[Intermediate ↑](#intermediate)

## N230

**Explain the ALB listener, rule, target group and health check using one request.**

<details><summary>P0 · Spoken answer and follow-up</summary>

An HTTPS listener accepts the client connection. A rule matches its host or path and selects an action, such as forwarding to an API target group. The group defines the backend protocol, port and health checks. I’d trace the selected rule and actual target before debugging a 404. A healthy default target can still be serving the wrong application.

**Follow-up — Which rule wins if several match?**

ALB evaluates rules by priority, lowest number first. The default handles unmatched requests.

Documentation-based · [ALB listeners](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-listeners.html) · [ALB rules](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/listener-rules.html) · [ALB targets](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-target-groups.html) · [ALB health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)

</details>

[Intermediate ↑](#intermediate)

## N231

**How do you choose a load-balancing strategy for uneven request costs?**

<details><summary>P1 · Spoken answer and follow-up</summary>

Round robin is a reasonable baseline for similarly sized requests and targets. If one operation holds a connection much longer, a least-connections or least-outstanding-requests strategy can help, depending on the product and protocol. I’d compare active work and tail latency by target. With multiplexing, connection counts can be a poor measure of how much work remains.

**Follow-up — Would sticky sessions fix a hot target?**

Stickiness can preserve that imbalance. I’d check session state and skew first.

Documentation-based · [Draining and stickiness](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html) · [NGINX upstreams](https://nginx.org/en/docs/http/ngx_http_upstream_module.html) · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293)

</details>

[Intermediate ↑](#intermediate)

## N232

**How would you determine the real client address behind several proxies?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d map the trusted proxy chain first. The immediate peer may be a load balancer. A forwarded header can contain values supplied before traffic entered our infrastructure. I’d verify which devices append or replace entries, configure the application to trust only known hops and identify the first untrusted address when walking back from the trusted edge. I’d test with synthetic values before relying on it for limits.

**Follow-up — Why avoid blindly taking the first entry?**

An earlier sender may have provided it. Trust depends on the actual proxy configuration.

Documentation-based · [Forwarded headers](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/x-forwarded-headers.html) · [RFC 7239](https://datatracker.ietf.org/doc/html/rfc7239) · [NGINX Real IP](https://nginx.org/en/docs/http/ngx_http_realip_module.html)

</details>

[Intermediate ↑](#intermediate)

## N233

**Why can a service be reachable inside Docker but unavailable from the host’s published port?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d compare the service’s bind address inside its network namespace with the container port and host-side publication. An application bound only to container loopback may respond internally while forwarded traffic arrives on another interface. I’d also check which host address receives the mapping. For local development I’d limit exposure to the intended host interface.

**Follow-up — Does a Dockerfile EXPOSE declaration publish a host port?**

No. Publishing is a separate runtime setting.

Documentation-based · [Docker port publishing](https://docs.docker.com/engine/network/port-publishing/) · [Docker bridge](https://docs.docker.com/engine/network/drivers/bridge/) · [network_namespaces(7)](https://man7.org/linux/man-pages/man7/network_namespaces.7.html)

</details>

[Intermediate ↑](#intermediate)

## N234

**What does a Kubernetes Service add between a client and changing Pods?**

<details><summary>P1 · Spoken answer and follow-up</summary>

A Service provides a stable way to reach a group of backends. With a typical selector-based Service I’d check the selector, EndpointSlices and the mapping from port to targetPort. An internal ClusterIP, NodePort or external load balancer affects how the caller reaches that service. For web traffic an Ingress controller can add host and path routing.

**Follow-up — Can the Service resolve in DNS with no ready backend?**

Yes. For an ordinary ClusterIP Service the name can resolve even when there is no usable endpoint.

Documentation-based · [Kubernetes Services](https://kubernetes.io/docs/concepts/services-networking/service/) · [Kubernetes Ingress](https://kubernetes.io/docs/concepts/services-networking/ingress/) · [EndpointSlices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/)

</details>

[Intermediate ↑](#intermediate)

## N235

**When would you use VPC Flow Logs and when would you use Reachability Analyzer?**

<details><summary>P1 · Spoken answer and follow-up</summary>

Flow Logs describe traffic observed at supported interfaces, aggregated over time. I’d use them to correlate a known source, destination, port, direction and action. Reachability Analyzer evaluates a modeled path through supported configuration. It can identify a blocking component without sending traffic. I’d combine both with application evidence because neither tells me whether the destination successfully processed a request.

**Follow-up — What does ACCEPT prove?**

The recorded traffic was accepted at that observation point. It does not establish a complete exchange.

Documentation-based · [VPC Flow Logs](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs.html) · [Flow record fields](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html) · [Flow Log limits](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs-limitations.html) · [Reachability Analyzer](https://docs.aws.amazon.com/vpc/latest/reachability/what-is-reachability-analyzer.html)

</details>

[Intermediate ↑](#intermediate)

## Advanced

- [P1 · N301 · How would you break down high request latency?](#n301)
- [P1 · N302 · How do you interpret TIME-WAIT versus CLOSE-WAIT?](#n302)
- [P2 · N303 · Why might small requests work while bigger transfers stall?](#n303)
- [P1 · N304 · Why can a DNS lookup fail only for some record types?](#n304)
- [P2 · N305 · How would you debug a dual-stack service that fails on a few clients?](#n305)
- [P1 · N306 · How would you compare OSPF and BGP for a hybrid environment?](#n306)
- [P2 · N307 · Walk through a BGP route decision without reciting a vendor-specific list.](#n307)
- [P2 · N308 · A BGP session is established. What else must happen for an application prefix to work?](#n308)
- [P2 · N309 · What would you check when OSPF neighbors never reach the expected state?](#n309)
- [P1 · N310 · How would you design a resilient site-to-site VPN for an AWS workload?](#n310)
- [P2 · N311 · How can policy routing and reverse-path checks make two identical destinations behave differently?](#n311)
- [P2 · N312 · What is ECMP and why can one flow behave worse than another?](#n312)
- [P2 · N313 · How does anycast differ from DNS-based traffic steering?](#n313)
- [P1 · N314 · How much data needs to be in flight to fill a 1 Gbit/s path with 80 ms RTT?](#n314)
- [P2 · N315 · What evidence separates retransmission after loss from simple reordering?](#n315)
- [P1 · N316 · How do MTU and TCP MSS interact across a tunnel?](#n316)
- [P2 · N317 · How can a listening server still be unable to accept new TCP clients?](#n317)
- [P2 · N318 · How do you distinguish host connection tracking pressure from a NAT gateway limit?](#n318)
- [P1 · N319 · How would you use a packet trace safely during a production outage?](#n319)
- [P2 · N320 · Why might an outgoing packet capture show bad TCP checksums or very large segments?](#n320)
- [P1 · N321 · Why can HTTP/3 behave better than HTTP/2 on a lossy path?](#n321)
- [P1 · N322 · Explain SNI and ALPN in the same TLS handshake.](#n322)
- [P1 · N323 · How would you operate mutual TLS during a client certificate rollover?](#n323)
- [P2 · N324 · Why would you restrict TLS 1.3 early data for some API operations?](#n324)
- [P1 · N325 · What does DNSSEC validate and how does that differ from encrypted DNS transport?](#n325)
- [P2 · N326 · How can DNS answer size create an intermittent resolution failure?](#n326)
- [P1 · N327 · How can a dual-stack client hide a broken IPv6 path?](#n327)
- [P2 · N328 · How do DNS64 and NAT64 work together for an IPv6-only workload?](#n328)
- [P1 · N329 · How do you reason about traffic from one Kubernetes namespace to another?](#n329)
- [P2 · N330 · Why can an HTTP dashboard show success while gRPC callers report failures?](#n330)

## N301

**How would you break down high request latency?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d measure the same safe operation from an affected client and a healthy control. For a fresh direct HTTPS request I’d separate DNS, TCP connection, TLS negotiation, waiting for the first byte and downloading the response. Curl’s timing milestones are cumulative. I’d subtract adjacent milestones and check for connection reuse, proxies and redirects.

If TLS finishes at 80 milliseconds and the first byte arrives at 1.8 seconds, I’d correlate that gap with gateway and backend traces. It includes more than server CPU.

**Follow-up — Why use several samples?**

A single request can reflect a cold cache or a transient delay.

Documentation-based · [curl](https://curl.se/docs/manpage.html) · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110)

</details>

[Advanced ↑](#advanced)

## N302

**How do you interpret TIME-WAIT versus CLOSE-WAIT?**

<details><summary>P1 · Spoken answer and follow-up</summary>

TIME-WAIT normally protects a completed active close against delayed segments and permits retransmitting a final acknowledgment. CLOSE-WAIT means the remote side sent a FIN and the local application still has to finish closing. I compare counts, age, owning process and request volume.

A busy proxy may legitimately have many TIME-WAIT sockets. A growing CLOSE-WAIT population tied to one worker after traffic falls makes me investigate socket cleanup.

**Follow-up — Would you tune kernel timers first?**

No. I’d first show a capacity or lifecycle problem and identify the owner.

Documentation-based · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293) · [ss(8)](https://man7.org/linux/man-pages/man8/ss.8.html)

</details>

[Advanced ↑](#advanced)

## N303

**Why might small requests work while bigger transfers stall?**

<details><summary>P2 · Spoken answer and follow-up</summary>

One possibility is path MTU discovery failure. Encapsulation can reduce the usable packet size. If required feedback cannot reach the sender, larger packets may repeatedly fail. I’d compare size thresholds across paths and check interface MTUs, retransmissions and network changes before deciding.

If failures begin only after a tunnel change, I’d test a corrected path on a canary. I’d also rule out upload limits and slow request processing because they can produce a similar symptom.

**Follow-up — How is IPv6 different?**

Routers do not fragment forwarded IPv6 packets. Endpoints rely on path information and suitable packet sizing.

Documentation-based · [RFC 8201](https://datatracker.ietf.org/doc/html/rfc8201) · [RFC 1191](https://datatracker.ietf.org/doc/html/rfc1191) · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293)

</details>

[Advanced ↑](#advanced)

## N304

**Why can a DNS lookup fail only for some record types?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I distinguish NXDOMAIN from a successful response with no matching type and from SERVFAIL. A name can exist with an A record and no AAAA record. I’d also compare truncated UDP responses with TCP and examine resolver-specific caching behavior.

If short responses work but large responses fail, I’d check DNS transport and fallback before editing authoritative records. For an absent type I’d check the intended record set.

**Follow-up — Is DNS limited to UDP?**

No. General-purpose DNS implementations need TCP support too.

Documentation-based · [RFC 1035](https://datatracker.ietf.org/doc/html/rfc1035) · [RFC 2308](https://datatracker.ietf.org/doc/html/rfc2308) · [RFC 7766](https://datatracker.ietf.org/doc/html/rfc7766)

</details>

[Advanced ↑](#advanced)

## N305

**How would you debug a dual-stack service that fails on a few clients?**

<details><summary>P2 · Spoken answer and follow-up</summary>

I’d compare A and AAAA answers and test the two families independently while preserving the hostname. Clients can prefer different addresses and apply different fallback behavior. Then I’d compare routes, listeners and policy for each family. IPv4 success cannot prove IPv6 connectivity.

If IPv6 reaches the wrong target after a DNS update, I’d correct that mapping or restore a known-good endpoint and verify both paths from affected networks.

**Follow-up — Why avoid permanently forcing IPv4?**

It can hide a broken IPv6 path and leave IPv6-only clients without service.

Documentation-based · [ip-route(8)](https://man7.org/linux/man-pages/man8/ip-route.8.html) · [RFC 4861](https://datatracker.ietf.org/doc/html/rfc4861) · [RFC 8200](https://datatracker.ietf.org/doc/html/rfc8200) · [curl](https://curl.se/docs/manpage.html) · [RFC 8305](https://datatracker.ietf.org/doc/html/rfc8305)

</details>

[Advanced ↑](#advanced)

## N306

**How would you compare OSPF and BGP for a hybrid environment?**

<details><summary>P1 · Spoken answer and follow-up</summary>

OSPF is a link-state protocol used inside a routing domain. Routers build a topology view and select paths using cost. BGP exchanges reachability and attributes so operators can apply policy between or within autonomous systems. I’d consider BGP on a supported cloud VPN for dynamic prefix exchange and keep the internal protocol appropriate to the site. Redistribution needs explicit ownership and filtering.

**Follow-up — Does BGP automatically choose the lowest-latency link?**

No. Its policy and path attributes need not reflect observed application latency.

Original on a reported topic · [RFC 4271](https://datatracker.ietf.org/doc/html/rfc4271) · [RFC 2328](https://datatracker.ietf.org/doc/html/rfc2328) · [RFC 1930](https://datatracker.ietf.org/doc/html/rfc1930) · [E35](../research/INTERVIEW-EXPERIENCES.md#e35) · [E36](../research/INTERVIEW-EXPERIENCES.md#e36)

</details>

[Advanced ↑](#advanced)

## N307

**Walk through a BGP route decision without reciting a vendor-specific list.**

<details><summary>P2 · Spoken answer and follow-up</summary>

I’d first check that the route was received, the next hop is usable and import policy permits it. Within a typical deployment local preference can select an exit before path length matters. AS path information helps avoid loops and can influence preference. I’d compare the chosen BGP path with the installed forwarding entry because another source or a more specific route may direct actual traffic.

**Follow-up — Why can two routers prefer different exits?**

Different policies, available paths or internal costs to next hops can produce different choices.

Documentation-based · [RFC 4271](https://datatracker.ietf.org/doc/html/rfc4271) · [RFC 1930](https://datatracker.ietf.org/doc/html/rfc1930)

</details>

[Advanced ↑](#advanced)

## N308

**A BGP session is established. What else must happen for an application prefix to work?**

<details><summary>P2 · Spoken answer and follow-up</summary>

The neighbor must advertise the intended prefix, the receiver must accept it and select a usable path, and forwarding tables along the route must use it. I’d verify the exact prefix at the advertisement, import, selection and forwarding stages on both sides. With a transit gateway I’d check the table associated with each incoming attachment. The reverse direction can fail independently.

**Follow-up — What if only a default route was received?**

It may make some traffic work through an unintended path. I’d verify the intended network explicitly.

Documentation-based · [RFC 4271](https://datatracker.ietf.org/doc/html/rfc4271) · [VPN routing](https://docs.aws.amazon.com/vpn/latest/s2svpn/VPNRoutingTypes.html) · [Transit gateway routing](https://docs.aws.amazon.com/vpc/latest/tgw/tgw-route-tables.html)

</details>

[Advanced ↑](#advanced)

## N309

**What would you check when OSPF neighbors never reach the expected state?**

<details><summary>P2 · Spoken answer and follow-up</summary>

I’d determine the interface network type and expected adjacency first. On a broadcast segment two routers that are neither designated nor backup can legitimately remain two-way with each other. For a required adjacency I’d compare area, hello and dead intervals, authentication configuration, network mask where relevant and MTU during database exchange. I’d align the state changes with interface events before requesting a reset.

**Follow-up — Why distinguish ExStart from a missing neighbor?**

The former points to a later negotiation phase. The latter warrants checking link and hello visibility first.

Original on a reported topic · [RFC 2328](https://datatracker.ietf.org/doc/html/rfc2328) · [E36](../research/INTERVIEW-EXPERIENCES.md#e36)

</details>

[Advanced ↑](#advanced)

## N310

**How would you design a resilient site-to-site VPN for an AWS workload?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d configure both provided tunnels on the customer side, verify routing over each and make sure the on-premises equipment and upstream links do not introduce a common failure. I’d monitor tunnel state and bytes in each direction. Before relying on failover I’d exercise a planned switch with safe traffic and check path MTU, route convergence and the application’s reconnect behavior.

**Follow-up — Is an established tunnel enough evidence?**

It shows control state. Subnet routes, selectors, policy and return traffic still need verification.

Documentation-based · [AWS VPN tunnels](https://docs.aws.amazon.com/vpn/latest/s2svpn/how_it_works.html) · [VPN routing](https://docs.aws.amazon.com/vpn/latest/s2svpn/VPNRoutingTypes.html) · [VPN metrics](https://docs.aws.amazon.com/vpn/latest/s2svpn/monitoring-cloudwatch-vpn.html) · [RFC 4301](https://datatracker.ietf.org/doc/html/rfc4301) · [RFC 7296](https://datatracker.ietf.org/doc/html/rfc7296)

</details>

[Advanced ↑](#advanced)

## N311

**How can policy routing and reverse-path checks make two identical destinations behave differently?**

<details><summary>P2 · Spoken answer and follow-up</summary>

Linux can select routing tables using rules that consider source, marks or interfaces. I’d inspect the rules in priority order and repeat the route lookup with the actual source. On a multihomed IPv4 host strict reverse-path validation may discard a legitimate asymmetric arrival. I’d verify the expected reverse route before proposing any change and prefer fixing the route design where possible.

**Follow-up — Does a plain destination-only lookup reproduce a marked packet?**

No. It omits selectors that may send the workload through a different table.

Documentation-based · [ip-rule(8)](https://man7.org/linux/man-pages/man8/ip-rule.8.html) · [ip-route(8)](https://man7.org/linux/man-pages/man8/ip-route.8.html) · [Linux IP settings](https://docs.kernel.org/networking/ip-sysctl.html)

</details>

[Advanced ↑](#advanced)

## N312

**What is ECMP and why can one flow behave worse than another?**

<details><summary>P2 · Spoken answer and follow-up</summary>

Equal-cost multipath lets a forwarding device distribute traffic among eligible next hops. A common implementation hashes flow attributes so one connection follows a consistent path. A faulty member can therefore affect a subset of flows while aggregate health looks normal. I’d correlate affected flow records with the selected paths and compare member errors and queues before changing weights.

**Follow-up — Will adding a second path double one TCP download’s speed?**

A single hashed flow can remain on one member. Capacity gains usually appear across flows.

Documentation-based · [RFC 2992](https://datatracker.ietf.org/doc/html/rfc2992) · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293) · [RFC 4271](https://datatracker.ietf.org/doc/html/rfc4271)

</details>

[Advanced ↑](#advanced)

## N313

**How does anycast differ from DNS-based traffic steering?**

<details><summary>P2 · Spoken answer and follow-up</summary>

With anycast several sites advertise reachability to the same service address. Routing selects a path according to topology and policy. DNS steering can return different addresses based on configured routing decisions and caches. I’d consider anycast for a distributed front door and DNS for controlled endpoint selection. Both require failure detection, and a route change can move an established flow away from its original state.

**Follow-up — Does anycast always choose the geographically closest site?**

No. Routing policy can favor a farther location.

Documentation-based · [RFC 4786](https://datatracker.ietf.org/doc/html/rfc4786) · [RFC 4271](https://datatracker.ietf.org/doc/html/rfc4271) · [DNS weights](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-weighted.html)

</details>

[Advanced ↑](#advanced)

## N314

**How much data needs to be in flight to fill a 1 Gbit/s path with 80 ms RTT?**

<details><summary>P1 · Spoken answer and follow-up</summary>

The bandwidth-delay product is one billion bits per second times 0.08 seconds, which is 80 million bits or 10 million bytes. That is about 9.54 MiB. I’d compare the usable receive window, congestion window and application buffers with that scale. A small window can leave a fast long-distance link underused even without visible packet loss.

**Follow-up — Is a 10 MB buffer a guaranteed fix?**

No. Loss, protocol overhead, sender pacing, reads and competing traffic also affect throughput.

Documentation-based · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293) · [RFC 7323](https://datatracker.ietf.org/doc/html/rfc7323) · [RFC 5681](https://datatracker.ietf.org/doc/html/rfc5681)

</details>

[Advanced ↑](#advanced)

## N315

**What evidence separates retransmission after loss from simple reordering?**

<details><summary>P2 · Spoken answer and follow-up</summary>

I’d examine the sequence range, acknowledgement progress, selective acknowledgements and timing at both endpoints. Later bytes arriving before an earlier range can trigger duplicate ACKs even when the missing data is just late. A retransmission label alone is an analyzer inference. I’d check capture drops and whether the receiving side ultimately saw the original bytes before blaming a network device.

**Follow-up — Why care about the capture point?**

A sender-side retransmission can coexist with successful original delivery if acknowledgements were lost on the return path.

Documentation-based · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293) · [RFC 5681](https://datatracker.ietf.org/doc/html/rfc5681) · [RFC 6298](https://datatracker.ietf.org/doc/html/rfc6298) · [RFC 2018](https://datatracker.ietf.org/doc/html/rfc2018) · [Wireshark TCP analysis](https://www.wireshark.org/docs/wsug_html_chunked/ChAdvTCPAnalysis.html)

</details>

[Advanced ↑](#advanced)

## N316

**How do MTU and TCP MSS interact across a tunnel?**

<details><summary>P1 · Spoken answer and follow-up</summary>

The IP MTU bounds packet size on a link. The TCP maximum segment size describes the peer’s receive limit for TCP data. With 1500 bytes of IP MTU and basic IPv4 and TCP headers of 20 bytes each, 1460 bytes remain for data. Encapsulation reduces the inner budget. I’d account for actual headers and path feedback instead of copying a fixed MSS value across tunnels.

**Follow-up — Does TCP MSS tuning fix a UDP transport?**

No. Datagram protocols need their own packet sizing and path feedback.

Documentation-based · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293) · [RFC 6691](https://datatracker.ietf.org/doc/html/rfc6691) · [RFC 1191](https://datatracker.ietf.org/doc/html/rfc1191) · [RFC 8201](https://datatracker.ietf.org/doc/html/rfc8201) · [RFC 8200](https://datatracker.ietf.org/doc/html/rfc8200)

</details>

[Advanced ↑](#advanced)

## N317

**How can a listening server still be unable to accept new TCP clients?**

<details><summary>P2 · Spoken answer and follow-up</summary>

On Linux, incomplete handshakes and completed connections waiting for accept have distinct queueing considerations. I’d compare listener Recv-Q and the configured backlog with connection errors, worker utilization and whether the application is calling accept promptly. A full queue during a short burst differs from a stalled worker pool. Enlarging the queue can hide latency without raising the service rate.

**Follow-up — What does a growing established socket receive queue imply?**

On a connected socket it generally indicates bytes waiting for the application to read. Listener queue semantics differ.

Documentation-based · [ss(8)](https://man7.org/linux/man-pages/man8/ss.8.html) · [listen(2)](https://man7.org/linux/man-pages/man2/listen.2.html) · [accept(2)](https://man7.org/linux/man-pages/man2/accept.2.html) · [Linux IP settings](https://docs.kernel.org/networking/ip-sysctl.html)

</details>

[Advanced ↑](#advanced)

## N318

**How do you distinguish host connection tracking pressure from a NAT gateway limit?**

<details><summary>P2 · Spoken answer and follow-up</summary>

I’d map where the flow is tracked. Linux netfilter has local conntrack counters, EC2 can have separate security-group tracking limits, and an AWS NAT gateway allocates translated ports. I’d compare the affected workloads, destination concentration and time-aligned counters at each boundary. If only one external destination suffers and NAT allocation failures rise, I’d investigate translation capacity and client churn first.

**Follow-up — Could raising the Linux conntrack limit fix the gateway?**

No. That changes a different resource and can increase host memory use.

Documentation-based · [Linux conntrack](https://docs.kernel.org/networking/nf_conntrack-sysctl.html) · [VPC security group tracking](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/security-group-connection-tracking.html) · [NAT capacity](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html) · [NAT metrics](https://docs.aws.amazon.com/vpc/latest/userguide/metrics-dimensions-nat-gateway.html)

</details>

[Advanced ↑](#advanced)

## N319

**How would you use a packet trace safely during a production outage?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d first use existing endpoint logs and flow records. If a capture is authorized and necessary, I’d define the affected flow, interface, short time window, packet cap and retention owner. I’d collect the minimum headers needed and restrict access because even metadata can identify users. I’d compare timestamped observations at two points and check capture loss before drawing conclusions.

**Follow-up — Does a short snapshot guarantee no payload is collected?**

No. Header lengths vary. Use approved filters and handling controls and review the actual data recorded.

Documentation-based · [tcpdump(8)](https://man7.org/linux/man-pages/man8/tcpdump.8.html) · [pcap-filter(7)](https://man7.org/linux/man-pages/man7/pcap-filter.7.html) · [Wireshark checksums](https://www.wireshark.org/docs/wsug_html_chunked/ChAdvChecksums.html) · [Wireshark TCP analysis](https://www.wireshark.org/docs/wsug_html_chunked/ChAdvTCPAnalysis.html)

</details>

[Advanced ↑](#advanced)

## N320

**Why might an outgoing packet capture show bad TCP checksums or very large segments?**

<details><summary>P2 · Spoken answer and follow-up</summary>

The host may hand work to the network adapter after the capture point. The adapter can finish checksums or segment a large buffer for delivery. I’d compare a receiving-side capture, interface counters and observed application errors. If the wire-side evidence looks healthy, I’d treat the local display as an offload artifact. I wouldn’t disable offloads on a busy production interface just to tidy a trace.

**Follow-up — What would make you investigate a real fault?**

Receiver-side errors or drops that align with the traffic problem and survive a capture-quality check.

Documentation-based · [Wireshark checksums](https://www.wireshark.org/docs/wsug_html_chunked/ChAdvChecksums.html) · [Linux offloads](https://docs.kernel.org/networking/segmentation-offloads.html) · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293)

</details>

[Advanced ↑](#advanced)

## N321

**Why can HTTP/3 behave better than HTTP/2 on a lossy path?**

<details><summary>P1 · Spoken answer and follow-up</summary>

HTTP/2 multiplexes streams over a TCP connection. A gap in that ordered byte stream can delay delivery to unrelated streams. HTTP/3 maps requests onto QUIC streams, which can make progress independently when data for another stream is missing. They still share congestion and connection resources. I’d compare actual latency and fallback behavior on the affected networks before changing protocol preferences.

**Follow-up — Can HTTP/3 still stall several requests together?**

Yes. Congestion, shared flow control and dependencies such as header compression state can affect several streams.

Original on a reported topic · [RFC 9113](https://datatracker.ietf.org/doc/html/rfc9113) · [RFC 9114](https://datatracker.ietf.org/doc/html/rfc9114) · [RFC 9000](https://datatracker.ietf.org/doc/html/rfc9000) · [RFC 9001](https://datatracker.ietf.org/doc/html/rfc9001) · [E33](../research/INTERVIEW-EXPERIENCES.md#e33)

</details>

[Advanced ↑](#advanced)

## N322

**Explain SNI and ALPN in the same TLS handshake.**

<details><summary>P1 · Spoken answer and follow-up</summary>

SNI indicates which server name the client is trying to reach. ALPN advertises application protocols and lets the server select a supported one, such as h2 or http/1.1. A gateway can present the correct certificate yet negotiate the wrong application protocol for a client. I’d check both the client-facing handshake and what the proxy uses to the backend.

**Follow-up — What if no protocol was negotiated?**

Check what the application requires and whether fallback is supported. Some clients fail rather than falling back.

Documentation-based · [RFC 7301](https://datatracker.ietf.org/doc/html/rfc7301) · [RFC 6066](https://datatracker.ietf.org/doc/html/rfc6066) · [RFC 8446](https://datatracker.ietf.org/doc/html/rfc8446) · [RFC 9113](https://datatracker.ietf.org/doc/html/rfc9113)

</details>

[Advanced ↑](#advanced)

## N323

**How would you operate mutual TLS during a client certificate rollover?**

<details><summary>P1 · Spoken answer and follow-up</summary>

In mutual TLS the server requests and verifies a client certificate as well as presenting its own identity. I’d introduce trust for the new issuing chain before rotating clients, confirm a representative new identity maps to the right authorization and monitor old-chain use. I’d retire old trust only after the migration window and verification. A compromised identity needs an accelerated response.

**Follow-up — Does successful client certificate verification authorize every endpoint?**

No. The application still maps that identity to permitted operations.

Documentation-based · [RFC 8446](https://datatracker.ietf.org/doc/html/rfc8446) · [RFC 5280](https://datatracker.ietf.org/doc/html/rfc5280) · [RFC 9525](https://datatracker.ietf.org/doc/html/rfc9525) · [ALB mTLS](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/mutual-authentication.html)

</details>

[Advanced ↑](#advanced)

## N324

**Why would you restrict TLS 1.3 early data for some API operations?**

<details><summary>P2 · Spoken answer and follow-up</summary>

Early data can reduce delay on resumed connections, but replay is a protocol concern for this data. I’d limit acceptance to operations with a verified safe replay contract and keep state-changing actions behind the completed connection setup. Even a GET endpoint deserves review if it triggers side effects. I’d track retries and duplicate operations during a rollout.

**Follow-up — Is session resumption itself the same as sending early data?**

No. A connection can resume without sending application data before the handshake completes.

Documentation-based · [RFC 8446](https://datatracker.ietf.org/doc/html/rfc8446) · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110)

</details>

[Advanced ↑](#advanced)

## N325

**What does DNSSEC validate and how does that differ from encrypted DNS transport?**

<details><summary>P1 · Spoken answer and follow-up</summary>

DNSSEC lets a validating resolver check signed DNS data and authenticated denial of existence through a chain of trust. DNS over TLS or HTTPS protects the channel to a chosen resolver. I’d separate those questions during a failure. A reachable encrypted resolver can still reject invalid signed data, and properly validated DNS data can travel over an unencrypted channel.

**Follow-up — Does DNSSEC verify the website certificate?**

No. The client still checks the service identity during TLS setup.

Documentation-based · [RFC 4033](https://datatracker.ietf.org/doc/html/rfc4033) · [RFC 7858](https://datatracker.ietf.org/doc/html/rfc7858) · [RFC 8484](https://datatracker.ietf.org/doc/html/rfc8484) · [RFC 9499](https://datatracker.ietf.org/doc/html/rfc9499)

</details>

[Advanced ↑](#advanced)

## N326

**How can DNS answer size create an intermittent resolution failure?**

<details><summary>P2 · Spoken answer and follow-up</summary>

EDNS lets a client advertise a UDP payload size. The actual path may handle less, especially through tunnels. A truncated response can trigger a TCP retry. A lost fragmented response can instead appear as a timeout. I’d compare small and large queries against the same resolver, check truncation and inspect whether TCP 53 is allowed along the intended path.

**Follow-up — Why avoid using ANY as a completeness test?**

A server may return a limited response. Query the exact record types the application requires.

Documentation-based · [RFC 6891](https://datatracker.ietf.org/doc/html/rfc6891) · [RFC 7766](https://datatracker.ietf.org/doc/html/rfc7766) · [RFC 1035](https://datatracker.ietf.org/doc/html/rfc1035) · [RFC 8201](https://datatracker.ietf.org/doc/html/rfc8201) · [RFC 8482](https://datatracker.ietf.org/doc/html/rfc8482)

</details>

[Advanced ↑](#advanced)

## N327

**How can a dual-stack client hide a broken IPv6 path?**

<details><summary>P1 · Spoken answer and follow-up</summary>

A client using Happy Eyeballs can begin another connection attempt after a short delay when the preferred family is slow. Users might see slower startup while the final request succeeds over IPv4. I’d record the address actually selected, compare IPv4 and IPv6 using the same hostname and inspect fallback timing across client types. Implementation details vary.

**Follow-up — Does a fast IPv4 fallback mean the IPv6 issue can wait?**

IPv6-only clients or clients with different fallback behavior may still be entirely blocked.

Documentation-based · [RFC 8305](https://datatracker.ietf.org/doc/html/rfc8305) · [RFC 6724](https://datatracker.ietf.org/doc/html/rfc6724) · [RFC 3596](https://datatracker.ietf.org/doc/html/rfc3596) · [RFC 4861](https://datatracker.ietf.org/doc/html/rfc4861)

</details>

[Advanced ↑](#advanced)

## N328

**How do DNS64 and NAT64 work together for an IPv6-only workload?**

<details><summary>P2 · Spoken answer and follow-up</summary>

For an IPv4-only destination, DNS64 can synthesize an IPv6 answer using a translation prefix and the IPv4 address. Traffic for that prefix must reach NAT64, which translates between the two address families. I’d verify synthesis, prefix routing and the translator’s return path separately. A client configured with a literal IPv4 address can skip the DNS step entirely.

**Follow-up — What if an ordinary native AAAA record exists?**

The usual DNS64 path can return that native record. The client may use IPv6 without translation.

Documentation-based · [RFC 6146](https://datatracker.ietf.org/doc/html/rfc6146) · [RFC 6147](https://datatracker.ietf.org/doc/html/rfc6147) · [IPv6 egress](https://docs.aws.amazon.com/vpc/latest/userguide/egress-only-internet-gateway.html)

</details>

[Advanced ↑](#advanced)

## N329

**How do you reason about traffic from one Kubernetes namespace to another?**

<details><summary>P1 · Spoken answer and follow-up</summary>

I’d map the client Pod, DNS lookup, Service and selected endpoints. For a connection between isolated Pods I’d evaluate permitted client egress and destination ingress under the cluster’s policy implementation. Policies are additive within each direction. A client can lose DNS access before it even attempts the service connection. Address translation may also affect which source the policy observes.

**Follow-up — What if NetworkPolicy objects exist but have no effect?**

Verify that the cluster’s networking implementation enforces them and that the selectors match the actual Pods.

Documentation-based · [Kubernetes Services](https://kubernetes.io/docs/concepts/services-networking/service/) · [NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) · [EndpointSlices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/) · [Kubernetes source IP](https://kubernetes.io/docs/tutorials/services/source-ip/)

</details>

[Advanced ↑](#advanced)

## N330

**Why can an HTTP dashboard show success while gRPC callers report failures?**

<details><summary>P2 · Spoken answer and follow-up</summary>

A gRPC response can use HTTP 200 and still report a nonzero grpc-status in the response trailers. I’d inspect the RPC status, deadline, cancellation and downstream spans along with the HTTP result. A client can hit its deadline after the server commits an operation. I’d restrict retries to eligible calls and record the logical request identity for reconciliation.

**Follow-up — What would you alert on?**

Successful logical operations, RPC status distribution and latency relative to deadlines, with retries tracked separately.

Documentation-based · [gRPC transport](https://github.com/grpc/grpc/blob/master/doc/PROTOCOL-HTTP2.md) · [gRPC status codes](https://grpc.io/docs/guides/status-codes/) · [gRPC deadlines](https://grpc.io/docs/guides/deadlines/) · [gRPC retry](https://grpc.io/docs/guides/retry/)

</details>

[Advanced ↑](#advanced)

## Quick revision

Rehearse these 62 P0 questions before the interview. Cover the cue, give the answer and try the linked follow-up.

- [N101 · Walk me through opening an HTTPS URL in a browser.](#n101)

  For a fresh HTTP/2 session, resolve the host, select an address, connect over TCP, verify TLS and send HTTP. Ask what can be reused.

- [N102 · How do you choose TCP or UDP?](#n102)

  Pick TCP for a reliable ordered byte stream. Use UDP when the application needs datagrams and handles any required recovery or ordering.

- [N103 · What does the TCP three-way handshake establish?](#n103)

  SYN, SYN-ACK and ACK establish both directions and synchronize sequence numbers. Application health still needs a separate check.

- [N104 · Is 172.16.23.1 in the network 172.16.22.0/23?](#n104)

  Yes. The range runs from 172.16.22.0 through 172.16.23.255.

- [N105 · What distinguishes a private address from a reachable service?](#n105)

  Private describes address scope. Test the routes in both directions, policy and listener from the actual caller.

- [N106 · How does DNS resolution work?](#n106)

  Check the client’s cache and name service first. A recursive resolver can use cached data or follow referrals to an authoritative answer.

- [N107 · How does a socket differ from a port?](#n107)

  A port is a transport-layer number. A socket is an endpoint managed by the operating system.

- [N110 · How do you use the OSI model when a website fails?](#n110)

  Locate the first missing observation. Compare link and route, then TCP, then TLS and the HTTP response.

- [N111 · What happens to an HTTP request as it moves down the TCP/IP stack?](#n111)

  For HTTP over TCP, the application produces bytes, TLS may protect them, TCP moves a stream in segments and IP carries packets across networks.

- [N112 · What is the difference between a switch and a router?](#n112)

  A switch forwards frames by MAC within a Layer 2 domain. A router chooses a next hop between IP networks.

- [N113 · How do MAC and IP addresses work together when a server calls an off-site API?](#n113)

  On Ethernet the frame goes to the next hop’s MAC. The packet carries the remote IP unless a device translates it.

- [N116 · Given 10.20.5.77/27, what are the network, broadcast and usable addresses?](#n116)

  A /27 has 32 addresses. Network .64, broadcast .95 and conventional hosts .65 through .94.

- [N117 · How would you subdivide a /24 into four equal subnets?](#n117)

  Borrow two bits. The four /26 blocks start at .0, .64, .128 and .192.

- [N119 · How would you explain IPv6 to a team moving from IPv4?](#n119)

  Plan the /64 LANs, AAAA records, IPv6 routes, Neighbor Discovery and firewall checks separately from IPv4.

- [N121 · Which IPv4 address ranges would you recognize in a network diagram?](#n121)

  I’d recognize 10.0.0.0/8, 172.16.0.0/12 and 192.168.0.0/16 as private ranges.

- [N122 · What is ICMP useful for beyond ping?](#n122)

  ICMP carries control and error information. A router can report that a packet’s lifetime expired or that it was too large for a link.

- [N124 · How can many clients connect to the same server port simultaneously?](#n124)

  For TCP, a connection is distinguished by the local and remote address and port pair within the relevant network context.

- [N125 · Which service ports would you check first during a deployment?](#n125)

  I start with the service contract. Common defaults are TCP 22 for SSH, TCP 80 for HTTP and TCP 443 for HTTPS.

- [N126 · How does TCP handle missing or reordered data?](#n126)

  Sequence numbers allow reassembly in order. ACKs, selective acknowledgments and timers guide retransmissions.

- [N128 · What do A, AAAA, CNAME, MX, NS and PTR records do?](#n128)

  A and AAAA map to addresses, CNAME aliases a name, MX names a mail exchanger, NS identifies a zone’s servers and PTR points to a name.

- [N130 · What is the difference between an authoritative DNS server and a recursive resolver?](#n130)

  An authoritative server answers from zone data. A recursive resolver works on behalf of clients, follows referrals and caches answers.

- [N131 · How would you explain the main HTTP methods to an interviewer?](#n131)

  GET retrieves a representation, HEAD asks for response metadata without the response content, POST submits data for processing, PUT creates or replaces state at a chosen URI and DELETE requests removal of the association.

- [N132 · What is the difference between HTTP and HTTPS from an operations perspective?](#n132)

  HTTPS carries HTTP through a secured connection that authenticates the service and protects traffic in transit.

- [N133 · What is a forward proxy versus a reverse proxy?](#n133)

  A forward proxy acts for callers. A reverse proxy accepts traffic for services. Identify which side chose the proxy and where TLS ends.

- [N134 · Why would you place a CDN in front of an application?](#n134)

  I’d put cacheable content closer to users to reduce network travel and origin work.

- [N135 · How do you decide whether an AWS subnet is public or private?](#n135)

  I inspect the subnet’s effective route table. A direct route to an internet gateway makes it public in AWS terminology.

- [N201 · How do security groups and network ACLs differ in AWS?](#n201)

  Security groups allow stateful traffic on interfaces. Subnet ACLs evaluate ordered allow and deny rules in both directions.

- [N202 · How does a host choose between overlapping routes?](#n202)

  Identify the applicable policy and routing table, then choose the longest matching prefix among eligible routes. Compare equal prefixes separately.

- [N203 · How do HTTP status codes change your investigation?](#n203)

  I’d identify the responder first. A 403 indicates refusal, a 404 means the resource is unavailable at that path or its presence is concealed, and a 429 suggests rate limiting.

- [N204 · How does TLS protect an HTTPS connection?](#n204)

  Verify the service identity, negotiate traffic keys and use authenticated encryption. A valid certificate alone does not prove application health.

- [N209 · A service needs 42 addresses today and 20 more during a rolling update. How do you size its AWS subnet?](#n209)

  Peak demand is 62. A standard AWS /26 offers 59 assignable IPv4 addresses. A /25 offers 123. Check headroom per zone.

- [N211 · Walk me through outbound HTTPS from a private EC2 instance through a public NAT gateway.](#n211)

  Follow the private subnet route to the public NAT gateway, then the public subnet route to the internet gateway. Trace the return translation.

- [N213 · Trace the four AWS network ACL checks for an HTTPS connection between subnets.](#n213)

  Forward traffic needs client egress and server ingress on destination 443. Replies need server egress and client ingress on the client’s ephemeral port.

- [N214 · What do you need besides an accepted VPC peering connection?](#n214)

  I’d check that the address spaces do not overlap and the actual caller and service subnets each have routes to the other network through the peering connection.

- [N222 · How do you separate a refused TCP connection from a connection timeout?](#n222)

  Immediate refusal suggests an active rejection or missing listener. A timeout leaves silent filtering, lost replies and overload in play.

- [N226 · How can several domain names share one IP and port?](#n226)

  SNI helps select a certificate during TLS. HTTP authority then selects a virtual host or routing rule.

- [N230 · Explain the ALB listener, rule, target group and health check using one request.](#n230)

  Listener receives the request, rule selects an action, target group supplies backends. Verify health checks independently of the user request.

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

- [N408 · New EC2 workers in one VPC intermittently time out connecting to RDS in a peered VPC. Where do you begin?](networking-scenarios-and-tricky.md#n408)

  The missing return prefix explains the cohort split if no other matching route exists. I’d still compare ACLs and effective source rules. A database authentication error would point beyond TCP.

- [N409 · HTTPS breaks after a stateless ACL change. The forward request is accepted. What might be missing?](networking-scenarios-and-tricky.md#n409)

  The reply is addressed to client port 49160. I’d compare that port with the client’s real ephemeral range and confirm where policy rejected it. A missing server reply would require a different investigation.

- [N410 · Private instances can reach other VPC services but cannot fetch updates from the internet. How would you isolate egress?](networking-scenarios-and-tricky.md#n410)

  An absent matching egress route explains loss of internet access while local traffic works. If both tables match I’d inspect NAT health and the public side’s path to the internet gateway.

- [N413 · An API resolves outside the VPC but returns NXDOMAIN inside it. What would you check first?](networking-scenarios-and-tricky.md#n413)

  A matching private zone can prevent fallback to the public zone. I’d check whether a more specific private zone or a resolver forwarding rule takes precedence before editing records.

- [N416 · Mobile users report a delay after an AAAA rollout. Desktop requests eventually succeed. How would you investigate?](networking-scenarios-and-tricky.md#n416)

  I’d check the AAAA target, IPv6 listener, firewall and path back. A client with no local IPv6 route would be a weak control. Mixed-family success can conceal fallback delay.

- [N417 · The application responds locally but the ALB marks every new target unhealthy. What do you inspect?](networking-scenarios-and-tricky.md#n417)

  An HTTP response proves this particular probe reached a responder. The Host-dependent result points to virtual-host selection. A timeout reason would instead prioritize path, policy and service latency.

- [N422 · A frontend release works in Postman but the browser reports a CORS error. What would you show the interviewer?](networking-scenarios-and-tricky.md#n422)

  A successful OPTIONS status alone is insufficient. I’d verify the allowed origin, method and headers match the browser request. If the actual write was sent, I’d establish its outcome before any retry.

- [N426 · A Pod in namespace jobs cannot resolve payments but a Pod in namespace shop can. What next?](networking-scenarios-and-tricky.md#n426)

  A short name is normally searched within the caller’s namespace first. A working namespace-qualified lookup suggests a naming issue. If the fully qualified name also fails I’d inspect DNS endpoints, egress policy and resolver configuration.

- [N427 · A Kubernetes Service has a ClusterIP and DNS record, but the new Pods receive no traffic. How do you isolate it?](networking-scenarios-and-tricky.md#n427)

  A selector mismatch fits the missing backends even though DNS is healthy. If endpoints are present I’d compare readiness, targetPort, listener and policy. A selectorless Service may use manually managed endpoints.

- [N429 · The application works inside the container and Docker reports a published port. Why might the host request fail?](networking-scenarios-and-tricky.md#n429)

  The application listens only on its own loopback. Forwarded traffic to the container interface cannot reach that listener. A mismatched published port could look similar.

- [N501 · Does a curl exit code of zero mean the API succeeded?](networking-scenarios-and-tricky.md#n501)

  No. By default curl can complete an HTTP transfer successfully even when the response status is 503.

- [N502 · Does fetching an HTTPS URL by IP isolate DNS?](networking-scenarios-and-tricky.md#n502)

  It changes more than DNS. The URL host can change the TLS name, certificate check and HTTP virtual host.

- [N506 · Are the first and last addresses of every IPv4 prefix unusable?](networking-scenarios-and-tricky.md#n506)

  No. On a supported point-to-point /31 both addresses can be endpoints because the link doesn’t need ordinary network and broadcast assignments.

- [N507 · Is 10.1.4.0 necessarily a network address?](networking-scenarios-and-tricky.md#n507)

  With a /21 the block spans 10.1.0.0 through 10.1.7.255. The .0 suffix alone cannot identify a network boundary.

- [N508 · Can two hosts disagree about whether they are on the same network?](networking-scenarios-and-tricky.md#n508)

  Yes. The /24 host treats the peer as local while the /25 host may need a gateway for the reply.

- [N511 · Can a successful UDP connect call prove a server is listening?](networking-scenarios-and-tricky.md#n511)

  No. A UDP connect typically selects the socket’s default peer and can restrict which incoming datagrams are delivered to it.

- [N516 · Does dig report failure through its process exit status for every bad DNS answer?](networking-scenarios-and-tricky.md#n516)

  No. Dig can complete a DNS exchange and return zero even when the reply says the name doesn’t exist.

- [N521 · Does a 504 mean the caller’s deadline expired first?](networking-scenarios-and-tricky.md#n521)

  The gateway gave up first in this example. Check whether the backend continued work before retrying.

- [N523 · Does Cache-Control no-cache forbid the response from being stored?](networking-scenarios-and-tricky.md#n523)

  That behavior can be correct. An unqualified no-cache directive allows storage but requires successful validation before reuse.

- [N525 · Does a wildcard certificate for `*.example.test` cover every name below example.test?](networking-scenarios-and-tricky.md#n525)

  The wildcard covers api.example.test. It matches neither the apex nor a name with two additional labels.

## References

Reviewed 2026-12-29. Links beside each question identify the applicable standard, product guide or tool manual. The index covers both study pages and the debugging cards. Earlier IDs include search cues. Check actual implementation and version details before applying any guidance. [Research notes](../research/RESEARCH-LOG.md) · [Candidate reports](../research/INTERVIEW-EXPERIENCES.md).

- [E4](../research/INTERVIEW-EXPERIENCES.md#e4) · Interview account or listing
- [E5](../research/INTERVIEW-EXPERIENCES.md#e5) · Interview account or listing
- [E29](../research/INTERVIEW-EXPERIENCES.md#e29) · Interview account or listing
- [E30](../research/INTERVIEW-EXPERIENCES.md#e30) · Interview account or listing
- [E31](../research/INTERVIEW-EXPERIENCES.md#e31) · Interview account or listing
- [E32](../research/INTERVIEW-EXPERIENCES.md#e32) · Interview account or listing
- [E33](../research/INTERVIEW-EXPERIENCES.md#e33) · Interview account or listing
- [E34](../research/INTERVIEW-EXPERIENCES.md#e34) · Interview account or listing
- [E35](../research/INTERVIEW-EXPERIENCES.md#e35) · Interview account or listing
- [E36](../research/INTERVIEW-EXPERIENCES.md#e36) · Interview account or listing
- [E37](../research/INTERVIEW-EXPERIENCES.md#e37) · Interview account or listing
- [E38](../research/INTERVIEW-EXPERIENCES.md#e38) · Interview account or listing
- [E39](../research/INTERVIEW-EXPERIENCES.md#e39) · Interview account or listing
- [L3 · ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html) — find `defunct`
- [L12 · systemctl](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) — find `reload`
- [N1 · ss(8)](https://man7.org/linux/man-pages/man8/ss.8.html) — find `listening`
- [N2 · ip-route(8)](https://man7.org/linux/man-pages/man8/ip-route.8.html) — find `get`
- [N3 · RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293) · Transmission Control Protocol (TCP) — find `TIME-WAIT`
- [N4 · RFC 1035](https://datatracker.ietf.org/doc/html/rfc1035) · Domain names - implementation and specification — find `TTL`
- [N5 · RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · HTTP Semantics — find `504`
- [N6 · RFC 8446](https://datatracker.ietf.org/doc/html/rfc8446) · The Transport Layer Security (TLS) Protocol Version 1.3 — find `handshake`
- [N7 · RFC 4632](https://datatracker.ietf.org/doc/html/rfc4632) · Classless Inter-domain Routing (CIDR): The Internet Address Assignment and Aggregation Plan — find `prefix`
- [N8 · RFC 1918](https://datatracker.ietf.org/doc/html/rfc1918) · Address Allocation for Private Internets — find `private`
- [N9 · RFC 3022](https://datatracker.ietf.org/doc/html/rfc3022) · Traditional IP Network Address Translator (Traditional NAT) — find `NAPT`
- [N10 · RFC 7766](https://datatracker.ietf.org/doc/html/rfc7766) · DNS Transport over TCP - Implementation Requirements — find `TCP`
- [N11 · RFC 2308](https://datatracker.ietf.org/doc/html/rfc2308) · Negative Caching of DNS Queries (DNS NCACHE) — find `NXDOMAIN`
- [N12 · RFC 2131](https://datatracker.ietf.org/doc/html/rfc2131) · Dynamic Host Configuration Protocol — find `DHCPACK`
- [N13 · RFC 4861](https://datatracker.ietf.org/doc/html/rfc4861) · Neighbor Discovery for IP version 6 (IPv6) — find `neighbor`
- [N14 · RFC 826](https://datatracker.ietf.org/doc/html/rfc826) · An Ethernet Address Resolution Protocol: Or Converting Network Protocol Addresses to 48.bit Ethernet Address for Transmission on Ethernet Hardware — find `address`
- [N15 · RFC 8201](https://datatracker.ietf.org/doc/html/rfc8201) · Path MTU Discovery for IP version 6 — find `MTU`
- [N16 · RFC 768](https://datatracker.ietf.org/doc/html/rfc768) · User Datagram Protocol — find `datagram`
- [N17 · RFC 6585](https://datatracker.ietf.org/doc/html/rfc6585) · Additional HTTP Status Codes — find `429`
- [N18 · curl](https://curl.se/docs/manpage.html) — find `--resolve`
- [N19 · AWS network ACLs](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) — find `stateless`
- [N20 · AWS security groups](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html) — find `stateful`
- [N21 · getent(1)](https://man7.org/linux/man-pages/man1/getent.1.html) — find `ahosts`
- [N22 · ssh(1)](https://man7.org/linux/man-pages/man1/ssh.1.html) — find `verbose`
- [N23 · OpenSSL s_client](https://docs.openssl.org/3.0/man1/openssl-s_client/) — find `verify_hostname`
- [N24 · BIND dig](https://bind9.readthedocs.io/en/latest/manpages.html) — find `+tcp`
- [N25 · RFC 9525](https://datatracker.ietf.org/doc/html/rfc9525) · Service Identity in TLS — find `identity`
- [N26 · RFC 9114](https://datatracker.ietf.org/doc/html/rfc9114) · HTTP/3 — find `QUIC`
- [N27 · RFC 3021](https://datatracker.ietf.org/doc/html/rfc3021) · Using 31-Bit Prefixes on IPv4 Point-to-Point Links — find `point-to-point`
- [N28 · RFC 1191](https://datatracker.ietf.org/doc/html/rfc1191) · Path MTU discovery — find `fragmentation`
- [N29 · ping(8)](https://man7.org/linux/man-pages/man8/ping.8.html) — find `ECHO`
- [N30 · traceroute(8)](https://man7.org/linux/man-pages/man8/traceroute.8.html) — find `TTL`
- [N31 · ip-neighbour(8)](https://man7.org/linux/man-pages/man8/ip-neighbour.8.html) — find `FAILED`
- [N32 · tcp(7)](https://man7.org/linux/man-pages/man7/tcp.7.html) — find `TCP`
- [N33 · RFC 1034](https://datatracker.ietf.org/doc/html/rfc1034) · Domain names - concepts and facilities — find `resolver`
- [N34 · RFC 6066](https://datatracker.ietf.org/doc/html/rfc6066) · Transport Layer Security (TLS) Extensions: Extension Definitions — find `server name`
- [N35 · RFC 9111](https://datatracker.ietf.org/doc/html/rfc9111) · HTTP Caching — find `freshness`
- [N36 · AWS ALB](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html) — find `application layer`
- [N37 · ssh_config(5)](https://man7.org/linux/man-pages/man5/ssh_config.5.html) — find `StrictHostKeyChecking`
- [N38 · nsswitch.conf(5)](https://man7.org/linux/man-pages/man5/nsswitch.conf.5.html) — find `hosts`
- [N39 · RFC 791](https://datatracker.ietf.org/doc/html/rfc791) · Internet Protocol — find `time to live`
- [N40 · RFC 8200](https://datatracker.ietf.org/doc/html/rfc8200) · Internet Protocol, Version 6 (IPv6) Specification — find `address`
- [N41 · RFC 1122](https://datatracker.ietf.org/doc/html/rfc1122)
- [N42 · RFC 1812](https://datatracker.ietf.org/doc/html/rfc1812)
- [N43 · RFC 792](https://datatracker.ietf.org/doc/html/rfc792)
- [N44 · RFC 4443](https://datatracker.ietf.org/doc/html/rfc4443)
- [N45 · RFC 4291](https://datatracker.ietf.org/doc/html/rfc4291)
- [N48 · RFC 2132](https://datatracker.ietf.org/doc/html/rfc2132)
- [N49 · RFC 5737](https://datatracker.ietf.org/doc/html/rfc5737)
- [N51 · RFC 6335](https://datatracker.ietf.org/doc/html/rfc6335)
- [N52 · RFC 6056](https://datatracker.ietf.org/doc/html/rfc6056)
- [N53 · RFC 2663](https://datatracker.ietf.org/doc/html/rfc2663)
- [N54 · RFC 4787](https://datatracker.ietf.org/doc/html/rfc4787)
- [N57 · RFC 5681](https://datatracker.ietf.org/doc/html/rfc5681)
- [N58 · RFC 7323](https://datatracker.ietf.org/doc/html/rfc7323)
- [N59 · RFC 6298](https://datatracker.ietf.org/doc/html/rfc6298)
- [N60 · RFC 2018](https://datatracker.ietf.org/doc/html/rfc2018)
- [N62 · RFC 9000](https://datatracker.ietf.org/doc/html/rfc9000)
- [N63 · RFC 9001](https://datatracker.ietf.org/doc/html/rfc9001)
- [N64 · RFC 9112](https://datatracker.ietf.org/doc/html/rfc9112)
- [N65 · RFC 9113](https://datatracker.ietf.org/doc/html/rfc9113)
- [N66 · RFC 6455](https://datatracker.ietf.org/doc/html/rfc6455)
- [N67 · RFC 7301](https://datatracker.ietf.org/doc/html/rfc7301)
- [N68 · RFC 5280](https://datatracker.ietf.org/doc/html/rfc5280)
- [N69 · RFC 9499](https://datatracker.ietf.org/doc/html/rfc9499)
- [N70 · RFC 3596](https://datatracker.ietf.org/doc/html/rfc3596)
- [N72 · RFC 6891](https://datatracker.ietf.org/doc/html/rfc6891)
- [N74 · RFC 2782](https://datatracker.ietf.org/doc/html/rfc2782)
- [N76 · RFC 4033](https://datatracker.ietf.org/doc/html/rfc4033)
- [N78 · RFC 7858](https://datatracker.ietf.org/doc/html/rfc7858)
- [N79 · RFC 8484](https://datatracker.ietf.org/doc/html/rfc8484)
- [N80 · RFC 8305](https://datatracker.ietf.org/doc/html/rfc8305)
- [N81 · RFC 6724](https://datatracker.ietf.org/doc/html/rfc6724)
- [N82 · RFC 6146](https://datatracker.ietf.org/doc/html/rfc6146)
- [N83 · RFC 6147](https://datatracker.ietf.org/doc/html/rfc6147)
- [N85 · RFC 4271](https://datatracker.ietf.org/doc/html/rfc4271)
- [N86 · RFC 2328](https://datatracker.ietf.org/doc/html/rfc2328)
- [N89 · RFC 1930](https://datatracker.ietf.org/doc/html/rfc1930)
- [N90 · RFC 4301](https://datatracker.ietf.org/doc/html/rfc4301)
- [N91 · RFC 7296](https://datatracker.ietf.org/doc/html/rfc7296)
- [N96 · RFC 2992](https://datatracker.ietf.org/doc/html/rfc2992)
- [N97 · RFC 4786](https://datatracker.ietf.org/doc/html/rfc4786)
- [N100 · RFC 6691](https://datatracker.ietf.org/doc/html/rfc6691)
- [N106 · RFC 7239](https://datatracker.ietf.org/doc/html/rfc7239)
- [N128 · RFC 4007](https://datatracker.ietf.org/doc/html/rfc4007)
- [N129 · RFC 4193](https://datatracker.ietf.org/doc/html/rfc4193)
- [N132 · RFC 8482](https://datatracker.ietf.org/doc/html/rfc8482)
- [N141 · ip-rule(8)](https://man7.org/linux/man-pages/man8/ip-rule.8.html)
- [N142 · ip-link(8)](https://man7.org/linux/man-pages/man8/ip-link.8.html)
- [N145 · network_namespaces(7)](https://man7.org/linux/man-pages/man7/network_namespaces.7.html)
- [N146 · resolv.conf(5)](https://man7.org/linux/man-pages/man5/resolv.conf.5.html)
- [N147 · hosts(5)](https://man7.org/linux/man-pages/man5/hosts.5.html)
- [N149 · ipv6(7)](https://man7.org/linux/man-pages/man7/ipv6.7.html)
- [N150 · udp(7)](https://man7.org/linux/man-pages/man7/udp.7.html)
- [N151 · socket(7)](https://man7.org/linux/man-pages/man7/socket.7.html)
- [N152 · connect(2)](https://man7.org/linux/man-pages/man2/connect.2.html)
- [N153 · listen(2)](https://man7.org/linux/man-pages/man2/listen.2.html)
- [N154 · accept(2)](https://man7.org/linux/man-pages/man2/accept.2.html)
- [N155 · send(2)](https://man7.org/linux/man-pages/man2/send.2.html)
- [N156 · recv(2)](https://man7.org/linux/man-pages/man2/recv.2.html)
- [N158 · tcpdump(8)](https://man7.org/linux/man-pages/man8/tcpdump.8.html)
- [N159 · pcap-filter(7)](https://man7.org/linux/man-pages/man7/pcap-filter.7.html)
- [N160 · tracepath(8)](https://man7.org/linux/man-pages/man8/tracepath.8.html)
- [N163 · bridge(8)](https://man7.org/linux/man-pages/man8/bridge.8.html)
- [N170 · AWS subnet sizes](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html)
- [N171 · Internet gateways](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html)
- [N172 · NAT gateways](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html)
- [N173 · NAT capacity](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html)
- [N175 · NAT diagnosis](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-troubleshooting.html)
- [N176 · IPv6 egress](https://docs.aws.amazon.com/vpc/latest/userguide/egress-only-internet-gateway.html)
- [N178 · Amazon DNS](https://docs.aws.amazon.com/vpc/latest/userguide/AmazonDNS-concepts.html)
- [N179 · VPC Flow Logs](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs.html)
- [N180 · Flow record fields](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html)
- [N181 · Flow Log limits](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs-limitations.html)
- [N183 · Subnet associations](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html)
- [N184 · NACL examples](https://docs.aws.amazon.com/vpc/latest/userguide/custom-network-acl.html)
- [N185 · Security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html)
- [N186 · Private workload design](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-example-private-subnets-nat.html)
- [N190 · Peering constraints](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html)
- [N191 · Peering routes](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-routing.html)
- [N192 · Peering DNS](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-dns.html)
- [N193 · Gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html)
- [N194 · Interface endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/create-interface-endpoint.html)
- [N195 · Private DNS and endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/privatelink-access-aws-services.html)
- [N196 · Endpoint policies](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-access.html)
- [N197 · ALB listeners](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-listeners.html)
- [N198 · ALB rules](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/listener-rules.html)
- [N199 · ALB targets](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-target-groups.html)
- [N200 · Draining and stickiness](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html)
- [N201 · ALB troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html)
- [N202 · ALB access logs](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-access-logs.html)
- [N203 · Forwarded headers](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/x-forwarded-headers.html)
- [N205 · ALB timeouts](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-load-balancer-attributes.html)
- [N206 · ALB mTLS](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/mutual-authentication.html)
- [N207 · ALB certificates](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/https-listener-certificates.html)
- [N208 · Network Load Balancer](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/introduction.html)
- [N212 · DNS weights](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-weighted.html)
- [N213 · Private zone selection](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zone-private-considerations.html)
- [N214 · Zone associations](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zone-private-associate-vpcs.html)
- [N215 · Alias records](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-choosing-alias-non-alias.html)
- [N216 · Route 53 Resolver](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver.html)
- [N217 · DNS failover](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover.html)
- [N218 · CloudFront cache keys](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/understanding-the-cache-key.html)
- [N219 · CloudFront expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html)
- [N220 · CloudFront invalidation](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Invalidation.html)
- [N221 · Cached errors](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/custom-error-pages-expiration.html)
- [N222 · AWS VPN tunnels](https://docs.aws.amazon.com/vpn/latest/s2svpn/how_it_works.html)
- [N223 · VPN routing](https://docs.aws.amazon.com/vpn/latest/s2svpn/VPNRoutingTypes.html)
- [N224 · VPN metrics](https://docs.aws.amazon.com/vpn/latest/s2svpn/monitoring-cloudwatch-vpn.html)
- [N225 · Transit gateway routing](https://docs.aws.amazon.com/vpc/latest/tgw/tgw-route-tables.html)
- [N226 · Reachability Analyzer](https://docs.aws.amazon.com/vpc/latest/reachability/what-is-reachability-analyzer.html)
- [N228 · Kubernetes Services](https://kubernetes.io/docs/concepts/services-networking/service/)
- [N229 · Kubernetes DNS](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/)
- [N230 · NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/)
- [N231 · Debug Services](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/)
- [N232 · Kubernetes Ingress](https://kubernetes.io/docs/concepts/services-networking/ingress/)
- [N233 · EndpointSlices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/)
- [N234 · Kubernetes source IP](https://kubernetes.io/docs/tutorials/services/source-ip/)
- [N235 · Debug DNS](https://kubernetes.io/docs/tasks/administer-cluster/dns-debugging-resolution/)
- [N236 · Docker port publishing](https://docs.docker.com/engine/network/port-publishing/)
- [N237 · Docker bridge](https://docs.docker.com/engine/network/drivers/bridge/)
- [N239 · NGINX upstreams](https://nginx.org/en/docs/http/ngx_http_upstream_module.html)
- [N240 · NGINX WebSockets](https://nginx.org/en/docs/http/websocket.html)
- [N241 · NGINX server selection](https://nginx.org/en/docs/http/request_processing.html)
- [N248 · CORS protocol](https://fetch.spec.whatwg.org/)
- [N249 · Same origin](https://html.spec.whatwg.org/multipage/browsers.html)
- [N250 · Linux IP settings](https://docs.kernel.org/networking/ip-sysctl.html)
- [N251 · Linux conntrack](https://docs.kernel.org/networking/nf_conntrack-sysctl.html)
- [N252 · Linux offloads](https://docs.kernel.org/networking/segmentation-offloads.html)
- [N253 · Linux bridge](https://docs.kernel.org/networking/bridge.html)
- [N255 · Wireshark checksums](https://www.wireshark.org/docs/wsug_html_chunked/ChAdvChecksums.html)
- [N256 · Wireshark TCP analysis](https://www.wireshark.org/docs/wsug_html_chunked/ChAdvTCPAnalysis.html)
- [N257 · IPv4 special addresses](https://www.iana.org/assignments/iana-ipv4-special-registry/iana-ipv4-special-registry.xhtml)
- [N258 · Service names and ports](https://www.iana.org/assignments/service-names-port-numbers/service-names-port-numbers.xhtml)
- [N261 · gRPC status codes](https://grpc.io/docs/guides/status-codes/)
- [N262 · gRPC deadlines](https://grpc.io/docs/guides/deadlines/)
- [N263 · gRPC retry](https://grpc.io/docs/guides/retry/)
- [N264 · gRPC transport](https://github.com/grpc/grpc/blob/master/doc/PROTOCOL-HTTP2.md)
- [N265 · NGINX Real IP](https://nginx.org/en/docs/http/ngx_http_realip_module.html)
- [N267 · RDS connectivity](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_VPC.Scenarios.html)
- [N268 · VPC security group tracking](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/security-group-connection-tracking.html)
- [N269 · Debian tcpdump](https://manpages.debian.org/bookworm/tcpdump/tcpdump.8.en.html)
- [N270 · Debian pcap-filter](https://manpages.debian.org/bookworm/libpcap0.8/pcap-filter.7.en.html)
- [N272 · Cisco switching](https://www.cisco.com/c/en/us/solutions/small-business/resource-center/networking/network-switch-vs-router.html)
- [N276 · NAT metrics](https://docs.aws.amazon.com/vpc/latest/userguide/metrics-dimensions-nat-gateway.html)
- [N277 · AWS CLI endpoint details](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-vpc-endpoints.html)
- [N278 · AWS CLI route tables](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-route-tables.html)
- [N279 · AWS CLI target health](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html)
- [N280 · AWS CLI VPN state](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-vpn-connections.html)
- [N281 · docker port](https://docs.docker.com/reference/cli/docker/container/port/)
- [N282 · kubectl exec](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_exec/)
- [N283 · kubectl get](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_get/)
- [X18 · AWS route priority](https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html) — find `longest`
- [X20 · ALB health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) — find `reason`
- [X21 · CloudFront TTL](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html) — find `TTL`
- [X40 · NGINX proxy](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) — find `proxy_read_timeout`
- [X52 · Hosted zones](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-working-with.html) — find `hosted zone`

[Home](../README.md) · [Concepts](../interview-questions/networking-concepts.md) · [Scenarios and tricky](../interview-questions/networking-scenarios-and-tricky.md) · [Debug](../cheatsheets/networking.md) · [Speaking guide](../SPEAKING.md)
