"""Local synthetic parser and schema checks; no cluster or user configuration."""
import json
import yaml
from yaml.constructor import ConstructorError
from jsonschema import Draft202012Validator

class UniqueSafeLoader(yaml.SafeLoader):
    """Example policy for string-keyed config; rejects merge-key extension."""
def unique_mapping(loader, node):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node)
        if not isinstance(key, str):
            raise ConstructorError(None, None, "configuration keys must be strings", key_node.start_mark)
        if key in result:
            raise ConstructorError(None, None, "duplicate configuration key", key_node.start_mark)
        result[key] = loader.construct_object(value_node)
    return result
UniqueSafeLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping
)
def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON property")
        result[key] = value
    return result
def reject_constant(value):
    raise ValueError("non-JSON number")
def rejected(call, error):
    try:
        call()
    except error:
        return
    raise AssertionError("expected failure")

fixtures = yaml.safe_load('flag: yes\ncode: 0012\nquoted: "0012"\n')
# These are observed PyYAML 6.0.3 SafeLoader behaviors, not universal YAML.
print("PyYAML scalar resolution:", fixtures)
assert fixtures == {"flag": True, "code": 10, "quoted": "0012"}
text = yaml.safe_load("literal: |-\n  one\n  two\nfolded: >-\n  one\n  two\n")
assert text == {"literal": "one\ntwo", "folded": "one two"}
print("Literal versus folded block scalar assertions passed.")
assert yaml.safe_load("flag: true\nflag: false\n") == {"flag": False}
rejected(lambda: yaml.load("flag: true\nflag: false\n", Loader=UniqueSafeLoader), ConstructorError)
rejected(lambda: json.loads('{"flag":true,"flag":false}', object_pairs_hook=unique_pairs), ValueError)
rejected(lambda: json.loads('{"value":NaN}', parse_constant=reject_constant), ValueError)
assert json.loads('{"flag":true}', object_pairs_hook=unique_pairs) == {"flag": True}
print("Strict duplicate and non-JSON constant checks passed.")
schema = {"type":"object", "properties":{
    "replicas":{"type":"integer", "minimum":1},
    "label":{"type":"string", "default":"example"}},
    "required":["replicas"],"additionalProperties":False}
v = Draft202012Validator(schema)
doc = {"replicas":2}
assert v.is_valid(doc) and doc == {"replicas":2}
assert not v.is_valid({"replicas":"2"})
assert not v.is_valid({"replicas":None})
assert not v.is_valid({"replicas":2,"repilcas":3})
print("Schema checks passed; standard validation did not insert default.")
print("All local configuration fixture assertions passed.")
