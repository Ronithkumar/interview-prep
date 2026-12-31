"""Offline synthetic AWS context and recovery readiness checks.
No AWS credentials, SDK, CLI, network, or real resources."""
def context(expected, actual):
    for key in ("account", "region", "role", "resource"):
        if not actual.get(key) or actual[key] != expected[key]:
            return "hold: " + key
    return "eligible for review"

expected = dict(account="fixture-prod", region="ap-south-2",
                role="fixture-deploy", resource="fixture-service")
for override, outcome in [
    ({}, "eligible for review"),
    ({"account": "fixture-dev"}, "hold: account"),
    ({"region": "ap-south-1"}, "hold: region"),
    ({"role": "fixture-read"}, "hold: role"),
    ({"resource": "fixture-other"}, "hold: resource"),
    ({"region": ""}, "hold: region"),
]:
    actual = {**expected, **override}
    result = context(expected, actual)
    assert result == outcome
    print("context:", result)

def readiness(demand, surviving_capacity, quota_headroom, lag, rpo, restore_minutes, rto):
    if min(demand, surviving_capacity, quota_headroom, lag, rpo, restore_minutes, rto) < 0:
        return "invalid"
    if surviving_capacity < demand:
        return "hold: capacity"
    if quota_headroom < 0:  # explicit in invalid branch above; no negative values accepted
        return "invalid"
    if lag > rpo:
        return "hold: RPO"
    if restore_minutes > rto:
        return "hold: RTO"
    return "eligible for further checks"

# In this fixture capacity is already surviving provisioned capacity;
# quota headroom is distinct and reported, not assumed to be available physical capacity.
for args, outcome in [
    ((100, 120, 20, 3, 5, 22, 30), "eligible for further checks"),
    ((100, 80, 20, 3, 5, 22, 30), "hold: capacity"),
    ((100, 120, 20, 8, 5, 22, 30), "hold: RPO"),
    ((100, 120, 20, 3, 5, 35, 30), "hold: RTO"),
    ((100, 120, -1, 3, 5, 22, 30), "invalid"),
    ((100, 100, 0, 5, 5, 30, 30), "eligible for further checks"),
]:
    result = readiness(*args)
    assert result == outcome
    print("recovery:", result)
print("12 synthetic assertions passed; no AWS calls made.")
