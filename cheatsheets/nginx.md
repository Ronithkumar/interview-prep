# Nginx and reverse proxies · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/nginx.md) · [Scenarios](../interview-questions/nginx-scenarios-and-tricky.md) · [Safety guide](README.md)

Use approved target proxy and upstream addresses. TLS/HTTP probes send traffic; config reads may expose secrets and internal routes. Validate candidate syntax and target routing in a disposable environment before authorized reload. Do not use broad retries, timeout increases or cache bypasses to hide real failures.

## Find the symptom

- [Nginx starts returning 504. What next?](#case-ng401)
- [Nginx returns 502 immediately after deploying a new backend. How do you respond?](#case-ng402)
- [A new location rule causes only /api paths to return 404. What next?](#case-ng403)
- [WebSocket connects but disconnects regularly after idle time. What do you inspect?](#case-ng404)
- [A new certificate was installed but clients still see the old one. What do you check?](#case-ng405)
- [Users behind a proxy all hit a request-rate limit. What do you investigate?](#case-ng406)
- [Clients receive stale cached HTML after release. How do you respond?](#case-ng407)

## Case NG401

[NG401 · Nginx starts returning 504. What next?](../interview-questions/nginx-scenarios-and-tricky.md#ng401)

**Scope** — Identify affected routes and clients, exact upstream timeout message and recent deployment changes.

**R/P · Evidence and commands** — Inspect exact Nginx error log and request/upstream timings; compare backend health and queue metrics.

**Interpret** — Connect timeout points toward establishing path; read timeout points toward no progress during upstream response.

**Mitigate · C** — Compare upstream connect, header and response timing with application queues and dependency latency. If new upstream capacity is saturated, stop further promotion and route to compatible healthy capacity or reduce load under approved policy. Avoid increasing read timeout before locating bottleneck.

**Rollback** — Restore last known-good upstream configuration if candidate increases errors or overloads remaining targets.

**Verify** — Critical user requests succeed, 504 rate and upstream latency recover; test slow dependency through release validation.

**Prevent** — Align deadlines, bounded concurrency and representative latency checks.

[ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) · [ngx_http_upstream_module](https://nginx.org/en/docs/http/ngx_http_upstream_module.html) · [rfc9110](https://datatracker.ietf.org/doc/html/rfc9110)

## Case NG402

[NG402 · Nginx returns 502 immediately after deploying a new backend. How do you respond?](../interview-questions/nginx-scenarios-and-tricky.md#ng402)

**Scope** — Capture affected host/path, upstream selected address, error log and first failing request.

**R/P · Evidence and commands** — Inspect upstream error text, address, port and approved backend status.

**Interpret** — Connection refused suggests no listener or active reject; TLS/protocol failure differs.

**Mitigate · C** — Check whether application is listening on expected address/port, protocol matches proxy configuration and approved network path permits connection. Compare direct authorized backend probe with proxy path. Correct the verified wrong target or backend readiness issue.

**Rollback** — Restore previous known-good upstream and compatible image if candidate cannot become healthy.

**Verify** — Proxy path succeeds and configured target addresses/status match expected deployment.

**Prevent** — Validate listener contract and readiness before traffic shift.

[ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) · [ngx_http_upstream_module](https://nginx.org/en/docs/http/ngx_http_upstream_module.html)

## Case NG403

[NG403 · A new location rule causes only /api paths to return 404. What next?](../interview-questions/nginx-scenarios-and-tricky.md#ng403)

**Scope** — Identify the actual matched location, frontend path and expected backend route.

**R/P · Evidence and commands** — Review approved effective config and logs for request URI/upstream response, compare direct safe probe.

**Interpret** — Distinguish Nginx location rejection from upstream 404 caused by rewritten URI.

**Mitigate · C** — Compare candidate and prior proxy_pass URI, trailing slash, rewrites and location selection. Inspect application access log for actual received path and test a small safe fixture matching route variants. Correct rule through review instead of adding broad fallback rewrites.

**Rollback** — Restore previously working location config if unrelated paths regress.

**Verify** — Representative /api requests and unaffected static paths succeed; backend receives intended URI.

**Prevent** — Version route mapping and test representative paths during release.

[ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) · [ngx_http_core_module](https://nginx.org/en/docs/http/ngx_http_core_module.html) · [request_processing](https://nginx.org/en/docs/http/request_processing.html)

## Case NG404

[NG404 · WebSocket connects but disconnects regularly after idle time. What do you inspect?](../interview-questions/nginx-scenarios-and-tricky.md#ng404)

**Scope** — Identify disconnect interval, client and upstream close behavior, and whether handshake succeeded.

**R/P · Evidence and commands** — Inspect request upgrade response, connection-close timestamps and proxy/app logs.

**Interpret** — Regular idle interval can implicate timeout; application or intermediary can also close connections.

**Mitigate · C** — Check upgrade headers, proxy read timeout, application heartbeat and other network idle limits. Correlate close time with observed gaps, and test streaming traffic in a scoped environment. Adjust appropriate heartbeat or scoped timeout only after understanding client and backend constraints.

**Rollback** — Restore previous timeout/heartbeat change if connection count or latency regresses.

**Verify** — Representative long-lived connection remains healthy for intended idle/heartbeat behavior; ordinary requests still work.

**Prevent** — Test long-lived sessions and align idle deadlines.

[websocket](https://nginx.org/en/docs/http/websocket.html) · [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)

## Case NG405

[NG405 · A new certificate was installed but clients still see the old one. What do you check?](../interview-questions/nginx-scenarios-and-tricky.md#ng405)

**Scope** — Identify exact hostname/SNI, endpoint and old/new public certificate fingerprint.

**R/P · Evidence and commands** — Check public certificate metadata, SNI endpoint, effective server config and reload logs.

**Interpret** — Different certs at different serving layers or nodes may explain apparent stale cert.

**Mitigate · C** — Review which listener and virtual host serve that hostname, and whether the candidate config was tested and reloaded on all serving proxies. Compare certificate presented by the real endpoint with approved local cert metadata and inspect upstream CDN/load balancer termination if present.

**Rollback** — Restore previous compatible cert/config if new deployment causes TLS failures and old cert remains valid; otherwise follow approved certificate recovery.

**Verify** — Approved endpoint presents intended cert/chain for exact hostname and representative clients establish trust.

**Prevent** — Monitor certificate expiration and verify actual served certificate after renewal.

[configuring_https_servers](https://nginx.org/en/docs/http/configuring_https_servers.html) · [ngx_http_ssl_module](https://nginx.org/en/docs/http/ngx_http_ssl_module.html) · [control](https://nginx.org/en/docs/control.html)

## Case NG406

[NG406 · Users behind a proxy all hit a request-rate limit. What do you investigate?](../interview-questions/nginx-scenarios-and-tricky.md#ng406)

**Scope** — Identify limiting zone/key, affected request cohort and recent trusted proxy or network changes.

**R/P · Evidence and commands** — Review authorized sanitized client/upstream address fields, rate-limit logs and trusted proxy config.

**Interpret** — Shared key differs from actual excessive per-client traffic; verify before changing threshold.

**Mitigate · C** — Inspect actual client identity resolution and trusted proxy configuration. If all clients are grouped under one proxy IP, correct the narrowly scoped real-address trust policy or rate-limit key based on intended architecture. Do not trust arbitrary forwarded headers from internet clients.

**Rollback** — Restore previous approved config if users can spoof identity or rate protection is lost.

**Verify** — Legitimate distinct clients are handled according to policy and abuse protection still works.

**Prevent** — Review proxy chain changes and test rate-limit identity using synthetic clients.

[ngx_http_limit_req_module](https://nginx.org/en/docs/http/ngx_http_limit_req_module.html) · [ngx_http_realip_module](https://nginx.org/en/docs/http/ngx_http_realip_module.html) · [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)

## Case NG407

[NG407 · Clients receive stale cached HTML after release. How do you respond?](../interview-questions/nginx-scenarios-and-tricky.md#ng407)

**Scope** — Scope stale URL, affected cohort and exact release asset versions; identify whether Nginx, CDN or browser cached it.

**R/P · Evidence and commands** — Review Cache-Control/Age and configured upstream cache status, compare approved origin and proxy response.

**Interpret** — Stale browser, CDN and reverse proxy layers can produce similar symptoms.

**Mitigate · C** — Inspect response cache headers and configured Nginx cache key/bypass/expiry; compare direct authorized origin response and proxy response. If stale HTML references removed assets, preserve or restore compatible assets and correct release/cache handling. Invalidate only authorized scope if policy supports it.

**Rollback** — Restore prior compatible release or asset set if stale content breaks critical flows.

**Verify** — Fresh and cached-client paths return compatible content and expected cache status/headers.

**Prevent** — Use versioned assets and suitable HTML cache policy; test mixed old/new content.

[ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) · [ngx_http_proxy_module#proxy_cache](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_cache) · [rfc9110](https://datatracker.ietf.org/doc/html/rfc9110)
