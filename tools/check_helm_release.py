"""Synthetic Helm review fixture. Not Helm rendering, Kubernetes API, or deployment tests."""
def scalar_overrides(default, *files, flag=None):
    # Only a top-level scalar for illustration; this does not implement Helm's full merge logic.
    value = default
    for f in files:
        if "replicas" in f:
            value = f["replicas"]
    if flag is not None:
        value = flag
    return value

for args, flag, expected in [
    ((2,), None, 2),
    ((2, {"replicas": 3}), None, 3),
    ((2, {"replicas": 3}, {"replicas": 4}), None, 4),
    ((2, {"replicas": 3}, {"other": True}), None, 3),
    ((2, {"replicas": 3}), 5, 5),
]:
    actual = scalar_overrides(*args, flag=flag)
    assert actual == expected
    print("replicas:", actual)

def review(expected, observed, writer_active=False, data_compatible=True, hooks_ok=True):
    for key in ("context", "namespace", "release"):
        if not observed.get(key) or expected[key] != observed[key]:
            return "hold: " + key
    if writer_active:
        return "hold: active writer"
    if not data_compatible:
        return "hold: data compatibility"
    if not hooks_ok:
        return "hold: hooks"
    return "eligible for further review"

target = dict(context="fixture-cluster", namespace="demo", release="api")
for override, extra, result in [
    ({}, {}, "eligible for further review"),
    ({"context":"different-cluster"}, {}, "hold: context"),
    ({"namespace":"production"}, {}, "hold: namespace"),
    ({"release":"other"}, {}, "hold: release"),
    ({}, {"writer_active":True}, "hold: active writer"),
    ({}, {"data_compatible":False}, "hold: data compatibility"),
    ({}, {"hooks_ok":False}, "hold: hooks"),
]:
    actual = review(target, {**target, **override}, **extra)
    assert actual == result
    print("review:", actual)
print("12 synthetic assertions passed; no Helm, kubectl or cluster calls.")
