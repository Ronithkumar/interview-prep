# Python automation

[Home](../README.md) · [Answer strategy](../SPEAKING.md) · [Safety](../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**When would you move a Bash automation task to Python?**

I’d keep a small shell pipeline simple. When I need structured data validation, API pagination, controlled retries and unit tests, Python makes those decisions easier to isolate. I’d define the script’s inputs and exit behavior first.

## Intermediate

P1 · Decision follow-up

**How do you launch a subprocess safely?**

I’d pass an argument list to subprocess.run with shell disabled, use a trusted executable, validate options and set an appropriate timeout. I’d handle unexpected exits explicitly.

## Advanced

P2 · Trade-off follow-up

**What can go wrong with output capture?**

Large output can exhaust memory and logs may contain secrets. I’d stream bounded output or write to protected storage and keep only sanitized diagnostics.

## Scenario

P0 · Original practice incident

**A helper command hangs in CI. What next?**

I’d check whether it expects interactive input, blocks on output or waits for a dependency. I’d provide explicit input policy, a deadline and handling for partial progress.

**Rollback** — I’d restore the previous helper and suspend retries if work may already have completed.

**Result I’d verify** — I’d test success, nonzero exit, timeout and large-output fixtures, then confirm no duplicate operation or leftover worker.

## Tricky

P1 · Challenge the assumption

**Does shell=False make every argument safe?**

No. The executable can still interpret values as options or dangerous inputs. I’d validate the application’s argument contract.

## Debugging

**R** — Record command identity, elapsed time, return status and bounded sanitized stderr. P Run failure fixtures against a harmless child only.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X42](https://docs.python.org/3/library/subprocess.html) · [B18](https://man7.org/linux/man-pages/man1/timeout.1.html)

- [subprocess — Subprocess management — Python 3.15.3 documentation](https://docs.python.org/3/library/subprocess.html)
- [timeout(1) - Linux manual page](https://man7.org/linux/man-pages/man1/timeout.1.html)


---

[FinOps](../cloud-cost/README.md) · [System design](../25-system-design/README.md)
