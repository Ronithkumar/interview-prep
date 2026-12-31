"""Synthetic delivery-gate fixture. No deployment or cloud calls."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Gate:
    approved_digest: str
    candidate_digest: str
    expected_current: str
    actual_current: str
    required_jobs: dict
    authorized: bool

def decide(gate):
    if not gate.authorized:
        return "blocked: approval"
    if gate.approved_digest != gate.candidate_digest:
        return "blocked: digest"
    if gate.expected_current != gate.actual_current:
        return "blocked: stale"
    required = ("unit", "integration", "security")
    if any(gate.required_jobs.get(job) != "passed" for job in required):
        return "blocked: required evidence"
    return "eligible"

base = dict(approved_digest="sha256:fixture-new", candidate_digest="sha256:fixture-new",
            expected_current="sha256:fixture-old", actual_current="sha256:fixture-old",
            required_jobs={"unit":"passed","integration":"passed","security":"passed"}, authorized=True)
def check(expected, **override):
    result = decide(Gate(**{**base, **override}))
    assert result == expected, (result, expected)
    print(result)
check("eligible")
check("blocked: digest", candidate_digest="sha256:fixture-other")
check("blocked: stale", actual_current="sha256:fixture-newer")
check("blocked: approval", authorized=False)
check("blocked: required evidence", required_jobs={"unit":"passed", "integration":"skipped", "security":"passed"})
check("blocked: required evidence", required_jobs={"unit":"passed", "integration":"passed"})
# This synthetic classifier illustrates the structure of a pre-agreed policy,
# not a general production recommendation or statistical significance test.
def canary(control_requests, control_errors, candidate_requests, candidate_errors, min_requests=1000):
    if any(x < 0 for x in [control_requests, control_errors, candidate_requests, candidate_errors]):
        return "invalid"
    if control_errors > control_requests or candidate_errors > candidate_requests:
        return "invalid"
    if min(control_requests,candidate_requests) < min_requests:
        return "hold: insufficient evidence"
    control_rate = control_errors / control_requests
    candidate_rate = candidate_errors / candidate_requests
    if candidate_rate - control_rate > 0.01:
        return "halt: candidate error excess"
    return "eligible for further checks"
assert canary(2000,10,1000,40) == "halt: candidate error excess"
assert canary(2000,10,1000,6) == "eligible for further checks"
assert canary(2000,10,100,0) == "hold: insufficient evidence"
assert canary(2000,10,0,0) == "hold: insufficient evidence"
assert canary(1000,1001,1000,0) == "invalid"
print("Canary fixture: bad candidate halted, good candidate eligible, sparse/missing evidence held, invalid counts rejected.")
print("11 synthetic assertions passed; no target mutation or statistical guarantee.")
