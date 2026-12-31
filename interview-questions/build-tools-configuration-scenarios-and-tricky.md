# YAML and JSON · 12 scenario and tricky questions

[Home](../README.md) · [Concepts](build-tools-configuration.md) · [Debug](../cheatsheets/build-tools-configuration.md) · [Speaking guide](../SPEAKING.md)

Practice these hypothetical incidents as first-person reasoning. Do not claim the incidents as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Parser behavior and rendering](#topic-1) · 5 questions · [Scenarios](#yc401) / [Tricky questions](#yc501)
- [2. Target schema and configuration overlays](#topic-2) · 5 questions · [Scenarios](#yc402) / [Tricky questions](#yc503)
- [3. Safe configuration handling](#topic-3) · 2 questions · [Scenarios](#yc406) / [Tricky questions](#yc505)

<a name="topic-1"></a>
## 1. Parser behavior and rendering

**Scenarios**

<a name="yc401"></a>
### 1. A feature flag changes after a parser upgrade. What do you check?

**Situation and task**

Pause rollout and compare the before/after parsed value and type using a redacted fixture.

**Action**

Inspect parser versions, resolvers and nested config rendering. Make intended string or boolean explicit and compare all critical rendered fields. Roll out only after the consumer sees the intended value.

**Result to verify**

Verify effective runtime values with a controlled test and add scalar edge cases to schema tests.

**Rollback boundary**

Restore the last compatible parser and config together if additional fields change unexpectedly.

**Follow-up — Why compare parsed types, not text?**

Identical source strings can be resolved to different types.

**Prevent recurrence**

Pin parser versions and include representative scalar fixtures.

[Commands and interpretation](../cheatsheets/build-tools-configuration.md#case-yc401)

*References:* P0 · Original scenario · [1.2.2](https://yaml.org/spec/1.2.2/) · [bool](https://yaml.org/type/bool.html)

<a name="yc403"></a>
### 2. A configuration has two identical-looking keys and the wrong value wins. How do you respond?

**Situation and task**

Identify the affected setting, impacted service and deployed parsed value.

**Action**

Preserve a redacted example. Find duplicate keys after rendering and parse with a strict duplicate-rejecting loader; also inspect normalized keys if the loader interprets scalar keys differently. Correct the generator and validate unique keys.

**Result to verify**

A duplicate-key fixture fails validation, while the corrected file yields the intended value.

**Rollback boundary**

Restore known-good unique-key configuration before replacing the parser if needed.

**Follow-up — Does a schema validator detect keys already discarded by a parser?**

No; reject duplicates before the structure is collapsed.

**Prevent recurrence**

Reject duplicate keys before schema validation and test rendered config.

[Commands and interpretation](../cheatsheets/build-tools-configuration.md#case-yc403)

*References:* P0 · Original scenario · [1.2.2](https://yaml.org/spec/1.2.2/) · [rfc8259](https://datatracker.ietf.org/doc/html/rfc8259) · [json](https://docs.python.org/3/library/json.html)

<a name="yc404"></a>
### 3. A multi-line startup command behaves differently after a YAML edit. What next?

**Situation and task**

Contain the failing deployment and preserve the exact rendered command, excluding secrets.

**Action**

Compare literal and folded styles, indentation, chomping and the parsed string representation. Check whether the consumer invokes a shell or executes arguments directly. Run the corrected harmless command against a disposable fixture before rollout.

**Result to verify**

Expected line boundaries/arguments match and startup health checks pass.

**Rollback boundary**

Restore the previous approved command representation.

**Follow-up — Can > replace | without effect?**

Not always; folding can change the command.

**Prevent recurrence**

Test generated command shape and quote behavior in CI.

[Commands and interpretation](../cheatsheets/build-tools-configuration.md#case-yc404)

*References:* P0 · Original scenario · [1.2.2](https://yaml.org/spec/1.2.2/)

**Tricky questions**

<a name="yc501"></a>
### 4. Are yes and no always booleans?

**Interview answer**

No. The schema and parser determine how plain scalars resolve. YAML 1.1-oriented implementations commonly treat these words as booleans, whereas the YAML 1.2 core schema treats them as strings. I explicitly use true or false when the consumer expects a boolean, and quotes when it expects a literal word. I test with the actual loader version instead of relying on the specification alone.

**Follow-up — Does safe_load automatically mean YAML 1.2?**

No. Safety of object construction and scalar resolution schema are separate issues.

*References:* P1 · Documentation-based · [1.2.2](https://yaml.org/spec/1.2.2/) · [bool](https://yaml.org/type/bool.html)

<a name="yc502"></a>
### 5. Is JSON valid YAML in every real tool?

**Interview answer**

YAML 1.2 is designed as a superset of JSON, but real tools can implement different versions, schema restrictions or document rules. Some valid JSON values may be rejected by a tool expecting a specific object type, and duplicate member handling differs. I rely on the supported consumer parser and schema rather than a broad compatibility slogan.

**Follow-up — Can you feed a JSON array to a tool expecting a mapping?**

Not just because it is syntactically valid.

*References:* P1 · Documentation-based · [1.2.2](https://yaml.org/spec/1.2.2/) · [rfc8259](https://datatracker.ietf.org/doc/html/rfc8259)

<a name="topic-2"></a>
## 2. Target schema and configuration overlays

**Scenarios**

<a name="yc402"></a>
### 6. A valid YAML file is rejected by the API because a field is the wrong type. What next?

**Situation and task**

Capture the exact field path, expected type, rendered manifest and target API version.

**Action**

Inspect the final parsed value and schema, not just the template. Fix the value or renderer using correct typing; validate the candidate with the actual consumer before rollout.

**Result to verify**

Strict schema validation passes and the canary uses the expected runtime value.

**Rollback boundary**

Restore the previous approved manifest or generator if other fields regress.

**Follow-up — Should I quote a replica count?**

No, if the schema expects an integer.

**Prevent recurrence**

Add representative typed fixtures and schema validation to CI.

[Commands and interpretation](../cheatsheets/build-tools-configuration.md#case-yc402)

*References:* P0 · Original scenario · [1.2.2](https://yaml.org/spec/1.2.2/) · [object](https://json-schema.org/understanding-json-schema/reference/object) · [kubectl_apply](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_apply/)

<a name="yc405"></a>
### 7. A manifest validates locally but a different target rejects an unknown field. What do you do?

**Situation and task**

Identify affected target, resource kind, API version and installed CRD version.

**Action**

Compare local schema and live supported API fields with permission. Run strict server dry-run for the intended target; inspect defaulting or admission failures. Update the manifest or version-specific overlay without disabling validation.

**Result to verify**

Target validates the rendered resource, and a bounded rollout verifies expected health.

**Rollback boundary**

Use the previous manifest compatible with that target or postpone promotion.

**Follow-up — Will disabling validation fix the underlying incompatibility?**

No; it may hide unknown fields or allow unexpected behavior.

**Prevent recurrence**

Bind schema and CRD versions to each target and test compatibility.

[Commands and interpretation](../cheatsheets/build-tools-configuration.md#case-yc405)

*References:* P0 · Original scenario · [kubectl_apply](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_apply/) · [api concepts](https://kubernetes.io/docs/reference/using-api/api-concepts/) · [object](https://json-schema.org/understanding-json-schema/reference/object)

<a name="yc407"></a>
### 8. A configuration update unexpectedly replaces an entire list. How do you investigate?

**Situation and task**

Stop rollout and compare the old effective configuration with generated candidate at the relevant list path.

**Action**

Determine the consumer's patch semantics: generic YAML does not define a deep merge policy. Check whether the patch type replaces arrays or uses application-specific merge keys. Build a minimal synthetic example and produce an explicit verified result that preserves intended items.

**Result to verify**

A dry-run or rendered diff shows exactly the intended item change and runtime checks pass.

**Rollback boundary**

Restore known-good effective list through approved configuration history.

**Follow-up — Does a YAML anchor automatically merge arrays?**

No; an alias references a node and merge rules are separate.

**Prevent recurrence**

Document overlay/patch semantics and test removal as well as addition.

[Commands and interpretation](../cheatsheets/build-tools-configuration.md#case-yc407)

*References:* P0 · Original scenario · [1.2.2](https://yaml.org/spec/1.2.2/) · [rfc7396](https://datatracker.ietf.org/doc/html/rfc7396)

**Tricky questions**

<a name="yc503"></a>
### 9. Does a YAML linter prove Kubernetes accepts a manifest?

**Interview answer**

No. Linting catches formatting or selected syntax problems, but the API checks resource schema, supported versions, field constraints and admission rules. I render the actual object, perform target-aware validation and test runtime behavior. If the API accepts a deployment, containers may still fail due to image pulls, permissions or misconfiguration.

**Follow-up — Can server dry-run verify every runtime failure?**

No; it exercises API admission but does not start workloads.

*References:* P1 · Documentation-based · [kubectl_apply](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_apply/) · [working with objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/)

<a name="yc504"></a>
### 10. Does a JSON schema default automatically populate an absent property?

**Interview answer**

Not necessarily. JSON Schema's default annotation documents a suggested value but standard validation alone does not modify the instance. Some frameworks implement separate default application. I check the actual consumer and explicitly test omitted properties versus null or empty values to avoid relying on tool-specific automatic mutation.

**Follow-up — Does Kubernetes apply defaults?**

Certain API fields are defaulted by Kubernetes; evaluate the actual object and API behavior.

*References:* P1 · Documentation-based · [object](https://json-schema.org/understanding-json-schema/reference/object) · [annotations](https://json-schema.org/understanding-json-schema/reference/annotations)

<a name="topic-3"></a>
## 3. Safe configuration handling

**Scenarios**

<a name="yc406"></a>
### 11. The generated config accidentally includes a secret in a pipeline log. What action follows?

**Situation and task**

Stop further exposure, limit access to the log and identify the secret's scope without repeating it.

**Action**

Escalate to the authorized incident owner. Rotate or revoke the exposed credential according to risk and authorization, prevent further logging, and inspect access/audit records. Fix rendering and log redaction, then rerun with synthetic values only.

**Result to verify**

The old credential is invalid, replacement access succeeds and new logs do not disclose the test secret.

**Rollback boundary**

Restore working secure references after credential rotation; never revert to the exposed secret.

**Follow-up — Can base64 mask the secret safely?**

No; encoding is not encryption or redaction.

**Prevent recurrence**

Avoid rendering secret values into ordinary artifacts and enforce secret handling and redaction.

[Commands and interpretation](../cheatsheets/build-tools-configuration.md#case-yc406)

*References:* P0 · Original scenario · [secrets good practices](https://kubernetes.io/docs/concepts/security/secrets-good-practices/)

**Tricky questions**

<a name="yc505"></a>
### 12. Can Base64 protect a secret stored in YAML?

**Interview answer**

No. Base64 encodes bytes into text, making them easier to transport but trivially reversible. For secrets I use authorized storage, least privilege and encryption controls as appropriate. I keep secret values out of repository files and ordinary build logs. If exposed, I treat the credential as compromised according to scope and rotate it through the approved process.

**Follow-up — Can a Kubernetes Secret be read by a user with get permission?**

Yes; RBAC and storage/encryption configuration determine protection.

*References:* P1 · Documentation-based · [secrets good practices](https://kubernetes.io/docs/concepts/security/secrets-good-practices/)

## Labs

Use a disposable environment with PyYAML and jsonschema installed from an approved source. No external cluster requests are needed.

### Lab 1. Scalar resolution and block style

Run the fixture from the repository root. Compare plain yes and 0012 to quoted values in the installed PyYAML SafeLoader; verify literal versus folded style. These results are specific to the installed implementation, not universal YAML.

```bash
python3 tools/check_config_parsing.py
```

### Lab 2. Strict JSON and YAML duplicate-key policy

The same fixture rejects duplicate YAML keys and JSON properties before building the configuration tree, and rejects JSON NaN. The YAML loader is an intentionally narrow string-keyed teaching policy, not a complete production parser with resource limits or merge-key handling.

### Lab 3. Schema types, unknown keys and defaults

The fixture uses Draft 2020-12 validation on synthetic replica counts. Check an integer, a numeric string, null and an unexpected key. Confirm a default annotation does not insert the omitted value. For Kubernetes-specific behavior, test an authorized disposable cluster separately.

[Home](../README.md) · [Concepts](build-tools-configuration.md) · [Scenarios and tricky](build-tools-configuration-scenarios-and-tricky.md) · [Debug](../cheatsheets/build-tools-configuration.md)
