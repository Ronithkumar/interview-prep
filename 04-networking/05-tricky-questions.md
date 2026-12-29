# Networking · Tricky questions

[Home](../README.md) · [Networking](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Scenario-based](04-scenario-based.md) · [Debugging cheatsheet →](06-debugging-cheatsheet.md)

## Questions

- [N501 · Does a curl exit code of zero mean the API succeeded?](#n501)
- [N502 · Does fetching an HTTPS URL by IP isolate DNS?](#n502)
- [N503 · Does connection refused prove the server is offline?](#n503)
- [N504 · Does an empty dig +short result prove the name does not exist?](#n504)
- [N505 · Can a timed-out POST already have succeeded?](#n505)

## N501

**Does a curl exit code of zero mean the API succeeded?**

P0 · Documentation-based · [N18](https://curl.se/docs/manpage.html) · [N5](https://datatracker.ietf.org/doc/html/rfc9110)

**Say it aloud**

No. By default curl can complete an HTTP transfer successfully even when the response status is 503. I check transport status and the endpoint’s expected HTTP and content contract separately. For an automated readiness gate I’d validate the exact accepted status and a meaningful body where appropriate.

A login redirect can produce a valid HTTP response while the protected operation remains unavailable. I’d test that case explicitly.

**Follow-up — Does --fail catch all unacceptable statuses?**

No. For example a redirect may still pass. Check the expected response explicitly.

[Questions ↑](#questions)

## N502

**Does fetching an HTTPS URL by IP isolate DNS?**

P0 · Documentation-based · [N6](https://datatracker.ietf.org/doc/html/rfc8446) · [N18](https://curl.se/docs/manpage.html) · [N34](https://datatracker.ietf.org/doc/html/rfc6066)

**Say it aloud**

It changes more than DNS. The URL host can change the TLS name, certificate check and HTTP virtual host. I’d preserve the hostname and direct a single authorized request to the intended IP using curl’s resolve option. I’d account for any proxy performing resolution.

If the pinned request works while normal resolution fails, I’d compare the selected addresses, caches and paths. I still need evidence before blaming an authoritative record.

**Follow-up — Is a Host header alone enough?**

No. TLS negotiation occurs before the HTTP header is sent.

[Questions ↑](#questions)

## N503

**Does connection refused prove the server is offline?**

P1 · Documentation-based · [N1](https://man7.org/linux/man-pages/man8/ss.8.html) · [N3](https://datatracker.ietf.org/doc/html/rfc9293)

**Say it aloud**

No. It generally indicates an active rejection, often a reset from a host without a listener or from an intermediary. A timeout means the expected progress did not occur in time. I’d confirm the exact connection phase, address family and destination.

For a refusal I’d start with listener ownership and port mapping. For a timeout I’d compare route, filtering and return traffic before inspecting application credentials.

**Follow-up — Can a firewall cause either?**

Yes. A rejecting rule and a silent drop have different observable effects.

[Questions ↑](#questions)

## N504

**Does an empty dig +short result prove the name does not exist?**

P1 · Documentation-based · [N4](https://datatracker.ietf.org/doc/html/rfc1035) · [N11](https://datatracker.ietf.org/doc/html/rfc2308) · [N24](https://bind9.readthedocs.io/en/latest/manpages.html)

**Say it aloud**

No. Short output can hide the response status and authority information. The requested type may be absent even though the name exists. I’d inspect the complete response, resolver, record type and timeouts.

A NOERROR response with no AAAA data can coexist with a working A record. NXDOMAIN is about the queried name, while SERVFAIL indicates a resolution failure.

**Follow-up — What can keep a corrected record invisible?**

A resolver may retain a previously cached negative response.

[Questions ↑](#questions)

## N505

**Can a timed-out POST already have succeeded?**

P1 · Documentation-based · [N3](https://datatracker.ietf.org/doc/html/rfc9293) · [N5](https://datatracker.ietf.org/doc/html/rfc9110) · [N18](https://curl.se/docs/manpage.html)

**Say it aloud**

Yes. The server could commit the operation before the response is lost or the client’s deadline expires. I’d check the request ID, transaction state and any idempotency contract before retrying. A transport timeout cannot answer that business question.

For an order submission I’d query the existing operation or reuse an agreed idempotency key. A blind second submission could create duplicate work.

**Follow-up — What if the outcome is still unknown?**

Reconcile with the system of record and escalate ambiguous state instead of guessing.

[Questions ↑](#questions)

---

[Home](../README.md) · [Networking](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Scenario-based](04-scenario-based.md) · [Debugging cheatsheet →](06-debugging-cheatsheet.md)
