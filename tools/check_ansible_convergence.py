"""Synthetic convergence and inventory safety fixtures; no Ansible/SSH."""
from tempfile import TemporaryDirectory
from pathlib import Path
def reconcile(path, desired):
    previous = path.read_text() if path.exists() else None
    if previous == desired:
        return False
    path.write_text(desired)
    return True
with TemporaryDirectory(prefix="ansible-study-") as folder:
    p=Path(folder)/"config.txt"
    assert reconcile(p,"port=8080\n")
    assert not reconcile(p,"port=8080\n")
    assert reconcile(p,"port=8081\n")
    assert p.read_text()=="port=8081\n"
print("Synthetic first change, repeat convergence and real change passed.")
def verify_targets(requested, approved):
    return bool(requested) and requested <= approved
assert verify_targets({"lab-a"},{"lab-a","lab-b"})
assert not verify_targets({"lab-a","prod-a"},{"lab-a","lab-b"})
assert not verify_targets(set(),{"lab-a","lab-b"})
def batches(hosts, serial):
    if serial <= 0: raise ValueError("invalid batch size")
    return [hosts[i:i+serial] for i in range(0,len(hosts),serial)]
assert batches(["a","b","c"],1)==[["a"],["b"],["c"]]
assert batches(["a","b","c"],2)==[["a","b"],["c"]]
print("Synthetic scope and rolling-batch checks passed.")
print("9 local assertions passed; no Ansible, SSH or remote changes.")
