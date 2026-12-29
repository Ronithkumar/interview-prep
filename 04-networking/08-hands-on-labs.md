# Networking · Hands-on labs

[Home](../README.md) · [Networking](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Quick revision](07-quick-revision.md) · [References →](REFERENCES.md)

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

---

[Home](../README.md) · [Networking](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Quick revision](07-quick-revision.md) · [References →](REFERENCES.md)
