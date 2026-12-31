"""Disposable artifact-integrity and npm CI fixtures. No remote dependencies."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import json
import os
import shutil
import subprocess
import zipfile

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def archive(path, timestamp, payload):
    with zipfile.ZipFile(path, "w") as output:
        entry = zipfile.ZipInfo("example.txt", date_time=timestamp)
        output.writestr(entry, payload)

with TemporaryDirectory(prefix="build-interview-") as temp:
    root = Path(temp)
    a, b, c, d = [root / (name + ".zip") for name in "abcd"]
    archive(a, (2020, 1, 1, 0, 0, 0), b"approved fixture")
    archive(b, (2020, 1, 1, 0, 0, 0), b"approved fixture")
    archive(c, (2020, 1, 2, 0, 0, 0), b"approved fixture")
    archive(d, (2020, 1, 1, 0, 0, 0), b"changed fixture")
    assert digest(a) == digest(b)
    assert digest(a) != digest(c) and digest(a) != digest(d)
    with zipfile.ZipFile(c) as z:
        assert z.read("example.txt") == b"approved fixture"
    print("Archive fixture: stable fixed inputs; changed metadata and changed payload alter digest.")
    npm = shutil.which("npm")
    if npm is None:
        print("npm unavailable; skipped npm fixtures.")
    else:
        project = root / "npm-project"
        project.mkdir()
        package = {"name": "build-fixture", "version": "1.0.0", "private": True}
        (project / "package.json").write_text(json.dumps(package))
        env = {**os.environ, "npm_config_cache": str(root / "npm-cache"),
               "npm_config_userconfig": str(root / "empty-npmrc")}
        def run(*args):
            return subprocess.run([npm, *args, "--offline", "--ignore-scripts", "--no-audit", "--no-fund"],
                                  cwd=project, env=env, text=True, capture_output=True)
        lock = run("install", "--package-lock-only")
        assert lock.returncode == 0, lock.stderr
        lockfile = project / "package-lock.json"
        before = digest(lockfile)
        good = run("ci")
        assert good.returncode == 0, good.stderr
        assert digest(lockfile) == before
        package["dependencies"] = {"missing-fixture-package": "1.0.0"}
        (project / "package.json").write_text(json.dumps(package))
        mismatch = run("ci")
        assert mismatch.returncode != 0
        assert digest(lockfile) == before
        # With no cached missing package, an offline resolver may reject the new
        # dependency before the lock mismatch is surfaced. Do not infer error type.
        print("npm fixture: locked offline CI passed; changed manifest rejected; lock preserved.")
print("Available local build fixture assertions passed.")
