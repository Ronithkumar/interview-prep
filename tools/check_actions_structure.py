"""Offline structural checks for a synthetic GitHub Actions workflow.
Not a GitHub runner, expression evaluator, or full Actions schema validator.
"""
import subprocess
import os
import yaml

workflow = """
name: fixture
'on':
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - run: printf fixture
  publish:
    needs: test
    environment: production
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    permissions:
      contents: read
      id-token: write
    runs-on: ubuntu-latest
    steps:
      - run: printf synthetic-publish
"""
# BaseLoader preserves scalars as strings; this avoids YAML 1.1 bool resolution
# of the key on. It is not a GitHub implementation or typed schema.
parsed = yaml.load(workflow, Loader=yaml.BaseLoader)
assert "on" in parsed and "pull_request" in parsed["on"]
assert parsed["permissions"] == {"contents":"read"}
assert parsed["jobs"]["publish"]["needs"] == "test"
assert parsed["jobs"]["publish"]["environment"] == "production"
assert parsed["jobs"]["publish"]["permissions"]["id-token"] == "write"
def validate_dependencies(jobs):
    def visit(name, path):
        if name not in jobs or name in path:
            raise ValueError("unknown job or cycle")
        needs = jobs[name].get("needs", [])
        if isinstance(needs, str):
            needs = [needs]
        for dep in needs:
            visit(dep, path | {name})
    for name in jobs:
        visit(name, set())
validate_dependencies(parsed["jobs"])
for invalid in [{"a":{"needs":"x"}}, {"a":{"needs":"b"},"b":{"needs":"a"}}]:
    try:
        validate_dependencies(invalid)
    except ValueError:
        pass
    else:
        raise AssertionError("expected invalid graph")
# Demonstrate treating a contributor-controlled title as data, not source.
title = 'review; printf unexpected'
run = subprocess.run(["sh","-c",'printf "%s" "$PR_TITLE"'],
                     env={**os.environ, "PR_TITLE":title},
                     text=True, capture_output=True, check=True)
assert run.stdout == title
print("Synthetic workflow structure, dependency graph rejection and quoted data handling passed.")
print("No workflow execution, cloud identity exchange or release side effect occurred.")
