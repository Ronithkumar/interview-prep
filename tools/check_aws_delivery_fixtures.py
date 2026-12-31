"""Offline synthetic release checks. No AWS, network or credentials."""
import io
import zipfile

def package_members(files):
    memory = io.BytesIO()
    with zipfile.ZipFile(memory, "w") as archive:
        for path, content in files.items():
            archive.writestr(path, content)
    with zipfile.ZipFile(memory, "r") as archive:
        return set(archive.namelist())

def validate_ec2_package(members, referenced_hooks):
    # Only validates paths. Real AppSpec YAML parsing and agent behavior are not modeled.
    return "appspec.yml" in members and set(referenced_hooks) <= members

def validate_ecs_contract(members, provider):
    # Illustrative default layouts; custom filenames are possible in configured actions.
    required = {
        "standard": {"imagedefinitions.json"},
        "bluegreen": {"appspec.yaml", "taskdef.json", "imageDetail.json"},
    }
    return required[provider] <= members

def retry_permitted(same_revision, idempotent, side_effects_known, data_compatible, irreversible):
    return all([same_revision, idempotent, side_effects_known, data_compatible, not irreversible])

def failure_boundary(source, build, deploy, smoke):
    for name, status in [("source", source), ("build", build), ("deploy", deploy), ("smoke", smoke)]:
        if not status:
            return name
    return "healthy"

if __name__ == "__main__":
    valid = package_members({"appspec.yml": "version: 0.0", "scripts/start.sh": "echo started"})
    assert validate_ec2_package(valid, ["scripts/start.sh"])
    assert not validate_ec2_package(valid, ["scripts/stop.sh"])
    assert not validate_ec2_package({"release/appspec.yml", "release/scripts/start.sh"}, ["scripts/start.sh"])
    print("PASS: EC2 archive root and hook path checks (3)")
    assert validate_ecs_contract({"imagedefinitions.json"}, "standard")
    assert not validate_ecs_contract({"imageDetail.json"}, "standard")
    assert validate_ecs_contract({"appspec.yaml", "taskdef.json", "imageDetail.json"}, "bluegreen")
    assert not validate_ecs_contract({"appspec.yaml", "taskdef.json"}, "bluegreen")
    print("PASS: ECS default provider artifact distinction (4)")
    assert retry_permitted(True, True, True, True, False)
    assert not retry_permitted(False, True, True, True, False)
    assert not retry_permitted(True, False, True, True, False)
    assert not retry_permitted(True, True, False, True, False)
    assert not retry_permitted(True, True, True, False, False)
    assert not retry_permitted(True, True, True, True, True)
    print("PASS: retry planning checks (6)")
    assert failure_boundary(False, False, False, False) == "source"
    assert failure_boundary(True, False, False, False) == "build"
    assert failure_boundary(True, True, False, False) == "deploy"
    assert failure_boundary(True, True, True, False) == "smoke"
    assert failure_boundary(True, True, True, True) == "healthy"
    print("PASS: failure boundary checks including post-deployment regression (5)")
