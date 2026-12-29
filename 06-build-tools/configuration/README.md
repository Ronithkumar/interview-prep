# YAML and JSON

[Home](../../README.md) · [Answer strategy](../../SPEAKING.md) · [Safety](../../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**How do you choose YAML or JSON?**

I’d use the format the consumer explicitly supports. YAML is convenient for human-edited manifests and JSON is common for API payloads. In both I validate the resulting data types against a schema.

## Intermediate

P1 · Decision follow-up

**Why quote a field that looks numeric?**

An identifier like 0012 must keep its leading zeros. I’d quote it when the consumer expects a string and leave numeric quantities in their declared type.

## Advanced

P2 · Trade-off follow-up

**How would you prevent configuration drift across parsers?**

I’d pin parser versions, reject duplicate keys and compare the normalized structure produced by the actual application, including defaults.

## Scenario

P0 · Original practice incident

**A feature flag changes after a parser upgrade. What do you check?**

I’d compare the parsed types before and after on a redacted fixture. If a plain scalar changes meaning, I’d make its intended type explicit.

**Rollback** — I’d pin the last compatible parser and configuration as a pair if other fields change unexpectedly.

**Result I’d verify** — I’d verify effective runtime values and add scalar edge cases to schema tests.

## Tricky

P1 · Challenge the assumption

**Are yes and no always booleans?**

No. Schema and parser versions matter. I’d use explicit true or false for booleans and quote strings.

## Debugging

**R** — Inspect rendered types, indentation, duplicate fields and the consumer schema. Never publish rendered secrets.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X7](https://yaml.org/spec/1.2.2/) · [X56](https://datatracker.ietf.org/doc/html/rfc8259)

- [YAML Ain’t Markup Language (YAML™) revision 1.2.2](https://yaml.org/spec/1.2.2/)
- [RFC 8259 - The JavaScript Object Notation (JSON) Data Interchange Format](https://datatracker.ietf.org/doc/html/rfc8259)


---

[Builds and artifacts](../../06-build-tools/README.md) · [CI/CD](../../07-cicd/README.md)
