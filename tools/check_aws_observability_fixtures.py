"""Offline reasoning fixtures; no AWS CLI, APIs, networking or alarm changes.
Not a CloudWatch alarm evaluator, Logs Insights engine, CloudTrail query tool or billing simulator.
"""
def decision(samples, threshold, required):
    # Only complete, explicitly supplied sample windows are modeled.
    if any(sample is None for sample in samples):
        return "inspect missing-data policy and telemetry freshness"
    return "breaching" if sum(sample >= threshold for sample in samples) >= required else "not breaching"

def delivery_boundary(metric_fresh, alarm_transitioned, action_attempted, receiver_received):
    if not metric_fresh:
        return "telemetry"
    if not alarm_transitioned:
        return "alarm evaluation"
    if not action_attempted:
        return "alarm action"
    if not receiver_received:
        return "notification delivery"
    return "end-to-end evidence"

def match_level(events):
    return sum(e.get("level") == "ERROR" for e in events)

def audit_result(record, affected_resource, expected_action):
    if affected_resource not in record.get("resources", []):
        return "resource mismatch"
    if record.get("eventName") != expected_action:
        return "action mismatch"
    if record.get("errorCode"):
        return "recorded failure, verify actual resource"
    return "candidate successful request, corroborate state and timing"

assert decision([1,2,10,11,12],10,3) == "breaching"
assert decision([10,2,11,2,12],10,3) == "breaching"
assert decision([1,2,3,10,11],10,3) == "not breaching"
assert decision([1,None,10,11,12],10,3) == "inspect missing-data policy and telemetry freshness"
print("fixture 1: four complete-window and missing-data decisions passed")
assert delivery_boundary(False,False,False,False) == "telemetry"
assert delivery_boundary(True,False,False,False) == "alarm evaluation"
assert delivery_boundary(True,True,False,False) == "alarm action"
assert delivery_boundary(True,True,True,False) == "notification delivery"
assert delivery_boundary(True,True,True,True) == "end-to-end evidence"
print("fixture 2: five alert-chain boundaries passed")
events=[{"level":"ERROR","message":"API failed"},{"level":"INFO","message":"Previous ERROR resolved"},{"level":"WARN","message":"slow"},{"level":"ERROR","message":"dependency timed out"}]
assert match_level(events) == 2
assert match_level([]) == 0
assert match_level([{"message":"ERROR not structured"}]) == 0
print("fixture 3: three structured-level examples passed")
event={"eventName":"ExampleChange","resources":["resource-a"],"identity":"assumed-role/example","errorCode":"AccessDenied"}
assert audit_result(event,"resource-b","ExampleChange") == "resource mismatch"
assert audit_result(event,"resource-a","OtherAction") == "action mismatch"
assert audit_result(event,"resource-a","ExampleChange") == "recorded failure, verify actual resource"
event.pop("errorCode")
assert audit_result(event,"resource-a","ExampleChange") == "candidate successful request, corroborate state and timing"
print("fixture 4: four synthetic audit interpretations passed")
print("pass: 16 assertions across 4 offline fixtures")
