"""Kubernetes interview fixtures. Offline: no Kubernetes API, no cloud calls.
These examples model only the narrow rules they assert; not a scheduler, kube-proxy
implementation, admission validator, HPA emulator or live cluster test.
"""
from pathlib import Path
import yaml

FIXTURE = """
apiVersion: v1
kind: Service
metadata:
  name: api
  namespace: demo
spec:
  selector:
    app: api
  ports:
    - port: 80
      targetPort: http
---
apiVersion: v1
kind: Pod
metadata:
  name: api-good
  labels:
    app: api
spec:
  containers:
    - name: api
      image: nginx:1.27
      ports:
        - name: http
          containerPort: 8080
status:
  conditions:
    - type: Ready
      status: "True"
---
apiVersion: v1
kind: Pod
metadata:
  name: api-other
  labels:
    app: other
spec:
  containers:
    - name: app
      image: nginx:1.27
status:
  conditions:
    - type: Ready
      status: "True"
---
apiVersion: v1
kind: Pod
metadata:
  name: api-unready
  labels:
    app: api
spec:
  containers:
    - name: api
      image: nginx:1.27
status:
  conditions:
    - type: Ready
      status: "False"
"""
service, *pods = list(yaml.safe_load_all(FIXTURE))
def matched(selector, labels):
    return all(labels.get(k) == v for k, v in selector.items())
def ready(pod):
    return any(c["type"] == "Ready" and c["status"] == "True"
               for c in pod.get("status", {}).get("conditions", []))
selected = [p["metadata"]["name"] for p in pods if matched(service["spec"]["selector"], p["metadata"]["labels"])]
eligible = [p["metadata"]["name"] for p in pods if matched(service["spec"]["selector"], p["metadata"]["labels"]) and ready(p)]
assert selected == ["api-good", "api-unready"]
assert eligible == ["api-good"]
assert [p["metadata"]["name"] for p in pods if matched({"app":"missing"}, p["metadata"]["labels"])] == []
target = service["spec"]["ports"][0]["targetPort"]
mapping = [port["containerPort"] for container in pods[0]["spec"]["containers"]
           for port in container.get("ports", []) if port["name"] == target]
assert mapping == [8080]
print("fixture 1: selected=api-good,api-unready; ready=api-good; mismatch=none; named targetPort=8080")
# Synthetic capacity exercise only: assumes one hypothetical node's allocatable
# CPU and memory after already-accounted requests. Does not model scheduling filters.
def fits(available_cpu_m, available_mem_mib, request_cpu_m, request_mem_mib):
    return available_cpu_m >= request_cpu_m and available_mem_mib >= request_mem_mib
assert fits(1000,1024,500,512)
assert not fits(400,2048,500,512)
assert not fits(1000,256,500,512)
print("fixture 2: fit=yes; low requested CPU fit=no; low requested memory fit=no")
# Synthetic observation classifier; not an HPA controller or health probe implementation.
def classification(phase, ready_condition, container_reason):
    if container_reason == "CrashLoopBackOff":
        return "inspect previous logs and termination"
    if phase == "Pending":
        return "inspect scheduling or setup events"
    if not ready_condition:
        return "inspect readiness and serving endpoints"
    return "verify request path"
assert classification("Running", False, "CrashLoopBackOff") == "inspect previous logs and termination"
assert classification("Pending", False, "") == "inspect scheduling or setup events"
assert classification("Running", False, "") == "inspect readiness and serving endpoints"
assert classification("Running", True, "") == "verify request path"
print("fixture 3: 4 diagnostic classifications matched")
print("pass: 11 assertions across 3 offline fixtures")
