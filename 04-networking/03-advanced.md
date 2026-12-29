# Networking · Advanced

[Home](../README.md) · [Networking](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Intermediate](02-intermediate.md) · [Scenario-based →](04-scenario-based.md)

## Questions

- [N301 · How would you break down high request latency?](#n301)
- [N302 · How do you interpret TIME-WAIT versus CLOSE-WAIT?](#n302)
- [N303 · Why might small requests work while bigger transfers stall?](#n303)
- [N304 · Why can a DNS lookup fail only for some record types?](#n304)
- [N305 · How would you debug a dual-stack service that fails on a few clients?](#n305)

## N301

**How would you break down high request latency?**

P1 · Documentation-based · [N18](https://curl.se/docs/manpage.html) · [N5](https://datatracker.ietf.org/doc/html/rfc9110)

**Say it aloud**

I’d measure the same safe operation from an affected client and a healthy control. For a fresh direct HTTPS request I’d separate DNS, TCP connection, TLS negotiation, waiting for the first byte and downloading the response. Curl’s timing milestones are cumulative. I’d subtract adjacent milestones and check for connection reuse, proxies and redirects.

If TLS finishes at 80 milliseconds and the first byte arrives at 1.8 seconds, I’d correlate that gap with gateway and backend traces. It includes more than server CPU.

**Follow-up — Why use several samples?**

A single request can reflect a cold cache or a transient delay.

[Questions ↑](#questions)

## N302

**How do you interpret TIME-WAIT versus CLOSE-WAIT?**

P1 · Documentation-based · [N3](https://datatracker.ietf.org/doc/html/rfc9293) · [N1](https://man7.org/linux/man-pages/man8/ss.8.html)

**Say it aloud**

TIME-WAIT normally protects a completed active close against delayed segments and permits retransmitting a final acknowledgment. CLOSE-WAIT means the remote side sent a FIN and the local application still has to finish closing. I compare counts, age, owning process and request volume.

A busy proxy may legitimately have many TIME-WAIT sockets. A growing CLOSE-WAIT population tied to one worker after traffic falls makes me investigate socket cleanup.

**Follow-up — Would you tune kernel timers first?**

No. I’d first show a capacity or lifecycle problem and identify the owner.

[Questions ↑](#questions)

## N303

**Why might small requests work while bigger transfers stall?**

P2 · Documentation-based · [N15](https://datatracker.ietf.org/doc/html/rfc8201) · [N28](https://datatracker.ietf.org/doc/html/rfc1191) · [N3](https://datatracker.ietf.org/doc/html/rfc9293)

**Say it aloud**

One possibility is path MTU discovery failure. Encapsulation can reduce the usable packet size. If required feedback cannot reach the sender, larger packets may repeatedly fail. I’d compare size thresholds across paths and check interface MTUs, retransmissions and network changes before deciding.

If failures begin only after a tunnel change, I’d test a corrected path on a canary. I’d also rule out upload limits and slow request processing because they can produce a similar symptom.

**Follow-up — How is IPv6 different?**

Routers do not fragment forwarded IPv6 packets. Endpoints rely on path information and suitable packet sizing.

[Questions ↑](#questions)

## N304

**Why can a DNS lookup fail only for some record types?**

P1 · Documentation-based · [N4](https://datatracker.ietf.org/doc/html/rfc1035) · [N11](https://datatracker.ietf.org/doc/html/rfc2308) · [N10](https://datatracker.ietf.org/doc/html/rfc7766)

**Say it aloud**

I distinguish NXDOMAIN from a successful response with no matching type and from SERVFAIL. A name can exist with an A record and no AAAA record. I’d also compare truncated UDP responses with TCP and examine resolver-specific caching behavior.

If short responses work but large responses fail, I’d check DNS transport and fallback before editing authoritative records. For an absent type I’d check the intended record set.

**Follow-up — Is DNS limited to UDP?**

No. General-purpose DNS implementations need TCP support too.

[Questions ↑](#questions)

## N305

**How would you debug a dual-stack service that fails on a few clients?**

P2 · Documentation-based · [N2](https://man7.org/linux/man-pages/man8/ip-route.8.html) · [N13](https://datatracker.ietf.org/doc/html/rfc4861) · [N40](https://datatracker.ietf.org/doc/html/rfc8200) · [N18](https://curl.se/docs/manpage.html)

**Say it aloud**

I’d compare A and AAAA answers and test the two families independently while preserving the hostname. Clients can prefer different addresses and apply different fallback behavior. Then I’d compare routes, listeners and policy for each family. IPv4 success cannot prove IPv6 connectivity.

If IPv6 reaches the wrong target after a DNS update, I’d correct that mapping or restore a known-good endpoint and verify both paths from affected networks.

**Follow-up — Why avoid permanently forcing IPv4?**

It can hide a broken IPv6 path and leave IPv6-only clients without service.

[Questions ↑](#questions)

---

[Home](../README.md) · [Networking](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Intermediate](02-intermediate.md) · [Scenario-based →](04-scenario-based.md)
