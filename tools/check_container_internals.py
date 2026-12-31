"""Synthetic cgroup evidence and read-only host availability checks."""
from pathlib import Path
def quota_units(value):
    quota, period = value.split()
    return None if quota == "max" else int(quota)/int(period)

assert quota_units("100000 100000") == 1
assert quota_units("50000 100000") == .5
assert quota_units("max 100000") is None
def increased(before, after, key):
    if after[key] < before[key]:
        return None
    return after[key]-before[key]
assert increased({"nr_throttled":10},{"nr_throttled":13},"nr_throttled")==3
assert increased({"oom_kill":2},{"oom_kill":2},"oom_kill")==0
assert increased({"oom_kill":2},{"oom_kill":3},"oom_kill")==1
assert increased({"oom_kill":9},{"oom_kill":0},"oom_kill") is None
def infer_exit(code, oom_delta):
    if code==137 and oom_delta and oom_delta>0:
        return "OOM evidence: correlate scope and time"
    if code==137:
        return "SIGKILL-style exit: cause unknown"
    return "inspect runtime status"
assert infer_exit(137,0)=="SIGKILL-style exit: cause unknown"
assert infer_exit(137,1)=="OOM evidence: correlate scope and time"
assert infer_exit(1,0)=="inspect runtime status"
print("10 synthetic cgroup/evidence assertions passed.")
p=Path("/proc/self/cgroup")
if p.is_file():
    membership=p.read_text().strip()
    print("self cgroup membership shape:", "unified entry" if membership.startswith("0::") else "other")
else:
    print("/proc/self/cgroup unavailable")
p=Path("/sys/fs/cgroup")
print("cgroup controller directory:", "present" if p.is_dir() else "unavailable")
print("No cgroup files changed, no resource pressure created.")
