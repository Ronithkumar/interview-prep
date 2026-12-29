# Networking · Quick revision

[Home](../README.md) · [Networking](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Debugging cheatsheet](06-debugging-cheatsheet.md) · [Hands-on labs →](08-hands-on-labs.md)

Cover the cue below each P0 question. Give your answer, then follow the link for the example and follow-up.

- [N101 · Walk me through opening an HTTPS URL in a browser.](01-basic.md#n101)

  I’d start by asking what the browser already has cached. For a fresh HTTP/2 connection it resolves the hostname, chooses an address and route, establishes TCP and negotiates TLS while validating the service identity.

- [N102 · How do you choose TCP or UDP?](01-basic.md#n102)

  I’d start with the delivery behavior the application needs. TCP delivers an ordered byte stream with retransmission and flow control. UDP carries independent datagrams without built-in delivery or ordering guarantees.

- [N103 · What does the TCP three-way handshake establish?](01-basic.md#n103)

  In the usual active and passive open, the client sends SYN, the server replies with SYN-ACK and the client acknowledges it. This synchronizes initial sequence numbers in both directions.

- [N104 · Is 172.16.23.1 in the network 172.16.22.0/23?](01-basic.md#n104)

  Yes. A /23 uses 23 network bits and leaves nine host bits, giving 512 addresses. The third octet advances in blocks of two.

- [N105 · What distinguishes a private address from a reachable service?](01-basic.md#n105)

  RFC 1918 reserves IPv4 ranges for private use. Their reachability depends on routing between networks, filtering and any translation or proxy in the path.

- [N106 · How does DNS resolution work?](01-basic.md#n106)

  An application usually asks a local resolver that may consult hosts files, caches or a recursive DNS service. On a miss, recursion can follow referrals from the root through the top-level domain to an authoritative server.

- [N107 · How does a socket differ from a port?](01-basic.md#n107)

  A port is a transport-layer number. A socket is an endpoint managed by the operating system. A server can listen on a local address and port, then accept many distinct connections.

- [N201 · How do security groups and network ACLs differ in AWS?](02-intermediate.md#n201)

  Security groups are stateful allow rules associated with network interfaces. Network ACLs apply at subnet boundaries, evaluate rules in number order and support allow and deny.

- [N202 · How does a host choose between overlapping routes?](02-intermediate.md#n202)

  I’d first identify the relevant routing rules and table. Within that lookup a more specific matching prefix normally wins.

- [N203 · How do HTTP status codes change your investigation?](02-intermediate.md#n203)

  I’d identify the responder first. A 403 indicates refusal, a 404 means the resource is unavailable at that path or its presence is concealed, and a 429 suggests rate limiting.

- [N204 · How does TLS protect an HTTPS connection?](02-intermediate.md#n204)

  The client and server negotiate protocol details and establish protected traffic keys. In ordinary certificate-based HTTPS the client verifies the certificate chain and expected service identity.

- [N401 · An API works on localhost but another host cannot reach it. What next?](04-scenario-based.md#n401)

  A loopback-only listener explains direct remote failure if direct access is intended. If the correct address is listening, I’d check the client route, security policy and return path. An immediate refusal and a timeout point to different hypotheses.

- [N402 · The service works by IP but fails by hostname. How do you isolate DNS?](04-scenario-based.md#n402)

  I’d compare application resolution with the DNS answer and status. A mismatch suggests an override, cache or resolver path. NXDOMAIN, a missing type and a resolver timeout each require a different next check.

- [N403 · SSH to an EC2 VM times out. How would you avoid locking everyone out?](04-scenario-based.md#n403)

  If the TCP connection never establishes I’d check the chosen address, route, subnet ACLs, permitted source, firewall and listener via approved console access. A completed handshake followed by permission denial moves the investigation to identity and account policy.

- [N404 · TLS breaks on one hostname after certificate rotation. What do you check?](04-scenario-based.md#n404)

  I’d separate a name mismatch from an incomplete chain, expiry or unknown authority. If only one edge fails I’d compare its SNI mapping and chain with a healthy edge using the same trust context.

- [N405 · A gateway returns 502 or 504 after a release. Where do you look?](04-scenario-based.md#n405)

  A 502 with connection refusal suggests the upstream listener, port or protocol. A 504 after the upstream accepted the request pushes me toward queueing, dependency latency and timeout budgets. I’d compare logs and target-health reasons.

- [N501 · Does a curl exit code of zero mean the API succeeded?](05-tricky-questions.md#n501)

  No. By default curl can complete an HTTP transfer successfully even when the response status is 503. I check transport status and the endpoint’s expected HTTP and content contract separately.

- [N502 · Does fetching an HTTPS URL by IP isolate DNS?](05-tricky-questions.md#n502)

  It changes more than DNS. The URL host can change the TLS name, certificate check and HTTP virtual host.

---

[Home](../README.md) · [Networking](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Debugging cheatsheet](06-debugging-cheatsheet.md) · [Hands-on labs →](08-hands-on-labs.md)
