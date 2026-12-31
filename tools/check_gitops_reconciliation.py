"""Synthetic GitOps comparison, scope and deletion decisions; no cluster."""
def compare(desired, live):
    return sorted(k for k in set(desired)|set(live) if desired.get(k)!=live.get(k))
assert compare({"deployment":"sha256:new"},{"deployment":"sha256:old"})==["deployment"]
assert compare({"deployment":"sha256:new"},{"deployment":"sha256:new"})==[]
assert compare({},{"service":"live"})==["service"]
def prune_candidates(desired,live,tracked):
    return sorted(set(live)&tracked-set(desired))
assert prune_candidates({"deployment":"v2"},{"deployment":"v1","old-service":"x","shared":"x"},{"deployment","old-service"})==["old-service"]
assert prune_candidates({},{"shared":"x"},set())==[]
def promotion_ok(sync, health, smoke, authorized):
    return sync=="Synced" and health=="Healthy" and smoke and authorized
assert promotion_ok("Synced","Healthy",True,True)
assert not promotion_ok("Synced","Degraded",False,True)
assert not promotion_ok("OutOfSync","Healthy",True,True)
assert not promotion_ok("Synced","Healthy",False,True)
assert not promotion_ok("Synced","Healthy",True,False)
print("10 synthetic desired/live, tracked deletion and independent health/evidence assertions passed.")
print("No controller behavior, cluster access or resource changes executed.")
