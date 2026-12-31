"""Synthetic structured logging and marker evidence checks."""
import json
events=[
 {"service":"api","env":"lab","level":"error","request_id":"r1","secret":"fake-value","message":"failed"},
 {"service":"api","env":"lab","level":"info","request_id":"r2","secret":"fake-value","message":"ok"},
 {"service":"worker","env":"lab","level":"error","request_id":"r3","secret":"fake-value","message":"failed"}
]
wire=[json.dumps(e) for e in events]
decoded=[json.loads(line) for line in wire]
assert decoded==events
bounded={(e["service"],e["env"]) for e in events}
unbounded={(e["service"],e["env"],e["request_id"]) for e in events}
assert len(bounded)==2 and len(unbounded)==3
redacted=[{k:v for k,v in e.items() if k!="secret"} for e in decoded]
assert all("secret" not in e for e in redacted)
assert all("fake-value" not in json.dumps(e) for e in redacted)
assert len([e for e in redacted if e["service"]=="api" and e["level"]=="error"])==1
def first_missing(chain, marker):
    for stage, records in chain:
        if marker not in records: return stage
    return None
assert first_missing([("source",["x"]),("receiver",["x"]),("filter",[])],"x")=="filter"
assert first_missing([("source",["x"]),("receiver",[])],"x")=="receiver"
assert first_missing([("source",["x"]),("receiver",["x"]),("backend",["x"])],"x") is None
assert ["x","x"].count("x")==2
print("9 synthetic JSON, bounded labels, redaction, query scope and marker checks passed.")
print("No log collector, backend, real secret or production logs accessed.")
