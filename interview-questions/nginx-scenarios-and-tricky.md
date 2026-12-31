# Nginx and reverse proxies · 12 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/nginx.md) · [Concepts](nginx.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Upstream errors, routes and streaming](#topic-1) · 9 questions · [Scenarios](#ng401) / [Tricky questions](#ng501)
- [2. TLS, limits and caches](#topic-2) · 3 questions · [Scenarios](#ng405)

<a name="topic-1"></a>
## 1. Upstream errors, routes and streaming

**Scenarios**

<a name="ng401"></a>
### 1. Nginx starts returning 504. What next?

**Situation and task**

Identify affected routes and clients, exact upstream timeout message and recent deployment changes.

**Action**

Compare upstream connect, header and response timing with application queues and dependency latency. If new upstream capacity is saturated, stop further promotion and route to compatible healthy capacity or reduce load under approved policy. Avoid increasing read timeout before locating bottleneck.

**Result to verify**

Critical user requests succeed, 504 rate and upstream latency recover; test slow dependency through release validation.

**Rollback boundary**

Restore last known-good upstream configuration if candidate increases errors or overloads remaining targets.

**Follow-up — Can increasing read timeout fix slow backend processing?**

No; it may simply wait longer and consume capacity.

**Prevent recurrence**

Align deadlines, bounded concurrency and representative latency checks.

[Commands and interpretation](../cheatsheets/nginx.md#case-ng401)

*References:* P0 · Original scenario · [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) · [ngx_http_upstream_module](https://nginx.org/en/docs/http/ngx_http_upstream_module.html) · [rfc9110](https://datatracker.ietf.org/doc/html/rfc9110)

<a name="ng402"></a>
### 2. Nginx returns 502 immediately after deploying a new backend. How do you respond?

**Situation and task**

Capture affected host/path, upstream selected address, error log and first failing request.

**Action**

Check whether application is listening on expected address/port, protocol matches proxy configuration and approved network path permits connection. Compare direct authorized backend probe with proxy path. Correct the verified wrong target or backend readiness issue.

**Result to verify**

Proxy path succeeds and configured target addresses/status match expected deployment.

**Rollback boundary**

Restore previous known-good upstream and compatible image if candidate cannot become healthy.

**Follow-up — Does a 502 always mean firewall blocked?**

No; refusal, reset, TLS mismatch or invalid response can cause it.

**Prevent recurrence**

Validate listener contract and readiness before traffic shift.

[Commands and interpretation](../cheatsheets/nginx.md#case-ng402)

*References:* P0 · Original scenario · [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) · [ngx_http_upstream_module](https://nginx.org/en/docs/http/ngx_http_upstream_module.html)

<a name="ng403"></a>
### 3. A new location rule causes only /api paths to return 404. What next?

**Situation and task**

Identify the actual matched location, frontend path and expected backend route.

**Action**

Compare candidate and prior proxy_pass URI, trailing slash, rewrites and location selection. Inspect application access log for actual received path and test a small safe fixture matching route variants. Correct rule through review instead of adding broad fallback rewrites.

**Result to verify**

Representative /api requests and unaffected static paths succeed; backend receives intended URI.

**Rollback boundary**

Restore previously working location config if unrelated paths regress.

**Follow-up — Can a backend not found response be caused by the proxy?**

Yes; Nginx may forward a path the upstream does not recognize.

**Prevent recurrence**

Version route mapping and test representative paths during release.

[Commands and interpretation](../cheatsheets/nginx.md#case-ng403)

*References:* P0 · Original scenario · [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) · [ngx_http_core_module](https://nginx.org/en/docs/http/ngx_http_core_module.html) · [request_processing](https://nginx.org/en/docs/http/request_processing.html)

<a name="ng404"></a>
### 4. WebSocket connects but disconnects regularly after idle time. What do you inspect?

**Situation and task**

Identify disconnect interval, client and upstream close behavior, and whether handshake succeeded.

**Action**

Check upgrade headers, proxy read timeout, application heartbeat and other network idle limits. Correlate close time with observed gaps, and test streaming traffic in a scoped environment. Adjust appropriate heartbeat or scoped timeout only after understanding client and backend constraints.

**Result to verify**

Representative long-lived connection remains healthy for intended idle/heartbeat behavior; ordinary requests still work.

**Rollback boundary**

Restore previous timeout/heartbeat change if connection count or latency regresses.

**Follow-up — If handshake returns 101, does that eliminate proxy configuration problems?**

No; connection lifetime and later traffic still depend on config and network.

**Prevent recurrence**

Test long-lived sessions and align idle deadlines.

[Commands and interpretation](../cheatsheets/nginx.md#case-ng404)

*References:* P0 · Original scenario · [websocket](https://nginx.org/en/docs/http/websocket.html) · [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)

**Tricky questions**

<a name="ng501"></a>
### 5. Will increasing proxy_read_timeout speed up a slow server?

**Interview answer**

No. It changes how long the proxy tolerates a gap between upstream reads; it does not make backend code or its dependencies faster. More waiting requests can increase concurrency and pressure. I identify the slow phase using timing and application evidence, then improve capacity or the underlying bottleneck. I only adjust timeout if the expected workload needs it and deadline budgets support it.

**Follow-up — Can an active long stream legitimately exceed a short total time?**

Yes; proxy read timeout concerns successive read gaps.

*References:* P1 · Documentation-based · [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)

<a name="ng502"></a>
### 6. Does Nginx configuration syntax test prove routing is correct?

**Interview answer**

No. Testing confirms the selected configuration can be parsed and associated files can be opened as required; it does not establish every hostname, path, upstream or application response is correct. I validate expected routing and TLS behavior in a controlled test, then perform authorized graceful reload and verify actual user-facing paths.

**Follow-up — Can a syntax-valid config still route to the wrong backend?**

Yes; semantic testing is necessary.

*References:* P1 · Documentation-based · [beginners_guide](https://nginx.org/en/docs/beginners_guide.html) · [control](https://nginx.org/en/docs/control.html)

<a name="ng503"></a>
### 7. Does 504 prove a slow application process?

**Interview answer**

No. A gateway timeout establishes that the intermediary did not receive a timely upstream response, but the delay can come from network, connection setup, queues, a slow dependency or application processing. I inspect exact timeout/error context and timings, then compare backend and request evidence before selecting a mitigation.

**Follow-up — Would a direct curl to backend always reproduce the error?**

Not necessarily; source path, headers, load and timeout settings can differ.

*References:* P1 · Documentation-based · [rfc9110](https://datatracker.ietf.org/doc/html/rfc9110) · [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)

<a name="ng504"></a>
### 8. Can an upstream keepalive setting cap every active connection?

**Interview answer**

No. The documented keepalive cache stores idle upstream connections per worker according to configuration; it is not the same as a global limit of all active connections. I check connection occupancy, upstream limits and actual version-specific behavior. Reducing idle cache alone may increase connection setup overhead without fixing active concurrency pressure.

**Follow-up — Which other evidence matters?**

Backend accepted connections, active requests, worker/limit configuration and latency.

*References:* P1 · Documentation-based · [ngx_http_upstream_module](https://nginx.org/en/docs/http/ngx_http_upstream_module.html)

<a name="ng505"></a>
### 9. Is retrying POST automatically safe if the proxy saw a timeout?

**Interview answer**

No. The upstream might have received and processed the request before the proxy stopped waiting. Repeating a non-idempotent write can cause duplicate side effects. I use explicit application-level idempotency guarantees and a bounded retry policy, and verify the operation's actual outcome before reissuing an ambiguous mutation.

**Follow-up — Can an HTTP method alone prove implementation is idempotent?**

No; method semantics guide design, but backend contract and behavior matter.

*References:* P1 · Documentation-based · [rfc9110](https://datatracker.ietf.org/doc/html/rfc9110) · [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)

<a name="topic-2"></a>
## 2. TLS, limits and caches

**Scenarios**

<a name="ng405"></a>
### 10. A new certificate was installed but clients still see the old one. What do you check?

**Situation and task**

Identify exact hostname/SNI, endpoint and old/new public certificate fingerprint.

**Action**

Review which listener and virtual host serve that hostname, and whether the candidate config was tested and reloaded on all serving proxies. Compare certificate presented by the real endpoint with approved local cert metadata and inspect upstream CDN/load balancer termination if present.

**Result to verify**

Approved endpoint presents intended cert/chain for exact hostname and representative clients establish trust.

**Rollback boundary**

Restore previous compatible cert/config if new deployment causes TLS failures and old cert remains valid; otherwise follow approved certificate recovery.

**Follow-up — Does changing local certificate file always update served cert immediately?**

No; relevant process/config reload or another TLS termination layer may govern serving behavior.

**Prevent recurrence**

Monitor certificate expiration and verify actual served certificate after renewal.

[Commands and interpretation](../cheatsheets/nginx.md#case-ng405)

*References:* P0 · Original scenario · [configuring_https_servers](https://nginx.org/en/docs/http/configuring_https_servers.html) · [ngx_http_ssl_module](https://nginx.org/en/docs/http/ngx_http_ssl_module.html) · [control](https://nginx.org/en/docs/control.html)

<a name="ng406"></a>
### 11. Users behind a proxy all hit a request-rate limit. What do you investigate?

**Situation and task**

Identify limiting zone/key, affected request cohort and recent trusted proxy or network changes.

**Action**

Inspect actual client identity resolution and trusted proxy configuration. If all clients are grouped under one proxy IP, correct the narrowly scoped real-address trust policy or rate-limit key based on intended architecture. Do not trust arbitrary forwarded headers from internet clients.

**Result to verify**

Legitimate distinct clients are handled according to policy and abuse protection still works.

**Rollback boundary**

Restore previous approved config if users can spoof identity or rate protection is lost.

**Follow-up — Should you blindly trust X-Forwarded-For?**

No; only accept forwarded identity from known trusted proxy addresses.

**Prevent recurrence**

Review proxy chain changes and test rate-limit identity using synthetic clients.

[Commands and interpretation](../cheatsheets/nginx.md#case-ng406)

*References:* P0 · Original scenario · [ngx_http_limit_req_module](https://nginx.org/en/docs/http/ngx_http_limit_req_module.html) · [ngx_http_realip_module](https://nginx.org/en/docs/http/ngx_http_realip_module.html) · [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)

<a name="ng407"></a>
### 12. Clients receive stale cached HTML after release. How do you respond?

**Situation and task**

Scope stale URL, affected cohort and exact release asset versions; identify whether Nginx, CDN or browser cached it.

**Action**

Inspect response cache headers and configured Nginx cache key/bypass/expiry; compare direct authorized origin response and proxy response. If stale HTML references removed assets, preserve or restore compatible assets and correct release/cache handling. Invalidate only authorized scope if policy supports it.

**Result to verify**

Fresh and cached-client paths return compatible content and expected cache status/headers.

**Rollback boundary**

Restore prior compatible release or asset set if stale content breaks critical flows.

**Follow-up — Does clearing browser cache prove shared proxy cache is fixed?**

No; it affects only that client's stored copies.

**Prevent recurrence**

Use versioned assets and suitable HTML cache policy; test mixed old/new content.

[Commands and interpretation](../cheatsheets/nginx.md#case-ng407)

*References:* P0 · Original scenario · [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) · [ngx_http_proxy_module#proxy_cache](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_cache) · [rfc9110](https://datatracker.ietf.org/doc/html/rfc9110)

## Labs

Offline synthetic reasoning only. Nginx is unavailable here; do not assume these simplified functions emulate the full server behavior.

### Lab 1. Prefix URI transformation

```bash
python3 tools/check_nginx_reasoning.py
```

Compare `/api/users` forwarded unchanged versus with a normal `/api/` prefix replacement. Actual Nginx URI normalization, regex locations, rewrites and config specifics require a disposable Nginx validation setup.

### Lab 2. Timeout phases and safe retry conditions

The same fixture compares connection establishment versus upstream response timeout and an ambiguous write retry with/without an explicit safe contract. These are decision illustrations, not complete HTTP or Nginx implementation rules. Test real timeout behavior only against an approved local fixture service.

[Home](../README.md) · [Concepts](nginx.md) · [Scenarios and tricky](nginx-scenarios-and-tricky.md) · [Debug](../cheatsheets/nginx.md)
