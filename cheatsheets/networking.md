# Networking · Debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/networking-concepts.md) · [Scenarios and tricky](../interview-questions/networking-scenarios-and-tricky.md) · [Debug](../cheatsheets/networking.md) · [Speaking guide](../SPEAKING.md)

Use the first matching symptom. Read the [safety guide](README.md) first. Examples assume the affected environment. All changes below are **C** unless labelled otherwise. Stop if the owner, scope or rollback is unclear.

- [An API works on localhost but another host cannot reach it. What next?](#case-n401)
- [The service works by IP but fails by hostname. How do you isolate DNS?](#case-n402)
- [SSH to an EC2 VM times out. How would you avoid locking everyone out?](#case-n403)
- [TLS breaks on one hostname after certificate rotation. What do you check?](#case-n404)
- [A gateway returns 502 or 504 after a release. Where do you look?](#case-n405)
- [Only one client sees 429 while others see 200. Is the service down?](#case-n406)
- [A rollout fails with address already in use. Should you stop the existing process?](#case-n407)

## Work down the path

**R** Inspect recent evidence first. **P** Perform only approved, bounded probes. The names ending in .test and addresses in 192.0.2.0/24 stand in for an authorized lab. A login attempt can produce security events. Never repeat authentication failures in a loop.

1. **Name** — `getent ahosts` follows the host’s configured name service. `dig` queries DNS. Read the status, TTL, resolver and answer type. `+tcp` changes DNS transport. `+time=2 +tries=1` limits waiting per query attempt.
2. **Route** — `ip route get` reports the kernel decision. `ip neigh show` reveals local neighbor state. A FAILED next hop points to a local link problem. Neither proves remote application health. A netlink permission error means visibility is limited. Use an authorized host view instead of changing privileges.
3. **Socket** — `ss -lntp` selects listening TCP sockets with numeric ports and process information where visible. `-u` selects UDP. `ss -tan` includes all TCP states. Examine the correct network namespace.
4. **TLS** — Set the SNI name and verify the hostname and chain. OpenSSL diagnostics may otherwise report an error and keep going. Check the client’s trust store.
5. **HTTP** — `-sS` suppresses progress and retains errors, `-o /dev/null` discards the body, `-w` prints selected metadata. `--connect-timeout` limits connection setup. `--max-time` bounds the transfer. Check the process exit code as well as the HTTP result.

## Time one safe GET · P

```bash
curl -sS --connect-timeout 2 --max-time 5 \
  -o /dev/null \
  -w 'code=%{response_code} dns=%{time_namelookup} tcp=%{time_connect} tls=%{time_appconnect} first=%{time_starttransfer} total=%{time_total}\n' \
  https://api.example.test/health
```

Example milestones in seconds for one fresh direct HTTPS connection with no redirect.

    dns 0.010   tcp 0.030   tls 0.080
    first 1.800   total 1.830

TCP setup took about 20 ms after lookup. TLS added about 50 ms. Focus on the 1.72 s from TLS completion to the first byte. Correlate with gateway and service traces. Proxies, connection reuse and redirects change the interpretation.

## Check a single endpoint · P

```bash
curl -sS --connect-timeout 2 --max-time 5 \
  --resolve api.example.test:443:192.0.2.10 \
  -o /dev/null -w '%{response_code}\n' \
  https://api.example.test/health
```

Use only when a direct connection is authorized. This preserves the URL identity. Check the remote address and proxy configuration before interpreting the result. Do not disable certificate validation.

## Case N401

[N401 · An API works on localhost but another host cannot reach it. What next?](../interview-questions/networking-scenarios-and-tricky.md#n401)

**R**

```bash
ss -lntp 'sport = :8080'
ip route get 192.0.2.10
```

**P**

```bash
curl -sS --connect-timeout 2 --max-time 5 -o /dev/null -w '%{response_code}' http://127.0.0.1:8080/health
```

**Interpret** — A loopback-only listener explains direct remote failure if direct access is intended. If the correct address is listening, I’d check the client route, security policy and return path. An immediate refusal and a timeout point to different hypotheses.

**Mitigate · C** — I’d restore the approved listener or proxy mapping on one target, keeping access limited to intended callers.

**Rollback** — I’d restore the previous configuration if unexpected clients gain access or the canary fails health checks.

**Verify** — I’d verify the intended caller succeeds and a prohibited path remains blocked using approved policy checks.

**Prevent** — Test from the consumer network as well as inside the service.

[N1](https://man7.org/linux/man-pages/man8/ss.8.html) · [N2](https://man7.org/linux/man-pages/man8/ip-route.8.html) · [N18](https://curl.se/docs/manpage.html)

## Case N402

[N402 · The service works by IP but fails by hostname. How do you isolate DNS?](../interview-questions/networking-scenarios-and-tricky.md#n402)

**P**

```bash
getent ahosts api.example.test
dig +time=2 +tries=1 api.example.test A
dig +time=2 +tries=1 api.example.test AAAA
```

**Interpret** — I’d compare application resolution with the DNS answer and status. A mismatch suggests an override, cache or resolver path. NXDOMAIN, a missing type and a resolver timeout each require a different next check.

**Mitigate · C** — I’d correct a confirmed stale override or restore the intended record through the DNS owner and respect existing cache lifetimes.

**Rollback** — I’d restore the prior record set if more clients fail and keep the previous endpoint healthy through cache expiry.

**Verify** — I’d verify resolution and a hostname-based request from the affected client and a separate resolver context.

**Prevent** — Test private and public views separately and plan TTL changes ahead of migrations.

[N21](https://man7.org/linux/man-pages/man1/getent.1.html) · [N24](https://bind9.readthedocs.io/en/latest/manpages.html) · [N38](https://man7.org/linux/man-pages/man5/nsswitch.conf.5.html) · [N11](https://datatracker.ietf.org/doc/html/rfc2308)

## Case N403

[N403 · SSH to an EC2 VM times out. How would you avoid locking everyone out?](../interview-questions/networking-scenarios-and-tricky.md#n403)

**R**

```bash
ip route get 192.0.2.10
```

**P**

```bash
ssh -v -o BatchMode=yes -o ConnectTimeout=5 -o StrictHostKeyChecking=yes ops@host.example.test true
```

**Interpret** — If the TCP connection never establishes I’d check the chosen address, route, subnet ACLs, permitted source, firewall and listener via approved console access. A completed handshake followed by permission denial moves the investigation to identity and account policy.

**Mitigate · C** — I’d restore the last known-good narrow rule or listener configuration through the management path. I’d independently verify any changed host key.

**Rollback** — I’d revert the change from the preserved management session if a second connection fails or access broadens.

**Verify** — I’d open a fresh session through the approved route, verify the host identity and confirm intended source restrictions.

**Prevent** — Keep a tested recovery path and validate access changes before retiring the previous route.

[N22](https://man7.org/linux/man-pages/man1/ssh.1.html) · [N37](https://man7.org/linux/man-pages/man5/ssh_config.5.html) · [N2](https://man7.org/linux/man-pages/man8/ip-route.8.html) · [N19](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [N20](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html) · [E4](../research/INTERVIEW-EXPERIENCES.md#e4)

## Case N404

[N404 · TLS breaks on one hostname after certificate rotation. What do you check?](../interview-questions/networking-scenarios-and-tricky.md#n404)

**R**

```bash
date -u
```

**P**

```bash
timeout 8 openssl s_client -connect api.example.test:443 -servername api.example.test -verify_hostname api.example.test -verify_return_error -brief </dev/null
```

**Interpret** — I’d separate a name mismatch from an incomplete chain, expiry or unknown authority. If only one edge fails I’d compare its SNI mapping and chain with a healthy edge using the same trust context.

**Mitigate · C** — I’d deploy the correct chain and hostname binding to one endpoint. I’d keep verification enabled throughout.

**Rollback** — I’d restore the previous certificate only if it remains valid and uncompromised. Otherwise I’d use a fresh valid replacement.

**Verify** — I’d validate from affected client types, confirm the intended hostname and check handshake errors across all targets.

**Prevent** — Monitor served certificates, chain validity and expiry from outside the termination layer.

[N23](https://docs.openssl.org/3.0/man1/openssl-s_client/) · [N25](https://datatracker.ietf.org/doc/html/rfc9525) · [N34](https://datatracker.ietf.org/doc/html/rfc6066) · [N6](https://datatracker.ietf.org/doc/html/rfc8446)

## Case N405

[N405 · A gateway returns 502 or 504 after a release. Where do you look?](../interview-questions/networking-scenarios-and-tricky.md#n405)

**R**

```bash
ss -lntp
journalctl -u nginx --since '10 min ago' -n 50 --no-pager
```

**P**

```bash
curl -sS --max-time 5 -o /dev/null -w '%{response_code} %{time_starttransfer}' https://api.example.test/health
```

**Interpret** — A 502 with connection refusal suggests the upstream listener, port or protocol. A 504 after the upstream accepted the request pushes me toward queueing, dependency latency and timeout budgets. I’d compare logs and target-health reasons.

**Mitigate · C** — For a confirmed bad target mapping I’d shift a small share to the last healthy version and correct the mapping. I’d avoid extending timeouts blindly.

**Rollback** — I’d stop the shift and restore the preceding routing weights if healthy capacity saturates or errors rise.

**Verify** — I’d compare representative requests, upstream latency, queue depth and gateway error rate across versions.

**Prevent** — Make readiness checks cover the actual protocol and add deployment gates for errors and latency.

[N5](https://datatracker.ietf.org/doc/html/rfc9110) · [N18](https://curl.se/docs/manpage.html) · [X20](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [X40](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)

## Case N406

[N406 · Only one client sees 429 while others see 200. Is the service down?](../interview-questions/networking-scenarios-and-tricky.md#n406)

**P**

```bash
curl -sS --max-time 5 -o /dev/null -w '%{response_code}' https://api.example.test/health
```

**Interpret** — I’d use existing request logs and response metadata to examine Retry-After and request rates by approved client dimension. A healthy health path does not prove that the affected endpoint has budget.

**Mitigate · C** — I’d reduce concurrency and apply capped backoff with jitter for safe retries. For a quota regression I’d restore the reviewed limit with the owner.

**Rollback** — I’d return to the last stable client configuration if queues grow unsafely and stop retries that amplify load.

**Verify** — I’d verify useful throughput recovers while retries, throttles and dependency saturation fall.

**Prevent** — Budget retries and alert on throttled operations by service class.

[N5](https://datatracker.ietf.org/doc/html/rfc9110) · [N17](https://datatracker.ietf.org/doc/html/rfc6585) · [N18](https://curl.se/docs/manpage.html)

## Case N407

[N407 · A rollout fails with address already in use. Should you stop the existing process?](../interview-questions/networking-scenarios-and-tricky.md#n407)

**R**

```bash
ss -lntp 'sport = :8080'
ps -p 1234 -o pid,ppid,etime,comm
systemctl status api.service --no-pager
```

**Interpret** — I’d compare the listener address and network namespace with the deployment configuration. A wildcard bind can overlap a more specific address. Missing ownership details can mean insufficient privileges.

**Mitigate · C** — If two supervisors started the same app, I’d disable the duplicate launch through its deployment configuration and retain the healthy owner.

**Rollback** — I’d restore the prior supervisor configuration if readiness drops, taking care to avoid another double start.

**Verify** — I’d verify only the intended owner serves the route, traffic succeeds and the next deployment starts cleanly.

**Prevent** — Document port ownership and reserve distinct ports for overlapping releases.

[N1](https://man7.org/linux/man-pages/man8/ss.8.html) · [L3](https://man7.org/linux/man-pages/man1/ps.1.html) · [L12](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html)

[Home](../README.md) · [Concepts](../interview-questions/networking-concepts.md) · [Scenarios and tricky](../interview-questions/networking-scenarios-and-tricky.md) · [Debug](../cheatsheets/networking.md) · [Speaking guide](../SPEAKING.md)
