# YAML and JSON · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/build-tools-configuration.md) · [Scenarios](../interview-questions/build-tools-configuration-scenarios-and-tricky.md) · [Safety guide](README.md)

Inspect redacted rendered structures and actual consumer types. Local parsing is a read-only probe if the input is safe; server-side validation sends data to the target API and requires authorization. Do not print rendered secrets or disable validation to force a release.

## Find the symptom

- [A feature flag changes after a parser upgrade. What do you check?](#case-yc401)
- [A valid YAML file is rejected by the API because a field is the wrong type. What next?](#case-yc402)
- [A configuration has two identical-looking keys and the wrong value wins. How do you respond?](#case-yc403)
- [A multi-line startup command behaves differently after a YAML edit. What next?](#case-yc404)
- [A manifest validates locally but a different target rejects an unknown field. What do you do?](#case-yc405)
- [The generated config accidentally includes a secret in a pipeline log. What action follows?](#case-yc406)
- [A configuration update unexpectedly replaces an entire list. How do you investigate?](#case-yc407)

## Case YC401

[YC401 · A feature flag changes after a parser upgrade. What do you check?](../interview-questions/build-tools-configuration-scenarios-and-tricky.md#yc401)

**Scope** — Pause rollout and compare the before/after parsed value and type using a redacted fixture.

**R/C · Evidence and commands** — Inspect versions and parse a non-secret fixture with the actual parser.

**Interpret** — If plain yes flips from boolean to string, fix typing; if types match, investigate consumer defaults and overrides.

**Mitigate · C** — Inspect parser versions, resolvers and nested config rendering. Make intended string or boolean explicit and compare all critical rendered fields. Roll out only after the consumer sees the intended value.

**Rollback** — Restore the last compatible parser and config together if additional fields change unexpectedly.

**Verify** — Verify effective runtime values with a controlled test and add scalar edge cases to schema tests.

**Prevent** — Pin parser versions and include representative scalar fixtures.

[1.2.2](https://yaml.org/spec/1.2.2/) · [bool](https://yaml.org/type/bool.html)

## Case YC402

[YC402 · A valid YAML file is rejected by the API because a field is the wrong type. What next?](../interview-questions/build-tools-configuration-scenarios-and-tricky.md#yc402)

**Scope** — Capture the exact field path, expected type, rendered manifest and target API version.

**R/C · Evidence and commands** — Compare parsed type and schema; use authorized server-side dry-run after redacting unnecessary data.

**Interpret** — A string '3' can be valid YAML but fail an integer schema.

**Mitigate · C** — Inspect the final parsed value and schema, not just the template. Fix the value or renderer using correct typing; validate the candidate with the actual consumer before rollout.

**Rollback** — Restore the previous approved manifest or generator if other fields regress.

**Verify** — Strict schema validation passes and the canary uses the expected runtime value.

**Prevent** — Add representative typed fixtures and schema validation to CI.

[1.2.2](https://yaml.org/spec/1.2.2/) · [object](https://json-schema.org/understanding-json-schema/reference/object) · [kubectl_apply](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_apply/)

## Case YC403

[YC403 · A configuration has two identical-looking keys and the wrong value wins. How do you respond?](../interview-questions/build-tools-configuration-scenarios-and-tricky.md#yc403)

**Scope** — Identify the affected setting, impacted service and deployed parsed value.

**R/C · Evidence and commands** — Use strict duplicate checking on raw input and inspect application parse behavior.

**Interpret** — Some parsers silently take the last value; schema validation then sees only a single key.

**Mitigate · C** — Preserve a redacted example. Find duplicate keys after rendering and parse with a strict duplicate-rejecting loader; also inspect normalized keys if the loader interprets scalar keys differently. Correct the generator and validate unique keys.

**Rollback** — Restore known-good unique-key configuration before replacing the parser if needed.

**Verify** — A duplicate-key fixture fails validation, while the corrected file yields the intended value.

**Prevent** — Reject duplicate keys before schema validation and test rendered config.

[1.2.2](https://yaml.org/spec/1.2.2/) · [rfc8259](https://datatracker.ietf.org/doc/html/rfc8259) · [json](https://docs.python.org/3/library/json.html)

## Case YC404

[YC404 · A multi-line startup command behaves differently after a YAML edit. What next?](../interview-questions/build-tools-configuration-scenarios-and-tricky.md#yc404)

**Scope** — Contain the failing deployment and preserve the exact rendered command, excluding secrets.

**R/C · Evidence and commands** — Inspect repr of the parsed command in a redacted fixture; use the consumer's argument model.

**Interpret** — Avoid echoing actual commands containing tokens; line breaks and shell invocation can be separate causes.

**Mitigate · C** — Compare literal and folded styles, indentation, chomping and the parsed string representation. Check whether the consumer invokes a shell or executes arguments directly. Run the corrected harmless command against a disposable fixture before rollout.

**Rollback** — Restore the previous approved command representation.

**Verify** — Expected line boundaries/arguments match and startup health checks pass.

**Prevent** — Test generated command shape and quote behavior in CI.

[1.2.2](https://yaml.org/spec/1.2.2/)

## Case YC405

[YC405 · A manifest validates locally but a different target rejects an unknown field. What do you do?](../interview-questions/build-tools-configuration-scenarios-and-tricky.md#yc405)

**Scope** — Identify affected target, resource kind, API version and installed CRD version.

**R/C · Evidence and commands** — Inspect API version, schema, installed CRD and exact server-side validation response.

**Interpret** — Different cluster API/CRD versions may reject or prune fields differently.

**Mitigate · C** — Compare local schema and live supported API fields with permission. Run strict server dry-run for the intended target; inspect defaulting or admission failures. Update the manifest or version-specific overlay without disabling validation.

**Rollback** — Use the previous manifest compatible with that target or postpone promotion.

**Verify** — Target validates the rendered resource, and a bounded rollout verifies expected health.

**Prevent** — Bind schema and CRD versions to each target and test compatibility.

[kubectl_apply](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_apply/) · [api concepts](https://kubernetes.io/docs/reference/using-api/api-concepts/) · [object](https://json-schema.org/understanding-json-schema/reference/object)

## Case YC406

[YC406 · The generated config accidentally includes a secret in a pipeline log. What action follows?](../interview-questions/build-tools-configuration-scenarios-and-tricky.md#yc406)

**Scope** — Stop further exposure, limit access to the log and identify the secret's scope without repeating it.

**R/C · Evidence and commands** — Review restricted log access and secret references without printing the value.

**Interpret** — Treat a secret as potentially compromised if unauthorized readers could access it.

**Mitigate · C** — Escalate to the authorized incident owner. Rotate or revoke the exposed credential according to risk and authorization, prevent further logging, and inspect access/audit records. Fix rendering and log redaction, then rerun with synthetic values only.

**Rollback** — Restore working secure references after credential rotation; never revert to the exposed secret.

**Verify** — The old credential is invalid, replacement access succeeds and new logs do not disclose the test secret.

**Prevent** — Avoid rendering secret values into ordinary artifacts and enforce secret handling and redaction.

[secrets good practices](https://kubernetes.io/docs/concepts/security/secrets-good-practices/)

## Case YC407

[YC407 · A configuration update unexpectedly replaces an entire list. How do you investigate?](../interview-questions/build-tools-configuration-scenarios-and-tricky.md#yc407)

**Scope** — Stop rollout and compare the old effective configuration with generated candidate at the relevant list path.

**R/C · Evidence and commands** — Inspect three inputs: base, overlay and final parsed structure; check the patch content type.

**Interpret** — For JSON Merge Patch, arrays are replaced as whole values; other patch formats may differ.

**Mitigate · C** — Determine the consumer's patch semantics: generic YAML does not define a deep merge policy. Check whether the patch type replaces arrays or uses application-specific merge keys. Build a minimal synthetic example and produce an explicit verified result that preserves intended items.

**Rollback** — Restore known-good effective list through approved configuration history.

**Verify** — A dry-run or rendered diff shows exactly the intended item change and runtime checks pass.

**Prevent** — Document overlay/patch semantics and test removal as well as addition.

[1.2.2](https://yaml.org/spec/1.2.2/) · [rfc7396](https://datatracker.ietf.org/doc/html/rfc7396)
