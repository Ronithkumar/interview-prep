# Networking · Scenarios and tricky questions

[Home](../README.md) · [Concepts](../interview-questions/networking-concepts.md) · [Scenarios and tricky](../interview-questions/networking-scenarios-and-tricky.md) · [Debug](../cheatsheets/networking.md) · [Speaking guide](../SPEAKING.md)

[Scenarios](#scenarios) · [Tricky](#tricky) · [Labs](#labs)

Give the impact, your first check, a competing explanation and a recovery test before revealing the answer. [Risk labels](../cheatsheets/README.md#risk-labels)

## Scenarios

- [N401 · An API works on localhost but another host cannot reach it. What next?](#n401)
- [N402 · The service works by IP but fails by hostname. How do you isolate DNS?](#n402)
- [N403 · SSH to an EC2 VM times out. How would you avoid locking everyone out?](#n403)
- [N404 · TLS breaks on one hostname after certificate rotation. What do you check?](#n404)
- [N405 · A gateway returns 502 or 504 after a release. Where do you look?](#n405)
- [N406 · Only one client sees 429 while others see 200. Is the service down?](#n406)
- [N407 · A rollout fails with address already in use. Should you stop the existing process?](#n407)

## N401

**An API works on localhost but another host cannot reach it. What next?**

<details><summary>Answer and follow-up</summary>

P0 · Original scenario · [N1](https://man7.org/linux/man-pages/man8/ss.8.html) · [N2](https://man7.org/linux/man-pages/man8/ip-route.8.html) · [N18](https://curl.se/docs/manpage.html)

**Situation and task**

I’d confirm the caller, port, protocol, intended exposure and whether a proxy is supposed to be the only listener. I’d avoid opening access before locating the boundary.

**Action**

A loopback-only listener explains direct remote failure if direct access is intended. If the correct address is listening, I’d check the client route, security policy and return path. An immediate refusal and a timeout point to different hypotheses. I’d restore the approved listener or proxy mapping on one target, keeping access limited to intended callers.

**Result to verify**

I’d verify the intended caller succeeds and a prohibited path remains blocked using approved policy checks.

**Rollback boundary**

**Follow-up — When would you back out?**

I’d restore the previous configuration if unexpected clients gain access or the canary fails health checks.

**Prevent recurrence**

Test from the consumer network as well as inside the service.

**Checks behind the answer**

**R**

```bash
ss -lntp 'sport = :8080'
ip route get 192.0.2.10
```

**P**

```bash
curl -sS --connect-timeout 2 --max-time 5 -o /dev/null -w '%{response_code}' http://127.0.0.1:8080/health
```

[Open the incident card](../cheatsheets/networking.md#case-n401)

</details>

[Scenarios ↑](#scenarios)

## N402

**The service works by IP but fails by hostname. How do you isolate DNS?**

<details><summary>Answer and follow-up</summary>

P0 · Original scenario · [N21](https://man7.org/linux/man-pages/man1/getent.1.html) · [N24](https://bind9.readthedocs.io/en/latest/manpages.html) · [N38](https://man7.org/linux/man-pages/man5/nsswitch.conf.5.html) · [N11](https://datatracker.ietf.org/doc/html/rfc2308)

**Situation and task**

I’d ask which clients fail and whether the original IP test preserved TLS and HTTP hostname routing. The goal is to test one variable at a time.

**Action**

I’d compare application resolution with the DNS answer and status. A mismatch suggests an override, cache or resolver path. NXDOMAIN, a missing type and a resolver timeout each require a different next check. I’d correct a confirmed stale override or restore the intended record through the DNS owner and respect existing cache lifetimes.

**Result to verify**

I’d verify resolution and a hostname-based request from the affected client and a separate resolver context.

**Rollback boundary**

**Follow-up — When would you back out?**

I’d restore the prior record set if more clients fail and keep the previous endpoint healthy through cache expiry.

**Prevent recurrence**

Test private and public views separately and plan TTL changes ahead of migrations.

**Checks behind the answer**

**P**

```bash
getent ahosts api.example.test
dig +time=2 +tries=1 api.example.test A
dig +time=2 +tries=1 api.example.test AAAA
```

[Open the incident card](../cheatsheets/networking.md#case-n402)

</details>

[Scenarios ↑](#scenarios)

## N403

**SSH to an EC2 VM times out. How would you avoid locking everyone out?**

<details><summary>Answer and follow-up</summary>

P0 · Original scenario · [N22](https://man7.org/linux/man-pages/man1/ssh.1.html) · [N37](https://man7.org/linux/man-pages/man5/ssh_config.5.html) · [N2](https://man7.org/linux/man-pages/man8/ip-route.8.html) · [N19](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [N20](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html) · [E4](../research/INTERVIEW-EXPERIENCES.md#e4)

**Situation and task**

I’d keep any existing session open, confirm the instance state and approved access path, and distinguish timeout from authentication failure or a host-key warning.

**Action**

If the TCP connection never establishes I’d check the chosen address, route, subnet ACLs, permitted source, firewall and listener via approved console access. A completed handshake followed by permission denial moves the investigation to identity and account policy. I’d restore the last known-good narrow rule or listener configuration through the management path. I’d independently verify any changed host key.

**Result to verify**

I’d open a fresh session through the approved route, verify the host identity and confirm intended source restrictions.

**Rollback boundary**

**Follow-up — When would you back out?**

I’d revert the change from the preserved management session if a second connection fails or access broadens.

**Prevent recurrence**

Keep a tested recovery path and validate access changes before retiring the previous route.

**Checks behind the answer**

**R**

```bash
ip route get 192.0.2.10
```

**P**

```bash
ssh -v -o BatchMode=yes -o ConnectTimeout=5 -o StrictHostKeyChecking=yes ops@host.example.test true
```

[Open the incident card](../cheatsheets/networking.md#case-n403)

</details>

[Scenarios ↑](#scenarios)

## N404

**TLS breaks on one hostname after certificate rotation. What do you check?**

<details><summary>Answer and follow-up</summary>

P0 · Original scenario · [N23](https://docs.openssl.org/3.0/man1/openssl-s_client/) · [N25](https://datatracker.ietf.org/doc/html/rfc9525) · [N34](https://datatracker.ietf.org/doc/html/rfc6066) · [N6](https://datatracker.ietf.org/doc/html/rfc8446)

**Situation and task**

I’d capture the verification error and client time. I’d identify where TLS terminates and whether all listeners received the same certificate.

**Action**

I’d separate a name mismatch from an incomplete chain, expiry or unknown authority. If only one edge fails I’d compare its SNI mapping and chain with a healthy edge using the same trust context. I’d deploy the correct chain and hostname binding to one endpoint. I’d keep verification enabled throughout.

**Result to verify**

I’d validate from affected client types, confirm the intended hostname and check handshake errors across all targets.

**Rollback boundary**

**Follow-up — When would you back out?**

I’d restore the previous certificate only if it remains valid and uncompromised. Otherwise I’d use a fresh valid replacement.

**Prevent recurrence**

Monitor served certificates, chain validity and expiry from outside the termination layer.

**Checks behind the answer**

**R**

```bash
date -u
```

**P**

```bash
timeout 8 openssl s_client -connect api.example.test:443 -servername api.example.test -verify_hostname api.example.test -verify_return_error -brief </dev/null
```

[Open the incident card](../cheatsheets/networking.md#case-n404)

</details>

[Scenarios ↑](#scenarios)

## N405

**A gateway returns 502 or 504 after a release. Where do you look?**

<details><summary>Answer and follow-up</summary>

P0 · Original scenario · [N5](https://datatracker.ietf.org/doc/html/rfc9110) · [N18](https://curl.se/docs/manpage.html) · [X20](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [X40](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)

**Situation and task**

I’d identify the gateway issuing the status, get a request ID and compare old and new targets. My immediate goal is to keep known-good capacity available.

**Action**

A 502 with connection refusal suggests the upstream listener, port or protocol. A 504 after the upstream accepted the request pushes me toward queueing, dependency latency and timeout budgets. I’d compare logs and target-health reasons. For a confirmed bad target mapping I’d shift a small share to the last healthy version and correct the mapping. I’d avoid extending timeouts blindly.

**Result to verify**

I’d compare representative requests, upstream latency, queue depth and gateway error rate across versions.

**Rollback boundary**

**Follow-up — When would you back out?**

I’d stop the shift and restore the preceding routing weights if healthy capacity saturates or errors rise.

**Prevent recurrence**

Make readiness checks cover the actual protocol and add deployment gates for errors and latency.

**Checks behind the answer**

**R**

```bash
ss -lntp
journalctl -u nginx --since '10 min ago' -n 50 --no-pager
```

**P**

```bash
curl -sS --max-time 5 -o /dev/null -w '%{response_code} %{time_starttransfer}' https://api.example.test/health
```

[Open the incident card](../cheatsheets/networking.md#case-n405)

</details>

[Scenarios ↑](#scenarios)

## N406

**Only one client sees 429 while others see 200. Is the service down?**

<details><summary>Answer and follow-up</summary>

P1 · Original scenario · [N5](https://datatracker.ietf.org/doc/html/rfc9110) · [N17](https://datatracker.ietf.org/doc/html/rfc6585) · [N18](https://curl.se/docs/manpage.html)

**Situation and task**

I’d identify the rate-limiting layer and the quota key. I’d check whether separate callers share an identity or egress address and whether retries changed recently.

**Action**

I’d use existing request logs and response metadata to examine Retry-After and request rates by approved client dimension. A healthy health path does not prove that the affected endpoint has budget. I’d reduce concurrency and apply capped backoff with jitter for safe retries. For a quota regression I’d restore the reviewed limit with the owner.

**Result to verify**

I’d verify useful throughput recovers while retries, throttles and dependency saturation fall.

**Rollback boundary**

**Follow-up — When would you back out?**

I’d return to the last stable client configuration if queues grow unsafely and stop retries that amplify load.

**Prevent recurrence**

Budget retries and alert on throttled operations by service class.

**Checks behind the answer**

**P**

```bash
curl -sS --max-time 5 -o /dev/null -w '%{response_code}' https://api.example.test/health
```

[Open the incident card](../cheatsheets/networking.md#case-n406)

</details>

[Scenarios ↑](#scenarios)

## N407

**A rollout fails with address already in use. Should you stop the existing process?**

<details><summary>Answer and follow-up</summary>

P1 · Original scenario · [N1](https://man7.org/linux/man-pages/man8/ss.8.html) · [L3](https://man7.org/linux/man-pages/man1/ps.1.html) · [L12](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html)

**Situation and task**

I’d identify who owns the port and whether the existing process serves live traffic. A duplicate launch and a legitimate shared listener need different responses.

**Action**

I’d compare the listener address and network namespace with the deployment configuration. A wildcard bind can overlap a more specific address. Missing ownership details can mean insufficient privileges. If two supervisors started the same app, I’d disable the duplicate launch through its deployment configuration and retain the healthy owner.

**Result to verify**

I’d verify only the intended owner serves the route, traffic succeeds and the next deployment starts cleanly.

**Rollback boundary**

**Follow-up — When would you back out?**

I’d restore the prior supervisor configuration if readiness drops, taking care to avoid another double start.

**Prevent recurrence**

Document port ownership and reserve distinct ports for overlapping releases.

**Checks behind the answer**

**R**

```bash
ss -lntp 'sport = :8080'
ps -p 1234 -o pid,ppid,etime,comm
systemctl status api.service --no-pager
```

[Open the incident card](../cheatsheets/networking.md#case-n407)

</details>

[Scenarios ↑](#scenarios)

## Tricky

- [N501 · Does a curl exit code of zero mean the API succeeded?](#n501)
- [N502 · Does fetching an HTTPS URL by IP isolate DNS?](#n502)
- [N503 · Does connection refused prove the server is offline?](#n503)
- [N504 · Does an empty dig +short result prove the name does not exist?](#n504)
- [N505 · Can a timed-out POST already have succeeded?](#n505)

## N501

**Does a curl exit code of zero mean the API succeeded?**

<details><summary>Answer and follow-up</summary>

P0 · Documentation-based · [N18](https://curl.se/docs/manpage.html) · [N5](https://datatracker.ietf.org/doc/html/rfc9110)

**Say it aloud**

No. By default curl can complete an HTTP transfer successfully even when the response status is 503. I check transport status and the endpoint’s expected HTTP and content contract separately. For an automated readiness gate I’d validate the exact accepted status and a meaningful body where appropriate.

A login redirect can produce a valid HTTP response while the protected operation remains unavailable. I’d test that case explicitly.

**Follow-up — Does --fail catch all unacceptable statuses?**

No. For example a redirect may still pass. Check the expected response explicitly.

</details>

[Tricky ↑](#tricky)

## N502

**Does fetching an HTTPS URL by IP isolate DNS?**

<details><summary>Answer and follow-up</summary>

P0 · Documentation-based · [N6](https://datatracker.ietf.org/doc/html/rfc8446) · [N18](https://curl.se/docs/manpage.html) · [N34](https://datatracker.ietf.org/doc/html/rfc6066)

**Say it aloud**

It changes more than DNS. The URL host can change the TLS name, certificate check and HTTP virtual host. I’d preserve the hostname and direct a single authorized request to the intended IP using curl’s resolve option. I’d account for any proxy performing resolution.

If the pinned request works while normal resolution fails, I’d compare the selected addresses, caches and paths. I still need evidence before blaming an authoritative record.

**Follow-up — Is a Host header alone enough?**

No. TLS negotiation occurs before the HTTP header is sent.

</details>

[Tricky ↑](#tricky)

## N503

**Does connection refused prove the server is offline?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [N1](https://man7.org/linux/man-pages/man8/ss.8.html) · [N3](https://datatracker.ietf.org/doc/html/rfc9293)

**Say it aloud**

No. It generally indicates an active rejection, often a reset from a host without a listener or from an intermediary. A timeout means the expected progress did not occur in time. I’d confirm the exact connection phase, address family and destination.

For a refusal I’d start with listener ownership and port mapping. For a timeout I’d compare route, filtering and return traffic before inspecting application credentials.

**Follow-up — Can a firewall cause either?**

Yes. A rejecting rule and a silent drop have different observable effects.

</details>

[Tricky ↑](#tricky)

## N504

**Does an empty dig +short result prove the name does not exist?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [N4](https://datatracker.ietf.org/doc/html/rfc1035) · [N11](https://datatracker.ietf.org/doc/html/rfc2308) · [N24](https://bind9.readthedocs.io/en/latest/manpages.html)

**Say it aloud**

No. Short output can hide the response status and authority information. The requested type may be absent even though the name exists. I’d inspect the complete response, resolver, record type and timeouts.

A NOERROR response with no AAAA data can coexist with a working A record. NXDOMAIN is about the queried name, while SERVFAIL indicates a resolution failure.

**Follow-up — What can keep a corrected record invisible?**

A resolver may retain a previously cached negative response.

</details>

[Tricky ↑](#tricky)

## N505

**Can a timed-out POST already have succeeded?**

<details><summary>Answer and follow-up</summary>

P1 · Documentation-based · [N3](https://datatracker.ietf.org/doc/html/rfc9293) · [N5](https://datatracker.ietf.org/doc/html/rfc9110) · [N18](https://curl.se/docs/manpage.html)

**Say it aloud**

Yes. The server could commit the operation before the response is lost or the client’s deadline expires. I’d check the request ID, transaction state and any idempotency contract before retrying. A transport timeout cannot answer that business question.

For an order submission I’d query the existing operation or reuse an agreed idempotency key. A blind second submission could create duplicate work.

**Follow-up — What if the outcome is still unknown?**

Reconcile with the system of record and escalate ambiguous state instead of guessing.

</details>

[Tricky ↑](#tricky)

## Labs

## A · Route selection

Given a default route via A, 10.0.0.0/8 via B and 10.4.0.0/16 via C, predict the path to 10.4.7.9 and 10.5.1.1. Assume one ordinary routing table.

<details><summary>Check</summary>

C and B respectively. Explain the longest matching prefix before considering a default.

</details>

## B · Separate two kinds of success

On an isolated local test service, arrange a healthy route returning 200 and an unavailable route returning 503. **P** Request each once with curl using a short deadline and collect both the HTTP status and process exit status.

**Pass** if your deployment gate accepts the healthy route and rejects the other even when both transfers complete. Add a redirect case and explain the allowed response contract.

## C · VPC return path

A client uses source port 49160 to call a service on TCP 443 in another subnet. Draw the four subnet ACL checks and annotate the destination port in each direction. Assume the VPC routes are present.

<details><summary>Check</summary>

Client outbound and service inbound need the forward path to 443. Service outbound and client inbound need the return path to 49160 for this connection. Derive the real client port range from its environment. Also evaluate stateful security groups.

</details>

[Home](../README.md) · [Concepts](../interview-questions/networking-concepts.md) · [Scenarios and tricky](../interview-questions/networking-scenarios-and-tricky.md) · [Debug](../cheatsheets/networking.md) · [Speaking guide](../SPEAKING.md)
