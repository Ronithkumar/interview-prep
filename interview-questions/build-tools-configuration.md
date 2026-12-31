# YAML and JSON · 20 interview questions

<!-- expanded-subject: build-tools-configuration -->

[Home](../README.md) · [Scenarios and tricky](build-tools-configuration-scenarios-and-tricky.md) · [Debug](../cheatsheets/build-tools-configuration.md) · [Speaking guide](../SPEAKING.md)

Read the data structure first, then check the actual parser and target schema. Explicit typing, safe parsing and rendered-value validation are the foundation for delivery manifests.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](build-tools-configuration-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/build-tools-configuration.md).
- [1. Data types, syntax and structure](#topic-1) · 10 questions · [Basic](#yc101) / [Intermediate](#yc201)
- [2. Parsing and schema validation](#topic-2) · 6 questions · [Intermediate](#yc205) / [Advanced](#yc301)
- [3. Aliases, interoperability and target manifests](#topic-3) · 4 questions · [Intermediate](#yc204) / [Advanced](#yc304)

<a name="topic-1"></a>
## 1. Data types, syntax and structure

**Basic**

<a name="basic"></a>
<a name="yc101"></a>
### 1. How do you choose YAML or JSON?

**Interview answer**

I choose the format the receiving tool explicitly supports. YAML is readable for human-maintained manifests and JSON is widely used for APIs and machine exchange. Both represent structured values, but YAML has extra syntax such as indentation, aliases and implicit type resolution. I validate the parsed structure against the actual consumer schema rather than choosing by appearance or assuming every YAML parser behaves identically.

**Follow-up — Can I rename a YAML file to JSON?**

No; translate the data using supported parsers and verify semantic equivalence.

*References:* P0 · Documentation-based · [1.2.2](https://yaml.org/spec/1.2.2/) · [rfc8259](https://datatracker.ietf.org/doc/html/rfc8259)

<a name="yc102"></a>
### 2. What are scalars, sequences and mappings in YAML?

**Interview answer**

A scalar represents one value, a sequence is an ordered collection and a mapping associates unique keys with values. For a deployment manifest, replica count is a scalar, containers form a sequence and metadata is a mapping. Indentation expresses nesting in block style. I read the parsed tree as those structures rather than treating aligned text as a guarantee that the hierarchy is correct.

**Follow-up — Are mappings ordered by specification?**

YAML mappings are unordered; do not rely on insertion order as application meaning.

*References:* P0 · Documentation-based · [1.2.2](https://yaml.org/spec/1.2.2/)

<a name="yc103"></a>
### 3. What values are legal JSON?

**Interview answer**

JSON supports objects, arrays, strings, numbers, booleans and null. Object property names are strings in double quotes, and arrays preserve the order of their elements. JSON syntax doesn't include comments, arbitrary tags, trailing commas or NaN and infinity. I use a strict parser for inter-service data to catch extensions that another consumer may reject.

**Follow-up — Must JSON start with an object?**

No; a JSON text may contain any valid JSON value.

*References:* P0 · Documentation-based · [rfc8259](https://datatracker.ietf.org/doc/html/rfc8259)

<a name="yc104"></a>
### 4. How does YAML indentation affect meaning?

**Interview answer**

Indentation establishes nested block structures, so a misplaced space may change whether a property belongs to the intended mapping or sequence. YAML uses spaces for indentation, not tab characters. I format manifests consistently and inspect the parsed structure when diagnosing a deployment. A document can be syntactically valid yet semantically wrong because a key has moved to another level.

**Follow-up — Does YAML require exactly two spaces per indent?**

No; two spaces are a common convention, while the nesting must be consistent.

*References:* P0 · Documentation-based · [1.2.2](https://yaml.org/spec/1.2.2/)

<a name="yc105"></a>
### 5. How do you express arrays and objects in YAML and JSON?

**Interview answer**

An ordered list can be written in YAML with dash-prefixed entries or flow-style brackets; mappings use key-value pairs or flow-style braces. JSON uses brackets and braces, with quoted object names. I choose readable block YAML for larger manifests but check that the resulting data has the expected type. Conversion tools should preserve the structure, not simply replace punctuation.

**Follow-up — What if a consumer expects a list with one item?**

Preserve the sequence shape; a scalar of the same content is not equivalent.

*References:* P0 · Documentation-based · [1.2.2](https://yaml.org/spec/1.2.2/) · [rfc8259](https://datatracker.ietf.org/doc/html/rfc8259)

<a name="yc106"></a>
### 6. What is the difference between a missing property, null and an empty string?

**Interview answer**

A missing property is absent, null is a present value representing null, and an empty string is a present string of length zero. A consumer can assign different meanings to each. For a config option the absence may select a default, null might be rejected and an empty string may disable a setting. I inspect the actual application's schema and defaulting rules before making changes.

**Follow-up — Does required automatically disallow null?**

No; required checks presence, and the property's schema governs its accepted types.

*References:* P0 · Documentation-based · [1.2.2](https://yaml.org/spec/1.2.2/) · [object](https://json-schema.org/understanding-json-schema/reference/object)

**Intermediate**

<a name="intermediate"></a>
<a name="yc201"></a>
### 7. Why quote a field that looks numeric?

**Interview answer**

I quote identifiers that must remain strings, such as 0012, because a plain scalar can be resolved as a number and lose formatting or even change numeric interpretation across parser schemas. A true numeric quantity should remain numeric if required by the consumer. I inspect the rendered types of values such as account IDs, ports and flags before sending them to an API.

**Follow-up — Does quoting every value always help?**

No. A schema expecting integer or boolean values can reject strings.

*References:* P0 · Documentation-based · [1.2.2](https://yaml.org/spec/1.2.2/) · [rfc8259](https://datatracker.ietf.org/doc/html/rfc8259)

<a name="yc202"></a>
### 8. What is the difference between YAML single and double quotes?

**Interview answer**

Single-quoted scalars preserve backslashes literally and represent a single quote by doubling it. Double quotes support escape sequences, so they can represent explicit newlines and certain Unicode escapes. Plain scalars have restrictions and may be implicitly resolved by the selected schema. I choose the form that preserves intended characters and inspect the parsed value for paths, scripts and special identifiers.

**Follow-up — Does YAML interpolation happen inside double quotes?**

Not in the YAML specification; templates or consumer-specific expansion can happen separately.

*References:* P1 · Documentation-based · [1.2.2](https://yaml.org/spec/1.2.2/)

<a name="yc203"></a>
### 9. What are YAML block scalars | and >?

**Interview answer**

The literal block style keeps line breaks according to its indentation and chomping rules. The folded style generally turns eligible line breaks into spaces while preserving certain paragraph and indentation boundaries. For a multi-line shell script I use literal style when the line boundaries are intentional. I test the exact parsed string, including whether a final newline is preserved, rather than relying on the visual layout.

**Follow-up — What does |- do?**

It strips the final line break and trailing empty lines according to chomping rules.

*References:* P1 · Documentation-based · [1.2.2](https://yaml.org/spec/1.2.2/)

<a name="yc208"></a>
### 10. How do YAML multi-document streams work?

**Interview answer**

YAML can represent several documents in a stream using document markers such as three dashes. A Kubernetes manifest file may describe more than one resource. I use the consumer's multi-document loading behavior and validate each document, including the possibility of empty documents. A single-document parser may reject an otherwise valid stream or cause an incomplete conversion if the caller reads only one document.

**Follow-up — Can JSON contain several top-level documents separated by ---?**

No; ordinary JSON text is one serialized value. Other stream protocols have their own framing.

*References:* P1 · Documentation-based · [1.2.2](https://yaml.org/spec/1.2.2/)

<a name="topic-2"></a>
## 2. Parsing and schema validation

**Intermediate**

<a name="yc205"></a>
### 11. What are syntax validation, schema validation and runtime validation?

**Interview answer**

Syntax validation verifies the document can be parsed. Schema validation checks shapes, required fields, allowed values and types. Runtime validation confirms actual behavior, dependency connectivity and defaults applied by the consumer. I use all three for important manifests: parse and lint, verify schema and then test the application or approved API validation. A YAML linter passing does not guarantee that the deployment is valid.

**Follow-up — Can server dry-run fully replace runtime testing?**

No; it does not run the workload and may have different limitations from a real deployment.

*References:* P0 · Documentation-based · [object](https://json-schema.org/understanding-json-schema/reference/object) · [kubectl_apply](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_apply/)

<a name="yc206"></a>
### 12. How do you validate JSON without accepting duplicate properties?

**Interview answer**

RFC 8259 recommends unique names in objects for interoperable behavior; different parsers may reject duplicates or keep one value. I explicitly reject them before schema validation so that an overwritten security setting is not hidden. Python's json loader accepts a custom object_pairs_hook, which I can use to inspect the list of pairs before constructing a dictionary. I test the exact parser used by the consuming tool.

**Follow-up — Will json.tool reject duplicate names by default?**

No; standard Python behavior accepts duplicates and retains the last value.

*References:* P0 · Documentation-based · [rfc8259](https://datatracker.ietf.org/doc/html/rfc8259) · [json](https://docs.python.org/3/library/json.html)

<a name="yc207"></a>
### 13. What does JSON Schema required and additionalProperties control?

**Interview answer**

Properties describes rules for the known named properties, but does not automatically require every one. The required keyword identifies fields that must exist. additionalProperties can restrict otherwise unmatched fields, depending on schema composition. I report missing or unexpected fields before deployment, and select the schema dialect supported by the consumer. Valid syntax alone cannot catch a misspelled configuration key.

**Follow-up — Does additionalProperties false reject every extra field in composed schemas automatically?**

Not necessarily; schema composition matters and unevaluatedProperties may be appropriate in newer dialects.

*References:* P0 · Documentation-based · [object](https://json-schema.org/understanding-json-schema/reference/object)

**Advanced**

<a name="advanced"></a>
<a name="yc301"></a>
### 14. How would you prevent configuration drift across parsers?

**Interview answer**

I pin the parser and schema or consumer version, reject duplicates, and test normalized structures from both old and new paths with representative fixtures. I compare types, defaults and rendered settings rather than just text. For ambiguous plain scalars, I make the expected type explicit. Before upgrading a parser I gate the rollout on semantic equivalence or a reviewed difference and retain the previous compatible parser/configuration pair.

**Follow-up — Does sorting keys guarantee semantic equivalence?**

No. Arrays, numeric types, defaults and consumer transformations still matter.

*References:* P0 · Documentation-based · [1.2.2](https://yaml.org/spec/1.2.2/) · [rfc8259](https://datatracker.ietf.org/doc/html/rfc8259) · [object](https://json-schema.org/understanding-json-schema/reference/object)

<a name="yc302"></a>
### 15. How do YAML 1.1 and YAML 1.2 scalar resolution differ?

**Interview answer**

Some YAML 1.1-oriented resolvers interpret plain yes, no, on or off as booleans. The YAML 1.2 core schema restricts boolean matching to true and false spellings, with uppercase and title-case variants. Parser implementations and configured schemas differ; declaring a version may not change a parser's behavior automatically. I pin the actual loader, quote strings and use explicit booleans for predictable manifests.

**Follow-up — Why test a plain 012?**

Numeric resolution and leading-zero behavior can vary across YAML schemas.

*References:* P0 · Documentation-based · [1.2.2](https://yaml.org/spec/1.2.2/) · [bool](https://yaml.org/type/bool.html)

<a name="yc303"></a>
### 16. How would you safely parse untrusted YAML?

**Interview answer**

I avoid loaders that construct arbitrary language-specific objects and use a safe data loader with explicit type and resource constraints. I reject unexpected tags, duplicate keys and excessive nesting or alias expansion as appropriate to the application. Safe object construction alone does not guarantee resistance to denial of service. I impose input-size limits, validate schemas and run parsing in a restricted service context.

**Follow-up — Does safe_load make every YAML input harmless?**

No; resource abuse and valid-but-dangerous configuration can still occur.

*References:* P1 · Documentation-based · [1.2.2](https://yaml.org/spec/1.2.2/) · [PyYAMLDocumentation](https://pyyaml.org/wiki/PyYAMLDocumentation)

<a name="topic-3"></a>
## 3. Aliases, interoperability and target manifests

**Intermediate**

<a name="yc204"></a>
### 17. What are anchors and aliases in YAML?

**Interview answer**

An anchor labels a node and an alias refers to that previously anchored node. They help avoid repeating structured content but rely on parser support and can preserve shared node identity. I do not assume merge-key behavior or that editing an alias creates an independent copy. When reviewing generated deployment configs I inspect the final structure, because downstream tools may not support every YAML feature.

**Follow-up — Is << a universally required YAML 1.2 feature?**

No; merge-key support is parser-dependent and is not part of the YAML 1.2 core schema.

*References:* P1 · Documentation-based · [1.2.2](https://yaml.org/spec/1.2.2/)

**Advanced**

<a name="yc304"></a>
### 18. When can converting YAML to JSON lose information?

**Interview answer**

YAML supports graph features and arbitrary mapping key types beyond JSON's string property names, and may represent timestamps or explicit tags that JSON has no native equivalent for. Comments and presentation style are also not application data in the normalized JSON tree. I limit conversion to the intended JSON-compatible subset, reject unsupported structures and compare the consumer's interpretation before relying on it for deployment.

**Follow-up — Can converting erase shared aliases?**

Yes; JSON does not represent shared object identity directly.

*References:* P1 · Documentation-based · [1.2.2](https://yaml.org/spec/1.2.2/) · [rfc8259](https://datatracker.ietf.org/doc/html/rfc8259)

<a name="yc305"></a>
### 19. Why should identifiers and very large integers be handled carefully in JSON?

**Interview answer**

JSON permits numbers beyond the exact integer range supported by common IEEE 754 double-precision implementations. Two systems may parse a very large integer differently, while a leading zero in a JSON number is invalid. I use strings for identifiers if that is the interface contract and test conversions through the actual language and API. For numeric quantities I choose explicit range and precision constraints.

**Follow-up — What range is commonly interoperable for exact integers?**

Integers from −(2^53−1) through +(2^53−1) are exact in typical binary64 implementations.

*References:* P1 · Documentation-based · [rfc8259](https://datatracker.ietf.org/doc/html/rfc8259)

<a name="yc306"></a>
### 20. How do you validate a generated Kubernetes manifest before deploying it?

**Interview answer**

First I render the exact manifest using trusted values and validate the parsed object against the target Kubernetes API version and schema. Where authorized, I use server-side dry run with strict validation to exercise API defaulting and admission without persisting the object. I inspect differences carefully, keep secrets out of logs and do not mistake API acceptance for successful scheduling or application health.

**Follow-up — What about a CRD?**

Validate against the installed CRD schema and its admission behavior, not a generic Kubernetes resource schema.

*References:* P0 · Documentation-based · [kubectl_apply](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_apply/) · [api concepts](https://kubernetes.io/docs/reference/using-api/api-concepts/)

## Quick revision

- [Types and structure](#yc102), [null versus absent](#yc106), [numeric-looking identifiers](#yc201)
- [Block scalars](#yc203), [strict duplicate rejection](#yc206), [schema validation](#yc205)
- [Parser drift](#yc301), [YAML 1.1 versus 1.2](#yc302), [target validation](#yc306)

## References

Official technical sources reviewed 2026-12-31.

- [1.2.2](https://yaml.org/spec/1.2.2/)
- [bool](https://yaml.org/type/bool.html)
- [rfc8259](https://datatracker.ietf.org/doc/html/rfc8259)
- [object](https://json-schema.org/understanding-json-schema/reference/object)
- [kubectl_apply](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_apply/)
- [api concepts](https://kubernetes.io/docs/reference/using-api/api-concepts/)
- [json](https://docs.python.org/3/library/json.html)
- [PyYAMLDocumentation](https://pyyaml.org/wiki/PyYAMLDocumentation)
- [secrets good practices](https://kubernetes.io/docs/concepts/security/secrets-good-practices/)
- [rfc7396](https://datatracker.ietf.org/doc/html/rfc7396)
- [working with objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/)
- [annotations](https://json-schema.org/understanding-json-schema/reference/annotations)

Previous: [Builds and artifacts](build-tools.md). Next: [CI/CD](cicd.md).

[Home](../README.md) · [Concepts](build-tools-configuration.md) · [Scenarios and tricky](build-tools-configuration-scenarios-and-tricky.md) · [Debug](../cheatsheets/build-tools-configuration.md)
