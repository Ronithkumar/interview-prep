# Networking · Production debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/networking-concepts.md) · [Scenarios and tricky](../interview-questions/networking-scenarios-and-tricky.md) · [Debug](../cheatsheets/networking.md) · [Speaking guide](../SPEAKING.md)

[Find a symptom](#symptoms) · [First five minutes](#first-five-minutes) · [Read the evidence](#read-the-evidence) · [Commands](#work-down-the-path) · [Probe safety](#probe-safety)

**Read before use.** Commands use illustrative targets. Check the correct account, client network and authorized scope before a probe. Treat a changed production setting as a separate controlled action. [Incident safety](README.md#risk-labels).

## Symptoms

- [N401 · Localhost works, remote fails](#case-n401)
- [N402 · Hostname fails, IP works](#case-n402)
- [N403 · SSH timeout on EC2](#case-n403)
- [N404 · TLS failure after rotation](#case-n404)
- [N405 · 502 or 504 after release](#case-n405)
- [N406 · 429 for one client](#case-n406)
- [N407 · Port already in use](#case-n407)
- [N408 · Only some scaled instances reach RDS](#case-n408)
- [N409 · Replies blocked at a subnet boundary](#case-n409)
- [N410 · Private subnet loses outbound access](#case-n410)
- [N411 · Bursts exhaust NAT capacity](#case-n411)
- [N412 · S3 access denied after endpoint change](#case-n412)
- [N413 · Private zone hides a public name](#case-n413)
- [N414 · New hostname still fails for some clients](#case-n414)
- [N415 · Large DNS answers fail](#case-n415)
- [N416 · Dual-stack rollout slows a subset](#case-n416)
- [N417 · ALB health checks fail despite local success](#case-n417)
- [N418 · Rollout resets in-flight requests](#case-n418)
- [N419 · First request after idle fails](#case-n419)
- [N420 · WebSocket upgrade rejected](#case-n420)
- [N421 · CDN serves an old or missing asset](#case-n421)
- [N422 · Browser blocks API calls](#case-n422)
- [N423 · Uploads rejected at a fixed size](#case-n423)
- [N424 · gRPC fails behind an HTTP gateway](#case-n424)
- [N425 · Some clients fail mutual TLS](#case-n425)
- [N426 · Pod cannot resolve a Service](#case-n426)
- [N427 · Service DNS works but no requests arrive](#case-n427)
- [N428 · Egress isolation breaks DNS](#case-n428)
- [N429 · Published Docker port does not respond](#case-n429)
- [N430 · VPN connects but a private prefix goes local](#case-n430)
- [N431 · Tunnel up, return route missing](#case-n431)
- [N432 · Tunnel stalls on full-sized packets](#case-n432)
- [N433 · TCP zero window during uploads](#case-n433)
- [N434 · A capture appears to lose replies](#case-n434)
- [N435 · Redirect loop after TLS termination](#case-n435)

## First five minutes

**Capture the incident boundary.** Record UTC, impact, recent change, client network and namespace, resolver, expected host, protocol, port, operation and one redacted request ID. Compare the same safe operation from a healthy control. Change one variable at a time. Preserve a working management path.

**Decide where to start.** A verified HTTP response narrows the problem to the responder or its dependencies. A transport timeout still leaves routing and policy in play. Record both the forward and return paths.

| Observation | Next check |
| --- | --- |
| Name fails in one environment | [Private DNS](#case-n413) or [local resolver](#case-n402) |
| Connect times out | [ACL direction](#case-n409) and [return route](#case-n431) |
| Immediate refusal | [Listener and bind address](#case-n401) |
| Handshake fails | [Certificate and name](#case-n404) or [client identity](#case-n425) |
| Same URL keeps redirecting | [Scheme at the proxy](#case-n435) |
| Browser alone fails | [Preflight and actual request](#case-n422) |
| Response status looks healthy | [RPC status](#case-n424) or [response contract](../interview-questions/bash-scenarios-and-tricky.md#b418) |
| Only large transfers hang | [MTU evidence](#case-n432) and [receiver window](#case-n433) |
| Only new connections fail | [NAT capacity](#case-n411) or [listener queues](../interview-questions/networking-concepts.md#n317) |

### Trace each connection separately

A reverse proxy accepts one connection and opens another. Record the host, observed address, port, protocol and time at both boundaries. A gateway request ID is usually more useful across these hops than a client’s source port.

```mermaid
flowchart TD
  A["Affected client"] --> B{"Expected DNS answer?"}
  B -->|No| C["Check resolver view, type and TTL"]
  B -->|Yes| D{"Transport established?"}
  D -->|No| E["Check listener, route and return policy"]
  D -->|Yes| F{"TLS identity valid?"}
  F -->|No| G["Check name, issuer, chain and time"]
  F -->|Yes| H["Match request ID at the proxy"]
  H --> I{"Backend received request?"}
  I -->|No| J["Check routing rule, backend path and health"]
  I -->|Yes| K["Compare response, deadline and dependencies"]
```

For plain HTTP omit the TLS step. For HTTP/3 check QUIC over UDP on the client-facing hop. An HTTP/2 or HTTP/1.1 backend can still be correct.

## Probe safety

- **R** reads approved state. Logs, headers, private addresses, identities and resource IDs can be sensitive. Minimize output and redact it before sharing.
- **P** sends a bounded diagnostic or executes an inspection command in a named environment. Use only a known authorized destination, safe operation and test identity. Never repeat a customer write or an authentication failure as a probe.
- **C** changes service behavior. Confirm the owner, approval, previous configuration, canary, abort threshold and recovery path first. **X** means potentially irreversible. Stop and use a reviewed recovery process. [Full incident procedure](README.md#risk-labels).
- Addresses, hostnames, PID, interface names and cloud identifiers are examples. Substitute verified values. Use the approved cloud account, region and cluster context. Set `verified_target_group_arn` to a confirmed target group before the read-only lookup. Do not guess an ID or switch a production context to make a command work.
- Read the sample evidence as an illustration assembled from several observations. It is not a promised command response. Compare the actual application route, identity and namespace. Preserve the mandatory proxy, DNS and trust path. Never disable certificate checks.
- Use short deadlines. Exit codes belong to individual tools. If filtering output through a pipeline, inspect the producer’s status as well as the last filter. Avoid full header dumps, private key material and unfiltered packet payloads in shared logs.

## Read the evidence

- **DNS** · `NOERROR` with no requested data differs from `NXDOMAIN` for a missing name, `SERVFAIL` for a processing failure and a timeout with no answer. `TC` means truncated. Compare the same name, resolver, record type and view. A trailing dot forces an absolute name in ordinary DNS tools.
- **Route** · `ip rule show` displays rule order. `ip route get` reports a local decision. Its selected source address may be the key difference between a laptop and the affected service. Neither command reads an AWS subnet route table.
- **Sockets** · `ss -tin` requests TCP details and numeric output. For a listening TCP socket compare current queue and backlog. For an established connection look for data waiting to be consumed or acknowledged. Use a time series.
- **curl** · `-q` first skips the default curl config file. Use it only when the invocation preserves required policy. `-4` and `-6` choose address families. `-I` sends HEAD. `-D -` sends response headers to stdout. `--resolve` supplies a host and port mapping for the test while retaining URL identity. A proxy may still resolve or connect on the client’s behalf.
- **TLS** · `-servername` sets SNI, `-verify_hostname` checks identity, `-verify_return_error` stops on verification failure and `-alpn` offers protocols. `openssl x509 -noout` can display public certificate metadata without the encoded certificate. Confirm which trust store the affected application uses.
- **Traces** · In the offline example `-r` reads an existing approved file, `-nn` keeps addresses and ports numeric, `-tttt` includes a date and time, and `-c` bounds matching packets. An absent packet can also mean a filter mismatch, offload or capture loss. Do not share raw captures.
- **AWS** · Check the effective route table, security group and ordered subnet ACL on the actual interfaces. For managed gateways, record both tuples and the direction. Flow Logs aggregate observations. Reachability Analyzer models configuration. Neither supplies an application response.
- **Kubernetes** · `-n` chooses the namespace, `-l` selects labels and `-o jsonpath` restricts fields. A diagnostic Pod can differ from the affected Pod in labels, DNS policy, identity and network policy. Prefer approved existing telemetry when diagnostic tools are missing.

### Curl result pairs

For a fresh controlled HTTPS request, interpret these as examples. A tool code can have more than one cause.

| Exit / HTTP | What to check |
| --- | --- |
| 0 / 503 | HTTP completed. Identify the responder and check availability. |
| 22 / 503 | HTTP error treated as failure under `--fail`. |
| 6 / 000 | Host resolution failed. Check the effective resolver. |
| 7 / 000 | Connection failed. Compare address, port and listener. |
| 28 / 000 | Deadline elapsed before an HTTP status was available. |
| 47 / 302 | Redirect limit reached in this example. Inspect sanitized destinations. |
| 60 / 000 | Peer verification failed. Inspect identity, clock and trust. |

`000` represents no HTTP status received in these examples. A transfer can also time out after headers arrive. Inspect the exit code immediately and correlate the phase. [curl manual](https://curl.se/docs/manpage.html) · [OpenSSL](https://docs.openssl.org/3.0/man1/openssl-s_client/) · [Socket inspection](https://man7.org/linux/man-pages/man8/ss.8.html) · [DNS tools](https://bind9.readthedocs.io/en/latest/manpages.html).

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

**Localhost works, remote fails** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n401)

I’d confirm the caller, port, protocol, intended exposure and whether a proxy is supposed to be the only listener. I’d avoid opening access before locating the boundary.

**R · Inspect first** — Compare the failing client’s destination with the intended listener and network namespace.

**R · Inspect**

```bash
ss -lntp 'sport = :8080'
ip route get 192.0.2.10
```

**P · Approved probe**

```bash
curl -sS --connect-timeout 2 --max-time 5 -o /dev/null -w '%{response_code}' http://127.0.0.1:8080/health
```

**Example evidence** — The service listens on 127.0.0.1:8080. A local check returns 200. The design expects a separate proxy to accept user traffic.

**Interpret** — A loopback-only listener explains direct remote failure if direct access is intended. If the correct address is listening, I’d check the client route, security policy and return path. An immediate refusal and a timeout point to different hypotheses.

**Mitigate · C** — I’d restore the approved listener or proxy mapping on one target, keeping access limited to intended callers.

**Rollback** — I’d restore the previous configuration if unexpected clients gain access or the canary fails health checks.

**Verify** — I’d verify the intended caller succeeds and a prohibited path remains blocked using approved policy checks.

**Prevent** — Test from the consumer network as well as inside the service.

[ss(8)](https://man7.org/linux/man-pages/man8/ss.8.html) · [ip-route(8)](https://man7.org/linux/man-pages/man8/ip-route.8.html) · [curl](https://curl.se/docs/manpage.html) · [network_namespaces(7)](https://man7.org/linux/man-pages/man7/network_namespaces.7.html)

[Symptoms ↑](#symptoms)

## Case N402

**Hostname fails, IP works** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n402)

I’d ask which clients fail and whether the original IP test preserved TLS and HTTP hostname routing. The goal is to test one variable at a time.

**R · Inspect first** — Identify the resolver, search path, address family and whether the client has cached an old address.

**P · Approved probe**

```bash
getent ahosts api.example.test
dig +time=2 +tries=1 api.example.test A
dig +time=2 +tries=1 api.example.test AAAA
```

**Example evidence** — The OS resolver returns 192.0.2.9. The configured DNS server gives 192.0.2.10 for the same absolute name.

**Interpret** — I’d compare application resolution with the DNS answer and status. A mismatch suggests an override, cache or resolver path. NXDOMAIN, a missing type and a resolver timeout each require a different next check.

**Mitigate · C** — I’d correct a confirmed stale override or restore the intended record through the DNS owner and respect existing cache lifetimes.

**Rollback** — I’d restore the prior record set if more clients fail and keep the previous endpoint healthy through cache expiry.

**Verify** — I’d verify resolution and a hostname-based request from the affected client and a separate resolver context.

**Prevent** — Test private and public views separately and plan TTL changes ahead of migrations.

[getent(1)](https://man7.org/linux/man-pages/man1/getent.1.html) · [BIND dig](https://bind9.readthedocs.io/en/latest/manpages.html) · [nsswitch.conf(5)](https://man7.org/linux/man-pages/man5/nsswitch.conf.5.html) · [RFC 2308](https://datatracker.ietf.org/doc/html/rfc2308) · [curl](https://curl.se/docs/manpage.html)

[Symptoms ↑](#symptoms)

## Case N403

**SSH timeout on EC2** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n403)

I’d keep any existing session open, confirm the instance state and approved access path, and distinguish timeout from authentication failure or a host-key warning.

**R · Inspect first** — Keep recovery access open and identify the approved management source and expected host key. The SSH probe invokes a remote command and requires explicit operational permission.

**R · Inspect**

```bash
ip route get 192.0.2.10
```

**P · Approved probe**

```bash
ssh -v -o BatchMode=yes -o ConnectTimeout=5 -o StrictHostKeyChecking=yes ops@host.example.test true
```

**Example evidence** — The TCP connect times out before a server banner. Another authorized management path remains available.

**Interpret** — If the TCP connection never establishes I’d check the chosen address, route, subnet ACLs, permitted source, firewall and listener via approved console access. A completed handshake followed by permission denial moves the investigation to identity and account policy.

**Mitigate · C** — I’d restore the last known-good narrow rule or listener configuration through the management path. I’d independently verify any changed host key.

**Rollback** — I’d revert the change from the preserved management session if a second connection fails or access broadens.

**Verify** — I’d open a fresh session through the approved route, verify the host identity and confirm intended source restrictions.

**Prevent** — Keep a tested recovery path and validate access changes before retiring the previous route.

[ssh(1)](https://man7.org/linux/man-pages/man1/ssh.1.html) · [ssh_config(5)](https://man7.org/linux/man-pages/man5/ssh_config.5.html) · [ip-route(8)](https://man7.org/linux/man-pages/man8/ip-route.8.html) · [AWS network ACLs](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [AWS security groups](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html) · [E4](../research/INTERVIEW-EXPERIENCES.md#e4)

[Symptoms ↑](#symptoms)

## Case N404

**TLS failure after rotation** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n404)

I’d capture the verification error and client time. I’d identify where TLS terminates and whether all listeners received the same certificate.

**R · Inspect first** — Compare the served identity, trust chain and deployment timestamp at each termination point.

**R · Inspect**

```bash
date -u
```

**P · Approved probe**

```bash
timeout 8 openssl s_client -connect api.example.test:443 -servername api.example.test -verify_hostname api.example.test -verify_return_error -brief </dev/null
```

**Example evidence** — One listener presents an older certificate for a different hostname. Other listeners present the expected SAN and chain.

**Interpret** — I’d separate a name mismatch from an incomplete chain, expiry or unknown authority. If only one edge fails I’d compare its SNI mapping and chain with a healthy edge using the same trust context.

**Mitigate · C** — I’d deploy the correct chain and hostname binding to one endpoint. I’d keep verification enabled throughout.

**Rollback** — I’d restore the previous certificate only if it remains valid and uncompromised. Otherwise I’d use a fresh valid replacement.

**Verify** — I’d validate from affected client types, confirm the intended hostname and check handshake errors across all targets.

**Prevent** — Monitor served certificates, chain validity and expiry from outside the termination layer.

[OpenSSL s_client](https://docs.openssl.org/3.0/man1/openssl-s_client/) · [RFC 9525](https://datatracker.ietf.org/doc/html/rfc9525) · [RFC 6066](https://datatracker.ietf.org/doc/html/rfc6066) · [RFC 9846 (TLS 1.3)](https://datatracker.ietf.org/doc/html/rfc9846)

[Symptoms ↑](#symptoms)

## Case N405

**502 or 504 after release** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n405)

I’d identify the gateway issuing the status, get a request ID and compare old and new targets. My immediate goal is to keep known-good capacity available.

**R · Inspect first** — Identify the responder using its logs. Compare request IDs, target selection and upstream timings on the previous and current releases.

**R · Inspect**

```bash
ss -lntp
journalctl -u nginx --since '10 min ago' -n 50 --no-pager
```

**P · Approved probe**

```bash
curl -sS --max-time 5 -o /dev/null -w '%{response_code} %{time_starttransfer}' https://api.example.test/health
```

**Example evidence** — One target refuses the upstream connection immediately. A different target accepts it but never responds before the gateway deadline.

**Interpret** — A 502 with connection refusal suggests the upstream listener, port or protocol. A 504 after the upstream accepted the request pushes me toward queueing, dependency latency and timeout budgets. I’d compare logs and target-health reasons.

**Mitigate · C** — For a confirmed bad target mapping I’d shift a small share to the last healthy version and correct the mapping. I’d avoid extending timeouts blindly.

**Rollback** — I’d stop the shift and restore the preceding routing weights if healthy capacity saturates or errors rise.

**Verify** — I’d compare representative requests, upstream latency, queue depth and gateway error rate across versions.

**Prevent** — Make readiness checks cover the actual protocol and add deployment gates for errors and latency.

[RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [curl](https://curl.se/docs/manpage.html) · [ALB health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [NGINX proxy](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) · [ALB troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html) · [ALB access logs](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-access-logs.html)

[Symptoms ↑](#symptoms)

## Case N406

**429 for one client** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n406)

I’d identify the rate-limiting layer and the quota key. I’d check whether separate callers share an identity or egress address and whether retries changed recently.

**R · Inspect first** — Check existing quota decisions and the actual route’s response metadata. Do not generate extra requests against a throttled operation.

**P · Approved probe**

```bash
curl -sS --max-time 5 -o /dev/null -w '%{response_code}' https://api.example.test/health
```

**Example evidence** — Several tenants now share one egress address. Throttling began when an IP-based rule replaced per-account limits.

**Interpret** — I’d use existing request logs and response metadata to examine Retry-After and request rates by approved client dimension. A healthy health path does not prove that the affected endpoint has budget.

**Mitigate · C** — I’d reduce concurrency and apply capped backoff with jitter for safe retries. For a quota regression I’d restore the reviewed limit with the owner.

**Rollback** — I’d return to the last stable client configuration if queues grow unsafely and stop retries that amplify load.

**Verify** — I’d verify useful throughput recovers while retries, throttles and dependency saturation fall.

**Prevent** — Budget retries and alert on throttled operations by service class.

[RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [RFC 6585](https://datatracker.ietf.org/doc/html/rfc6585) · [curl](https://curl.se/docs/manpage.html)

[Symptoms ↑](#symptoms)

## Case N407

**Port already in use** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n407)

I’d identify who owns the port and whether the existing process serves live traffic. A duplicate launch and a legitimate shared listener need different responses.

**R · Inspect first** — Compare the intended bind tuple and process identity to the rollout plan before changing either supervisor.

**R · Inspect**

```bash
ss -lntp 'sport = :8080'
ps -p 1234 -o pid,ppid,etime,comm
systemctl status api.service --no-pager
```

**Example evidence** — The old process still serves requests on a wildcard socket at port 8080. The new process requests that port on one specific host address.

**Interpret** — I’d compare the listener address and network namespace with the deployment configuration. A wildcard bind can overlap a more specific address. Missing ownership details can mean insufficient privileges.

**Mitigate · C** — If two supervisors started the same app, I’d disable the duplicate launch through its deployment configuration and retain the healthy owner.

**Rollback** — I’d restore the prior supervisor configuration if readiness drops, taking care to avoid another double start.

**Verify** — I’d verify only the intended owner serves the route, traffic succeeds and the next deployment starts cleanly.

**Prevent** — Document port ownership and reserve distinct ports for overlapping releases.

[ss(8)](https://man7.org/linux/man-pages/man8/ss.8.html) · [ps(1)](https://man7.org/linux/man-pages/man1/ps.1.html) · [systemctl](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html)

[Symptoms ↑](#symptoms)

## Case N408

**Only some scaled instances reach RDS** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n408)

I’d pause scale-out changes and group successful and failed workers by subnet, security group and resolved database address. My goal is to preserve healthy capacity while locating the boundary.

**R · Inspect first** — Compare each subnet’s effective route table with the database subnet’s return routes. Align records with a known failed connection.

**P · Approved probe**

```bash
getent ahosts db.example.test
```

**R · Inspect**

```bash
ip route get 10.42.8.19
aws ec2 describe-route-tables --route-table-ids rtb-0123456789abcdef0 --query 'RouteTables[].Routes' --no-cli-pager
```

**Example evidence** — Workers in 10.8.1.0/24 succeed. Workers in 10.8.2.0/24 resolve the same address but time out. The remote table has only a return route for 10.8.1.0/24.

**Interpret** — The missing return prefix explains the cohort split if no other matching route exists. I’d still compare ACLs and effective source rules. A database authentication error would point beyond TCP.

**Mitigate · C** — I’d keep healthy workers serving and restore the reviewed return route for the intended subnet through the peering connection, then test one worker.

**Rollback** — If other routes change or peers lose connectivity I’d restore the saved route table and keep the failing cohort out of rotation.

**Verify** — I’d verify an approved read-only database operation from both subnets and check timeout rates during the next scale event.

**Prevent** — Test every allowed worker subnet in the deployment gate.

[Peering routes](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-routing.html) · [Security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html) · [NACL examples](https://docs.aws.amazon.com/vpc/latest/userguide/custom-network-acl.html) · [RDS connectivity](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_VPC.Scenarios.html) · [Flow record fields](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html) · [E37](../research/INTERVIEW-EXPERIENCES.md#e37) · [AWS CLI route tables](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-route-tables.html)

[Symptoms ↑](#symptoms)

## Case N409

**Replies blocked at a subnet boundary** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n409)

I’d identify the original client address and source port, the server port and any translation between the subnets. I want the exact rule decision on the reply.

**R · Inspect first** — Read the ordered inbound and outbound ACL rules, including earlier denies. Compare security group changes separately.

**R · Inspect**

```bash
ss -nt state syn-sent
```

**Example evidence** — Client 10.1.1.4 port 49160 sends to 10.1.2.8 port 443. Service egress allows destination 443 only. A matching reply record shows REJECT.

**Interpret** — The reply is addressed to client port 49160. I’d compare that port with the client’s real ephemeral range and confirm where policy rejected it. A missing server reply would require a different investigation.

**Mitigate · C** — Restore the approved return rule for the affected client networks and their actual port range. Confirm both subnet boundaries.

**Rollback** — If the change permits unintended sources or leaves failures unchanged, restore the saved association or rules and keep the canary isolated.

**Verify** — I’d check several normal new client connections using different local ports and confirm the intended policy remains narrow.

**Prevent** — Document both directions and test ACL order whenever the client platform changes.

[AWS network ACLs](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [AWS security groups](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html) · [NACL examples](https://docs.aws.amazon.com/vpc/latest/userguide/custom-network-acl.html) · [Flow record fields](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html) · [RFC 6056](https://datatracker.ietf.org/doc/html/rfc6056)

[Symptoms ↑](#symptoms)

## Case N410

**Private subnet loses outbound access** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n410)

I’d confirm whether a controlled proxy, NAT gateway or private service endpoint should handle this destination, then compare one working subnet with one failing subnet.

**R · Inspect first** — Check the actual subnet association, NAT state, public gateway path and security policy. A VM’s default route only describes the guest’s first hop.

**P · Approved probe**

```bash
getent ahosts updates.example.test
```

**R · Inspect**

```bash
ip route get 192.0.2.40
aws ec2 describe-route-tables --route-table-ids rtb-0123456789abcdef0 --query 'RouteTables[].Routes' --no-cli-pager
```

**Example evidence** — The approved resolver returns the expected IPv4 address. The affected subnet’s associated table has only the local route. A healthy subnet also sends 0.0.0.0/0 to the approved NAT.

**Interpret** — An absent matching egress route explains loss of internet access while local traffic works. If both tables match I’d inspect NAT health and the public side’s path to the internet gateway.

**Mitigate · C** — I’d restore the reviewed egress association for a canary subnet or move one worker to a known-good pool. I’d preserve the private addressing model.

**Rollback** — If any destination bypasses required inspection, restore the previous association and suspend external fetches.

**Verify** — I’d verify a permitted package metadata fetch with normal certificate checks, intended egress identity and healthy internal service traffic.

**Prevent** — Check route-table associations by subnet and keep an independent canary for external dependencies.

[NAT gateways](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html) · [Internet gateways](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html) · [Subnet associations](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html) · [Private workload design](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-example-private-subnets-nat.html) · [NAT diagnosis](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-troubleshooting.html) · [AWS CLI route tables](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-route-tables.html)

[Symptoms ↑](#symptoms)

## Case N411

**Bursts exhaust NAT capacity** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n411)

I’d separate new connection failures from request failures on established connections. I’d compare the vendor endpoint, NAT path, destination tuple and connection reuse across workers.

**R · Inspect first** — Check ErrorPortAllocation, ActiveConnectionCount and attempts around the same interval. Confirm whether the gateway is shared by other jobs.

**R · Inspect**

```bash
ss -s
ss -tan state time-wait | head -n 12
```

**Example evidence** — One destination receives a burst of short sessions. ErrorPortAllocation rises from zero while CPU and the vendor’s accepted request latency stay normal.

**Interpret** — The metric indicates failed NAT source-port allocation. Destination concentration and connection churn make it plausible for this workload. I’d still correlate instance-level errors and concurrent jobs before assigning responsibility.

**Mitigate · C** — I’d reduce connection creation and enable tested connection reuse on one worker group. If necessary, plan supported NAT capacity changes with the egress owner.

**Rollback** — If the pool produces stale-session errors or queues grow beyond budget, restore its prior settings and limit intake while adding capacity.

**Verify** — I’d compare new connection success, allocation errors, logical throughput and backlog at comparable demand.

**Prevent** — Measure connection churn by downstream destination and load-test egress before traffic spikes.

[NAT capacity](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html) · [NAT metrics](https://docs.aws.amazon.com/vpc/latest/userguide/metrics-dimensions-nat-gateway.html) · [NAT diagnosis](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-troubleshooting.html) · [ss(8)](https://man7.org/linux/man-pages/man8/ss.8.html)

[Symptoms ↑](#symptoms)

## Case N412

**S3 access denied after endpoint change** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n412)

I’d identify the caller, bucket, operation and exact service response. I’d compare pre-change and post-change request context without copying credentials or object content.

**R · Inspect first** — Check the endpoint’s associated route tables and service prefix list. Review endpoint, identity and bucket policies for the actual principal and resource.

**R · Inspect**

```bash
aws ec2 describe-vpc-endpoints --vpc-endpoint-ids vpce-0123456789abcdef0 --query 'VpcEndpoints[].{State:State,Tables:RouteTableIds}' --no-cli-pager
```

**Example evidence** — The request has an S3 request ID. The endpoint policy allows the artifact bucket but excludes the release prefix that just failed.

**Interpret** — A real S3 response supports working transport. I’d check the exact action and object ARN, including explicit denies and bucket conditions. A 403 alone cannot identify the rejecting policy.

**Mitigate · C** — For an approved prefix omitted by mistake I’d restore its narrowly scoped permission on the endpoint and keep existing bucket protections.

**Rollback** — If access expands unexpectedly I’d roll back the policy and keep publication paused pending an access review.

**Verify** — I’d verify a known authorized object can be read and use policy review to confirm unrelated prefixes remain restricted.

**Prevent** — Test all required object prefixes and list operations separately before changing endpoint policy.

[Gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html) · [Endpoint policies](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-access.html) · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [AWS CLI endpoint details](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-vpc-endpoints.html)

[Symptoms ↑](#symptoms)

## Case N413

**Private zone hides a public name** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n413)

I’d establish which private namespace and resolver rule should answer. I’d avoid sending an internal hostname to an unrelated public resolver.

**R · Inspect first** — Compare private zone associations and forwarding rules with the expected public record using approved internal and external observations.

**P · Approved probe**

```bash
dig +time=2 +tries=1 api.example.test. A
```

**Example evidence** — The public zone has api. A private zone for example.test is associated with this VPC and lacks the owner name. The VPC answer is NXDOMAIN.

**Interpret** — A matching private zone can prevent fallback to the public zone. I’d check whether a more specific private zone or a resolver forwarding rule takes precedence before editing records.

**Mitigate · C** — I’d restore the intended private record or the approved forwarding design, preserving separation of private services.

**Rollback** — If unrelated names resolve incorrectly, restore the prior zone configuration and keep old endpoints available during cache expiry.

**Verify** — I’d verify the expected answers and the actual HTTPS operation from each affected resolver context.

**Prevent** — Inventory overlaps between private and public namespaces and test critical names during association changes.

[Private zone selection](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zone-private-considerations.html) · [Zone associations](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zone-private-associate-vpcs.html) · [Route 53 Resolver](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver.html) · [BIND dig](https://bind9.readthedocs.io/en/latest/manpages.html) · [E38](../research/INTERVIEW-EXPERIENCES.md#e38)

[Symptoms ↑](#symptoms)

## Case N414

**New hostname still fails for some clients** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n414)

I’d compare the time of the first failed lookup with publication and query the same name, type and resolver view. I’d keep the previous service available.

**R · Inspect first** — Record the response status, authority SOA and remaining TTL. Check for a local application cache too.

**P · Approved probe**

```bash
dig +time=2 +tries=1 new.example.test. A +noall +comments +answer +authority
```

**Example evidence** — The intended authoritative view has an A record. One recursive resolver still returns NXDOMAIN with a decreasing SOA TTL. Another resolver has the new address.

**Interpret** — This is consistent with a negative cached entry. I’d rule out split views and inconsistent authoritative servers first. A new positive record’s TTL does not remove an existing negative answer.

**Mitigate · C** — I’d keep the working name active and defer the client switch through the observed window, using approved targeted invalidation only where we control the resolver.

**Rollback** — If the authoritative view is inconsistent I’d pause rollout and restore the last validated record set before expecting cache recovery.

**Verify** — I’d verify the same resolver, affected application and a fresh client converge on the intended endpoint.

**Prevent** — Pre-publish destination names and consider negative caching before releasing clients.

[RFC 2308](https://datatracker.ietf.org/doc/html/rfc2308) · [RFC 1035](https://datatracker.ietf.org/doc/html/rfc1035) · [BIND dig](https://bind9.readthedocs.io/en/latest/manpages.html)

[Symptoms ↑](#symptoms)

## Case N415

**Large DNS answers fail** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n415)

I’d hold the query name, type and resolver constant and identify whether this is a timeout, a truncated reply or an explicit DNS error.

**R · Inspect first** — Use the same approved resolver. The first probe disables automatic TCP retry so the UDP truncation flag remains visible.

**P · Approved probe**

```bash
dig +time=2 +tries=1 +ignore records.example.test. TXT
dig +time=2 +tries=1 +tcp records.example.test. TXT
```

**Example evidence** — The UDP response sets TC. TCP to the same resolver times out. Small UDP responses are unaffected.

**Interpret** — I’d investigate the required TCP 53 path and resolver listener. A large UDP timeout without a TC response could instead indicate loss or fragmentation. The record type alone doesn’t determine transport.

**Mitigate · C** — Restore approved TCP access between the client and its designated resolver when the policy diff confirms a regression.

**Rollback** — If the change admits unintended callers or the test still fails, restore the previous policy and escalate with the paired query evidence.

**Verify** — I’d verify small and large responses through the normal client resolver, including a successful fallback.

**Prevent** — Test both DNS transports and realistic response sizes in firewall validation.

[RFC 7766](https://datatracker.ietf.org/doc/html/rfc7766) · [RFC 6891](https://datatracker.ietf.org/doc/html/rfc6891) · [BIND dig](https://bind9.readthedocs.io/en/latest/manpages.html)

[Symptoms ↑](#symptoms)

## Case N416

**Dual-stack rollout slows a subset** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n416)

I’d segment clients by network and chosen address family and compare the same safe hostname-based request without changing certificate checks.

**R · Inspect first** — Record selected remote IP, family, connect milestone and exit status for each permitted family. Check any mandatory proxy separately.

**P · Approved probe**

```bash
curl -q -4 -sS --connect-timeout 2 --max-time 5 -o /dev/null -w '%{remote_ip} %{time_connect} %{response_code}\n' https://api.example.test/health
curl -q -6 -sS --connect-timeout 2 --max-time 5 -o /dev/null -w '%{remote_ip} %{time_connect} %{response_code}\n' https://api.example.test/health
```

**Example evidence** — IPv4 succeeds. A client with a validated IPv6 route gets a TCP timeout to the new IPv6 address. Native IPv6 requests to a healthy peer work.

**Interpret** — I’d check the AAAA target, IPv6 listener, firewall and path back. A client with no local IPv6 route would be a weak control. Mixed-family success can conceal fallback delay.

**Mitigate · C** — I’d restore a verified IPv6 target and keep the former endpoint available for cached clients. I’d avoid disabling IPv6 across the fleet.

**Rollback** — If the restored endpoint fails identity or readiness checks, halt traffic expansion and use the last verified dual-stack mapping.

**Verify** — I’d compare IPv6-only, IPv4-only and ordinary dual-stack request times from affected regions.

**Prevent** — Track family-specific availability and actual selected addresses, including fallback latency.

[RFC 3596](https://datatracker.ietf.org/doc/html/rfc3596) · [RFC 8305](https://datatracker.ietf.org/doc/html/rfc8305) · [curl](https://curl.se/docs/manpage.html) · [ip-route(8)](https://man7.org/linux/man-pages/man8/ip-route.8.html)

[Symptoms ↑](#symptoms)

## Case N417

**ALB health checks fail despite local success** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n417)

I’d pause the rollout and keep the last healthy group available. I need the health-check reason, path, host behavior, port, protocol and success matcher.

**R · Inspect first** — Compare the exact check request with the relevant virtual host and target logs. A local test using the public hostname can select another server block.

**R · Inspect**

```bash
ss -lntp 'sport = :8080'
aws elbv2 describe-target-health --target-group-arn "$verified_target_group_arn" --query 'TargetHealthDescriptions[].TargetHealth' --no-cli-pager
```

**P · Approved probe**

```bash
curl -q -sS --max-time 3 -o /dev/null -w '%{response_code}\n' -H 'Host: 10.1.2.8:8080' http://127.0.0.1:8080/ready
```

**Example evidence** — The target reports a response-code mismatch. The public host returns 200 on /ready. The target-IP Host value selects the default virtual host and returns 404.

**Interpret** — An HTTP response proves this particular probe reached a responder. The Host-dependent result points to virtual-host selection. A timeout reason would instead prioritize path, policy and service latency.

**Mitigate · C** — I’d add the intended minimal readiness route to the correct target configuration and test a canary. I’d keep a meaningful matcher.

**Rollback** — If the route exposes unrelated content or hides a real dependency failure, revert the canary and hold the release.

**Verify** — I’d require healthy target state across the expected checks and a representative application request through the ALB.

**Prevent** — Reproduce the checker’s host, port and protocol in staging. Keep previous healthy capacity during rollouts.

[ALB health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) · [ALB targets](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-target-groups.html) · [ALB troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html) · [NGINX server selection](https://nginx.org/en/docs/http/request_processing.html) · [AWS CLI target health](https://docs.aws.amazon.com/cli/latest/reference/elbv2/describe-target-health.html)

[Symptoms ↑](#symptoms)

## Case N418

**Rollout resets in-flight requests** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n418)

I’d map individual failed requests to target IDs, deregistration time, shutdown signal and actual process exit. The immediate goal is preserving in-flight work.

**R · Inspect first** — Compare target draining state with the application’s termination grace period and longest legitimate request duration.

**R · Inspect**

```bash
journalctl -u api.service --since '15 min ago' -n 40 --no-pager
```

**Example evidence** — A request starts five seconds before deregistration. The process exits two seconds into a normal 20-second operation. Failures cluster on those retiring targets.

**Interpret** — If the application closes sockets before outstanding work completes, a longer load-balancer delay alone cannot save those requests. I’d also check gateway idle limits and any client cancellation.

**Mitigate · C** — Pause further replacement, keep validated capacity and sequence removal from service before graceful shutdown with a measured completion budget.

**Rollback** — If the new sequence blocks deployment or exhausts capacity, stop replacement and restore the previous healthy pool without replaying uncertain writes.

**Verify** — I’d run a long, harmless request through a controlled rollout and verify completion, target removal and stable error rates.

**Prevent** — Test long requests and streams during release rehearsals and document each component’s deadline.

[Draining and stickiness](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html) · [ALB troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html) · [ALB access logs](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-access-logs.html)

[Symptoms ↑](#symptoms)

## Case N419

**First request after idle fails** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n419)

I’d compare the failed connection’s age and last byte time with the application pool, load balancer and any translation boundary.

**R · Inspect first** — Check whether the failure occurs on reuse. Compare one fresh connection as a control. A new curl invocation does not reproduce the existing pool.

**R · Inspect**

```bash
ss -tin state established | head -n 20
```

**Example evidence** — The client reuses connections for 120 seconds. The intermediary closes inactive sessions around 60 seconds. A fresh connection succeeds during the same interval.

**Interpret** — The timing supports a stale pooled connection if logs confirm reuse. If fresh connects also fail I’d reconsider DNS, capacity and upstream health.

**Mitigate · C** — I’d canary an idle eviction budget below the observed cutoff, with bounded reuse and safe request handling.

**Rollback** — If connection churn or handshake latency spikes, restore the prior pool policy and coordinate compatible timeout settings.

**Verify** — I’d repeat requests across idle boundaries and check resets, new connections and latency together.

**Prevent** — Document the shortest idle policy on every hop and test the client’s stale connection handling.

[ALB timeouts](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-load-balancer-attributes.html) · [tcp(7)](https://man7.org/linux/man-pages/man7/tcp.7.html) · [RFC 9112](https://datatracker.ietf.org/doc/html/rfc9112) · [NAT diagnosis](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-troubleshooting.html)

[Symptoms ↑](#symptoms)

## Case N420

**WebSocket upgrade rejected** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n420)

I’d confirm the client uses the HTTP/1.1 WebSocket upgrade path and find the component returning 400. I’d compare the matched location with the last good proxy config.

**R · Inspect first** — Review approved request metadata for the requested path, Upgrade handling, selected upstream protocol and response status. Keep cookies and tokens private.

**R · Inspect**

```bash
journalctl -u nginx --since '10 min ago' -n 30 --no-pager
```

**Example evidence** — The client requested an upgrade. The intended upstream receives an ordinary GET without Upgrade. Its direct controlled handshake returns 101.

**Interpret** — Upgrade and Connection are hop-specific. I’d verify the reverse proxy explicitly handles the upgrade on that route. An HTTP 403 from the upstream would also require checking identity and allowed origins.

**Mitigate · C** — Restore the reviewed WebSocket proxy behavior on the specific route and test one gateway with normal origin and authentication checks.

**Rollback** — If ordinary requests change behavior or unauthorized origins succeed, remove the canary configuration and restore the previous route.

**Verify** — I’d verify 101 for the intended HTTP/1.1 client and bidirectional messages beyond the prior idle window.

**Prevent** — Include upgrade, data exchange and idle behavior in gateway release tests.

[RFC 6455](https://datatracker.ietf.org/doc/html/rfc6455) · [NGINX WebSockets](https://nginx.org/en/docs/http/websocket.html) · [NGINX proxy](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)

[Symptoms ↑](#symptoms)

## Case N421

**CDN serves an old or missing asset** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n421)

I’d record the exact HTML revision, asset URL, cache key and client region. I’d keep the previous assets available until I understand which versions are in circulation.

**R · Inspect first** — Compare a documented safe object at the edge with the origin’s recorded version, including Age, Cache-Control, validators and any cached error lifetime.

**P · Approved probe**

```bash
curl -q -sS -I --max-time 5 https://assets.example.test/app.v2.js
```

**Example evidence** — The origin now contains v2. One edge returns 404 with a growing Age. The first client fetched the new HTML before the bundle was available.

**Interpret** — A cached negative HTTP response is plausible. I’d verify the same cache key and response method, and check for a different origin or browser service worker. DNS TTL is a separate control.

**Mitigate · C** — I’d restore the required object, deploy assets before references and request narrow invalidation for a confirmed stale error where appropriate.

**Rollback** — If misses overload the origin, halt further invalidation and serve the last compatible HTML while retaining both asset generations.

**Verify** — I’d verify the HTML and asset pair from multiple edges and an affected client, then monitor errors and origin demand.

**Prevent** — Publish immutable assets before HTML and set deliberate error-cache lifetimes.

[CloudFront cache keys](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/understanding-the-cache-key.html) · [CloudFront expiration](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html) · [CloudFront invalidation](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Invalidation.html) · [Cached errors](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/custom-error-pages-expiration.html) · [RFC 9111](https://datatracker.ietf.org/doc/html/rfc9111) · [curl](https://curl.se/docs/manpage.html)

[Symptoms ↑](#symptoms)

## Case N422

**Browser blocks API calls** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n422)

I’d identify the exact origin, request method, credentials mode and headers. I’d check the browser’s network panel for a preflight and whether the actual request was sent.

**R · Inspect first** — Use sanitized metadata from the affected browser. If approved, compare a single representative OPTIONS response without a token. Review only the relevant allow headers.

**P · Approved probe**

```bash
curl -q -sS --max-time 5 -o /dev/null -D - -X OPTIONS -H 'Origin: https://ui.example.test' -H 'Access-Control-Request-Method: POST' -H 'Access-Control-Request-Headers: content-type' https://api.example.test/orders | grep -iE '^(HTTP/|access-control-allow-|vary:)'
```

**Example evidence** — OPTIONS returns 204 but the allowed origin names the previous frontend. The browser never sends the intended POST.

**Interpret** — A successful OPTIONS status alone is insufficient. I’d verify the allowed origin, method and headers match the browser request. If the actual write was sent, I’d establish its outcome before any retry.

**Mitigate · C** — I’d restore the reviewed origin and response rules for the affected route, with proper cache variation for dynamic origins. I’d keep authentication intact.

**Rollback** — If another origin gains unintended permission I’d revert the rule and restore the last trusted frontend mapping.

**Verify** — I’d verify an authorized browser operation and an approved negative-origin fixture. I’d confirm no duplicate orders were created.

**Prevent** — Test browser behavior as part of frontend domain changes, including preflight and credentialed requests.

[CORS protocol](https://fetch.spec.whatwg.org/) · [Same origin](https://html.spec.whatwg.org/multipage/browsers.html) · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [curl](https://curl.se/docs/manpage.html)

[Symptoms ↑](#symptoms)

## Case N423

**Uploads rejected at a fixed size** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n423)

I’d capture the exact HTTP response, size threshold and gateway request ID before changing any network parameter.

**R · Inspect first** — Compare proxy request limits, application limits and whether the upstream received the request. Use known synthetic files in staging rather than resending customer uploads.

**R · Inspect**

```bash
journalctl -u nginx --since '10 min ago' -n 30 --no-pager
```

**Example evidence** — The gateway records 413 for files over the boundary and the application has no matching request. Uploads below it complete.

**Interpret** — A 413 is an explicit content-size decision. A path MTU issue typically causes transfer stalls or loss and warrants packet-level evidence. I’d check whether encoded payload overhead pushed the request over the configured limit.

**Mitigate · C** — For an approved larger payload I’d align route-specific limits and resource protections or use the supported object-upload workflow.

**Rollback** — If memory, latency or error rates grow unsafely, restore the previous limit and direct users to the supported alternative.

**Verify** — I’d test just below and above the intended limit with synthetic data and confirm clear rejection of oversized requests.

**Prevent** — Publish the accepted wire size and include boundary tests across the full chain.

[RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [RFC 8201](https://datatracker.ietf.org/doc/html/rfc8201) · [RFC 1191](https://datatracker.ietf.org/doc/html/rfc1191) · [ALB access logs](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-access-logs.html)

[Symptoms ↑](#symptoms)

## Case N424

**gRPC fails behind an HTTP gateway** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n424)

I’d measure the specific RPC, its deadline and the client-visible status, then correlate with the gateway and server under one request ID.

**R · Inspect first** — Compare grpc-status, service duration, client deadline and downstream spans. The handshake probe below tests protocol negotiation only.

**P · Approved probe**

```bash
timeout 8 openssl s_client -connect rpc.example.test:443 -servername rpc.example.test -verify_hostname rpc.example.test -verify_return_error -alpn h2 </dev/null | grep 'ALPN protocol'
```

**Example evidence** — The front connection negotiates h2. The response has HTTP 200 and grpc-status 4. The caller’s deadline is 500 ms while one dependency takes 800 ms.

**Interpret** — Code 4 means DEADLINE_EXCEEDED. I’d find which deadline expired and whether the operation committed. Negotiating h2 to the proxy does not establish backend protocol or RPC success.

**Mitigate · C** — I’d contain retries and roll back the confirmed slow dependency change on a canary while preserving caller deadlines.

**Rollback** — If logical success doesn’t recover, stop the rollback and isolate the dependency. Reconcile writes before a replay.

**Verify** — I’d check successful RPCs, deadline errors and retry volume against client latency, including a controlled slow call.

**Prevent** — Alert on RPC outcomes and trace remaining deadlines across service boundaries.

[gRPC status codes](https://grpc.io/docs/guides/status-codes/) · [gRPC deadlines](https://grpc.io/docs/guides/deadlines/) · [gRPC transport](https://github.com/grpc/grpc/blob/master/doc/PROTOCOL-HTTP2.md) · [RFC 7301](https://datatracker.ietf.org/doc/html/rfc7301) · [OpenSSL s_client](https://docs.openssl.org/3.0/man1/openssl-s_client/)

[Symptoms ↑](#symptoms)

## Case N425

**Some clients fail mutual TLS** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n425)

I’d distinguish which side rejects the handshake, identify the actual termination point and compare one failing and one working client certificate’s public metadata.

**R · Inspect first** — Check approved public certificate files only. Verify validity, issuer and the server’s current client trust configuration. Never collect private keys.

**R · Inspect**

```bash
date -u
openssl x509 -in client-public.pem -noout -subject -issuer -dates
```

**Example evidence** — Server logs show an untrusted client issuer. The new partner certificates chain to a different approved issuer. Old clients continue to authenticate.

**Interpret** — The issuer split and server-side alert support a missing client trust configuration. I’d verify that the partner sends required intermediates and that the new chain is intended for this identity.

**Mitigate · C** — After independent trust approval I’d deploy the intended trust bundle to a canary and retain only approved overlap. I’d leave certificate verification enabled.

**Rollback** — If an unintended identity is accepted, restore the last trusted configuration immediately and hold the affected clients out of service.

**Verify** — I’d verify approved old and new identities during overlap plus rejection of a controlled untrusted client. I’d also check application authorization.

**Prevent** — Track both client and server chain rotations and schedule removal of retired trust.

[ALB mTLS](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/mutual-authentication.html) · [RFC 9846 (TLS 1.3)](https://datatracker.ietf.org/doc/html/rfc9846) · [RFC 5280](https://datatracker.ietf.org/doc/html/rfc5280) · [RFC 9525](https://datatracker.ietf.org/doc/html/rfc9525)

[Symptoms ↑](#symptoms)

## Case N426

**Pod cannot resolve a Service** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n426)

I’d verify the Service’s actual namespace and the failing Pod’s DNS policy. I’d determine whether just the short name fails or all service lookups fail.

**R · Inspect first** — Use the intended cluster context and a pre-existing authorized diagnostics Pod. Confirm the Service and inspect the Pod’s resolver search list.

**R · Inspect**

```bash
kubectl -n shop get service payments
```

**P · Approved probe**

```bash
kubectl -n jobs exec diag -- cat /etc/resolv.conf
kubectl -n jobs exec diag -- getent hosts payments.shop
```

**Example evidence** — The Service exists in shop. The bare name fails from jobs, while payments.shop resolves to the expected ClusterIP.

**Interpret** — A short name is normally searched within the caller’s namespace first. A working namespace-qualified lookup suggests a naming issue. If the fully qualified name also fails I’d inspect DNS endpoints, egress policy and resolver configuration.

**Mitigate · C** — I’d change one caller to the namespace-qualified service name and verify the application’s hostname and TLS expectations.

**Rollback** — If the new name selects an unexpected service or fails identity validation, restore the last reviewed application configuration.

**Verify** — I’d test resolution and a safe application request from the real workload’s network context after restart.

**Prevent** — Keep cross-namespace service names explicit and test deployment configuration in each namespace.

[Kubernetes DNS](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/) · [Debug DNS](https://kubernetes.io/docs/tasks/administer-cluster/dns-debugging-resolution/) · [Kubernetes Services](https://kubernetes.io/docs/concepts/services-networking/service/) · [kubectl exec](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_exec/) · [kubectl get](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_get/)

[Symptoms ↑](#symptoms)

## Case N427

**Service DNS works but no requests arrive** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n427)

I’d compare one working release with the new one and check whether the Service actually selects eligible endpoints.

**R · Inspect first** — Read its selector, EndpointSlice addresses and readiness, backend ports and Pod labels in the same namespace. Restrict output to relevant resources.

**R · Inspect**

```bash
kubectl -n shop get svc api -o jsonpath='{.spec.selector} {.spec.ports}'
kubectl -n shop get endpointslices -l kubernetes.io/service-name=api
kubectl -n shop get pods -l app=api -o wide
```

**Example evidence** — The Service selects app=api. The new Pods have app=api-v2. No eligible endpoint appears after reconciliation.

**Interpret** — A selector mismatch fits the missing backends even though DNS is healthy. If endpoints are present I’d compare readiness, targetPort, listener and policy. A selectorless Service may use manually managed endpoints.

**Mitigate · C** — Restore the intended labels in the workload template on one controlled rollout. Avoid broadening the selector to unrelated Pods.

**Rollback** — If unexpected revisions enter the pool, revert the template and retain the prior healthy backend set.

**Verify** — I’d verify the expected Ready endpoints and a successful Service request returning the correct build ID.

**Prevent** — Check rendered selectors and endpoint availability during release validation.

[Kubernetes Services](https://kubernetes.io/docs/concepts/services-networking/service/) · [Debug Services](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/) · [EndpointSlices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/) · [kubectl get](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_get/)

[Symptoms ↑](#symptoms)

## Case N428

**Egress isolation breaks DNS** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n428)

I’d check which Pods the policy selects and whether the first failure is DNS or the later connection. I’d preserve the intended isolation.

**R · Inspect first** — Review policy selectors and allowed ports against the workload’s actual nameserver. A diagnostic Pod must share the relevant policy and DNS context.

**R · Inspect**

```bash
kubectl -n shop get networkpolicy
kubectl -n shop describe networkpolicy restricted-egress
```

**P · Approved probe**

```bash
kubectl -n shop exec diag -- cat /etc/resolv.conf
```

**Example evidence** — The policy permits the API port but no path to the configured DNS resolver. The isolated application reports lookup timeouts. An unaffected control still resolves.

**Interpret** — That evidence suggests DNS egress is missing. I’d confirm enforcement by the network plugin and check whether node-local DNS or address translation affects policy matching.

**Mitigate · C** — Add the approved narrow resolver path for necessary DNS transports, then separately verify destination access. Avoid disabling the namespace policy.

**Rollback** — If unintended destinations become reachable, restore the last reviewed rules and keep the affected workload isolated.

**Verify** — I’d verify ordinary and larger DNS replies, a permitted application request and expected denial of an unrelated controlled destination.

**Prevent** — Include DNS and runtime dependencies in the egress inventory before isolation.

[NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) · [Kubernetes DNS](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/) · [Debug DNS](https://kubernetes.io/docs/tasks/administer-cluster/dns-debugging-resolution/) · [kubectl exec](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_exec/)

[Symptoms ↑](#symptoms)

## Case N429

**Published Docker port does not respond** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n429)

I’d compare the host’s published address and port with the actual application listener in the container’s namespace. I’d confirm whether only local access is intended.

**R · Inspect first** — Use an owned, authorized test container. Avoid dumping its environment. If ss is absent use existing runtime telemetry.

**R · Inspect**

```bash
docker port demo
```

**P · Approved probe**

```bash
docker exec demo ss -lnt
curl -q -sS --max-time 3 -o /dev/null -w '%{response_code}\n' http://127.0.0.1:8080/health
```

**Example evidence** — The mapping is 127.0.0.1:8080 to container 80. Inside the container the only listener is 127.0.0.1:80.

**Interpret** — The application listens only on its own loopback. Forwarded traffic to the container interface cannot reach that listener. A mismatched published port could look similar.

**Mitigate · C** — I’d bind the application to the intended container interface, retaining loopback-only host publication for local access and reviewing other attached networks.

**Rollback** — If exposure expands beyond intended peers, withdraw the canary and restore the old mapping and bind configuration.

**Verify** — I’d verify the host request, the container health check and the intended host exposure boundary.

**Prevent** — Test the published route as well as the in-container readiness probe.

[Docker port publishing](https://docs.docker.com/engine/network/port-publishing/) · [Docker bridge](https://docs.docker.com/engine/network/drivers/bridge/) · [network_namespaces(7)](https://man7.org/linux/man-pages/man7/network_namespaces.7.html) · [ss(8)](https://man7.org/linux/man-pages/man8/ss.8.html) · [docker port](https://docs.docker.com/reference/cli/docker/container/port/)

[Symptoms ↑](#symptoms)

## Case N430

**VPN connects but a private prefix goes local** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n430)

I’d compare the same service name, address and route decision on an affected and unaffected client. I’d keep internal host information within approved channels.

**R · Inspect first** — Inspect the effective source, selected device and matching prefixes without editing the route table.

**R · Inspect**

```bash
ip route get 192.168.1.40
ip rule show
ip route show table main
```

**Example evidence** — The client has 192.168.1.0/24 on its home interface. The corporate tunnel advertises 192.168.0.0/16. The lookup chooses the home interface.

**Interpret** — Within the selected table the more specific local prefix wins. I’d also check policy routing because split-tunnel rules can change the lookup. The VPN being connected is insufficient evidence of the actual path.

**Mitigate · C** — I’d use the approved alternative access path and coordinate a nonoverlapping address plan or reviewed scoped routing solution with the network owner.

**Rollback** — If a proposed route disrupts local or management access, restore the previous profile through the recovery channel.

**Verify** — I’d verify the intended next hop and service identity from both overlapping and nonoverlapping client networks.

**Prevent** — Check common partner, home and cloud address ranges during IP planning.

[RFC 4632](https://datatracker.ietf.org/doc/html/rfc4632) · [Peering constraints](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html) · [ip-route(8)](https://man7.org/linux/man-pages/man8/ip-route.8.html) · [Transit gateway routing](https://docs.aws.amazon.com/vpc/latest/tgw/tgw-route-tables.html) · [ip-rule(8)](https://man7.org/linux/man-pages/man8/ip-rule.8.html)

[Symptoms ↑](#symptoms)

## Case N431

**Tunnel up, return route missing** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n431)

I’d compare a reachable old subnet with the new prefix, including the exact return path. I’d preserve an independent management channel.

**R · Inspect first** — Review the approved BGP advertised, received and selected route views for the new prefix. Check the effective transit gateway table and tunnel byte counters.

**R · Inspect**

```bash
ip route get 10.42.7.8
aws ec2 describe-vpn-connections --vpn-connection-ids vpn-0123456789abcdef0 --query 'VpnConnections[].VgwTelemetry[].{State:Status,Routes:AcceptedRouteCount}' --no-cli-pager
```

**Example evidence** — The new cloud subnet sends a request to the on-premises service, which receives it. The site router lacks a route back to the new cloud source prefix. Existing prefixes work.

**Interpret** — I’d follow the missing prefix through export filters, import policy and installation. I’d also check stateful inspection along the reverse path because one-way evidence alone cannot distinguish routing from filtering.

**Mitigate · C** — I’d restore the approved exact prefix advertisement or propagation on one controlled path, preserving route filters and existing prefixes.

**Rollback** — Withdraw the change if unintended routes appear, routing churn increases or established prefixes regress.

**Verify** — I’d verify both directions from the affected subnet, compare selected routes and schedule a controlled backup-tunnel check.

**Prevent** — Validate prefix inventories and route propagation before each subnet rollout.

[RFC 4271](https://datatracker.ietf.org/doc/html/rfc4271) · [VPN routing](https://docs.aws.amazon.com/vpn/latest/s2svpn/VPNRoutingTypes.html) · [VPN metrics](https://docs.aws.amazon.com/vpn/latest/s2svpn/monitoring-cloudwatch-vpn.html) · [Transit gateway routing](https://docs.aws.amazon.com/vpc/latest/tgw/tgw-route-tables.html) · [E36](../research/INTERVIEW-EXPERIENCES.md#e36) · [AWS CLI VPN state](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-vpn-connections.html)

[Symptoms ↑](#symptoms)

## Case N432

**Tunnel stalls on full-sized packets** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n432)

I’d compare the same client and server with small and large safe fixtures, recording whether there’s an explicit HTTP error or a transport stall.

**R · Inspect first** — Inspect the tunnel’s configured MTU, path changes and approved packet metadata. Probe only the known test endpoint with bounded sizes and duration.

**R · Inspect**

```bash
ip link show dev tun0
```

**P · Approved probe**

```bash
ping -4 -c 2 -W 2 -M do -s 1372 192.0.2.10
```

**Example evidence** — Smaller packets work. Larger TCP ranges are retransmitted without progress. The problem starts after adding tunnel encapsulation. No HTTP 413 is recorded.

**Interpret** — The example has 1372 payload bytes plus 28 bytes for basic IPv4 and ICMP. Failure could still reflect filtered echo traffic. I’d look for missing fragmentation-needed feedback and correlate full transfers.

**Mitigate · C** — I’d restore the validated tunnel MTU or required path feedback policy on one approved path, accounting for encapsulation overhead.

**Rollback** — If throughput falls or other peers regress, return to the recorded tunnel settings and isolate the change.

**Verify** — I’d transfer a known object in each direction, compare size and digest and check retransmissions and latency.

**Prevent** — Include realistic payloads and tunnel overhead in acceptance tests.

[RFC 8201](https://datatracker.ietf.org/doc/html/rfc8201) · [RFC 1191](https://datatracker.ietf.org/doc/html/rfc1191) · [RFC 6691](https://datatracker.ietf.org/doc/html/rfc6691) · [tracepath(8)](https://man7.org/linux/man-pages/man8/tracepath.8.html) · [E31](../research/INTERVIEW-EXPERIENCES.md#e31) · [ping(8)](https://man7.org/linux/man-pages/man8/ping.8.html)

[Symptoms ↑](#symptoms)

## Case N433

**TCP zero window during uploads** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n433)

I’d identify which endpoint advertised zero and whether that endpoint is the application or a buffering proxy. I’d compare receive queues and worker health.

**R · Inspect first** — Use a bounded socket sample in the correct namespace and compare it with the receiver’s thread and queue metrics.

**R · Inspect**

```bash
ss -tin state established | head -n 24
```

**Example evidence** — The receiving service’s Recv-Q grows. Its worker pool is blocked on a storage dependency. A sanitized trace shows the receiver advertising zero.

**Interpret** — The receiver is temporarily unable to accept more data. I’d focus on why the application isn’t draining its buffers. Packet loss may coexist but doesn’t by itself explain the zero advertised window.

**Mitigate · C** — I’d limit intake to the sustainable rate and restore progress on the blocked dependency through its owner. I’d avoid masking a stalled application with larger buffers.

**Rollback** — If backlog or client error rates worsen, restore the previous admission settings and shift to healthy capacity within budget.

**Verify** — I’d verify the window reopens, receive queues drain and full uploads complete without retries.

**Prevent** — Measure application read rate and dependency delays alongside socket queue depth.

[RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293) · [ss(8)](https://man7.org/linux/man-pages/man8/ss.8.html) · [RFC 7323](https://datatracker.ietf.org/doc/html/rfc7323) · [Wireshark TCP analysis](https://www.wireshark.org/docs/wsug_html_chunked/ChAdvTCPAnalysis.html)

[Symptoms ↑](#symptoms)

## Case N434

**A capture appears to lose replies** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n434)

I’d verify both captures represent the same attempt, including clocks, interface, address translation and capture drops. The goal is to narrow the unobserved segment.

**R · Inspect first** — Use only an existing authorized sanitized lab capture. Read a small number of headers offline. Match translated tuples with the gateway’s records.

**R · Inspect**

```bash
tcpdump -nn -tttt -c 12 -r approved-lab.pcap 'tcp port 443 and host 192.0.2.10'
```

**Example evidence** — Client sees SYN at 0, 1 and 3 seconds. Server receives each matching attempt and emits a SYN-ACK. The client capture contains no SYN-ACK.

**Interpret** — This narrows the investigation to the return path or observation gap. I’d compare an approved intermediate flow record and both capture locations before blaming an ACL. A proxy can create a second independent TCP session.

**Mitigate · C** — I’d restore only a confirmed changed return route or narrow policy rule through the network owner. Until then I’d steer the affected test cohort to a verified healthy path.

**Rollback** — If the change alters unrelated traffic or the missing replies persist, revert immediately and preserve both timelines.

**Verify** — I’d verify a completed handshake plus a successful TLS and application request on the original path.

**Prevent** — Retain timestamped topology and translation context with restricted incident evidence.

[tcpdump(8)](https://man7.org/linux/man-pages/man8/tcpdump.8.html) · [pcap-filter(7)](https://man7.org/linux/man-pages/man7/pcap-filter.7.html) · [Wireshark TCP analysis](https://www.wireshark.org/docs/wsug_html_chunked/ChAdvTCPAnalysis.html) · [RFC 9293](https://datatracker.ietf.org/doc/html/rfc9293) · [Debian tcpdump](https://manpages.debian.org/bookworm/tcpdump/tcpdump.8.en.html) · [Debian pcap-filter](https://manpages.debian.org/bookworm/libpcap0.8/pcap-filter.7.en.html)

[Symptoms ↑](#symptoms)

## Case N435

**Redirect loop after TLS termination** · [Interview answer](../interview-questions/networking-scenarios-and-tricky.md#n435)

I’d inspect one response at a time and identify which component generated each Location field. I’d avoid following unknown destinations with credentials.

**R · Inspect first** — Use an approved public fixture without query tokens. Review redacted Location values and the original scheme observed by the application.

**P · Approved probe**

```bash
curl -q -sS --max-time 5 -o /dev/null -D - https://api.example.test/start | grep -iE '^(HTTP/|location:)'
```

**Example evidence** — The browser requests HTTPS and receives a redirect to that same HTTPS URL. The backend sees HTTP from its trusted proxy and has lost the original scheme.

**Interpret** — The application’s HTTPS enforcement may be reacting to the internal hop. I’d also check competing host or trailing-slash rewrites and verify the trusted proxy’s actual scheme header.

**Mitigate · C** — I’d restore controlled forwarding of the original scheme and configure the application to accept it only from trusted proxies. I’d keep external HTTPS enforcement.

**Rollback** — If the canary permits an insecure path or loops persist, revert to the previous proxy and application configuration together.

**Verify** — I’d verify the intended HTTP-to-HTTPS transition once, then a successful HTTPS response with correct host and session behavior.

**Prevent** — Keep canonical redirect logic in one layer and test the complete proxy chain.

[Forwarded headers](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/x-forwarded-headers.html) · [RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110) · [NGINX server selection](https://nginx.org/en/docs/http/request_processing.html) · [NGINX proxy](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) · [curl](https://curl.se/docs/manpage.html)

[Symptoms ↑](#symptoms)

[Home](../README.md) · [Concepts](../interview-questions/networking-concepts.md) · [Scenarios and tricky](../interview-questions/networking-scenarios-and-tricky.md) · [Debug](../cheatsheets/networking.md) · [Speaking guide](../SPEAKING.md)
