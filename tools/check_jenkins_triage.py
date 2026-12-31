"""Synthetic Jenkins triage exercises: no Jenkins instance, credentials or network."""
import hashlib
import subprocess

def shell_case(script, expected):
    result = subprocess.run(["bash", "-c", script], capture_output=True, text=True)
    assert result.returncode == expected, (result.returncode, expected)
    print(f"shell status: {result.returncode}")

# Model what happens if a shell command's exit is hidden by a later successful command.
# Jenkins sh defaults to failing on nonzero; returnStatus must be checked explicitly.
shell_case("false; printf 'later success\\n'", 0)
shell_case("set -e; false; printf 'unreachable\\n'", 1)

def classify_queue(label_exists, online_eligible, free_executor, agent_connected):
    if not label_exists:
        return "check label eligibility"
    if not online_eligible or not agent_connected:
        return "inspect provisioning or remoting"
    if not free_executor:
        return "check capacity or blocked executors"
    return "inspect additional queue constraints"

cases = [
    ((False, False, False, False), "check label eligibility"),
    ((True, False, False, False), "inspect provisioning or remoting"),
    ((True, True, False, True), "check capacity or blocked executors"),
    ((True, True, True, True), "inspect additional queue constraints"),
]
for args, expected in cases:
    actual = classify_queue(*args)
    assert actual == expected
    print(actual)

build = b"approved-release-fiction"
different = b"unreviewed-release-fiction"
expected = hashlib.sha256(build).hexdigest()
def release_gate(payload, tests, expected_count):
    digest = hashlib.sha256(payload).hexdigest()
    if digest != expected:
        return "blocked: digest mismatch"
    if not tests or len(tests) != expected_count or any(t != "passed" for t in tests):
        return "blocked: missing or failed test evidence"
    return "eligible for further checks"

for payload, tests, count, result in [
    (build, ["passed", "passed"], 2, "eligible for further checks"),
    (different, ["passed", "passed"], 2, "blocked: digest mismatch"),
    (build, [], 2, "blocked: missing or failed test evidence"),
    (build, ["passed", "failed"], 2, "blocked: missing or failed test evidence")
]:
    actual = release_gate(payload, tests, count)
    assert actual == result
    print(actual)
print("10 synthetic checks passed; no real Jenkins behavior executed")
