# Bash · Hands-on labs

[Home](../README.md) · [Bash](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Quick revision](07-quick-revision.md) · [References →](REFERENCES.md)

## A · Predict three outputs

**P** Run these independently in a clean Bash session with default options. No real data is needed.

```bash
bash -c 'false | true; echo "$?"'
bash -o pipefail -c 'false | true; echo "$?"'
bash -c 'v=""; echo "${v-A}/${v:-B}"'
```

<details><summary>Answer and reasoning</summary>

0, 1, then `/B`. The rightmost stage succeeded. Pipefail exposed the left failure. The value exists but is empty.

</details>

## B · Produce an honest job status

Design a wrapper around two harmless checks, one successful and one unsuccessful. Add a simulated logger failure, then test missing input. Work only in a temporary lab.

**Pass** if your wrapper reports which stage failed, preserves arguments with spaces and rejects partial outputs. An expected no-match must remain distinguishable from an unreadable file.

## C · Count a small log before a huge one

Use this synthetic format with client in column one and HTTP status in column two.

```text
192.0.2.1 503
192.0.2.2 200
192.0.2.1 502
bad
192.0.2.2 429
```

**Pass** if the first client has two server errors, the second has none, and one record is rejected. Explain why client cardinality matters to memory and why a proxy can distort the result.

---

[Home](../README.md) · [Bash](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Quick revision](07-quick-revision.md) · [References →](REFERENCES.md)
