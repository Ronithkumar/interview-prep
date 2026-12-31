"""Offline reasoning fixtures only; no AWS, Docker, kubectl or network execution.
Rules are scoped teaching examples, not actual IAM evaluation or scheduler simulation.
"""
def pull_identity(platform):
    return {
        "ecs-fargate": "task execution role",
        "ecs-ec2": "container instance role for ordinary private ECR pull; check feature config",
        "eks-ec2": "node role",
        "eks-fargate": "pod execution role",
    }.get(platform, "check documented compute mode")

def next_evidence(stage, reason):
    if stage == "pull" and reason == "missing":
        return "verify registry and image reference"
    if stage == "pull" and reason == "denied":
        return "inspect actual pull identity"
    if stage == "pull" and reason == "timeout":
        return "inspect authorized network path"
    if stage == "pending":
        return "inspect placement or scheduler evidence"
    if stage == "running" and reason == "denied":
        return "inspect application caller"
    if stage == "running" and reason == "unhealthy":
        return "inspect health contract and routing"
    return "collect evidence"

def release_gate(expected_digest, actual_digest, ready, traffic_ok, compatible, rollback_retained):
    return (expected_digest == actual_digest and ready and traffic_ok
            and compatible and rollback_retained)

assert pull_identity("ecs-fargate") == "task execution role"
assert pull_identity("ecs-ec2").startswith("container instance role")
assert pull_identity("eks-ec2") == "node role"
assert pull_identity("eks-fargate") == "pod execution role"
assert pull_identity("unknown") == "check documented compute mode"
print("fixture 1: five image-pull identities passed")
assert next_evidence("pull","missing") == "verify registry and image reference"
assert next_evidence("pull","denied") == "inspect actual pull identity"
assert next_evidence("pull","timeout") == "inspect authorized network path"
assert next_evidence("pending","unknown") == "inspect placement or scheduler evidence"
assert next_evidence("running","denied") == "inspect application caller"
assert next_evidence("running","unhealthy") == "inspect health contract and routing"
print("fixture 2: six diagnostic decisions passed")
assert release_gate("old","old",True,True,True,True)
assert not release_gate("old","new",True,True,True,True)
assert not release_gate("old","old",False,True,True,True)
assert not release_gate("old","old",True,False,True,True)
assert not release_gate("old","old",True,True,False,True)
assert not release_gate("old","old",True,True,True,False)
print("fixture 3: six deployment gates passed")
print("pass: 17 assertions across 3 offline fixtures")
