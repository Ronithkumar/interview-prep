"""Synthetic OTel reasoning fixtures; not an SDK or Collector emulator."""
import re
from hashlib import sha256

def valid_v00_traceparent(value):
    if not re.fullmatch(r"00-[0-9a-f]{32}-[0-9a-f]{16}-[0-9a-f]{2}", value):
        return False
    _, trace, parent, flags = value.split("-")
    return trace != "0"*32 and parent != "0"*16

def active_receiver(config, signal, receiver):
    return receiver in config.get("receivers", {}) and receiver in config.get("service", {}).get("pipelines", {}).get(signal, {}).get("receivers", [])

def route(traceid, shards):
    return int.from_bytes(sha256(traceid.encode()).digest()[:8], "big") % shards

def queue_step(queued, arrivals, exported, capacity):
    accepted = min(arrivals, capacity - queued)
    next_count = queued + accepted - min(exported, queued + accepted)
    return next_count, arrivals - accepted

if __name__ == "__main__":
    sample = "00-0123456789abcdef0123456789abcdef-0123456789abcdef-01"
    assert valid_v00_traceparent(sample)
    assert not valid_v00_traceparent("00-"+"0"*32+"-0123456789abcdef-01")
    assert not valid_v00_traceparent("00-0123456789abcdef0123456789abcdef-"+"0"*16+"-01")
    assert not valid_v00_traceparent(sample.upper())
    print("PASS: W3C version 00 basic traceparent checks (4)")
    cfg = {"receivers":{"otlp":{}, "unused":{}}, "service":{"pipelines":{"traces":{"receivers":["otlp"]}}}}
    assert active_receiver(cfg, "traces", "otlp")
    assert not active_receiver(cfg, "metrics", "otlp")
    assert not active_receiver(cfg, "traces", "unused")
    assert not active_receiver(cfg, "traces", "missing")
    print("PASS: synthetic pipeline activation references (4)")
    tid="0123456789abcdef0123456789abcdef"
    assert route(tid, 3)==route(tid, 3)
    assert 0 <= route(tid, 3)<3
    attrs=[{"route":"/quotes", "request_id":str(i), "fake_secret":"fixture"} for i in range(1000)]
    assert len({(a["route"],a["request_id"]) for a in attrs})==1000
    assert len({a["route"] for a in attrs})==1
    clean=[{k:v for k,v in a.items() if k in {"route"}} for a in attrs]
    assert all(set(a)=={"route"} for a in clean)
    print("PASS: trace-affinity illustration, cardinality and allowlist (5)")
    assert queue_step(0, 70, 0, 100)==(70,0)
    assert queue_step(70, 60, 0, 100)==(100,30)
    assert queue_step(100, 0, 60, 100)==(40,0)
    assert queue_step(40, 0, 100, 100)==(0,0)
    print("PASS: bounded queue illustration (4)")
