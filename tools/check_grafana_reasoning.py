"""Synthetic dashboard evidence checks; not Grafana or a query engine."""
def panel_diagnosis(raw, shown):
    if raw is None: return "check query/source"
    if not raw: return "no returned points"
    if len(set(raw))>1 and len(set(shown))<=1: return "check transform/display"
    return "compare scope and values"
assert panel_diagnosis(None,[])=="check query/source"
assert panel_diagnosis([],[])=="no returned points"
assert panel_diagnosis([1,3,2],[2,2,2])=="check transform/display"
assert panel_diagnosis([1,3,2],[1,3,2])=="compare scope and values"
def ratio(errors,requests):
    return None if not requests else errors/requests
assert ratio(1,100)==.01
assert ratio(0,0) is None
assert ratio(1+0,100+900)==.001
# Distinguish a fractional value from its display format
assert f"{ratio(1,100):.1%}"=="1.0%"
print("8 synthetic raw/display, telemetry and ratio assertions passed.")
print("No Grafana, queries, alerts or external data source used.")
