# Nginx and reverse proxies

[Home](../README.md) · [Answer strategy](../SPEAKING.md) · [Safety](../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**Why place Nginx in front of an application?**

I’d use a reverse proxy to accept client requests and route them to managed upstreams. It can centralize TLS and routing. I’d make upstream timing and request IDs observable so failures can be located quickly.

## Intermediate

P1 · Decision follow-up

**How do connect and read timeouts differ?**

Connect timeout covers establishing a connection to the upstream. Proxy read timeout covers gaps between successive reads. A long streaming response can keep making progress.

## Advanced

P2 · Trade-off follow-up

**How would you choose a retry policy?**

I’d align deadlines across layers and consider whether a request could already have changed data. Retrying a non-idempotent operation without a safe contract can duplicate work.

## Scenario

P0 · Original practice incident

**Nginx starts returning 504. What next?**

I’d compare upstream connection and response timing, inspect application queues and check the last routing change. If the new upstream is saturated I’d route to known healthy capacity and reduce demand.

**Rollback** — I’d restore the last known-good upstream configuration if the change raises errors or overloads remaining targets.

**Result I’d verify** — I’d check real requests, error rates and upstream latency. I’d include a slow-dependency case in release testing.

## Tricky

P1 · Challenge the assumption

**Will increasing proxy_read_timeout speed up a slow server?**

No. It can leave requests waiting longer and increase concurrent work.

## Debugging

**R** — Correlate access and error logs by request ID. Look at upstream status, connect time and response time when configured. P Validate candidate syntax before an approved reload.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X40](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) · [N5](https://datatracker.ietf.org/doc/html/rfc9110) · [N18](https://curl.se/docs/manpage.html)

- [Module ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)
- [RFC 9110 - HTTP Semantics](https://datatracker.ietf.org/doc/html/rfc9110)
- [curl - How To Use](https://curl.se/docs/manpage.html)


---

[Databases](../22-databases/README.md) · [FinOps](../cloud-cost/README.md)
