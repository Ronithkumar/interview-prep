"""Synthetic rollout arithmetic, gates and compatibility checks.
Not a Kubernetes controller, traffic router or database emulator.
"""
from fractions import Fraction
from math import ceil,floor

def rollout_limits(replicas, surge_pct, unavailable_pct):
    return replicas+ceil(replicas*surge_pct), replicas-floor(replicas*unavailable_pct)

def gate(stable_good,stable_total,candidate_good,candidate_total,min_samples,max_regression):
    if min(stable_total,candidate_total)<min_samples or not stable_total or not candidate_total:
        return "pause"
    if not (0<=stable_good<=stable_total and 0<=candidate_good<=candidate_total):
        return "pause"
    regression=Fraction(stable_good,stable_total)-Fraction(candidate_good,candidate_total)
    return "abort" if regression>max_regression else "pass"

def rollback_possible(old_compatible, stable_capacity, demand, state_verified):
    return old_compatible and stable_capacity>=demand and state_verified

def contract_safe(producer_fields, required_consumer_fields):
    return all(required<=producer_fields for required in required_consumer_fields)

if __name__=="__main__":
    assert rollout_limits(10,Fraction(1,5),Fraction(1,10))==(12,9)
    assert rollout_limits(3,Fraction(1,4),Fraction(1,4))==(4,3)
    assert rollout_limits(7,Fraction(1,4),Fraction(1,4))==(9,6)
    print("PASS: simplified rolling count limits and rounding (3)")
    assert gate(998,1000,996,1000,100,Fraction(1,1000))=="abort"
    assert gate(998,1000,998,1000,100,Fraction(1,1000))=="pass"
    assert gate(998,1000,9,9,100,Fraction(1,1000))=="pause"
    assert gate(998,1000,0,0,100,Fraction(1,1000))=="pause"
    assert gate(1001,1000,998,1000,100,Fraction(1,1000))=="pause"
    print("PASS: illustrative route gate conditions (5)")
    assert rollback_possible(True,1000,800,True)
    assert not rollback_possible(True,600,800,True)
    assert not rollback_possible(False,1000,800,True)
    assert not rollback_possible(True,1000,800,False)
    print("PASS: rollback preconditions model (4)")
    assert contract_safe({"id","old","new"},[{"id","old"},{"id","new"}])
    assert not contract_safe({"id","new"},[{"id","old"},{"id","new"}])
    assert contract_safe({"id","new"},[{"id","new"}])
    print("PASS: simple additive contract compatibility (3)")
