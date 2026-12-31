"""Synthetic fixture: plan review, state recovery, address migration.
This is not Terraform itself, not a plan parser for production, and makes no cloud calls."""
def approve(actions, target_ok=True, current_serial=True, approved_delete=False):
    if not target_ok:
        return "hold: target"
    if not current_serial:
        return "hold: stale state"
    if any("delete" in steps for steps in actions) and not approved_delete:
        return "hold: destructive action"
    return "eligible for review"

examples = [
    ([["create"]], True, True, False, "eligible for review"),
    ([["no-op"]], True, True, False, "eligible for review"),
    ([["delete", "create"]], True, True, False, "hold: destructive action"),
    ([["create", "delete"]], True, True, False, "hold: destructive action"),
    ([["delete"]], True, True, True, "eligible for review"),
    ([["create"]], False, True, False, "hold: target"),
    ([["update"]], True, False, False, "hold: stale state"),
]
for steps, target, serial, deletion, expected in examples:
    result = approve(steps, target, serial, deletion)
    assert result == expected
    print("plan:", result)

def move(binding, old, new, approved_id):
    if old not in binding or binding[old] != approved_id:
        return "hold: identity", binding
    if new in binding and new != old:
        return "hold: destination owned", binding
    return "eligible", {**{k:v for k,v in binding.items() if k != old}, new:approved_id}

state = {"fixture.old": "object-01", "fixture.other": "object-02"}
assert move(state, "fixture.old", "fixture.new", "object-01") == (
    "eligible", {"fixture.new":"object-01","fixture.other":"object-02"})
assert move(state, "fixture.old", "fixture.new", "object-03")[0] == "hold: identity"
assert move(state, "fixture.old", "fixture.other", "object-01")[0] == "hold: destination owned"
assert move(state, "fixture.missing", "fixture.new", "object-01")[0] == "hold: identity"
assert state == {"fixture.old":"object-01","fixture.other":"object-02"}
print("address migration: verified mapping, wrong identity, occupied destination, missing source, unchanged original")
print("12 synthetic assertions passed; no Terraform binary or cloud calls.")
