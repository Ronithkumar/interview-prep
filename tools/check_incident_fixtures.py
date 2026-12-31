"""Offline incident timeline, handoff, recovery and action fixture checks."""
from datetime import datetime, timezone

def ts(s):
    return datetime.fromisoformat(s.replace("Z","+00:00"))

def minutes(a,b):
    return (ts(b)-ts(a)).total_seconds()/60

def handoff_ready(m):
    required={"impact","owner","active_change","rollback","next_update","accepted_by"}
    return required <= m.keys() and all(m[k] for k in required)

def safe_close(m):
    return all(m.get(k,False) for k in ("journey_ok","backlog_ok","integrity_ok","sustained","owner_agreed"))

def valid_action(m):
    return all(m.get(k) for k in ("finding","action","owner","due","validation"))

if __name__=="__main__":
    t=["2026-01-01T10:00:00Z","2026-01-01T10:04:00Z","2026-01-01T10:10:00Z","2026-01-01T10:20:00Z","2026-01-01T10:34:00Z"]
    assert minutes(t[0],t[1])==4
    assert minutes(t[1],t[2])==6
    assert minutes(t[2],t[3])==10
    assert minutes(t[0],t[4])==34
    assert minutes(t[3],t[4])==14
    print("PASS: explicit synthetic incident intervals (5)")
    h=dict(impact="route A",owner="lead A",active_change="none",rollback="not applicable",next_update="10:45Z",accepted_by="lead B")
    assert handoff_ready(h)
    assert not handoff_ready(dict(h,accepted_by=""))
    assert not handoff_ready({k:v for k,v in h.items() if k!="rollback"})
    assert not handoff_ready(dict(h,impact=""))
    print("PASS: handoff checklist (4)")
    m=dict(journey_ok=True,backlog_ok=True,integrity_ok=True,sustained=True,owner_agreed=True)
    assert safe_close(m)
    for key in m:
        assert not safe_close(dict(m,**{key:False}))
    print("PASS: synthetic closure criteria (6)")
    a=dict(finding="unvalidated field",action="add config validation",owner="team A",due="2026-01-10",validation="invalid fixture rejected")
    assert valid_action(a)
    assert not valid_action(dict(a,validation=""))
    assert not valid_action(dict(a,owner=""))
    print("PASS: corrective action checklist (3)")
