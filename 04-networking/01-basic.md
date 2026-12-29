# Networking · Basic

[Home](../README.md) · [Networking](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[Intermediate →](02-intermediate.md)

## Questions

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

P0 · Reported question, adapted · [N4](https://datatracker.ietf.org/doc/html/rfc1035) · [N6](https://datatracker.ietf.org/doc/html/rfc8446) · [N33](https://datatracker.ietf.org/doc/html/rfc1034) · [N26](https://datatracker.ietf.org/doc/html/rfc9114) · [N5](https://datatracker.ietf.org/doc/html/rfc9110) · [E5](../research/INTERVIEW-EXPERIENCES.md#e5)

**Say it aloud**

I’d start by asking what the browser already has cached. For a fresh HTTP/2 connection it resolves the hostname, chooses an address and route, establishes TCP and negotiates TLS while validating the service identity. It sends the request and receives an HTTP response, possibly through a proxy or CDN.

If DNS succeeds but TLS fails, I’d check identity and trust before investigating application code. A reused connection can skip setup, and HTTP/3 uses QUIC over UDP.

**Follow-up — Does every request require a new lookup?**

No. Resolver caches and connection reuse can avoid one.

[Questions ↑](#questions)

## N102

**How do you choose TCP or UDP?**

P0 · Documentation-based · [N3](https://datatracker.ietf.org/doc/html/rfc9293) · [N16](https://datatracker.ietf.org/doc/html/rfc768) · [N26](https://datatracker.ietf.org/doc/html/rfc9114)

**Say it aloud**

I’d start with the delivery behavior the application needs. TCP delivers an ordered byte stream with retransmission and flow control. UDP carries independent datagrams without built-in delivery or ordering guarantees. The application protocol still determines how loss, security and message boundaries are handled.

I’d expect TCP for a typical database connection. A real-time application might prefer to discard stale data, while QUIC builds reliable streams over UDP.

**Follow-up — Does one TCP write equal one read?**

No. The application needs framing because TCP preserves a byte sequence.

[Questions ↑](#questions)

## N103

**What does the TCP three-way handshake establish?**

P0 · Documentation-based · [N3](https://datatracker.ietf.org/doc/html/rfc9293) · [N1](https://man7.org/linux/man-pages/man8/ss.8.html)

**Say it aloud**

In the usual active and passive open, the client sends SYN, the server replies with SYN-ACK and the client acknowledges it. This synchronizes initial sequence numbers in both directions. It establishes transport state before the normal exchange of application data.

If a client stays in SYN-SENT I’d check the listener and return path. If TCP succeeds and the request then stalls, I’d move up to TLS and application timing.

**Follow-up — Does a successful handshake establish server identity?**

No. HTTPS authenticates the endpoint through TLS certificate validation.

[Questions ↑](#questions)

## N104

**Is 172.16.23.1 in the network 172.16.22.0/23?**

P0 · Reported question, adapted · [N7](https://datatracker.ietf.org/doc/html/rfc4632) · [N27](https://datatracker.ietf.org/doc/html/rfc3021) · [E5](../research/INTERVIEW-EXPERIENCES.md#e5)

**Say it aloud**

Yes. A /23 uses 23 network bits and leaves nine host bits, giving 512 addresses. The third octet advances in blocks of two. The block beginning at 22 covers both 22 and 23. Its last address is 172.16.23.255, so the given address is inside the block and is an ordinary host address.

I’d calculate the range before debugging a route rule. A mistaken /24 could match only half the intended clients.

**Follow-up — Are there always 510 assignable addresses?**

That is a conventional IPv4 subnet count. Cloud reservations and special prefix types change usable counts.

[Questions ↑](#questions)

## N105

**What distinguishes a private address from a reachable service?**

P0 · Documentation-based · [N8](https://datatracker.ietf.org/doc/html/rfc1918) · [N9](https://datatracker.ietf.org/doc/html/rfc3022) · [N2](https://man7.org/linux/man-pages/man8/ip-route.8.html)

**Say it aloud**

RFC 1918 reserves IPv4 ranges for private use. Their reachability depends on routing between networks, filtering and any translation or proxy in the path. Public addressing alone also cannot prove a service is reachable.

For an internal database I’d verify private connectivity, return routes, policy and the listening address. A public web tier can reach it privately without exposing the database directly.

**Follow-up — Which ranges are private?**

10.0.0.0/8, 172.16.0.0/12 and 192.168.0.0/16.

[Questions ↑](#questions)

## N106

**How does DNS resolution work?**

P0 · Reported question, adapted · [N33](https://datatracker.ietf.org/doc/html/rfc1034) · [N4](https://datatracker.ietf.org/doc/html/rfc1035) · [N11](https://datatracker.ietf.org/doc/html/rfc2308) · [N38](https://man7.org/linux/man-pages/man5/nsswitch.conf.5.html) · [E5](../research/INTERVIEW-EXPERIENCES.md#e5)

**Say it aloud**

An application usually asks a local resolver that may consult hosts files, caches or a recursive DNS service. On a miss, recursion can follow referrals from the root through the top-level domain to an authoritative server. The result can contain addresses or aliases and is cached according to DNS rules.

When only one client fails, I’d compare its actual resolution path with a direct DNS query. A local override can make both results correct for different clients.

**Follow-up — Can failures be cached?**

Yes. Negative answers such as NXDOMAIN can be cached under defined rules.

[Questions ↑](#questions)

## N107

**How does a socket differ from a port?**

P0 · Documentation-based · [N1](https://man7.org/linux/man-pages/man8/ss.8.html) · [N3](https://datatracker.ietf.org/doc/html/rfc9293) · [N32](https://man7.org/linux/man-pages/man7/tcp.7.html)

**Say it aloud**

A port is a transport-layer number. A socket is an endpoint managed by the operating system. A server can listen on a local address and port, then accept many distinct connections. Established connections are distinguished by local and remote addresses and ports within the transport protocol and network context.

I’d inspect `ss -lntp` to see whether the expected process listens on loopback or an interface that clients can reach.

**Follow-up — Can TCP and UDP both use port 53?**

Yes. They use separate transport namespaces.

[Questions ↑](#questions)

## N108

**What happens when the destination is outside the local subnet?**

P1 · Documentation-based · [N14](https://datatracker.ietf.org/doc/html/rfc826) · [N13](https://datatracker.ietf.org/doc/html/rfc4861) · [N2](https://man7.org/linux/man-pages/man8/ip-route.8.html)

**Say it aloud**

The host selects a route and usually sends the frame to a next-hop router. For IPv4 over Ethernet, ARP resolves that local next hop to a link-layer address. The IP destination normally remains the remote host as the link-layer header changes hop by hop.

I’d compare the selected gateway with the neighbor entry. Chasing the distant server’s MAC on a different subnet would lead me in the wrong direction.

**Follow-up — What changes for IPv6?**

Neighbor Discovery uses ICMPv6. IPv6 does not use ARP.

[Questions ↑](#questions)

## N109

**What does DHCP contribute when a new VM starts?**

P1 · Documentation-based · [N12](https://datatracker.ietf.org/doc/html/rfc2131) · [N4](https://datatracker.ietf.org/doc/html/rfc1035)

**Say it aloud**

A DHCPv4 client can obtain an address lease and settings such as routers and DNS servers. In the common initial exchange it discovers servers, receives offers, requests an allocation and receives acknowledgment. The configuration is time-bound and can be renewed.

If a new host has an address but cannot resolve names, I’d compare the supplied resolver and route with a working peer. A lease alone cannot establish end-to-end access.

**Follow-up — Does renewal always repeat the full exchange?**

No. A client can request renewal directly from the leasing server.

[Questions ↑](#questions)

---

[Home](../README.md) · [Networking](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[Intermediate →](02-intermediate.md)
