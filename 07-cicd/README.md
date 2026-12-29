# CI/CD

[Home](../README.md) · [Answer strategy](../SPEAKING.md) · [Safety](../troubleshooting/README.md#risk-labels)

[Basic](#basic) · [Intermediate](#intermediate) · [Advanced](#advanced) · [Scenario](#scenario) · [Tricky](#tricky) · [Debugging](#debugging)

## Basic

P0 · Opening answer

**How would you design your CI/CD flow?**

I’d run fast checks on the change, build a versioned artifact, run integration tests, then promote that exact artifact through controlled environments. After release I’d check user-facing signals and record which digest is running.

## Intermediate

P1 · Decision follow-up

**How do delivery and deployment differ?**

Continuous delivery keeps a verified change ready for release. Continuous deployment automatically promotes qualifying changes to production. I’d choose the final gate based on risk.

## Advanced

P2 · Trade-off follow-up

**How do you keep concurrent releases safe?**

I’d serialize promotions per environment and verify that an older run cannot overwrite a newer approved version. Database changes need compatibility across both versions.

## Scenario

P0 · Original practice incident

**Staging passed but production failed. Where do you start?**

I’d compare digest, configuration, identities, dependency versions and rollout timing. If one production override is wrong, I’d correct it on a canary.

**Rollback** — I’d restore the last compatible artifact and configuration if the canary increases errors.

**Result I’d verify** — I’d verify the running digest, repeat a critical transaction and add a preflight check for the missed difference.

## Tricky

P1 · Challenge the assumption

**Does a green pipeline prove the deployment works?**

No. It certifies the checks that actually ran. Runtime verification still matters.

## Debugging

**R** — Compare source SHA, artifact digest, environment approval, deployment events and the first failed request.

**C** · Use the [incident decision](#scenario) for mitigation, rollback and verification. State the evidence that would rule out your first hypothesis before changing anything.

## References

Original interview round. Technical reading checked 2026-12-29. Any E links describe reported themes.

[X8](https://www.jenkins.io/doc/book/pipeline/) · [X58](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments) · [E1](../research/INTERVIEW-EXPERIENCES.md#e1)

- [Pipeline](https://www.jenkins.io/doc/book/pipeline/)
- [Deployment environments - GitHub Docs](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments)


---

[YAML and JSON](../06-build-tools/configuration/README.md) · [Jenkins](../08-jenkins/README.md)
