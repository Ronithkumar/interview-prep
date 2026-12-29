# Networking · Scenario-based

[Home](../README.md) · [Networking](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Advanced](03-advanced.md) · [Tricky questions →](05-tricky-questions.md)

## Questions

- [N401 · An API works on localhost but another host cannot reach it. What next?](#n401)
- [N402 · The service works by IP but fails by hostname. How do you isolate DNS?](#n402)
- [N403 · SSH to an EC2 VM times out. How would you avoid locking everyone out?](#n403)
- [N404 · TLS breaks on one hostname after certificate rotation. What do you check?](#n404)
- [N405 · A gateway returns 502 or 504 after a release. Where do you look?](#n405)
- [N406 · Only one client sees 429 while others see 200. Is the service down?](#n406)
- [N407 · A rollout fails with address already in use. Should you stop the existing process?](#n407)

## N401

**An API works on localhost but another host cannot reach it. What next?**

P0 · Original scenario · [N1](https://man7.org/linux/man-pages/man8/ss.8.html) · [N2](https://man7.org/linux/man-pages/man8/ip-route.8.html) · [N18](https://curl.se/docs/manpage.html)

**Situation and task**

I’d confirm the caller, port, protocol, intended exposure and whether a proxy is supposed to be the only listener. I’d avoid opening access before locating the boundary.

**What I’d do**

A loopback-only listener explains direct remote failure if direct access is intended. If the correct address is listening, I’d check the client route, security policy and return path. An immediate refusal and a timeout point to different hypotheses. I’d restore the approved listener or proxy mapping on one target, keeping access limited to intended callers.

**Result I’d verify**

I’d verify the intended caller succeeds and a prohibited path remains blocked using approved policy checks.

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

[Questions ↑](#questions)

## N402

**The service works by IP but fails by hostname. How do you isolate DNS?**

P0 · Original scenario · [N21](https://man7.org/linux/man-pages/man1/getent.1.html) · [N24](https://bind9.readthedocs.io/en/latest/manpages.html) · [N38](https://man7.org/linux/man-pages/man5/nsswitch.conf.5.html) · [N11](https://datatracker.ietf.org/doc/html/rfc2308)

**Situation and task**

I’d ask which clients fail and whether the original IP test preserved TLS and HTTP hostname routing. The goal is to test one variable at a time.

**What I’d do**

I’d compare application resolution with the DNS answer and status. A mismatch suggests an override, cache or resolver path. NXDOMAIN, a missing type and a resolver timeout each require a different next check. I’d correct a confirmed stale override or restore the intended record through the DNS owner and respect existing cache lifetimes.

**Result I’d verify**

I’d verify resolution and a hostname-based request from the affected client and a separate resolver context.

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

[Questions ↑](#questions)

## N403

**SSH to an EC2 VM times out. How would you avoid locking everyone out?**

P0 · Original scenario · [N22](https://man7.org/linux/man-pages/man1/ssh.1.html) · [N37](https://man7.org/linux/man-pages/man5/ssh_config.5.html) · [N2](https://man7.org/linux/man-pages/man8/ip-route.8.html) · [N19](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [N20](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html) · [E4](../research/INTERVIEW-EXPERIENCES.md#e4)

**Situation and task**

I’d keep any existing session open, confirm the instance state and approved access path, and distinguish timeout from authentication failure or a host-key warning.

**What I’d do**

If the TCP connection never establishes I’d check the chosen address, route, subnet ACLs, permitted source, firewall and listener via approved console access. A completed handshake followed by permission denial moves the investigation to identity and account policy. I’d restore the last known-good narrow rule or listener configuration through the management path. I’d independently verify any changed host key.

**Result I’d verify**

I’d open a fresh session through the approved route, verify the host identity and confirm intended source restrictions.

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

[Questions ↑](#questions)

## N404

**TLS breaks on one hostname after certificate rotation. What do you check?**

P0 · Original scenario · [N23](https://docs.openssl.org/3.0/man1/openssl-s_client/) · [N25](https://datatracker.ietf.org/doc/html/rfc9525) · [N34](https://datatracker.ietf.org/doc/html/rfc6066) · [N6](https://datatracker.ietf.org/doc/html/rfc8446)

**Situation and task**

I’d capture the verification error and client time. I’d identify where TLS terminates and whether all listeners received the same certificate.

**What I’d do**

I’d separate a name mismatch from an incomplete chain, expiry or unknown authority. If only one edge fails I’d compare its SNI mapping and chain with a healthy edge using the same trust context. I’d deploy the correct chain and hostname binding to one endpoint. I’d keep verification enabled throughout.

**Result I’d verify**

I’d validate from affected client types, confirm the intended hostname and check handshake errors across all targets.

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

[Questions ↑](#questions)

## N405

**A gateway returns 502 or 504 after a release. Where do you look?**

P0 · Original scenario · [N5](https://datatracker.ietf.org/doc/html/rfc9110) · [N18](https://curl.se/docs/manpage.html) · [X20](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [X40](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)

**Situation and task**

I’d identify the gateway issuing the status, get a request ID and compare old and new targets. My immediate goal is to keep known-good capacity available.

**What I’d do**

A 502 with connection refusal suggests the upstream listener, port or protocol. A 504 after the upstream accepted the request pushes me toward queueing, dependency latency and timeout budgets. I’d compare logs and target-health reasons. For a confirmed bad target mapping I’d shift a small share to the last healthy version and correct the mapping. I’d avoid extending timeouts blindly.

**Result I’d verify**

I’d compare representative requests, upstream latency, queue depth and gateway error rate across versions.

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

[Questions ↑](#questions)

## N406

**Only one client sees 429 while others see 200. Is the service down?**

P1 · Original scenario · [N5](https://datatracker.ietf.org/doc/html/rfc9110) · [N17](https://datatracker.ietf.org/doc/html/rfc6585) · [N18](https://curl.se/docs/manpage.html)

**Situation and task**

I’d identify the rate-limiting layer and the quota key. I’d check whether separate callers share an identity or egress address and whether retries changed recently.

**What I’d do**

I’d use existing request logs and response metadata to examine Retry-After and request rates by approved client dimension. A healthy health path does not prove that the affected endpoint has budget. I’d reduce concurrency and apply capped backoff with jitter for safe retries. For a quota regression I’d restore the reviewed limit with the owner.

**Result I’d verify**

I’d verify useful throughput recovers while retries, throttles and dependency saturation fall.

**Follow-up — When would you back out?**

I’d return to the last stable client configuration if queues grow unsafely and stop retries that amplify load.

**Prevent recurrence**

Budget retries and alert on throttled operations by service class.

**Checks behind the answer**

**P**

```bash
curl -sS --max-time 5 -o /dev/null -w '%{response_code}' https://api.example.test/health
```

[Questions ↑](#questions)

## N407

**A rollout fails with address already in use. Should you stop the existing process?**

P1 · Original scenario · [N1](https://man7.org/linux/man-pages/man8/ss.8.html) · [L3](https://man7.org/linux/man-pages/man1/ps.1.html) · [L12](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html)

**Situation and task**

I’d identify who owns the port and whether the existing process serves live traffic. A duplicate launch and a legitimate shared listener need different responses.

**What I’d do**

I’d compare the listener address and network namespace with the deployment configuration. A wildcard bind can overlap a more specific address. Missing ownership details can mean insufficient privileges. If two supervisors started the same app, I’d disable the duplicate launch through its deployment configuration and retain the healthy owner.

**Result I’d verify**

I’d verify only the intended owner serves the route, traffic succeeds and the next deployment starts cleanly.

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

[Questions ↑](#questions)

---

[Home](../README.md) · [Networking](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Advanced](03-advanced.md) · [Tricky questions →](05-tricky-questions.md)
