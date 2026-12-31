# Nginx and reverse proxies · 20 interview questions

<!-- expanded-subject: nginx -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/nginx.md) · [Scenarios and tricky](nginx-scenarios-and-tricky.md)

Start with the reverse proxy request path, then learn routing, TLS, timeouts, headers and load balancing. Use access/error logs and upstream timing to explain failures before deciding on a controlled change.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](nginx-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/nginx.md).
- [1. Proxy foundations and request flow](#topic-1) · 8 questions · [Basic](#ng101)
- [2. Routing, connections and traffic behavior](#topic-2) · 9 questions · [Intermediate](#ng201) / [Advanced](#ng302)
- [3. Retries, caching and diagnostic timing](#topic-3) · 3 questions · [Advanced](#ng301)

<a name="topic-1"></a>
## 1. Proxy foundations and request flow

**Basic**

<a name="basic"></a>
<a name="ng101"></a>
### 1. Why place Nginx in front of an application?

**Interview answer**

I use Nginx as a reverse proxy to accept client requests and route them to managed upstream applications. It can centralize TLS termination, routing, load balancing and selected request limits. I configure upstream timing and request IDs so failures can be located quickly. For example public clients reach an HTTPS endpoint while a backend API listens on a private service address.

**Follow-up — Does a reverse proxy replace application authentication?**

No; protect backend authorization and network access independently.

*References:* P0 · Documentation-based · [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) · [beginners_guide](https://nginx.org/en/docs/beginners_guide.html)

<a name="ng102"></a>
### 2. How do a forward proxy and reverse proxy differ?

**Interview answer**

A forward proxy acts on behalf of clients reaching external servers, while a reverse proxy acts in front of servers receiving client requests. Nginx commonly handles reverse-proxy routing to known upstream applications. I check the trust boundary because client and backend identity, certificates and headers may differ on either side of the proxy.

**Follow-up — Does a reverse proxy have to rewrite the response?**

No; forwarding, routing and selected transformations depend on configuration.

*References:* P0 · Documentation-based · [rfc9110](https://datatracker.ietf.org/doc/html/rfc9110) · [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)

<a name="ng103"></a>
### 3. How do server blocks and location blocks choose requests?

**Interview answer**

A server block represents a listener and virtual host configuration; Nginx uses listen address/port and server name matching to select it. Location matching then determines handling based on request URI. Exact, prefix and regular-expression locations have documented selection rules. I inspect the effective server and matching location when one path behaves differently from another.

**Follow-up — Can the default server catch unexpected hostnames?**

Yes; default server selection depends on listen address/port and matching.

*References:* P0 · Documentation-based · [request_processing](https://nginx.org/en/docs/http/request_processing.html) · [ngx_http_core_module](https://nginx.org/en/docs/http/ngx_http_core_module.html)

<a name="ng104"></a>
### 4. What is an upstream block?

**Interview answer**

An upstream block groups backend servers and sets connection and load-balancing behavior. Nginx can proxy matching requests to that named group, using configured selection such as round robin or least connections. I compare actual upstream addresses, capacity and availability, then verify logs reveal which backend handled each request.

**Follow-up — Do equal upstream weights guarantee exactly equal requests?**

Not necessarily; worker state, connections, failures and algorithms affect distribution.

*References:* P0 · Documentation-based · [ngx_http_upstream_module](https://nginx.org/en/docs/http/ngx_http_upstream_module.html) · [load_balancing](https://nginx.org/en/docs/http/load_balancing.html)

<a name="ng105"></a>
### 5. What is TLS termination versus TLS passthrough?

**Interview answer**

TLS termination decrypts the client-side TLS connection at a proxy and creates a separate backend connection, which can be HTTP or HTTPS. TLS passthrough forwards encrypted traffic without HTTP-layer decryption at that point. I choose based on security requirements, routing and backend trust. If Nginx terminates and re-encrypts traffic, I independently verify backend certificate policy.

**Follow-up — Does TLS termination guarantee the backend hop is encrypted?**

No; configure and verify upstream TLS separately where required.

*References:* P0 · Documentation-based · [configuring_https_servers](https://nginx.org/en/docs/http/configuring_https_servers.html) · [ngx_http_ssl_module](https://nginx.org/en/docs/http/ngx_http_ssl_module.html) · [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)

<a name="ng106"></a>
### 6. What are Nginx access logs and error logs?

**Interview answer**

Access logs record requests and their results, often including status, request time, upstream address and response timing when configured. Error logs provide detailed proxy or configuration failures. I correlate both with application logs and request identifiers rather than assuming all 5xx responses originate in Nginx itself.

**Follow-up — Should a request log always include authorization headers?**

No; protect credentials and private request data.

*References:* P0 · Documentation-based · [ngx_http_log_module](https://nginx.org/en/docs/http/ngx_http_log_module.html) · [ngx_http_upstream_module](https://nginx.org/en/docs/http/ngx_http_upstream_module.html)

<a name="ng107"></a>
### 7. What are common 502 and 504 gateway responses?

**Interview answer**

A 502 indicates a proxy received an invalid response from an upstream or could not complete the upstream exchange in ways mapped to that status. A 504 indicates a gateway did not receive a timely upstream response. I inspect actual error log messages and upstream timings to distinguish connection refusal, TLS/protocol mismatch, reset or timeout. The response code alone is not a root cause.

**Follow-up — Can the upstream application itself return 502 or 504?**

Yes; compare upstream status and request path to identify origin.

*References:* P0 · Documentation-based · [rfc9110](https://datatracker.ietf.org/doc/html/rfc9110) · [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)

<a name="ng108"></a>
### 8. What is Nginx configuration test and graceful reload?

**Interview answer**

A configuration test checks whether the selected config can be loaded, and a graceful reload starts workers with the new configuration while old workers finish existing requests. I validate the exact candidate and inspect deployment logs before authorizing reload. A syntax-valid file may still route to the wrong backend or cause a runtime failure, so I verify real traffic afterward.

**Follow-up — Does a graceful reload mean every existing connection immediately switches?**

No; old workers can continue processing existing connections.

*References:* P0 · Documentation-based · [beginners_guide](https://nginx.org/en/docs/beginners_guide.html) · [control](https://nginx.org/en/docs/control.html)

<a name="topic-2"></a>
## 2. Routing, connections and traffic behavior

**Intermediate**

<a name="intermediate"></a>
<a name="ng201"></a>
### 9. How do connect and read timeouts differ?

**Interview answer**

Connect timeout covers establishing the upstream connection. Proxy read timeout covers the interval between successive reads from the upstream, not necessarily the total response duration. A streaming response can keep making progress as long as read gaps are acceptable. I compare connect and response timings to identify if failure is connection establishment, backend work or idle streaming behavior.

**Follow-up — Is proxy_read_timeout the total client request deadline?**

No; other layers and overall application deadline can impose independent limits.

*References:* P1 · Documentation-based · [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)

<a name="ng202"></a>
### 10. How can a trailing slash on proxy_pass alter routing?

**Interview answer**

When proxy_pass includes a URI in a normal prefix location, Nginx replaces the matching normalized location prefix with that URI. Without a specified URI it generally forwards the request URI according to documented processing behavior. For example location /api/ with proxy_pass http://backend/ can send /api/users as /users. I test exact paths because regex locations and rewrites have additional rules.

**Follow-up — Can the slash cause backend 404s?**

Yes; a changed backend path may not match its routes.

*References:* P1 · Documentation-based · [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) · [ngx_http_core_module](https://nginx.org/en/docs/http/ngx_http_core_module.html)

<a name="ng203"></a>
### 11. How do X-Forwarded-For, Host and X-Forwarded-Proto matter?

**Interview answer**

Proxy headers can convey intended host, transport scheme and client-address information to the backend. I set them deliberately for the application's routing and security contract. A client can supply spoofed forwarded values, so real-address extraction should trust only known proxy boundaries. I avoid using arbitrary incoming header content as trusted identity.

**Follow-up — Does X-Forwarded-For always reveal the actual original client?**

No; interpretation depends on trusted proxy chain and header policy.

*References:* P1 · Documentation-based · [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) · [ngx_http_realip_module](https://nginx.org/en/docs/http/ngx_http_realip_module.html)

<a name="ng204"></a>
### 12. How do passive upstream health checks work?

**Interview answer**

Nginx can mark certain upstream failures when communication fails according to configured max_fails, fail_timeout and applicable retry classification. Later requests may avoid that server for the configured period. Passive checks depend on observed traffic; they are not the same as periodically probing application health. I check backend readiness and actual request failures to confirm recovery.

**Follow-up — Do all Nginx versions and editions include the same active health features?**

No; verify installed edition and supported module configuration.

*References:* P1 · Documentation-based · [ngx_http_upstream_module](https://nginx.org/en/docs/http/ngx_http_upstream_module.html) · [load_balancing](https://nginx.org/en/docs/http/load_balancing.html)

<a name="ng205"></a>
### 13. How do upstream keepalive connections affect performance?

**Interview answer**

Reusable upstream connections reduce repeated connection establishment overhead. The keepalive setting concerns idle connection caching, not a global upper limit on connections. I coordinate backend capacity and timeout behavior. Current Nginx docs say HTTP proxying defaults to HTTP/1.1 and upstream keepalive behavior changed in 1.29.7; older releases may require explicit configuration. I check the installed version rather than assuming defaults.

**Follow-up — Can more connections overload the backend?**

Yes; reusable connections do not remove resource limits.

*References:* P1 · Documentation-based · [ngx_http_upstream_module](https://nginx.org/en/docs/http/ngx_http_upstream_module.html) · [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)

<a name="ng206"></a>
### 14. How do proxy buffering and streaming affect application behavior?

**Interview answer**

Response buffering may read upstream data into memory or temporary files so client delivery and upstream reads can proceed at different speeds. Some streaming operations need prompt forwarding rather than large buffering delays. I choose based on payload size, latency, resource use and protocol expectations, and test the end-to-end behavior. Disabling buffering can keep upstream connections occupied longer.

**Follow-up — Does turning off buffering always improve throughput?**

No; tradeoffs depend on client speed, backend resources and data flow.

*References:* P1 · Documentation-based · [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)

<a name="ng207"></a>
### 15. How do you proxy WebSocket connections with Nginx?

**Interview answer**

WebSocket begins with an HTTP upgrade exchange, then uses an ongoing connection. For HTTP/1.1 proxying I configure forwarding of the required Upgrade and Connection headers, because hop-by-hop headers are not normally forwarded as ordinary end-to-end headers. I also align idle timeouts and application heartbeat policy. I test the upgrade and a longer-lived message exchange.

**Follow-up — Does a successful 101 response prove every later message succeeds?**

No; idle timeout, network and application behavior still matter.

*References:* P1 · Documentation-based · [websocket](https://nginx.org/en/docs/http/websocket.html) · [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)

<a name="ng208"></a>
### 16. How do you limit request rates and concurrent connections safely?

**Interview answer**

Request limiting controls rate over time, with configuration for bursts and delays; connection limiting controls relevant concurrent connection accounting. I select a meaningful key, accounting for trusted proxy identity, and choose thresholds based on service capacity and legitimate traffic. I verify rejected or delayed traffic and protect against inadvertently throttling every client behind one proxy IP.

**Follow-up — Should every caller share one fixed global limit?**

Not necessarily; choose scope based on the actual protection objective.

*References:* P1 · Documentation-based · [ngx_http_limit_req_module](https://nginx.org/en/docs/http/ngx_http_limit_req_module.html) · [ngx_http_limit_conn_module](https://nginx.org/en/docs/http/ngx_http_limit_conn_module.html) · [ngx_http_realip_module](https://nginx.org/en/docs/http/ngx_http_realip_module.html)

**Advanced**

<a name="ng302"></a>
### 17. How do you diagnose stale upstream DNS addresses?

**Interview answer**

I compare the configured hostname, actual selected upstream address and trusted resolver's current result. Some configurations resolve at configuration load while dynamic resolution requires applicable resolver and upstream options. Support for upstream server resolve in open-source Nginx changed in 1.27.3. I check installed version and avoid assuming every hostname is refreshed automatically.

**Follow-up — Does a DNS record update necessarily affect an existing keepalive connection?**

No; connections and resolver/configuration behavior can preserve an earlier destination.

*References:* P1 · Documentation-based · [ngx_http_upstream_module](https://nginx.org/en/docs/http/ngx_http_upstream_module.html) · [ngx_http_core_module](https://nginx.org/en/docs/http/ngx_http_core_module.html)

<a name="topic-3"></a>
## 3. Retries, caching and diagnostic timing

**Advanced**

<a name="advanced"></a>
<a name="ng301"></a>
### 18. How would you choose a retry policy?

**Interview answer**

I align connection, read and overall deadlines across layers and consider whether a failed request may already have changed data. I retry only eligible failures within a bounded attempt/time budget and prefer operations with safe idempotency semantics. A timeout is not proof the backend did nothing, so retrying a non-idempotent request can duplicate side effects.

**Follow-up — Does Nginx retry non-idempotent requests automatically by default after sending them?**

The proxy_next_upstream documentation restricts that behavior unless explicitly enabled; verify the configured conditions.

*References:* P1 · Documentation-based · [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) · [rfc9110](https://datatracker.ietf.org/doc/html/rfc9110)

<a name="ng303"></a>
### 19. How do you prevent caching authenticated content for another user?

**Interview answer**

I design caching eligibility and cache keys according to response content and identity requirements. Before enabling caching for authenticated traffic I ensure sensitive responses cannot be shared across users; usually I exclude personalized/private responses from shared caching. I honor relevant Cache-Control/Vary and configured bypass rules, verify with fictional separate identities and never test by exposing real user data.

**Follow-up — Does including a request path alone make a safe cache key?**

No; identity and other response-changing inputs may matter.

*References:* P1 · Documentation-based · [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) · [ngx_http_proxy_module#proxy_cache](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_cache)

<a name="ng304"></a>
### 20. How would you use upstream timing fields to isolate backend slowness?

**Interview answer**

I configure appropriate access-log fields such as upstream connect time, header time, response time, request time and upstream status. Comparing them helps distinguish connection establishment from waiting for response or total downstream transfer. I inspect multiple attempts and correlate with application queues, dependencies and timestamped errors. Individual timing fields can be absent or list several upstream attempts.

**Follow-up — Does a short connect time prove the entire upstream is healthy?**

No; request processing can still be slow or fail.

*References:* P1 · Documentation-based · [ngx_http_upstream_module](https://nginx.org/en/docs/http/ngx_http_upstream_module.html) · [ngx_http_log_module](https://nginx.org/en/docs/http/ngx_http_log_module.html) · [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)

## Quick revision

- [Why place Nginx in front of an application?](#ng101)
- [How do connect and read timeouts differ?](#ng201) · [How do you diagnose stale upstream DNS addresses?](#ng302)
- [How would you choose a retry policy?](#ng301)

## References

Official technical references reviewed in this chapter.

- [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)
- [rfc9110](https://datatracker.ietf.org/doc/html/rfc9110)
- [manpage](https://curl.se/docs/manpage.html)
- [ngx_http_core_module](https://nginx.org/en/docs/http/ngx_http_core_module.html)
- [beginners_guide](https://nginx.org/en/docs/beginners_guide.html)
- [ngx_http_upstream_module](https://nginx.org/en/docs/http/ngx_http_upstream_module.html)
- [ngx_http_log_module](https://nginx.org/en/docs/http/ngx_http_log_module.html)
- [ngx_http_ssl_module](https://nginx.org/en/docs/http/ngx_http_ssl_module.html)
- [websocket](https://nginx.org/en/docs/http/websocket.html)
- [ngx_http_limit_req_module](https://nginx.org/en/docs/http/ngx_http_limit_req_module.html)
- [ngx_http_limit_conn_module](https://nginx.org/en/docs/http/ngx_http_limit_conn_module.html)
- [ngx_http_realip_module](https://nginx.org/en/docs/http/ngx_http_realip_module.html)
- [control](https://nginx.org/en/docs/control.html)
- [request_processing](https://nginx.org/en/docs/http/request_processing.html)
- [ngx_http_proxy_module#proxy_cache](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_cache)
- [load_balancing](https://nginx.org/en/docs/http/load_balancing.html)
- [configuring_https_servers](https://nginx.org/en/docs/http/configuring_https_servers.html)
- [ngx_http_fastcgi_module](https://nginx.org/en/docs/http/ngx_http_fastcgi_module.html)

[Home](../README.md) · [Concepts](nginx.md) · [Scenarios and tricky](nginx-scenarios-and-tricky.md) · [Debug](../cheatsheets/nginx.md)
