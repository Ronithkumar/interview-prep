"""Offline reasoning fixtures only. No AWS API, no network, no resource changes.
These are deliberately simplified teaching models, not replicas of AWS behavior.
"""
def classify(state, reason, elb_errors, target_errors):
    if state == "unused":
        return "check registration, listener and AZ"
    if reason == "Target.ResponseCodeMismatch":
        return "check matcher and readiness response"
    if reason == "Target.Timeout":
        return "check reachability and readiness timing"
    if elb_errors and not target_errors:
        return "inspect load balancer-generated error"
    if target_errors and not elb_errors:
        return "inspect backend errors"
    return "collect additional evidence"

def capacity_next(desired, maximum, pending, activity_failed):
    if activity_failed:
        return "inspect scaling activity"
    if pending:
        return "inspect pending lifecycle or warmup"
    if desired >= maximum:
        return "inspect approved capacity limit"
    return "inspect metric and policy"

def promotion_gate(healthy, minimum_healthy, error_rate, maximum_error_rate, state_compatible, rollback_capacity):
    return (healthy >= minimum_healthy and error_rate <= maximum_error_rate
            and state_compatible and rollback_capacity)

assert classify("unused","Target.NotInUse",0,0) == "check registration, listener and AZ"
assert classify("unhealthy","Target.ResponseCodeMismatch",0,0) == "check matcher and readiness response"
assert classify("unhealthy","Target.Timeout",0,0) == "check reachability and readiness timing"
assert classify("healthy","",10,0) == "inspect load balancer-generated error"
assert classify("healthy","",0,10) == "inspect backend errors"
assert classify("healthy","",0,0) == "collect additional evidence"
print("fixture 1: six target evidence decisions passed")
assert capacity_next(2,5,0,True) == "inspect scaling activity"
assert capacity_next(3,5,2,False) == "inspect pending lifecycle or warmup"
assert capacity_next(5,5,0,False) == "inspect approved capacity limit"
assert capacity_next(2,5,0,False) == "inspect metric and policy"
print("fixture 2: four scaling evidence decisions passed")
assert promotion_gate(4,3,0.001,0.01,True,True)
assert not promotion_gate(2,3,0.001,0.01,True,True)
assert not promotion_gate(4,3,0.05,0.01,True,True)
assert not promotion_gate(4,3,0.001,0.01,False,True)
assert not promotion_gate(4,3,0.001,0.01,True,False)
print("fixture 3: five rollout gates passed")
print("pass: 15 assertions across 3 offline fixtures")
